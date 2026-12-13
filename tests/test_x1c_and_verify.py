#!/usr/bin/env python3
"""Cells for verify_x1_positions.py and run_x1c_control_history.py (S110). No database: the X1 test world is reused.

    python3 tests/test_x1c_and_verify.py
"""

from __future__ import annotations

import copy
import json
import sys
from datetime import date, datetime, time, timedelta
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import run_x1_put_wall as X1  # noqa: E402
import run_x1c_control_history as XC  # noqa: E402
import test_run_x1_put_wall as W  # noqa: E402  (the fake world)
import verify_x1_positions as V  # noqa: E402

IST = W.IST


def reader(gamma_groups=None, **kw):
    """The X1 fake world, plus the two queries the new files make: the binned chain read and the gamma_metrics cycle list."""
    base = W.world(**kw)

    def read(sql):
        if "gamma_metrics" in sql:
            return [{"expiry": e, "day": d.isoformat()} for e, ds in (gamma_groups or {}).items() for d in ds]
        if "date_bin" in sql:
            strikes = sql.split("strike in (")[1].split(")")[0]
            first = date.fromisoformat(sql.split("ts >= '")[1][:10])
            last = date.fromisoformat(sql.split("ts < '")[1][:10])
            out, d = [], first
            while d <= last:
                if d in W.DAYS:
                    lo = datetime.combine(d, time(9, 0), IST).isoformat()
                    heads = {r["run_id"]: r for r in base(f"select x where ts >= '{lo}' group by 1, 2")}
                    for q in base(f"select q where ts >= '{lo}' and strike in ({strikes})"):
                        t = V.ts(heads[q["run_id"]]["ts"])
                        g = t.replace(second=0, microsecond=0)
                        out.append({"strike": q["strike"], "grid": W.iso(g), "ts": heads[q["run_id"]]["ts"], "bid": q["bid"], "ask": q["ask"]})
                d += timedelta(days=1)
            return out
        return base(sql)
    return read


def stored(rec):
    return json.loads(json.dumps(rec, default=str, sort_keys=True))


def cells() -> dict:
    c = {}
    rd = reader()
    rec = stored(X1.run_cycle("NIFTY", W.EXP, W.DAYS, rd))
    # V1 a true results record: all 12 positions recomputed by separate code, no mismatch
    r = V.check_record(rec, read=rd)
    c["V1 a true record matches"] = r == {"positions": 12, "mismatches": []}
    # V2 each kind of wrong value in the file is caught, and named

    def wrong(field, value, arm="WALL-HARVEST-slip0.05"):
        t = copy.deepcopy(rec)
        t["arms"][arm][field] = value
        return [(m[0], m[1]) for m in V.check_record(t, read=rd)["mismatches"]]
    c["V2 wrong values are caught"] = (wrong("credit", "39.4") == [("WALL-HARVEST-slip0.05", "credit")]
                                       and wrong("exit_reason", "PLANNED_EXIT") == [("WALL-HARVEST-slip0.05", "exit_reason")]
                                       and wrong("exit_ts", "2026-11-16 09:20:00+05:30") == [("WALL-HARVEST-slip0.05", "exit_ts")]
                                       and wrong("pnl_points", "99") == [("WALL-HARVEST-slip0.05", "pnl_points")]
                                       and ("WALL-HARVEST-slip0.05", "credit") in wrong("short", "24000.0"))
    # V3 the checker's own arithmetic, by hand (same numbers as the X1 test): credit 39.4, hold pnl 31.8, harvest 16 Nov 09:15 pnl 23.8
    rows = V.grid_rows("NIFTY", W.EXP, W.D0, W.DX, [Dec(23950), Dec(23700)], rd)
    h = V.replay(rows, Dec(23950), Dec(23700), W.D0, W.DX, False, Dec(0))
    v = V.replay(rows, Dec(23950), Dec(23700), W.D0, W.DX, True, Dec("0.05"))
    c["V3 the checker's arithmetic"] = (h["credit"] == Dec("39.4") and h["pnl_points"] == Dec("31.8") and h["exit_reason"] == "PLANNED_EXIT"
                                        and h["exit_ts"] == datetime.combine(W.DX, time(14, 30), IST) and v["exit_reason"] == "HARVEST"
                                        and v["exit_ts"] == datetime.combine(date(2026, 11, 16), time(9, 15), IST) and v["pnl_points"] == Dec("23.6"))
    # V4 a reserved day in the span is refused before any read; the checker does not use the code it checks
    def boom(sql):
        raise AssertionError("read on a reserved span")
    try:
        V.grid_rows("NIFTY", "2026-12-01", date(2026, 11, 25), date(2026, 12, 1), [Dec(1)], boom)
        c["V4 reserved refused, independent"] = False
    except SystemExit as e:
        body = (REPO / "verify_x1_positions.py").read_text(encoding="utf-8").split('"""', 2)[2]
        c["V4 reserved refused, independent"] = "REFUSED" in str(e) and "harvest" not in body.replace('"harvest"', "").replace("harvest:", "").replace(
            "harvest and", "").replace("policy == \"HARVEST\"", "") .replace("HARVEST", "") and "run_x1" not in body
    # C1 X1c cycles: the first group has no previous expiry day in the data and is dropped; a group without its expiry day is dropped,
    #    and so is the group after it; a group that starts long after the previous expiry is dropped; a group touching a reserved day is dropped
    g = {"2026-08-25": [date(2026, 8, 24), date(2026, 8, 25)], "2026-09-01": [date(2026, 8, 26), date(2026, 8, 27), date(2026, 9, 1)],
         "2026-09-08": [date(2026, 9, 2), date(2026, 9, 3)], "2026-09-15": [date(2026, 9, 9), date(2026, 9, 15)],
         "2026-09-22": [date(2026, 9, 16), date(2026, 9, 22)], "2026-12-01": [date(2026, 11, 25), date(2026, 11, 27), date(2026, 12, 1)],
         "2026-11-23": [date(2026, 11, 18), date(2026, 11, 23)]}
    got = [e for e, _ in XC.cycles_of("NIFTY", reader(gamma_groups=g))]
    c["C1 cycle selection"] = got == ["2026-09-01", "2026-09-22"]
    # C2 X1c is X1's control arm, unchanged: the same world gives the same six control results, field for field
    xc = stored(XC.run_cycle("NIFTY", W.EXP, W.DAYS, rd))
    same = all(xc["arms"][k][f] == rec["arms"][k][f] for k in xc["arms"] for f in
               ("short", "long", "entry_ts", "exit_ts", "exit_reason", "credit", "cost", "pnl_points", "pnl_rupees_after_charges"))
    c["C2 X1c equals the X1 control"] = same and sorted(xc["arms"]) == sorted(k for k in rec["arms"] if k.startswith("CONTROL")) \
        and xc["version"] == "X1c-v1" and V.check_record(xc, read=rd) == {"positions": 6, "mismatches": []}
    return c


def main() -> int:
    res = cells()
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    bad = [k for k, v in res.items() if not v]
    print(f"X1C AND VERIFY {'FAIL ' + str(bad) if bad else 'PASS'} ({len(res) - len(bad)}/{len(res)} cells)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
