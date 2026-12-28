#!/usr/bin/env python3
"""DIM-1R: does DIM-1's one lead, P9, stand against the engine's own two doubts? File only. EXPLORATORY.

The definition is docs/research/s110/meridian_trade_DIM1R_p9_recheck_v0.1_FOR_FREEZE_2026-12-28.md. This file builds what
that text defines and nothing else. It grades ONE reading, P9 (the index's place in its ten-session range), with
run_dim1.py's own functions, on run_dim1.py's own four input files, and refuses to run if the text, run_dim1.py or any
input is not the registered one. It names no new reading, so it cannot find a new lead: it can only leave P9 standing or
weaken it.

Four lines, fixed before the run:
  L1  WEEKS DEALT    whole calendar weeks are dealt, not single days. Alone: at most MATCH of DEALS deals as strong
  L2  EACH SIDE      P9 graded inside put sales only and inside call sales only: all four D below zero, each MIN_POINTS or more
  L3  THIRDS         each index's days cut in three by date: all six D below zero
  L4  A WEEK OUT     every calendar week left out in turn: D below zero on both indices and strength MIN_POINTS or more

  python3 run_dim1r.py
"""
from __future__ import annotations

import os
import random
import sys
from datetime import date

import run_dim1 as D

ENGINE = os.path.dirname(os.path.abspath(__file__))
VERSION = "DIM1R-v1 (definition v0.1)"
DEFINITION = "meridian_trade_DIM1R_p9_recheck_v0.1_FOR_FREEZE_2026-12-28.md"
DEFINITION_SHA256 = "26fef42aa1a266f80c8b7d9f9629a1d0a608acc15072a28c522e4b245c005dbf"
DIM1_SHA256 = "ebe5ef0b3f58ea24beacb4544bf67af3ef46422513d3ae3899516962d6a4f2ae"
READING_ID = "P9"
DEALS, SEED, MATCH = 1000, 20261228, 10
MIN_POINTS = 5.0                                                 # the size DIM-1 asked of a lead
MIN_SIDE_DAYS = 4                                                # a D formed on fewer days than this a side is not formed
DIM1_D = {"NIFTY": -29.0, "SENSEX": -25.8}                       # DIM-1's own figures for P9 alone (register addendum 125)
SIDES = ("PUT", "CALL")
SYMBOLS = D.SYMBOLS


def week_of(day: str) -> tuple:
    """The calendar week of a day: the block that is dealt whole. The same for both indices."""
    return tuple(date.fromisoformat(day).isocalendar()[:2])


def week_deal(classes: dict, rng) -> dict:
    """day -> the day whose outcomes it is given, or None. Whole calendar weeks change places; inside the week dealt to it,
    a day takes the day of its own class (sessions left on NIFTY, on SENSEX), in date order where a class has two days."""
    weeks = {}
    for d in sorted(classes):
        weeks.setdefault(week_of(d), []).append(d)
    names = sorted(weeks)
    to = names[:]
    rng.shuffle(to)
    out = {}
    for w, w2 in zip(names, to):
        src = {}
        for d2 in weeks[w2]:
            src.setdefault(classes[d2], []).append(d2)
        seen = {}
        for d in weeks[w]:
            k = seen.get(classes[d], 0)
            seen[classes[d]] = k + 1
            got = src.get(classes[d], [])
            out[d] = got[k] if k < len(got) else None
    return out


def bad_deal(p: dict, classes: dict) -> int:
    """Faults in one deal: a day missing from it, a day given a day of another class, a week whose days go to two weeks,
    two weeks sent to one week, or one day given to two days."""
    bad = int(set(p) != set(classes))
    to, given = {}, [v for v in p.values() if v is not None]
    for d, v in p.items():
        if v is None:
            continue
        bad += classes.get(v) != classes[d]
        to.setdefault(week_of(d), set()).add(week_of(v))
    bad += sum(len(t) > 1 for t in to.values())
    firsts = [next(iter(t)) for t in to.values()]
    return bad + (len(firsts) != len(set(firsts))) + (len(given) != len(set(given)))


