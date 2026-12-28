#!/usr/bin/env python3
"""DIM-1: the readings against the stops, on made-up sales and tables. No network, no database.

Rule 0 -- what each cell would catch:
  V  the readings: a reading taken from the wrong column, from the other side's column or with the wrong sign for the
     side; a state turned round; a reading that can see how the sale ended; a registered defect day or a day of frozen
     open interest read as good
  S  the split: a half hour with the wrong edge; high and low told apart across sessions-left, across times of day or,
     in the second pass, across the direction states; a value at the median counted high; the halves miscounted
  D  the arithmetic: D and its weights, the both-index strength, the two-halves rule, the lead rule, each side's counts
  X  the deal: a day dealt outside its class; an outcome taken from another day, time or side; a missing sale counted;
     the count of leads one deal gives
  B  the whole build on a made-up world: one true reading, one that holds on one index only, one seen on too few days,
     one that turns round half way, one that only repeats direction, one that no deal can move
  R  the run from files: a wrong definition or input accepted; a file read wrongly; a check that cannot fail
"""
from __future__ import annotations

import contextlib
import csv
import hashlib
import io
import json
import math
import os
import random
import sys
import tempfile
import types
from datetime import date, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_dim1 as DIM  # noqa: E402

SRC = (REPO / "run_dim1.py").read_text(encoding="utf-8")
SYMS = ("NIFTY", "SENSEX")


def near(a, b, tol=1e-9) -> bool:
    if a is None or b is None or isinstance(a, str) or isinstance(b, str):
        return a == b
    return abs(a - b) <= tol


# ------------------------------------------------------------------ V: one full row, both sides, every reading by an own working
ROW = {"spot": 25000.0, "unit": 200.0, "defect": [], "oi_defect": False,
       "ret_prev_u": 0.7, "gap_u": -0.3, "ret_30_u": 0.2, "ret_60_u": -0.4, "range_u": 1.1, "ret_5d_pct": 1.5, "ret_1d_pct": -0.6, "range_pos_10d": 0.8, "rv": 11.0,
       "g_sign": "POS", "g_rs": 0.4, "g_hhi": 0.12, "g_top": 0.3, "g_rs_dopen": 0.05, "g_rs_dprev": -0.07, "g_peak": 25100.0, "g_sign_held": 5,
       "op_put_dist_u": 1.2, "op_call_dist_u": 0.9, "op_put": 24700.0, "op_call": 25250.0, "op_put_oi_dopen": 3.0, "op_call_oi_dopen": -2.0,
       "op_put_oi_d30": 0.5, "op_call_oi_d30": 0.6, "oi_put_band_dopen": 4.0, "oi_call_band_dopen": 7.0, "oi_put_band_dprev": 9.0, "oi_call_band_dprev": 10.0,
       "pcr_band": 1.25, "op_put_dopen": 0, "op_call_dopen": 50.0,
       "pw_dist_u": 1.6, "cw_dist_u": 1.9, "pw": 24650.0, "cw": 25350.0, "pw_oi_dopen": 1.0, "cw_oi_dopen": 2.0, "pw_dopen": -50.0, "cw_dopen": 0,
       "flip_dist_u": -0.4, "corr_pos": 0.3, "corr_w_u": 3.5, "pin": 24900.0, "conc": 0.22, "pin_held": 3,
       "em_u": 2.2, "atm_iv": 12.5, "iv_less_rv": 1.5, "atm_iv_dopen": 0.2, "atm_iv_dprev": -0.3, "vix": 13.0, "vix_prev_pct": 2.0,
       "fut_state": "LONG_BUILD", "fut_oi_chg_pct": 1.8, "basis": 30.0, "basis_dopen": 4.0, "fm_oi_dopen": 0.9, "fm_oi_d30": -0.1,
       "fm_class_open": "SHORT_BUILD", "fm_class_30": "LONG_BUILD", "br_net": 12.0, "br_score": 0.6, "br_net_d30": -3.0, "br_net_dopen": 5.0}
PUT = {"side": "PUT", "short": 24800.0, "long": 24550.0, "credit": 50.0, "moved": 0.3, "back_day": 0.2, "back_week": 0.9, "c45": "WITH", "pc": "AGAINST", "other": 0.15}
CALL = {"side": "CALL", "short": 25300.0, "long": 25550.0, "credit": 40.0, "moved": -0.2, "back_day": 0.25, "back_week": 0.35, "c45": "AGAINST", "pc": "WITH", "other": 0.2}
LN = math.log(1.25)
EXPECT = {  # id: (for the put spread, for the call spread), worked by hand from ROW, PUT and CALL
    "E1": ("A", "B"), "E2": ("B", "A"), "E3": (0.3, -0.2), "E4": (0.2, 0.25), "E5": (0.9, 0.35), "E6": (0.2, 0.16), "K1": (0.05, -0.04),
    "P1": (1.0, 1.5), "P2": (0.7, -0.7), "P3": (-0.3, 0.3), "P4": (0.2, -0.2), "P5": (-0.4, 0.4), "P6": (1.1, 1.1), "P7": (1.5, -1.5), "P8": (-0.6, 0.6),
    "P9": (0.8, 0.2), "P10": (11.0, 11.0),
    "G1": ("A", "A"), "G2": (0.4, 0.4), "G3": (0.12, 0.12), "G4": (0.3, 0.3), "G5": (0.05, 0.05), "G6": (-0.07, -0.07), "G7": (0.5, -0.5), "G8": (5, 5),
    "O1": (1.2, 0.9), "O2": (-0.5, 0.25), "O3": (3.0, -2.0), "O4": (0.5, 0.6), "O5": (4.0, 7.0), "O6": (7.0, 4.0), "O7": (9.0, 10.0), "O8": (LN, -LN), "O9": ("A", "B"),
    "B1": (1.6, 1.9), "B2": (-0.75, -0.25), "B3": (1.0, 2.0), "B4": ("B", "A"), "B5": ("B", "B"), "B6": (-0.4, -0.4), "B7": ("A", "A"), "B8": (0.3, 0.7),
    "B9": (3.5, 3.5), "B10": (-0.5, 0.5), "B11": (0.22, 0.22), "B12": (3, 3),
    "V1": (2.2, 2.2), "V2": (12.5, 12.5), "V3": (1.5, 1.5), "V4": (0.2, 0.2), "V5": (-0.3, -0.3), "V6": (13.0, 13.0), "V7": (2.0, 2.0), "V8": (-2.0, 2.0),
    "F1": ("A", "B"), "F2": (1.8, 1.8), "F3": (30.0, 30.0), "F4": (4.0, -4.0), "F5": (0.9, 0.9), "F6": (-0.1, -0.1), "F7": ("B", "A"), "F8": ("A", "B"),
    "R1": (12.0, -12.0), "R2": (0.6, -0.6), "R3": (-3.0, 3.0), "R4": (5.0, -5.0)}


