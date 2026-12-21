#!/usr/bin/env python3
"""PM-1 stage 2: does any reading known at an observation separate the observations after which holding turned out
badly from the rest? EXPLORATORY: used weeks. Reads no database.

The frozen definition is docs/research/s110/meridian_trade_PM1_stage2_v0.6_FOR_FREEZE_2026-12-21.md (operator,
2026-12-21 07:14 IST: "freeze"). It uses only the six stage 1 files registered in register addendum 80 (their sha256
is checked here before anything is joined) and stage 0's outcomes, rebuilt from the stored paths by the stage 0 code.

A lead is a reason to test forward. It is not a finding and not a rule. Nothing here is an exit instruction.

Choices the frozen text leaves to the build, made before any outcome was joined (register addendum 81):
  C6 and pair (iii) use the previous day's candle level, as C4 and C5 do.
  Pair (ii) is the stored reading "first 45 minutes of the entry day against the entry's lean": AGREE against OPPOSE.
  E2 compares the value at the observation with the value at the checkpoint 30 minutes earlier.
  "Still so with any one expiry week left out": the same criterion, the same direction and 8 positions a state.

  python3 -u run_pm1_stage2.py
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
from collections import Counter
from datetime import datetime, timedelta
from statistics import mean, median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_pm1_stage0 as PM  # noqa: E402

VERSION = "PM1-STAGE2-v1 (definition v0.6)"
DEFINITION_SHA256 = "60e410e86a9076748df90217cc9dae6ace6234a30e4b4e212cc6eb39364785ff"
REGISTERED = {                                                   # register addendum 80
    "NIFTY": {"S1A": "3def1d0ff0f7585ba710a7b5cad0b37dfc00e1b9b0fe480afffbe5c142e427ed", "S1B": "dd1eff59ec91b7df58e465c99ed01848435152353a60a9c0b070a19a6ea824dc",
              "S1C": "01daf74578e5f33791c31d572b2228a5b0f298b3c3d37774ee33262482cce1db"},
    "SENSEX": {"S1A": "ec6965d345d7d4e2da7bbcb7dee901d5ff8236ae7ea88081ff911e89f2899d6f", "S1B": "c56f77a0bbe1ea3e2e5cbc4c2b1c03275a29361d4ab88cd67bc767f5105446fe",
               "S1C": "c6de6f3cb1824c8dfb8c90406e86555e07c480978624fc33ea24b64cdc6d0189"}}
KINDS = ("P25", "P50", "P75", "GB", "Z", "XD", "EOS-3", "EOS-2", "EOS-1")
MW_GAP, IHV_GAP, MIN_POS = 20.0, 25.0, 8                         # points of MW share; points of credit; distinct positions a state
SHUFFLES, SEED = 200, 20261221
STRONG = ("75-85", "85-95", ">=95")
UP_FUT = ("LONG_BUILD", "SHORT_COVER")
DOWN_FUT = ("SHORT_BUILD", "LONG_UNWIND")
ECON = ("E1", "E2", "E3", "E4", "E5")
BOARD = tuple(f"R{i}" for i in range(1, 21)) + tuple(f"C{i}" for i in range(1, 7))
NAMES = {"E1": "value as a share of the credit (high / low)", "E2": "value over the last 30 minutes (rose / not)", "E3": "premium left over room to the stop (high / low)",
         "E4": "distance to the sold strike in expected moves (far / near)", "E5": "a night lies ahead (yes / no)",
         "R1": "net gamma sign (POS / NEG)", "R2": "net over gross gamma (high / low)", "R3": "top strike's share of gamma (high / low)",
         "R4": "wall cover of the sold strike (COVERED / UNCOVERED)", "R5": "position-side wall since entry (TOWARD / not)", "R6": "corridor (middle / edge or outside)",
         "R7": "flip level (safe side / not)", "R8": "open interest at the wall since entry (UP / DOWN)", "R9": "volatility at the wall since entry (UP / DOWN)",
         "R10": "skew at the sold strike (high / low)", "R11": "skew since entry (rose / not)", "R12": "implied against realised (ABOVE / BELOW)",
         "R13": "VIX against the previous close (LOWER / HIGHER)", "R14": "price against the previous close (with / against)", "R15": "five-session return (with / against)",
         "R16": "breadth regime (with / against)", "R17": "futures, four cases (with / against)", "R18": "basis change (with / against)",
         "R19": "entry rules: SAME SIDE / other or no trade", "R20": "entry rules: OTHER SIDE / same or no trade",
         "C1": "first 45 minutes today (SUPPORTS / AGAINST)", "C2": "first 45 minutes strongly against (yes / no)", "C3": "last 75-minute candle is a wick candle (yes / no)",
         "C4": "sold strike against the previous day's level (BEYOND / INSIDE)", "C5": "previous day's level traded through (yes / no)",
         "C6": "candle level and wall (TOGETHER / APART)"}
NUMERIC = ("E1", "E3", "E4", "R2", "R3", "R10")


# ------------------------------------------------------------------ the readings of one observation
def ab(value, a, b):
    """'A' if value is in a, 'B' if in b, else None. a and b are tuples of states."""
    return "A" if value in a else "B" if value in b else None


def with_side(side: str, value, up: tuple, down: tuple):
    """'A' when the reading leans the position's way: up for a put spread, down for a call spread."""
    if value in up:
        return "A" if side == "PUT" else "B"
    if value in down:
        return "B" if side == "PUT" else "A"
    return None