def cells_for(items: list, sales: list, src: dict) -> dict:
    """{group: [upper sales, upper stopped, lower sales, lower stopped]} for one day's graded sales, each taking the outcome
    of the sale of the same time and side in src; a sale with no such outcome is left out."""
    cells = {}
    for i, g, hl in items:
        st = src.get((sales[i]["hm"], sales[i]["side"]))
        if st is None:
            continue
        c = cells.setdefault(g, [0, 0, 0, 0])
        k = 0 if hl == "H" else 2
        c[k] += 1
        c[k + 1] += st
    return cells


def add(into: dict, cells: dict) -> None:
    for g, c in cells.items():
        x = into.setdefault(g, [0, 0, 0, 0])
        for k in range(4):
            x[k] += c[k]


def d_under(fr: dict, sales: list, stop_at: dict, mapping: dict, cache: dict, days=None):
    """D with each day's sales given the outcomes of the day the mapping names. days: only these days, if given."""
    whole = {}
    for d, items in fr["by_day"].items():
        if days is not None and d not in days:
            continue
        d2 = mapping.get(d)
        if d2 is None:
            continue
        if (d, d2) not in cache:
            cache[(d, d2)] = cells_for(items, sales, stop_at.get(d2, {}))
        add(whole, cache[(d, d2)])
    return D.d_of(whole)


def side_days(fr: dict, days=None) -> tuple:
    """(days in the lower half, days in the upper half) a D draws on."""
    lo, hi = set(), set()
    for d, items in fr["by_day"].items():
        if days is not None and d not in days:
            continue
        for _, _, hl in items:
            (hi if hl == "H" else lo).add(d)
    return len(lo), len(hi)


def formed(d, fr: dict, days=None):
    """D, or None where either half draws on fewer than MIN_SIDE_DAYS days."""
    return d if d is not None and min(side_days(fr, days)) >= MIN_SIDE_DAYS else None


def thirds_of(days: list) -> list:
    """The days in date order, cut in three: the first parts take the odd days."""
    days = sorted(days)
    n = len(days)
    a, b = (n + 2) // 3, (n + 2) // 3 + (n + 1) // 3
    return [set(days[:a]), set(days[a:b]), set(days[b:])]


