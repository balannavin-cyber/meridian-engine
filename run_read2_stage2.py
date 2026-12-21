#!/usr/bin/env python3
"""READ-2 stage 2, the thirteen weeks: the atlas. What the index did after each moment, against each reading.

The frozen design is docs/research/s110/meridian_trade_READ2_every_moment_read_v0.1_DESIGN_2026-12-21.md
(operator, 2026-12-21 16:04 IST: "freeze"; sections 3.2, 6 and 7). DISCOVERY: it describes; it gives no verdict and
adds no rule. It reads the registered stage 1 tables (runtime/read2/READ2-S1-<INDEX>.jsonl) and the index's own
one-minute path, inside each index's window and on no reserved day.

Outcomes (design 3.2), from the first index point AFTER a moment to the end of each horizon: 30 minutes, 60 minutes,
to 15:10 that day (close), to 15:10 of the next session in the table (next), to 13:30 on the expiry day (exp).
  mv   the signed move            up, dn   the largest move up and down          rng   high less low
  cont the move in the direction of the last 30 minutes (positive: it went on)
  put-side and call-side levels (the Board's walls; the largest open-interest strikes): reached, and beyond at the end
  pin and net-peak strike: how much nearer the index ended;   the day's open and the start of the last 60-minute
  move: crossed back by the end;   the previous day's high and low: beyond at the end
Moves are in units: the row's one-day unit times the square root of (session minutes in the horizon / 375).

How it is read (design 7):
  * the clock is taken out of both sides: a reading is graded in fifths among rows of the SAME time of day and index;
    every outcome is measured against the mean of that outcome at the same time of day and index;
  * a cell is one reading against one outcome. D = mean outcome in the top fifth less the bottom fifth;
  * a cell is STABLE when D has the same sign on both indices and in both halves of the period, each of the four
    resting on at least 20 rows and 5 days in each fifth;
  * the chance count: the number of stable cells among the primary outcomes, against the same count with whole days
    of outcomes dealt among the days (the same deal on both indices), 200 times. By chance
    alone a cell is stable about one time in eight, so the count is read against the deals, never against zero.
Rows are not independent trials; days are shown behind every figure.

v2 (register addendum 109; the operator's "go" of 22 Dec 2026 04:41 IST), after the first atlas was read (addendum 108):
  * a reading is halved over the sessions on which IT exists, so a reading with a short history is still tested;
  * an outcome that runs to the expiry is graded and centred among rows of the same time of day AND the same number
    of sessions left, so far-from-expiry days are not compared with near ones;
  * IN ORDER takes the SIZE of a push and asks whether the index went on in the push's own direction;
  * range is also given in plain per cent of the index (rngp), beside the VIX-scaled one;
  * WALLS AND PIN AGAINST ORDINARY STRIKES: every first reach of a strike on a day, a strike with a role against
    strikes with none reached from the same side on the same days. Both were reached, so distance cancels.

  python3 -u run_read2_stage2.py
"""
from __future__ import annotations

import bisect
import hashlib
import json
import math
import os
import random
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_read2_stage1 as S1  # noqa: E402

VERSION = "READ2-S2-v2 (design v0.1; the thirteen weeks; atlas, corrected)"
DEFINITION_SHA256 = S1.DEFINITION_SHA256
TABLES = {"NIFTY": "8e3e711be4b66c8bb1ead352f6a0d2d16ee9cfbc31244c22e9121a8483f9f74a",
          "SENSEX": "2faa5fc7b18438002a2e5eb6e562909e733a8cf5073a454e241ff729311b2964"}
DAY_END, EXPIRY_END, SESSION_MIN = time(15, 10), time(13, 30), 375.0
HORIZONS = ("30", "60", "close", "next", "exp")
END_MAX_AGE = timedelta(minutes=2)
MIN_AT_TIME, MIN_ROWS, MIN_DAYS = 10, 20, 5
SHUFFLES, SEED = 200, 20261221
PRIMARY = ("rng_30", "rng_60", "rng_close", "rng_next", "rng_exp", "up_close", "dn_close",                     # how far
           "pw_brk_close", "cw_brk_close", "op_put_brk_close", "op_call_brk_close", "pin_closer_close", "orig_back_60",  # which levels
           "mv_60", "mv_close", "mv_next", "mv_exp", "cont_60", "cont_close")                                 # which way
FAMILY = {
    "price": ("ret_open_u", "ret_prev_u", "ret_30_u", "ret_60_u", "range_u", "from_high_u", "from_low_u", "gap_u", "ret_5d_pct", "range_pos_10d", "rv", "abs_ret_open_u"),
    "gamma": ("g_rs", "g_rs_d30", "g_rs_d60", "g_rs_dopen", "g_rs_dprev", "g_top", "g_hhi", "g_peak_dist_u", "g_sign_held", "abs_g_peak_dist_u"),
    "oi strikes": ("op_put_dist_u", "op_call_dist_u", "op_put_oi_d30", "op_call_oi_d30", "op_put_oi_dopen", "op_call_oi_dopen",
                   "oi_put_band_d30", "oi_call_band_d30", "oi_put_band_dopen", "oi_call_band_dopen", "pcr_band"),
    "board": ("pw_dist_u", "cw_dist_u", "corr_w_u", "corr_pos", "pin_dist_u", "abs_pin_dist_u", "flip_dist_u", "pin_held", "conc",
              "pw_oi_d30", "cw_oi_d30", "pw_oi_dopen", "cw_oi_dopen"),
    "premium": ("em_u", "atm_iv", "iv_less_rv", "atm_iv_d30", "atm_iv_dopen", "atm_iv_dprev", "vix_prev_pct", "vix_d30", "vix_dopen"),
    "futures": ("fut_px_chg_pct", "fut_oi_chg_pct", "basis", "basis_d30", "basis_dopen", "fm_px_d30", "fm_oi_d30", "fm_oi_d60", "fm_px_dopen", "fm_oi_dopen"),
    "breadth": ("br_net", "br_net_d30", "br_net_dopen", "br_score"),
}
READINGS = tuple(k for fam in FAMILY.values() for k in fam)
GRADIENTS = (("g_rs", "rng_60"), ("g_rs", "rng_close"), ("iv_less_rv", "rng_close"), ("range_u", "rng_close"), ("corr_w_u", "rng_close"),
             ("pw_dist_u", "pw_brk_close"), ("cw_dist_u", "cw_brk_close"), ("pw_oi_d30", "pw_brk_close"), ("cw_oi_d30", "cw_brk_close"),
             ("abs_pin_dist_u", "pin_closer_close"), ("ret_30_u", "mv_60"), ("fm_oi_d30", "cont_60"), ("fm_px_d30", "mv_60"),
             ("br_net_d30", "mv_60"), ("basis_d30", "mv_60"), ("fut_oi_chg_pct", "mv_close"), ("vix_d30", "rng_60"))
