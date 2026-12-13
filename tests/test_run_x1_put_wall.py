#!/usr/bin/env python3
"""Cells and mutants for run_x1_put_wall.py (S110 X1). No database: the reader is a fake built from a small world.

    python3 tests/test_run_x1_put_wall.py
"""

from __future__ import annotations

import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
SRC = (REPO / "run_x1_put_wall.py").read_text(encoding="utf-8")
UTC = timezone.utc
IST = timezone(timedelta(hours=5, minutes=30))
EXP, D0, DX = "2026-11-17", date(2026, 11, 11), date(2026, 11, 17)
DAYS = [date(2026, 11, 11), date(2026, 11, 12), date(2026, 11, 13), date(2026, 11, 16), date(2026, 11, 17)]
STRIKES = [23500 + 50 * i for i in range(21)]


def load(src=SRC):
    m = types.ModuleType("x1_under_test")
    m.__file__ = str(REPO / "run_x1_put_wall.py")
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    return m


def iso(dt):
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")


def world(wall_rows=None, spot=24210.0, history_days=None, price=None, store_lag_s=360):
    """A fake reader. Chain runs every 5 minutes 09:15..15:25 on each cycle day, stamped :06 past the grid point.
    A put's bid is max(0.5, strike - spot + 300) x decay(day), ask = bid + 0.1: simple, monotone in strike, decaying by day.
    Board history rows are stamped like the run and stored `store_lag_s` later (about six minutes, as before 2026-10-26)."""
    history_days = history_days or {EXP: DAYS, "2026-11-24": [date(2026, 11, 18), date(2026, 11, 19)]}
    wall_rows = wall_rows if wall_rows is not None else {time(9, 45): 24000, time(9, 50): 24000, time(9, 55): 23900, time(10, 0): 23900}
    decay = {d: Dec(1) - Dec("0.2") * i for i, d in enumerate(DAYS)}
    price = price or (lambda d, t, k: max(Dec("0.5"), (Dec(k) - Dec(str(spot)) + 300) * decay[d]))
    calls = []

    def runs_of(d):
        t = datetime.combine(d, time(9, 15, 6), IST)
        while t.time() < time(15, 30):
            yield t
            t += timedelta(minutes=5)

    def read(sql):
        calls.append(sql)
        if "with h as" in sql:
            return [{"expiry": e, "day": d.isoformat()} for e, ds in history_days.items() for d in ds]
        if "expiry_contract_stop" in sql:
            return [{"stop": "15:30:00", "close": "15:40:00"}]
        if "contract_lot_sizes" in sql:
            return [{"lot_size": 65}]
        if "trade_charge_rates" in sql:
            return [{"item": "BROKERAGE_PER_ORDER", "exchange": "ALL", "rate": "20", "valid_from": "2026-12-12"},
                    {"item": "STT_SELL", "exchange": "ALL", "rate": "0.0015", "valid_from": "2026-12-12"}]
        if "select distinct strike" in sql:
            return [{"strike": float(k)} for k in STRIKES]
        day = date.fromisoformat(sql.split("ts >= '")[1][:10])
        if "gex_cycle_history" in sql and "created_at" in sql:
            return [{"ts": iso(datetime.combine(day, t, IST) + timedelta(seconds=6)), "put_wall_strike": w, "pin_leader_strike": 24200.0,
                     "created_at": iso(datetime.combine(day, t, IST) + timedelta(seconds=6 + store_lag_s)), "run_id": "g"}
                    for t, w in wall_rows.items()] if day == D0 else []
        if "gex_cycle_history" in sql:
            return [{"ts": iso(datetime.combine(D0, t, IST)), "put_wall_strike": w} for t, w in wall_rows.items()]
        if "group by 1, 2" in sql:
            return [{"run_id": t.strftime("r%d%H%M"), "ts": iso(t), "spot": spot} for t in runs_of(day)]
        want = [Dec(x.strip()) for x in sql.split("strike in (")[1].split(")")[0].split(",")]
        return [{"run_id": t.strftime("r%d%H%M"), "strike": float(k), "option_type": "PE", "bid": float(price(day, t, k)),
                 "ask": float(price(day, t, k) + Dec("0.1"))} for t in runs_of(day) for k in want]
    read.calls = calls
    return read


