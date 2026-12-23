#!/usr/bin/env python3
"""MP-1: positions held one at a time, harvested, and checked before each night, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  M  the carry checks: the day's move scaled wrongly or taken toward safety; R upside down; a check on expiry day,
     more than one a day, or outside 15:10 to 15:20; a blank checkpoint filled; "near" and "against the position"
     misjudged; a position that cannot be priced always carried
  A  an arm's rules: the base arm differing from the recorded 2 x stop, 13:30 arm; the harvest at the wrong level; a
     carry check that closes at its own checkpoint, or closes when it should not, or under the wrong arm
  C  one at a time: two positions of a side held together; a position reopened at the checkpoint that closed the
     last; the sides or the weeks sharing a slot; the reference arm thinned
  G  margin: a held day left out or an unheld day counted; a day with no figure passed over; the sums and the peak
"""
from __future__ import annotations

import contextlib
import io
import math
import sys
import types
from datetime import date, datetime, time
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_mp1 as S  # noqa: E402
import run_s2a as S2  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402

SRC = (REPO / "run_mp1.py").read_text(encoding="utf-8")
TC = T1.TC
D1, D2, D3 = T1.D1, T1.D2, T1.D3
RATES = dict(TC.RATES)


def rise(day, t0, pts):
    return lambda ts: TC.base_spot(ts) + (pts if ts.date() == day and ts.time() >= t0 else 0.0)


def pos(legs, cyc, side="PUT", entry=None, cohort=2, method="DELTA-0.30", week=None):
    p = T2.pos(legs, cyc, method=method, side=side)
    p["cohort"] = cohort
    if week:
        p["week"] = week
    if entry is not None:
        p["entry_ts"] = entry.isoformat()
        p["path"] = T2.R.jsonable(ST.path_of(legs, cyc, entry))
    return p


def near(a, b, tol=1e-9):
    return a is not None and b is not None and abs(float(a) - float(b)) <= tol


