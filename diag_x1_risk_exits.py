#!/usr/bin/env python3
"""diag_x1_risk_exits.py: the quotes around every risk exit of a results file. Read-only. Changes no rule.

For each position closed by RISK_EXIT (the HOLD arm at zero slippage), prints the legs' bid and ask, each leg's
spread and whether it passes the usable-quote rule, the position's cost to close, that cost as a multiple of the
credit, and spot, at 09:15, 09:20, 09:25, 09:30 and 09:45 of the exit day and at the exit cycle with two cycles
before and four after. It also prints the last cycle of the previous session, to separate an overnight gap from
a move inside the session.

    ( ulimit -v 700000; python3 diag_x1_risk_exits.py --file runtime/x1_put_wall/X1c-NIFTY.jsonl )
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
from replay_situations import IST, psql_json, refuse_reserved, ts  # noqa: E402

FIXED = (time(9, 15), time(9, 20), time(9, 25), time(9, 30), time(9, 45))


def dec(x):
    return None if x is None else Decimal(str(x))


def usable(b, a) -> bool:
    return b is not None and a is not None and b > 0 and a >= b and (a - b <= Decimal("0.20") or (a - b) * 40 <= a + b)


def rows_for(symbol, expiry, first: date, last: date, strikes, read):
    d = first
    while d <= last:
        if d.weekday() < 5:
            refuse_reserved(symbol, d)
        d += timedelta(days=1)
    lo, hi = datetime.combine(first, time(9, 0), IST).isoformat(), datetime.combine(last, time(16, 0), IST).isoformat()
    got = read("select strike, grid, bid, ask, spot from (select strike, ts, bid, ask, spot, "
               "date_bin('5 minutes', ts, timestamptz '2001-01-01 00:00:00+00') as grid, "
               "row_number() over (partition by strike, date_bin('5 minutes', ts, timestamptz '2001-01-01 00:00:00+00') order by ts) as rn "
               f"from public.option_chain_snapshots where symbol = '{symbol}' and expiry_date = '{expiry}' and option_type = 'PE' "
               f"and ts >= '{lo}' and ts < '{hi}' and strike in ({', '.join(str(k) for k in strikes)})) q where rn = 1")
    return {(ts(r["grid"]), dec(r["strike"])): (dec(r["bid"]), dec(r["ask"]), dec(r["spot"])) for r in got}


def report(rec: dict, name: str, arm: dict, read=psql_json) -> list:
    short, long_ = dec(arm["short"]), dec(arm["long"])
    exit_ts = ts(arm["exit_ts"].replace(" ", "T"))
    entry_day = date.fromisoformat(rec["entry_day"])
    rows = rows_for(rec["symbol"], rec["expiry"], entry_day, exit_ts.date(), [short, long_], read)
    grids = sorted({g for g, _ in rows})
    session = [g for g in grids if g.date() == exit_ts.date() and time(9, 15) <= g.time() <= time(15, 40)]
    prev = [g for g in grids if g.date() < exit_ts.date() and time(9, 15) <= g.time() <= time(15, 40)]
    i = session.index(exit_ts) if exit_ts in session else None
    want = {g for g in session if g.time() in FIXED} | (set(session[max(0, i - 2): i + 5]) if i is not None else set()) | set(prev[-1:])
    credit = dec(arm["credit"])
    lines = [f"{rec['symbol']} expiry {rec['expiry']} {name} {short}/{long_} entry {str(arm['entry_ts'])[5:16]} credit {credit} "
             f"risk line {credit * 2} exit {str(arm['exit_ts'])[5:16]}"]
    breaches = 0
    for g in sorted(want):
        s, l = rows.get((g, short)), rows.get((g, long_))
        if s is None or l is None:
            lines.append(f"  {g.strftime('%m-%d %H:%M')}  leg row missing")
            continue
        ok = usable(s[0], s[1]) and usable(l[0], l[1])
        cost = (s[1] - l[0]) if ok else None
        mult = round(cost / credit, 2) if cost is not None else None
        if g.date() == exit_ts.date() and g.time() in FIXED and mult is not None and mult >= 2:
            breaches += 1
        lines.append(f"  {g.strftime('%m-%d %H:%M')}{' *' if g == exit_ts else '  '} short {s[0]}/{s[1]} (spread {s[1] - s[0] if s[0] is not None and s[1] is not None else None}, "
                     f"{'ok' if usable(s[0], s[1]) else 'UNUSABLE'})  long {l[0]}/{l[1]} ({'ok' if usable(l[0], l[1]) else 'UNUSABLE'})  "
                     f"cost {cost}  x credit {mult}  spot {s[2]}")
    lines.append(f"  opening cycles (09:15 to 09:45) at or above the risk line: {breaches} of {len([g for g in session if g.time() in FIXED])}")
    return lines


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file", required=True)
    a = ap.parse_args()
    n = 0
    with open(a.file, encoding="utf-8") as f:
        for line in f:
            rec = json.loads(line)
            for name, arm in (rec.get("arms") or {}).items():
                if name.endswith("-HOLD-slip0") and arm.get("exit_reason") == "RISK_EXIT":
                    print("\n".join(report(rec, name, arm)))
                    n += 1
    print(f"DIAG RISK EXITS: {n} positions listed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