def cells(M) -> dict:
    c = {}
    # X1 cycles: complete and unreserved only. The second cycle's expiry day (24 Nov) is not in the data; a cycle running
    #    into a reserved NIFTY day (27 Nov) is dropped whole.
    cy = M.cycles_of("NIFTY", world())
    res = M.cycles_of("NIFTY", world(history_days={EXP: DAYS, "2026-12-01": [date(2026, 11, 25), date(2026, 11, 26), date(2026, 11, 27), date(2026, 12, 1)]}))
    c["X1"] = cy == [(EXP, DAYS)] and res == [(EXP, DAYS)]
    # X2 the wall as known at entry (A-1). Rows are stored 6 minutes late: at the 10:00:06 run the 09:55 row (stored 10:01:06) and the
    #    10:00 row are not known yet; the 09:50 row (stored 09:56:06) is. So the wall is 24000, not 23900.
    rd = world()
    r = M.run_cycle("NIFTY", EXP, DAYS, rd)
    fast = M.run_cycle("NIFTY", EXP, DAYS, world(store_lag_s=50))        # stored 50 s late: the 09:55 row is known -> 23900
    c["X2"] = r["wall"] == Dec(24000) and r["wall_row_ts"].astimezone(IST).strftime("%H:%M") == "09:50" and fast["wall"] == Dec(23900)
    # X3 strikes (A-2), spot 24210: WALL short strictly below 24000 -> 23950, long 23950 - 242.1 -> 23700;
    #    CONTROL short at or below 23967.9 -> 23950 as well here, so use the arms' own fields
    w, k = r["arms"]["WALL-HOLD-slip0"], r["arms"]["CONTROL-HOLD-slip0"]
    c["X3"] = (w["short"], w["long"], k["short"], k["long"]) == (Dec(23950), Dec(23700), Dec(23950), Dec(23700)) \
        and fast["arms"]["WALL-HOLD-slip0"]["short"] == Dec(23850) and r["wall_distance_pct"] == Dec("0.867") and r["lot_size"] == 65
    # X4 the ledger end to end, by hand. Entry 11 Nov 10:00, decay 1.0: short 23950 bid 40.0, long 23700 ask 0.6 -> credit 39.4.
    #    HOLD closes 17 Nov 14:30, decay 0.2: short ask 8.1, long bid 0.5 -> cost 7.6 -> pnl 31.8 points.
    #    HARVEST: cost <= 19.7. 12 Nov (0.8): 32.1 - 0.5 = 31.6; 13 Nov (0.6): 24.1 - 0.5 = 23.6; 16 Nov (0.4): 16.1 - 0.5 = 15.6 -> first cycle 16 Nov 09:15.
    hv = r["arms"]["WALL-HARVEST-slip0"]
    one = r["arms"]["WALL-HOLD-slip0.05"]
    c["X4"] = (w["status"] == "CLOSED" and w["entry_ts"] == datetime.combine(D0, time(10, 0), IST) and w["credit"] == Dec("39.4")
               and w["exit_reason"] == "PLANNED_EXIT" and w["exit_ts"] == datetime.combine(DX, time(14, 30), IST) and w["pnl_points"] == Dec("31.8")
               and hv["exit_reason"] == "HARVEST" and hv["exit_ts"] == datetime.combine(date(2026, 11, 16), time(9, 15), IST)
               and hv["pnl_points"] == Dec("23.8") and w["max_loss_points"] == Dec("210.6") and w["pnl_rupees"] == Dec("2067.0")
               and one["pnl_points"] == Dec("31.6") and one["exit_ts"] == w["exit_ts"] and len(r["arms"]) == 12)
    # X5 charges reach the result: 4 orders x Rs 20, STT on the two sells (39.95 x 65 x 0.0015, 0.45 x 65 x 0.0015 at one tick)
    #    WALL-HOLD at slip 0: sells 40.0 and 0.5 -> STT (40.0 + 0.5) x 65 x 0.0015 = 3.94875; total 83.94875
    c["X5"] = w["charges_rupees"] == Dec("83.94875") and w["pnl_rupees_after_charges"] == Dec("1983.05125") \
        and r["charge_rates_read_on"] == ["2026-12-12"]
    # X6 skips are states, with a reason: no wall known by entry; spot not above the wall
    c["X6"] = (M.run_cycle("NIFTY", EXP, DAYS, world(wall_rows={time(9, 58): 24000}))["status"] == "SKIPPED_NO_WALL_KNOWN"
               and M.run_cycle("NIFTY", EXP, DAYS, world(wall_rows={time(9, 45): 24300}))["status"] == "SKIPPED_SPOT_NOT_ABOVE_WALL"
               and M.run_cycle("NIFTY", EXP, DAYS, world(wall_rows={time(9, 45): 24210}))["status"] == "SKIPPED_SPOT_NOT_ABOVE_WALL")
    # X7 the wall's later changes are recorded but never used: a wall that collapses at 10:00 changes no strike
    c["X7"] = [x[1] for x in r["wall_changes"]] == [24000, 23900] and r["arms"]["WALL-HOLD-slip0"]["short"] == Dec(23950)
    # X8 the frozen numbers, and read-only
    low = SRC.lower()
    c["X8"] = (M.ENTRY_AT == time(10, 0) and M.ENTRY_UNTIL == time(10, 30) and M.EXIT_AT == time(14, 30) and M.CONTROL_DISTANCE == Dec("0.01")
               and M.WIDTH == Dec("0.01") and M.HARVEST_AT == Dec("0.5") and M.RISK_AT == Dec(2)
               and all(q.lstrip().lower().startswith(("select", "with")) for q in rd.calls)
               and not any(x in low for x in ("insert into", "update public", "delete from", "supabase", "requests")))
    return c