def readings(side: str, kind: str, econ: dict, board: dict, candle: dict, m2a: dict, row2b: dict, mo2b: dict) -> dict:
    """{ID: 'A' | 'B' | None | a number (the NUMERIC ones, cut at the median later)}. Every source dict may be empty."""
    st = (m2a.get("states") or {}) if m2a.get("status") == "OK" else {}
    ok_b = board.get("status") == "OK"
    xd = kind == "XD"
    fd = board.get("flip_dist_pct") if ok_b else None
    out = dict(econ)
    out.update({
        "R1": ab(m2a.get("v2_net_sign") if m2a.get("status") == "OK" else None, ("POS",), ("NEG",)),
        "R2": m2a.get("gamma_r") if m2a.get("status") == "OK" else None,
        "R3": mo2b.get("conc_top1_v2"),
        "R4": ab(board.get("wall_cover") if ok_b else None, ("COVERED",), ("UNCOVERED",)),
        "R5": ab(board.get("wall_move_entry") if ok_b else None, ("TOWARD",), ("SAME", "AWAY")),
        "R6": ab(board.get("corridor") if ok_b else None, ("MIDDLE",), ("EDGE", "OUTSIDE")),
        "R7": None if fd is None or fd == 0 else ("A" if (fd > 0) == (side == "PUT") else "B"),
        "R8": ab(row2b.get("wall_oi_since_entry"), ("UP",), ("DOWN",)),
        "R9": ab(row2b.get("wall_iv_since_entry"), ("UP",), ("DOWN",)),
        "R10": None if xd else row2b.get("skew_now"),
        "R11": None if xd or row2b.get("skew_chg_entry") is None else ("A" if row2b["skew_chg_entry"] > 0 else "B"),
        "R12": ab(st.get("H10"), ("ABOVE",), ("BELOW",)),
        "R13": ab(st.get("H11"), ("LOWER",), ("HIGHER",)),
        "R14": with_side(side, st.get("B_PREV"), ("UP",), ("DOWN",)),
        "R15": with_side(side, st.get("B_RET5"), ("UP",), ("DOWN",)),
        "R16": with_side(side, m2a.get("breadth_regime") if m2a.get("status") == "OK" else None, ("BULLISH",), ("BEARISH",)),
        "R17": with_side(side, m2a.get("fut_state") if m2a.get("status") == "OK" else None, UP_FUT, DOWN_FUT),
        "R18": with_side(side, st.get("H6"), ("RISING",), ("FALLING",)),
        "R19": ab(row2b.get("rules_vs_position"), ("SAME SIDE",), ("OTHER SIDE", "NO TRADE")),
        "R20": ab(row2b.get("rules_vs_position"), ("OTHER SIDE",), ("SAME SIDE", "NO TRADE")),
    })
    ok_c = candle.get("status") == "OK"
    f45 = candle.get("f45_today") if ok_c else None
    out.update({
        "C1": ab(f45, ("SUPPORTS",), ("AGAINST",)),
        "C2": None if f45 not in ("SUPPORTS", "AGAINST") else ("A" if f45 == "AGAINST" and candle.get("f45_today_band") in STRONG else "B"),
        "C3": None if not ok_c or candle.get("c75_wick") is None else ("A" if candle["c75_wick"] else "B"),
        "C4": ab(candle.get("pday_strike") if ok_c else None, ("BEYOND",), ("INSIDE",)),
        "C5": None if not ok_c or candle.get("pday_through") is None else ("A" if candle["pday_through"] else "B"),
        "C6": ab(candle.get("pday_wall") if ok_c else None, ("TOGETHER",), ("APART",)),
        "pair_ii": ab(candle.get("f45_entry_vs_lean") if ok_c else None, ("AGREE",), ("OPPOSE",)),
    })
    return out


