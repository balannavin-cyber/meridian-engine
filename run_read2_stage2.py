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

VERSION = "READ2-S2-v1 (design v0.1; the thirteen weeks; atlas)"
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
    for k in ("ret_open_u", "pin_dist_u", "g_peak_dist_u"):
        row["abs_" + k] = None if row.get(k) is None else abs(row[k])


# ------------------------------------------------------------------ grading and cells
def fifths(rows: list, key: str) -> list:
    """The fifth (1 to 5) of each row's reading among rows of the same time of day; None where it cannot be graded."""
    by = {}
    for r in rows:
        if r.get(key) is not None:
            by.setdefault(r["hm"], []).append(float(r[key]))
    for v in by.values():
        v.sort()
    out = []
    for r in rows:
        v = by.get(r["hm"])
        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME or v[0] == v[-1]:
            out.append(None)
        else:
            out.append(min(4, bisect.bisect_left(v, float(r[key])) * 5 // len(v)) + 1)
    return out


def centred(rows: list, outs: list, key: str) -> list:
    """Each row's outcome less the mean of that outcome at the same time of day. None stays None."""
    tot = {}
    for r, o in zip(rows, outs):
        if o.get(key) is not None:
            a = tot.setdefault(r["hm"], [0.0, 0])
            a[0] += o[key]
            a[1] += 1
    return [None if o.get(key) is None else o[key] - tot[r["hm"]][0] / tot[r["hm"]][1] for r, o in zip(rows, outs)]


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
        data[sym] = {"rows": rows, "outs": outs, "dpos": [pos[r["day"]] for r in rows], "days": days, "half": len(days) / 2.0}
    return data


def cells_of(data: dict, readings=READINGS, outs=None) -> dict:
    """{(reading, outcome): the four D with their rows and days}. outs: the outcome names to use (default: all found)."""
    syms = sorted(data)
    names = outs or sorted({k for s in syms for o in data[s]["outs"] for k in o})
    grade = {(s, k): fifths(data[s]["rows"], k) for s in syms for k in readings}
    value = {(s, o): centred(data[s]["rows"], data[s]["outs"], o) for s in syms for o in names}
    res = {}
    for k in readings:
        for o in names:
            parts = {}
            for s in syms:
                h = data[s]["half"]
                parts[s] = {"all": d_of(grade[(s, k)], value[(s, o)], data[s]["dpos"]),
                            "h1": d_of(grade[(s, k)], value[(s, o)], data[s]["dpos"], lambda d, h=h: d < h),
                            "h2": d_of(grade[(s, k)], value[(s, o)], data[s]["dpos"], lambda d, h=h: d >= h)}
            four = [parts[s][x]["D"] for s in syms for x in ("h1", "h2")]
            res[(k, o)] = {"parts": parts, "stable": stable(four), "four": four}
    return res, grade, value


def chance(data: dict, readings=READINGS, outs=PRIMARY, shuffles: int = SHUFFLES, seed: int = SEED, say=None) -> dict:
    """Stable cells among (readings x outs), and the same count with whole days of outcomes dealt to other days."""
    syms = sorted(data)
    grade = {(s, k): fifths(data[s]["rows"], k) for s in syms for k in readings}
    value = {(s, o): centred(data[s]["rows"], data[s]["outs"], o) for s in syms for o in outs}
    n_hm = len({r["hm"] for s in syms for r in data[s]["rows"]})
    hm_pos = {hm: i for i, hm in enumerate(sorted({r["hm"] for s in syms for r in data[s]["rows"]}))}
    # per index: for each reading, half and end (bottom, top): {day position: [time-of-day positions]}
    members, table = {}, {}
    for s in syms:
        rows, dpos, h = data[s]["rows"], data[s]["dpos"], data[s]["half"]
        for k in readings:
            m = {(half, g): {} for half in (0, 1) for g in (1, 5)}
            for r, g, d in zip(rows, grade[(s, k)], dpos):
                if g in (1, 5):
                    m[(int(d >= h), g)].setdefault(d, []).append(hm_pos[r["hm"]])
            members[(s, k)] = m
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
                four = []
                for s in syms:
                    v, has = table[(s, o)]
                    for half in (0, 1):
                        mean = {}
                        for g in (1, 5):
                            tot, cnt, nd = 0.0, 0, 0
                            for d, ps in members[(s, k)][(half, g)].items():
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
            say(f"  dealt {i + 1} of {shuffles}")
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


def conditioned(data: dict, grade: dict, value: dict, by: str = "g_rs", out: str = "cont_60") -> dict:
    """Design 3.4: each pressure reading's D on `out`, among rows in the upper two fifths of `by` and in the lower two."""
    res = {}
    for s in sorted(data):
        cond = grade[(s, by)]
        for k in PRESSURE:
            for name, keep in (("upper", (4, 5)), ("lower", (1, 2))):
                g = [x if c in keep else None for x, c in zip(grade[(s, k)], cond)]
                res[(s, k, name)] = d_of(g, value[(s, out)], data[s]["dpos"])
    return res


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


def report(data: dict, res: dict, grade: dict, value: dict, ch: dict) -> list:
    syms = sorted(data)
    L = ["", "THE ATLAS (discovery; the thirteen weeks only). D = top fifth less bottom fifth of a reading, graded and measured within the same time of day.",
         "Moves are in units of the horizon's expected move; 'tch', 'brk' and 'back' are shares (0 to 1)."]
    for s in syms:
        n = Counter(k.rsplit("_", 1)[-1] for o in data[s]["outs"] for k in o if k.startswith("mv_"))
        L.append(f"{s}: sessions {len(data[s]['days'])}; rows {len(data[s]['rows']):,}; rows with an outcome by horizon: " + ", ".join(f"{h} {n.get(h, 0):,}" for h in HORIZONS))
    L += ["", f"CHANCE COUNT over {ch['cells']} cells ({len(READINGS)} readings x {len(PRIMARY)} primary outcomes): stable cells {ch['observed']}; "
          f"with whole days of outcomes dealt among the days, {len(ch['dealt'])} times: median {ch['median']}, 95th {ch['p95']}; the observed count is above {ch['beaten']} of {len(ch['dealt'])} deals"
          + ("" if ch["one_deal_for_both"] else " (the indices hold different sessions: each was dealt on its own)")]
    fam_of = {k: f for f, ks in FAMILY.items() for k in ks}
    pc = ch["per_cell"]
    st = [(k, o, res[(k, o)], pc[f"{k}|{o}"]["deals_as_strong"]) for k in READINGS for o in PRIMARY if res[(k, o)]["stable"] and pc[f"{k}|{o}"]["deals_as_strong"] is not None]
    n_deals = len(ch["dealt"])
    L += ["", f"A stable cell is common by chance (about one in eight). So each is set against its own {n_deals} deals: how many deals gave that cell a weakest-quarter D at least as large.",
          f"Cells no deal matched: {ch['alone']}. A single deal, ranked the same way against the others, stands alone on a median of {ch['alone_dealt_median']} cells (95th {ch['alone_dealt_p95']}).",
          "By family, stable cells / matched by 2 deals or fewer / matched by none: " + "; ".join(
              f"{f} {sum(1 for k, _, _, n in st if fam_of[k] == f)} / {sum(1 for k, _, _, n in st if fam_of[k] == f and n <= 2)} / {sum(1 for k, _, _, n in st if fam_of[k] == f and n == 0)}" for f in FAMILY),
          "", "The 50 stable cells fewest deals matched (family, reading | outcome | NIFTY first half, second half | SENSEX first half, second half | days in the thinner fifth | deals as strong):"]
    for k, o, c, n in sorted(st, key=lambda x: (x[3], -min(abs(v) for v in x[2]["four"])))[:50]:
        days = min(min(c["parts"][s][h]["days"]) for s in syms for h in ("h1", "h2"))
        L.append(f"  {fam_of[k]:<10} {k:<20} {o:<18} " + " | ".join(f"{f2(c['four'][2 * i])} {f2(c['four'][2 * i + 1])}" for i in range(len(syms))) + f" | {days} | {n}")
    L += ["", "GRADED: the mean outcome (against the same time of day) in each fifth of the reading, lowest to highest:"]
    for k, o in GRADIENTS:
        for s in syms:
            if (s, o) in value:
                c = res.get((k, o))
                n = pc.get(f"{k}|{o}", {}).get("deals_as_strong")
                L.append(f"  {k:<16} -> {o:<17} {s:<7} " + " ".join(f2(x) for x in gradient(grade[(s, k)], value[(s, o)]))
                         + ("" if not (c and c["stable"]) else "   stable" + ("" if n is None else f", {n} deals as strong")))
    L += ["", "IN ORDER (design 3.4): each pressure reading's D on cont_60 where gamma against gross is in its upper two fifths (damped) and its lower two (amplified):"]
    cond = conditioned(data, grade, value)
    for k in PRESSURE:
        L.append(f"  {k:<12} " + " | ".join(f"{s} damped {f2(cond[(s, k, 'upper')]['D'])} amplified {f2(cond[(s, k, 'lower')]['D'])}" for s in syms))
    return L


def evidence(res: dict, ch: dict) -> str:
    cells = [{"reading": k, "outcome": o, "stable": c["stable"], "four": c["four"], "parts": c["parts"]} for (k, o), c in sorted(res.items())]
    return json.dumps({"version": VERSION, "chance": ch, "cells": cells}, sort_keys=True, default=list)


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
    data = prepare(rows, paths, RS.IST)
    res, grade, value = cells_of(data)
    print(f"cells formed: {len(res):,}; now the chance count ({SHUFFLES} deals)", flush=True)
    ch = chance(data, say=lambda m: print(m, flush=True))
    print("\n".join(report(data, res, grade, value, ch)), flush=True)
    body = evidence(res, ch)
    with open(os.path.join(folder, "READ2-S2-atlas.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"\nwritten runtime/read2/READ2-S2-atlas.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    checks = [("every reading is graded on both indices", all((s, k) in grade for s in rows for k in READINGS)),
              (f"{SHUFFLES} deals", len(ch["dealt"]) == SHUFFLES),
              ("no outcome on or after an index's window end", all(max(paths[s][0]).date() < date.fromisoformat(X1.WINDOW_END[s]) for s in rows))]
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
