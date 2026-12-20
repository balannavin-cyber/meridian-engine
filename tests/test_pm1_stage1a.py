#!/usr/bin/env python3
"""PM-1 stage 1, part 1: the rule for time, structure, wall cover and candles, on hand-built rows.

Rule 0 -- what each cell would catch:
  A1  a Board row stamped after the checkpoint, or stored after it, is used; LATE and MISSING are confused; the read steps back too far
  A2  corridor and wall cover are mis-stated, or a call spread is read as a put spread
  A3  a view (since entry, since session start, 30 minutes) uses a row not yet stored; the three closes include today
  A4  a candle that is not complete at the moment is read (rule 0a); a level's break is read from bars before it formed
  A5  the sold strike or the wall is placed on the wrong side of the candle level; the lean comparison is reversed
  A6  an outcome reaches the evidence; an observation is lost; a day on or after the window end is read
"""
from __future__ import annotations

import json
import sys
import types
from datetime import date, datetime, time, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import test_spot1 as TS  # noqa: E402
import run_spot1 as S  # noqa: E402
import run_pm1_stage1a as A  # noqa: E402

SRC = (REPO / "run_pm1_stage1a.py").read_text(encoding="utf-8")
IST = T1.IST
D0, D1, D2 = date(2026, 10, 5), date(2026, 10, 6), date(2026, 10, 7)


def at(d, hh, mm, ss=0):
    return datetime(d.year, d.month, d.day, hh, mm, ss, tzinfo=IST)


def row(t, stored_after=20, spot=100.0, flip=98.0, peak=100.0, pw=95.0, cw=105.0, net=1.0, conc=0.2):
    return {"ts": t, "stored": t + timedelta(seconds=stored_after), "spot": spot, "flip": flip, "peak": peak, "pw": pw, "cw": cw, "net": net, "conc": conc}


def mom(ts, side="PUT", short=96.0, entry=None):
    return {"symbol": "X", "pos": 0, "kind": "P50", "ts": ts, "week": "2026-10-08", "left": 2, "side": side, "short": short, "long": short - 2,
            "entry_ts": entry or at(ts.date(), 10, 0)}


