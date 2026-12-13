#!/usr/bin/env python3
"""Cells and mutants for run_x4_x3.py (S110: X4, X3, R3 and the corrected cycle list). No database.

    python3 tests/test_run_x4_x3.py
"""

from __future__ import annotations

import sys
import types
from datetime import date, datetime, time, timedelta
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_run_x1_put_wall as W  # noqa: E402  (the fake world)

SRC = (REPO / "run_x4_x3.py").read_text(encoding="utf-8")
IST, DAYS, EXP = W.IST, W.DAYS, W.EXP
D11, D12, D13, D16, D17 = DAYS


def load(src=SRC):
    m = types.ModuleType("x4_under_test")
    m.__file__ = str(REPO / "run_x4_x3.py")
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    return m


def reader(decay=None, wall=None, gamma=None, closed=("2026-10-02",), calendar_fails=False, store_lag_s=50):
    """The X1 fake world with: a per-day premium decay, a wall by (day, time), gamma cycle rows and a calendar."""
    decay = decay or {D11: Dec(1), D12: Dec("0.8"), D13: Dec("0.6"), D16: Dec("0.4"), D17: Dec("0.2")}
    base = W.world(price=lambda d, t, k: max(Dec("0.5"), (Dec(k) - Dec("24210") + 300) * decay[d]))
    wall = wall or (lambda d, t: 24000)
    asked = []

    def read(sql):
        asked.append(sql)
        if "trading_calendar" in sql and "contract" not in sql:
            if calendar_fails:
                raise RuntimeError("permission denied")
            return [{"d": x} for x in closed]
        if "gamma_metrics" in sql:
            return [{"expiry": e, "day": d.isoformat()} for e, ds in (gamma or {}).items() for d in ds]
        if "put_wall_strike is not null" in sql:
            out = []
            for d in DAYS:
                t = datetime.combine(d, time(9, 15, 6), IST)
                while t.time() < time(15, 30):
                    w = wall(d, t.time().replace(second=0))
                    if w is not None:
                        out.append({"ts": W.iso(t), "created_at": W.iso(t + timedelta(seconds=store_lag_s)), "put_wall_strike": w})
                    t += timedelta(minutes=5)
            return out
        return base(sql)
    read.asked = asked
    return read


def at(d, h, m):
    return datetime.combine(d, time(h, m), IST)


def entry(M, name, **kw):
    rd = reader(**kw)
    walls = M.wall_rows("NIFTY", EXP, DAYS, rd)
    lot, rates, _ = M.X1.reference_tables("NIFTY", EXP, rd)
    return M.run_entry("NIFTY", EXP, DAYS, name, walls, lot, rates, rd)