def econ_of(L: dict, o: dict, spot, short: float, em_pts) -> dict:
    """E1 to E5 for one stage 0 observation. Numbers stay numbers here."""
    sign = 1 if L["side"] == "PUT" else -1
    C = float(L["credit_r"])
    then = o["ts"] - timedelta(minutes=30)
    v_then = next((v for t, v in zip(L["ts"], L["vals"]) if t == then), None)
    room = float(o["room"])
    return {"E1": o["share"], "E2": None if v_then is None else ("A" if float(o["value"]) > float(v_then) else "B"),
            "E3": float(o["premium_left"]) / room if room > 0 else None,
            "E4": sign * (float(spot) - short) / float(em_pts) if spot is not None and em_pts else None,
            "E5": "A" if o["night_ahead"] else "B", "_C": C}


def cut_numbers(rows: list) -> None:
    """In place: each NUMERIC reading becomes 'A' (above that index's median for the point type) or 'B' (at or below)."""
    for kind in {r["kind"] for r in rows}:
        ks = [r for r in rows if r["kind"] == kind]
        for name in NUMERIC:
            xs = [r["rd"][name] for r in ks if r["rd"].get(name) is not None]
            med = median(xs) if xs else None
            for r in ks:
                v = r["rd"].get(name)
                r.setdefault("num", {})[name] = v
                r["rd"][name] = None if v is None else ("A" if v > med else "B")


# ------------------------------------------------------------------ the label
def stats(rows: list) -> tuple:
    return (100.0 * sum(r["mw"] for r in rows) / len(rows), mean(r["ihv"] for r in rows)) if rows else (None, None)


def passes(A: list, B: list) -> set:
    """{('MW', sign), ('IHV', sign)} for the criteria met with 8 positions a state. sign +1: A is the worse state."""
    if len(A) < MIN_POS or len(B) < MIN_POS:
        return set()
    (ma, ia), (mb, ib) = stats(A), stats(B)
    out = set()
    if abs(ma - mb) >= MW_GAP:
        out.add(("MW", 1 if ma > mb else -1))
    if abs(ia - ib) >= IHV_GAP:
        out.add(("IHV", 1 if ia < ib else -1))
    return out


def robust(A: list, B: list) -> set:
    """The criteria that pass on all weeks and still pass, same direction, with any one expiry week left out."""
    full = passes(A, B)
    for w in {r["week"] for r in A + B}:
        if not full:
            break
        full &= passes([r for r in A if r["week"] != w], [r for r in B if r["week"] != w])
    return full


def split(rows: list, name: str) -> tuple:
    return [r for r in rows if r["rd"].get(name) == "A"], [r for r in rows if r["rd"].get(name) == "B"]


def label_cell(by_index: dict, kind: str, name: str) -> dict:
    """by_index: {symbol: rows}. The label of one reading at one point type, over both indices."""
    per = {}
    for sym, rows in by_index.items():
        A, B = split(rows[kind] if isinstance(rows, dict) else [r for r in rows if r["kind"] == kind], name)
        per[sym] = {"A": A, "B": B, "pass": robust(A, B), "thin": len(A) < MIN_POS or len(B) < MIN_POS}
    syms = list(per)
    both = set.intersection(*(per[s]["pass"] for s in syms)) if len(syms) > 1 else set()
    if both:
        lab = "LEAD BOTH"
    elif any(per[s]["pass"] for s in syms):
        lab = "LEAD ONE"
    elif all(per[s]["thin"] for s in syms):
        lab = "INSUFFICIENT"
    else:
        lab = "NO LEAD"
    return {"kind": kind, "name": name, "label": lab, "per": per, "both": both}


def grid(by_index: dict, names=ECON + BOARD) -> list:
    by_kind = {sym: {k: [r for r in rows if r["kind"] == k] for k in KINDS} for sym, rows in by_index.items()}
    return [label_cell(by_kind, k, n) for k in KINDS for n in names]


