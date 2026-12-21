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
        r2 = dict(row)
        M.derive(r2)
        ok = ok and r2["abs_ret_open_u"] == 0.45 and r2["abs_pin_dist_u"] is None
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
        cond = M.conditioned({s: dict(v, rows=[dict(r, g_rs=r["a"], ret_30_u=r["b"], fm_px_d30=r["b"], br_net_d30=r["b"], basis_d30=r["b"]) for r in v["rows"]]) for s, v in data.items()},
                             *(lambda rr: (rr[1], rr[2]))(M.cells_of({s: dict(v, rows=[dict(r, g_rs=r["a"], ret_30_u=r["b"], fm_px_d30=r["b"], br_net_d30=r["b"], basis_d30=r["b"]) for r in v["rows"]])
                                                              for s, v in data.items()}, ("g_rs",) + M.PRESSURE, ["cont_60"])))
        ok = ok and set(cond) == {(s, k, n) for s in data for k in M.PRESSURE for n in ("upper", "lower")} and all(v["D"] is not None and abs(v["D"]) < 0.2 for v in cond.values())
        # prepare(): outcomes from a path, the previous day's high and low from the day before only
        days = [D1, D2]
        path = minute_path(days, lambda x: 100.0 + (x.date() == D2) * 50 + (x.hour * 60 + x.minute - 555) * 0.1)
        rows = [{"day": d.isoformat(), "hm": hm, "week": D2.isoformat(), "spot": S1_spot(path, at(d, hm)), "unit": 10.0, "ret_30_u": 0.1, "ret_60_u": 0.1, "ret_open_u": 0.1}
                for d in days for hm in HMS]
        pd = M.prepare({"NIFTY": rows}, {"NIFTY": path}, IST)["NIFTY"]
        ok = ok and pd["dpos"][:71] == [0] * 71 and pd["dpos"][71:] == [1] * 71 and pd["half"] == 1.0 and "pdh_brk_close" not in pd["outs"][0] and "pdh_brk_close" not in pd["outs"][71]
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
        return ok, "the registered tables only; the window end and reserved days refused; session points only; no column aliased t"
    cell("T", t)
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
    ("fifths are taken across times of day", '            by.setdefault(r["hm"], []).append(float(r[key]))', '            by.setdefault("all", []).append(float(r[key]))', "G"),
    ("a thin time of day is graded", "        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME or v[0] == v[-1]:", "        if r.get(key) is None or v is None or v[0] == v[-1]:", "G"),
    ("a flat reading is graded", "        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME or v[0] == v[-1]:", "        if r.get(key) is None or v is None or len(v) < MIN_AT_TIME:", "G"),
    ("ties are split by position", "            out.append(min(4, bisect.bisect_left(v, float(r[key])) * 5 // len(v)) + 1)", "            out.append(min(4, bisect.bisect_right(v, float(r[key])) * 5 // len(v)) + 1)", "G"),
    ("an outcome is not centred", '    return [None if o.get(key) is None else o[key] - tot[r["hm"]][0] / tot[r["hm"]][1] for r, o in zip(rows, outs)]', "    return [o.get(key) for r, o in zip(rows, outs)]", "G"),
    ("D is bottom less top", '    return {"D": None if thin else hi[0] / hi[1] - lo[0] / lo[1],', '    return {"D": None if thin else lo[0] / lo[1] - hi[0] / hi[1],', "G"),
    ("a thin cell has a D", "    thin = min(lo[1], hi[1]) < MIN_ROWS or min(len(lo[2]), len(hi[2])) < MIN_DAYS", "    thin = False", "G"),
    ("one day is enough", "    thin = min(lo[1], hi[1]) < MIN_ROWS or min(len(lo[2]), len(hi[2])) < MIN_DAYS", "    thin = min(lo[1], hi[1]) < MIN_ROWS", "G"),
    ("stable on mixed signs", "    return all(x is not None and x != 0 for x in ds) and len({x > 0 for x in ds}) == 1", "    return all(x is not None and x != 0 for x in ds)", "G"),
    ("stable with a quarter missing", "    return all(x is not None and x != 0 for x in ds) and len({x > 0 for x in ds}) == 1", "    return len({x > 0 for x in ds if x}) == 1", "G"),
    ("the second half is the whole period", 'lambda d, h=h: d >= h)}', 'lambda d, h=h: True)}', "A"),
    ("the chance count takes the top fifth for both ends", "                if g in (1, 5):\n                    m[(int(d >= h), g)].setdefault(d, []).append(hm_pos[r[\"hm\"]])", "                if g in (1, 5):\n                    m[(int(d >= h), 5)].setdefault(d, []).append(hm_pos[r[\"hm\"]])", "A"),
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