MUTANTS = {
    "M1 a wall row stored after the entry is used": (("    known = [r for r in rows if RS.ts(r[\"created_at\"]) <= known_by]", "    known = rows"), ["X2"]),
    "M2 the wall row is chosen by storage order, not cycle time": (("    r = max(known, key=lambda r: RS.ts(r[\"ts\"]))", "    r = min(known, key=lambda r: RS.ts(r[\"ts\"]))"), ["X7", "X2"]),
    "M3 the short is allowed on the wall": (("H.pick_put_spread(listed, spot, w[\"wall\"], WIDTH, strict=True)", "H.pick_put_spread(listed, spot, w[\"wall\"], WIDTH, strict=False)"), ["X3"]),
    "M4 a cycle with a reserved day is kept": (("        except SystemExit:\n            continue\n", "        except SystemExit:\n            pass\n"), ["X1"]),
    "M5 a cycle without its expiry day is kept": (("        if date.fromisoformat(expiry) not in days:", "        if False:"), ["X1"]),
    "M6 the planned exit is at the session end": (("\"exit_at\": ist(dx, EXIT_AT)", "\"exit_at\": ist(dx, LAST_EXIT)"), ["X4"]),
    "M7 spot at or below the wall still trades": (("    if not spot > w[\"wall\"]:", "    if False:"), ["X6"]),
    "M8 charges are left out of the result": (("\"pnl_rupees_after_charges\": r[\"pnl\"] * lot - ch[\"total\"]", "\"pnl_rupees_after_charges\": r[\"pnl\"] * lot"), ["X5"]),
    "M9 the wrong lot size reaches rupees": (("\"pnl_rupees\": r[\"pnl\"] * lot,", "\"pnl_rupees\": r[\"pnl\"],"), ["X4"]),
    "M10 the control ignores its distance": (("spot * (1 - CONTROL_DISTANCE)", "spot"), ["X3"]),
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
        print(f"X1 RUNNER FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"X1 RUNNER PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