def shuffled_counts(by_index: dict, n: int = SHUFFLES, seed: int = SEED, ones: list = None) -> list:
    """The count of LEAD BOTH cells when the outcomes are shuffled among the observations of one index and point type.
    ones: if a list is given, the LEAD ONE count of each shuffle is appended to it (for information; no verdict uses it)."""
    rng = random.Random(seed)
    counts = []
    for _ in range(n):
        fake = {}
        for sym, rows in by_index.items():
            out = []
            for kind in KINDS:
                ks = [r for r in rows if r["kind"] == kind]
                pairs = [(r["mw"], r["ihv"]) for r in ks]
                rng.shuffle(pairs)
                out += [dict(r, mw=p[0], ihv=p[1]) for r, p in zip(ks, pairs)]
            fake[sym] = out
        g = grid(fake)
        counts.append(sum(c["label"] == "LEAD BOTH" for c in g))
        if ones is not None:
            ones.append(sum(c["label"] == "LEAD ONE" for c in g))
    return counts


def pct95(xs: list):
    s = sorted(xs)
    return s[min(len(s) - 1, int(0.95 * len(s)))]


def accounting(adverse: list) -> dict:
    """Had every position in the adverse state been closed at the observation (rupees; each position once)."""
    avoided = -sum(r["ihv_r"] for r in adverse if r["ihv_r"] < 0)
    given = sum(r["ihv_r"] for r in adverse if r["ihv_r"] > 0)
    return {"n": len(adverse), "avoided": avoided, "given_up": given, "net": avoided - given}


# ------------------------------------------------------------------ questions 3 and 4
def adds_within_halves(rows: list, kind: str, name: str):
    """Question 3: the criteria a reading meets inside BOTH halves of the pre-set split on E4, in the same direction."""
    ks = [r for r in rows if r["kind"] == kind and r["rd"].get("E4") in ("A", "B")]
    halves = [passes(*split([r for r in ks if r["rd"]["E4"] == h], name)) for h in ("A", "B")]
    return halves[0] & halves[1]


def pair_table(rows: list, kind: str, x: str, y: str) -> dict:
    """Question 4: the two-by-two of readings x and y, and whether the both-A cell adds what neither does alone."""
    ks = [r for r in rows if r["kind"] == kind and r["rd"].get(x) in ("A", "B") and r["rd"].get(y) in ("A", "B")]
    cells = {a + b: [r for r in ks if r["rd"][x] == a and r["rd"][y] == b] for a in "AB" for b in "AB"}
    rest = [r for r in ks if not (r["rd"][x] == "A" and r["rd"][y] == "A")]
    alone = robust(*split(ks, x)) or robust(*split(ks, y))
    return {"cells": cells, "adds": bool(robust(cells["AA"], rest)) and not alone, "n": len(ks)}


# ------------------------------------------------------------------ build (files only)
def build(symbol: str, store: dict, p1: dict, p2a: dict, p2c: dict) -> dict:
    rates = {(i, e): v for i, e, v in store["rates"]}
    b1 = {(r["moment"]["pos"], r["moment"]["kind"], r["moment"]["ts"]): r for r in p1["rows"]}
    b2c = {(r["moment"]["pos"], r["moment"]["kind"], r["moment"]["ts"]): r for r in p2c["rows"]}
    m2a = {(x["week"], x["ts"]): x for x in p2a["moments"]}
    m2c = {(x["week"], x["ts"]): x for x in p2c["moments"]}
    rows, lives, no_quote, unmatched = [], [], 0, 0
    for n, p in enumerate(store["positions"]):
        if p["method"] != "DELTA-0.30":
            continue
        L = PM.life(p, rates)
        if L is None:
            continue
        lives.append(L)
        spots = dict(L["spots"])
        for o in PM.observations(L)["obs"]:
            key = (n, o["kind"], o["ts"].isoformat())
            if key not in b1 or key not in b2c:
                unmatched += 1
                continue
            if o["cls"] is None:                                   # an end of session with no fresh quote has no outcome
                no_quote += 1
                continue
            kind = f"EOS-{o['sessions_ahead']}" if o["kind"] == "EOS" else o["kind"]
            a = m2a.get((p["week"], o["ts"].isoformat())) or {}
            econ = econ_of(L, o, spots.get(o["ts"]), float(p["short"]), a.get("expected_move_pts") if a.get("status") == "OK" else None)
            C = econ.pop("_C")
            rd = readings(p["side"], o["kind"], econ, b1[key]["board"], b1[key]["candle"], a, b2c[key], m2c.get((p["week"], o["ts"].isoformat())) or {})
            rows.append({"pos": n, "kind": kind, "week": p["week"], "side": p["side"], "left": int(p["cohort"]), "mw": int(o["cls"] == "MUCH_WORSE"),
                         "ihv": float(o["ihv"]) / C * 100, "ihv_r": float(o["ihv"]), "rd": rd})
    cut_numbers(rows)
    return {"symbol": symbol, "rows": rows, "lives": lives, "no_quote": no_quote, "unmatched": unmatched, "expected": len(p1["rows"])}


