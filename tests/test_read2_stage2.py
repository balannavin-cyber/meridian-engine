#!/usr/bin/env python3
"""READ-2 stage 2: the atlas (outcomes after each moment, fifths, stable cells, the chance count).

Rule 0 -- what each cell would catch:
  O  an outcome that reads the index at or before its moment; a horizon that runs past 15:10 or uses a stale end; the
     wrong unit for a horizon; up, down and range confused; "went on" with the wrong sign; a level already passed
     being asked; reached and beyond confused; sides swapped; the next session or the expiry end mistaken
  G  fifths taken across times of day; ties, thin times and flat readings graded; an outcome not centred on its own
     time of day; D with the fifths swapped; a thin cell given a D; stable on three of four or on mixed signs
  A  a planted relation not found, or found with the wrong sign; the chance count's own arithmetic disagreeing with
     the cells; days not dealt whole, or dealt differently on the two indices; deals not repeatable
  T  a table whose hash is not the registered one is read; a window past the end or a reserved day is read; a column
     aliased t; off-hours index points kept
  E  (v2) a reach of a strike from the wrong side, counted twice, or after 14:10; a role read from a later row; the race
     without its distance or with its ends swapped; the close read from a stale point or without the side; a strike
     with a role, or a reach from the other side, counted among the ordinary; reshuffles that cannot be repeated
v2 also: a reading halved over the whole period instead of its own sessions; the expiry horizon graded across
sessions-left; the in-order read taking the signed push, the bare move, or the two gamma states swapped.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import random
import re
import sys
import tempfile
import types
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_read2_stage2 as S  # noqa: E402

SRC = (REPO / "run_read2_stage2.py").read_text(encoding="utf-8")
IST = timezone(timedelta(hours=5, minutes=30))
D1, D2, D3 = date(2026, 9, 7), date(2026, 9, 8), date(2026, 9, 9)
HMS = [(datetime(2026, 1, 1, 9, 20) + timedelta(minutes=5 * i)).strftime("%H:%M") for i in range(71)]


def at(d, hm, sec=0):
    return datetime.combine(d, time.fromisoformat(hm), IST) + timedelta(seconds=sec)


def near(a, b, tol=1e-9):
    return a is not None and b is not None and abs(a - b) <= tol


def minute_path(days, fn):
    ts = [at(d, "09:15") + timedelta(minutes=i) for d in days for i in range(360)]           # 09:15 to 15:14
    return ts, [fn(x) for x in ts]


def planted(seed=7, days=20, flip=False, effect=1.0):
    """Two indices, `days` sessions of 71 rows. rng_60 rises with reading 'a' on both; 'b' is noise; 'c' moves the two indices opposite ways."""
    rnd, data = random.Random(seed), {}
    for s in ("NIFTY", "SENSEX"):
        rows, outs, dpos = [], [], []
        for d in range(days):
            for hm in HMS:
                a, b, c = rnd.random(), rnd.random(), rnd.random()
                rows.append({"day": (D1 + timedelta(days=d)).isoformat(), "hm": hm, "a": a, "b": b, "c": c})
                outs.append({"rng_60": effect * (-a if flip else a) + 0.3 * rnd.random() + (5.0 if hm < "11:00" else 0.0),
                             "mv_60": (c if s == "NIFTY" else -c) + 0.3 * rnd.random(), "cont_60": rnd.random()})
                dpos.append(d)
        data[s] = {"rows": rows, "outs": outs, "dpos": dpos, "days": [D1 + timedelta(days=d) for d in range(days)], "half": days / 2.0}
    return data


def cells(M=S, only=None):
    res = []

    def cell(name, fn):
        if only is not None and name != only:
            return
        try:
            ok, note = fn()
        except SystemExit as ex:
            ok, note = False, f"exited: {ex}"
        except Exception as ex:  # a mutant may raise
            ok, note = False, f"raised {type(ex).__name__}: {ex}"
        res.append((name, bool(ok), note))

    def o():
        days = [D1, D2, D3]
        base = {D1: 100.0, D2: 200.0, D3: 300.0}
        path = minute_path(days, lambda x: base[x.date()] + (x.hour * 60 + x.minute - 555) * 0.1)      # up 0.1 a minute
        sm = M.session_minutes
        ok = sm(at(D1, "10:00"), at(D1, "10:30"), 0) == 30.0 and sm(at(D1, "15:00"), at(D2, "15:10"), 0) == 30.0 + 355.0
        ok = ok and sm(at(D1, "15:00"), at(D3, "13:30"), 1) == 30.0 + 375.0 + 255.0
        e = M.ends_of(at(D1, "10:00"), days, D3.isoformat())
        ok = ok and e == {"30": (at(D1, "10:30"), 0), "60": (at(D1, "11:00"), 0), "close": (at(D1, "15:10"), 0), "next": (at(D2, "15:10"), 0), "exp": (at(D3, "13:30"), 1)}
        ok = ok and set(M.ends_of(at(D1, "14:45"), days, D1.isoformat())) == {"close", "next"} and set(M.ends_of(at(D1, "14:10"), days, D1.isoformat())) == {"30", "60", "close", "next"}
        ok = ok and set(M.ends_of(at(D3, "15:10"), days, D3.isoformat())) == set() and set(M.ends_of(at(D3, "13:00"), days, D3.isoformat())) == {"30", "60", "close", "exp"}
        ok = ok and M.ends_of(at(D2, "10:00"), days, D3.isoformat())["exp"] == (at(D3, "13:30"), 0) and "exp" not in M.ends_of(at(D1, "10:00"), days, "2026-09-15")
        ok = ok and "exp" not in M.ends_of(at(D3, "13:30"), days, D3.isoformat())
        af = M.after
        s1, hi, lo = af(path, at(D1, "10:00"), at(D1, "10:30"))
        ok = ok and near(s1, 100.0 + 75 * 0.1) and near(hi, s1) and near(lo, 100.0 + 46 * 0.1)        # the 10:00 point itself is not in it
        ok = ok and af(path, at(D1, "15:00"), at(D1, "15:20")) is None and af(path, at(D1, "15:14"), at(D1, "15:14")) is None
        ok = ok and af(path, at(D1, "15:00"), at(D2, "09:16")) is not None and af(path, at(D1, "15:00"), at(D2, "09:10")) is None
        row = {"day": D1.isoformat(), "hm": "10:00", "week": D3.isoformat(), "spot": 104.5, "unit": 10.0, "ret_30_u": 0.3, "ret_60_u": 0.45, "ret_open_u": 0.45,
               "pw": 104.0, "cw": 106.0, "op_put": 105.0, "op_call": 110.0, "pin": 108.0, "g_peak": 104.5}
        x = M.outcomes(row, path, days, (104.9, 99.0), IST)
        u30, u60 = 10.0 * math.sqrt(30 / 375.0), 10.0 * math.sqrt(60 / 375.0)
        ok = ok and near(x["mv_30"], 3.0 / u30) and near(x["up_30"], 3.0 / u30) and near(x["dn_30"], 0.0) and near(x["rng_30"], 3.0 / u30) and near(x["cont_30"], 3.0 / u30)
        ok = ok and near(x["mv_60"], 6.0 / u60) and near(x["mv_close"], 31.0 / (10.0 * math.sqrt(310 / 375.0)))
        ok = ok and near(x["mv_next"], (235.5 - 104.5) / (10.0 * math.sqrt((330 + 355) / 375.0)))
        ok = ok and near(x["mv_exp"], (325.5 - 104.5) / (10.0 * math.sqrt((330 + 375 + 255) / 375.0))) and "cont_next" not in x and "cw_brk_30" not in x
        ok = ok and x["cw_tch_60"] == 1.0 and x["cw_brk_60"] == 1.0 and x["pw_tch_60"] == 0.0 and x["pw_brk_60"] == 0.0 and "op_put_brk_60" not in x   # 105 is above the index: not a put-side level
        ok = ok and x["op_call_tch_60"] == 1.0 and x["op_call_brk_60"] == 1.0 and x["op_call_brk_close"] == 1.0
        ok = ok and near(x["pin_closer_60"], (3.5 - 2.5) / u60) and near(x["peak_closer_60"], -6.0 / u60)
        ok = ok and x["open_back_60"] == 0.0 and x["orig_back_60"] == 0.0 and x["pdh_brk_close"] == 1.0 and x["pdl_brk_close"] == 0.0
        fall = minute_path(days, lambda x_: base[x_.date()] + 9.0 - (x_.hour * 60 + x_.minute - 555) * 0.1)
        y = M.outcomes(dict(row, spot=104.5, cw=120.0, pw=103.0), fall, days, None, IST)             # the index is at 104.5 and falls 0.1 a minute
        ok = ok and near(y["mv_30"], -3.0 / u30) and near(y["dn_30"], 3.0 / u30) and near(y["up_30"], 0.0) and near(y["cont_30"], -3.0 / u30)
        ok = ok and y["pw_tch_60"] == 1.0 and y["pw_brk_60"] == 1.0 and y["cw_tch_60"] == 0.0 and y["open_back_60"] == 1.0 and "pdh_brk_close" not in y
        ok = ok and M.outcomes(dict(row, unit=None), path, days, None, IST) == {} and M.outcomes(dict(row, spot=None), path, days, None, IST) == {}
        ok = ok and "cont_30" not in M.outcomes(dict(row, ret_30_u=0.0), path, days, None, IST)
        ok = ok and near(M.outcomes(dict(row, ret_30_u=-0.3), path, days, None, IST)["cont_30"], -3.0 / u30)                 # the last move was down; the index rose
        ok = ok and "pdh_brk_close" not in M.outcomes(row, path, days, (104.5, 99.0), IST) and "pdl_brk_close" not in M.outcomes(row, path, days, (200.0, 104.5), IST)
        vee = minute_path(days, lambda x_: 104.5 + min(abs((x_.hour * 60 + x_.minute) - 630), 30) * 0.1 - 3.0)             # down to 101.5 at 10:30, back to 104.5 by 11:00, flat after
        z = M.outcomes(dict(row, pw=103.0, cw=120.0, op_put=None, op_call=None), vee, days, None, IST)
        ok = ok and z["pw_tch_60"] == 1.0 and z["pw_brk_60"] == 0.0 and z["cw_tch_60"] == 0.0 and near(z["dn_60"], 3.0 / u60) and near(z["mv_60"], 0.0) and near(z["rng_60"], 3.0 / u60)
        r2 = dict(row, ret_30_u=-0.3)
        M.derive(r2)
        ok = ok and r2["abs_ret_open_u"] == 0.45 and r2["abs_pin_dist_u"] is None and r2["abs_ret_30_u"] == 0.3 and r2["abs_basis_d30"] is None
        ok = ok and near(x["rngp_30"], 3.0 / 104.5 * 100.0) and near(x["rngp_60"], 6.0 / 104.5 * 100.0) and near(x["rngp_close"], 31.0 / 104.5 * 100.0) and "rngp_next" not in x and "rngp_exp" not in x
        return ok, "moves after the moment only, in the horizon's own units; levels on their own side; horizons that exist"
    cell("O", o)

    def g():
        rows = [{"hm": "10:00", "x": float(i)} for i in range(20)] + [{"hm": "11:00", "x": 100.0 + i} for i in range(20)] + [{"hm": "12:00", "x": 1.0} for _ in range(20)] \
            + [{"hm": "13:00", "x": float(i)} for i in range(9)] + [{"hm": "10:00", "x": None}]
        f = M.fifths(rows, "x")
        ok = f[:20] == [1] * 4 + [2] * 4 + [3] * 4 + [4] * 4 + [5] * 4 and f[20:40] == f[:20] and f[40:60] == [None] * 20 and f[60:69] == [None] * 9 and f[69] is None
        ties = [{"hm": "10:00", "x": v} for v in [1.0] * 10 + [2.0] * 10]
        ok = ok and M.fifths(ties, "x") == [1] * 10 + [3] * 10
        outs = [{"y": 1.0}, {"y": 3.0}, {}, {"y": 10.0}]
        rws = [{"hm": "10:00"}, {"hm": "10:00"}, {"hm": "10:00"}, {"hm": "11:00"}]
        ok = ok and M.centred(rws, outs, "y") == [-1.0, 1.0, None, 0.0]
        grade = [1] * 25 + [5] * 25 + [3] * 5
        val = [1.0] * 25 + [4.0] * 25 + [99.0] * 5
        dp = list(range(25)) + list(range(25)) + [0] * 5
        d = M.d_of(grade, val, dp)
        ok = ok and d["D"] == 3.0 and d["rows"] == (25, 25) and d["days"] == (25, 25)
        ok = ok and M.d_of(grade, val, dp, lambda q: q < 10)["D"] is None and M.d_of(grade, val, [0] * 55)["D"] is None           # 10 rows; one day
        ok = ok and M.d_of([1] * 19 + [5] * 30, [1.0] * 49, list(range(19)) + list(range(30)))["D"] is None
        ok = ok and near(M.d_of(grade, [None] * 2 + val[2:], dp)["D"], 3.0) and M.d_of(grade, [None] * 2 + val[2:], dp)["rows"] == (23, 25)
        st = M.stable
        ok = ok and st([1.0, 2.0, 0.1, 3.0]) and st([-1.0, -2.0, -0.1, -3.0]) and not st([1.0, 2.0, -0.1, 3.0]) and not st([1.0, None, 1.0, 1.0]) and not st([1.0, 0.0, 1.0, 1.0])
        ok = ok and M.gradient([1, 1, 2, 5, None, 5], [1.0, 3.0, 5.0, 7.0, 9.0, None]) == [2.0, 5.0, None, None, 7.0]
        ok = ok and (M.MIN_AT_TIME, M.MIN_ROWS, M.MIN_DAYS, M.SHUFFLES, M.SEED) == (10, 20, 5, 200, 20261221)
        ok = ok and M.group_of("rng_exp") is M.by_left_time and M.group_of("mv_exp") is M.by_left_time and M.group_of("rng_60") is M.by_time and M.group_of("rngp_close") is M.by_time
        two = [{"hm": "10:00", "left": 0, "x": float(i)} for i in range(10)] + [{"hm": "10:00", "left": 3, "x": 100.0 + i} for i in range(10)]
        ok = ok and M.fifths(two, "x", M.by_left_time) == [1, 1, 2, 2, 3, 3, 4, 4, 5, 5] * 2 and M.fifths(two, "x") == [1] * 4 + [2] * 4 + [3] * 4 + [4] * 4 + [5] * 4
        ok = ok and M.centred([{"hm": "10:00", "left": 0}, {"hm": "10:00", "left": 3}, {"hm": "10:00", "left": 3}], [{"y": 1.0}, {"y": 3.0}, {"y": 5.0}], "y", M.by_left_time) == [0.0, -1.0, 1.0]
        ok = ok and M.second_half_from([None, 1, 5, None, 3, 2], [0, 4, 5, 6, 7, 7]) == 5 and M.second_half_from([None, None], [0, 1]) == 0
        return ok, "fifths within a time of day; outcomes centred on their time of day; D, thin cells, stable"
    cell("G", g)

    def a():
        data = planted()
        res, grade, value = M.cells_of(data, ("a", "b", "c"), ["rng_60", "mv_60", "cont_60"])
        ok = res[("a", "rng_60")]["stable"] and all(x > 0.5 for x in res[("a", "rng_60")]["four"]) and not res[("c", "mv_60")]["stable"]
        ok = ok and res[("c", "mv_60")]["four"][0] > 0.5 and res[("c", "mv_60")]["four"][2] < -0.5
        neg, _, _ = M.cells_of(planted(flip=True), ("a",), ["rng_60"])
        ok = ok and neg[("a", "rng_60")]["stable"] and all(x < -0.5 for x in neg[("a", "rng_60")]["four"])
        gr = M.gradient(grade[("NIFTY", "a")], value[("NIFTY", "rng_60")])
        ok = ok and gr == sorted(gr) and gr[0] < -0.3 and gr[4] > 0.3 and abs(sum(v for v in value[("NIFTY", "rng_60")]) / len(value[("NIFTY", "rng_60")])) < 1e-9
        ch = M.chance(data, ("a", "b", "c"), ("rng_60", "mv_60", "cont_60"), 30, 5)
        ok = ok and ch["cells"] == 9 and ch["observed"] == sum(c["stable"] for c in res.values()) and ch["observed"] >= 1 and len(ch["dealt"]) == 30
        ok = ok and ch == M.chance(data, ("a", "b", "c"), ("rng_60", "mv_60", "cont_60"), 30, 5) and ch["one_deal_for_both"]
        weak = planted(seed=11, days=40, effect=0.15)
        one = M.chance(weak, ("a", "b"), ("rng_60",), 80, 5)
        ok = ok and one["observed"] >= 1 and sum(one["dealt"]) <= 40 and one["median"] == 0 and one["beaten"] >= 50          # a cell is stable about one deal in eight by chance
        pa, pb = one["per_cell"]["a|rng_60"], one["per_cell"]["b|rng_60"]
        ok = ok and pa["strength"] > 0.08 and pa["deals_as_strong"] == 0 and one["alone"] >= 1 and (pb["deals_as_strong"] is None or pb["deals_as_strong"] >= 3)
        ok = ok and one["alone_dealt_median"] == 0 and one["alone_dealt_p95"] <= 1 and set(one["per_cell"]) == {"a|rng_60", "b|rng_60"}
        ok = ok and ch["per_cell"]["a|rng_60"]["deals_as_strong"] == 0 and ch["per_cell"]["b|cont_60"]["strength"] == 0.0 and ch["per_cell"]["b|cont_60"]["deals_as_strong"] is None
        rg = random.Random(1)
        deals = [M.deal_days(12, rg) for _ in range(50)]
        ok = ok and all(sorted(p) == list(range(12)) for p in deals) and len({tuple(p) for p in deals}) > 40 and M.deal_days(0, rg) == []
        few = planted(days=12)                                                               # three moments a day: every cell is thin, here and in the chance count
        for v_ in few.values():
            keep = [i for i, r in enumerate(v_["rows"]) if r["hm"] < "09:35"]
            v_.update(rows=[v_["rows"][i] for i in keep], outs=[v_["outs"][i] for i in keep], dpos=[v_["dpos"][i] for i in keep])
        ok = ok and not any(c["stable"] for c in M.cells_of(few, ("a",), ["rng_60"])[0].values()) and M.chance(few, ("a",), ("rng_60",), 3, 1)["observed"] == 0
        twin = planted(seed=3, days=20)
        twin["SENSEX"] = twin["NIFTY"]                                                       # one deal for both: twins agree, so a noise cell is stable about one deal in two
        tw = M.chance(twin, ("b",), ("cont_60",), 120, 9)
        ok = ok and 40 <= sum(tw["dealt"]) <= 85 and tw["observed"] == 1 and 15 <= tw["per_cell"]["b|cont_60"]["deals_as_strong"] <= 45      # a noise cell: many deals are as strong
        ok = ok and near(ch["per_cell"]["a|rng_60"]["strength"], min(abs(x_) for x_ in res[("a", "rng_60")]["four"]))
        late = planted(seed=5, days=30)                                                      # a reading that exists only on the last 14 sessions
        for v_ in late.values():
            for r_, d_ in zip(v_["rows"], v_["dpos"]):
                r_["late"] = r_["a"] if d_ >= 16 else None
        lr = M.cells_of(late, ("late",), ["rng_60"])[0][("late", "rng_60")]
        ok = ok and lr["stable"] and all(x_ > 0.5 for x_ in lr["four"]) and M.chance(late, ("late",), ("rng_60",), 3, 1)["observed"] == 1
        ex = {}                                                                              # a reading that mostly tells the sessions left; the relation is inside each
        rnd = random.Random(4)
        for s_ in ("NIFTY", "SENSEX"):
            rows_, outs_, dp_ = [], [], []
            for d_ in range(60):
                for hm in HMS[:12]:
                    a_ = rnd.random()
                    rows_.append({"day": (D1 + timedelta(days=d_)).isoformat(), "hm": hm, "left": d_ % 5, "e": 10.0 * (d_ % 5) + a_})
                    outs_.append({"rng_exp": a_ + 0.3 * rnd.random() + 5.0 * (d_ % 5)})
                    dp_.append(d_)
            ex[s_] = {"rows": rows_, "outs": outs_, "dpos": dp_, "days": [D1 + timedelta(days=d_) for d_ in range(60)]}
        er = M.cells_of(ex, ("e",), ["rng_exp"])[0][("e", "rng_exp")]
        ok = ok and er["stable"] and all(0.5 < x_ < 1.1 for x_ in er["four"]) and 0.5 < M.chance(ex, ("e",), ("rng_exp",), 3, 1)["per_cell"]["e|rng_exp"]["strength"] < 1.1
        psh = {}                                                                             # a push carries on where gamma is low and is given back where it is high; only falls, and by their size
        rnd = random.Random(2)
        for s_ in ("NIFTY", "SENSEX"):
            rows_, outs_, dp_ = [], [], []
            for d_ in range(24):
                for hm in HMS[:30]:
                    a_, k_ = rnd.random(), rnd.uniform(-1.0, 1.0)
                    r_ = {"day": (D1 + timedelta(days=d_)).isoformat(), "hm": hm, "g_rs": a_, "ret_30_u": k_, "fm_px_d30": k_, "br_net_d30": k_, "basis_d30": k_}
                    M.derive(r_)
                    rows_.append(r_)
                    outs_.append({"mv_60": (-2.0 * abs(k_) * (1.0 if a_ < 0.5 else -1.0) if k_ < 0 else 0.0) + 0.3 * (rnd.random() - 0.5)})
                    dp_.append(d_)
            psh[s_] = {"rows": rows_, "outs": outs_, "dpos": dp_, "days": [D1 + timedelta(days=d_) for d_ in range(24)]}
        io = M.in_order(psh, shuffles=30)
        ok = ok and set(io["cells"]) == {f"{s_}|{k}" for s_ in psh for k in M.PRESSURE} and io["deals"] == 30 and io == M.in_order(psh, shuffles=30)
        ok = ok and all(c_["gap"] > 1.2 and c_["amplified"]["mean"] > 0.5 and c_["damped"]["mean"] < -0.5 and c_["damped"]["days"] >= 20 and c_["damped"]["rows"] >= 90 for c_ in io["cells"].values())
        ok = ok and all(v_ == 0 for v_ in io["as_strong"].values())
        rn = random.Random(1003)
        flat = M.in_order({s_: dict(v_, outs=[{"mv_60": 0.3 * (rn.random() - 0.5)} for _ in v_["rows"]]) for s_, v_ in psh.items()}, shuffles=20)
        ok = ok and all(c_["gap"] is not None and abs(c_["gap"]) < 0.1 for c_ in flat["cells"].values()) and all(v_ is None or 0 <= v_ <= 20 for v_ in flat["as_strong"].values())
        thin = M.in_order({s_: dict(v_, rows=v_["rows"][:60], outs=v_["outs"][:60], dpos=v_["dpos"][:60]) for s_, v_ in psh.items()}, shuffles=2)
        ok = ok and all(c_["gap"] is None for c_ in thin["cells"].values()) and all(v_ is None for v_ in thin["as_strong"].values())
        # prepare(): outcomes from a path, the previous day's high and low from the day before only
        days = [D1, D2]
        path = minute_path(days, lambda x: 100.0 + (x.date() == D2) * 50 + (x.hour * 60 + x.minute - 555) * 0.1)
        rows = [{"day": d.isoformat(), "hm": hm, "week": D2.isoformat(), "spot": S1_spot(path, at(d, hm)), "unit": 10.0, "ret_30_u": 0.1, "ret_60_u": 0.1, "ret_open_u": 0.1}
                for d in days for hm in HMS]
        pd = M.prepare({"NIFTY": rows}, {"NIFTY": path}, IST)["NIFTY"]
        ok = ok and pd["dpos"][:71] == [0] * 71 and pd["dpos"][71:] == [1] * 71 and "half" not in pd and "pdh_brk_close" not in pd["outs"][0] and "pdh_brk_close" not in pd["outs"][71]
        ok = ok and "pdl_brk_close" in pd["outs"][71] and pd["outs"][71]["pdl_brk_close"] == 0.0 and near(pd["outs"][0]["mv_30"], 3.0 / (10.0 * math.sqrt(30 / 375.0)))
        ok = ok and "mv_exp" in pd["outs"][0] and "mv_next" in pd["outs"][0] and "mv_next" not in pd["outs"][71] and "abs_ret_open_u" in rows[0]
        return ok, "a planted relation is found with its sign; the chance count agrees with the cells; whole days dealt alike on both indices"
    cell("A", a)

    def t():
        import run_x1_put_wall as X1
        seen = []

        def read(q):
            seen.append(q)
            m = re.search(r"ts >= timestamptz '(\d{4}-\d{2}-\d{2}) 00:00\+05:30' and ts < timestamptz '(\d{4}-\d{2}-\d{2}) 00:00\+05:30'", q)
            lo, hi = date.fromisoformat(m.group(1)), date.fromisoformat(m.group(2))
            out = []
            for d in (D1, D2):
                if lo <= d < hi:
                    out += [{"ts": at(d, hm).isoformat(), "spot": v} for hm, v in (("08:50", 1.0), ("09:15", 100.0), ("12:00", 101.0), ("15:30", 102.0), ("15:45", 9.0))]
            return out
        ts, vs = M.load_path("NIFTY", D1, D3, read)
        ok = vs == [100.0, 101.0, 102.0] * 2 and ts == sorted(ts) and all(not re.search(r"\bas\s+t\b", q, re.I) for q in seen) and all("market_spot_snapshots" in q for q in seen)
        ok = ok and max(date.fromisoformat(x) for q in seen for x in re.findall(r"ts < timestamptz '(\d{4}-\d{2}-\d{2}) ", q)) == D3
        for sym, lo, hi in (("NIFTY", date(2026, 11, 26), date(2026, 11, 28)), ("NIFTY", date(2026, 12, 2), date(2026, 12, 3)), ("SENSEX", date(2026, 11, 30), date(2026, 12, 2))):
            try:
                M.load_path(sym, lo, hi, read)
                ok = False
            except SystemExit:
                pass
        ok = ok and M.load_path("SENSEX", date(2026, 11, 27), date(2026, 12, 1), read) == ([], [])
        keep = dict(X1.WINDOW_END)
        try:
            X1.WINDOW_END["NIFTY"] = "2026-12-05"
            try:
                M.load_path("NIFTY", date(2026, 11, 26), date(2026, 11, 28), read)
                ok = False
            except SystemExit:
                pass
        finally:
            X1.WINDOW_END.clear()
            X1.WINDOW_END.update(keep)
        with tempfile.TemporaryDirectory() as tmp:
            body = json.dumps({"version": "x"}) + "\n" + json.dumps({"day": "2026-09-07", "hm": "09:20"}) + "\n"
            with open(os.path.join(tmp, "READ2-S1-NIFTY.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
                fh.write(body)
            try:
                M.load_rows("NIFTY", tmp)
                ok = False
            except SystemExit:
                pass
            old = dict(M.TABLES)
            M.TABLES["NIFTY"] = hashlib.sha256(body.encode()).hexdigest()
            try:
                ok = ok and M.load_rows("NIFTY", tmp) == [{"day": "2026-09-07", "hm": "09:20"}]
            finally:
                M.TABLES.clear()
                M.TABLES.update(old)
        ok = ok and M.TABLES["NIFTY"].startswith("8e3e711b") and M.TABLES["SENSEX"].startswith("2faa5fc7") and len(M.READINGS) == len(set(M.READINGS)) == 69
        ok = ok and all(k in M.READINGS for k, _ in M.GRADIENTS) and all(k in M.READINGS for k in M.PRESSURE) and len(M.PRIMARY) == len(set(M.PRIMARY)) == 19
        ok = ok and M.STEP == {"NIFTY": 50.0, "SENSEX": 100.0} and (M.ROUND_STEPS, M.RACE_U, M.LAST_REACH, M.DRAWS) == (10, 0.25, time(14, 10), 2000)
        ok = ok and [(r_, sd_) for r_, sd_, _ in M.ROLES] == [("op_call", 1), ("op_put", -1), ("cw", 1), ("pw", -1), ("pin", 0), ("g_peak", 0)] and set(M.ROLE_NAME) == {r_ for r_, _, _ in M.ROLES}
        ok = ok and M.GAMMA_OUTS == ("rng_60", "rngp_60", "rng_close", "rngp_close") and "v2" in M.VERSION
        return ok, "the registered tables only; the window end and reserved days refused; session points only; no column aliased t"
    cell("T", t)

    def e():
        def px(x):
            m = x.hour * 60 + x.minute - 560                                                  # minutes after 09:20
            if x.date() == D1:
                if m <= 0:
                    return 25010.0
                if m <= 30:
                    return 25010.0 + 2 * m                                                    # 25,050 at 09:40, 25,070 at 09:50
                if m <= 50:
                    return 25070.0 - 2 * (m - 30)                                             # 25,050 at 10:00, 25,030 at 10:10
                if m <= 160:
                    return 25030.0
                if m <= 200:
                    return 25030.0 + 2 * (m - 160)                                            # 25,050 at 12:10, 25,100 at 12:35, 25,110 at 12:40
                if m <= 216:
                    return 25110.0 - 2 * (m - 200)                                            # 25,100 at 12:45, 25,078 at 12:56
                if m <= 300:
                    return 25078.0
                return min(25110.0, 25078.0 + 2 * (m - 300))                                  # 25,100 at 14:31; 25,110 from 14:36
            if x.date() == D2:
                return 25010.0 - 0.5 * max(m, 0)                                              # 25,000 at 09:40, 24,950 at 11:20, 24,900 at 13:00, 24,850 at 14:40
            return 25040.0 + min(max(m, 0), 30)                                               # 25,050 at 09:30, 25,070 from 09:50
        ts, vs = minute_path([D1, D2, D3], px)
        keep = [i for i, x in enumerate(ts) if not (x.date() == D3 and x.time() > time(15, 0))]
        path = ([ts[i] for i in keep], [vs[i] for i in keep])
        rows = []
        for d in (D1, D2, D3):
            for hm in HMS:
                r = {"day": d.isoformat(), "hm": hm, "unit": 80.0}
                if d == D1:
                    r.update(pin=25050.0, op_call=25100.0 if hm >= "12:40" else 25300.0)
                if d == D2 and "11:15" <= hm <= "11:25":
                    r["unit"] = None
                rows.append(r)
        got = [(x["day"], x["strike"], x["side"], x["t"].strftime("%H:%M"), x["roles"], x["back"], x["beyond"], x["near"], x["round"], x["d"]) for x in M.encounters("NIFTY", rows, path, IST)]
        want = [(D1.isoformat(), 25050.0, 1, "09:40", ["pin"], 0.0, 1.0, 0.0, False, 0), (D1.isoformat(), 25050.0, -1, "10:00", ["pin"], 0.0, 0.0, 0.0, False, 0),
                (D1.isoformat(), 25100.0, 1, "12:35", [], 1.0, 1.0, 1.0, False, 0), (D1.isoformat(), 25100.0, -1, "12:45", ["op_call"], 0.0, 0.0, 1.0, False, 0),
                (D2.isoformat(), 25000.0, -1, "09:40", [], 0.0, 1.0, 0.0, True, 1), (D2.isoformat(), 24900.0, -1, "13:00", [], 0.0, 1.0, 0.0, False, 1),
                (D3.isoformat(), 25050.0, 1, "09:30", [], 0.0, None, None, False, 2)]
        ok = got == want
        ok = ok and M.encounters("SENSEX", rows, path, IST)[0]["strike"] == 25100.0 and M.on_grid("NIFTY", [{"op_call": 25100.0}, {"op_call": 25125.0}, {"pin": None}])["op_call"] == 0.5
        ok = ok and M.on_grid("NIFTY", [{"op_call": 25100.0}])["pin"] is None and M.encounters("NIFTY", [], path, IST) == []

        def mk(day, side, roles, y):
            return {"sym": "NIFTY", "day": f"d{day}", "side": side, "roles": roles, "round": False, "back": y, "beyond": y, "near": y}
        enc = []
        for d in range(8):
            enc += [mk(d, 1, ["op_call"], 1.0), mk(d, 1, ["cw", "op_call"], 1.0), mk(d, 1, [], 0.0), mk(d, 1, [], 0.0), mk(d, 1, [], 0.0)]
            enc += [mk(d, -1, ["op_call"], 0.0), mk(d, 1, ["pin"], 1.0), mk(d, 1, [], None), mk(d, 1, ["op_call"], None)]
        t_ = M.wall_test(enc, "op_call", 1, "back", 300)
        ok = ok and t_["gap"] == 1.0 and t_["as_far"] == 0 and t_["blocks"] == 8 and t_["role"] == {"share": 1.0, "n": 16, "days": 8} and t_["ordinary"] == {"share": 0.0, "n": 24, "days": 8}
        ok = ok and t_["ordinary_round"] == {"share": None, "n": 0, "days": 0} and t_["draws"] == 300
        same = [dict(x, back=1.0) for x in enc if x["back"] is not None]
        ok = ok and M.wall_test(same, "op_call", 1, "back", 50)["gap"] == 0.0 and M.wall_test(same, "op_call", 1, "back", 50)["as_far"] == 50
        few = [x for x in enc if x["day"] in ("d0", "d1", "d2", "d3")]
        ok = ok and M.wall_test(few, "op_call", 1, "back", 50)["gap"] is None and M.wall_test(few, "op_call", 1, "back", 50)["as_far"] is None and M.wall_test(few, "op_call", 1, "back", 50)["blocks"] == 4
        down = M.wall_test([dict(x, back=None if x["back"] is None else 1.0 - x["back"]) for x in enc], "op_call", 1, "back", 300)
        ok = ok and down["gap"] == -1.0 and down["as_far"] == 0
        both = M.wall_test(enc, "pin", 0, "near", 50)
        ok = ok and both["role"]["n"] == 8 and both["ordinary"]["n"] == 24
        rnd = random.Random(8)
        noisy = [mk(d, 1, ["op_call"] if i < 2 else [], float(rnd.random() < 0.5)) for d in range(12) for i in range(6)]
        ok = ok and len({M.wall_test(noisy, "op_call", 1, "back", 400)["as_far"] for _ in range(3)}) == 1 and 0 < M.wall_test(noisy, "op_call", 1, "back", 400)["as_far"] < 400
        ws = M.walls({"NIFTY": enc, "SENSEX": [dict(x, sym="SENSEX") for x in enc]}, 20)
        ok = ok and set(ws) == {f"{r}|{y}|{n}" for r, _, asks in M.ROLES for y in asks for n in ("NIFTY", "SENSEX", "BOTH")} and ws["op_call|back|BOTH"]["blocks"] == 16 and ws["op_call|back|BOTH"]["gap"] == 1.0
        return ok, "(v2) reaches of a strike: first from each side, the role known before, the race and the close; the role against the ordinary inside each day"
    cell("E", e)
    return res


def S1_spot(path, T):
    import run_read2_stage1 as S1
    return S1.spot_at(path, T)


MUTANTS = [
    ("the outcome reads the index at its own moment", "    i, j = bisect.bisect_right(path[0], T), bisect.bisect_right(path[0], end)", "    i, j = bisect.bisect_left(path[0], T), bisect.bisect_right(path[0], end)", "O"),
    ("the outcome runs past its end", "    i, j = bisect.bisect_right(path[0], T), bisect.bisect_right(path[0], end)", "    i, j = bisect.bisect_right(path[0], T), len(path[0])", "O"),
    ("a stale end is used", "    if j <= i or end - path[0][j - 1] > END_MAX_AGE:", "    if j <= i:", "O"),
    ("every horizon is in one-day units", "        uh = u * math.sqrt(session_minutes(T, end, between) / SESSION_MIN)", "        uh = u", "O"),
    ("the unit grows with time, not its root", "        uh = u * math.sqrt(session_minutes(T, end, between) / SESSION_MIN)", "        uh = u * session_minutes(T, end, between) / SESSION_MIN", "O"),
    ("up and down are swapped", 'f"up_{h}": (max(hi, s0) - s0) / uh, f"dn_{h}": (s0 - min(lo, s0)) / uh,', 'f"dn_{h}": (max(hi, s0) - s0) / uh, f"up_{h}": (s0 - min(lo, s0)) / uh,', "O"),
    ("went on is the bare move", '            out[f"cont_{h}"] = sign(row["ret_30_u"]) * (s1 - s0) / uh', '            out[f"cont_{h}"] = (s1 - s0) / uh', "O"),
    ("a level already passed is asked", "            if level is None or (s0 <= level if below else s0 >= level):", "            if level is None:", "O"),
    ("reached is read from the end", '            out[f"{name}_tch_{h}"] = float(lo <= level if below else hi >= level)', '            out[f"{name}_tch_{h}"] = float(s1 <= level if below else s1 >= level)', "O"),
    ("beyond is read from the extreme", '            out[f"{name}_brk_{h}"] = float(s1 < level if below else s1 > level)', '            out[f"{name}_brk_{h}"] = float(lo < level if below else hi > level)', "O"),
    ("the call wall is a put-side level", '(("pw", row.get("pw"), True), ("cw", row.get("cw"), False),', '(("pw", row.get("pw"), True), ("cw", row.get("cw"), True),', "O"),
    ("nearer the pin is counted as farther", '                out[f"{name}_closer_{h}"] = (abs(s0 - level) - abs(s1 - level)) / uh', '                out[f"{name}_closer_{h}"] = (abs(s1 - level) - abs(s0 - level)) / uh', "O"),
    ("crossed back is its opposite", '                out[f"{name}_back_{h}"] = float(sign(s1 - level) != sign(s0 - level))', '                out[f"{name}_back_{h}"] = float(sign(s1 - level) == sign(s0 - level))', "O"),
    ("the close is 15:30", "DAY_END, EXPIRY_END, SESSION_MIN = time(15, 10), time(13, 30), 375.0", "DAY_END, EXPIRY_END, SESSION_MIN = time(15, 30), time(13, 30), 375.0", "O"),
    ("the expiry end is 15:10", "DAY_END, EXPIRY_END, SESSION_MIN = time(15, 10), time(13, 30), 375.0", "DAY_END, EXPIRY_END, SESSION_MIN = time(15, 10), time(15, 10), 375.0", "O"),
    ("the next session is today", "    i = bisect.bisect_right(days, d)\n    if i < len(days):", "    i = bisect.bisect_left(days, d)\n    if i < len(days):", "O"),
    ("sessions between count the expiry day", "            out[\"exp\"] = (end, max(0, bisect.bisect_left(days, e) - bisect.bisect_right(days, d)))", "            out[\"exp\"] = (end, max(0, bisect.bisect_right(days, e) - bisect.bisect_right(days, d)))", "O"),
    ("the night is counted as trading time", "    return first + SESSION_MIN * sessions_between + last", "    return (end - T).total_seconds() / 60.0", "O"),
    ("the previous high is asked from above it", "            if s0 < prev_hi_lo[0]:", "            if True:", "O"),
    ("fifths are taken across times of day", "def by_time(r: dict):\n    return r[\"hm\"]", "def by_time(r: dict):\n    return \"all\"", "G"),
    ("the expiry horizon is compared across sessions-left", '    return by_left_time if outcome.endswith("_exp") else by_time', "    return by_time", "G"),
    ("sessions-left is left out of its own group", '    return (r.get("left"), r["hm"])', '    return (None, r["hm"])', "G"),
    ("a reading is halved over the whole period", "    return ds[len(ds) // 2] if ds else 0", "    return (max(dpos) + 1) // 2 if dpos else 0", "G"),
    ("a thin time of day is graded", "        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME or v[0] == v[-1]:", "        if r.get(key) is None or v is None or v[0] == v[-1]:", "G"),
    ("a flat reading is graded", "        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME or v[0] == v[-1]:", "        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME:", "G"),
    ("ties are split by position", "            out.append(min(4, bisect.bisect_left(v, float(r[key])) * 5 // len(v)) + 1)", "            out.append(min(4, bisect.bisect_right(v, float(r[key])) * 5 // len(v)) + 1)", "G"),
    ("an outcome is not centred", "    return [None if o.get(key) is None else o[key] - tot[group(r)][0] / tot[group(r)][1] for r, o in zip(rows, outs)]", "    return [o.get(key) for r, o in zip(rows, outs)]", "G"),
    ("D is bottom less top", '    return {"D": None if thin else hi[0] / hi[1] - lo[0] / lo[1],', '    return {"D": None if thin else lo[0] / lo[1] - hi[0] / hi[1],', "G"),
    ("a thin cell has a D", "    thin = min(lo[1], hi[1]) < MIN_ROWS or min(len(lo[2]), len(hi[2])) < MIN_DAYS", "    thin = False", "G"),
    ("one day is enough", "    thin = min(lo[1], hi[1]) < MIN_ROWS or min(len(lo[2]), len(hi[2])) < MIN_DAYS", "    thin = min(lo[1], hi[1]) < MIN_ROWS", "G"),
    ("stable on mixed signs", "    return all(x is not None and x != 0 for x in ds) and len({x > 0 for x in ds}) == 1", "    return all(x is not None and x != 0 for x in ds)", "G"),
    ("stable with a quarter missing", "    return all(x is not None and x != 0 for x in ds) and len({x > 0 for x in ds}) == 1", "    return len({x > 0 for x in ds if x}) == 1", "G"),
    ("the second half is the whole period", 'lambda d, h=h: d >= h)}', 'lambda d, h=h: True)}', "A"),
    ("the chance count takes the top fifth for both ends", "                    if g in (1, 5):\n                        m[(int(d >= h), g)].setdefault(d, []).append(hm_pos[r[\"hm\"]])", "                    if g in (1, 5):\n                        m[(int(d >= h), 5)].setdefault(d, []).append(hm_pos[r[\"hm\"]])", "A"),
    ("the cells halve a reading over the whole period", "                h = second_half_from(grade[(s, k)], data[s][\"dpos\"])", "                h = len(data[s][\"days\"]) / 2.0", "A"),
    ("the count halves a reading over the whole period", "            h = second_half_from(fifths(rows, k), dpos)", "            h = len(data[s][\"days\"]) / 2.0", "A"),
    ("the cells grade the expiry horizon across sessions-left", 'grade.update({(s, k, "exp"): fifths(data[s]["rows"], k, by_left_time) for s in syms for k in readings})', 'grade.update({(s, k, "exp"): fifths(data[s]["rows"], k, by_time) for s in syms for k in readings})', "A"),
    ("the count grades the expiry horizon across sessions-left", 'fifths(data[s]["rows"], k, by_left_time if kind else by_time)', 'fifths(data[s]["rows"], k, by_time)', "A"),
    ("the push is graded with its sign", '            size = fifths(rows, "abs_" + k)', "            size = fifths(rows, k)", "A"),
    ("carry is the bare move", "                tot += sg * x", "                tot += x", "A"),
    ("damped and amplified are swapped", '                    m["damped" if c in (4, 5) else "amplified"].append(', '                    m["amplified" if c in (4, 5) else "damped"].append(', "A"),
    ("the in-order shuffles deal no day", "            x = mv[s][deal[d]][p]", "            x = mv[s][d][p]", "A"),
    ("small pushes are counted as large", "                if z in (4, 5) and sign(r.get(k)) and c is not None and c != 3:", "                if z is not None and sign(r.get(k)) and c is not None and c != 3:", "A"),
    ("the chance count ignores the row minimum", "                            mean[g] = None if cnt < MIN_ROWS or nd < MIN_DAYS else tot / cnt", "                            mean[g] = None if not cnt else tot / cnt", "A"),
    ("no day is dealt", "                                src = deal[s][d]", "                                src = d", "A"),
    ("a deal as strong is not counted", "            as_strong[c] += b > 0 and a >= b", "            as_strong[c] += 0", "A"),
    ("a deal counts as strong only when stronger still", "            as_strong[c] += b > 0 and a >= b", "            as_strong[c] += b > 0 and a >= 2 * b + 1", "A"),
    ("a cell's strength is its largest quarter", "                strength.append(min(abs(x) for x in four) if ok else 0.0)", "                strength.append(max(abs(x) for x in four) if ok else 0.0)", "A"),
    ("the deals are not seeded", "    rng, dealt = random.Random(seed), []", "    rng, dealt = random.Random(), []", "A"),
    ("each index is dealt on its own", "            if one_deal:\n                deal[s] = base", "            if False:\n                deal[s] = base", "A"),
    ("the deal is no deal", "    rng.shuffle(p)\n    return p", "    return p", "A"),
    ("yesterday's high is today's", "            a, b = bisect.bisect_left(paths[sym][0], datetime.combine(days[i - 1], S1.SESSION[0], IST)), bisect.bisect_right(paths[sym][0], datetime.combine(days[i - 1], DAY_END, IST))",
     "            a, b = bisect.bisect_left(paths[sym][0], datetime.combine(days[i], S1.SESSION[0], IST)), bisect.bisect_right(paths[sym][0], datetime.combine(days[i], DAY_END, IST))", "A"),
    ("plain per cent is divided by the unit", '            out[f"rngp_{h}"] = (max(hi, s0) - min(lo, s0)) / s0 * 100.0', '            out[f"rngp_{h}"] = (max(hi, s0) - min(lo, s0)) / uh', "O"),
    ("a reach from above is read as from below", "            side = 1 if p1 > p0 else -1", "            side = 1", "E"),
    ("every reach of a strike is counted", "                if key in seen:\n                    continue\n", "", "E"),
    ("the role is read from the day's last row", "                row = rs[bisect.bisect_right(times, ts[i]) - 1]", "                row = rs[-1]", "E"),
    ("the race has no distance", "                A, back = RACE_U * u, None", "                A, back = 0.0, None", "E"),
    ("back and beyond are swapped in the race", "                    if x >= A:\n                        back = 0.0\n                        break\n                    if x <= -A:\n                        back = 1.0",
     "                    if x >= A:\n                        back = 1.0\n                        break\n                    if x <= -A:\n                        back = 0.0", "E"),
    ("a reach after 14:10 is kept", "            if ts[i] > last:\n                break\n", "", "E"),
    ("the close ignores the side of the reach", '"beyond": None if end is None else float(side * (end - K) > 0),', '"beyond": None if end is None else float(end - K > 0),', "E"),
    ("near is measured in whole units", '"near": None if end is None else float(abs(end - K) <= A)})', '"near": None if end is None else float(abs(end - K) <= u)})', "E"),
    ("a stale end is used for the close", "        end = vs[b - 1] if close - ts[b - 1] <= END_MAX_AGE else None", "        end = vs[b - 1]", "E"),
    ("a row with no unit still gives a reach", "                if not u:\n                    continue\n", "                u = u or 80.0\n", "E"),
    ("a strike with a role counts as ordinary", '    W, O = [e for e in use if role in e["roles"]], [e for e in use if not e["roles"]]', '    W, O = [e for e in use if role in e["roles"]], [e for e in use if role not in e["roles"]]', "E"),
    ("the other side's reaches are mixed in", '    use = [e for e in enc if e[y] is not None and (side == 0 or e["side"] == side)]', "    use = [e for e in enc if e[y] is not None]", "E"),
    ("four days are enough for a gap", "    if len(both) < MIN_DAYS:\n        return out\n", "", "E"),
    ("the reshuffles are not seeded", "    rng, far = random.Random(seed), 0", "    rng, far = random.Random(), 0", "E"),
    ("a reshuffle counts only when further still", "        far += (g >= obs) if obs > 0 else (g <= obs) if obs < 0 else True", "        far += (g > obs) if obs > 0 else (g < obs) if obs < 0 else False", "E"),
    ("an unregistered table is read", "    if hashlib.sha256(raw).hexdigest() != TABLES[sym]:", "    if False:", "T"),
    ("the window end is not enforced", "    if hi > date.fromisoformat(X1.WINDOW_END[symbol]):\n        raise SystemExit(f\"REFUSED: {symbol} window to {hi} passes the window end\")\n", "", "T"),
    ("a reserved day is read", "        if d.weekday() < 5:\n            RS.refuse_reserved(symbol, d)\n", "", "T"),
    ("off-hours index points are kept", "    pts = sorted((x, v) for x, v in pts if S1.SESSION[0] <= x.time() <= S1.SESSION[1] and x.date() < hi)", "    pts = sorted((x, v) for x, v in pts if x.date() < hi)", "T"),
    ("a column is named t, which the reader's own wrapper uses", 'f"select ts, spot from public.market_spot_snapshots', 'f"select ts as t, spot from public.market_spot_snapshots', "T"),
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
        mod.__file__ = str(REPO / "run_read2_stage2.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"READ2 STAGE2 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