def build(data: dict, deals: int = DEALS, seed: int = SEED) -> dict:
    """data: {index: {"sales": [...], "table": {(day, hm): row}}}. P9 on the four lines."""
    reading = next(r for r in D.READINGS if r[0] == READING_ID)
    classes = D.classes_of(data)
    rng = random.Random(seed)
    perms = [week_deal(classes, rng) for _ in range(deals)]
    same = {d: d for d in classes}
    weeks = sorted({week_of(d) for d in classes})
    res = {"deals": deals, "weeks": len(weeks), "days": len(classes), "unequal": 0, "moved": 0, "bad_deal": 0,
           "dropped": sum(sum(v is None for v in p.values()) for p in perms) / float(deals) if deals else 0.0}
    for p in perms:
        res["bad_deal"] += bad_deal(p, classes)
    part = {}
    for sym in SYMBOLS:
        sales = data[sym]["sales"]
        rows = [data[sym]["table"].get((s["day"], s["hm"])) for s in sales]
        known = D.seen(sales)
        stop_at = {}
        for s in sales:
            stop_at.setdefault(s["day"], {})[(s["hm"], s["side"])] = int(s["stopped"])
        flipped = [dict(s, stopped=not s["stopped"], rupees=-s["rupees"]) for s in sales]
        x = {"sales": sales, "stop_at": stop_at, "pass": {}, "side": {}}
        for name, beside in D.PASSES:
            fr = D.frame(reading, sales, known, rows, beside)
            cache = {}
            obs = d_under(fr, sales, stop_at, same, cache)
            res["unequal"] += obs != D.direct_d(fr, sales)
            res["moved"] += D.frame(reading, flipped, D.seen(flipped), rows, beside)["lab"] != fr["lab"]
            x["pass"][name] = {"fr": fr, "obs": obs, "deals": [d_under(fr, sales, stop_at, p, cache) for p in perms]}
        fr = x["pass"]["ALONE"]["fr"]
        days = sorted(fr["by_day"])
        x["thirds"] = [formed(d_under(fr, sales, stop_at, same, {}, t), fr, t) for t in thirds_of(days)]
        x["out"] = {}
        for w in weeks:
            keep = {d for d in days if week_of(d) != w}
            x["out"][w] = formed(d_under(fr, sales, stop_at, same, {}, keep), fr, keep)
        for side in SIDES:
            idx = [i for i, s in enumerate(sales) if s["side"] == side]
            sub = [sales[i] for i in idx]
            fs = D.frame(reading, sub, [known[i] for i in idx], [rows[i] for i in idx], False)
            x["side"][side] = {"d": formed(D.direct_d(fs, sub), fs), "days": side_days(fs), "n": sum(v is not None for v in fs["lab"])}
        up = [s["side"] for s, v in zip(sales, fr["lab"]) if v == "H"]
        x["puts_in_upper"] = 100.0 * up.count("PUT") / len(up) if up else None
        part[sym] = x
    res["part"] = part
    res["weeks_list"] = weeks
    for name, _ in D.PASSES:
        s_obs = D.strength(part["NIFTY"]["pass"][name]["obs"], part["SENSEX"]["pass"][name]["obs"])
        s_deal = [D.strength(part["NIFTY"]["pass"][name]["deals"][k], part["SENSEX"]["pass"][name]["deals"][k]) for k in range(deals)]
        res[name] = {"strength": s_obs, "matched": sum(1 for v in s_deal if v >= s_obs) if s_obs > 0 else deals}
    return res


def judge(res: dict) -> dict:
    """The four lines, each True or False, and what failed."""
    p = res["part"]
    sides = [p[sym]["side"][side]["d"] for sym in SYMBOLS for side in SIDES]
    thirds = [v for sym in SYMBOLS for v in p[sym]["thirds"]]
    out_ok = True
    for w in res["weeks_list"]:
        dn, ds = p["NIFTY"]["out"][w], p["SENSEX"]["out"][w]
        out_ok = out_ok and dn is not None and ds is not None and dn < 0 and ds < 0 and D.strength(dn, ds) >= MIN_POINTS
    lines = {"L1": res["ALONE"]["strength"] > 0 and res["ALONE"]["matched"] <= MATCH,
             "L2": all(v is not None and v < 0 and abs(v) >= MIN_POINTS for v in sides),
             "L3": all(v is not None and v < 0 for v in thirds),
             "L4": out_ok}
    return lines


def f1(x) -> str:
    return "     -" if x is None else f"{x:>+6.1f}"