# ------------------------------------------------------------------ report
def f1(x) -> str:
    return "   -" if x is None else f"{x:6.1f}"


def line_of(c: dict) -> list:
    out = []
    for sym, d in c["per"].items():
        (ma, ia), (mb, ib) = stats(d["A"]), stats(d["B"])
        out.append(f"      {sym:<6} A n {len(d['A']):>3} MW {f1(ma)}% IHV {f1(ia)} | B n {len(d['B']):>3} MW {f1(mb)}% IHV {f1(ib)} | "
                   + (", ".join(f"{k} {'A worse' if s > 0 else 'B worse'}" for k, s in sorted(d["pass"])) or ("thin" if d["thin"] else "no lead")))
    return out


def report(by_index: dict, cells: list, shuf: list, ones: list = None) -> list:
    Lr = []
    for sym, rows in by_index.items():
        Lr.append(f"{sym}: observations with an outcome {len(rows)}; by point type: " + ", ".join(f"{k} {sum(r['kind'] == k for r in rows)}" for k in KINDS)
                  + f"; MUCH WORSE {sum(r['mw'] for r in rows)}")
    for title, names in (("QUESTION 1: position economics alone", ECON), ("QUESTION 2: Board and market alone", BOARD)):
        cs = [c for c in cells if c["name"] in names]
        Lr.append(f"\n===== {title} ({len(cs)} cells) =====")
        Lr.append("labels: " + ", ".join(f"{k} {n}" for k, n in sorted(Counter(c["label"] for c in cs).items())))
        for lab in ("LEAD BOTH", "LEAD ONE"):
            for c in cs:
                if c["label"] != lab:
                    continue
                Lr.append(f"  {lab} | {c['kind']} | {c['name']} {NAMES[c['name']]}")
                Lr += line_of(c)
                for sym, d in c["per"].items():
                    for k, s in sorted(d["pass"]):
                        acc = accounting(d["A"] if s > 0 else d["B"])
                        Lr.append(f"      {sym} had the {'A' if s > 0 else 'B'} state been closed there ({k}): {acc['n']} positions; losses avoided {acc['avoided']:,.0f}; "
                                  f"profit given up {acc['given_up']:,.0f}; net {acc['net']:+,.0f} rupees")
    real = sum(c["label"] == "LEAD BOTH" for c in cells)
    Lr.append(f"\n===== THE CHANCE REFERENCE ({len(shuf)} shuffles, seed {SEED}) =====")
    Lr.append(f"LEAD BOTH cells: real {real} of {len(cells)}; shuffled median {median(shuf):.0f}, 95th percentile {pct95(shuf)}, largest {max(shuf)}")
    Lr.append("VERDICT: " + ("NO MORE THAN CHANCE" if real <= pct95(shuf) else "MORE both-index leads than the shuffles' 95th percentile"))
    one = sum(c["label"] == "LEAD ONE" for c in cells)
    Lr.append(f"LEAD ONE cells: real {one}" + (f"; shuffled median {median(ones):.0f}, 95th percentile {pct95(ones)} (for information: the frozen verdict uses LEAD BOTH only)"
                                             if ones else " (no shuffle reference)"))
    Lr.append("\n===== QUESTION 3: a Board or market reading inside both halves of the split on distance (E4) =====")
    hits = [(sym, k, n, a) for sym, rows in by_index.items() for k in KINDS for n in BOARD for a in [adds_within_halves(rows, k, n)] if a]
    Lr.append(f"cells where it separates within both halves, same direction: {len(hits)}")
    for sym, k, n, a in hits:
        Lr.append(f"  {sym} | {k} | {n} {NAMES[n]} | " + ", ".join(f"{c} {'A worse' if s > 0 else 'B worse'}" for c, s in sorted(a)))
    Lr.append("\n===== QUESTION 4: the pairs =====")
    for tag, x, y in (("(i) wall cover x sold strike against the previous day's level", "R4", "C4"), ("(iii) wall cover x candle level and wall", "R4", "C6")):
        Lr.append(tag + " [first letter: wall cover A = COVERED; second: the candle reading's A]")
        for sym, rows in by_index.items():
            for k in KINDS:
                t = pair_table(rows, k, x, y)
                if t["n"] < 2 * MIN_POS:
                    continue
                Lr.append(f"  {sym} {k}: " + " | ".join(f"{c} n {len(v)} MW {f1(stats(v)[0])}% IHV {f1(stats(v)[1])}" for c, v in t["cells"].items())
                          + f" | adds: {'YES' if t['adds'] else 'no'}")
    Lr.append("(ii) the first 45 minutes of the entry day against the entry's lean [A = AGREE, B = OPPOSE]")
    for k in KINDS:
        c = label_cell(by_index, k, "pair_ii")
        if not all(d["thin"] for d in c["per"].values()):
            Lr.append(f"  {k}: {c['label']}")
            Lr += line_of(c)
    Lr.append("\n===== THE CELLS NAMED IN THE EXPECTATIONS =====")
    for k, n in (("EOS-1", "E4"), ("P50", "R4"), ("P25", "R19"), ("P50", "R19")):
        c = next(c for c in cells if c["kind"] == k and c["name"] == n)
        Lr.append(f"  {k} | {n} {NAMES[n]} | {c['label']}")
        Lr += line_of(c)
    cand = [c for c in cells if c["name"].startswith("C") and c["label"] == "LEAD BOTH"]
    Lr.append(f"  candle readings with a both-index lead: {len(cand)}")
    return Lr