def cells(mod=None) -> list:
    M = mod or A
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def a1():
        T = at(D1, 11, 0)
        pts = M.by_point([row(at(D1, 10, 50, 7)), row(at(D1, 10, 55, 9), stored_after=600), row(at(D1, 11, 0, 8), stored_after=400), row(at(D1, 11, 5, 3))])
        r, age = M.pick(pts, T)
        late = M.pick(M.by_point([row(at(D1, 11, 0, 8), stored_after=400)]), T)
        far = M.pick(M.by_point([row(at(D1, 10, 40, 1))]), T)
        edge = M.pick(M.by_point([row(at(D1, 10, 45, 1))]), T)
        two = M.by_point([row(at(D1, 11, 0, 30), spot=1.0), row(at(D1, 11, 0, 5), spot=2.0)])
        ok = (r["ts"] == at(D1, 10, 50, 7) and age == 10 and late == (None, "LATE") and far == (None, "MISSING") and edge[1] == 15
              and two[T]["spot"] == 2.0 and M.pick(M.by_point([row(at(D1, 11, 0, 8), stored_after=290)]), T)[1] == 0
              and M.pick(M.by_point([row(at(D1, 11, 4, 30), stored_after=90)]), T)[1] == 0          # stored 11:06, a minute and a half after its own stamp
              and M.pick(M.by_point([row(at(D1, 11, 4, 30), stored_after=301)]), T) == (None, "LATE"))
        return ok, "nearest of four points stored by the checkpoint's end; later rows never; LATE is not MISSING"
    cell("A1", a1)

    def a2():
        ok = (M.corridor(100.0, 95.0, 105.0)[0] == "MIDDLE" and M.corridor(96.5, 95.0, 105.0)[0] == "EDGE" and M.corridor(94.0, 95.0, 105.0)[0] == "OUTSIDE"
              and abs(M.corridor(100.0, 95.0, 105.0)[1] - 10.0) < 1e-9 and M.corridor(100.0, None, 105.0) == (None, None)
              and M.wall_cover("PUT", 94.0, 100.0, 95.0, 105.0) == ("COVERED", 1.0) and M.wall_cover("PUT", 96.0, 100.0, 95.0, 105.0)[0] == "UNCOVERED"
              and M.wall_cover("PUT", 95.0, 100.0, 95.0, 105.0)[0] == "AT" and M.wall_cover("PUT", 90.0, 94.0, 95.0, 105.0)[0] == "WALL_PASSED"
              and M.wall_cover("CALL", 106.0, 100.0, 95.0, 105.0) == ("COVERED", 1.0) and M.wall_cover("CALL", 104.0, 100.0, 95.0, 105.0)[0] == "UNCOVERED"
              and M.wall_move("PUT", 96.0, 95.0) == "TOWARD" and M.wall_move("CALL", 106.0, 105.0) == "AWAY" and M.wall_move("CALL", 104.0, 105.0) == "TOWARD"
              and M.wall_move("PUT", 95.0, 95.0) == "SAME" and M.wall_move("PUT", None, 95.0) is None)
        return ok, "corridor in three states; cover and wall move read from the position's own side"
    cell("A2", a2)

    def a3():
        T = at(D2, 11, 0)
        rows = [row(at(D0, 15, 25, 5), peak=100.0), row(at(D1, 15, 25, 5), peak=100.0), row(at(D2, 9, 20, 5), peak=99.0, pw=96.0, flip=97.0, stored_after=3 * 3600),
                row(at(D2, 10, 0, 5), peak=99.0, pw=94.0), row(at(D2, 10, 30, 5), peak=100.0, pw=96.0, stored_after=3000),
                row(at(D2, 11, 0, 5), peak=100.0, pw=95.0, spot=100.0, flip=98.0), row(at(D2, 15, 25, 5), peak=100.0)]
        b = M.board_reading(mom(T), M.by_point(rows), rows[2])
        before = M.board_reading(mom(at(D0 - timedelta(days=3), 11, 0)), M.by_point(rows), None)
        few = M.board_reading(mom(T), M.by_point(rows[1:]), None)
        ok = (b["status"] == "OK" and b["age_min"] == 0 and abs(b["flip_dist_pct"] - 2.0) < 1e-9 and b["wall_cover"] == "UNCOVERED"
              and b["view_entry"] and b["wall_move_entry"] == "TOWARD" and b["peak_moved_entry"] is True and b["view_session"] and b["wall_move_session"] == "TOWARD"
              and b["view_m30"] is False and b["peak_same_3_closes"] is None and abs(b["peak_drift_pct"] - 1.0) < 1e-9
              and before["status"] == "BEFORE" and before["gross_pin"] == "ABSENT" and few["peak_same_3_closes"] is None and b["gross_pin"] == "ABSENT")
        three = M.board_reading(mom(T), M.by_point([row(at(D0 - timedelta(days=3), 15, 25, 5), peak=100.0)] + rows), None)
        return ok and three["peak_same_3_closes"] is True, "views use only rows stored in time; the three closes are earlier sessions"
    cell("A3", a3)

    def world():
        rows = TS.day_rows(D0, {0: (100, 101, 99, 100), 70: (100, 100.5, 97.0, 100), 73: (100, 100, 90.0, 100)})   # low 97 by 15:15; 90 after it is not seen
        rows += TS.day_rows(D1, {0: (100, 103, 100, 103), 8: (103, 103, 103, 103), 9: (103, 103, 96.0, 103), 14: (103, 103, 98.0, 103), 16: (103, 103, 97.5, 103), 31: (103, 103, 97.0, 103)})
        good, dropped = A.sessions(rows) if mod is None else mod.sessions(rows)
        return S.stream_of(good)

    def a4():
        stream, span, days = world()
        c = lambda hh, mm, **k: M.candle_reading(mom(at(D1, hh, mm), entry=at(D1, 10, 0), **k), stream, span, days, "UP", (None, None), 1.0)   # noqa: E731
        early, ten, mid, later = c(9, 55), c(10, 0), c(10, 25), c(10, 30)
        ok = (early["f45_today"] == "NOT_FORMED" and ten["f45_today"] == "SUPPORTS" and ten["f45_today_band"] == ">=95"
              and ten["c75_level"] == 97.0 and ten["c75_through"] is False and mid["c75_level"] == 97.0 and mid["c75_through"] is True
              and later["c75_level"] == 96.0 and later["c75_through"] is False and c(11, 40)["c75_level"] == 96.0
              and c(11, 45)["c75_level"] == 97.5 and c(11, 45)["c75_through"] is False and c(12, 0)["c75_through"] is True
              and mid["pday_level"] == 97.0 and ten["pday_through"] is False and mid["pday_through"] is True
              and len(M.sessions(TS.day_rows(D0, skip=range(71, 75)))[0]) == 0 and len(M.sessions(TS.day_rows(D0, skip=(5, 6, 7)))[0]) == 1
              and len(M.sessions(TS.day_rows(D0, skip=(5, 6, 7, 8)))[0]) == 0
              and M.sessions([(datetime(D0.year, D0.month, D0.day, 9, 5), 1.0, 1.0, 1.0, 1.0)] + TS.day_rows(D0))[0][D0][0][0].time() == time(9, 15)
              and c(10, 0, side="CALL")["f45_today"] == "AGAINST" and M.candle_reading(mom(at(D2, 11, 0)), stream, span, days, "UP", (None, None), 1.0)["status"] == "NO_SESSION")
        return ok, "a candle is read only once its last bar has ended; a level's break is counted only after it formed"
    cell("A4", a4)

    def a5():
        stream, span, days = world()
        c = lambda short, side="PUT", lean="UP", walls=(None, None): M.candle_reading(   # noqa: E731
            mom(at(D1, 10, 30), side=side, short=short, entry=at(D1, 10, 0)), stream, span, days, lean, walls, 1.0)
        ok = (c(95.5)["c75_strike"] == "BEYOND" and c(96.5)["c75_strike"] == "INSIDE" and c(104.0, "CALL")["c75_strike"] == "BEYOND"
              and c(102.0, "CALL")["c75_strike"] == "INSIDE" and c(95.5)["c75_wall"] is None and c(95.5, walls=(96.2, 110.0))["c75_wall"] == "TOGETHER"
              and c(95.5, walls=(94.0, 110.0))["c75_wall"] == "APART" and c(104.0, "CALL", walls=(95.0, 103.5))["c75_wall"] == "TOGETHER"
              and c(97.5)["f45_entry_vs_lean"] == "AGREE" and c(97.5, lean="DOWN")["f45_entry_vs_lean"] == "OPPOSE" and c(97.5, lean="CONTESTED")["f45_entry_vs_lean"] == "NO_LEAN"
              and abs(c(95.5)["c75_dist_pct"] - (103 - 96) / 103 * 100) < 1e-9)
        return ok, "strike and wall against the candle level on the position's own side; the lean against the opening candle"
    cell("A5", a5)

    def a6():
        pl, cl, cyc = T1.setup()
        store = {"positions": [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")], "rates": [[k[0], k[1], v] for k, v in T1.TC.RATES.items()]}
        days = [T1.D1 - timedelta(days=1)] + list(T1.TC.DAYS)
        hi = T1.D3 + timedelta(days=1)
        spots = [{"ts": (datetime.combine(d, time(9, 15), IST) + timedelta(minutes=k)).isoformat(), "spot": T1.TC.base_spot(datetime.combine(d, time(9, 15), IST) + timedelta(minutes=k))}
                 for d in days + [hi] for k in range(376)]
        spots += [{"ts": datetime.combine(d, t, IST).isoformat(), "spot": 19000.0} for d in days for t in (time(2, 0), time(9, 8), time(16, 10))]   # off-hours strays
        board = [{"ts": (datetime.combine(d, time(9, 15), IST) + timedelta(minutes=5 * k, seconds=4)).isoformat(),
                  "created_at": (datetime.combine(d, time(9, 15), IST) + timedelta(minutes=5 * k, seconds=30)).isoformat(), "e": T1.TC.EXP.isoformat() if hasattr(T1.TC.EXP, "isoformat") else T1.TC.EXP,
                  "spot": 20000, "flip": 19900, "peak": 20000, "conc": 0.2, "pw": 19800, "cw": 20200, "net": 5} for d in T1.TC.DAYS for k in range(75)]
        sent = set()

        def read(sql):
            key = "board" if "gex_cycle_history" in sql else "spot"
            if key in sent:
                return []
            sent.add(key)
            return board if key == "board" else spots
        import replay_situations as RS
        import run_x1_put_wall as X1
        old = X1.WINDOW_END["NIFTY"]
        X1.WINDOW_END["NIFTY"] = hi.isoformat()
        try:
            cls = [{"week": store["positions"][0]["week"], "sessions_left": "2", "lean": "UP"}]
            res = M.build("NIFTY", store, cls, read)
        finally:
            X1.WINDOW_END["NIFTY"] = old
        rates = {(i, e): v for i, e, v in store["rates"]}
        n = len(M.moments_of("NIFTY", store["positions"], rates))
        text = M.evidence(res)
        banned = ("ihv", "final", "rupees", "value", "class", "stopped", "worse")
        rep = "\n".join(M.report(res))
        ok = (n > 4 and all(g for _, g in M.checks(res, n)) and not any(b in text.lower() for b in banned) and json.loads(text)["rows"]
              and all(r["board"]["status"] == "OK" for r in res["rows"]) and all(r["candle"]["status"] == "OK" for r in res["rows"])
              and max(res["series"]).date() < hi and not all(g for _, g in M.checks(res, n + 1)) and "gross pin: ABSENT" in rep
              and not any(str(x) in rep for x in (19800, 20200, 20000)) and RS.Q1R_FROM > hi)
        return ok, "every observation has a row; no outcome word in the evidence; no level printed; the window end is not read"
    cell("A6", a6)
    return res


MUTANTS = [
    ("a row stored long after its stamp is used", '        if r["stored"] <= r["ts"] + FIVE:', "        if True:", "A1"),
    ("the clock is the checkpoint, not the run", '        if r["stored"] <= r["ts"] + FIVE:', '        if r["stored"] <= T + FIVE:', "A1"),
    ("the read steps back four points", "STEPS_BACK = 3", "STEPS_BACK = 4", "A1"),
    ("late is called missing", '    return None, ("LATE" if seen else "MISSING")', '    return None, "MISSING"', "A1"),
    ("the latest row of a point is taken", "        out.setdefault(PM.key5(r[\"ts\"]), r)", "        out[PM.key5(r[\"ts\"])] = r", "A1"),
    ("a call spread is covered like a put spread", '    gap = (wall - short if side == "PUT" else short - wall) / spot * 100', "    gap = (wall - short) / spot * 100", "A2"),
    ("the edge is half the corridor", "EDGE_SHARE = 0.2 ", "EDGE_SHARE = 0.5 ", "A2"),
    ("a wall moving up is toward a call spread", '    return "TOWARD" if (now > then) == (side == "PUT") else "AWAY"', '    return "TOWARD" if now > then else "AWAY"', "A2"),
    ("the session view takes a row not yet stored", '    day_first = next((r for t, r in sorted(pts.items()) if t.date() == T.date() and t <= T and r["stored"] <= r["ts"] + FIVE), None)',
     '    day_first = next((r for t, r in sorted(pts.items()) if t.date() == T.date()), None)', "A3"),
    ("today counts among the three closes", "        if t.date() < T.date():", "        if t.date() <= T.date():", "A3"),
    ("the first 45 minutes is read before 10:00", "        if day not in span or day > d or (day == d and T.time() < F45_END):       # not complete at the moment", "        if day not in span or day > d:", "A4"),
    ("an unfinished 75-minute candle is read", "(day < d or cuts[k + 1] <= done) and (day < d or datetime.combine(d, SLOT_END[k]) <= T)", "True", "A4"),
    ("a break before the level formed is counted", '        through = any((stream[j][3] < level) if put else (stream[j][2] > level) for j in range(c["b"], done))',
     '        through = any((stream[j][3] < level) if put else (stream[j][2] > level) for j in range(span[c["day"]][0], done))', "A4"),
    ("bars not yet complete are read", "    done = next((i for i in range(a, b) if stream[i][0] + FIVE > T), b)", "    done = next((i for i in range(a, b) if stream[i][0] > T + FIVE), b)", "A4"),
    ("a call's sold strike is judged like a put's", 'f"{name}_strike": "BEYOND" if ((m["short"] < level) if put else (m["short"] > level)) else "INSIDE",', 'f"{name}_strike": "BEYOND" if m["short"] < level else "INSIDE",', "A5"),
    ("the call wall is the put wall", "    wall = walls[0] if put else walls[1]", "    wall = walls[0]", "A5"),
    ("the lean comparison is reversed", '("AGREE" if (lean == "UP") == (col == "G") else "OPPOSE")', '("OPPOSE" if (lean == "UP") == (col == "G") else "AGREE")', "A5"),
    ("an outcome is kept with the moment", '"moment": {k: m[k] for k in MOMENT_KEYS}', '"moment": dict(m, final="WON")', "A6"),
    ("pre-open points are kept in the day", "        if S.FIRST_BAR <= t.time() < DAY_END:", "        if t.time() < DAY_END:", "A4"),
    ("bars after 15:15 are kept in the day", "        if S.FIRST_BAR <= t.time() < DAY_END:", "        if S.FIRST_BAR <= t.time():", "A4"),
    ("a session without its 15:10 bar is used", "        if S.FIRST_BAR not in times or LAST_BAR not in times:", "        if S.FIRST_BAR not in times:", "A4"),
    ("the window end is read", "    pts = [(t, v) for t, v in pts if t.date() < hi]", "    pass", "A6"),
]


def main() -> int:
    res = cells()
    for name, ok, note in res:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for name, old, new, cell in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  MUTANT ANCHOR {name}: count {SRC.count(old)}")
            continue
        m = types.ModuleType("run_pm1_stage1a_under_test")
        m.__file__ = str(REPO / "run_pm1_stage1a.py")
        exec(compile(SRC.replace(old, new), "run_pm1_stage1a.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"PM1-STAGE1A {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
