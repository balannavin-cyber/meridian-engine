#!/usr/bin/env python3
"""replay_situations.py: replay SC-3 Premium Evolution over one stored day (S110 build 1, stage 3).

Read-only. Reads option_chain_snapshots and expiry_contract_stop through bin/roq.sh (merdian_ro), folds the
day through merdian_compute.situations.premium (the same code the live emitter will call) and writes the rows
to a local JSONL file and a summary to stdout. It writes nothing to the database.

    ( ulimit -v 700000; python3 replay_situations.py --symbol NIFTY --day 2026-11-19 )

Rules fixed before any run (changing one is a new version of this file, not a flag):
  G-1  A cycle is a 5-minute grid point, 09:15 to the session end inclusive. A chain run belongs to the grid
       point at or before its ts. If a grid point holds more than one run, the earliest is used and the count
       is reported. A grid point with no run of the instrument's expiry is "run missing".
  G-2  Instruments are of the front expiry: the earliest expiry_date >= the day present in the day's data.
  G-3  Selection is at the first grid point at or after --select (default 09:20) that has a run. From that
       run only: SINGLE = long 1 lot of the call at the strike nearest spot (ties: lower strike);
       SPREAD = short 1 lot of the call at the lowest listed strike >= spot x 1.01, long 1 lot of the call at
       the next listed strike above it. Nothing later than the selection run is read to choose.
  G-4  Reserved Q1-R index-days are refused (frozen pre-registration: no interim read).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
from merdian_compute.situations import premium as P  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
EXCHANGE = {"NIFTY": "NSE", "SENSEX": "BSE"}
# Q1-R reserved index-days, window to 2027-01-29 (claude/engine_q1r_reserved_days_and_tape_2026-12-11.md).
# Any day from 2026-11-27 that is not in the free list below is refused, so a day reserved later cannot slip in.
Q1R_FROM = date(2026, 11, 27)
FREE_SINCE = {"NIFTY": {date(2026, 12, 2), date(2026, 12, 3), date(2026, 12, 9), date(2026, 12, 10), date(2026, 12, 16)},
              "SENSEX": {date(2026, 11, 27), date(2026, 11, 30), date(2026, 12, 4), date(2026, 12, 7), date(2026, 12, 11),
                         date(2026, 12, 14)}}


def psql_json(sql: str) -> list:
    script = "\\a\n\\t on\n" + f"SELECT coalesce(jsonb_agg(t), '[]'::jsonb) FROM (\n{sql}\n) t;\n"
    p = subprocess.run([os.path.join(ENGINE, "bin", "roq.sh")], input=script, capture_output=True, text=True,
                       cwd=ENGINE, timeout=300)
    lines = [x for x in p.stdout.strip().splitlines() if x.strip()]
    if p.returncode != 0 or len(lines) != 1:
        raise RuntimeError(f"roq.sh rc={p.returncode}, {len(lines)} line(s): {(p.stderr or '')[-400:]}")
    return json.loads(lines[0])


_TS = re.compile(r"^(\d{4}-\d{2}-\d{2})[T ](\d{2}:\d{2}:\d{2})(?:\.(\d{1,6}))?(Z|[+-]\d{2}(?::?\d{2})?)$")


def ts(s: str) -> datetime:
    """A database timestamp to IST. Written out by hand: Python before 3.11 refuses a fraction that is not
    3 or 6 digits (the box failed on '...:07.19349+00:00'), and the database prints 1 to 6."""
    m = _TS.match(s)
    if not m:
        raise ValueError(f"not a timestamp with a zone: {s!r}")
    d, hms, frac, zone = m.groups()
    if zone == "Z":
        off = timedelta(0)
    else:
        digits = zone[1:].replace(":", "").ljust(4, "0")
        off = timedelta(hours=int(digits[:2]), minutes=int(digits[2:])) * (-1 if zone[0] == "-" else 1)
    base = datetime.strptime(f"{d} {hms}", "%Y-%m-%d %H:%M:%S").replace(microsecond=int((frac or "").ljust(6, "0") or 0))
    return base.replace(tzinfo=timezone(off)).astimezone(IST)


def grid_point(t: datetime) -> datetime:
    return t.replace(minute=t.minute - t.minute % 5, second=0, microsecond=0)


def refuse_reserved(symbol: str, day: date) -> None:
    if day >= Q1R_FROM and day not in FREE_SINCE[symbol]:
        raise SystemExit(f"REFUSED: {symbol} {day} is reserved or not listed as free under Q1-R (rule G-4)")


def build(symbol: str, day: date, select_at: time, read=psql_json) -> dict:
    refuse_reserved(symbol, day)
    lo = datetime.combine(day, time(9, 0), IST).isoformat()
    hi = datetime.combine(day, time(16, 0), IST).isoformat()
    scope = f"symbol = '{symbol}' and ts >= '{lo}' and ts < '{hi}'"
    stop = read(f"select stop_time_ist::text as stop, nonexpiring_close_ist::text as close from public.expiry_contract_stop "
                f"where exchange = '{EXCHANGE[symbol]}' and valid_from <= '{day}' and (valid_to is null or valid_to >= '{day}')")
    if len(stop) != 1:
        raise SystemExit(f"expiry_contract_stop: {len(stop)} rows for {EXCHANGE[symbol]} {day}, expected 1")
    session_end = datetime.combine(day, time.fromisoformat(stop[0]["close"]), IST)
    runs = read(f"select expiry_date::text as expiry, run_id::text as run_id, ts, min(created_at) as written_at, max(spot) as spot, "
                f"count(*) as n from public.option_chain_snapshots where {scope} and expiry_date >= '{day}' group by 1, 2, 3")
    if not runs:
        raise SystemExit(f"no chain runs for {symbol} {day}")
    front = min(r["expiry"] for r in runs)
    stop_ts = datetime.combine(day, time.fromisoformat(stop[0]["stop"]), IST) if front == day.isoformat() else None
    by_point, extra = {}, 0
    for r in sorted((r for r in runs if r["expiry"] == front), key=lambda r: r["ts"]):
        g = grid_point(ts(r["ts"]))
        if g in by_point:
            extra += 1
        else:
            by_point[g] = r
    points, t = [], datetime.combine(day, time(9, 15), IST)
    while t <= session_end:
        points.append(t)
        t += timedelta(minutes=5)

    sel_point = next((g for g in points if g.time() >= select_at and g in by_point), None)
    if sel_point is None:
        raise SystemExit("no run at or after the selection time")
    sel = by_point[sel_point]
    listed = sorted(P.D(x["strike"]) for x in read(
        f"select distinct strike from public.option_chain_snapshots where {scope} and run_id = '{sel['run_id']}' "
        f"and expiry_date = '{front}' and option_type = 'CE'"))
    spot = P.D(sel["spot"])
    atm = min(listed, key=lambda k: (abs(k - spot), k))
    above = [k for k in listed if k >= spot * Decimal("1.01")]
    if len(above) < 2:
        raise SystemExit("fewer than two listed call strikes at or above spot x 1.01 in the selection run")
    leg = lambda k, side: {"expiry": front, "strike": k, "opt_type": "CE", "side": side, "lots": 1}  # noqa: E731
    instruments = [
        {"instrument_id": f"RP-{symbol}-{day}-SINGLE", "name": f"{symbol} {front} {atm} CE", "symbol": symbol,
         "selected_at": sel_point, "withdrawn_at": None, "legs": [leg(atm, "LONG")]},
        {"instrument_id": f"RP-{symbol}-{day}-SPREAD", "name": f"{symbol} {front} {above[0]}/{above[1]} call spread",
         "symbol": symbol, "selected_at": sel_point, "withdrawn_at": None, "legs": [leg(above[0], "SHORT"), leg(above[1], "LONG")]}]
    strikes = sorted({atm, above[0], above[1]})
    quotes = read(f"select run_id::text as run_id, strike, bid, ask, ltp, oi, iv from public.option_chain_snapshots where {scope} "
                  f"and expiry_date = '{front}' and option_type = 'CE' and strike in ({', '.join(str(k) for k in strikes)})")
    rows_by_run = {}
    for q in quotes:
        rows_by_run.setdefault(q["run_id"], {})[(P.D(q["strike"]), "CE")] = q
    cycles = []
    for g in points:
        r = by_point.get(g)
        run = None if r is None else {"run_id": r["run_id"], "run_ts": ts(r["ts"]), "written_at": ts(r["written_at"]),
                                      "expiry": front, "spot": r["spot"], "rows": rows_by_run.get(r["run_id"], {})}
        cycles.append({"cycle_ts": g, "run": run, "stop_ts": stop_ts, "session_end_ts": session_end})
    return {"instruments": instruments, "cycles": cycles, "front": front, "extra_runs_in_a_grid_point": extra,
            "grid_points": len(points), "grid_points_with_run": len(by_point)}


def summarise(rows: list) -> dict:
    k = Counter(r["kind"] for r in rows)
    reasons = Counter(r["facts"]["reason"] for r in rows if r["kind"] == "SUSPENDED_NO_QUOTE")
    priced_or_not = sum(v for kk, v in k.items() if kk != "RESOLVED")
    late = [r for r in rows if r["facts"].get("run_written_at") and r["facts"]["run_written_at"] < r["cycle_ts"]]
    return {"rows": len(rows), "kinds": dict(sorted(k.items())), "no_price": k["SUSPENDED_NO_QUOTE"],
            "no_price_reasons": dict(reasons), "cycles_before_resolution": priced_or_not,
            "no_price_share_pct": str(round(Decimal(100) * k["SUSPENDED_NO_QUOTE"] / priced_or_not, 2)) if priced_or_not else None,
            "quote_unusable_share_of_cycles_with_run_pct":
                str(round(Decimal(100) * reasons["QUOTE_UNUSABLE"] / (priced_or_not - reasons["RUN_MISSING"]), 2))
                if priced_or_not - reasons["RUN_MISSING"] else None,
            "first_cycle": rows[0]["cycle_ts"].strftime("%H:%M") if rows else None,
            "last_kind": rows[-1]["kind"] if rows else None,
            "runs_written_before_their_grid_point": len(late)}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=sorted(EXCHANGE))
    ap.add_argument("--day", required=True, type=date.fromisoformat)
    ap.add_argument("--select", default="09:20", type=time.fromisoformat)
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "situations_replay"))
    a = ap.parse_args()
    b = build(a.symbol, a.day, a.select)
    os.makedirs(a.out, exist_ok=True)
    report = {"symbol": a.symbol, "day": a.day.isoformat(), "front_expiry": b["front"], "grid_points": b["grid_points"],
              "grid_points_with_run": b["grid_points_with_run"], "extra_runs_in_a_grid_point": b["extra_runs_in_a_grid_point"],
              "contract": P.CONTRACT, "instruments": {}}
    for inst in b["instruments"]:
        bad = P.validate_instrument(inst)
        if bad:
            raise SystemExit(f"{inst['instrument_id']}: {bad}")
        rows = P.run_session(inst, a.day, b["cycles"])
        again = P.run_session(inst, a.day, b["cycles"])
        path = os.path.join(a.out, f"{inst['instrument_id']}.jsonl")
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            for r in rows:
                f.write(json.dumps(r, default=str, sort_keys=True) + "\n")
        s = summarise(rows)
        s["same_on_second_fold"] = rows == again
        s["shape"] = "SINGLE" if len(inst["legs"]) == 1 else "SPREAD"
        report["instruments"][inst["instrument_id"]] = s
    print(json.dumps(report, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