def table(cells: list) -> str:
    out = []
    for c in cells:
        out.append(f"{c['kind']} | {c['name']} {NAMES[c['name']]} | {c['label']}")
        out += line_of(c)
    return "\n".join(out) + "\n"


def checks(res: dict) -> list:
    out = []
    for sym, r in res.items():
        sides = all(int(round(float(sum(L["rupees"] for L in r["lives"] if L["side"] == s)))) == want for s, want in PM.RECORDED.get(sym, {}).items())
        out += [(f"{sym}: every stage 0 observation is matched to its stage 1 rows", r["unmatched"] == 0 and len(r["rows"]) + r["no_quote"] == r["expected"] > 0),
                (f"{sym}: the positions' totals by side equal stage 0's record", sides and len(r["lives"]) == 92),
                (f"{sym}: no position twice in one point type", all(n == 1 for n in Counter((x["pos"], x["kind"]) for x in r["rows"]).values())),
                (f"{sym}: every point type is one of the nine", all(x["kind"] in KINDS for x in r["rows"]))]
    return out


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_PM1_stage2_v0.6_FOR_FREEZE_2026-12-21.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}. EXPLORATORY: used weeks. No database. A lead is a reason to test forward, not a finding.")
    if got != DEFINITION_SHA256:
        return 1
    s1, res = os.path.join(ENGINE, "runtime", "s1"), {}
    for sym in ("NIFTY", "SENSEX"):
        parts = {}
        for tag, want in REGISTERED[sym].items():
            raw = open(os.path.join(s1, f"PM1-{tag}-{sym}.json"), "rb").read()
            if hashlib.sha256(raw).hexdigest() != want:
                print(f"STOP: runtime/s1/PM1-{tag}-{sym}.json is not the registered file (addendum 80)")
                return 1
            parts[tag] = json.loads(raw)
        with open(os.path.join(s1, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            store = json.load(fh)
        res[sym] = build(sym, store, parts["S1A"], parts["S1B"], parts["S1C"])
    print("the six stage 1 files are the registered ones")
    by_index = {sym: r["rows"] for sym, r in res.items()}
    cells = grid(by_index)
    ones = []
    shuf = shuffled_counts(by_index, ones=ones)
    print("\n".join(report(by_index, cells, shuf, ones)))
    body = table(cells)
    with open(os.path.join(s1, "PM1-S2-table.txt"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"\nevery cell is written to runtime/s1/PM1-S2-table.txt sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    ok = True
    for name, good in checks(res):
        ok &= good
        print(f"check: {name}: {'YES' if good else 'NO'}")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
