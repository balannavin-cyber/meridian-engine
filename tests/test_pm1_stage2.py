#!/usr/bin/env python3
"""PM-1 stage 2: the comparison.

Rule 0 -- what each cell would catch:
  T1  a reading is given the wrong state (direction not turned for a call spread, skew used on expiry day, a median
      tie put in A, a missing source given a state)
  T2  a lead is granted below the thresholds, with under 8 positions, on one index only, in opposite directions, or
      when one expiry week carries it
  T3  the chance reference is not reproducible, does not shuffle, or the verdict ignores it
  T4  the accounting, the split of question 3 or the pair rule of question 4 is wrong
  T5  an observation is lost or doubled in the join; an end of session without a quote gets an outcome; EOS not split
"""
from __future__ import annotations

import sys
import types
from datetime import timedelta
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_pm1_stage0 as PM  # noqa: E402
import run_pm1_stage2 as S  # noqa: E402

SRC = (REPO / "run_pm1_stage2.py").read_text(encoding="utf-8")
TC = T1.TC


def mk(n, mw, ihv, name="R1", state="A", kind="P50", weeks=13, start=0, ihv_r=None):
    """n observations of one state: the first `mw` of them MUCH WORSE; weeks cycle."""
    return [{"pos": start + i, "kind": kind, "week": f"w{(start + i) % weeks}", "side": "PUT", "mw": int(i < mw), "ihv": ihv, "ihv_r": ihv if ihv_r is None else ihv_r,
             "rd": {name: state}} for i in range(n)]