def own_check(legs, run, t, first):
    """The carry figures worked out here, apart from the code under test."""
    F, T = float(run["spot"]), L.years_to(t, TC.STOP)
    vols = []
    for leg in legs:
        row = run["rows"][(Dec(str(leg["strike"])), leg["opt_type"])]
        m = (float(row["bid"]) + float(row["ask"])) / 2
        vols.append({"iv": (L.implied_vol_put if leg["opt_type"] == "PE" else L.implied_vol_call)(m, F, float(leg["strike"]), T)})
    mv = vols[0]["iv"] * math.sqrt(1 / 252)
    sgn = -1.0 if legs[0]["opt_type"] == "PE" else 1.0
    loss = K.model_liability(legs, vols, F, T, shift=sgn * mv) - K.model_liability(legs, vols, F, T)
    left = H.close_cost(H.leg_quotes(legs, run))
    return {"R": float(left) / loss, "loss": loss, "move": mv, "left": left, "near": abs(F - float(legs[0]["strike"])) <= 0.5 * mv * F,
            "adverse": sgn * (F - float(first)) / float(first) >= 0.5 * mv}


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

    def m():
        pl, cl, cyc = T1.setup()
        ok = True
        for legs, side in ((pl, "PUT"), (cl, "CALL")):
            p = pos(legs, cyc, side)
            lg = M.R.legs_of(p)
            c2 = ST.cycles_from(lg, p["path"])
            ch = M.checks_of(p, lg, c2)
            ok = ok and [c["ts"] for c in ch] == [T1.at(D1, 15, 10), T1.at(D2, 15, 10)]
            for c in ch:
                run = next(x["run"] for x in c2 if x["cycle_ts"] == c["ts"])
                first = next(x["run"]["spot"] for x in c2 if x["cycle_ts"].date() == c["ts"].date() and x["run"] is not None)
                w = own_check(lg, run, c["ts"], first)
                ok = ok and near(c["R"], w["R"]) and near(c["loss"], w["loss"]) and near(c["move"], w["move"]) and c["left"] == w["left"] and c["near"] == w["near"] and c["adverse"] == w["adverse"]
                ok = ok and c["loss"] > 0 and 0.005 < c["move"] < 0.02 and c["R"] > 0
        p = pos(pl, cyc)
        lg = M.R.legs_of(p)
        blank = [dict(c, run=None) if c["cycle_ts"] == T1.at(D1, 15, 10) else c for c in ST.cycles_from(lg, p["path"])]
        ok = ok and [c["ts"] for c in M.checks_of(p, lg, blank)] == [T1.at(D1, 15, 15), T1.at(D2, 15, 10)]
        none = [dict(c, run=None) if c["cycle_ts"].date() == D1 and time(15, 10) <= c["cycle_ts"].time() <= time(15, 20) else c for c in ST.cycles_from(lg, p["path"])]
        ok = ok and [c["ts"] for c in M.checks_of(p, lg, none)] == [T1.at(D2, 15, 10)]
        late = pos(pl, cyc, entry=T1.at(D2, 10, 0), cohort=1)
        ok = ok and [c["ts"] for c in M.checks_of(late, M.R.legs_of(late), ST.cycles_from(M.R.legs_of(late), late["path"]))] == [T1.at(D2, 15, 10)]
        # the fall of 120 points on the afternoon of the first day: threatened, on a day that went against it, and not stopped
        fl, _, fcyc = T1.setup(T1.fall(D1, time(14, 0), time(15, 40), 120))
        fp = pos(fl, fcyc)
        fc = M.checks_of(fp, M.R.legs_of(fp), ST.cycles_from(M.R.legs_of(fp), fp["path"]))[0]
        ok = ok and fc["near"] is True and fc["adverse"] is True and fc["R"] > 0.5
        mild = M.checks_of(pos(*T1.setup(T1.fall(D1, time(14, 0), time(15, 40), 60))[::2]), fl, ST.cycles_from(fl, pos(*T1.setup(T1.fall(D1, time(14, 0), time(15, 40), 60))[::2])["path"]))[0]
        ok = ok and mild["near"] is False and mild["adverse"] is False
        nc = M.not_carried
        ok = ok and nc({"R": 0.19, "near": False, "adverse": False, "left": Dec(1)}, Dec(30)) == {"C1": True, "C2": False, "C": True}
        ok = ok and nc({"R": 0.20, "near": True, "adverse": True, "left": Dec(1)}, Dec(30)) == {"C1": False, "C2": True, "C": True}
        ok = ok and nc({"R": 0.9, "near": True, "adverse": False, "left": Dec(1)}, Dec(30)) == {"C1": False, "C2": False, "C": False}
        ok = ok and nc({"R": 0.9, "near": False, "adverse": True, "left": Dec(1)}, Dec(30)) == {"C1": False, "C2": False, "C": False}
        ok = ok and nc({"R": None, "near": None, "adverse": None, "left": Dec(30)}, Dec(30)) == {"C1": True, "C2": True, "C": True}
        ok = ok and nc({"R": None, "near": None, "adverse": None, "left": Dec("29.9")}, Dec(30)) == {"C1": False, "C2": False, "C": False}
        ok = ok and M.reward_to_risk(lg, None, T1.at(D1, 15, 10), TC.STOP) is None
        ok = ok and (M.CARRY_MIN, M.NEAR_MOVES, M.ADVERSE_MOVES, M.CHECK_FROM, M.CHECK_TO, M.YEAR_DAYS, M.STOP_AT) == (0.20, 0.5, 0.5, time(15, 10), time(15, 20), 252.0, (15, 30))
        return ok, "the carry figures equal an independent working; one check a session before expiry day, in its window; the two rules"
    cell("M", m)

    def a():
        pl, cl, cyc = T1.setup()
        ok = True
        for legs, side in ((pl, "PUT"), (cl, "CALL")):
            p = pos(legs, cyc, side)
            base, rec = M.manage(p, RATES), S2.arms_of(p, RATES)["S2a"]
            ok = ok and (base["status"], base["exit_ts"], base["exit_reason"], base["rupees"]) == (rec["status"], rec["exit_ts"], rec["exit_reason"], rec["rupees"])
            ok = ok and base["exit_ts"] == T1.at(D3, 13, 30) and base["exit_reason"] == "PLANNED_EXIT" and len(base["checks"]) == 2
            lg = M.R.legs_of(p)
            c2 = [c for c in ST.cycles_from(lg, p["path"]) if c["cycle_ts"] > T1.ENTRY]
            credit = base["credit_quoted"]
            for key, lvl in (("H50", Dec("0.50")), ("H75", Dec("0.25"))):
                want = next(c["cycle_ts"] for c in c2 if H.leg_quotes(lg, c["run"]) is not None and H.close_cost(H.leg_quotes(lg, c["run"])) <= lvl * credit)
                r = M.manage(p, RATES, key)
                ok = ok and r["exit_ts"] == want and r["exit_reason"] == "HARVEST" and r["cost_quoted"] <= lvl * credit
                ok = ok and r["rupees"] == K.campaign_rupees(lg, r["entry_quotes"], r["exit_quotes"], int(p["lot"]), RATES, p["exchange"], M.R.SLIP)
            ok = ok and M.manage(p, RATES, "H50")["exit_ts"] <= M.manage(p, RATES, "H75")["exit_ts"]
            for carry in ("C1", "C2", "C"):                                                    # a calm week: nothing fails a check
                ok = ok and M.manage(p, RATES, None, carry)["exit_reason"] == "PLANNED_EXIT" and M.manage(p, RATES, None, carry)["rupees"] == base["rupees"]
        big = T1.find(D2, time(11, 0), time(12, 0), 2.2, 3.5)                                  # a stop on the second day, in every arm alike
        sl, _, scyc = T1.setup(T1.fall(D2, time(11, 0), time(12, 0), big))
        sp = pos(sl, scyc)
        st, rec = M.manage(sp, RATES), S2.arms_of(sp, RATES)["S2a"]
        ok = ok and st["exit_reason"] == "RISK_EXIT" and (st["exit_ts"], st["rupees"]) == (rec["exit_ts"], rec["rupees"]) and st["exit_ts"].date() == D2
        ok = ok and M.manage(sp, RATES, None, "C")["exit_reason"] == "RISK_EXIT"
        fl, _, fcyc = T1.setup(T1.fall(D1, time(14, 0), time(15, 40), 120))                    # threatened at the first close, not stopped
        fp = pos(fl, fcyc)
        hold, t2, r1, both = M.manage(fp, RATES), M.manage(fp, RATES, None, "C2"), M.manage(fp, RATES, None, "C1"), M.manage(fp, RATES, None, "C")
        ok = ok and hold["exit_reason"] == "PLANNED_EXIT" and r1["exit_reason"] == "PLANNED_EXIT" and r1["rupees"] == hold["rupees"]
        ok = ok and t2["exit_reason"] == "SIGNAL_EXIT" and t2["exit_ts"] == T1.at(D1, 15, 15) and t2["signal_ts"] == T1.at(D1, 15, 10) and both["exit_ts"] == t2["exit_ts"]
        ok = ok and t2["rupees"] < 0 < hold["rupees"] and [c["ts"] for c in t2["checks"]] == [T1.at(D1, 15, 10)] and t2["checks"][0]["stop_carry"] == {"C1": False, "C2": True, "C": True}
        ok = ok and near(t2["checks"][0]["value"], K.campaign_rupees(M.R.legs_of(fp), t2["entry_quotes"], t2["checks"][0]["q"], int(fp["lot"]), RATES, fp["exchange"], M.R.SLIP))
        ul, _, ucyc = T1.setup(rise(D2, time(14, 0), 30))                                      # little left at the second close
        up = pos(ul, ucyc)
        u1, u2, u0 = M.manage(up, RATES, None, "C1"), M.manage(up, RATES, None, "C2"), M.manage(up, RATES)
        ok = ok and u1["exit_reason"] == "SIGNAL_EXIT" and u1["exit_ts"] == T1.at(D2, 15, 15) and u2["exit_reason"] == "PLANNED_EXIT" and u2["rupees"] == u0["rupees"]
        ok = ok and 0 < u1["rupees"] < u0["rupees"] and M.manage(up, RATES, None, "C")["exit_ts"] == u1["exit_ts"]
        ok = ok and M.manage(up, RATES, "H50", "C1")["exit_reason"] == "HARVEST"              # the harvest comes first
        ok = ok and M.RISK_AT == Dec("2") and M.HARVEST == {"H50": Dec("0.50"), "H75": Dec("0.25")}
        ok = ok and [(n, h, c, o) for n, h, c, o in M.ARMS] == [("STACK", None, None, False), ("ONE", None, None, True), ("ONE-H50", "H50", None, True), ("ONE-H75", "H75", None, True),
                                                                 ("ONE-R", None, "C1", True), ("ONE-H50-T", "H50", "C2", True), ("ONE-R-T", None, "C", True)]
        return ok, "the base arm is the recorded one; harvest levels; a failed check closes at the next checkpoint, under its own arm only"
    cell("A", a)

    def c():
        def r(entry, exit_, reason="HARVEST", status="CLOSED"):
            return {"status": status, "entry_ts": entry, "exit_ts": exit_, "exit_reason": reason, "rupees": Dec(1)}
        a1, b1, c1 = r(T1.at(D1, 10, 0), T1.at(D2, 11, 0)), r(T1.at(D2, 10, 0), T1.at(D3, 13, 30), "PLANNED_EXIT"), r(T1.at(D3, 10, 0), T1.at(D3, 13, 30), "RISK_EXIT")
        got = M.chain([c1, a1, b1])
        ok = [(x["entry_ts"], x["after"]) for x in got] == [(T1.at(D1, 10, 0), None), (T1.at(D3, 10, 0), "HARVEST")]
        edge = M.chain([r(T1.at(D1, 10, 0), T1.at(D2, 10, 0)), r(T1.at(D2, 10, 0), T1.at(D3, 13, 30))])
        ok = ok and len(edge) == 1                                                             # closed AT the next entry checkpoint: the side is not yet empty
        free = M.chain([r(T1.at(D1, 10, 0), T1.at(D2, 9, 55), "RISK_EXIT"), r(T1.at(D2, 10, 0), T1.at(D3, 13, 30))])
        ok = ok and len(free) == 2 and free[1]["after"] == "RISK_EXIT"
        never = M.chain([r(None, None, None, "NO_ENTRY"), r(T1.at(D2, 10, 0), T1.at(D3, 13, 30))])
        ok = ok and len(never) == 1 and never[0]["after"] is None and M.chain([]) == []
        pl, cl, cyc = T1.setup(rise(D1, time(11, 0), 150))                                     # puts decay fast on the first day; calls are threatened
        ps = [pos(pl, cyc, "PUT"), pos(pl, cyc, "PUT", T1.at(D2, 10, 0), 1), pos(cl, cyc, "CALL"), pos(cl, cyc, "CALL", T1.at(D2, 10, 0), 1)]
        stack = M.run_arm(ps, RATES, None, None, False)
        one = M.run_arm(ps, RATES, None, None, True)
        h50 = M.run_arm(ps, RATES, "H50", None, True)
        ok = ok and len(stack) == 4 and all(x["after"] is None for x in stack)
        ok = ok and sorted((x["p"]["side"], x["p"]["cohort"]) for x in one) == [("CALL", 1), ("CALL", 2), ("PUT", 2)]                              # the call was stopped on the first day; its side was empty at the second entry
        ok = ok and next(x for x in one if (x["p"]["side"], x["p"]["cohort"]) == ("CALL", 1))["after"] == "RISK_EXIT"
        three = M.chain([r(T1.at(D1, 10, 0), T1.at(D1, 12, 0), "HARVEST"), r(T1.at(D2, 10, 0), T1.at(D2, 12, 0), "RISK_EXIT"), r(T1.at(D3, 10, 0), T1.at(D3, 13, 30), "PLANNED_EXIT")])
        ok = ok and [x["after"] for x in three] == [None, "HARVEST", "RISK_EXIT"]
        puts = [x for x in h50 if x["p"]["side"] == "PUT"]
        ok = ok and [x["p"]["cohort"] for x in puts] == [2, 1] and puts[0]["exit_reason"] == "HARVEST" and puts[0]["exit_ts"].date() == D1 and puts[1]["after"] == "HARVEST"
        calm_pl, calm_cl, calm = T1.setup()
        cs = [pos(calm_pl, calm, "PUT"), pos(calm_pl, calm, "PUT", T1.at(D2, 10, 0), 1), pos(calm_cl, calm, "CALL"), pos(calm_cl, calm, "CALL", T1.at(D2, 10, 0), 1)]
        ok = ok and sorted((x["p"]["side"], x["p"]["cohort"]) for x in M.run_arm(cs, RATES, None, None, True)) == [("CALL", 2), ("PUT", 2)]       # each side holds its first to expiry
        two = cs + [pos(calm_pl, calm, "PUT", week="2026-09-10"), pos(calm_cl, calm, "CALL", week="2026-09-10")]
        ok = ok and len(M.run_arm(two, RATES, None, None, True)) == 4 and len(M.run_arm(two, RATES, None, None, False)) == 6                     # another expiry is another slot
        return ok, "one position a side at a time; strictly after the last one closed; sides and expiries apart; the reference arm whole"
    cell("C", c)

    def g():
        pl, cl, cyc = T1.setup()
        p1, p2 = pos(pl, cyc, "PUT"), pos(cl, cyc, "CALL", T1.at(D2, 10, 0), 1)
        for p in (p1, p2):
            p["symbol"] = "NIFTY"
        r1, r2 = dict(M.manage(p1, RATES), after=None), dict(M.manage(p2, RATES, "H50"), after=None)
        hist = {M.MV.campaign_id(p1): {D1: Dec(100), D2: Dec(110), D3: Dec(200), date(2026, 9, 4): Dec(999)},
                M.MV.campaign_id(p2): {D1: Dec(7), D2: Dec(50), D3: Dec(60)}}
        b = M.book_of([r1, r2], hist)
        last = r2["exit_ts"].date()
        want = {D1: Dec(100), D2: Dec(160), D3: Dec(200) + (Dec(60) if last == D3 else Dec(0))}
        ok = b["days"] == want and b["missing"] == 0
        s = M.summary([r1, r2], hist)
        ok = ok and s["n"] == 2 and s["rupees"] == r1["rupees"] + r2["rupees"] and s["peak"] == max(want.values()) and s["margin_days"] == sum(want.values()) and s["market_days"] == 3
        ok = ok and near(s["per_lakh_day"], float(s["rupees"] / (s["margin_days"] / Dec(100000)))) and s["mean"] == s["margin_days"] / 3 and s["wins"] == 2
        ok = ok and s["by_reason"]["PLANNED_EXIT"] + s["by_reason"]["HARVEST"] == 2 and s["worst_week"] == s["rupees"] and s["weeks"] == {p1["week"]: s["rupees"]}
        hole = M.book_of([r1], {M.MV.campaign_id(p1): {D1: Dec(100), D2: None, D3: Dec(200)}})
        ok = ok and hole["missing"] == 1 and hole["days"] == {D1: Dec(100), D3: Dec(200)} and M.book_of([r1], {})["days"] == {}
        ok = ok and M.band_of(0.05) == (None, 0.10) and M.band_of(0.10) == (0.10, 0.20) and M.band_of(0.2) == (0.20, 0.40) and M.band_of(3.0) == (0.40, None)
        store = {"rates": [[k[0], k[1], str(v)] for k, v in RATES.items()], "positions": [p1, dict(p2), dict(pos(pl, cyc, "PUT", method="WALL"), symbol="NIFTY")]}
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rates, positions, arms, sums = M.build("NIFTY", store, hist)
            M.report_index("NIFTY", arms, sums)
            pm = M.placement("NIFTY", store, rates)
            rows = M.ledger_rows("NIFTY", arms)
            good = M.checks("NIFTY", positions, rates, arms, sums)
        text = out.getvalue()
        ok = ok and len(positions) == 2 and set(arms) == {n for n, _, _, _ in M.ARMS} and len(arms["STACK"]) == 2 and not good            # 92 positions are required
        ok = ok and "THE ANSWER" in text and "1 entries that have both" in text and pm[("2 x stop, to expiry", "WALL")]["n"] == 1 and len(rows) == sum(len(v) for v in arms.values())
        ok = ok and "each position equals the recorded arm's own: YES (2 of 2)" in text and "never two positions of a side at once: YES" in text
        return ok, "margin by held day, the sums and the peak; a day with no figure is counted; the report runs from a stored file's shape"
    cell("G", g)
    return res


