#!/usr/bin/env python3
"""verify_replay_situations.py: an independent check of one replay file against the chain rows (S110 build 1).

Read-only (bin/roq.sh, merdian_ro). It does NOT import merdian_compute.situations: prices, the grid, the
usable-quote rule and the state labels are worked out again here, by different code, and compared with what
replay_situations.py wrote. It also answers the as-of question the replay cannot: when was each chain row
actually stored (created_at), against the grid point that used it.

    ( ulimit -v 700000; python3 verify_replay_situations.py --symbol NIFTY --day 2026-11-19 --shape SINGLE )
    ( ulimit -v 700000; python3 verify_replay_situations.py --symbol NIFTY --day 2026-12-16 --live <instrument_id> )

With --live the rows are read from situation_records (the emitter's LIVE rows) instead of a replay file, and two
more as-of facts are reported: how long after its grid point each row was written, and whether any row was
written before the chain rows it quotes were stored (which would mean the row could not have been made then).

What this check cannot see: a fault shared by both the chain table and the replay's reading of it (for
example a wrong bid stored by the capture); and days with a cycle that has no price, which it refuses
rather than half-checks. It prints counts and seconds only.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
from replay_situations import psql_json, refuse_reserved, ts  # noqa: E402  (the reader, the Q1-R guard and the timestamp parser only)

IST = timezone(timedelta(hours=5, minutes=30))
EVENTS_AND_MARKS = ("DETECTED", "MARK", "DEVELOPING", "CHANGED")


def dec(x) -> Decimal:
    return Decimal(str(x))


def chain_rows(symbol: str, day: date, expiry: str, legs: list, read) -> dict:
    """One row per leg per 5-minute bin: the earliest row in the bin. The binning is done by the database."""
    lo, hi = datetime.combine(day, time(9, 15), IST).isoformat(), datetime.combine(day, time(15, 50), IST).isoformat()
    strikes = ", ".join(sorted({str(dec(leg["strike"])) for leg in legs}))
    types = ", ".join(sorted({"'" + leg["opt_type"] + "'" for leg in legs}))
    rows = read(
        "select strike, option_type, grid, ts, created_at, bid, ask from ("
        " select strike, option_type, ts, created_at, bid, ask, date_bin('5 minutes', ts, timestamptz '2001-01-01 00:00:00+00') as grid,"
        " row_number() over (partition by strike, option_type, date_bin('5 minutes', ts, timestamptz '2001-01-01 00:00:00+00') order by ts) as rn"
        f" from public.option_chain_snapshots where symbol = '{symbol}' and expiry_date = '{expiry}' and ts >= '{lo}' and ts < '{hi}'"
        f" and option_type in ({types}) and strike in ({strikes})) q where rn = 1")
    out = {}
    for r in rows:
        out[(ts(r["grid"]), dec(r["strike"]), r["option_type"])] = r
    return out


def verify(symbol: str, day: date, replay_rows: list, read=psql_json) -> dict:
    refuse_reserved(symbol, day)
    priced = [r for r in replay_rows if r["kind"] != "RESOLVED"]
    if any(r["kind"] not in EVENTS_AND_MARKS for r in priced):
        raise SystemExit("this file has a cycle with no price or an after-gap row; the independent check does not cover gaps")
    legs = priced[0]["facts"]["legs"]
    chain = chain_rows(symbol, day, legs[0]["expiry"], legs, read)
    bad = {"leg_row_missing": 0, "bid_ask": 0, "run_ts": 0, "usable": 0, "net_mid": 0, "spread": 0, "kind": 0, "reference": 0}
    lags, late, before_ts, emit_lags, written_before_chain = [], 0, 0, [], 0
    ref, direction, ref_seq = None, None, None
    for r in priced:
        g = ts(r["cycle_ts"].replace(" ", "T"))
        net, spread, stored_last = Decimal(0), Decimal(0), None
        ok = True
        for leg in r["facts"]["legs"]:
            c = chain.get((g, dec(leg["strike"]), leg["opt_type"]))
            if c is None:
                bad["leg_row_missing"] += 1
                ok = False
                continue
            b, a = dec(c["bid"]), dec(c["ask"])
            if (b, a) != (dec(leg["bid"]), dec(leg["ask"])):
                bad["bid_ask"] += 1
            if ts(c["ts"]) != ts(r["facts"]["run_ts"].replace(" ", "T")):
                bad["run_ts"] += 1
            if not (b > 0 and a >= b and (a - b <= Decimal("0.20") or (a - b) * 40 <= a + b)):     # 5 % of mid = (a + b) / 40
                bad["usable"] += 1
            sign = 1 if leg["side"] == "LONG" else -1
            net += sign * leg["lots"] * (a + b) / 2
            spread += leg["lots"] * (a - b)
            made = ts(c["created_at"])
            stored_last = made if stored_last is None or made > stored_last else stored_last
            before_ts += made < ts(c["ts"])
        if not ok:
            continue
        lags.append((stored_last - g).total_seconds())
        if r.get("written_at"):                       # LIVE rows only: when the emitter's row itself was stored
            w = ts(r["written_at"].replace(" ", "T"))
            emit_lags.append((w - g).total_seconds())
            written_before_chain += w < stored_last
        late += stored_last >= g + timedelta(minutes=5)
        if net != dec(r["facts"]["net_mid"]):
            bad["net_mid"] += 1
        if spread != dec(r["facts"]["spread"]):
            bad["spread"] += 1
        if ref is None:
            kind, want_ref = "DETECTED", None
        else:
            want_ref = ref_seq
            move = net - ref[0]
            if abs(move) > max(ref[1], spread):
                d = 1 if move > 0 else -1
                kind = "DEVELOPING" if direction in (None, d) else "CHANGED"
                direction = d
            else:
                kind = "MARK"
        if kind != r["kind"]:
            bad["kind"] += 1
        if want_ref != r["reference_seq"]:
            bad["reference"] += 1
        if kind != "MARK":
            ref, ref_seq = (net, spread), r["seq"]
    return {"cycles_checked": len(priced), "legs_per_cycle": len(legs), "mismatches": bad,
            "all_match": not any(bad.values()),
            "stored_after_grid_point_s": {"min": round(min(lags), 1), "median": round(statistics.median(lags), 1),
                                          "max": round(max(lags), 1)} if lags else None,
            "cycles_stored_at_or_after_the_next_grid_point": late,
            "leg_rows_stored_before_their_own_ts": before_ts,
            "row_written_after_grid_point_s": {"min": round(min(emit_lags), 1), "median": round(statistics.median(emit_lags), 1),
                                               "max": round(max(emit_lags), 1)} if emit_lags else None,
            "rows_written_before_their_chain_rows": written_before_chain}


def live_rows(symbol: str, day: date, instrument_id: str, read=psql_json) -> list:
    refuse_reserved(symbol, day)
    if not all(ch.isalnum() or ch in "_.-" for ch in instrument_id):
        raise SystemExit("instrument id has a character the table does not allow")
    return read("select situation_id, seq, kind, cycle_ts, reference_seq, facts, written_at from public.situation_records "
                f"where situation_id = '{instrument_id}:{day}' and source = 'LIVE' order by seq")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    ap.add_argument("--day", required=True, type=date.fromisoformat)
    ap.add_argument("--shape", choices=("SINGLE", "SPREAD"))
    ap.add_argument("--live", metavar="INSTRUMENT_ID")
    ap.add_argument("--dir", default=os.path.join(ENGINE, "runtime", "situations_replay"))
    a = ap.parse_args()
    if bool(a.shape) == bool(a.live):
        raise SystemExit("give exactly one of --shape (a replay file) or --live (table rows)")
    if a.live:
        rows = live_rows(a.symbol, a.day, a.live)
        if not rows:
            raise SystemExit(f"no LIVE rows for {a.live}:{a.day}")
    else:
        path = os.path.join(a.dir, f"RP-{a.symbol}-{a.day}-{a.shape}.jsonl")
        with open(path, encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
    out = verify(a.symbol, a.day, rows)
    print(a.symbol, a.day, a.live or a.shape, json.dumps(out))
    return 0 if (out["all_match"] and out["cycles_stored_at_or_after_the_next_grid_point"] == 0
                 and out["rows_written_before_their_chain_rows"] == 0) else 1


if __name__ == "__main__":
    sys.exit(main())