def report(res: dict, lines: dict) -> None:
    p = res["part"]
    print(f"\nD is the share stopped, upper half of P9 less lower, in points. DIM-1 found it below zero on both indices. {res['days']} market days in {res['weeks']} calendar weeks.")
    print("\n================ L1  WEEKS DEALT")
    for name, _ in D.PASSES:
        print(f"   {name:<17} D {f1(p['NIFTY']['pass'][name]['obs'])} NIFTY, {f1(p['SENSEX']['pass'][name]['obs'])} SENSEX   strength {res[name]['strength']:.1f}   "
              f"deals as strong {res[name]['matched']} of {res['deals']}" + ("" if name == "ALONE" else "   (shown, not judged)"))
    print(f"   days without a day of their class in the week dealt to them, a deal, on average: {res['dropped']:.1f} of {res['days']}")
    print(f"   line: alone, at most {MATCH} of {res['deals']}: {'HOLDS' if lines['L1'] else 'FAILS'}")
    print("\n================ L2  EACH SIDE ALONE")
    for sym in SYMBOLS:
        print("   " + f"{sym:<6} " + "   ".join(f"{side.lower()} sales D {f1(p[sym]['side'][side]['d'])} (sales {p[sym]['side'][side]['n']}, days {p[sym]['side'][side]['days'][0]} | {p[sym]['side'][side]['days'][1]})"
                                                  for side in SIDES) + f"   put sales in P9's upper half: {p[sym]['puts_in_upper']:.0f} %")
    print(f"   line: all four below zero and {MIN_POINTS:.0f} points or more: {'HOLDS' if lines['L2'] else 'FAILS'}")
    print("\n================ L3  THIRDS OF THE WINDOW, by date")
    for sym in SYMBOLS:
        print(f"   {sym:<6} early {f1(p[sym]['thirds'][0])}   middle {f1(p[sym]['thirds'][1])}   late {f1(p[sym]['thirds'][2])}")
    print(f"   line: all six below zero: {'HOLDS' if lines['L3'] else 'FAILS'}")
    print("\n================ L4  ONE CALENDAR WEEK LEFT OUT")
    for w in res["weeks_list"]:
        print(f"   without {w[0]}-W{w[1]:02d}   D {f1(p['NIFTY']['out'][w])} NIFTY, {f1(p['SENSEX']['out'][w])} SENSEX")
    print(f"   line: every row below zero on both and {MIN_POINTS:.0f} points or more: {'HOLDS' if lines['L4'] else 'FAILS'}")
    failed = [k for k in ("L1", "L2", "L3", "L4") if not lines[k]]
    print("\n================ VERDICT")
    print("   P9 STANDS on the four lines" if not failed else "   P9 IS WEAKENED: fails " + ", ".join(failed))


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", DEFINITION)
    ok = os.path.exists(text) and D.sha_of(text) == DEFINITION_SHA256
    print(f"{VERSION}. EXPLORATORY: the thirteen used weeks. File only. Definition sha256 {'matches' if ok else 'DOES NOT MATCH'}.")
    same = D.sha_of(os.path.join(ENGINE, "run_dim1.py")) == DIM1_SHA256
    print(f"   run_dim1.py is the registered one: {'YES' if same else 'NO'}")
    ok = ok and same
    data = {}
    for sym in SYMBOLS:
        paths = {"sales": os.path.join(D.SALES_DIR, f"ET1-{sym}-sales.csv"), "table": os.path.join(D.TABLE_DIR, f"READ2-S1-{sym}.jsonl")}
        for kind, path in paths.items():
            same = os.path.exists(path) and D.sha_of(path) == D.INPUTS[sym][kind]
            print(f"   {sym} {kind} file is the registered one: {'YES' if same else 'NO'}")
            ok = ok and same
        if ok:
            data[sym] = {"sales": D.load_sales(paths["sales"]), "table": D.load_table(paths["table"])}
    if not ok:
        print("   SOMETHING IS NOT THE REGISTERED FILE: nothing was joined")
        return 1
    res = build(data)
    lines = judge(res)
    report(res, lines)
    print("\n================ CHECKS")
    again = all(round(res["part"][sym]["pass"]["ALONE"]["obs"], 1) == DIM1_D[sym] for sym in SYMBOLS)
    print(f"   P9 alone reads as DIM-1 printed it ({DIM1_D['NIFTY']:+.1f} NIFTY, {DIM1_D['SENSEX']:+.1f} SENSEX): {'YES' if again else 'NO'}")
    print(f"   D with no day moved equals D worked straight from the sales, both passes, both indices: {'YES' if res['unequal'] == 0 else 'NO'}")
    print(f"   every deal moves whole calendar weeks, and a day takes only a day of its own class: {'YES' if res['bad_deal'] == 0 else 'NO'}")
    print(f"   no label moves when every outcome is turned over: {'YES' if res['moved'] == 0 else 'NO'}")
    good = again and res["unequal"] == 0 and res["bad_deal"] == 0 and res["moved"] == 0
    print(f"   {'all checks pass' if good else 'A CHECK FAILED: the lines above are not to be used'}")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