def cell_v(M) -> tuple:
    by = {rd[0]: rd for rd in M.READINGS}
    ok = set(by) == set(EXPECT) and len(M.READINGS) == len(EXPECT) == 66
    wrong = [i for i in EXPECT if i in by and not (near(M.value_of(by[i], PUT, ROW), EXPECT[i][0]) and near(M.value_of(by[i], CALL, ROW), EXPECT[i][1]))]
    ok = ok and not wrong
    kinds = all((rd[3] == "ab") == isinstance(EXPECT[rd[0]][0], str) and rd[3] in ("ab", "num") for rd in M.READINGS)
    ok = ok and kinds
    # what is not known is None, never a guess
    v = lambda i, s, r: M.value_of(by[i], s, r)  # noqa: E731
    ok = ok and v("F1", PUT, dict(ROW, fut_state="LONG_UNWIND")) is None and v("F1", PUT, dict(ROW, fut_state="SHORT_BUILD")) == "B"
    ok = ok and v("F1", CALL, dict(ROW, fut_state="SHORT_BUILD")) == "A" and v("G1", PUT, dict(ROW, g_sign="UNKNOWN")) is None and v("G1", PUT, dict(ROW, g_sign="NEG")) == "B"
    ok = ok and v("B7", PUT, dict(ROW, corr_pos=1.2)) == "B" and v("B7", PUT, dict(ROW, corr_pos=-0.1)) == "B" and v("B7", PUT, dict(ROW, corr_pos=1.0)) == "A"
    ok = ok and v("B5", PUT, dict(ROW, flip_dist_u=0)) == "B" and v("B5", PUT, dict(ROW, flip_dist_u=0.1)) == "A" and v("B5", PUT, dict(ROW, flip_dist_u=None)) is None
    ok = ok and v("O8", PUT, dict(ROW, pcr_band=0)) is None and v("P1", PUT, dict(ROW, unit=0)) is None and v("O2", PUT, dict(ROW, unit=None)) is None
    ok = ok and v("G7", PUT, dict(ROW, g_peak=None)) is None and v("K1", dict(PUT, other=None), ROW) is None and v("E6", dict(PUT, long=24800.0), ROW) is None
    ok = ok and v("E1", dict(PUT, c45=None), ROW) is None and v("B4", PUT, dict(ROW, pw_dopen=None)) is None and v("V8", PUT, dict(ROW, vix_prev_pct=None)) is None
    # a registered defect day sets every table reading aside; frozen open interest, the three chain families only; the sale's own readings stand
    bad, frozen = dict(ROW, defect=["registered"]), dict(ROW, oi_defect=True)
    table_ids = [rd[0] for rd in M.READINGS if rd[1] != "THE SALE"]
    chain_ids = [rd[0] for rd in M.READINGS if rd[1] in ("GAMMA", "OPEN INTEREST", "BOARD")]
    ok = ok and len(table_ids) == 59 and len(chain_ids) == 29 and all(v(i, PUT, bad) is None for i in table_ids) and all(v(i, PUT, None) is None for i in table_ids)
    ok = ok and all(v(i, PUT, frozen) is None for i in chain_ids) and all(near(v(i, PUT, frozen), EXPECT[i][0]) for i in table_ids if i not in chain_ids)
    ok = ok and all(near(v(i, PUT, bad), EXPECT[i][0]) and near(v(i, PUT, None), EXPECT[i][0]) for i in EXPECT if i not in table_ids)
    # what a reading may see of a sale
    sales = [dict(PUT, symbol="NIFTY", week="w", day="d1", hm="10:00", left=2, stopped=True, rupees=-3000.0),
             dict(CALL, symbol="NIFTY", week="w", day="d1", hm="10:00", left=2, stopped=False, rupees=2000.0),
             dict(PUT, symbol="NIFTY", week="w", day="d1", hm="10:05", left=2, stopped=False, rupees=2000.0, credit=75.0)]
    seen = M.seen(sales)
    ok = ok and len(seen) == 3 and all("stopped" not in k and "rupees" not in k and "exit_reason" not in k for k in seen)
    ok = ok and near(seen[0]["other"], 0.16) and near(seen[1]["other"], 0.2) and seen[2]["other"] is None and seen[0]["short"] == 24800.0 and seen[2]["hm"] == "10:05"
    return ok, f"66 readings by an own working on both sides; wrong {wrong or 'none'}"


# ------------------------------------------------------------------ S: the split
def cell_s(M) -> tuple:
    ok = [M.block_of(t) for t in ("09:20", "09:45", "09:50", "10:00", "10:15", "10:20", "14:15", "14:20", "14:50", "15:00")] == [0, 0, 1, 1, 1, 2, 9, 10, 10, 10]
    s = {"left": 3, "hm": "10:20", "c45": "WITH"}
    ok = ok and M.strata_of(s, False) == (3, (3, 2)) and M.strata_of(s, True) == ((3, "WITH"), (3, 2, "WITH"))
    ok = ok and M.strata_of(dict(s, c45=None), True) is None and M.strata_of(dict(s, c45=None), False) == (3, (3, 2))
    ok = ok and M.strata_of(dict(s, c45="AGAINST", left=1, hm="14:55"), True) == ((1, "AGAINST"), (1, 10, "AGAINST"))
    one = [(0, "x")] * 4
    ok = ok and M.labels("num", [1, 2, 3, 4], one) == ["L", "L", "H", "H"] and M.labels("num", [1, 2, 2, 3], one) == ["L", "L", "L", "H"]
    ok = ok and M.labels("num", [3, 1, 2], one[:3]) == ["H", "L", "L"] and M.labels("num", [5, 5, 5, 5], one) == ["L"] * 4
    two = [(0, "x"), (0, "x"), (0, "y"), (0, "y")]                # two cells of one group: each is split by its own median
    ok = ok and M.labels("num", [10, 20, 1, 2], two) == ["L", "H", "L", "H"]
    ok = ok and M.labels("num", [10, None, 1, 2, 30], two + [None]) == ["L", None, "L", "H", None]
    ok = ok and M.labels("ab", ["A", "B", None, "A", "A"], two + [None]) == ["H", "L", None, "H", None]
    six = [(0, "x")] * 6
    ok = ok and M.thirds("num", [1, 2, 3, 4, 5, 6], six) == [0, 0, 1, 1, 2, 2] and M.thirds("num", [6, 1, 5, 2, 4, 3], six) == [2, 0, 2, 0, 1, 1]
    ok = ok and M.thirds("num", [1, 1, 1, 4, 5, 6], six) == [0, 0, 0, 1, 2, 2] and M.thirds("ab", ["A"] * 6, six) == [None] * 6
    ok = ok and M.thirds("num", [1, None, 3], six[:3]) == [0, None, 1]
    # a frame: the sales of a day that are graded, each with its group and label; the halves are the reading's own days in order
    rd = ("V6", "VOLATILITY", "VIX level", "num", lambda s, r: r.get("vix"))
    days = ["d1", "d2", "d3", "d4", "d5", "d6"]
    sales = [{"day": d, "hm": "10:00", "side": side, "left": 2, "c45": "WITH" if side == "PUT" else "AGAINST"} for d in days for side in ("PUT", "CALL")]
    rows = [None if s["day"] == "d3" else {"vix": 10.0 + days.index(s["day"])} for s in sales]
    fr = M.frame(rd, sales, sales, rows, False)
    ok = ok and fr["lab"] == ["L", "L", "L", "L", None, None, "L", "L", "H", "H", "H", "H"] and sorted(fr["by_day"]) == ["d1", "d2", "d4", "d5", "d6"]
    ok = ok and fr["half"] == {"d1": 0, "d2": 0, "d4": 0, "d5": 1, "d6": 1} and fr["by_day"]["d5"] == [(8, 2, "H"), (9, 2, "H")]
    fb = M.frame(rd, sales, sales, rows, True)
    ok = ok and fb["by_day"]["d5"] == [(8, (2, "WITH"), "H"), (9, (2, "AGAINST"), "H")] and fb["lab"] == fr["lab"]
    return ok, "half hours, cells, the median inside the cell, thirds, the frame and its halves"


