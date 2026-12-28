#!/usr/bin/env python3
"""DIM-1: which of MERIDIAN's readings, known when a spread was sold, separate the sales that were stopped? File only. EXPLORATORY.

The definition is docs/research/s110/meridian_trade_DIM1_readings_against_stops_v0.1_FOR_FREEZE_2026-12-24.md. This
file builds what that text defines and nothing else, and refuses to run if the text's sha256, or the sha256 of any of
its four input files, is not the one below. It reads files only:

  runtime/s1/ET1-<INDEX>-sales.csv        ET-1's sales (register addendum 122), each with how it ended
  runtime/read2/READ2-S1-<INDEX>.jsonl    READ-2 stage 1 (register addendum 106): what MERIDIAN knew at every
                                          5-minute moment, each reading stamped and stored at or before that moment

Each sale is joined to the table's row of its own index, day and time. For every reading one question is asked: are
the sales made when the reading stood high (or in state A) stopped more or less often than those made when it stood
low (or in state B)? High and low are told apart inside the same sessions-left and the same half hour, so a reading
is never graded across days at different distances from expiry or across times of day. D is the difference in the
share stopped, upper less lower, in points.

Two passes. ALONE: every reading by itself. BESIDE DIRECTION: the same, inside the sales that were with the first 45
minutes and inside those that were against, so a reading has to add to what direction already says.

A reading counts only if D has the same sign on NIFTY and on SENSEX. Its strength is the smaller of the two. The chance
reference deals each market day's outcomes to another day with the same sessions left on both indices (one deal for
both indices, which share market days) and counts how many of DEALS deals are as strong.

  python3 run_dim1.py
"""
from __future__ import annotations

import bisect
import csv
import hashlib
import json
import math
import os
import random
import sys
from collections import Counter
from statistics import median

ENGINE = os.path.dirname(os.path.abspath(__file__))
VERSION = "DIM1-v1 (definition v0.1)"
DEFINITION = "meridian_trade_DIM1_readings_against_stops_v0.1_FOR_FREEZE_2026-12-24.md"
DEFINITION_SHA256 = "74528b1bcc2aafcdb9ac13df3b53907b1eadd726da9558479f44a1337a23255e"
SALES_DIR, TABLE_DIR = os.path.join(ENGINE, "runtime", "s1"), os.path.join(ENGINE, "runtime", "read2")
INPUTS = {"NIFTY": {"sales": "5d56125af386159344daf5627a29d8778e58d24189d294c98fe0eb0a07cb6287",
                    "table": "8e3e711be4b66c8bb1ead352f6a0d2d16ee9cfbc31244c22e9121a8483f9f74a"},
          "SENSEX": {"sales": "05ea24b8b59e0bf243267e0bfd39a9cd9c365f95fd77a50c9a3698ba2bc04ee2",
                     "table": "2faa5fc7b18438002a2e5eb6e562909e733a8cf5073a454e241ff729311b2964"}}
SYMBOLS = ("NIFTY", "SENSEX")
DEALS, SEED = 1000, 20261224
MATCH = 10                                                       # a lead: at most this many of the deals are as strong
MIN_DAYS = 8                                                     # each side of a split must draw on this many days, on each index
MIN_POINTS = 5.0                                                 # a lead must move the share stopped by this many points on both indices
BLOCK_FROM, BLOCK_MIN, LAST_BLOCK = 9 * 60 + 20, 30, 10          # half hours from 09:20; the last runs from 14:20 to 15:00
PASSES = (("ALONE", False), ("BESIDE DIRECTION", True))
DIRECTION, DIRECTION_ID = "c45", "E1"                            # the state the second pass works inside, and its own reading
CHAIN_FAMILIES = ("GAMMA", "OPEN INTEREST", "BOARD")             # set aside on days of frozen open interest
KNOWN = ("symbol", "week", "day", "hm", "side", "left", "short", "long", "credit", "moved", "back_day", "back_week", "c45", "pc", "other")


# ------------------------------------------------------------------ the readings
def favour(s) -> float:
    """The index direction that takes it away from the sold strike: up for a put spread, down for a call spread."""
    return 1.0 if s["side"] == "PUT" else -1.0


def plain(key):
    return lambda s, r: r.get(key)


def aligned(key, turn=1.0):
    """The reading signed so that above zero is with the side sold."""
    return lambda s, r: None if r.get(key) is None else turn * favour(s) * r[key]


def own(put_key, call_key):
    """The reading of the strike's own side: the put figure for a put spread, the call figure for a call spread."""
    return lambda s, r: r.get(put_key if s["side"] == "PUT" else call_key)


