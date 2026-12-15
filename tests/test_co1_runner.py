#!/usr/bin/env python3
"""CO-1 runner (run_co1_overlay.py): the loader, parity with the PA-1b ledger, and the report tables. No network.

Rule 0 -- what each cell would catch:
  R1 the loader keeps strikes outside the band, or columns it does not need, or loses a grid cycle
  R2 P0 through this runner is not PA-1b's BASE on the same positions (parity asserted by comparing the two)
  R3 the full-cohort totals include a position that did not close under all four policies
  R4 a paired difference is taken on a position that never qualified, or with the wrong sign, or the path split is wrong
  R5 the four pre-stated measures are counted on the wrong population
  R6 a two-sided book is given the one-spread margin
"""
from __future__ import annotations

import contextlib
import io
import sys
import tempfile
import types
from datetime import datetime, timedelta, timezone
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import replay_situations as RS  # noqa: E402
import run_pa1_premium as PA  # noqa: E402
import run_pa1b_protect as PB  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
import run_x4_x3 as X4  # noqa: E402
import test_pa1b_protect as W  # noqa: E402  (the fake database of the PA-1b tests)

SRC = (REPO / "run_co1_overlay.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))


def load(src: str):
    mod = types.ModuleType("co1_under_test")
    mod.__dict__.update({"__name__": "co1_under_test", "__file__": str(REPO / "run_co1_overlay.py")})
    exec(compile(src, "run_co1_overlay.py", "exec"), mod.__dict__)
    return mod


def pos(method, quals, rupees, path=None, p0_reason="PLANNED_EXIT", first=None, first_nofloor=None, call_rupees=None, both=False):
    """One hand-made position. rupees: {policy: value or None}; quals: qualified under the primary trigger."""
    arms = {}
    for trig in ("COST", "SPOT"):
        for pol in ("P0", "P1", "P2", "P3"):
            for tag in (("NA",) if pol in ("P0", "P1") else ("FLOOR", "NOFLOOR")):
                fc = None
                if pol == "P2":
                    fc = first if tag == "FLOOR" else first_nofloor
                spreads = [{"kind": "PUT", "n": 1, "rupees": Dec(0)}]
                if pol == "P2" and tag == "FLOOR" and call_rupees is not None:
                    spreads.append({"kind": "CALL", "n": 1, "rupees": Dec(call_rupees)})
                arms[f"{trig}|{pol}|{tag}"] = {"rupees": None if rupees.get(pol) is None else Dec(rupees[pol]), "qualified": quals,
                                               "stopped_first": False, "first_call": fc, "second_call": None, "crossed": False,
                                               "low_value_rupees": Dec(-100), "peak_risk_rupees": Dec(1000),
                                               "both_sides_open": both and pol == "P2", "spreads": spreads,
                                               "put_exit_reason": p0_reason if pol == "P0" else None}
    return {"method": method, "arms": arms, "opportunity": {"COST": {"path": path} if quals else None, "SPOT": None},
            "entry_ts": datetime(2026, 11, 16, 10, 0, tzinfo=IST), "expiry": "2026-11-19"}


TAKEN, FLOORED = {"status": "TAKEN"}, {"status": "REFUSED", "reason": "BELOW_FLOOR"}
BOOK = [
    pos("WALL", True, {"P0": -3000, "P1": -1000, "P2": -2000, "P3": -500}, "A", "RISK_EXIT", TAKEN, TAKEN, 900, both=True),
    pos("WALL", True, {"P0": -3000, "P1": -1200, "P2": -4000, "P3": -2500}, "B", "RISK_EXIT", TAKEN, TAKEN, -1500, both=True),
    pos("WALL", True, {"P0": 2000, "P1": -800, "P2": 2000, "P3": -800}, "C", "PLANNED_EXIT", FLOORED, TAKEN),
    pos("WALL", False, {"P0": 2500, "P1": 2500, "P2": 2500, "P3": 2500}, None, "PLANNED_EXIT"),
    pos("WALL", False, {"P0": -3100, "P1": -3100, "P2": -3100, "P3": -3100}, None, "RISK_EXIT"),
    pos("WALL", True, {"P0": 1000, "P1": 400, "P2": None, "P3": 300}, "A", "PLANNED_EXIT", TAKEN, TAKEN),       # P2 never closed
    pos("DELTA-0.30", True, {"P0": -500, "P1": -700, "P2": -200, "P3": -400}, "C", "PLANNED_EXIT", TAKEN, TAKEN, 300),
]


def cells(m) -> dict:
    c = {}
    world = W.world()
    asked = []

    def read(sql):
        asked.append(sql)
        return world(sql)
    cycles, _ = X4.cycles_of("NIFTY", read)
    expiry, days = cycles[0]
    # R1 the loader: with a 0.5 % band only strikes near the week's spot range survive; bid and ask only; 78 grid cycles
    m.BAND = Dec("0.005")
    data = m.week_data("NIFTY", days, expiry, read)
    runs = [x["run"] for d in days for x in data[d] if x["run"] is not None]
    spots = [Dec(str(r["spot"])) for r in runs]
    lo, hi = min(spots) * Dec("0.995"), max(spots) * Dec("1.005")
    ks = {k for r in runs for (k, _) in r["rows"]}
    rows_sql = [q for q in asked if "strike >=" in q]
    c["R1"] = (all(len(data[d]) == 78 for d in days) and ks and all(lo <= k <= hi for k in ks)
               and len(ks) < 21 and all(set(row) == {"bid", "ask"} for r in runs for row in r["rows"].values())
               and len(rows_sql) == len(days) and all("strike <=" in q for q in rows_sql))
    m.BAND = Dec("0.05")
    # R2 parity with PA-1b's BASE, position by position, through each runner's own code
    data = m.week_data("NIFTY", days, expiry, world)
    stop = PA.stop_ts("NIFTY", expiry, world)
    lot, rates, _ = X1.reference_tables("NIFTY", expiry, world)
    closed = X4.closed_days(world) or []
    before = PB.previous_day("NIFTY", expiry, days[0], closed, world)
    prev_of = {d: (days[i - 1] if i else before) for i, d in enumerate(days)}
    pb_data = {d: PB.day_data("NIFTY", d, expiry, world) for d in days + ([before] if before else [])}
    mkt, n, same = m.Market(expiry, stop), 0, True
    for left in PA.SESSIONS_LEFT:
        e = PA.run_entry("NIFTY", expiry, days, left, stop, world)
        if e["status"] != "OK":
            continue
        for meth in m.METHODS:
            x = e["methods"].get(meth, {})
            if x.get("short") is None or x.get("status") != "OK":
                continue
            pick = {"short": x["short"], "long": x["long"], "width": x["width"]}
            new = m.run_position("NIFTY", expiry, days, meth, pick, e, data, {}, mkt, lot, rates)
            old = PB.run_position("NIFTY", expiry, days, meth, pick, e["cycle_ts"], e["wall"], pb_data, {}, prev_of, stop, lot, rates)
            n += 1
            same = same and new["arms"]["COST|P0|NA"]["rupees"] == old["arms"]["BASE"]["rupees"] and old["arms"]["BASE"]["rupees"] is not None
    c["R2"] = n >= 4 and same
    # R3 totals: the sixth WALL position (P2 never closed) is out of every policy's total
    t = {r["policy"]: r for r in m.totals(BOOK, "COST", True) if r["method"] == "WALL"}
    c["R3"] = (t["P0"]["n"] == 5 and t["P0"]["total"] == Dec(-4600) and t["P1"]["total"] == Dec(-3600)
               and t["P2"]["total"] == Dec(-4600) and t["P3"]["total"] == Dec(-4400) and t["P2"]["both_sides"] == 2 and t["P0"]["both_sides"] == 0)
    # R4 paired, qualified only: P2-P0 over the three qualified with both closed = (+1000) + (-1000) + 0 = 0; P1-P0 includes the fourth qualified
    pr = {(r["pair"], r["path"]): r for r in m.paired(BOOK, "COST", True) if r["method"] == "WALL"}
    c["R4"] = (pr[("P2-P0", "ALL")]["n"] == 3 and pr[("P2-P0", "ALL")]["total"] == Dec(0) and pr[("P2-P0", "ALL")]["improved"] == 1
               and pr[("P2-P0", "ALL")]["worsened"] == 1 and pr[("P2-P0", "B")]["total"] == Dec(-1000)
               and pr[("P1-P0", "ALL")]["n"] == 4 and pr[("P1-P0", "ALL")]["total"] == Dec(2000) + Dec(1800) + Dec(-2800) + Dec(-600)
               and pr[("P3-P1", "A")]["total"] == Dec(500) + Dec(-100) and ("P2-P0", "UNKNOWN") not in pr)
    # R5 the four measures
    ex = m.expectations(BOOK)
    c["R5"] = (ex["e1_risk_exit_positions"] == 3 and ex["e1_overlay_taken_before_stop"] == 2
               and ex["e2_p1_beats_p2"]["WALL"] == (Dec(-3600), Dec(-4600), True)
               and ex["e2_p1_beats_p2"]["DELTA-0.30"] == (Dec(-700), Dec(-200), False)
               and ex["e3_first_calls"] == 3 and ex["e3_first_calls_losing"] == 1
               and ex["e4_proposed"] == 5 and ex["e4_refused_by_floor"] == 1)
    # R6 margin: P2 held both sides in two positions -> NOT MEASURED; P0 gets a figure
    c["R6"] = m.on_margin(t["P2"], 49359) == "NOT MEASURED" and m.on_margin(t["P0"], 49359) == f"{-4600 / (5 * 49359) * 100:.2f} %/pos"
    # R7 the runner runs end to end on the fake database and prints its four measures
    old_psql, RS.psql_json = RS.psql_json, W.world()
    buf, argv = io.StringIO(), sys.argv
    try:
        sys.argv = ["x", "--symbol", "NIFTY", "--out", tempfile.mkdtemp(prefix="co1_test_")]
        with contextlib.redirect_stdout(buf):
            rc = m.main()
    finally:
        RS.psql_json, sys.argv = old_psql, argv
    text = buf.getvalue()
    c["R7"] = rc == 0 and "the four measures stated before the run" in text and "NOT READ" in text and "8 positions" in text
    return c


MUTANTS = {
    "N1 the band is not applied": (("            if k_lo <= k <= k_hi and r[\"run_id\"] in runs:", "            if r[\"run_id\"] in runs:"), ["R1"]),
    "N2 totals take any closed arm": (('and all(arm(p, trig, x, floor)["rupees"] is not None for x in C.POLICIES)]', 'and arm(p, trig, "P0", floor)["rupees"] is not None]'), ["R3"]),
    "N3 paired takes unqualified positions": (('        qs = [p for p in positions if p["method"] == m and arm(p, trig, "P0")["qualified"]]', '        qs = [p for p in positions if p["method"] == m]'), ["R4"]),
    "N4 paired is b - a": (('rows = [arm(p, trig, a, floor)["rupees"] - arm(p, trig, b, floor)["rupees"] for p in qs', 'rows = [arm(p, trig, b, floor)["rupees"] - arm(p, trig, a, floor)["rupees"] for p in qs'), ["R4"]),
    "N5 measure 1 counts every position": (('    risk = [p for p in positions if arm(p, trig, "P0").get("put_exit_reason") == "RISK_EXIT"]', '    risk = list(positions)'), ["R5"]),
    "N6 measure 4 counts the floored run": (('    proposed = [p for p in positions if (arm(p, trig, "P2", False)["first_call"] or {}).get("status") == "TAKEN"]', '    proposed = [p for p in positions if (arm(p, trig, "P2", True)["first_call"] or {}).get("status") == "TAKEN"]'), ["R5"]),
    "N7 a two-sided book gets the one-spread margin": (('    if row["both_sides"]:\n        return "NOT MEASURED"\n', ''), ["R6"]),
    "N8 measure 3 counts winners": (('"e3_first_calls_losing": sum(1 for s in firsts if s["rupees"] < 0)', '"e3_first_calls_losing": sum(1 for s in firsts if s["rupees"] > 0)'), []),
    "N9 the loader keeps open interest": (('"select run_id::text as run_id, strike, option_type, bid, ask from public.option_chain_snapshots "', '"select run_id::text as run_id, strike, option_type, bid, ask, oi from public.option_chain_snapshots "'), []),
}
MUTANTS["N8 measure 3 counts winners"] = (MUTANTS["N8 measure 3 counts winners"][0], ["R5"])
del MUTANTS["N9 the loader keeps open interest"]     # the loader copies bid and ask by name; the SQL column list cannot change what R1 sees


def main() -> int:
    base = cells(load(SRC))
    bad = sorted(k for k, v in base.items() if not v)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        if SRC.count(old) != 1:
            print(f"  ANCHOR {name}: found {SRC.count(old)} times"); continue
        try:
            got = cells(load(SRC.replace(old, new)))
            failed = sorted(k for k, v in got.items() if not v)
        except Exception as e:  # a crash is not a named catch
            failed = [f"crash:{type(e).__name__}"]
        ok = any(k in failed for k in named)
        caught += ok
        print(f"  {'caught' if ok else 'NOT CAUGHT'}: {name} -> {failed}")
    if bad or caught != len(MUTANTS):
        print(f"CO1 RUNNER FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"CO1 RUNNER PASS ({len(base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