PRESSURE = ("ret_30_u", "fm_px_d30", "br_net_d30", "basis_d30")
GAMMA_OUTS = ("rng_60", "rngp_60", "rng_close", "rngp_close")
STEP = {"NIFTY": 50.0, "SENSEX": 100.0}                 # the strike grid (SC-2 v1, section 2); checked against the tables at run time
ROUND_STEPS, RACE_U, LAST_REACH, DRAWS = 10, 0.25, time(14, 10), 2000
# (the row's field, the side it is reached from: 1 from below, -1 from above, 0 either, what is asked of it)
ROLES = (("op_call", 1, ("back", "beyond")), ("op_put", -1, ("back", "beyond")), ("cw", 1, ("back", "beyond")), ("pw", -1, ("back", "beyond")),
         ("pin", 0, ("near", "back")), ("g_peak", 0, ("near", "back")))
ROLE_NAME = {"op_call": "largest call OI strike, from below", "op_put": "largest put OI strike, from above", "cw": "Board call wall, from below",
             "pw": "Board put wall, from above", "pin": "Board pin, either side", "g_peak": "gamma peak strike, either side"}


# ------------------------------------------------------------------ outcomes
def sign(x) -> int:
    return 0 if not x else (1 if x > 0 else -1)


def session_minutes(T: datetime, end: datetime, sessions_between: int) -> float:
    """Trading minutes from T to end: the rest of T's session (to 15:30), whole sessions between, and end's own from 09:15."""
    if end.date() == T.date():
        return (end - T).total_seconds() / 60.0
    first = (datetime.combine(T.date(), S1.SESSION[1], T.tzinfo) - T).total_seconds() / 60.0
    last = (end - datetime.combine(end.date(), S1.SESSION[0], end.tzinfo)).total_seconds() / 60.0
    return first + SESSION_MIN * sessions_between + last


def ends_of(T: datetime, days: list, week: str) -> dict:
    """{horizon: (end, sessions strictly between)} for the horizons that exist for this moment. days: the table's sessions."""
    d, IST = T.date(), T.tzinfo
    close = datetime.combine(d, DAY_END, IST)
    out = {}
    for h in (30, 60):
        if T + timedelta(minutes=h) <= close:
            out[str(h)] = (T + timedelta(minutes=h), 0)
    if T < close:
        out["close"] = (close, 0)
    i = bisect.bisect_right(days, d)
    if i < len(days):
        out["next"] = (datetime.combine(days[i], DAY_END, IST), 0)
    e = date.fromisoformat(week)
    if e in days:
        end = datetime.combine(e, EXPIRY_END, IST)
        if T < end:
            out["exp"] = (end, max(0, bisect.bisect_left(days, e) - bisect.bisect_right(days, d)))
    return out


def after(path, T: datetime, end: datetime):
    """(the index at the end, the highest and the lowest) over points stamped AFTER T and at or before end; None if the end is unknown."""
    i, j = bisect.bisect_right(path[0], T), bisect.bisect_right(path[0], end)
    if j <= i or end - path[0][j - 1] > END_MAX_AGE:
        return None
    seg = path[1][i:j]
    return seg[-1], max(seg), min(seg)


def outcomes(row: dict, path, days: list, prev_hi_lo, IST) -> dict:
    """What followed one row. Uses the row's own index price and unit, and index points after its moment only."""
    out = {}
    s0, u = row.get("spot"), row.get("unit")
    if s0 is None or not u:
        return out
    T = datetime.combine(date.fromisoformat(row["day"]), time.fromisoformat(row["hm"]), IST)
    back = {"open": None if row.get("ret_open_u") is None else s0 - row["ret_open_u"] * u,
            "orig": None if row.get("ret_60_u") is None else s0 - row["ret_60_u"] * u}
    for h, (end, between) in ends_of(T, days, row["week"]).items():
        got = after(path, T, end)
        if got is None:
            continue
        s1, hi, lo = got
        uh = u * math.sqrt(session_minutes(T, end, between) / SESSION_MIN)
        out.update({f"mv_{h}": (s1 - s0) / uh, f"up_{h}": (max(hi, s0) - s0) / uh, f"dn_{h}": (s0 - min(lo, s0)) / uh,
                    f"rng_{h}": (max(hi, s0) - min(lo, s0)) / uh})
        if h in ("30", "60", "close"):
            out[f"rngp_{h}"] = (max(hi, s0) - min(lo, s0)) / s0 * 100.0          # plain per cent of the index: no VIX in it
        if h in ("30", "60", "close") and sign(row.get("ret_30_u")):
            out[f"cont_{h}"] = sign(row["ret_30_u"]) * (s1 - s0) / uh
        if h not in ("60", "close", "exp"):
            continue
        for name, level, below in (("pw", row.get("pw"), True), ("cw", row.get("cw"), False), ("op_put", row.get("op_put"), True), ("op_call", row.get("op_call"), False)):
            if level is None or (s0 <= level if below else s0 >= level):          # a level already reached or passed is not asked
                continue
            out[f"{name}_tch_{h}"] = float(lo <= level if below else hi >= level)
            out[f"{name}_brk_{h}"] = float(s1 < level if below else s1 > level)
        for name, level in (("pin", row.get("pin")), ("peak", row.get("g_peak"))):
            if level is not None:
                out[f"{name}_closer_{h}"] = (abs(s0 - level) - abs(s1 - level)) / uh
        for name, level in back.items():
            if level is not None and sign(s0 - level):
                out[f"{name}_back_{h}"] = float(sign(s1 - level) != sign(s0 - level))
        if prev_hi_lo is not None and h == "close":
            if s0 < prev_hi_lo[0]:
                out["pdh_brk_close"] = float(s1 > prev_hi_lo[0])
            if s0 > prev_hi_lo[1]:
                out["pdl_brk_close"] = float(s1 < prev_hi_lo[1])
    return out