def pull(level_key):
    """A level's place against the index, in units: above zero, the level lies on the side away from the sold strike."""
    def f(s, r):
        if None in (r.get(level_key), r.get("spot"), r.get("unit")) or not r["unit"]:
            return None
        return favour(s) * (r[level_key] - r["spot"]) / r["unit"]
    return f


def cover(put_level, call_level):
    """How much nearer the index the level stands than the sold strike, in units: above zero, the index meets the
    level before it meets the strike."""
    def f(s, r):
        level = r.get(put_level if s["side"] == "PUT" else call_level)
        if None in (level, r.get("unit")) or not r["unit"]:
            return None
        return favour(s) * (level - s["short"]) / r["unit"]
    return f


def strike_room(s, r):
    if None in (r.get("spot"), r.get("unit")) or not r["unit"]:
        return None
    return favour(s) * (r["spot"] - s["short"]) / r["unit"]


def credit_share(s):
    return s["credit"] / abs(s["short"] - s["long"]) if s["short"] != s["long"] else None


def richer(s, r):
    """Skew as the sale itself met it: this side's credit share less the other side's at the same moment."""
    mine = credit_share(s)
    return None if mine is None or s.get("other") is None else mine - s["other"]


def of_sale(key):
    return lambda s, r: s.get(key)


def ab(fn):
    """A two-state reading: fn gives True (state A), False (state B) or None."""
    def f(s, r):
        v = fn(s, r)
        return None if v is None else ("A" if v else "B")
    return f


def fresh(key):
    """Futures price with open interest: True when fresh positions went with the side, False when against it."""
    def f(s, r):
        v = r.get(key)
        if v not in ("LONG_BUILD", "SHORT_BUILD"):
            return None
        return (v == "LONG_BUILD") == (s["side"] == "PUT")
    return f


def log_ratio(s, r):
    v = r.get("pcr_band")
    return None if v is None or v <= 0 else favour(s) * math.log(v)


def is_state(key, a, b):
    return lambda s, r: None if r.get(key) not in (a, b) else r[key] == a


def above_zero(key):
    return lambda s, r: None if r.get(key) is None else r[key] > 0


def unchanged(put_key, call_key):
    def f(s, r):
        v = r.get(put_key if s["side"] == "PUT" else call_key)
        return None if v is None else v == 0
    return f


def inside(s, r):
    v = r.get("corr_pos")
    return None if v is None else 0 <= v <= 1


def own_corr(s, r):
    v = r.get("corr_pos")
    return None if v is None else (v if s["side"] == "PUT" else 1 - v)


def own_range(s, r):
    v = r.get("range_pos_10d")
    return None if v is None else (v if s["side"] == "PUT" else 1 - v)