MUTANTS = [
    ("the day's move is a year's", '["iv"] * math.sqrt(1.0 / YEAR_DAYS)', '["iv"]', "M"),
    ("the move is taken toward safety", '    against = -1.0 if legs[0]["opt_type"] == "PE" else 1.0', '    against = 1.0 if legs[0]["opt_type"] == "PE" else -1.0', "M"),
    ("R is risk over reward", 'R=(float(out["left"]) / loss) if loss > 0 else None', 'R=(loss / float(out["left"])) if loss > 0 else None', "M"),
    ("near is within a whole day's move", "NEAR_MOVES, ADVERSE_MOVES = 0.5, 0.5", "NEAR_MOVES, ADVERSE_MOVES = 1.0, 0.5", "M"),
    ("any move against counts", "NEAR_MOVES, ADVERSE_MOVES = 0.5, 0.5", "NEAR_MOVES, ADVERSE_MOVES = 0.5, 0.0", "M"),
    ("a check is made on expiry day", "        if t <= entry or t.date() >= xd or t.date() in done or not (CHECK_FROM <= t.time() <= CHECK_TO):", "        if t <= entry or t.date() in done or not (CHECK_FROM <= t.time() <= CHECK_TO):", "M"),
    ("every checkpoint in the window is a check", "        if t <= entry or t.date() >= xd or t.date() in done or not (CHECK_FROM <= t.time() <= CHECK_TO):", "        if t <= entry or t.date() >= xd or not (CHECK_FROM <= t.time() <= CHECK_TO):", "M"),
    ("the check looks before its window", "CHECK_FROM, CHECK_TO = time(15, 10), time(15, 20)", "CHECK_FROM, CHECK_TO = time(15, 0), time(15, 20)", "M"),
    ("the check looks past its window", "CHECK_FROM, CHECK_TO = time(15, 10), time(15, 20)", "CHECK_FROM, CHECK_TO = time(15, 10), time(15, 40)", "M"),
    ("the day's first point is the check's own", "            first.setdefault(t.date(), c[\"run\"][\"spot\"])", "            first[t.date()] = c[\"run\"][\"spot\"]", "M"),
    ("a position that cannot be priced is always carried", '        lost = chk["left"] >= credit', "        lost = False", "M"),
    ("check 1 takes R at the line as a fail", '    c1, c2 = chk["R"] < CARRY_MIN, bool(chk["near"] and chk["adverse"])', '    c1, c2 = chk["R"] <= CARRY_MIN, bool(chk["near"] and chk["adverse"])', "M"),
    ("check 2 needs only nearness", '    c1, c2 = chk["R"] < CARRY_MIN, bool(chk["near"] and chk["adverse"])', '    c1, c2 = chk["R"] < CARRY_MIN, bool(chk["near"])', "M"),
    ("both checks means both must fail", '    return {"C1": c1, "C2": c2, "C": c1 or c2}', '    return {"C1": c1, "C2": c2, "C": c1 and c2}', "M"),
    ("the stop is at three times the credit", 'RISK_AT = D("2")', 'RISK_AT = D("3")', "A"),
    ("the planned close is 14:30", '    return entry, at(entry.date(), R.ENTRY_UNTIL), at(xd, S2.EXITS["S2a"]), at(xd, R.LAST_EXIT), xd, at(xd, STOP_AT)', '    return entry, at(entry.date(), R.ENTRY_UNTIL), at(xd, S2.EXITS["S0"]), at(xd, R.LAST_EXIT), xd, at(xd, STOP_AT)', "A"),
    ("the harvest levels are swapped", 'HARVEST = {"H50": D("0.50"), "H75": D("0.25")}', 'HARVEST = {"H50": D("0.25"), "H75": D("0.50")}', "A"),
    ("the carry line is zero", "CARRY_MIN = 0.20", "CARRY_MIN = 0.0", "A"),
    ("every checkpoint calls a close", '        cyc = [dict(c, exit_signal=c["cycle_ts"] in flagged) for c in cyc]', "        cyc = [dict(c, exit_signal=True) for c in cyc]", "A"),
    ("a failed check closes nothing", '        policy["signal_exit"] = True', '        policy["signal_exit"] = False', "A"),
    ("every arm uses both checks", '        flagged = {c["ts"] for c in checks if c["stop_carry"][carry]}', '        flagged = {c["ts"] for c in checks if c["stop_carry"]["C"]}', "A"),
    ("the check's value is the final result", 'res["checks"] = [dict(c, value=K.campaign_rupees(legs, res["entry_quotes"], c["q"], lot, rates, p["exchange"], R.SLIP))', 'res["checks"] = [dict(c, value=res["rupees"])', "A"),
    ("two positions of a side are held together", '        if busy is None or busy < r["entry_ts"]:', "        if True:", "C"),
    ("a position is reopened at the checkpoint that closed the last", '        if busy is None or busy < r["entry_ts"]:', '        if busy is None or busy <= r["entry_ts"]:', "C"),
    ("the two sides share a slot", '        groups.setdefault((r["p"]["week"], r["p"]["side"]), []).append(r)', '        groups.setdefault((r["p"]["week"],), []).append(r)', "C"),
    ("the expiries share a slot", '        groups.setdefault((r["p"]["week"], r["p"]["side"]), []).append(r)', '        groups.setdefault((r["p"]["side"],), []).append(r)', "C"),
    ("the reference arm is held one at a time", "    if not one:\n        return [dict(r, after=None)", "    if False:\n        return [dict(r, after=None)", "C"),
    ("what came before is the first position's end", '            taken.append(dict(r, after=taken[-1]["exit_reason"] if taken else None))', '            taken.append(dict(r, after=taken[0]["exit_reason"] if taken else None))', "C"),
    ("the exit day ties up no margin", '            if r["entry_ts"].date() <= d <= r["exit_ts"].date():', '            if r["entry_ts"].date() <= d < r["exit_ts"].date():', "G"),
    ("days before the entry tie up margin", '            if r["entry_ts"].date() <= d <= r["exit_ts"].date():', '            if d <= r["exit_ts"].date():', "G"),
    ("a day with no margin figure is passed over", "                    missing += 1", "                    pass", "G"),
    ("the peak is the mean", '            "peak": max(b["days"].values()) if b["days"] else None,', '            "peak": (md / len(b["days"])) if b["days"] else None,', "G"),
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
        mod.__file__ = str(REPO / "run_mp1.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"MP1 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