# ------------------------------------------------------------------ D: the arithmetic
def cell_d(M) -> tuple:
    ok = near(M.d_of({"a": [10, 5, 10, 2], "b": [4, 1, 12, 6]}), (20 * 30.0 + 16 * -25.0) / 36)
    ok = ok and near(M.d_of({"a": [10, 5, 10, 2], "b": [4, 1, 0, 0], "c": [0, 0, 7, 7]}), 30.0) and M.d_of({"b": [4, 1, 0, 0]}) is None and M.d_of({}) is None
    ok = ok and near(M.d_of({"a": [2, 0, 8, 8]}), -100.0)
    ok = ok and M.strength(3.0, 5.0) == 3.0 and M.strength(-3.0, -5.0) == 3.0 and M.strength(3.0, -5.0) == 0.0 and M.strength(0.0, 5.0) == 0.0
    ok = ok and M.strength(None, 5.0) == 0.0 and M.strength(5.0, None) == 0.0 and M.strength(-7.0, -2.0) == 2.0
    ok = ok and M.steady((5.0, 2.0, 7.0)) and M.steady((-5.0, -1.0, -2.0)) and not M.steady((5.0, -2.0, 7.0)) and not M.steady((5.0, 2.0, -7.0))
    ok = ok and not M.steady((5.0, None, 7.0)) and not M.steady((5.0, 2.0, None)) and not M.steady((None, 2.0, 7.0)) and not M.steady((5.0, 0.0, 3.0))
    ok = ok and M.is_lead(False, 6.0, True, 10, 10) and not M.is_lead(True, 6.0, True, 0, 10) and not M.is_lead(False, 0.0, True, 0, 10)
    ok = ok and not M.is_lead(False, 6.0, False, 0, 10) and not M.is_lead(False, 6.0, True, 11, 10) and M.is_lead(False, 5.0, True, 0, 0)
    ok = ok and not M.is_lead(False, 4.9, True, 0, 10) and M.MIN_POINTS == 5.0
    sales = [{"day": "d1", "stopped": True, "rupees": -3000.0}, {"day": "d1", "stopped": False, "rupees": 2000.0}, {"day": "d2", "stopped": True, "rupees": -1000.0},
             {"day": "d2", "stopped": False, "rupees": 500.0}, {"day": "d3", "stopped": True, "rupees": -2000.0}, {"day": "d3", "stopped": False, "rupees": 100.0}]
    fr = {"lab": ["H", "H", "H", "L", None, "L"], "thirds": [0, 0, 1, 2, None, 2],
          "by_day": {"d1": [(0, "g", "H"), (1, "g", "H")], "d2": [(2, "g", "H"), (3, "k", "L")], "d3": [(5, "g", "L")]}}
    de = M.describe(fr, sales)
    ok = ok and de["H"] == {"n": 3, "stopped": 200.0 / 3, "rupees": -2000.0 / 3, "days": 2} and de["L"] == {"n": 2, "stopped": 0.0, "rupees": 300.0, "days": 2}
    ok = ok and de["thirds"] == [50.0, 100.0, 0.0]
    ok = ok and near(M.direct_d(fr, sales), 200.0 / 3 - 0.0)       # group g: upper 2 of 3 stopped, lower 0 of 1; group k has no upper half
    return ok, "D, strength, the two halves, the lead rule, the description"


# ------------------------------------------------------------------ X: the deal
def cell_x(M) -> tuple:
    data = {"NIFTY": {"sales": [{"day": "d1", "left": 2}, {"day": "d1", "left": 2}, {"day": "d2", "left": 1}]},
            "SENSEX": {"sales": [{"day": "d2", "left": 3}, {"day": "d3", "left": 4}]}}
    ok = M.classes_of(data) == {"d1": (2, None), "d2": (1, 3), "d3": (None, 4)}
    classes = {f"a{i}": (1, 3) for i in range(6)}
    classes.update({f"b{i}": (4, 1) for i in range(6)})
    classes["c0"] = (None, 2)
    rng = random.Random(11)
    draws = [M.deal(classes, rng) for _ in range(30)]
    ok = ok and all(sorted(p) == sorted(p.values()) == sorted(classes) for p in draws) and all(classes[d] == classes[p[d]] for p in draws for d in p)
    ok = ok and all(p["c0"] == "c0" for p in draws) and len({tuple(sorted(p.items())) for p in draws}) > 25
    ok = ok and any(p["a0"] != "a0" for p in draws) and any(p["b0"] != "b0" for p in draws)
    again = random.Random(11)
    ok = ok and [M.deal(classes, again) for _ in range(30)] == draws
    # the tables: each sale takes the outcome of the sale of the same time and side on the day dealt to it
    sales = [{"hm": "10:00", "side": "PUT"}, {"hm": "10:00", "side": "CALL"}, {"hm": "10:05", "side": "PUT"}, {"hm": "10:00", "side": "PUT"}, {"hm": "10:00", "side": "CALL"}]
    fr = {"by_day": {"d1": [(0, "g", "H"), (1, "g", "L"), (2, "k", "H")], "d2": [(3, "g", "L"), (4, "g", "H")]}}
    stop_at = {"d1": {("10:00", "PUT"): 1, ("10:00", "CALL"): 0, ("10:05", "PUT"): 1}, "d2": {("10:00", "PUT"): 0, ("10:00", "CALL"): 1}}
    T = M.tables(fr, sales, stop_at, {"d1": ["d1", "d2"], "d2": ["d1", "d2"]})
    ok = ok and T["d1"]["d1"] == {"g": [1, 1, 1, 0], "k": [1, 1, 0, 0]} and T["d1"]["d2"] == {"g": [1, 0, 1, 1]}
    ok = ok and T["d2"]["d2"] == {"g": [1, 1, 1, 0]} and T["d2"]["d1"] == {"g": [1, 0, 1, 1]}
    T2 = M.tables(fr, sales, stop_at, {"d1": ["d1"], "d2": ["d2"]})
    ok = ok and sorted(T2["d1"]) == ["d1"] and sorted(T2["d2"]) == ["d2"]
    # D of the whole and of each half, from the tables and one deal
    T = {"d1": {"d1": {"g": [2, 2, 2, 0]}, "d2": {"g": [2, 0, 2, 2]}}, "d2": {"d1": {"g": [1, 1, 3, 0]}, "d2": {"g": [1, 0, 3, 3], "k": [4, 4, 4, 0]}}}
    half = {"d1": 0, "d2": 1}
    same = M.dealt_d(T, half, {"d1": "d1", "d2": "d2"})
    whole = (8 * (100.0 * 2 / 3 - 100.0 * 3 / 5) + 8 * 100.0) / 16    # group g: upper 2 of 3, lower 3 of 5 (8 sales); group k: 100 (8 sales)
    ok = ok and near(same[0], whole) and near(same[1], 100.0) and near(same[2], (4 * -100.0 + 8 * 100.0) / 12)
    swap = M.dealt_d(T, half, {"d1": "d2", "d2": "d1"})
    ok = ok and near(swap[0], 100.0 * 1 / 3 - 100.0 * 2 / 5) and near(swap[1], -100.0) and near(swap[2], 100.0)
    # how many leads one deal would give
    rds = [{"few": False, "lead": True, "s_deal": [0.0, 10.0, 50.0, 20.0, 30.0], "st_deal": [True] * 5},
           {"few": False, "lead": False, "s_deal": [40.0, 0.0, 90.0, 10.0, 80.0], "st_deal": [True, True, False, True, True]},
           {"few": True, "lead": False, "s_deal": [90.0, 90.0, 90.0, 90.0, 99.0], "st_deal": [True] * 5},
           {"few": False, "lead": False, "s_deal": [4.0, 0.0, 0.0, 0.0, 0.0], "st_deal": [True] * 5}]   # its best deal is under five points
    c0 = M.chance(rds, 5, 0)
    ok = ok and c0 == {"judged": 3, "leads": 1, "deal_median": 0, "deal_95": 1, "deals_as_many": 1}
    c1 = M.chance(rds, 5, 1)                                      # one other deal may be as strong: deals 2 and 4 of the first, deal 4 of the second
    ok = ok and c1 == {"judged": 3, "leads": 1, "deal_median": 0, "deal_95": 2, "deals_as_many": 2}
    return ok, "classes, the deal inside them, the tables, D by halves, the leads of one deal"


# ------------------------------------------------------------------ B: a made-up world
BASE = date(2026, 8, 31)                                          # a Monday
TIMES = ("09:30", "10:00", "11:00", "14:30")
EXPIRY = {"NIFTY": 1, "SENSEX": 3}
ODD = (11, 4)                                                     # one Friday NIFTY counts as nine sessions from expiry: a class of one day


