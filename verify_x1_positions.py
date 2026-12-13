#!/usr/bin/env python3
"""verify_x1_positions.py: independent recheck of X1 / X1c positions against the chain rows. Read-only.

It does NOT import merdian_compute.situations.harvest or the runners. For every position in a results file it
reads the legs' chain rows again, bins them to the 5-minute grid in the database, and replays entry, harvest,
risk exit and planned exit with its own few lines of arithmetic. Then it compares entry time, credit, exit
time, exit reason, cost and points with what the runner wrote.

    ( ulimit -v 700000; python3 verify_x1_positions.py --file runtime/x1_put_wall/X1-NIFTY.jsonl )

What it cannot see: a wrong quote stored by the capture; the choice of strikes (it takes the strikes from the
file); charges (it compares points, not rupees). It refuses reserved Q1-R days before any read.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, datetime, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
from replay_situations import IST, psql_json, refuse_reserved, ts  # noqa: E402  (reader, Q1-R guard, timestamp parser only)

RULES = {"entry_from": time(10, 0), "entry_until": time(10, 30), "exit_at": time(14, 30), "last_exit": time(15, 25),
         "harvest": Decimal("0.5"), "risk": Decimal("2")}


SESSION_FROM, SESSION_TO = time(9, 15), time(15, 40)             # session end 15:40 in force for every day before 2026-12-07


def dec(x) -> Decimal:
    return Decimal(str(x))


def ok_quote(b, a) -> bool:
    return b is not None and a is not None and b > 0 and a >= b and (a - b <= Decimal("0.20") or (a - b) * 40 <= a + b)


def grid_rows(symbol: str, expiry: str, first: date, last: date, strikes: list, read) -> dict:
    """{(grid time, strike): (run ts, bid, ask)}: the earliest PE row of each strike in each 5-minute bin."""
    d = first
    while d <= last:
        if d.weekday() < 5:
            refuse_reserved(symbol, d)
        d += timedelta(days=1)
    lo = datetime.combine(first, time(9, 0), IST).isoformat()
    hi = datetime.combine(last, time(16, 0), IST).isoformat()
    rows = read(
        "select strike, grid, ts, bid, ask from (select strike, ts, bid, ask, "
        "date_bin('5 minutes', ts, timestamptz '2001-01-01 00:00:00+00') as grid, "
        "row_number() over (partition by strike, date_bin('5 minutes', ts, timestamptz '2001-01-01 00:00:00+00') order by ts) as rn "
        f"from public.option_chain_snapshots where symbol = '{symbol}' and expiry_date = '{expiry}' and option_type = 'PE' "
        f"and ts >= '{lo}' and ts < '{hi}' and strike in ({', '.join(str(k) for k in strikes)})) q where rn = 1")
    return {(ts(r["grid"]), dec(r["strike"])): (ts(r["ts"]), dec(r["bid"]) if r["bid"] is not None else None,
                                                dec(r["ask"]) if r["ask"] is not None else None) for r in rows}


def replay(rows: dict, short: Decimal, long_: Decimal, entry_day: date, expiry_day: date, harvest: bool, slip: Decimal) -> dict:
    out = {"status": "NO_ENTRY", "entry_ts": None, "exit_ts": None, "exit_reason": None, "credit": None, "cost": None, "pnl_points": None}
    credit_q = None
    for g in sorted({k[0] for k in rows}):
        if not (SESSION_FROM <= g.time() <= SESSION_TO):          # the runners' grid: 09:15 to the session end
            continue
        s, l = rows.get((g, short)), rows.get((g, long_))
        priced = s is not None and l is not None and s[0] == l[0] and ok_quote(s[1], s[2]) and ok_quote(l[1], l[2])
        if credit_q is None:
            if g.date() != entry_day or not (RULES["entry_from"] <= g.time() <= RULES["entry_until"]) or not priced:
                continue
            credit_q = s[1] - l[2]
            if credit_q <= 0:
                return dict(out, status="NO_ENTRY_NO_CREDIT")
            out.update({"status": "OPEN", "entry_ts": g, "credit": (s[1] - slip) - (l[2] + slip)})
            continue
        if g.date() == expiry_day and g.time() > RULES["last_exit"] or g.date() > expiry_day:
            break
        if not priced:
            continue
        cost_q = s[2] - l[1]
        due = g.date() == expiry_day and g.time() >= RULES["exit_at"]
        why = ("RISK_EXIT" if cost_q >= RULES["risk"] * credit_q else
               "HARVEST" if harvest and cost_q <= RULES["harvest"] * credit_q else "PLANNED_EXIT" if due else None)
        if why:
            cost = (s[2] + slip) - (l[1] - slip)
            return dict(out, status="CLOSED", exit_ts=g, exit_reason=why, cost=cost, pnl_points=out["credit"] - cost)
    return dict(out, status="NOT_CLOSABLE", exit_reason="NOT_CLOSABLE") if credit_q is not None else out


def check_record(rec: dict, read=psql_json) -> dict:
    arms = rec.get("arms") or {}
    if not arms:
        return {"positions": 0, "mismatches": []}
    strikes = sorted({dec(a[k]) for a in arms.values() for k in ("short", "long")})
    d0, dx = date.fromisoformat(rec["entry_day"]), date.fromisoformat(rec["expiry"])
    rows = grid_rows(rec["symbol"], rec["expiry"], d0, dx, strikes, read)
    bad = []
    for name, a in arms.items():
        entry, policy, slip = name.split("-")
        mine = replay(rows, dec(a["short"]), dec(a["long"]), d0, dx, policy == "HARVEST", Decimal(slip.replace("slip", "")))
        for k in ("status", "exit_reason"):
            if mine[k] != a[k]:
                bad.append((name, k, str(mine[k]), str(a[k])))
        for k in ("entry_ts", "exit_ts"):
            theirs = ts(a[k].replace(" ", "T")) if a[k] else None
            if mine[k] != theirs:
                bad.append((name, k, str(mine[k]), str(a[k])))
        for k in ("credit", "cost", "pnl_points"):
            theirs = dec(a[k]) if a[k] is not None else None
            if mine[k] != theirs:
                bad.append((name, k, str(mine[k]), str(a[k])))
    return {"positions": len(arms), "mismatches": bad}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    a = ap.parse_args()
    with open(a.file, encoding="utf-8") as f:
        recs = [json.loads(line) for line in f if line.strip()]
    total = bad = 0
    for rec in recs:
        r = check_record(rec)
        total += r["positions"]
        bad += len(r["mismatches"])
        print(f"{rec['symbol']} expiry {rec['expiry']} status {rec['status']}: positions {r['positions']}, mismatches {len(r['mismatches'])}")
        for m in r["mismatches"][:12]:
            print("   ", m)
    print(f"VERIFY X1 {'PASS' if bad == 0 and total > 0 else 'FAIL'}: {total} positions rechecked, {bad} mismatching fields")
    return 0 if bad == 0 and total > 0 else 1


if __name__ == "__main__":
    sys.exit(main())