# id, family, what it is (two-state: A | B), kind, function
READINGS = (
    ("E1", "THE SALE", "first 45 minutes of the day: A with the side | B against", "ab", ab(lambda s, r: None if s.get("c45") is None else s["c45"] == "WITH")),
    ("E2", "THE SALE", "index against the previous session's last point: A with the side | B against", "ab", ab(lambda s, r: None if s.get("pc") is None else s["pc"] == "WITH")),
    ("E3", "THE SALE", "index since the day's first point, away from the strike (+), in day's moves", "num", of_sale("moved")),
    ("E4", "THE SALE", "back from the day's extreme toward the strike, in day's moves", "num", of_sale("back_day")),
    ("E5", "THE SALE", "back from the week's extreme toward the strike, in day's moves", "num", of_sale("back_week")),
    ("E6", "THE SALE", "credit as a share of the spread's width", "num", lambda s, r: credit_share(s)),
    ("K1", "THE SALE", "skew: this side's credit share less the other side's at the same moment", "num", richer),
    ("P1", "PRICE", "room from the index to the sold strike, in units", "num", strike_room),
    ("P2", "PRICE", "index since the previous 15:10, with the side (+), in units", "num", aligned("ret_prev_u")),
    ("P3", "PRICE", "the opening gap, with the side (+), in units", "num", aligned("gap_u")),
    ("P4", "PRICE", "index over the last 30 minutes, with the side (+), in units", "num", aligned("ret_30_u")),
    ("P5", "PRICE", "index over the last 60 minutes, with the side (+), in units", "num", aligned("ret_60_u")),
    ("P6", "PRICE", "the day's range so far, in units", "num", plain("range_u")),
    ("P7", "PRICE", "five-session return, with the side (+)", "num", aligned("ret_5d_pct")),
    ("P8", "PRICE", "previous session's return, with the side (+)", "num", aligned("ret_1d_pct")),
    ("P9", "PRICE", "place in the ten-session range, from the strike's side (0) to the far side (1)", "num", own_range),
    ("P10", "PRICE", "five-session realised volatility", "num", plain("rv")),
    ("G1", "GAMMA", "net gamma sign: A positive | B negative", "ab", ab(is_state("g_sign", "POS", "NEG"))),
    ("G2", "GAMMA", "net gamma over gross", "num", plain("g_rs")),
    ("G3", "GAMMA", "gamma concentration (HHI)", "num", plain("g_hhi")),
    ("G4", "GAMMA", "the top strike's share of gamma", "num", plain("g_top")),
    ("G5", "GAMMA", "net over gross, change since the open", "num", plain("g_rs_dopen")),
    ("G6", "GAMMA", "net over gross, change since the previous 15:10", "num", plain("g_rs_dprev")),
    ("G7", "GAMMA", "the gamma peak strike lies away from the sold strike (+), in units", "num", pull("g_peak")),
    ("G8", "GAMMA", "readings in a row with the same gamma sign", "num", plain("g_sign_held")),
    ("O1", "OPEN INTEREST", "index's distance from the largest open-interest strike on the strike's side, in units", "num", own("op_put_dist_u", "op_call_dist_u")),
    ("O2", "OPEN INTEREST", "that strike is nearer the index than the sold strike (+), in units", "num", cover("op_put", "op_call")),
    ("O3", "OPEN INTEREST", "open interest at that strike, change since the open", "num", own("op_put_oi_dopen", "op_call_oi_dopen")),
    ("O4", "OPEN INTEREST", "open interest at that strike, change over 30 minutes", "num", own("op_put_oi_d30", "op_call_oi_d30")),
    ("O5", "OPEN INTEREST", "open interest within 5 % on the strike's side, change since the open", "num", own("oi_put_band_dopen", "oi_call_band_dopen")),
    ("O6", "OPEN INTEREST", "open interest within 5 % on the other side, change since the open", "num", own("oi_call_band_dopen", "oi_put_band_dopen")),
    ("O7", "OPEN INTEREST", "open interest within 5 % on the strike's side, change since the previous 15:10", "num", own("oi_put_band_dprev", "oi_call_band_dprev")),
    ("O8", "OPEN INTEREST", "put over call open interest within 5 %, with the side (+)", "num", log_ratio),
    ("O9", "OPEN INTEREST", "the largest open-interest strike on the strike's side, since the open: A unchanged | B moved", "ab", ab(unchanged("op_put_dopen", "op_call_dopen"))),
    ("B1", "BOARD", "index's distance from the wall on the strike's side, in units", "num", own("pw_dist_u", "cw_dist_u")),
    ("B2", "BOARD", "that wall is nearer the index than the sold strike (+), in units", "num", cover("pw", "cw")),
    ("B3", "BOARD", "open interest at that wall, change since the open", "num", own("pw_oi_dopen", "cw_oi_dopen")),
    ("B4", "BOARD", "that wall since the open: A unchanged | B moved", "ab", ab(unchanged("pw_dopen", "cw_dopen"))),
    ("B5", "BOARD", "index against the flip: A above | B below", "ab", ab(above_zero("flip_dist_u"))),
    ("B6", "BOARD", "index above the flip, in units", "num", plain("flip_dist_u")),
    ("B7", "BOARD", "the corridor between the walls: A index inside | B outside", "ab", ab(inside)),
    ("B8", "BOARD", "place in the corridor, from the wall on the strike's side (0) to the other wall (1)", "num", own_corr),
    ("B9", "BOARD", "corridor width, in units", "num", plain("corr_w_u")),
    ("B10", "BOARD", "the pin lies away from the sold strike (+), in units", "num", pull("pin")),
    ("B11", "BOARD", "pin concentration", "num", plain("conc")),
    ("B12", "BOARD", "readings in a row with the same pin", "num", plain("pin_held")),
    ("V1", "VOLATILITY", "the premium's expected move, in units", "num", plain("em_u")),
    ("V2", "VOLATILITY", "at-the-money implied volatility", "num", plain("atm_iv")),
    ("V3", "VOLATILITY", "implied less realised volatility", "num", plain("iv_less_rv")),
    ("V4", "VOLATILITY", "implied volatility, change since the open", "num", plain("atm_iv_dopen")),
    ("V5", "VOLATILITY", "implied volatility, change since the previous 15:10", "num", plain("atm_iv_dprev")),
    ("V6", "VOLATILITY", "VIX level", "num", plain("vix")),
    ("V7", "VOLATILITY", "VIX against the previous close, per cent", "num", plain("vix_prev_pct")),
    ("V8", "VOLATILITY", "VIX on the day, with the side (+): down for a put spread, up for a call spread", "num", aligned("vix_prev_pct", -1.0)),
    ("F1", "FUTURES", "last completed session: A fresh futures positions with the side | B fresh positions against", "ab", ab(fresh("fut_state"))),
    ("F2", "FUTURES", "last completed session, change in futures open interest, per cent", "num", plain("fut_oi_chg_pct")),
    ("F3", "FUTURES", "basis", "num", plain("basis")),
    ("F4", "FUTURES", "basis since the open, with the side (+)", "num", aligned("basis_dopen")),
    ("F5", "FUTURES", "futures open interest, change since the open", "num", plain("fm_oi_dopen")),
    ("F6", "FUTURES", "futures open interest, change over 30 minutes", "num", plain("fm_oi_d30")),
    ("F7", "FUTURES", "futures since the open: A fresh positions with the side | B fresh positions against", "ab", ab(fresh("fm_class_open"))),
    ("F8", "FUTURES", "futures over 30 minutes: A fresh positions with the side | B fresh positions against", "ab", ab(fresh("fm_class_30"))),
    ("R1", "BREADTH", "net advances, with the side (+)", "num", aligned("br_net")),
    ("R2", "BREADTH", "breadth score, with the side (+)", "num", aligned("br_score")),
    ("R3", "BREADTH", "net advances, change over 30 minutes, with the side (+)", "num", aligned("br_net_d30")),
    ("R4", "BREADTH", "net advances, change since the open, with the side (+)", "num", aligned("br_net_dopen")),
)