def cells(mod=None) -> list:
    M = mod or S
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def t1():
        board = {"status": "OK", "wall_cover": "UNCOVERED", "wall_move_entry": "TOWARD", "corridor": "EDGE", "flip_dist_pct": 0.4}
        candle = {"status": "OK", "f45_today": "AGAINST", "f45_today_band": "75-85", "c75_wick": True, "pday_strike": "INSIDE", "pday_through": False, "pday_wall": "TOGETHER",
                  "f45_entry_vs_lean": "OPPOSE"}
        a = {"status": "OK", "v2_net_sign": "NEG", "gamma_r": 0.2, "breadth_regime": "BULLISH", "fut_state": "SHORT_BUILD",
             "states": {"H10": "ABOVE", "H11": "HIGHER", "B_PREV": "UP", "B_RET5": "DOWN", "H6": "RISING"}}
        r2 = {"wall_oi_since_entry": "UP", "wall_iv_since_entry": "DOWN", "skew_now": 1.5, "skew_chg_entry": -0.1, "rules_vs_position": "OTHER SIDE"}
        p = M.readings("PUT", "P50", {"E1": 0.3}, board, candle, a, r2, {"conc_top1_v2": 0.14})
        c = M.readings("CALL", "XD", {}, board, candle, a, r2, {})
        e = M.readings("PUT", "P50", {}, {"status": "BEFORE", "wall_cover": "COVERED"}, {"status": "NO_SESSION", "f45_today": "SUPPORTS"}, dict(a, status="LATE"), {}, {})
        want_p = {"R1": "B", "R2": 0.2, "R3": 0.14, "R4": "B", "R5": "A", "R6": "B", "R7": "A", "R8": "A", "R9": "B", "R10": 1.5, "R11": "B", "R12": "A", "R13": "B",
                  "R14": "A", "R15": "B", "R16": "A", "R17": "B", "R18": "A", "R19": "B", "R20": "A", "C1": "B", "C2": "A", "C3": "A", "C4": "B", "C5": "B", "C6": "A",
                  "pair_ii": "B", "E1": 0.3}
        rows = [{"kind": "P50", "rd": {"E1": v}} for v in (1.0, 2.0, 2.0, 3.0)] + [{"kind": "GB", "rd": {"E1": 9.0}}, {"kind": "P50", "rd": {"E1": None}}]
        M.cut_numbers(rows)
        L = {"side": "CALL", "credit_r": Dec("1000"), "ts": [T1.ENTRY + timedelta(minutes=5 * k) for k in range(8)], "vals": [Dec(k * 10) for k in range(8)]}
        o = {"ts": L["ts"][7], "value": Dec("70"), "share": 0.07, "premium_left": Dec("900"), "room": Dec("1100"), "night_ahead": True}
        ec = M.econ_of(L, o, 20100.0, 20400.0, 150.0)
        ok = (p == want_p and all(c[k] == v for k, v in {"R7": "B", "R14": "B", "R15": "A", "R16": "B", "R17": "A", "R18": "B", "R10": None, "R11": None, "R4": "B"}.items())
              and all(e[k] is None for k in ("R1", "R2", "R4", "R12", "R16", "R17", "C1", "C2", "C4")) and M.readings("PUT", "P50", {}, dict(board, flip_dist_pct=0), {}, {}, {}, {})["R7"] is None
              and M.readings("PUT", "P50", {}, {}, dict(candle, f45_today_band="50-75"), {}, {}, {})["C2"] == "B"
              and [r["rd"]["E1"] for r in rows] == ["B", "B", "B", "A", "B", None]
              and ec["E2"] == "A" and abs(ec["E3"] - 900 / 1100) < 1e-12 and abs(ec["E4"] - 2.0) < 1e-12 and ec["E5"] == "A"
              and M.econ_of(L, dict(o, ts=L["ts"][2], value=Dec("20")), 20100.0, 20400.0, None)["E4"] is None
              and M.econ_of(L, dict(o, ts=L["ts"][2], value=Dec("20")), 20100.0, 20400.0, 150.0)["E2"] is None
              and M.econ_of(dict(L, side="PUT"), o, 20100.0, 20400.0, 150.0)["E4"] == -2.0)
        return ok, "states turned for a call spread; no skew on expiry day; a tie at the median is B; a missing source has no state"
    cell("T1", t1)

    def t2():
        A, B = mk(10, 5, 0.0), mk(10, 3, 0.0, state="B", start=100)               # MW 50 % against 30 %: exactly 20 points
        near = mk(12, 9, 0.0), mk(12, 1, 0.0, state="B", start=100)                # a wide gap that no single week carries
        one_week = [dict(r, week="w0") if r["mw"] else r for r in mk(12, 9, 0.0)]  # the adverse cases all in one week
        idx = lambda a, b: {"NIFTY": a[0] + a[1], "SENSEX": b[0] + b[1]}
        flip = (mk(12, 1, 0.0), mk(12, 9, 0.0, state="B", start=100))
        ihv = (mk(12, 0, -30.0), mk(12, 0, -5.0, state="B", start=100))
        ok = (M.passes(A, B) == {("MW", 1)} and M.passes(mk(10, 5, 0.0), mk(10, 4, 0.0, state="B", start=100)) == set()
              and M.passes(mk(20, 10, 0.0), mk(20, 7, 0.0, state="B", start=100)) == set() and M.passes(mk(12, 0, -27.0), mk(12, 0, -5.0, state="B", start=100)) == set()
              and M.passes(mk(7, 7, 0.0), mk(20, 0, 0.0, state="B", start=100)) == set() and M.passes(*ihv) == {("IHV", 1)} and M.robust(*ihv) == {("IHV", 1)}
              and M.passes(mk(10, 0, -29.9), mk(10, 0, -5.0, state="B", start=100)) == set() and M.passes(B, A) == {("MW", -1)}
              and M.robust(*near) == {("MW", 1)} and M.robust(one_week, B) == set() and M.passes(one_week, B) == {("MW", 1)}
              and M.label_cell(idx(near, near), "P50", "R1")["label"] == "LEAD BOTH" and M.label_cell(idx(near, flip), "P50", "R1")["label"] == "LEAD ONE"
              and M.label_cell(idx(near, (mk(12, 4, 0.0), mk(12, 4, 0.0, state="B", start=100))), "P50", "R1")["label"] == "LEAD ONE"
              and M.label_cell(idx(near, flip), "P50", "R1")["both"] == set() and M.label_cell(idx(near, near), "P50", "R1")["both"] == {("MW", 1)}
              and M.label_cell(idx(near, ihv), "P50", "R1")["label"] == "LEAD ONE"
              and M.label_cell(idx((mk(3, 3, 0.0), B), (mk(3, 3, 0.0), B)), "P50", "R1")["label"] == "INSUFFICIENT"
              and M.label_cell(idx((mk(9, 4, 0.0), B), (mk(3, 3, 0.0), B)), "P50", "R1")["label"] == "NO LEAD"
              and M.label_cell(idx(near, near), "GB", "R1")["label"] == "INSUFFICIENT")
        return ok, "20 points or 25 of credit, 8 positions a state, the same criterion and direction in both indices, any one week left out"
    cell("T2", t2)

    def t3():
        def world(seed_rows):
            out = {}
            for sym in ("NIFTY", "SENSEX"):
                rows = mk(20, 20, -60.0, name="R4", kind="P25") + mk(20, 0, 10.0, name="R4", state="B", kind="P25", start=100)
                for i, r in enumerate(rows):
                    r["rd"]["R5"] = "A" if i % 2 else "B"
                out[sym] = rows
            return out
        w = world(0)
        real = [c for c in M.grid(w) if c["label"] == "LEAD BOTH"]
        sp = M.shuffled_counts(w, 30, 7)
        loud = {}                                                  # two far outliers an index: a shuffle often puts both in one state
        for sym in ("NIFTY", "SENSEX"):
            rows = mk(10, 0, 0.0, name="R4", kind="P25") + mk(10, 0, 0.0, name="R4", state="B", kind="P25", start=100)
            rows[0]["ihv"], rows[1]["ihv"] = -9000.0, -9000.0
            loud[sym] = rows
        s1, s2, s3 = M.shuffled_counts(loud, 40, 7), M.shuffled_counts(loud, 40, 7), M.shuffled_counts(loud, 40, 8)
        rep = "\n".join(M.report(w, M.grid(w), sp))
        flat = {sym: [dict(r, mw=0, ihv=0.0) for r in rows] for sym, rows in w.items()}
        ok = (len(real) == 1 and real[0]["name"] == "R4" and real[0]["kind"] == "P25" and s1 == s2 and len(s1) == 40 and max(s1) == 1 and 0 < sum(s1) < 40 and s1 != s3 and sum(sp) == 0 and len(sp) == 30
              and "real 1 of 279" in rep and "MORE both-index leads" in rep and M.pct95(list(range(100))) == 95 and M.pct95([0] * 19 + [5]) == 5
              and "NO MORE THAN CHANCE" in "\n".join(M.report(flat, M.grid(flat), [0, 0, 1])) and "NO MORE THAN CHANCE" in "\n".join(M.report(w, M.grid(w), [1] * 20)) and len(M.grid(w)) == 279)
        return ok, "a planted reading is the one lead; the shuffles are reproducible and lose it; the verdict follows the 95th percentile"
    cell("T3", t3)

    def t4():
        adv = [{"ihv_r": -500.0}, {"ihv_r": 200.0}, {"ihv_r": -100.0}, {"ihv_r": 0.0}]
        acc = M.accounting(adv)
        rows = []
        for h, base in (("A", 0), ("B", 1000)):
            for r in mk(10, 6, 0.0, name="R4", start=base) + mk(10, 1, 0.0, name="R4", state="B", start=base + 100):
                r["rd"]["E4"] = h
                rows.append(r)
        one_half = [dict(r, mw=0) if r["rd"]["E4"] == "B" else r for r in rows]
        pr = []
        for x, y, n, mw in (("A", "A", 10, 7), ("A", "B", 10, 0), ("B", "A", 10, 0), ("B", "B", 10, 4)):
            for r in mk(n, mw, 0.0, name="R4", state=x, start=len(pr) * 10):
                r["rd"]["C4"] = y
                pr.append(r)
        t = M.pair_table(pr, "P50", "R4", "C4")
        solo = ([dict(r, rd=dict(r["rd"], C4="A")) for r in mk(10, 9, 0.0, name="R4")] + [dict(r, rd=dict(r["rd"], C4="B")) for r in mk(10, 1, 0.0, name="R4", start=30)]
                + [dict(r, rd=dict(r["rd"], C4="B" if i % 2 else "A")) for i, r in enumerate(mk(20, 1, 0.0, name="R4", state="B", start=60))])
        ok = (acc == {"n": 4, "avoided": 600.0, "given_up": 200.0, "net": 400.0}
              and M.adds_within_halves(rows, "P50", "R4") == {("MW", 1)} and M.adds_within_halves(one_half, "P50", "R4") == set()
              and len(t["cells"]["AA"]) == 10 and t["n"] == 40 and t["adds"] is True and M.pair_table(solo, "P50", "R4", "C4")["adds"] is False)
        return ok, "net is losses avoided less profit given up; question 3 needs both halves; a pair adds only what neither reading earns alone"
    cell("T4", t4)

    def t5():
        pl, cl, cyc = T1.setup(drop={(TC.D1, hm): [(pl0["strike"], "PE") for pl0 in T1.setup()[0]] for hm in ("15:00", "15:05", "15:10", "15:15")})
        store = {"positions": [T2.pos(pl, cyc, method="WALL"), T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")], "rates": [[k[0], k[1], v] for k, v in TC.RATES.items()]}
        rates = {(i, e): v for i, e, v in store["rates"]}
        obs = [(n, o) for n, p in enumerate(store["positions"]) if p["method"] == "DELTA-0.30" for o in PM.observations(PM.life(p, rates))["obs"]]
        mom = lambda n, o: {"pos": n, "kind": o["kind"], "ts": o["ts"].isoformat()}
        p1 = {"rows": [{"moment": mom(n, o), "board": {"status": "OK", "wall_cover": "COVERED"}, "candle": {}} for n, o in obs]}
        p2c = {"rows": [{"moment": mom(n, o), "rules_vs_position": "SAME SIDE"} for n, o in obs], "moments": []}
        p2a = {"moments": [{"week": TC.EXP, "ts": o["ts"].isoformat(), "status": "OK", "expected_move_pts": 150.0, "v2_net_sign": "POS"} for n, o in obs]}
        r = M.build("NIFTY", store, p1, p2a, p2c)
        short = dict(p1, rows=p1["rows"][1:])
        r2 = M.build("NIFTY", store, short, p2a, p2c)
        fresh = [o for n, o in obs if o["cls"] is not None]
        eos = [x for x in r["rows"] if x["kind"].startswith("EOS")]
        chk = dict(M.checks({"NIFTY": r}))
        ok = (len(obs) > 6 and len(r["rows"]) == len(fresh) and r["no_quote"] == len(obs) - len(fresh) >= 1 and r["unmatched"] == 0 and r2["unmatched"] == 1
              and all(x["pos"] in (1, 2) for x in r["rows"]) and eos and all(x["kind"] in ("EOS-1", "EOS-2") for x in eos) and not any(x["kind"] == "EOS" for x in r["rows"])
              and all(x["rd"]["R4"] == "A" and x["rd"]["R19"] == "A" and x["rd"]["R1"] == "A" for x in r["rows"])
              and all(abs(x["ihv"] - x["ihv_r"] / float(PM.life(store["positions"][x["pos"]], rates)["credit_r"]) * 100) < 1e-9 for x in r["rows"])
              and chk["NIFTY: every stage 0 observation is matched to its stage 1 rows"] and chk["NIFTY: no position twice in one point type"]
              and not dict(M.checks({"NIFTY": r2}))["NIFTY: every stage 0 observation is matched to its stage 1 rows"]
              and not chk["NIFTY: the positions' totals by side equal stage 0's record"])
        return ok, "every observation joined once; no outcome without a fresh quote; EOS by sessions left; a lost row fails the check"
    cell("T5", t5)
    return res


MUTANTS = [
    ("a call spread is read like a put spread", '        return "A" if side == "PUT" else "B"\n    if value in down:', '        return "A"\n    if value in down:', "T1"),
    ("the flip side is not turned for a call spread", '("A" if (fd > 0) == (side == "PUT") else "B")', '("A" if fd > 0 else "B")', "T1"),
    ("skew is used on the expiry day", '        "R10": None if xd else row2b.get("skew_now"),', '        "R10": row2b.get("skew_now"),', "T1"),
    ("a tie at the median is put in A", 'r["rd"][name] = None if v is None else ("A" if v > med else "B")', 'r["rd"][name] = None if v is None else ("A" if v >= med else "B")', "T1"),
    ("a late gamma reading keeps its sign", '        "R1": ab(m2a.get("v2_net_sign") if m2a.get("status") == "OK" else None, ("POS",), ("NEG",)),', '        "R1": ab(m2a.get("v2_net_sign"), ("POS",), ("NEG",)),', "T1"),
    ("a board before its first day gives wall cover", '        "R4": ab(board.get("wall_cover") if ok_b else None, ("COVERED",), ("UNCOVERED",)),', '        "R4": ab(board.get("wall_cover"), ("COVERED",), ("UNCOVERED",)),', "T1"),
    ("distance is not signed by side", "    sign = 1 if L[\"side\"] == \"PUT\" else -1\n    C = float", "    sign = 1\n    C = float", "T1"),
    ("the MW threshold is 15 points", "MW_GAP, IHV_GAP, MIN_POS = 20.0, 25.0, 8", "MW_GAP, IHV_GAP, MIN_POS = 15.0, 25.0, 8", "T2"),
    ("the credit threshold is 20 points", "MW_GAP, IHV_GAP, MIN_POS = 20.0, 25.0, 8", "MW_GAP, IHV_GAP, MIN_POS = 20.0, 20.0, 8", "T2"),
    ("seven positions make a state", "MW_GAP, IHV_GAP, MIN_POS = 20.0, 25.0, 8", "MW_GAP, IHV_GAP, MIN_POS = 20.0, 25.0, 7", "T2"),
    ("no week is left out", "        full &= passes([r for r in A if r[\"week\"] != w], [r for r in B if r[\"week\"] != w])", "        full &= full", "T2"),
    ("opposite directions make a both-index lead", "    both = set.intersection(*(per[s][\"pass\"] for s in syms)) if len(syms) > 1 else set()",
     "    both = {1} if all(per[s][\"pass\"] for s in syms) and len(syms) > 1 else set()", "T2"),
    ("the shuffle does not shuffle", "                rng.shuffle(pairs)\n", "", "T3"),
    ("the seed is ignored", "    rng = random.Random(seed)", "    rng = random.Random()", "T3"),
    ("the verdict ignores the shuffles", '("NO MORE THAN CHANCE" if real <= pct95(shuf) else', '("NO MORE THAN CHANCE" if real <= 0 else', "T3"),
    ("the net adds the profit given up", '"net": avoided - given}', '"net": avoided + given}', "T4"),
    ("one half is enough for question 3", "    return halves[0] & halves[1]", "    return halves[0] | halves[1]", "T4"),
    ("a pair adds even when one reading earns it alone", '"adds": bool(robust(cells["AA"], rest)) and not alone,', '"adds": bool(robust(cells["AA"], rest)),', "T4"),
    ("an end of session without a quote gets an outcome", "            if o[\"cls\"] is None:                                   # an end of session with no fresh quote has no outcome\n                no_quote += 1\n                continue\n", "", "T5"),
    ("EOS is not split by sessions left", '            kind = f"EOS-{o[\'sessions_ahead\']}" if o["kind"] == "EOS" else o["kind"]', '            kind = o["kind"]', "T5"),
    ("an unmatched observation is not counted", "                unmatched += 1\n                continue", "                continue", "T5"),
    ("wall positions are joined too", '        if p["method"] != "DELTA-0.30":\n            continue\n        L = PM.life(p, rates)', "        L = PM.life(p, rates)", "T5"),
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
        mod.__file__ = str(REPO / "run_pm1_stage2.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"PM1-STAGE2 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