def derive(row: dict) -> None:
    for k in ("ret_open_u", "pin_dist_u", "g_peak_dist_u") + PRESSURE:
        row["abs_" + k] = None if row.get(k) is None else abs(row[k])


# ------------------------------------------------------------------ grading and cells
def by_time(r: dict):
    return r["hm"]


def by_left_time(r: dict):
    return (r.get("left"), r["hm"])


def group_of(outcome: str):
    """An outcome that runs to the expiry is compared only among rows with the same number of sessions left."""
    return by_left_time if outcome.endswith("_exp") else by_time


def fifths(rows: list, key: str, group=by_time) -> list:
    """The fifth (1 to 5) of each row's reading among rows of the same group (time of day); None where it cannot be graded."""
    by = {}
    for r in rows:
        if r.get(key) is not None:
            by.setdefault(group(r), []).append(float(r[key]))
    for v in by.values():
        v.sort()
    out = []
    for r in rows:
        v = by.get(group(r))
        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME or v[0] == v[-1]:
            out.append(None)
        else:
            out.append(min(4, bisect.bisect_left(v, float(r[key])) * 5 // len(v)) + 1)
    return out


def centred(rows: list, outs: list, key: str, group=by_time) -> list:
    """Each row's outcome less the mean of that outcome in the same group (time of day). None stays None."""
    tot = {}
    for r, o in zip(rows, outs):
        if o.get(key) is not None:
            a = tot.setdefault(group(r), [0.0, 0])
            a[0] += o[key]
            a[1] += 1
    return [None if o.get(key) is None else o[key] - tot[group(r)][0] / tot[group(r)][1] for r, o in zip(rows, outs)]


def second_half_from(grade: list, dpos: list) -> int:
    """The day position at which a reading's second half starts: the middle of the sessions on which it is graded."""
    ds = sorted({d for g, d in zip(grade, dpos) if g is not None})
    return ds[len(ds) // 2] if ds else 0


def d_of(grade: list, value: list, dpos: list, pick=None) -> dict:
    """D = mean in the top fifth less the bottom fifth, over rows where pick(day position) holds. With rows and days."""
    acc = {1: [0.0, 0, set()], 5: [0.0, 0, set()]}
    for g, v, d in zip(grade, value, dpos):
        if g in acc and v is not None and (pick is None or pick(d)):
            a = acc[g]
            a[0] += v
            a[1] += 1
            a[2].add(d)
    lo, hi = acc[1], acc[5]
    thin = min(lo[1], hi[1]) < MIN_ROWS or min(len(lo[2]), len(hi[2])) < MIN_DAYS
    return {"D": None if thin else hi[0] / hi[1] - lo[0] / lo[1], "rows": (lo[1], hi[1]), "days": (len(lo[2]), len(hi[2]))}


def stable(ds: list) -> bool:
    """The four D (two indices, two halves) all exist and share one sign."""
    return all(x is not None and x != 0 for x in ds) and len({x > 0 for x in ds}) == 1


def gradient(grade: list, value: list) -> list:
    acc = {k: [0.0, 0] for k in range(1, 6)}
    for g, v in zip(grade, value):
        if g is not None and v is not None:
            acc[g][0] += v
            acc[g][1] += 1
    return [None if not n else s / n for s, n in (acc[k] for k in range(1, 6))]


# ------------------------------------------------------------------ the atlas
def prepare(sym_rows: dict, paths: dict, IST) -> dict:
    """Per index: rows, day positions, outcomes. Nothing is compared here."""
    data = {}
    for sym, rows in sym_rows.items():
        days = sorted({date.fromisoformat(r["day"]) for r in rows})
        pos = {d.isoformat(): i for i, d in enumerate(days)}
        hilo = {}
        for i, d in enumerate(days[1:], 1):
            a, b = bisect.bisect_left(paths[sym][0], datetime.combine(days[i - 1], S1.SESSION[0], IST)), bisect.bisect_right(paths[sym][0], datetime.combine(days[i - 1], DAY_END, IST))
            if b > a:
                hilo[d.isoformat()] = (max(paths[sym][1][a:b]), min(paths[sym][1][a:b]))
        outs = []
        for r in rows:
            derive(r)
            outs.append(outcomes(r, paths[sym], days, hilo.get(r["day"]), IST))
        data[sym] = {"rows": rows, "outs": outs, "dpos": [pos[r["day"]] for r in rows], "days": days}
    return data


def cells_of(data: dict, readings=READINGS, outs=None) -> dict:
    """{(reading, outcome): the four D with their rows and days}. outs: the outcome names to use (default: all found)."""
    syms = sorted(data)
    names = outs or sorted({k for s in syms for o in data[s]["outs"] for k in o})
    grade = {(s, k): fifths(data[s]["rows"], k) for s in syms for k in readings}
    if any(o.endswith("_exp") for o in names):
        grade.update({(s, k, "exp"): fifths(data[s]["rows"], k, by_left_time) for s in syms for k in readings})
    value = {(s, o): centred(data[s]["rows"], data[s]["outs"], o, group_of(o)) for s in syms for o in names}
    res = {}
    for k in readings:
        for o in names:
            parts = {}
            for s in syms:
                g = grade[(s, k, "exp")] if o.endswith("_exp") else grade[(s, k)]
                h = second_half_from(grade[(s, k)], data[s]["dpos"])
                parts[s] = {"all": d_of(g, value[(s, o)], data[s]["dpos"]),
                            "h1": d_of(g, value[(s, o)], data[s]["dpos"], lambda d, h=h: d < h),
                            "h2": d_of(g, value[(s, o)], data[s]["dpos"], lambda d, h=h: d >= h)}
            four = [parts[s][x]["D"] for s in syms for x in ("h1", "h2")]
            res[(k, o)] = {"parts": parts, "stable": stable(four), "four": four}
    return res, grade, value


def chance(data: dict, readings=READINGS, outs=PRIMARY, shuffles: int = SHUFFLES, seed: int = SEED, say=None) -> dict:
    """Stable cells among (readings x outs), and the same count with whole days of outcomes dealt to other days."""
    syms = sorted(data)
    kind_of = {o: int(o.endswith("_exp")) for o in outs}
    kinds = sorted(set(kind_of.values()))
    grade = {(s, k, kind): fifths(data[s]["rows"], k, by_left_time if kind else by_time) for s in syms for k in readings for kind in kinds}
    value = {(s, o): centred(data[s]["rows"], data[s]["outs"], o, group_of(o)) for s in syms for o in outs}
    n_hm = len({r["hm"] for s in syms for r in data[s]["rows"]})
    hm_pos = {hm: i for i, hm in enumerate(sorted({r["hm"] for s in syms for r in data[s]["rows"]}))}
    # per index: for each reading, half and end (bottom, top): {day position: [time-of-day positions]}
    members, table = {}, {}
    for s in syms:
        rows, dpos = data[s]["rows"], data[s]["dpos"]
        for k in readings:
            h = second_half_from(fifths(rows, k), dpos)
            for kind in kinds:
                m = {(half, g): {} for half in (0, 1) for g in (1, 5)}
                for r, g, d in zip(rows, grade[(s, k, kind)], dpos):
                    if g in (1, 5):
                        m[(int(d >= h), g)].setdefault(d, []).append(hm_pos[r["hm"]])
                members[(s, k, kind)] = m
        for o in outs:
            v = [[0.0] * n_hm for _ in data[s]["days"]]
            has = [[0] * n_hm for _ in data[s]["days"]]
            for r, x, d in zip(rows, value[(s, o)], dpos):
                if x is not None:
                    v[d][hm_pos[r["hm"]]], has[d][hm_pos[r["hm"]]] = x, 1
            table[(s, o)] = (v, has)

    def count(deal: dict) -> tuple:
        n, strength = 0, []
        for k in readings:
            for o in outs:
                four, kind = [], kind_of[o]
                for s in syms:
                    v, has = table[(s, o)]
                    mine = members[(s, k, kind)]
                    for half in (0, 1):
                        mean = {}
                        for g in (1, 5):
                            tot, cnt, nd = 0.0, 0, 0
                            for d, ps in mine[(half, g)].items():
                                src = deal[s][d]
                                c = sum(map(has[src].__getitem__, ps))
                                if c:
                                    tot += sum(map(v[src].__getitem__, ps))
                                    cnt += c
                                    nd += 1
                            mean[g] = None if cnt < MIN_ROWS or nd < MIN_DAYS else tot / cnt
                        four.append(None if None in mean.values() else mean[5] - mean[1])
                ok = stable(four)
                n += ok
                strength.append(min(abs(x) for x in four) if ok else 0.0)
        return n, strength

    same = {s: list(range(len(data[s]["days"]))) for s in syms}
    observed, strong = count(same)
    as_strong, deals_strength = [0] * len(strong), []
    rng, dealt = random.Random(seed), []
    one_deal = len({len(data[s]["days"]) for s in syms}) == 1
    for i in range(shuffles):
        base = deal_days(len(data[syms[0]]["days"]), rng)
        deal = {}
        for s in syms:
            if one_deal:
                deal[s] = base
            else:
                deal[s] = deal_days(len(data[s]["days"]), rng)
        n, st = count(deal)
        dealt.append(n)
        deals_strength.append(st)
        for c, (a, b) in enumerate(zip(st, strong)):
            as_strong[c] += b > 0 and a >= b
        if say and (i + 1) % 20 == 0:
            say(f"  progress {i + 1} of {shuffles}")
    srt = sorted(dealt)
    alone = sum(1 for c in range(len(strong)) if strong[c] > 0 and as_strong[c] == 0)
    tally = [0] * len(deals_strength)                              # for each deal: the cells where it alone is strongest, of all deals and the observed
    for c in range(len(strong)):
        col = sorted(((st[c], j) for j, st in enumerate(deals_strength)), reverse=True)[:2]
        if col and col[0][0] > 0 and col[0][0] > strong[c] and (len(col) == 1 or col[0][0] > col[1][0]):
            tally[col[0][1]] += 1
    alone_dealt = sorted(tally)
    names = [(k, o) for k in readings for o in outs]
    return {"per_cell": {f"{k}|{o}": {"strength": strong[c], "deals_as_strong": as_strong[c] if strong[c] > 0 else None} for c, (k, o) in enumerate(names)},
            "alone": alone, "alone_dealt_median": alone_dealt[len(alone_dealt) // 2] if alone_dealt else None,
            "alone_dealt_p95": alone_dealt[min(len(alone_dealt) - 1, int(math.ceil(0.95 * len(alone_dealt))) - 1)] if alone_dealt else None,
            "cells": len(readings) * len(outs), "observed": observed, "dealt": dealt, "median": srt[len(srt) // 2] if srt else None,
            "p95": srt[min(len(srt) - 1, int(math.ceil(0.95 * len(srt))) - 1)] if srt else None,
            "beaten": sum(observed > x for x in dealt), "one_deal_for_both": one_deal}


def deal_days(n: int, rng) -> list:
    """A deal of n days: an ordinary shuffle. (Forbidding a day its own outcomes was tried in the build and biases the
    count against a real relation, because the other days of the same time of day sit below the mean of a high one.)"""
    p = list(range(n))
    rng.shuffle(p)
    return p


def in_order(data: dict, by: str = "g_rs", shuffles: int = SHUFFLES, seed: int = SEED + 1) -> dict:
    """Design 3.4 by the SIZE of a push. For each pressure reading, among its large pushes (the top two fifths of its
    size for that time of day): the mean carry over the next 60 minutes, where `by` is in its upper two fifths (damped)
    and where it is in its lower two (amplified). Carry is the index's move in the push's own direction, in units.
    gap = amplified less damped. Then the same with whole days of outcomes dealt among the days."""
    syms = sorted(data)
    hm_pos = {hm: i for i, hm in enumerate(sorted({r["hm"] for s in syms for r in data[s]["rows"]}))}
    members, mv = {}, {}
    for s in syms:
        rows, dpos = data[s]["rows"], data[s]["dpos"]
        cond = fifths(rows, by)
        t = [[None] * len(hm_pos) for _ in data[s]["days"]]
        for r, o, d in zip(rows, data[s]["outs"], dpos):
            t[d][hm_pos[r["hm"]]] = o.get("mv_60")
        mv[s] = t
        for k in PRESSURE:
            size = fifths(rows, "abs_" + k)
            m = {"damped": [], "amplified": []}
            for r, c, z, d in zip(rows, cond, size, dpos):
                if z in (4, 5) and sign(r.get(k)) and c is not None and c != 3:
                    m["damped" if c in (4, 5) else "amplified"].append((d, hm_pos[r["hm"]], sign(r[k])))
            members[(s, k)] = m

    def carry(s, k, state, deal):
        tot, n, days = 0.0, 0, set()
        for d, p, sg in members[(s, k)][state]:
            x = mv[s][deal[d]][p]
            if x is not None:
                tot += sg * x
                n += 1
                days.add(d)
        return {"mean": None if n < MIN_ROWS or len(days) < MIN_DAYS else tot / n, "rows": n, "days": len(days)}

    def gaps(deals: dict) -> dict:
        out = {}
        for s in syms:
            for k in PRESSURE:
                a, b = carry(s, k, "amplified", deals[s]), carry(s, k, "damped", deals[s])
                out[(s, k)] = {"amplified": a, "damped": b, "gap": None if a["mean"] is None or b["mean"] is None else a["mean"] - b["mean"]}
        return out

    def strength(g: dict, k: str, side=None):
        """The smaller gap of the indices when all share one sign (and `side`, if given); else None."""
        v = [g[(s, k)]["gap"] for s in syms]
        if any(x is None or x == 0 for x in v) or len({x > 0 for x in v}) != 1 or (side is not None and (v[0] > 0) != side):
            return None
        return min(abs(x) for x in v)

    obs = gaps({s: list(range(len(data[s]["days"]))) for s in syms})
    rng, as_strong = random.Random(seed), {k: 0 for k in PRESSURE}
    one_deal = len({len(data[s]["days"]) for s in syms}) == 1
    for _ in range(shuffles):
        base = deal_days(len(data[syms[0]]["days"]), rng)
        g = gaps({s: base if one_deal else deal_days(len(data[s]["days"]), rng) for s in syms})
        for k in PRESSURE:
            mine = strength(obs, k)
            if mine is not None:
                theirs = strength(g, k, obs[(syms[0], k)]["gap"] > 0)
                as_strong[k] += theirs is not None and theirs >= mine
    return {"cells": {f"{s}|{k}": v for (s, k), v in obs.items()}, "deals": shuffles,
            "as_strong": {k: (as_strong[k] if strength(obs, k) is not None else None) for k in PRESSURE}}


# ------------------------------------------------------------------ walls and pin against ordinary strikes
def encounters(sym: str, rows: list, path, IST) -> list:
    """Every first reach of a strike on a day, what was known of that strike just before, and what followed.

    A reach: two consecutive index points of one day with the strike strictly ahead of the first and at or behind the
    second (from below: p0 < K <= p1; from above: p0 > K >= p1). Only the first reach of a strike from each side on a
    day, after the day's first row and by 14:10. The strike's roles are read from the last row AT OR BEFORE the reach.
    What followed, on the index points from the reach to 15:10:
      back    1 if the index first went RACE_U of the row's unit back to the side it came from; 0 if it first went
              that far beyond; None if neither happened
      beyond  1 if the index at 15:10 is beyond the strike in the direction of the reach
      near    1 if the index at 15:10 is within RACE_U of the unit of the strike
    """
    step, (ts, vs) = STEP[sym], path
    by_day = {}
    for r in rows:
        by_day.setdefault(r["day"], []).append(r)
    out = []
    for n_day, (day, rs) in enumerate(sorted(by_day.items())):
        rs = sorted(rs, key=lambda r: r["hm"])
        d = date.fromisoformat(day)
        times = [datetime.combine(d, time.fromisoformat(r["hm"]), IST) for r in rs]
        close = datetime.combine(d, DAY_END, IST)
        a, b = bisect.bisect_left(ts, times[0]), bisect.bisect_right(ts, close)
        if b - a < 2:
            continue
        end = vs[b - 1] if close - ts[b - 1] <= END_MAX_AGE else None
        last, seen = datetime.combine(d, LAST_REACH, IST), set()
        for i in range(a + 1, b):
            if ts[i] > last:
                break
            p0, p1 = vs[i - 1], vs[i]
            if p0 == p1:
                continue
            side = 1 if p1 > p0 else -1
            k = (math.floor(p0 / step) + 1) * step if side == 1 else math.ceil(p1 / step) * step
            while (k <= p1) if side == 1 else (k < p0):
                key, K = (k, side), k
                k += step
                if key in seen:
                    continue
                seen.add(key)
                row = rs[bisect.bisect_right(times, ts[i]) - 1]
                u = row.get("unit")
                if not u:
                    continue
                A, back = RACE_U * u, None
                for j in range(i, b):
                    x = side * (vs[j] - K)
                    if x >= A:
                        back = 0.0
                        break
                    if x <= -A:
                        back = 1.0
                        break
                out.append({"sym": sym, "day": day, "d": n_day, "strike": K, "side": side, "t": ts[i],
                            "roles": sorted(name for name, _, _ in ROLES if row.get(name) is not None and abs(row[name] - K) < 1e-6),
                            "round": round(K / step) % ROUND_STEPS == 0, "back": back,
                            "beyond": None if end is None else float(side * (end - K) > 0),
                            "near": None if end is None else float(abs(end - K) <= A)})
    return out


def wall_test(enc: list, role: str, side: int, y: str, draws: int = DRAWS, seed: int = SEED + 2) -> dict:
    """Reaches of a strike holding `role` against reaches of strikes with no role, from the same side, on outcome y.

    Pooled shares with their reaches and days; then the same-day gap: over the index-days that hold both kinds, the
    mean of (role share less ordinary share). Chance: the labels are reshuffled inside each index-day, `draws` times;
    'as far' counts the reshuffles whose gap is at least as far from zero on the observed side."""
    use = [e for e in enc if e[y] is not None and (side == 0 or e["side"] == side)]
    W, O = [e for e in use if role in e["roles"]], [e for e in use if not e["roles"]]

    def share(g):
        return {"share": (sum(e[y] for e in g) / len(g)) if g else None, "n": len(g), "days": len({(e["sym"], e["day"]) for e in g})}
    blocks = {}
    for tag, g in (("w", W), ("o", O)):
        for e in g:
            blocks.setdefault((e["sym"], e["day"]), {"w": [], "o": []})[tag].append(e[y])
    both = [(v["w"], v["o"]) for _, v in sorted(blocks.items()) if v["w"] and v["o"]]
    out = {"role": share(W), "ordinary": share(O), "ordinary_round": share([e for e in O if e["round"]]), "blocks": len(both), "gap": None, "as_far": None, "draws": draws}
    if len(both) < MIN_DAYS:
        return out

    def gap(pairs):
        return sum(sum(w) / len(w) - sum(o) / len(o) for w, o in pairs) / len(pairs)
    obs = gap(both)
    rng, far = random.Random(seed), 0
    for _ in range(draws):
        dealt = []
        for w, o in both:
            pool = w + o
            rng.shuffle(pool)
            dealt.append((pool[:len(w)], pool[len(w):]))
        g = gap(dealt)
        far += (g >= obs) if obs > 0 else (g <= obs) if obs < 0 else True
    out.update(gap=obs, as_far=far)
    return out


def walls(enc_by_sym: dict, draws: int = DRAWS) -> dict:
    """Every role's test, per index and for both together."""
    out = {}
    scopes = [(s, enc_by_sym[s]) for s in sorted(enc_by_sym)] + [("BOTH", [e for s in sorted(enc_by_sym) for e in enc_by_sym[s]])]
    for role, side, asks in ROLES:
        for y in asks:
            for name, enc in scopes:
                out[f"{role}|{y}|{name}"] = wall_test(enc, role, side, y, draws)
    return out


def on_grid(sym: str, rows: list) -> dict:
    """For each role: the share of its stored levels that lie on the strike grid."""
    out = {}
    for role, _, _ in ROLES:
        v = [r[role] for r in rows if r.get(role) is not None]
        out[role] = (sum(1 for x in v if abs(x / STEP[sym] - round(x / STEP[sym])) < 1e-9) / len(v)) if v else None
    return out


# ------------------------------------------------------------------ read, report
def load_rows(sym: str, folder: str) -> list:
    raw = open(os.path.join(folder, f"READ2-S1-{sym}.jsonl"), "rb").read()
    if hashlib.sha256(raw).hexdigest() != TABLES[sym]:
        raise SystemExit(f"READ2-S1-{sym}.jsonl: sha256 is not the registered one (register addendum 106)")
    lines = raw.decode("utf-8").splitlines()
    return [json.loads(x) for x in lines[1:]]


def load_path(symbol: str, lo: date, hi: date, read) -> tuple:
    """The index's one-minute points inside the session, lo to hi (exclusive). Refuses the window end and reserved days."""
    import replay_situations as RS
    import run_read1_stage0 as RD
    import run_x1_put_wall as X1
    if hi > date.fromisoformat(X1.WINDOW_END[symbol]):
        raise SystemExit(f"REFUSED: {symbol} window to {hi} passes the window end")
    d = lo
    while d < hi:
        if d.weekday() < 5:
            RS.refuse_reserved(symbol, d)
        d += timedelta(days=1)
    pts = []
    for a, b in RD.chunks(lo, hi, 7):
        pts += [(RS.ts(r["ts"]), float(r["spot"])) for r in read(
            f"select ts, spot from public.market_spot_snapshots where symbol = '{symbol}' and {RD.rng('ts', a, b)} and spot is not null")]
    pts = sorted((x, v) for x, v in pts if S1.SESSION[0] <= x.time() <= S1.SESSION[1] and x.date() < hi)
    return [x for x, _ in pts], [v for _, v in pts]


def f2(x) -> str:
    return "    -" if x is None else f"{x:+.2f}"


def pc0(x) -> str:
    return "   -" if x is None else f"{x * 100:3.0f}%"


def report(data: dict, res: dict, grade: dict, value: dict, ch: dict, chg: dict, io: dict, w: dict, enc: dict, grid: dict) -> list:
    syms = sorted(data)
    L = ["", "THE ATLAS, CORRECTED (discovery; the thirteen weeks only; no verdict)."]
    for s in syms:
        n = Counter(k.rsplit("_", 1)[-1] for o in data[s]["outs"] for k in o if k.startswith("mv_"))
        left = Counter(r.get("left") for r in data[s]["rows"])
        L.append(f"{s}: sessions {len(data[s]['days'])}; rows {len(data[s]['rows']):,}; rows with an outcome by horizon: " + ", ".join(f"{h} {n.get(h, 0):,}" for h in HORIZONS)
                 + "; rows by sessions left: " + ", ".join(f"{k} {v:,}" for k, v in sorted(left.items(), key=lambda x: (x[0] is None, x[0]))))

    L += ["", "1. WALLS AND PIN AGAINST ORDINARY STRIKES",
          f"Every first reach of a strike on a day (from the day's first row to 14:10). A strike holding a role, known before the reach, against strikes with no role reached from the same side.",
          f"back first: the index went {RACE_U} of the day's unit back before it went that far beyond. beyond: it stood beyond the strike at 15:10. near: it stood within {RACE_U} of the unit of the strike at 15:10.",
          "same-day gap: over the index-days holding both kinds, the mean of (role share less ordinary share). as far: of the reshuffles of the labels inside each day, how many gave a gap at least as far from zero on that side."]
    for s in syms:
        e = enc[s]
        L.append(f"{s}: reaches {len(e):,} on {len({x['day'] for x in e})} days; of strikes with no role {sum(1 for x in e if not x['roles']):,}; "
                 + "; ".join(f"{r} {sum(1 for x in e if r in x['roles'])}" for r, _, _ in ROLES)
                 + " | stored levels on the strike grid: " + ", ".join(f"{r} {pc0(grid[s][r]).strip()}" for r, _, _ in ROLES))
    L.append(f"{len(w)} lines are asked. By chance about {round(len(w) * 0.05)} of them read under {DRAWS // 20} of {DRAWS}; the race starts with the index at or just past the strike, so 'back first' sits a little under one half for any strike.")
    L.append("  role                                   index   asked   | role: share (reaches, days) | ordinary: share (reaches, days) | ordinary round strikes | same-day gap (days) | as far")
    for role, side, asks in ROLES:
        for y in asks:
            for name in syms + ["BOTH"]:
                t = w[f"{role}|{y}|{name}"]
                gap = "      -" if t["gap"] is None else f"{t['gap'] * 100:+6.0f}%"
                far = "too few days" if t["as_far"] is None else f"{t['as_far']} of {t['draws']}"
                L.append(f"  {ROLE_NAME[role]:<38} {name:<7} {y:<7} | {pc0(t['role']['share'])} ({t['role']['n']:>3}, {t['role']['days']:>2})            | {pc0(t['ordinary']['share'])} ({t['ordinary']['n']:>4}, {t['ordinary']['days']:>2})"
                         f"               | {pc0(t['ordinary_round']['share'])} ({t['ordinary_round']['n']:>3})            | {gap} ({t['blocks']:>2})        | {far}")

    pg = chg["per_cell"]
    L += ["", "2. GAMMA, WITH AND WITHOUT THE VIX DIVISION",
          "rng is the range in units of the VIX-scaled expected move; rngp is the same range in plain per cent of the index. D = top fifth less bottom fifth of the reading.",
          f"Gamma family, {chg['cells']} cells ({len(FAMILY['gamma'])} readings x {len(GAMMA_OUTS)} outcomes): stable {chg['observed']}; shuffled median {chg['median']}, 95th {chg['p95']}; matched by no shuffle: {chg['alone']}",
          "  reading              outcome      | NIFTY first half, second half | SENSEX first half, second half | days in the thinner fifth | shuffles as strong"]
    for k in ("g_rs", "g_top", "g_hhi", "abs_g_peak_dist_u", "g_sign_held"):
        for o in GAMMA_OUTS:
            c = res[(k, o)]
            days = min(min(c["parts"][s][h]["days"]) for s in syms for h in ("h1", "h2"))
            n = pg[f"{k}|{o}"]["deals_as_strong"]
            L.append(f"  {k:<20} {o:<12} | " + " | ".join(f"{f2(c['four'][2 * i])} {f2(c['four'][2 * i + 1])}" for i in range(len(syms))) + f" | {days} | " + ("not stable" if n is None else str(n)))
    L.append("  by fifth of gamma against gross (g_rs), lowest to highest:")
    for s in syms:
        rows = data[s]["rows"]
        unit = centred(rows, [{"x": r["unit"] / r["spot"] * 100.0} if r.get("unit") and r.get("spot") else {} for r in rows], "x")
        for o in ("rng_60", "rngp_60"):
            L.append(f"    {s:<7} {o:<26} " + " ".join(f2(x) for x in gradient(grade[(s, "g_rs")], value[(s, o)])))
        L.append(f"    {s:<7} {'the day unit, % of index':<26} " + " ".join(f2(x) for x in gradient(grade[(s, 'g_rs')], unit)) + "   (the same moment; not an outcome)")

    L += ["", "3. IN ORDER, BY THE SIZE OF THE PUSH (design 3.4)",
          "Among a reading's large pushes (top two fifths of its size for that time of day): the index's move over the next 60 minutes in the push's own direction, in units,",
          "where gamma against gross is in its upper two fifths (damped) and in its lower two (amplified). gap = amplified less damped. Positive: a push carried further when gamma was low.",
          "  push          index   | damped: carry (rows, days) | amplified: carry (rows, days) | gap   | shuffles as strong on both"]
    for k in PRESSURE:
        for s in syms:
            c = io["cells"][f"{s}|{k}"]
            n = io["as_strong"][k]
            L.append(f"  {k:<13} {s:<7} | {f2(c['damped']['mean'])} ({c['damped']['rows']:>4}, {c['damped']['days']:>2})        | {f2(c['amplified']['mean'])} ({c['amplified']['rows']:>4}, {c['amplified']['days']:>2})           | {f2(c['gap'])} | "
                     + ("the indices differ in sign, or a side is thin" if n is None else f"{n} of {io['deals']}"))

    fam_of = {k: f for f, ks in FAMILY.items() for k in ks}
    pc = ch["per_cell"]
    st = [(k, o, res[(k, o)], pc[f"{k}|{o}"]["deals_as_strong"]) for k in READINGS for o in PRIMARY if res[(k, o)]["stable"] and pc[f"{k}|{o}"]["deals_as_strong"] is not None]
    n_deals = len(ch["dealt"])
    L += ["", "4. EVERY READING AGAINST EVERY PRIMARY OUTCOME",
          f"COUNT over {ch['cells']} cells ({len(READINGS)} readings x {len(PRIMARY)} primary outcomes): stable cells {ch['observed']}; "
          f"with whole days of outcomes shuffled among the days, {n_deals} times: median {ch['median']}, 95th {ch['p95']}; the observed count is above {ch['beaten']} of {n_deals} shuffles"
          + ("" if ch["one_deal_for_both"] else " (the indices hold different sessions: each was shuffled on its own)"),
          f"Each stable cell against its own {n_deals} shuffles: how many gave that cell a weakest-quarter D at least as large.",
          f"Cells no shuffle matched: {ch['alone']}. A single shuffle, ranked the same way against the others, stands alone on a median of {ch['alone_dealt_median']} cells (95th {ch['alone_dealt_p95']}).",
          "By family, stable cells / matched by 2 shuffles or fewer / matched by none: " + "; ".join(
              f"{f} {sum(1 for k, _, _, n in st if fam_of[k] == f)} / {sum(1 for k, _, _, n in st if fam_of[k] == f and n <= 2)} / {sum(1 for k, _, _, n in st if fam_of[k] == f and n == 0)}" for f in FAMILY),
          "", "The 40 stable cells fewest shuffles matched (family, reading | outcome | NIFTY first half, second half | SENSEX first half, second half | days in the thinner fifth | shuffles as strong):"]
    for k, o, c, n in sorted(st, key=lambda x: (x[3], -min(abs(v) for v in x[2]["four"])))[:40]:
        days = min(min(c["parts"][s][h]["days"]) for s in syms for h in ("h1", "h2"))
        L.append(f"  {fam_of[k]:<10} {k:<20} {o:<18} " + " | ".join(f"{f2(c['four'][2 * i])} {f2(c['four'][2 * i + 1])}" for i in range(len(syms))) + f" | {days} | {n}")
    L += ["", "The Board family's stable primary cells, all of them (it was not tested in the first atlas):"]
    bd = sorted((x for x in st if fam_of[x[0]] == "board"), key=lambda x: (x[3], -min(abs(v) for v in x[2]["four"])))
    for k, o, c, n in bd[:25]:
        days = min(min(c["parts"][s][h]["days"]) for s in syms for h in ("h1", "h2"))
        L.append(f"  {k:<20} {o:<18} " + " | ".join(f"{f2(c['four'][2 * i])} {f2(c['four'][2 * i + 1])}" for i in range(len(syms))) + f" | {days} | {n}")
    if not bd:
        L.append("  none")
    L += ["", "GRADED: the mean outcome (against the same time of day) in each fifth of the reading, lowest to highest:"]
    for k, o in GRADIENTS:
        for s in syms:
            if (s, o) in value:
                c = res.get((k, o))
                n = pc.get(f"{k}|{o}", {}).get("deals_as_strong")
                L.append(f"  {k:<16} -> {o:<17} {s:<7} " + " ".join(f2(x) for x in gradient(grade[(s, k)], value[(s, o)]))
                         + ("" if not (c and c["stable"]) else "   stable" + ("" if n is None else f", {n} shuffles as strong")))
    return L


def evidence(res: dict, ch: dict, chg: dict, io: dict, w: dict, enc: dict) -> str:
    cells = [{"reading": k, "outcome": o, "stable": c["stable"], "four": c["four"], "parts": c["parts"]} for (k, o), c in sorted(res.items())]
    reaches = {s: [dict(e, t=e["t"].isoformat()) for e in v] for s, v in enc.items()}
    return json.dumps({"version": VERSION, "chance": ch, "gamma": chg, "in_order": io, "walls": w, "reaches": reaches, "cells": cells}, sort_keys=True, default=list)


def main() -> int:
    import replay_situations as RS
    import run_x1_put_wall as X1
    text = os.path.join(ENGINE, "docs", "research", "s110", S1.DEFINITION)
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; design sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}; discovery, no verdict")
    if got != DEFINITION_SHA256:
        return 1
    folder = os.path.join(ENGINE, "runtime", "read2")
    rows, paths = {}, {}
    for sym in ("NIFTY", "SENSEX"):
        rows[sym] = load_rows(sym, folder)
        paths[sym] = load_path(sym, S1.FROM, date.fromisoformat(X1.WINDOW_END[sym]), S1.patient(RS.psql_json))
        print(f"{sym}: table rows {len(rows[sym]):,}; index points {len(paths[sym][0]):,}", flush=True)
    grid = {s: on_grid(s, rows[s]) for s in rows}
    enc = {s: encounters(s, rows[s], paths[s], RS.IST) for s in rows}
    w = walls(enc)
    print(f"reaches of a strike: " + ", ".join(f"{s} {len(enc[s]):,}" for s in sorted(enc)), flush=True)
    data = prepare(rows, paths, RS.IST)
    res, grade, value = cells_of(data)
    io = in_order(data)
    chg = chance(data, FAMILY["gamma"], GAMMA_OUTS)
    print(f"cells formed: {len(res):,}; now the count against {SHUFFLES} shuffles", flush=True)
    ch = chance(data, say=lambda m: print(m, flush=True))
    print("\n".join(report(data, res, grade, value, ch, chg, io, w, enc, grid)), flush=True)
    body = evidence(res, ch, chg, io, w, enc)
    with open(os.path.join(folder, "READ2-S2-atlas-v2.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"\nwritten runtime/read2/READ2-S2-atlas-v2.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    checks = [("every reading is graded on both indices", all((s, k) in grade for s in rows for k in READINGS)),
              (f"{SHUFFLES} shuffles", len(ch["dealt"]) == SHUFFLES and len(chg["dealt"]) == SHUFFLES and io["deals"] == SHUFFLES),
              ("no outcome on or after an index's window end", all(max(paths[s][0]).date() < date.fromisoformat(X1.WINDOW_END[s]) for s in rows)),
              ("the largest open-interest strikes lie on the strike grid", all((grid[s][r] or 0) >= 0.99 for s in rows for r in ("op_call", "op_put"))),
              ("strikes were reached on both indices", all(len(enc[s]) > 0 for s in rows))]
    ok = True
    for name, good in checks:
        ok &= good
        print(f"check: {name}: {'YES' if good else 'NO'}")
    try:
        import resource
        print(f"peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB")
    except Exception:
        pass
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