# ------------------------------------------------------------------ loading
def sha_of(path: str) -> str:
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def num(x):
    return None if x in ("", None) else float(x)


def load_sales(path: str) -> list:
    out = []
    with open(path, newline="", encoding="utf-8") as fh:
        for r in csv.DictReader(fh):
            out.append({"symbol": r["symbol"], "week": r["week"], "day": r["day"], "hm": r["hm"][:5], "side": r["side"], "left": int(r["left"]),
                        "short": float(r["short"]), "long": float(r["long"]), "credit": float(r["credit"]), "moved": num(r["moved"]),
                        "back_day": num(r["back_day"]), "back_week": num(r["back_week"]), "c45": r["c45"] or None, "pc": r["pc"] or None,
                        "stopped": r["exit_reason"] == "RISK_EXIT", "rupees": float(r["rupees"])})
    return out


def load_table(path: str) -> dict:
    rows = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)                                                  # the head line
        for line in fh:
            if line.strip():
                r = json.loads(line)
                rows[(r["day"], r["hm"])] = r
    return rows


def seen(sales: list) -> list:
    """What a reading may see of each sale: the fields known when it was made, and the other side's credit share at
    the same moment. How the sale ended is not among them."""
    share = {(s["day"], s["hm"], s["side"]): credit_share(s) for s in sales}
    out = []
    for s in sales:
        k = {key: s.get(key) for key in KNOWN}
        k["other"] = share.get((s["day"], s["hm"], "CALL" if s["side"] == "PUT" else "PUT"))
        out.append(k)
    return out


def value_of(reading: tuple, s: dict, r) -> object:
    """One reading at one sale. None: not known, no row, a registered defect day, or frozen open interest (chain families)."""
    family, fn = reading[1], reading[4]
    if family == "THE SALE":
        return fn(s, r or {})
    if r is None or r.get("defect") or (family in CHAIN_FAMILIES and r.get("oi_defect")):
        return None
    return fn(s, r)