def vix_of(w, wd) -> tuple:
    high = (w + wd) % 2 == 0
    return 15 + (1 if high else -1) * (1 + 0.1 * w + 0.01 * wd), high


def green(w, wd) -> bool:
    return (w // 2 + wd) % 2 == 0


def world(clean: bool = False) -> dict:
    noise, data = random.Random(5), {}
    for sym in SYMS:
        sales, table = [], {}
        for w in range(12):
            for wd in range(5):
                day = (BASE + timedelta(days=7 * w + wd)).isoformat()
                left = (EXPIRY[sym] - wd) % 5
                left = 9 if (w, wd) == ODD and sym == "NIFTY" else left
                v, high = vix_of(w, wd)
                for hm in TIMES:
                    row = {"day": day, "hm": hm, "spot": 25000.0, "unit": 200.0, "defect": [], "oi_defect": False, "vix": v, "rv": v if sym == "NIFTY" else 30 - v,
                           "g_rs": noise.random(), "ret_prev_u": 1.0 if green(w, wd) else -1.0}
                    if w < 2:
                        row["atm_iv"] = v                         # seen on two weeks only: too few days
                    if w < 6:
                        row["conc"] = v                           # true in the first half ...
                    elif hm == "11:00":
                        row["conc"] = 30 - v                      # ... turned round, and thin, in the second
                    if (w, wd) == ODD:
                        row["gap_u"] = 1.0                        # seen on the one day no deal can move
                    if not clean and sym == "SENSEX" and w == 3:
                        row["defect"] = ["registered"]
                    if not clean and sym == "NIFTY" and w == 4:
                        row["oi_defect"] = True
                    table[(day, hm)] = row
                    if left == 0:
                        continue
                    for side in ("PUT", "CALL"):
                        if not clean and sym == "SENSEX" and (w, wd, hm, side) == (7, 0, "14:30", "CALL"):
                            continue                              # one sale that was never made
                        stopped = (side == "PUT") if (w, wd) == ODD else high != (side == "CALL" and hm == "14:30")
                        with_ = green(w, wd) == (side == "PUT")
                        sales.append({"symbol": sym, "week": f"w{w}", "day": day, "hm": hm, "side": side, "left": left,
                                      "short": 24800.0 if side == "PUT" else 25200.0, "long": 24550.0 if side == "PUT" else 25450.0, "credit": 50.0,
                                      "moved": None if (w == 0 and hm == "09:30") else noise.random() - 0.5, "back_day": noise.random(), "back_week": noise.random(),
                                      "c45": None if hm < "10:00" else ("WITH" if with_ else "AGAINST"), "pc": "WITH" if with_ else "AGAINST",
                                      "stopped": stopped, "rupees": -3000.0 if stopped else 2000.0})
        data[sym] = {"sales": sales, "table": table}
    return data


def own_strength(M, data, rid, beside, perm):
    """The both-index strength of one reading under one deal, by an own working sale by sale (the labels are the frame's)."""
    rd = next(r for r in M.READINGS if r[0] == rid)
    ds = []
    for sym in SYMS:
        sales = data[sym]["sales"]
        fr = M.frame(rd, sales, M.seen(sales), [data[sym]["table"].get((s["day"], s["hm"])) for s in sales], beside)
        at = {(s["day"], s["hm"], s["side"]): s["stopped"] for s in sales}
        cells = {}
        for i, s in enumerate(sales):
            st = at.get((perm[s["day"]], s["hm"], s["side"]))
            if fr["lab"][i] is None or st is None:
                continue
            c = cells.setdefault((s["left"], s["c45"]) if beside else s["left"], {"H": [0, 0], "L": [0, 0]})[fr["lab"][i]]
            c[0] += 1
            c[1] += st
        tot = w = 0.0
        for c in cells.values():
            if c["H"][0] and c["L"][0]:
                n = c["H"][0] + c["L"][0]
                tot += n * (100.0 * c["H"][1] / c["H"][0] - 100.0 * c["L"][1] / c["L"][0])
                w += n
        ds.append(tot / w if w else None)
    return 0.0 if None in ds or ds[0] * ds[1] <= 0 else min(abs(ds[0]), abs(ds[1]))


BUILT = {}


def cell_b(M) -> tuple:
    data, deals, seed, match = world(), 40, 7, 1
    res = M.build(data, deals, seed, match)
    A, B = ({x["id"]: x for x in res["passes"][n]["readings"]} for n in ("ALONE", "BESIDE DIRECTION"))
    ok = len(A) == 66 and len(B) == 65 and "E1" in A and "E1" not in B and res["deals"] == deals and res["match"] == match
    ok = ok and dict(res["classes"]) == {(1, 3): 12, (None, 2): 12, (4, 1): 12, (3, None): 12, (2, 4): 11, (9, 4): 1}
    n = {sym: len(data[sym]["sales"]) for sym in SYMS}
    ok = ok and n == {"NIFTY": 384, "SENSEX": 383} and res["joined"] == n and res["aside"] == {"NIFTY": 32, "SENSEX": 32} and res["unequal"] == 0 and res["moved"] == 0
    # the true reading is a lead in both passes; the upper half is the half that was stopped
    for P in (A, B):
        x = P["V6"]
        ok = ok and x["lead"] and not x["few"] and x["steady"] and x["matched"] == 0 and x["strength"] > 50
        ok = ok and all(x["d"][sym][0] > 50 and x["desc"][sym]["H"]["stopped"] > 80 and x["desc"][sym]["L"]["stopped"] < 30 for sym in SYMS)
        ok = ok and all(x["desc"][sym]["H"]["rupees"] < 0 < x["desc"][sym]["L"]["rupees"] and x["desc"][sym]["H"]["days"] >= 20 for sym in SYMS)
        ok = ok and x["desc"]["NIFTY"]["thirds"][0] < 20 and x["desc"]["NIFTY"]["thirds"][2] > 80
    ok = ok and A["V6"]["desc"]["SENSEX"]["L"]["n"] + A["V6"]["desc"]["SENSEX"]["H"]["n"] == 383 - 32
    ok = ok and B["V6"]["desc"]["NIFTY"]["L"]["n"] + B["V6"]["desc"]["NIFTY"]["H"]["n"] == 384 * 3 // 4     # the 09:30 sales have no first 45 minutes
    # it holds on NIFTY and is turned round on SENSEX: not a reading
    x = A["P10"]
    ok = ok and x["d"]["NIFTY"][0] > 60 and x["d"]["SENSEX"][0] < -60 and x["strength"] == 0.0 and x["matched"] == deals and not x["lead"]
    # seen on too few days
    ok = ok and A["V2"]["few"] and not A["V2"]["lead"] and A["V2"]["desc"]["NIFTY"]["H"]["days"] == 4 and A["V2"]["d"]["NIFTY"][0] > 60
    # strong over the whole window but turned round in the second half: not a lead
    x = A["B11"]
    ok = ok and not x["few"] and x["strength"] > 15 and x["matched"] <= match and not x["steady"] and not x["lead"]
    ok = ok and all(x["d"][sym][1] > 40 and x["d"][sym][2] < -60 for sym in SYMS)
    ok = ok and A["B11"]["desc"]["NIFTY"]["L"]["n"] + A["B11"]["desc"]["NIFTY"]["H"]["n"] == (6 * 4 - 4) * 8 + 6 * 4 * 2   # frozen open interest sets week 4 aside
    # it only repeats direction: graded alone, and nothing left of it beside direction
    ok = ok and A["P2"]["desc"]["NIFTY"]["H"]["n"] == 192 and A["P2"]["desc"]["NIFTY"]["L"]["n"] == 192 and B["P2"]["desc"]["NIFTY"]["H"]["n"] == 0 and B["P2"]["few"]
    ok = ok and all(B["E2"]["d"][sym] == (None, None, None) for sym in SYMS) and B["E2"]["strength"] == 0.0 and not B["E2"]["lead"] and not B["E2"]["few"]
    ok = ok and A["E2"]["desc"]["SENSEX"]["H"]["n"] == 191 and A["E2"]["d"]["SENSEX"][0] is not None
    # seen on the one day no deal can move: every deal is as strong
    x = A["P3"]
    ok = ok and near(x["strength"], 100.0) and x["matched"] == deals and x["few"] and not x["lead"] and all(near(v, 100.0) for v in x["s_deal"])
    # nothing else is a lead; the count against chance
    for P, name in ((A, "ALONE"), (B, "BESIDE DIRECTION")):
        p = res["passes"][name]
        ok = ok and [i for i, x in P.items() if x["lead"]] == ["V6"] and p["leads"] == 1 and p["judged"] == sum(not x["few"] for x in P.values())
        ok = ok and all(x["matched"] == (sum(1 for v in x["s_deal"] if v >= x["strength"]) if x["strength"] > 0 else deals) and len(x["s_deal"]) == len(x["st_deal"]) == deals
                        for x in P.values())
        ok = ok and 0 <= p["deal_median"] <= p["deal_95"] <= 3 and p["deals_as_many"] <= 12
    # the deals themselves: the same days dealt on both indices, from the seed, outcome by day, time and side
    classes, rng = M.classes_of(data), random.Random(seed)
    perms = [M.deal(classes, rng) for _ in range(deals)]
    for k in (0, 1, 17, 39):
        ok = ok and near(A["V6"]["s_deal"][k], own_strength(M, data, "V6", False, perms[k])) and near(B["B11"]["s_deal"][k], own_strength(M, data, "B11", True, perms[k]))
        ok = ok and near(A["G2"]["s_deal"][k], own_strength(M, data, "G2", False, perms[k]))
    same = {d: d for d in classes}
    ok = ok and near(A["G2"]["strength"], own_strength(M, data, "G2", False, same)) and near(B["V6"]["strength"], own_strength(M, data, "V6", True, same))
    ok = ok and len({x for x in A["G2"]["s_deal"]}) > 10
    again = M.build(data, deals, seed, match)
    ok = ok and [(x["id"], x["matched"], x["strength"]) for x in again["passes"]["ALONE"]["readings"]] == [(x["id"], x["matched"], x["strength"]) for x in A.values()]
    BUILT["lines"] = M.lines_of(A["V6"], deals, match) + M.lines_of(A["P10"], deals, match) + M.lines_of(A["V2"], deals, match) + M.lines_of(A["B11"], deals, match) \
        + M.lines_of(B["E2"], deals, match) + M.lines_of(A["G2"], deals, match)
    text = "\n".join(BUILT["lines"])
    ok = ok and text.count("LEAD") == 1 and "the two indices disagree" in text and "too few days" in text and "not the same sign in both halves" in text
    ok = ok and "not formed on both indices" in text and "matched by chance" in text and "deals as strong 0 of 40; LEAD" in text
    small = dict(A["V6"], strength=4.0, lead=False)
    ok = ok and M.verdict(small, match) == "beyond chance, but under 5 points" and M.verdict(dict(small, matched=2), match) == "matched by chance"
    ok = ok and M.verdict(dict(small, steady=False), match) == "not the same sign in both halves" and M.verdict(A["V6"], match) == "LEAD"
    return ok, f"one lead of 66 in each pass; deals as many alone {res['passes']['ALONE']['deals_as_many']}, beside {res['passes']['BESIDE DIRECTION']['deals_as_many']} of {deals}"


# ------------------------------------------------------------------ R: the run from files
SALE_COLS = ("symbol", "week", "day", "left", "hm", "side", "short", "long", "credit", "exit_ts", "exit_reason", "rupees", "move", "moved", "back_day", "back_week", "c45", "c75", "pc")


def write_world(root: str, data: dict, drop_row=None) -> dict:
    """The two kinds of input file as the earlier runs wrote them; returns their sha256."""
    os.makedirs(os.path.join(root, "runtime", "s1"))
    os.makedirs(os.path.join(root, "runtime", "read2"))
    os.makedirs(os.path.join(root, "docs", "research", "s110"))
    shas = {}
    for sym in SYMS:
        p1 = os.path.join(root, "runtime", "s1", f"ET1-{sym}-sales.csv")
        with open(p1, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(SALE_COLS)
            for i, s in enumerate(data[sym]["sales"]):
                why = "RISK_EXIT" if s["stopped"] else ("HARVEST" if i % 2 else "PLANNED_EXIT")
                r = dict(s, hm=s["hm"] + ":00", exit_ts="x", exit_reason=why, move=0.01, c75="")
                w.writerow(["" if r[k] is None else r[k] for k in SALE_COLS])
        p2 = os.path.join(root, "runtime", "read2", f"READ2-S1-{sym}.jsonl")
        with open(p2, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(json.dumps({"version": "made up", "symbol": sym, "rows": len(data[sym]["table"])}) + "\n")
            for key, r in data[sym]["table"].items():
                if key != drop_row:
                    fh.write(json.dumps(r, sort_keys=True) + "\n")
        shas[sym] = {"sales": hashlib.sha256(open(p1, "rb").read()).hexdigest(), "table": hashlib.sha256(open(p2, "rb").read()).hexdigest()}
    return shas


def run_main(M, root: str, shas: dict, text_sha=None, **patch) -> tuple:
    text = os.path.join(root, "docs", "research", "s110", M.DEFINITION)
    if not os.path.exists(text):
        open(text, "w", encoding="utf-8").write("the definition, made up\n")
    keep = {k: getattr(M, k) for k in ("ENGINE", "SALES_DIR", "TABLE_DIR", "INPUTS", "DEFINITION_SHA256", "DEALS", "MATCH", "SEED", "KNOWN", "READINGS", "direct_d")}
    M.ENGINE, M.SALES_DIR, M.TABLE_DIR = root, os.path.join(root, "runtime", "s1"), os.path.join(root, "runtime", "read2")
    M.INPUTS, M.DEFINITION_SHA256 = shas, text_sha or hashlib.sha256(open(text, "rb").read()).hexdigest()
    M.DEALS, M.MATCH, M.SEED = 40, 1, 7
    for k, v in patch.items():
        setattr(M, k, v)
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            code = M.main()
    finally:
        for k, v in keep.items():
            setattr(M, k, v)
    return code, buf.getvalue()


def cell_r(M) -> tuple:
    data = world(clean=True)
    with tempfile.TemporaryDirectory() as root:
        shas = write_world(root, data)
        # the files are read back as they were written
        ok = True
        for sym in SYMS:
            got = M.load_sales(os.path.join(root, "runtime", "s1", f"ET1-{sym}-sales.csv"))
            ok = ok and got == data[sym]["sales"] and any(s["moved"] is None for s in got) and any(s["c45"] is None for s in got) and any(not s["stopped"] for s in got)
            ok = ok and M.load_table(os.path.join(root, "runtime", "read2", f"READ2-S1-{sym}.jsonl")) == data[sym]["table"]
        code, out = run_main(M, root, shas)
        ok = ok and code == 0 and "all checks pass" in out and "Definition sha256 matches" in out and out.count("file is the registered one: YES") == 4
        ok = ok and out.count("LEAD\n") >= 2 and "PASS: ALONE" in out and "PASS: BESIDE DIRECTION" in out and "(384 of 384): YES" in out
        ok = ok and "NIFTY: 384 sales on 48 days" in out and out.count(": YES") == 9 and "NO" not in out.replace("NOT", "")
        ok = ok and "V6   " in out.split("THE LEADS, strongest first")[1].split("================")[0]
        # another definition, another input: nothing is read
        code, out = run_main(M, root, shas, text_sha="0" * 64)
        ok = ok and code == 1 and "DOES NOT MATCH" in out and "registered one" not in out
        wrong = {sym: dict(shas[sym]) for sym in SYMS}
        wrong["SENSEX"]["table"] = "0" * 64
        code, out = run_main(M, root, wrong)
        ok = ok and code == 1 and "nothing was joined" in out and "SENSEX table file is the registered one: NO" in out and "PASS: ALONE" not in out
        # a reading that can see how the sale ended; a D that the tables do not give back
        peek = M.READINGS + (("Z1", "THE SALE", "peeks at the outcome: A stopped | B not", "ab", lambda s, r: "A" if s.get("stopped") else "B"),)
        code, out = run_main(M, root, shas, KNOWN=M.KNOWN + ("stopped",), READINGS=peek)
        ok = ok and code == 1 and "A CHECK FAILED" in out and "(a reading cannot see how a sale ended): NO" in out
        code, out = run_main(M, root, shas, direct_d=lambda fr, sales: 1.0)
        ok = ok and code == 1 and "A CHECK FAILED" in out and "every reading, pass and index: NO" in out
    with tempfile.TemporaryDirectory() as root:                    # a sale whose row is not in the table
        shas = write_world(root, data, drop_row=((BASE + timedelta(days=2)).isoformat(), "11:00"))
        code, out = run_main(M, root, shas)
        ok = ok and code == 1 and "(382 of 384): NO" in out and "A CHECK FAILED" in out
    return ok, "files read back; the run end to end; a wrong definition, a wrong input, a peeking reading, a missing row"


CELLS = (("V", cell_v), ("S", cell_s), ("D", cell_d), ("X", cell_x), ("B", cell_b), ("R", cell_r))


def cells(M=DIM, only=None) -> list:
    out = []
    for name, fn in CELLS:
        if only is not None and name != only:
            continue
        try:
            ok, note = fn(M)
        except Exception as e:                                    # a planted fault may break the run outright: that is caught too
            ok, note = False, f"raised {type(e).__name__}: {e}"
        out.append((name, bool(ok), note))
    return out


MUTANTS = [
    # V
    ("the side's direction turned round", 'return 1.0 if s["side"] == "PUT" else -1.0', 'return -1.0 if s["side"] == "PUT" else 1.0', "V"),
    ("the other side's column", 'return lambda s, r: r.get(put_key if s["side"] == "PUT" else call_key)', 'return lambda s, r: r.get(call_key if s["side"] == "PUT" else put_key)', "V"),
    ("a level's pull measured the other way", 'return favour(s) * (r[level_key] - r["spot"]) / r["unit"]', 'return favour(s) * (r["spot"] - r[level_key]) / r["unit"]', "V"),
    ("cover measured from the index", 'return favour(s) * (level - s["short"]) / r["unit"]', 'return favour(s) * (level - r["spot"]) / r["unit"]', "V"),
    ("room measured to the bought strike", 'return favour(s) * (r["spot"] - s["short"]) / r["unit"]', 'return favour(s) * (r["spot"] - s["long"]) / r["unit"]', "V"),
    ("room not in units", 'return favour(s) * (r["spot"] - s["short"]) / r["unit"]', 'return favour(s) * (r["spot"] - s["short"])', "V"),
    ("credit against the strike, not the width", 'return s["credit"] / abs(s["short"] - s["long"]) if', 'return s["credit"] / s["short"] if', "V"),
    ("skew adds the two sides", 'mine - s["other"]', 'mine + s["other"]', "V"),
    ("the two states turned round", 'return None if v is None else ("A" if v else "B")', 'return None if v is None else ("B" if v else "A")', "V"),
    ("an unwinding read as fresh positions", 'if v not in ("LONG_BUILD", "SHORT_BUILD"):', 'if v not in ("LONG_BUILD", "SHORT_BUILD", "LONG_UNWIND"):', "V"),
    ("fresh positions not turned for a call spread", 'return (v == "LONG_BUILD") == (s["side"] == "PUT")', 'return v == "LONG_BUILD"', "V"),
    ("the put-call ratio not turned for the side", "favour(s) * math.log(v)", "math.log(v)", "V"),
    ("at the flip counts as above", "else r[key] > 0", "else r[key] >= 0", "V"),
    ("unchanged reads the other side's wall", '        v = r.get(put_key if s["side"] == "PUT" else call_key)', '        v = r.get(call_key if s["side"] == "PUT" else put_key)', "V"),
    ("beyond the call wall counts as inside", "0 <= v <= 1", "0 <= v", "V"),
    ("the corridor not turned for a call spread", 'def own_corr(s, r):\n    v = r.get("corr_pos")\n    return None if v is None else (v if s["side"] == "PUT" else 1 - v)',
     'def own_corr(s, r):\n    v = r.get("corr_pos")\n    return v', "V"),
    ("the ten-session range not turned for a call spread", 'v = r.get("range_pos_10d")\n    return None if v is None else (v if s["side"] == "PUT" else 1 - v)', 'v = r.get("range_pos_10d")\n    return v', "V"),
    ("E1 reads the previous close", 'ab(lambda s, r: None if s.get("c45") is None else s["c45"] == "WITH")', 'ab(lambda s, r: None if s.get("pc") is None else s["pc"] == "WITH")', "V"),
    ("E3 reads the week's pullback", 'of_sale("moved")', 'of_sale("back_week")', "V"),
    ("E4 reads the week's pullback", 'of_sale("back_day")', 'of_sale("back_week")', "V"),
    ("K1 is the credit again", '"num", richer)', '"num", lambda s, r: credit_share(s))', "V"),
    ("P2 not signed for the side", 'aligned("ret_prev_u")', 'plain("ret_prev_u")', "V"),
    ("P4 reads 60 minutes", 'aligned("ret_30_u")', 'aligned("ret_60_u")', "V"),
    ("P8 reads five sessions", 'aligned("ret_1d_pct")', 'aligned("ret_5d_pct")', "V"),
    ("G1 states turned round", 'is_state("g_sign", "POS", "NEG")', 'is_state("g_sign", "NEG", "POS")', "V"),
    ("G5 is since the previous close", 'plain("g_rs_dopen")', 'plain("g_rs_dprev")', "V"),
    ("G7 measures the pin", 'pull("g_peak")', 'pull("pin")', "V"),
    ("O1 takes the other side's strike", 'own("op_put_dist_u", "op_call_dist_u")', 'own("op_call_dist_u", "op_put_dist_u")', "V"),
    ("O2 uses the Board's walls", 'cover("op_put", "op_call")', 'cover("pw", "cw")', "V"),
    ("O3 is over 30 minutes", 'own("op_put_oi_dopen", "op_call_oi_dopen")', 'own("op_put_oi_d30", "op_call_oi_d30")', "V"),
    ("O6 is the strike's own side", 'own("oi_call_band_dopen", "oi_put_band_dopen")', 'own("oi_put_band_dopen", "oi_call_band_dopen")', "V"),
    ("O7 is since the open", 'own("oi_put_band_dprev", "oi_call_band_dprev")', 'own("oi_put_band_dopen", "oi_call_band_dopen")', "V"),
    ("O9 reads the Board's wall", 'unchanged("op_put_dopen", "op_call_dopen")', 'unchanged("pw_dopen", "cw_dopen")', "V"),
    ("B1 reads the open-interest strike", 'own("pw_dist_u", "cw_dist_u")', 'own("op_put_dist_u", "op_call_dist_u")', "V"),
    ("B2 uses the open-interest strikes", 'cover("pw", "cw")', 'cover("op_put", "op_call")', "V"),
    ("B5 reads the pin", 'above_zero("flip_dist_u")', 'above_zero("pin_dist_u")', "V"),
    ("B8 not turned for the side", '"num", own_corr)', '"num", plain("corr_pos"))', "V"),
    ("B10 measures the gamma peak", 'pull("pin")', 'pull("g_peak")', "V"),
    ("V3 is implied volatility alone", 'plain("iv_less_rv")', 'plain("atm_iv")', "V"),
    ("V5 is since the open", 'plain("atm_iv_dprev")', 'plain("atm_iv_dopen")', "V"),
    ("V8 not turned for the side", 'aligned("vix_prev_pct", -1.0)', 'aligned("vix_prev_pct", 1.0)', "V"),
    ("F1 reads the day's own futures", 'fresh("fut_state")', 'fresh("fm_class_open")', "V"),
    ("F4 not signed for the side", 'aligned("basis_dopen")', 'plain("basis_dopen")', "V"),
    ("F6 is since the open", 'plain("fm_oi_d30")', 'plain("fm_oi_dopen")', "V"),
    ("F8 is since the open", 'fresh("fm_class_30")', 'fresh("fm_class_open")', "V"),
    ("R1 not signed for the side", 'aligned("br_net")', 'plain("br_net")', "V"),
    ("R3 is since the open", 'aligned("br_net_d30")', 'aligned("br_net_dopen")', "V"),
    ("a registered defect day is read", 'if r is None or r.get("defect") or (family in CHAIN_FAMILIES and r.get("oi_defect")):', 'if r is None or (family in CHAIN_FAMILIES and r.get("oi_defect")):', "V"),
    ("frozen open interest is read", 'if r is None or r.get("defect") or (family in CHAIN_FAMILIES and r.get("oi_defect")):', 'if r is None or r.get("defect"):', "V"),
    ("frozen open interest sets every family aside", 'if r is None or r.get("defect") or (family in CHAIN_FAMILIES and r.get("oi_defect")):', 'if r is None or r.get("defect") or r.get("oi_defect"):', "V"),
    ("gamma is not a chain family", 'CHAIN_FAMILIES = ("GAMMA", "OPEN INTEREST", "BOARD")', 'CHAIN_FAMILIES = ("OPEN INTEREST", "BOARD")', "V"),
    ("the sale's own readings set aside with the table", '    if family == "THE SALE":\n        return fn(s, r or {})', '    if family == "NONE":\n        return fn(s, r or {})', "V"),
    ("a reading may see how the sale ended", '"c45", "pc", "other")', '"c45", "pc", "other", "stopped")', "V"),
    ("the other side's credit is this side's", '"CALL" if s["side"] == "PUT" else "PUT"))', 's["side"]))', "V"),
    # S
    ("half hours from 09:15", "BLOCK_FROM, BLOCK_MIN, LAST_BLOCK = 9 * 60 + 20, 30, 10", "BLOCK_FROM, BLOCK_MIN, LAST_BLOCK = 9 * 60 + 15, 30, 10", "S"),
    ("whole hours", "BLOCK_FROM, BLOCK_MIN, LAST_BLOCK = 9 * 60 + 20, 30, 10", "BLOCK_FROM, BLOCK_MIN, LAST_BLOCK = 9 * 60 + 20, 60, 10", "S"),
    ("the last ten minutes a block of their own", "BLOCK_FROM, BLOCK_MIN, LAST_BLOCK = 9 * 60 + 20, 30, 10", "BLOCK_FROM, BLOCK_MIN, LAST_BLOCK = 9 * 60 + 20, 30, 11", "S"),
    ("the median taken across times of day", '        return s["left"], (s["left"], block_of(s["hm"]))', '        return s["left"], (s["left"],)', "S"),
    ("the median taken across sessions-left", '        return s["left"], (s["left"], block_of(s["hm"]))', '        return s["left"], (block_of(s["hm"]),)', "S"),
    ("D formed across sessions-left", '        return s["left"], (s["left"], block_of(s["hm"]))', '        return 0, (s["left"], block_of(s["hm"]))', "S"),
    ("the second pass takes sales with no first 45 minutes", "    if s.get(DIRECTION) is None:\n        return None", "    if False:\n        return None", "S"),
    ("the second pass takes the median across the two states", 'return (s["left"], s[DIRECTION]), (s["left"], block_of(s["hm"]), s[DIRECTION])', 'return (s["left"], s[DIRECTION]), (s["left"], block_of(s["hm"]))', "S"),
    ("the second pass forms D across the two states", 'return (s["left"], s[DIRECTION]), (s["left"], block_of(s["hm"]), s[DIRECTION])', 'return s["left"], (s["left"], block_of(s["hm"]), s[DIRECTION])', "S"),
    ("a value at the median counts as high", 'out[i] = "H" if values[i] > med else "L"', 'out[i] = "H" if values[i] >= med else "L"', "S"),
    ("state B is the upper half", 'out[i] = "H" if values[i] == "A" else "L"', 'out[i] = "H" if values[i] == "B" else "L"', "S"),
    ("a sale outside the pass is graded", "        if v is not None and strata[i] is not None:", "        if v is not None:", "S"),
    ("thirds cut at the wrong places", "lo, hi = vs[(len(vs) - 1) // 3], vs[(2 * len(vs) - 1) // 3]", "lo, hi = vs[len(vs) // 3], vs[(2 * len(vs)) // 3]", "S"),
    ("the top third takes its edge", "out[i] = 0 if values[i] <= lo else (2 if values[i] > hi else 1)", "out[i] = 0 if values[i] <= lo else (2 if values[i] >= hi else 1)", "S"),
    ("the early half is the smaller", "int(k >= (len(days) + 1) // 2)", "int(k >= len(days) // 2)", "S"),
    ("a day with nothing graded counts in the halves", "        if lab[i] is not None:\n            by_day", "        if True:\n            by_day", "S"),
    # D
    ("groups not weighted by their sales", "            w += n\n    return tot / w if w else None", "            w += 1\n    return tot / w if w else None", "D"),
    ("D is lower less upper", "tot += n * (100.0 * c[1] / c[0] - 100.0 * c[3] / c[2])", "tot += n * (100.0 * c[3] / c[2] - 100.0 * c[1] / c[0])", "D"),
    ("D as a fraction", "tot += n * (100.0 * c[1] / c[0] - 100.0 * c[3] / c[2])", "tot += n * (c[1] / c[0] - c[3] / c[2])", "D"),
    ("the strength is the larger of the two", "    return min(abs(dn), abs(ds))", "    return max(abs(dn), abs(ds))", "D"),
    ("the strength ignores the sign", "    if dn is None or ds is None or dn * ds <= 0:", "    if dn is None or ds is None:", "D"),
    ("the late half is not asked", "    return None not in (d, a, b) and a * d > 0 and b * d > 0", "    return None not in (d, a, b) and a * d > 0", "D"),
    ("the early half is not asked", "    return None not in (d, a, b) and a * d > 0 and b * d > 0", "    return None not in (d, a, b) and b * d > 0", "D"),
    ("a lead on too few days", "    return (not few) and s >= MIN_POINTS and both_halves and matched <= match", "    return s >= MIN_POINTS and both_halves and matched <= match", "D"),
    ("a lead the two indices disagree on", "    return (not few) and s >= MIN_POINTS and both_halves and matched <= match", "    return (not few) and both_halves and matched <= match", "D"),
    ("a lead of any size", "    return (not few) and s >= MIN_POINTS and both_halves and matched <= match", "    return (not few) and s > 0 and both_halves and matched <= match", "D"),
    ("a lead must be over five points, not at five", "    return (not few) and s >= MIN_POINTS and both_halves and matched <= match", "    return (not few) and s > MIN_POINTS and both_halves and matched <= match", "D"),
    ("the floor is two points", "MIN_POINTS = 5.0 ", "MIN_POINTS = 2.0 ", "D"),
    ("a lead that turns round half way", "    return (not few) and s >= MIN_POINTS and both_halves and matched <= match", "    return (not few) and s >= MIN_POINTS and matched <= match", "D"),
    ("a lead that chance matches", "    return (not few) and s >= MIN_POINTS and both_halves and matched <= match", "    return (not few) and s >= MIN_POINTS and both_halves", "D"),
    ("a lead must be matched by fewer than the limit", "    return (not few) and s >= MIN_POINTS and both_halves and matched <= match", "    return (not few) and s >= MIN_POINTS and both_halves and matched < match", "D"),
    ("the share stopped as a fraction", '"stopped": 100.0 * sum(s["stopped"] for s in g) / len(g) if g else None,', '"stopped": 1.0 * sum(s["stopped"] for s in g) / len(g) if g else None,', "D"),
    ("days counted as sales", '"days": len({s["day"] for s in g})}', '"days": len(g)}', "D"),
    ("the two sides described the wrong way round", 'if x == w]) for w in ("L", "H")}', 'if x is not None and x != w]) for w in ("L", "H")}', "D"),
    ("the straight D counts every sale as stopped", '            c[k + 1] += int(sales[i]["stopped"])', "            c[k + 1] += 1", "D"),
    # X
    ("the classes of days ignore SENSEX", "return {d: tuple(left[sym].get(d) for sym in SYMBOLS) for d in", "return {d: tuple(left[sym].get(d) for sym in SYMBOLS[:1]) for d in", "X"),
    ("a day dealt outside its class", "        by.setdefault(classes[d], []).append(d)\n    for key in sorted(by, key=repr):", "        by.setdefault(0, []).append(d)\n    for key in sorted(by, key=repr):", "X"),
    ("no day is moved", "        rng.shuffle(to)\n", "", "X"),
    ("the outcomes stay on their own day", "            src, cells = stop_at.get(d2, {}), {}", "            src, cells = stop_at.get(d, {}), {}", "X"),
    ("the outcome of the put spread given to both sides", '                st = src.get((sales[i]["hm"], sales[i]["side"]))', '                st = src.get((sales[i]["hm"], "PUT"))', "X"),
    ("a sale never made counts as not stopped", "                if st is None:\n                    continue", "                if st is None:\n                    st = 0", "X"),
    ("upper and lower swapped in the tables", '                k = 0 if hl == "H" else 2\n                c[k] += 1\n                c[k + 1] += st', '                k = 2 if hl == "H" else 0\n                c[k] += 1\n                c[k + 1] += st', "X"),
    ("the halves are not kept apart", "        a = acc[half[d]]", "        a = acc[0]", "X"),
    ("the deal is not applied", "        for g, c in by[perm[d]].items():", "        for g, c in by[d].items():", "X"),
    ("the upper half's stops are dropped", "            x[1] += c[1]\n", "", "X"),
    ("a deal is ranked against itself", "len(ranked) - bisect.bisect_left(ranked, s) - 1 <= match", "len(ranked) - bisect.bisect_left(ranked, s) <= match", "X"),
    ("a deal's lead need not hold in both halves", 'counts[k] += s >= MIN_POINTS and x["st_deal"][k] and', "counts[k] += s >= MIN_POINTS and", "X"),
    ("a deal's lead may be of any size", 'counts[k] += s >= MIN_POINTS and x["st_deal"][k] and', 'counts[k] += s > 0 and x["st_deal"][k] and', "X"),
    ("readings on too few days counted for the deals", '        if x["few"]:\n            continue', "        if False:\n            continue", "X"),
    ("deals with as many leads counted as more", "sum(c >= found for c in counts)", "sum(c > found for c in counts)", "X"),
    ("the 95th is the median", "int(0.95 * len(srt))", "int(0.5 * len(srt))", "X"),
    # B
    ("the two indices are dealt differently", '"deals": [dealt_d(T, fr["half"], p) for p in perms]}', '"deals": [dealt_d(T, fr["half"], p) for p in (perms if sym == "NIFTY" else perms[::-1])]}', "B"),
    ("the deals do not come from the seed", "    rng = random.Random(seed)", "    rng = random.Random(seed + 1)", "B"),
    ("outcomes kept by time alone", 'stop_at[sym].setdefault(s["day"], {})[(s["hm"], s["side"])] = int(s["stopped"])', 'stop_at[sym].setdefault(s["day"], {})[(s["hm"], "PUT")] = int(s["stopped"])', "B"),
    ("the second pass keeps direction's own reading", "            if beside and rd[0] == DIRECTION_ID:\n                continue", "            if False:\n                continue", "B"),
    ("the second pass is the first again", '                fr = frame(rd, sales, known[sym], rows[sym], beside)', '                fr = frame(rd, sales, known[sym], rows[sym], False)', "B"),
    ("too few days asked of one index only", 'few = any(per[sym]["desc"][w]["days"] < MIN_DAYS for sym in SYMBOLS for w in ("L", "H"))', 'few = any(per[sym]["desc"][w]["days"] < MIN_DAYS for sym in SYMBOLS[:0] for w in ("L", "H"))', "B"),
    ("four days are enough", "MIN_DAYS = 8 ", "MIN_DAYS = 4 ", "B"),
    ("a deal as strong is not counted", "sum(1 for v in s_deal if v >= s_obs) if s_obs > 0 else deals", "sum(1 for v in s_deal if v > s_obs) if s_obs > 0 else deals", "B"),
    ("no strength counts as never matched", "sum(1 for v in s_deal if v >= s_obs) if s_obs > 0 else deals", "sum(1 for v in s_deal if v >= s_obs) if s_obs > 0 else 0", "B"),
    ("the halves rule asked of one index", '"steady": all(steady(per[sym]["obs"]) for sym in SYMBOLS),', '"steady": any(steady(per[sym]["obs"]) for sym in SYMBOLS[:0]) or True,', "B"),
    ("sales set aside counted for defects only", 'if r is not None and (r.get("defect") or r.get("oi_defect"))', 'if r is not None and r.get("defect")', "B"),
    ("the table joined by day alone", 'rows[sym] = [data[sym]["table"].get((s["day"], s["hm"])) for s in sales]', 'rows[sym] = [data[sym]["table"].get((s["day"], "11:00")) for s in sales]', "B"),
    # R
    ("the run goes on with another definition", "    if got != DEFINITION_SHA256:\n        return 1", "    if got != DEFINITION_SHA256:\n        pass", "R"),
    ("an input that is not the registered file is read", "same = os.path.exists(path) and sha_of(path) == INPUTS[sym][kind]", "same = os.path.exists(path)", "R"),
    ("a sale with no row passes", '        joined = res["joined"][sym] == n', "        joined = True", "R"),
    ("every sale counted as joined", '"joined": {sym: sum(r is not None for r in rows[sym]) for sym in SYMBOLS},', '"joined": {sym: len(rows[sym]) for sym in SYMBOLS},', "R"),
    ("the straight D is not checked", '    good = good and res["unequal"] == 0 and res["moved"] == 0', '    good = good and res["moved"] == 0', "R"),
    ("the outcome check passes anything", '    good = good and res["unequal"] == 0 and res["moved"] == 0', '    good = good and res["unequal"] == 0', "R"),
    ("the labels are not compared with the outcomes turned over", 'res["moved"] += frame(rd, flipped[sym], known_flipped[sym], rows[sym], beside)["lab"] != fr["lab"]', 'res["moved"] += 0', "R"),
    ("a failed check still returns success", "    return 0 if good else 1\n\n\nif __name__", "    return 0\n\n\nif __name__", "R"),
    ("a harvest read as a stop", '"stopped": r["exit_reason"] == "RISK_EXIT"', '"stopped": r["exit_reason"] == "HARVEST"', "R"),
    ("the time keeps its seconds", '"hm": r["hm"][:5]', '"hm": r["hm"]', "R"),
    ("the table's head line read as a row", "        next(fh)                                                  # the head line\n", "", "R"),
    ("an empty state kept as text", '"c45": r["c45"] or None', '"c45": r["c45"]', "R"),
    ("an empty figure read as nought", 'return None if x in ("", None) else float(x)', 'return 0.0 if x in ("", None) else float(x)', "R"),
    ("the run deals a fixed number whatever is set", "    res = build(data, DEALS, SEED, MATCH)", "    res = build(data, 3, SEED, MATCH)", "R"),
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
        mod.__file__ = str(REPO / "run_dim1.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"DIM1 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