def cells(M) -> dict:
    c = {}
    # T1 the cycle list: the statement requires spot to have moved and leaves out closed days; an unreadable calendar is reported, not fatal
    g = {"2026-09-01": [date(2026, 8, 26), date(2026, 9, 1)], "2026-09-08": [date(2026, 9, 2), date(2026, 9, 8)]}
    rd = reader(gamma=dict({"2026-08-25": [date(2026, 8, 24), date(2026, 8, 25)]}, **g))
    cy, n = M.cycles_of("NIFTY", rd)
    sql = next(q for q in rd.asked if "gamma_metrics" in q)
    cy2, n2 = M.cycles_of("NIFTY", reader(gamma=dict({"2026-08-25": [date(2026, 8, 24), date(2026, 8, 25)]}, **g), calendar_fails=True))
    c["T1"] = ([e for e, _ in cy] == ["2026-09-01", "2026-09-08"] and n == 1 and "count(distinct spot) > 1" in sql
               and "d not in ('2026-10-02')" in sql and n2 is None and [e for e, _ in cy2] == ["2026-09-01", "2026-09-08"])
    # T2 base arms are X1's: credit 39.4 quoted (39.3 at one tick); HOLD closes 17 Nov 14:30 at 7.6 -> 39.3 - 7.7 = 31.6;
    #    HARVEST 16 Nov 09:15 at 15.6 -> 39.3 - 15.7 = 23.6
    e = entry(M, "CONTROL")
    c["T2"] = (e["arms"]["HOLD"]["pnl_points"] == Dec("31.6") and e["arms"]["HOLD"]["exit_ts"] == at(D17, 14, 30)
               and e["arms"]["HARVEST"]["pnl_points"] == Dec("23.6") and e["arms"]["HARVEST"]["exit_ts"] == at(D16, 9, 15)
               and e["arms"]["HOLD"]["short"] == Dec(23950) and e["arms"]["HOLD"]["rupees"] is not None)
    # T3 X4. With the plain decay the harvest comes on 16 Nov; the only later day is expiry day -> no session left.
    #    With a fast decay (12 Nov x0.45): first position harvested 12 Nov 09:15 at 18.1 - 0.5 = 17.6 (<= 19.7) -> 39.3 - 17.7 = 21.6.
    #    Redeployed 13 Nov 10:00 (x0.4): credit 16.0 - 0.6 = 15.4 (15.3 at one tick); harvest line 7.7; 16 Nov (x0.3): 12.1 - 0.5 = 11.6 no;
    #    17 Nov (x0.2): 8.1 - 0.5 = 7.6 yes at 09:15 -> 15.3 - 7.7 = 7.6. One redeployment only.
    fast = {D11: Dec(1), D12: Dec("0.45"), D13: Dec("0.4"), D16: Dec("0.3"), D17: Dec("0.2")}
    x = entry(M, "CONTROL", decay=fast)["arms"]["X4-CAMPAIGN"]
    p1, p2 = x["positions"][0], x["positions"][-1]
    c["T3"] = (e["arms"]["X4-CAMPAIGN"]["redeploy_status"] == "NO_SESSION_LEFT" and len(e["arms"]["X4-CAMPAIGN"]["positions"]) == 1
               and len(x["positions"]) == 2 and x["redeployed"] is True and x["redeploy_day"] == "2026-11-13"
               and p1["exit_ts"] == at(D12, 9, 15) and p1["pnl_points"] == Dec("21.6") and p2["entry_ts"] == at(D13, 10, 0)
               and p2["credit"] == Dec("15.3") and p2["exit_reason"] == "HARVEST" and p2["exit_ts"] == at(D17, 9, 15)
               and p2["pnl_points"] == Dec("7.6") and x["rupees"] == p1["rupees"] + p2["rupees"] and x["losing_redeployment"] is False)
    # T4 X4 never redeploys after a risk exit: 12 Nov x2.1 -> cost 84.1 - 0.5 = 83.6 >= 78.8 -> RISK_EXIT
    bad = {D11: Dec(1), D12: Dec("2.1"), D13: Dec("0.4"), D16: Dec("0.3"), D17: Dec("0.2")}
    r = entry(M, "CONTROL", decay=bad)
    c["T4"] = (r["arms"]["HARVEST"]["exit_reason"] == "RISK_EXIT" and r["arms"]["X4-CAMPAIGN"]["redeploy_status"] == "NOT_HARVESTED"
               and len(r["arms"]["X4-CAMPAIGN"]["positions"]) == 1)
    # T5 R3: the same week under a three-times exit is not stopped (83.6 < 118.2) and runs to the planned exit
    c["T5"] = (r["arms"]["HOLD"]["exit_reason"] == "RISK_EXIT" and r["arms"]["R3-HOLD"]["exit_reason"] == "PLANNED_EXIT"
               and r["arms"]["R3-HOLD"]["exit_ts"] == at(D17, 14, 30) and r["arms"]["R3-HOLD"]["pnl_points"] == Dec("31.6"))
    # T6 X3. WALL entry: wall 24000, short 23950. On 12 Nov the wall is 23900 from the 11:00 row on. Rows are stored 50 s after
    #    their cycle, so at the 11:05 run only the 11:00 row is known (one row: no signal); at the 11:10 run two rows are known ->
    #    signal at 11:10 -> closed at the NEXT cycle, 11:15: cost 32.1 - 0.5 = 31.6 -> 39.3 - 31.7 = 7.6
    drop = lambda d, t: 23900 if (d == D12 and t >= time(11, 0)) or d > D12 else 24000  # noqa: E731
    w = entry(M, "WALL", wall=drop)
    once = lambda d, t: 23900 if (d == D12 and t == time(11, 0)) else 24000  # noqa: E731
    gappy = lambda d, t: None if (d == D12 and t == time(11, 5)) else drop(d, t)  # noqa: E731
    w1, w2 = entry(M, "WALL", wall=once), entry(M, "WALL", wall=gappy)
    c["T6"] = (w["arms"]["X3-HOLD"]["exit_reason"] == "SIGNAL_EXIT" and w["arms"]["X3-HOLD"]["signal_ts"] == at(D12, 11, 10)
               and w["arms"]["X3-HOLD"]["exit_ts"] == at(D12, 11, 15) and w["arms"]["X3-HOLD"]["pnl_points"] == Dec("7.6")
               and w["arms"]["HOLD"]["exit_reason"] == "PLANNED_EXIT"                      # the base arm does not see the signal
               and w1["arms"]["X3-HOLD"]["exit_reason"] == "PLANNED_EXIT" and w1["wall_signal_cycles"] == 0   # one row is not a move
               and w2["arms"]["X3-HOLD"]["signal_ts"] == at(D12, 11, 15))              # a missing row is skipped, not read as a move
    # T7 a wall that was never above the short gives no signal (CONTROL short 23950, wall 23900 all week)
    low = entry(M, "CONTROL", wall=lambda d, t: 23900)
    c["T7"] = low["wall_signal_cycles"] == 0 and low["arms"]["X3-HOLD"]["exit_reason"] == "PLANNED_EXIT"
    # T8 WALL entry skips with a reason; a week with no wall history has no X3 arm
    c["T8"] = (entry(M, "WALL", wall=lambda d, t: 24300)["status"] == "SPOT_NOT_ABOVE_WALL"
               and entry(M, "WALL", wall=lambda d, t: None)["status"] == "NO_WALL_KNOWN"
               and "X3-HOLD" not in entry(M, "CONTROL", wall=lambda d, t: None)["arms"])
    return c