# ------------------------------------------------------------------ the split
def block_of(hm: str) -> int:
    return min(LAST_BLOCK, (int(hm[:2]) * 60 + int(hm[3:5]) - BLOCK_FROM) // BLOCK_MIN)


def strata_of(s: dict, beside: bool):
    """(the group D is formed in, the cell the median is taken in), or None when the sale is not in the pass."""
    if not beside:
        return s["left"], (s["left"], block_of(s["hm"]))
    if s.get(DIRECTION) is None:
        return None
    return (s["left"], s[DIRECTION]), (s["left"], block_of(s["hm"]), s[DIRECTION])


def cells_of(values: list, strata: list) -> dict:
    by = {}
    for i, v in enumerate(values):
        if v is not None and strata[i] is not None:
            by.setdefault(strata[i][1], []).append(i)
    return by


def labels(kind: str, values: list, strata: list) -> list:
    """'H' or 'L' for each sale, or None. A number is high when above the median of its own cell (a value at the median
    is low); a two-state reading has A as 'H' and B as 'L'."""
    out = [None] * len(values)
    for idx in cells_of(values, strata).values():
        if kind == "ab":
            for i in idx:
                out[i] = "H" if values[i] == "A" else "L"
            continue
        med = median(values[i] for i in idx)
        for i in idx:
            out[i] = "H" if values[i] > med else "L"
    return out


def thirds(kind: str, values: list, strata: list) -> list:
    """0, 1 or 2 for each sale: the lowest, middle or highest third of its own cell. Numbers only. For the eye, not judged."""
    out = [None] * len(values)
    if kind != "num":
        return out
    for idx in cells_of(values, strata).values():
        vs = sorted(values[i] for i in idx)
        lo, hi = vs[(len(vs) - 1) // 3], vs[(2 * len(vs) - 1) // 3]
        for i in idx:
            out[i] = 0 if values[i] <= lo else (2 if values[i] > hi else 1)
    return out


def frame(reading: tuple, sales: list, known: list, rows: list, beside: bool) -> dict:
    """One reading on one index in one pass: each graded sale's group and label, by day, and each day's half."""
    values = [value_of(reading, k, r) for k, r in zip(known, rows)]
    strata = [strata_of(s, beside) for s in sales]
    lab = labels(reading[3], values, strata)
    by_day = {}
    for i, s in enumerate(sales):
        if lab[i] is not None:
            by_day.setdefault(s["day"], []).append((i, strata[i][0], lab[i]))
    days = sorted(by_day)
    return {"lab": lab, "thirds": thirds(reading[3], values, strata), "by_day": by_day,
            "half": {d: int(k >= (len(days) + 1) // 2) for k, d in enumerate(days)}}


# ------------------------------------------------------------------ D
def d_of(cells: dict):
    """D in points from {group: [upper sales, upper stopped, lower sales, lower stopped]}: the share stopped in the upper
    half less the lower, formed in each group that has both and weighted by the group's sales. None: no group has both."""
    tot = w = 0.0
    for c in cells.values():
        if c[0] and c[2]:
            n = c[0] + c[2]
            tot += n * (100.0 * c[1] / c[0] - 100.0 * c[3] / c[2])
            w += n
    return tot / w if w else None


def strength(dn, ds) -> float:
    """The both-index strength: the smaller |D| when the two have the same sign, else nothing."""
    if dn is None or ds is None or dn * ds <= 0:
        return 0.0
    return min(abs(dn), abs(ds))


def steady(t: tuple) -> bool:
    """(D, D of the early half, D of the late half): both halves exist and have the sign of the whole."""
    d, a, b = t
    return None not in (d, a, b) and a * d > 0 and b * d > 0


def is_lead(few: bool, s: float, both_halves: bool, matched: int, match: int) -> bool:
    """A lead: judged on enough days, the same sign on both indices and large enough to matter, the same sign in both
    halves, and rarely matched by a deal."""
    return (not few) and s >= MIN_POINTS and both_halves and matched <= match


def direct_d(fr: dict, sales: list):
    """D worked straight from the labelled sales and their own outcomes, without the deal's tables."""
    cells = {}
    for items in fr["by_day"].values():
        for i, g, hl in items:
            c = cells.setdefault(g, [0, 0, 0, 0])
            k = 0 if hl == "H" else 2
            c[k] += 1
            c[k + 1] += int(sales[i]["stopped"])
    return d_of(cells)


def describe(fr: dict, sales: list) -> dict:
    """Each side of the split, and each third, in plain counts: sales, share stopped, rupees a sale, days."""
    def one(g):
        return {"n": len(g), "stopped": 100.0 * sum(s["stopped"] for s in g) / len(g) if g else None,
                "rupees": sum(s["rupees"] for s in g) / len(g) if g else None, "days": len({s["day"] for s in g})}
    out = {w: one([s for s, x in zip(sales, fr["lab"]) if x == w]) for w in ("L", "H")}
    out["thirds"] = [one([s for s, x in zip(sales, fr["thirds"]) if x == k])["stopped"] for k in (0, 1, 2)]
    return out


# ------------------------------------------------------------------ the deal
def classes_of(data: dict) -> dict:
    """day -> (sessions left on NIFTY that day, on SENSEX that day); None where the index has no sale that day."""
    left = {sym: {s["day"]: s["left"] for s in data[sym]["sales"]} for sym in SYMBOLS}
    return {d: tuple(left[sym].get(d) for sym in SYMBOLS) for d in sorted(set().union(*left.values()))}


def deal(classes: dict, rng) -> dict:
    """day -> the day whose outcomes it is given: a shuffle inside each class of days."""
    by, out = {}, {}
    for d in sorted(classes):
        by.setdefault(classes[d], []).append(d)
    for key in sorted(by, key=repr):
        to = by[key][:]
        rng.shuffle(to)
        out.update(zip(by[key], to))
    return out


def tables(fr: dict, sales: list, stop_at: dict, mates: dict) -> dict:
    """T[d][d2][group] = [upper sales, upper stopped, lower sales, lower stopped], day d's sales given day d2's outcomes:
    each sale takes the outcome of the sale of the same time and side on d2, and none if d2 has no such sale."""
    T = {}
    for d, items in fr["by_day"].items():
        T[d] = {}
        for d2 in mates[d]:
            src, cells = stop_at.get(d2, {}), {}
            for i, g, hl in items:
                st = src.get((sales[i]["hm"], sales[i]["side"]))
                if st is None:
                    continue
                c = cells.setdefault(g, [0, 0, 0, 0])
                k = 0 if hl == "H" else 2
                c[k] += 1
                c[k + 1] += st
            T[d][d2] = cells
    return T


def dealt_d(T: dict, half: dict, perm: dict) -> tuple:
    """(D, D of the early half, D of the late half) with each day's sales given the outcomes of the day dealt to it."""
    acc = ({}, {})
    for d, by in T.items():
        a = acc[half[d]]
        for g, c in by[perm[d]].items():
            x = a.setdefault(g, [0, 0, 0, 0])
            x[0] += c[0]
            x[1] += c[1]
            x[2] += c[2]
            x[3] += c[3]
    whole = {}
    for a in acc:
        for g, c in a.items():
            x = whole.setdefault(g, [0, 0, 0, 0])
            for k in range(4):
                x[k] += c[k]
    return d_of(whole), d_of(acc[0]), d_of(acc[1])


def chance(readings: list, deals: int, match: int) -> dict:
    """How many leads one deal would give, read as the real outcomes are read: against the other deals."""
    counts = [0] * deals
    for x in readings:
        if x["few"]:
            continue
        ranked = sorted(x["s_deal"])
        for k in range(deals):
            s = x["s_deal"][k]
            counts[k] += s >= MIN_POINTS and x["st_deal"][k] and len(ranked) - bisect.bisect_left(ranked, s) - 1 <= match
    found = sum(x["lead"] for x in readings)
    srt = sorted(counts)
    return {"judged": sum(not x["few"] for x in readings), "leads": found, "deal_median": srt[len(srt) // 2] if srt else None,
            "deal_95": srt[min(len(srt) - 1, int(0.95 * len(srt)))] if srt else None, "deals_as_many": sum(c >= found for c in counts)}


def build(data: dict, deals: int = DEALS, seed: int = SEED, match: int = MATCH) -> dict:
    """data: {index: {"sales": [...], "table": {(day, hm): row}}}. Every reading in both passes, with its deals."""
    classes = classes_of(data)
    by = {}
    for d, c in classes.items():
        by.setdefault(c, []).append(d)
    mates = {d: by[classes[d]] for d in classes}
    rng = random.Random(seed)
    perms = [deal(classes, rng) for _ in range(deals)]
    same = {d: d for d in classes}
    stop_at, rows, known = {}, {}, {}
    for sym in SYMBOLS:
        sales = data[sym]["sales"]
        stop_at[sym] = {}
        for s in sales:
            stop_at[sym].setdefault(s["day"], {})[(s["hm"], s["side"])] = int(s["stopped"])
        rows[sym] = [data[sym]["table"].get((s["day"], s["hm"])) for s in sales]
        known[sym] = seen(sales)
    res = {"passes": {}, "deals": deals, "match": match, "classes": Counter(classes.values()),
           "joined": {sym: sum(r is not None for r in rows[sym]) for sym in SYMBOLS},
           "aside": {sym: sum(1 for r in rows[sym] if r is not None and (r.get("defect") or r.get("oi_defect"))) for sym in SYMBOLS},
           "moved": 0, "unequal": 0}
    flipped = {sym: [dict(s, stopped=not s["stopped"], rupees=-s["rupees"]) for s in data[sym]["sales"]] for sym in SYMBOLS}
    known_flipped = {sym: seen(flipped[sym]) for sym in SYMBOLS}  # the same sales with every outcome turned over
    for name, beside in PASSES:
        out = []
        for rd in READINGS:
            if beside and rd[0] == DIRECTION_ID:
                continue
            per = {}
            for sym in SYMBOLS:
                sales = data[sym]["sales"]
                fr = frame(rd, sales, known[sym], rows[sym], beside)
                T = tables(fr, sales, stop_at[sym], mates)
                per[sym] = {"obs": dealt_d(T, fr["half"], same), "desc": describe(fr, sales), "deals": [dealt_d(T, fr["half"], p) for p in perms]}
                direct = direct_d(fr, sales)
                res["unequal"] += direct != per[sym]["obs"][0]
                res["moved"] += frame(rd, flipped[sym], known_flipped[sym], rows[sym], beside)["lab"] != fr["lab"]
            s_obs = strength(per["NIFTY"]["obs"][0], per["SENSEX"]["obs"][0])
            s_deal = [strength(per["NIFTY"]["deals"][k][0], per["SENSEX"]["deals"][k][0]) for k in range(deals)]
            few = any(per[sym]["desc"][w]["days"] < MIN_DAYS for sym in SYMBOLS for w in ("L", "H"))
            x = {"id": rd[0], "family": rd[1], "label": rd[2], "kind": rd[3], "few": few, "strength": s_obs, "s_deal": s_deal,
                 "d": {sym: per[sym]["obs"] for sym in SYMBOLS}, "desc": {sym: per[sym]["desc"] for sym in SYMBOLS},
                 "st_deal": [all(steady(per[sym]["deals"][k]) for sym in SYMBOLS) for k in range(deals)],
                 "steady": all(steady(per[sym]["obs"]) for sym in SYMBOLS),
                 "matched": sum(1 for v in s_deal if v >= s_obs) if s_obs > 0 else deals}
            x["lead"] = is_lead(few, s_obs, x["steady"], x["matched"], match)
            out.append(x)
        res["passes"][name] = dict(chance(out, deals, match), readings=out)
    return res


# ------------------------------------------------------------------ printing
def f1(x, w=6) -> str:
    return f"{'-':>{w}}" if x is None else f"{x:>+{w}.1f}"


def p1(x, w=3) -> str:
    return f"{'-':>{w}}" if x is None else f"{x:>{w}.0f}"


def n0(x, w=6) -> str:
    return f"{'-':>{w}}" if x is None else f"{x:>{w},.0f}"


def verdict(x: dict, match: int) -> str:
    if x["few"]:
        return "too few days"
    if None in (x["d"]["NIFTY"][0], x["d"]["SENSEX"][0]):
        return "not formed on both indices"
    if x["strength"] == 0:
        return "the two indices disagree"
    if x["lead"]:
        return "LEAD"
    if x["matched"] > match:
        return "matched by chance"
    return "not the same sign in both halves" if not x["steady"] else f"beyond chance, but under {MIN_POINTS:.0f} points"


def lines_of(x: dict, deals: int, match: int) -> list:
    out = [f"   {x['id']:<4} {x['label']}"]
    for sym in SYMBOLS:
        lo, hi, d = x["desc"][sym]["L"], x["desc"][sym]["H"], x["d"][sym]
        th = "" if x["kind"] != "num" else "   thirds " + " / ".join(p1(v) for v in x["desc"][sym]["thirds"])
        out.append(f"        {sym:<6} stopped {p1(lo['stopped'])} | {p1(hi['stopped'])} %   D {f1(d[0])} (halves {f1(d[1])}, {f1(d[2])})   rupees a sale {n0(lo['rupees'])} | {n0(hi['rupees'])}"
                   f"   sales {lo['n']:>4} | {hi['n']:>4}   days {lo['days']:>2} | {hi['days']:>2}{th}")
    out.append(f"        strength {x['strength']:.1f}; deals as strong {x['matched']} of {deals}; {verdict(x, match)}")
    return out


def report(res: dict) -> None:
    print("\nEach line: lower half (or state B) | upper half (or state A). D is the share stopped, upper less lower, in points: above zero, the upper half was stopped more.")
    print(f"Strength: the smaller |D| of the two indices when they agree in sign. LEAD: at least {MIN_POINTS:.0f} points, at most {res['match']} of {res['deals']} deals as strong, and the same sign in both halves of the window on both indices.")
    print("Classes of days the deal works inside (sessions left on NIFTY, on SENSEX): " + ", ".join(f"{k} {v} days" for k, v in sorted(res["classes"].items(), key=repr)))
    for name, _ in PASSES:
        p = res["passes"][name]
        print(f"\n################################ PASS: {name}")
        for family in dict.fromkeys(x["family"] for x in p["readings"]):
            print(f"\n================ {family}")
            for x in p["readings"]:
                if x["family"] == family:
                    print("\n".join(lines_of(x, res["deals"], res["match"])))
        print(f"\n================ {name}: THE LEADS, strongest first")
        leads = sorted((x for x in p["readings"] if x["lead"]), key=lambda x: -x["strength"])
        for x in leads:
            print("\n".join(lines_of(x, res["deals"], res["match"])))
        if not leads:
            print("   none")
        print(f"\n================ {name}: THE TEN STRONGEST THAT AGREE ON BOTH INDICES, lead or not")
        for x in sorted((x for x in p["readings"] if not x["few"] and x["strength"] > 0), key=lambda x: -x["strength"])[:10]:
            print(f"   {x['id']:<4} strength {x['strength']:>4.1f}   D {f1(x['d']['NIFTY'][0])} NIFTY, {f1(x['d']['SENSEX'][0])} SENSEX   deals as strong {x['matched']:>4}   {verdict(x, res['match']):<34} {x['label']}")
        print(f"\n================ {name}: AGAINST CHANCE")
        print(f"   readings judged {p['judged']} of {len(p['readings'])}; leads {p['leads']}; one deal, read the same way, gives a median of {p['deal_median']} and a 95th of {p['deal_95']}; "
              f"deals giving {p['leads']} or more: {p['deals_as_many']} of {res['deals']}")


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", DEFINITION)
    got = sha_of(text)
    print(f"{VERSION}. EXPLORATORY: the thirteen used weeks. File only. Definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}.")
    if got != DEFINITION_SHA256:
        return 1
    data, ok = {}, True
    for sym in SYMBOLS:
        paths = {"sales": os.path.join(SALES_DIR, f"ET1-{sym}-sales.csv"), "table": os.path.join(TABLE_DIR, f"READ2-S1-{sym}.jsonl")}
        for kind, path in paths.items():
            same = os.path.exists(path) and sha_of(path) == INPUTS[sym][kind]
            print(f"   {sym} {kind} file is the registered one: {'YES' if same else 'NO'}")
            ok = ok and same
        if ok:
            data[sym] = {"sales": load_sales(paths["sales"]), "table": load_table(paths["table"])}
    if not ok:
        print("   AN INPUT IS NOT THE REGISTERED FILE: nothing was joined")
        return 1
    for sym in SYMBOLS:
        s = data[sym]["sales"]
        print(f"   {sym}: {len(s)} sales on {len({x['day'] for x in s})} days; stopped {100.0 * sum(x['stopped'] for x in s) / len(s):.1f} %; rupees a sale {sum(x['rupees'] for x in s) / len(s):,.0f}")
    res = build(data, DEALS, SEED, MATCH)
    report(res)
    print("\n================ CHECKS")
    good = True
    for sym in SYMBOLS:
        n = len(data[sym]["sales"])
        joined = res["joined"][sym] == n
        good = good and joined
        print(f"   {sym}: every sale has the table's row of its own day and time ({res['joined'][sym]} of {n}): {'YES' if joined else 'NO'}; "
              f"sales on a registered defect day or a day of frozen open interest, set aside as the text says: {res['aside'][sym]}")
    counted = all(len(x["s_deal"]) == DEALS for p in res["passes"].values() for x in p["readings"]) \
        and [len(res["passes"][n]["readings"]) for n, _ in PASSES] == [len(READINGS), len(READINGS) - 1] and len({x[0] for x in READINGS}) == len(READINGS)
    good = good and counted
    print(f"   every reading appears once in each pass and was dealt {DEALS} times: {'YES' if counted else 'NO'}")
    print(f"   D worked straight from the sales equals D from the deal's tables with no day moved, every reading, pass and index: {'YES' if res['unequal'] == 0 else 'NO'}")
    print(f"   no label moves when every outcome is turned over (a reading cannot see how a sale ended): {'YES' if res['moved'] == 0 else 'NO'}")
    good = good and res["unequal"] == 0 and res["moved"] == 0
    print(f"   {'all checks pass' if good else 'A CHECK FAILED: the tables above are not to be used'}")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
