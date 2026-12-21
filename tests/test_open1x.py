#!/usr/bin/env python3
"""OPEN-1X: the OPEN-1 rule on old one-minute bars.

Rule 0 -- what each cell would catch:
  X1  the crossing allowance is not the 75th percentile rounded up to a tick; a made quote is wider than a usable
      quote may be, or has no bid
  X2  the candle sees the 10:00 bar or one before 09:15; a leg is priced from a later minute, or from more than five
      minutes back; sessions left or the day's checkpoints are miscounted
  X3  the verdict departs from the frozen table
  X4  on the same prices this code does not reproduce the baseline's own strikes and results; the wrong expiry is
      taken as the front one; a registered contamination day is traded; green sells calls
"""
from __future__ import annotations

import copy
import re
import sys
import types
from datetime import date, datetime, time, timedelta
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_pm1_stage0 as PM  # noqa: E402
import run_open1x as S  # noqa: E402
from merdian_compute.situations.premium import usable_quote  # noqa: E402

SRC = (REPO / "run_open1x.py").read_text(encoding="utf-8")
TC = T1.TC
IST = T1.IST


def mid(q):
    return (Dec(q["bid"]) + Dec(q["ask"])) / 2


def cells(mod=None) -> list:
    M = mod or S
    M.FROM, M.UNTIL = TC.D1, TC.D3 + timedelta(days=1)
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))
    world, _ = TC.world()
    pl, cl, cyc = T1.setup()
    rates = [[k[0], k[1], v] for k, v in TC.RATES.items()]

    def x1():
        store = {"positions": [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL"), T2.pos(pl, cyc, method="WALL")], "rates": rates}
        wide = copy.deepcopy(store)
        for p in wide["positions"]:
            for r in p["path"]:
                if r[1]:
                    r[3], r[5] = str(Dec(r[2]) + Dec("0.14")), str(Dec(r[4]) + Dec("0.14"))
        part = copy.deepcopy(store)
        for p in part["positions"]:
            for r in p["path"]:
                if r[1]:
                    r[3] = str(Dec(r[2]) + Dec("0.14"))                      # only the sold leg is wide: half the legs at 0.07, half at 0.05
        q1, q2, q3 = M.synth("100", Dec("0.50")), M.synth("2", Dec("0.50")), M.synth("0.05", Dec("0.50"))
        ok = (M.allowance_from(store) == Dec("0.05") and M.allowance_from(wide) == Dec("0.10") and M.allowance_from(part) == Dec("0.10")
              and q1 == {"bid": Dec("99.50"), "ask": Dec("100.50")} and q2 == {"bid": Dec("1.90"), "ask": Dec("2.10")} and q3 == {"bid": Dec("0.05"), "ask": Dec("0.15")}
              and M.synth("100", Dec("0.05")) == {"bid": Dec("99.95"), "ask": Dec("100.05")} and M.synth(None, Dec("0.05")) is None and M.synth("0", Dec("0.05")) is None
              and all(usable_quote(q["bid"], q["ask"])[0] for q in (q1, q2, q3)))
        return ok, "the measured 75th percentile, up to a tick; a made quote is never wider than a usable one and always has a bid"
    cell("X1", x1)

    def x2():
        up = [(time(9, 15 + k) if k < 45 else time(10, 0), 100.0 + k, 101.0 + k, 99.0 + k, 100.5 + k) for k in range(45)]
        trap = up + [(time(10, 0), 1.0, 1.0, 1.0, 1.0), (time(9, 14), 900.0, 900.0, 900.0, 900.0)]
        T = datetime(2025, 6, 10, 11, 0, tzinfo=IST)
        m = lambda k: T + timedelta(minutes=k)
        d = [date(2025, 6, 9), date(2025, 6, 10), date(2025, 6, 11), date(2025, 6, 12), date(2025, 6, 16)]
        cp = M.checkpoints(d[1], time(10, 0))
        ok = (M.candle_bars(up) == {"colour": "GREEN", "n": 45} and M.candle_bars(trap) == {"colour": "GREEN", "n": 45}
              and M.candle_bars([(t, -o, -l, -h, -c) for t, o, h, l, c in up])["colour"] == "RED" and M.candle_bars(up[:29])["colour"] == "NONE"
              and M.candle_bars([(t, 5.0, 6.0, 4.0, 5.0) for t, *_ in up])["colour"] == "NONE"
              and M.candle_bars([(up[0][0], 100.0, 111.0, 99.0, 110.0)] + [(t, 105.0, 106.0, 104.0, 105.0) for t, *_ in up[1:]])["colour"] == "GREEN"
              and M.price_at({m(0): 7, m(-1): 6}, T) == 7 and M.price_at({m(-5): 5, m(-6): 4}, T) == 5 and M.price_at({m(-6): 4}, T) is None
              and M.price_at({m(1): 9}, T) is None and M.price_at({m(-2): 3, m(-4): 2, m(1): 9}, T) == 3
              and M.sessions_left(d, d[1], d[3]) == 2 and M.sessions_left(d, d[3], d[3]) == 0 and M.sessions_left(d, d[0], d[3]) == 3
              and cp[0].time() == time(10, 0) and cp[-1].time() == time(15, 25) and len(cp) == 66 and len(M.checkpoints(d[2], time(9, 0))) == 75
              and M.checkpoints(d[2], time(9, 0))[0].time() == time(9, 15) and M.typ_of("CE") == "CE" and M.typ_of("call") == "CE" and M.typ_of("PE") == "PE"
              and M.label("2025-06-10 10:00") == datetime(2025, 6, 10, 10, 0, tzinfo=IST))
        return ok, "the candle ends before the 10:00 bar; a leg's price is this minute's or one of the five before, never a later one"
    cell("X2", x2)

    def x3():
        v = M.verdict
        two = lambda a, b: {"NIFTY": a, "SENSEX": b}
        ok = (v(two(1, 1), two(80, 80), 95) == "CARRIES" and v(two(1, 1), two(79.9, 99), 99) == "MIXED" and v(two(1, 1), two(99, 99), 94.9) == "MIXED"
              and v(two(1, 0), two(99, 99), 99) == "MIXED" and v(two(0, -5), two(99, 99), 99) == "DOES NOT CARRY" and v(two(5, 5), two(60, 60), 79.9) == "DOES NOT CARRY"
              and v(two(5, -5), two(60, 60), 80) == "MIXED" and v(two(None, 5), two(60, 60), 80).startswith("NO VERDICT") and v(two(5, 5), two(90, 90), None).startswith("NO VERDICT"))
        return ok, "carries only with both gaps positive, 80 on each and 95 together; fails with neither gap positive or under 80 together"
    cell("X3", x3)

    def build(bad_day=None):
        store = {"positions": [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")], "rates": rates}
        asked = []

        def read(sql):
            asked.append(sql)
            if "data_contamination_ranges" in sql:
                return [] if bad_day is None else [{"a": f"{bad_day}T00:00:00+05:30", "b": f"{bad_day}T23:00:00+05:30", "tables": ["hist_option_bars_1m"], "symbols": None}]
            if sql.startswith("/*A*/"):
                out = []
                for d in TC.DAYS:
                    s10 = TC.base_spot(datetime(d.year, d.month, d.day, 10, 0, tzinfo=IST))
                    sgn = -1.0 if d == TC.D2 else 1.0
                    for k in range(46):
                        v = s10 - sgn * (45 - k) * 20
                        out.append({"d": str(d), "hm": (datetime(2000, 1, 1, 9, 15) + timedelta(minutes=k)).strftime("%H:%M"), "open": v, "high": v, "low": v, "close": v})
                return out
            day = date.fromisoformat(re.search(r"trade_date (?:=|>=) date '([0-9-]+)'", sql).group(1))
            if sql.startswith("/*B*/"):
                run = next(c["run"] for c in world[day] if c["cycle_ts"].time() == time(10, 0))
                out = [{"e": e, "strike": str(k), "option_type": typ, "close": str(mid(q) + (0 if e == TC.EXP else 7)), "minute_label": f"{day} 10:00"}
                       for (k, typ), q in run["rows"].items() for e in (TC.EXP, "2026-09-10", "2026-08-27")]
                return out
            want = {(Dec(a), b) for a, b in re.findall(r"strike = ([0-9.]+) and option_type = '(\w+)'", sql)}
            return [{"strike": str(k), "option_type": typ, "close": str(mid(c["run"]["rows"][(k, typ)])), "minute_label": c["cycle_ts"].strftime("%Y-%m-%d %H:%M")}
                    for d in TC.DAYS if d >= day for c in world[d] for (k, typ) in want]
        r = M.build("NIFTY", store, Dec("0.05"), read=read)
        return r, asked, store

    def x4():
        r, asked, store = build()
        rb, _, _ = build(bad_day=TC.D1)
        rt = {(i, e): v for i, e, v in store["rates"]}
        base = {p["side"]: float(PM.life(p, rt)["rupees"]) for p in store["positions"]}
        e1, e2 = r["entries"]
        rnd = {"NIFTY": S.O1.random_sides(r["entries"], 50, 1)}
        lines, v = M.report({"NIFTY": r}, rnd)
        ok = (len(r["entries"]) == 2 and (e1["day"], e1["left"], e1["week"], e1["colour"]) == (TC.D1, 2, TC.EXP, "GREEN") and (e2["day"], e2["left"], e2["colour"]) == (TC.D2, 1, "RED")
              and abs(e1["PUT"]["rupees"] - base["PUT"]) < 1e-9 and abs(e1["CALL"]["rupees"] - base["CALL"]) < 1e-9
              and [p["side"] for p in r["arms"]["OPEN-SIDE"]] == ["PUT", "CALL"] and [p["side"] for p in r["arms"]["MIRROR"]] == ["CALL", "PUT"]
              and r["skipped"].get("sessions left 0") == 1 and r["days"] == 3
              and [e["day"] for e in rb["entries"]] == [TC.D2] and rb["skipped"].get("day in the contamination register") == 1
              and all("<= '10:00'" in q for q in asked if q.startswith("/*A*/")) and not any(re.search(r"\bas t\b", q) for q in asked) and sum(q.startswith("/*C*/") for q in asked) == 2
              and all(f"'{TC.EXP}'" in q for q in asked if q.startswith("/*C*/"))
              and any("VERDICT" in x for x in lines) and "20000" not in "\n".join(lines) and '"spot"' not in M.evidence({"NIFTY": r}, {"NIFTY": Dec("0.05")}, v)
              and dict(M.checks({"NIFTY": r}, rnd))["NIFTY: OPEN-SIDE and MIRROR together are every position at an entry with a colour"]
              and not dict(M.checks({"NIFTY": r}, rnd))["NIFTY: at least 100 positions were built"])
        return ok, "the baseline's own strikes and results to the rupee on the same prices; the front expiry; a contamination day left out"
    cell("X4", x4)
    return res


MUTANTS = [
    ("the allowance is the 25th percentile", "    q = halves[max(0, math.ceil(0.75 * len(halves)) - 1)]", "    q = halves[max(0, math.ceil(0.25 * len(halves)) - 1)]", "X1"),
    ("the allowance is rounded down", '(q / TICK).to_integral_value(rounding="ROUND_CEILING") * TICK', '(q / TICK).to_integral_value(rounding="ROUND_FLOOR") * TICK', "X1"),
    ("a made quote may be wider than a usable one", "    h = min(a, max(SPREAD_ABS_MAX / 2, SPREAD_REL_MAX * c / 2))", "    h = a", "X1"),
    ("a made quote may have no bid", "    bid = max(c - h, TICK)", "    bid = c - h", "X1"),
    ("the 10:00 bar is in the candle", "    xs = [b for b in sorted(bars) if CANDLE_FROM <= b[0] < ENTRY_AT]", "    xs = [b for b in sorted(bars) if CANDLE_FROM <= b[0] <= ENTRY_AT]", "X2"),
    ("bars before 09:15 are in the candle", "    xs = [b for b in sorted(bars) if CANDLE_FROM <= b[0] < ENTRY_AT]", "    xs = [b for b in sorted(bars) if b[0] < ENTRY_AT]", "X2"),
    ("the candle starts at the first bar's close", '"GREEN" if xs[-1][4] > xs[0][1] else "RED"', '"GREEN" if xs[-1][4] > xs[0][4] else "RED"', "X2"),
    ("a leg is priced from a later minute", "        v = minutes.get(T - timedelta(minutes=k))", "        v = minutes.get(T + timedelta(minutes=k))", "X2"),
    ("a leg is priced from ten minutes back", "BACK = 5 ", "BACK = 10 ", "X2"),
    ("the day itself counts as a session left", "    return sum(1 for d in days if day < d <= expiry)", "    return sum(1 for d in days if day <= d <= expiry)", "X2"),
    ("checkpoints run to 15:30", "DAY_FROM, DAY_TO = time(9, 15), time(15, 25)", "DAY_FROM, DAY_TO = time(9, 15), time(15, 30)", "X2"),
    ("carries at 90 together", "and place_both >= 95:", "and place_both >= 90:", "X3"),
    ("carries with one index under 80", "all(p >= 80 for p in place_each.values())", "any(p >= 80 for p in place_each.values())", "X3"),
    ("one positive gap is enough to carry", "    if all(g > 0 for g in gap.values()) and", "    if any(g > 0 for g in gap.values()) and", "X3"),
    ("one failing gap is a failure", "    if all(g <= 0 for g in gap.values()) or place_both < 80:", "    if any(g <= 0 for g in gap.values()) or place_both < 80:", "X3"),
    ("the latest expiry is the front one", "        week = exps[0]", "        week = exps[-1]", "X4"),
    ("an expired series is the front one", "        exps = sorted({r[\"e\"] for r in rows if date.fromisoformat(r[\"e\"]) >= day})", "        exps = sorted({r[\"e\"] for r in rows})", "X4"),
    ("a contamination day is traded", "        if day in bad:\n            skipped[\"day in the contamination register\"] += 1\n            continue\n", "", "X4"),
    ("the allowance is doubled in the path", "            s = synth(price_at(legs_min.get((short, typ), {}), T), a)", "            s = synth(price_at(legs_min.get((short, typ), {}), T), 3 * a)", "X4"),
    ("the entry is priced a bar early", "        at10 = next((b[4] for b in spot[day] if b[0] == ENTRY_AT), None)", "        at10 = next((b[4] for b in spot[day] if b[0] == time(9, 30)), None)", "X4"),
    ("a column is named t, which the reader's own wrapper uses", "'YYYY-MM-DD HH24:MI') as minute_label from public.hist_option_bars_1m \"\n                    f\"where instrument_id = '{iid}' and trade_date = date",
     "'YYYY-MM-DD HH24:MI') as t from public.hist_option_bars_1m \"\n                    f\"where instrument_id = '{iid}' and trade_date = date", "X4"),
    ("the lot is not the index's", 'LOT = {"NIFTY": 75, "SENSEX": 20}', 'LOT = {"NIFTY": 50, "SENSEX": 20}', "X4"),
]


def main() -> int:
    base = cells()
    for name, ok, note in base:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for label, old, new, cell_name in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  BAD MUTANT (anchor count {SRC.count(old)}): {label}")
            continue
        mod = types.ModuleType("mutant")
        mod.__file__ = str(REPO / "run_open1x.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"OPEN1X {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