MUTANTS = {
    "M1 redeploys after a risk exit": (("    if first[\"exit_reason\"] == \"HARVEST\":\n        later", "    if first[\"status\"] == \"CLOSED\":\n        later"), ["T4"]),
    "M2 redeploys on expiry day": (("        later = [d for d in days if d > first[\"exit_ts\"].date() and d != dx]", "        later = [d for d in days if d > first[\"exit_ts\"].date()]"), ["T3"]),
    "M3 redeploys the same day": (("        later = [d for d in days if d > first[\"exit_ts\"].date() and d != dx]", "        later = [d for d in days if d >= first[\"exit_ts\"].date() and d != dx]"), ["T3"]),
    "M4 the second position is held, not harvested": (("H.simulate(legs2, cy2, policy(d1, dx, True), SLIP)", "H.simulate(legs2, cy2, policy(d1, dx, False), SLIP)"), ["T3"]),
    "M5 a wall row not yet stored is used": (("    return [w for t, stored, w in rows if stored <= known_by]", "    return [w for t, stored, w in rows if t <= known_by]"), ["T6"]),
    "M6 one wall row is enough": (("WALL_ROWS_NEEDED = 2", "WALL_ROWS_NEEDED = 1"), ["T6"]),
    "M7 a wall never above the short still signals": (("            c[\"exit_signal\"] = (was_above and len(known) >= WALL_ROWS_NEEDED", "            c[\"exit_signal\"] = (len(known) >= WALL_ROWS_NEEDED"), ["T7"]),
    "M8 the wide exit is the same as the base": (("RISK_WIDE = D(\"3\")", "RISK_WIDE = D(\"2\")"), ["T5"]),
    "M10 closed days are not excluded": (("    not_closed = f\"and d not in ({', '.join(repr(x) for x in closed)})\" if closed else \"\"", "    not_closed = \"\""), ["T1"]),
    "M11 the spot-movement test is dropped": (("having count(distinct spot) > 1", "having count(*) > 1"), ["T1"]),
}


def main() -> int:
    res = cells(load())
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        assert SRC.count(old) == 1, f"{name}: anchor count {SRC.count(old)}"
        try:
            r = cells(load(SRC.replace(old, new)))
            hit = [c for c in named if not r[c]]
        except (Exception, SystemExit) as e:
            hit = [type(e).__name__]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != len(MUTANTS):
        print(f"X4 X3 RUNNER FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"X4 X3 RUNNER PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
