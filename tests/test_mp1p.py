#!/usr/bin/env python3
"""MP-1P: the next sale made on a pull-back, and no second sale of a stopped side, on a synthetic week. No network.

Rule 0 -- what each cell would catch:
  S  the index series: a point with no index kept, expiries mixed, the order lost
  D  the pull-back: measured from the wrong extreme for a side, not in day's moves, over a window that starts or ends
     in the wrong place; a sale that cannot be judged given a figure
  C  the chain: two positions of a side together; the pull-back rule applied to the first sale or to the sale after a
     stop, or at the wrong line; a declined sale tying up the side; the next day judged against the wrong sale;
     a stopped side sold again, or a harvested side ended; the sides or the expiries sharing a slot
  R  the report: the reference arm not held to MP-1's; a check that passes anything; the sales not made left out
"""
from __future__ import annotations

import contextlib
import io
import sys
import types
from datetime import time
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_mp1 as TM  # noqa: E402
import run_mp1p as S  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402

SRC = (REPO / "run_mp1p.py").read_text(encoding="utf-8")
TC = T1.TC
D1, D2, D3 = T1.D1, T1.D2, T1.D3
RATES = dict(TC.RATES)
E1, E2, E3 = T1.at(D1, 10, 0), T1.at(D2, 10, 0), T1.at(D3, 10, 0)


def stays(pts):
    """The calm path with `pts` added from 11:00 on the first day to the end of the week."""
    return lambda ts: TC.base_spot(ts) + (pts if ts >= T1.at(D1, 11, 0) else 0.0)


def spike(pts):
    """The calm path with `pts` added from 11:00 to 12:00 on the first day only."""
    return lambda ts: TC.base_spot(ts) + (pts if ts.date() == D1 and time(11, 0) <= ts.time() <= time(12, 0) else 0.0)


def four(world):
    pl, cl, cyc = T1.setup(world)
    return [TM.pos(pl, cyc, "PUT"), TM.pos(pl, cyc, "PUT", E2, 1), TM.pos(cl, cyc, "CALL"), TM.pos(cl, cyc, "CALL", E2, 1)], cyc


def own_depth(M, p, world_cycles, since, entry):
    """The pull-back worked out here, apart from the code under test: the world's own index points, an own volatility."""
    legs = M.M.R.legs_of(p)
    run = next(c["run"] for c in ST.cycles_from(legs, p["path"]) if c["cycle_ts"] == entry)
    move = TM.own_check(legs, run, entry, run["spot"])["move"]
    spot = float(run["spot"])
    pts = [float(c["run"]["spot"]) for c in world_cycles if c["run"] is not None and since <= c["cycle_ts"] <= entry]
    back = (max(pts) - spot) if p["side"] == "PUT" else (spot - min(pts))
    return back / spot / move


def fake(tag, entry, exit_, reason, status="CLOSED", side="PUT", week="W"):
    return {"tag": tag, "status": status, "entry_ts": entry, "exit_ts": exit_, "exit_reason": reason, "rupees": Dec(1), "p": {"week": week, "side": side}}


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

    def s():
        ps, cyc = four(None)
        other = [dict(p, week="2026-09-10") for p in ps[:1]]
        ser = M.series_of(ps + other)
        wk = ps[0]["week"]
        want = [(c["cycle_ts"], float(c["run"]["spot"])) for c in cyc if c["cycle_ts"] >= E1 and c["run"] is not None]
        ok = set(ser) == {wk, "2026-09-10"} and len(ser[wk]) == len(want) and all(a[0] == b[0] and TM.near(a[1], b[1]) for a, b in zip(ser[wk], want))
        ok = ok and [t for t, _ in ser[wk]] == sorted(t for t, _ in ser[wk]) and ser[wk][0][0] == E1
        ok = ok and len(ser["2026-09-10"]) == len(ser[wk])                         # the second expiry holds its own points only
        late = M.series_of(ps[1:2])[wk]                                             # one position entered on the second day: nothing earlier
        ok = ok and late[0][0] == E2
        holed = dict(ps[0], path=[(row[:1] + [False] + row[2:]) if row[0] == ps[0]["path"][5][0] else row for row in ps[0]["path"]])
        ok = ok and len(M.series_of([holed])[wk]) == len(M.series_of(ps[:1])[wk]) - 1   # a checkpoint with no run gives no index point
        ok = ok and M.series_of([]) == {}
        return ok, "every stored index point of an expiry, in time order; expiries apart; a blank checkpoint gives none"
    cell("S", s)

    def d():
        ok = True
        seen = []
        for world, side_i in ((TM.rise(D1, time(11, 0), 150), 1), (stays(150.0), 1), (T1.fall(D1, time(11, 0), time(15, 40), 150), 3),
                              (stays(-150.0), 3), (spike(300.0), 1), (TM.rise(D2, time(11, 0), 200), 1), (None, 1), (None, 3)):
            ps, cyc = four(world)
            ser = M.series_of(ps)[ps[0]["week"]]
            p = ps[side_i]
            r = M.M.manage(p, RATES, "H50")
            ok = ok and r["entry_ts"] == E2
            for since in (E1, T1.at(D1, 13, 0), E2):
                got, want = M.depth_of(r, since, ser), own_depth(M, p, cyc, since, E2)
                ok = ok and got is not None and TM.near(got, want, 1e-9) and got >= 0
                seen.append((p["side"], since, got))
        ps, cyc = four(TM.rise(D1, time(11, 0), 150))                               # a put after a rise that was given back: a real pull-back
        ser = M.series_of(ps)[ps[0]["week"]]
        rp, rc = M.M.manage(ps[1], RATES, "H50"), M.M.manage(ps[3], RATES, "H50")
        ok = ok and M.depth_of(rp, E1, ser) > 0.5 > M.depth_of(rc, E1, ser) >= 0    # the call side saw no fall
        ps, cyc = four(stays(150.0))                                                # the rise held: the put is sold at the top
        ser = M.series_of(ps)[ps[0]["week"]]
        ok = ok and M.depth_of(M.M.manage(ps[1], RATES, "H50"), E1, ser) < 0.25
        ps, cyc = four(spike(300.0))                                                # the high lies before the window's start
        ser = M.series_of(ps)[ps[0]["week"]]
        rp = M.M.manage(ps[1], RATES, "H50")
        ok = ok and M.depth_of(rp, E1, ser) > 1.0 and M.depth_of(rp, T1.at(D1, 13, 0), ser) < 0.25
        ps, cyc = four(TM.rise(D2, time(11, 0), 200))                               # a rise after the entry is not yet known
        ser = M.series_of(ps)[ps[0]["week"]]
        ok = ok and M.depth_of(M.M.manage(ps[1], RATES, "H50"), E1, ser) < 0.25
        ps, cyc = four(None)
        ser = M.series_of(ps)[ps[0]["week"]]
        r = M.M.manage(ps[1], RATES, "H50")
        ok = ok and M.depth_of(dict(r, entry_ts=T1.at(D2, 10, 2)), E1, ser) is None  # no such checkpoint
        blank = dict(ps[1], path=[(row[:1] + [False] + row[2:]) if i == 0 else row for i, row in enumerate(ps[1]["path"])])
        ok = ok and M.depth_of(dict(r, p=blank), E1, ser) is None                   # the entry checkpoint holds no run
        ok = ok and M.depth_of(r, E1, []) is not None and TM.near(M.depth_of(r, E1, []), 0.0)   # no series: the entry is its own extreme
        ok = ok and M.PULLBACK == 0.5
        return ok, "the pull-back equals an own working for puts and calls; in day's moves; over the window from the last sale to the entry"
    cell("D", d)

    def c():
        calls = []

        def depth(table):
            def fn(r, since, series):
                calls.append((r["tag"], since))
                return table.get(r["tag"])
            return fn

        def run(lst, pb, ns, table=None):
            calls.clear()
            h, n = M.chain(lst, [], pb, ns, depth=depth(table or {}))
            return [x["tag"] for x in h], [x["tag"] for x in n], [x["after"] for x in h], list(calls)

        a_h, a_s = fake("a", E1, T1.at(D1, 12, 0), "HARVEST"), fake("a", E1, T1.at(D1, 12, 0), "RISK_EXIT")
        b_h, b_s, b_p = fake("b", E2, T1.at(D2, 12, 0), "HARVEST"), fake("b", E2, T1.at(D2, 12, 0), "RISK_EXIT"), fake("b", E2, T1.at(D3, 13, 30), "PLANNED_EXIT")
        c_p = fake("c", E3, T1.at(D3, 13, 30), "PLANNED_EXIT")
        ok = True
        for lst in ([a_h, b_s, c_p], [c_p, a_s, b_h], [a_h, b_p, c_p], [fake("a", E1, E2, "HARVEST"), b_p], [fake("x", None, None, None, "NO_ENTRY"), b_p, c_p], []):
            mine = M.chain(lst, [], False, False, depth=depth({}))                  # no rule: MP-1's own chain
            ok = ok and [(x["entry_ts"], x["after"]) for x in mine[0]] == [(x["entry_ts"], x["after"]) for x in M.M.chain(lst)] and mine[1] == []
        ok = ok and run([a_h, b_s, c_p], False, False)[2] == [None, "HARVEST", "RISK_EXIT"]
        # the pull-back rule
        ok = ok and run([a_h, b_p], True, False, {"b": 0.49})[:2] == (["a"], ["b"])
        ok = ok and run([a_h, b_p], True, False, {"b": 0.5})[:2] == (["a", "b"], [])
        ok = ok and run([a_h, b_p], True, False, {})[:2] == (["a"], ["b"])                                   # cannot be judged: not made
        ok = ok and run([a_h, b_p], False, False, {"b": 0.0})[:2] == (["a", "b"], [])                        # the rule is off
        h, n, after, seen = run([a_h, b_p, c_p], True, False, {"b": 0.2, "c": 0.7})                           # declined on the second day, made on the third
        ok = ok and (h, n, after) == (["a", "c"], ["b"], [None, "HARVEST"]) and seen == [("b", E1), ("c", E1)]
        h, n, after, seen = run([a_h, b_h, c_p], True, False, {"b": 0.9, "c": 0.9})                           # each judged against the last one held
        ok = ok and h == ["a", "b", "c"] and seen == [("b", E1), ("c", E2)]
        ok = ok and run([a_s, b_p], True, False, {"b": 0.0})[:2] == (["a", "b"], [])                         # after a stop the pull-back rule says nothing
        ok = ok and run([b_p], True, False, {"b": 0.0})[:2] == (["b"], []) and calls == []                    # nor of the first sale
        # no second sale of a stopped side
        ok = ok and run([a_s, b_p, c_p], False, True, {"b": 0.9, "c": 0.9})[:2] == (["a"], ["b"])
        ok = ok and run([a_h, b_p], False, True, {"b": 0.0})[:2] == (["a", "b"], [])                         # a harvest ends nothing
        ok = ok and run([a_h, b_s, c_p], False, True, {})[:2] == (["a", "b"], ["c"])
        ok = ok and run([a_s, b_p, c_p], False, False, {})[:2] == (["a", "b"], [])                           # the rule is off
        # both
        ok = ok and run([a_h, b_s, c_p], True, True, {"b": 0.6})[:2] == (["a", "b"], ["c"])
        ok = ok and run([a_h, b_p, c_p], True, True, {"b": 0.1, "c": 0.1})[:2] == (["a"], ["b", "c"])
        # one at a time
        ok = ok and run([fake("a", E1, E2, "HARVEST"), b_p], True, False, {"b": 0.9})[:2] == (["a"], [])     # closed AT the next entry: neither held nor declined
        ok = ok and run([fake("a", E1, T1.at(D2, 9, 55), "HARVEST"), b_p], True, False, {"b": 0.9})[0] == ["a", "b"]
        ok = ok and run([fake("a", E1, T1.at(D3, 13, 30), "PLANNED_EXIT"), b_p, c_p], True, True, {})[:2] == (["a"], [])
        ok = ok and run([fake("x", E1, None, None, "OPEN"), b_p], True, True, {})[0] == ["b"]
        # whole arms on stored positions
        ps, _ = four(TM.rise(D1, time(11, 0), 150))                                 # puts harvested and given back; calls stopped
        res = [M.M.manage(p, RATES, "H50") for p in ps]
        ser = M.series_of(ps)
        tags = lambda held: sorted((x["p"]["side"], x["p"]["cohort"], x["after"]) for x in held)  # noqa: E731
        ref, none = M.run_arm(res, ser, False, False)
        ok = ok and tags(ref) == tags(M.M.run_arm(ps, RATES, "H50", None, True)) and none == []
        ok = ok and tags(ref) == [("CALL", 1, "RISK_EXIT"), ("CALL", 2, None), ("PUT", 1, "HARVEST"), ("PUT", 2, None)]
        ok = ok and tags(M.run_arm(res, ser, True, False)[0]) == tags(ref)          # the put had pulled back: sold again
        ns, missed = M.run_arm(res, ser, False, True)
        ok = ok and tags(ns) == [("CALL", 2, None), ("PUT", 1, "HARVEST"), ("PUT", 2, None)] and [(x["p"]["side"], x["after"]) for x in missed] == [("CALL", "RISK_EXIT")]
        ps2, _ = four(stays(150.0))                                                 # the rise held: no pull-back for the put
        res2 = [M.M.manage(p, RATES, "H50") for p in ps2]
        pb, missed = M.run_arm(res2, M.series_of(ps2), True, False)
        ok = ok and tags(pb) == [("CALL", 1, "RISK_EXIT"), ("CALL", 2, None), ("PUT", 2, None)] and [(x["p"]["side"], x["after"]) for x in missed] == [("PUT", "HARVEST")]
        both, missed = M.run_arm(res2, M.series_of(ps2), True, True)
        ok = ok and tags(both) == [("CALL", 2, None), ("PUT", 2, None)] and len(missed) == 2
        two = ps2 + [dict(p, week="2026-09-10") for p in ps2]
        r2 = [M.M.manage(p, RATES, "H50") for p in two]
        ok = ok and len(M.run_arm(r2, M.series_of(two), False, False)[0]) == 8 and len(M.run_arm(r2, M.series_of(two), True, True)[0]) == 4   # another expiry is another slot
        ok = ok and M.ARMS == (("ONE-H50", False, False), ("PB", True, False), ("NS", False, True), ("PB-NS", True, True)) and M.HARVEST == "H50"
        return ok, "the reference is MP-1's chain; a sale after a harvest waits for the pull-back; a stopped side is not sold again; slots apart"
    cell("C", c)

    def r():
        def built(world, hole=False):
            ps, _ = four(world)
            for p in ps:
                p["symbol"] = "NIFTY"
            hist = {M.M.MV.campaign_id(p): {D1: Dec(100), D2: (None if hole else Dec(110)), D3: Dec(200)} for p in ps}
            store = {"rates": [[k[0], k[1], str(v)] for k, v in RATES.items()], "positions": ps + [dict(ps[0], method="WALL")]}
            return store, hist

        def said(arms, positions, rates, sums):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                good = M.checks("NIFTY", positions, rates, arms, sums)
            return good, out.getvalue()

        store, hist = built(TM.rise(D1, time(11, 0), 150))
        with contextlib.redirect_stdout(io.StringIO()) as out:
            rates, positions, arms, sums, missed = M.build("NIFTY", store, hist)
            M.report_index("NIFTY", arms, sums, missed)
            rows = M.ledger_rows("NIFTY", arms, missed)
        text = out.getvalue()
        ok = len(positions) == 4 and set(arms) == {n for n, _, _ in M.ARMS} and all(h in text for h in ("1. THE ANSWER", "3. BY EXPIRY WEEK", "5. WHERE THE INDEX STOOD", "6. THE SALES EACH RULE DID NOT MAKE"))
        ok = ok and len(rows) == sum(len(arms[n]) + len(missed[n]) for n in arms) and sum(1 for x in rows if x["made"] == "no") == sum(len(v) for v in missed.values()) == 2
        ok = ok and all(x["pullback_day_moves"] == "" for x in rows if x["after"] == "") and any(x["pullback_day_moves"] for x in rows)
        ok = ok and sums["NS"]["n"] == 3 and sums["ONE-H50"]["rupees"] == sum(x["rupees"] for x in arms["ONE-H50"])
        again = M.sold_again(arms["ONE-H50"])
        ok = ok and sum(len(v) for v in again.values()) == 1 and len(again[(0.5, 1.0)]) == 1 and again[(0.5, 1.0)][0]["p"]["side"] == "PUT"
        ok = ok and len(M.sold_again([dict(arms["ONE-H50"][0], after="HARVEST", depth=None)])[None]) == 1
        ok = ok and [M.band_of(x) for x in (0.0, 0.249, 0.25, 0.3, 0.5, 0.99, 1.0, 7.0)] == [(None, 0.25), (None, 0.25), (0.25, 0.5), (0.25, 0.5), (0.5, 1.0), (0.5, 1.0), (1.0, None), (1.0, None)]
        good, t = said(arms, positions, rates, sums)
        ok = ok and not good and all(x in t for x in ("position for position: YES", "its totals equal the record: NO", "never two positions of a side at once: YES",
                                                      "no sale follows a stop under NS: YES", "every sale after a harvest under PB stood at the line: YES", "92 positions: NO",
                                                      "every held day has a margin figure: YES"))
        ok = ok and "no sale follows a stop under NS: NO" in said(dict(arms, NS=arms["ONE-H50"]), positions, rates, sums)[1]
        low = [dict(x, depth=0.1) if x["after"] == "HARVEST" else x for x in arms["ONE-H50"]]
        ok = ok and "stood at the line: NO" in said(dict(arms, PB=low), positions, rates, sums)[1]
        ok = ok and "stood at the line: NO" in said(dict(arms, PB=[dict(x, depth=None) if x["after"] == "HARVEST" else x for x in arms["ONE-H50"]]), positions, rates, sums)[1]
        ok = ok and "position for position: NO" in said(dict(arms, **{"ONE-H50": arms["ONE-H50"][:-1]}), positions, rates, sums)[1]
        ok = ok and "never two positions of a side at once: NO" in said(dict(arms, NS=arms["NS"] + arms["NS"][:1]), positions, rates, sums)[1]
        store2, hist2 = built(TM.rise(D1, time(11, 0), 150), hole=True)
        with contextlib.redirect_stdout(io.StringIO()):
            rates2, positions2, arms2, sums2, _ = M.build("NIFTY", store2, hist2)
        ok = ok and "every held day has a margin figure: NO" in said(arms2, positions2, rates2, sums2)[1]
        ok = ok and M.RECORDED == {"NIFTY": {"n": 72, "PUT": -9617, "CALL": 2265}, "SENSEX": {"n": 70, "PUT": -14142, "CALL": -14262}}
        ok = ok and M.BANDS == ((None, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, None))
        return ok, "the report runs from a stored file's shape; each check says NO when its rule is broken; the sales not made are in the ledger"
    cell("R", r)
    return res


MUTANTS = [
    ("the expiries share one index series", '        pts = out.setdefault(p["week"], {})', '        pts = out.setdefault("all", {})', "S"),
    ("the series is in stored order, not time order", "    return {wk: sorted(pts.items()) for wk, pts in out.items()}", "    return {wk: list(reversed(sorted(pts.items()))) for wk, pts in out.items()}", "S"),
    ("a blank checkpoint is given the last index point", '            if c.get("run") is not None and c["run"].get("spot") is not None:\n                pts[c["cycle_ts"]] = float(c["run"]["spot"])',
     '            if c.get("run") is not None and c["run"].get("spot") is not None:\n                pts[c["cycle_ts"]] = float(c["run"]["spot"])\n            elif pts:\n                pts[c["cycle_ts"]] = list(pts.values())[-1]', "S"),
    ("calls are measured from the high", '    back = (max(pts) - spot) if p["side"] == "PUT" else (spot - min(pts))', "    back = (max(pts) - spot)", "D"),
    ("puts are measured from the low", '    back = (max(pts) - spot) if p["side"] == "PUT" else (spot - min(pts))', "    back = (spot - min(pts))", "D"),
    ("the pull-back is a share of the index, not in day's moves", '    return back / spot / rr["move"]', "    return back / spot", "D"),
    ("the pull-back is in index points over the day's move", '    return back / spot / rr["move"]', '    return back / rr["move"]', "D"),
    ("the window ignores where it starts", '    pts = [v for t, v in series if since <= t <= r["entry_ts"]] + [spot]', '    pts = [v for t, v in series if t <= r["entry_ts"]] + [spot]', "D"),
    ("the window runs past the entry", '    pts = [v for t, v in series if since <= t <= r["entry_ts"]] + [spot]', "    pts = [v for t, v in series if since <= t] + [spot]", "D"),
    ("a sale with no entry checkpoint is judged as no pull-back", "    if rr is None or not rr[\"move\"]:\n        return None", "    if rr is None or not rr[\"move\"]:\n        return 0.0", "D"),
    ("the line is a quarter of a day's move", "PULLBACK = 0.5 ", "PULLBACK = 0.25 ", "C"),
    ("a pull-back at the line is declined", "(d is None or d < PULLBACK)", "(d is None or d <= PULLBACK)", "C"),
    ("a sale that cannot be judged is made", "(d is None or d < PULLBACK)", "(d is not None and d < PULLBACK)", "C"),
    ("the pull-back rule also governs the sale after a stop", '        if prev is not None and pullback and prev["exit_reason"] == "HARVEST" and (d is None or d < PULLBACK):', "        if prev is not None and pullback and (d is None or d < PULLBACK):", "C"),
    ("the pull-back rule is always on", '        if prev is not None and pullback and prev["exit_reason"] == "HARVEST" and (d is None or d < PULLBACK):', '        if prev is not None and prev["exit_reason"] == "HARVEST" and (d is None or d < PULLBACK):', "C"),
    ("a declined sale ties up the side", '            not_made.append(dict(r, after="HARVEST", depth=d))\n            continue', '            not_made.append(dict(r, after="HARVEST", depth=d))\n            busy = r["exit_ts"]\n            continue', "C"),
    ("the window starts at the last sale's close", '        d = None if prev is None else depth(r, prev["entry_ts"], series)', '        d = None if prev is None else depth(r, prev["exit_ts"], series)', "C"),
    ("the window starts at the first sale of the week", '        d = None if prev is None else depth(r, prev["entry_ts"], series)', '        d = None if prev is None else depth(r, held[0]["entry_ts"], series)', "C"),
    ("a stopped side is sold again under NS", '        if prev is not None and no_second and prev["exit_reason"] == "RISK_EXIT":', '        if prev is not None and no_second and prev["exit_reason"] == "NEVER":', "C"),
    ("the no-second-sale rule is always on", '        if prev is not None and no_second and prev["exit_reason"] == "RISK_EXIT":', '        if prev is not None and prev["exit_reason"] == "RISK_EXIT":', "C"),
    ("a harvested side is ended too", '        if prev is not None and no_second and prev["exit_reason"] == "RISK_EXIT":', '        if prev is not None and no_second and prev["exit_reason"] in ("RISK_EXIT", "HARVEST"):', "C"),
    ("every later day is listed as not made after a stop", '            not_made.append(dict(r, after="RISK_EXIT", depth=d))\n            break', '            not_made.append(dict(r, after="RISK_EXIT", depth=d))\n            continue', "C"),
    ("two positions of a side are held together", '        if busy is not None and not busy < r["entry_ts"]:', "        if False:", "C"),
    ("a position is reopened at the checkpoint that closed the last", '        if busy is not None and not busy < r["entry_ts"]:', '        if busy is not None and not busy <= r["entry_ts"]:', "C"),
    ("what came before is the first position's end", '        held.append(dict(r, after=prev["exit_reason"] if prev else None, depth=d))', '        held.append(dict(r, after=held[0]["exit_reason"] if prev else None, depth=d))', "C"),
    ("the two sides share a slot", '        groups.setdefault((r["p"]["week"], r["p"]["side"]), []).append(r)', '        groups.setdefault((r["p"]["week"],), []).append(r)', "C"),
    ("the expiries share a slot", '        groups.setdefault((r["p"]["week"], r["p"]["side"]), []).append(r)', '        groups.setdefault((r["p"]["side"],), []).append(r)', "C"),
    ("the two rules are crossed between the arms", '("PB", True, False), ("NS", False, True)', '("PB", False, True), ("NS", True, False)', "C"),
    ("the harvest is at three quarters", 'HARVEST = "H50"', 'HARVEST = "H75"', "C"),
    ("the reference arm is not held to MP-1's", '    same = sorted(map(key, ref)) == sorted(map(key, arms["ONE-H50"]))', "    same = True", "R"),
    ("the record is not checked", '    rec = bool(want) and all(sides[s] == want[s] for s in ("PUT", "CALL")) and len(arms["ONE-H50"]) == want["n"]', "    rec = True", "R"),
    ("the NS check passes anything", '    rule_ns = all(r["after"] != "RISK_EXIT" for name, _, ns in ARMS if ns for r in arms[name])', "    rule_ns = True", "R"),
    ("the PB check passes anything", '    rule_pb = all(r["depth"] is not None and r["depth"] >= PULLBACK for name, pb, _ in ARMS if pb for r in arms[name] if r["after"] == "HARVEST")', "    rule_pb = True", "R"),
    ("the PB check passes a sale that could not be judged", 'all(r["depth"] is not None and r["depth"] >= PULLBACK for', 'all(r["depth"] is None or r["depth"] >= PULLBACK for', "R"),
    ("two positions of a side at once goes unseen", "            alone &= k not in last or last[k] < r[\"entry_ts\"]", "            alone &= True", "R"),
    ("a day with no margin figure goes unseen", '    priced = all(s["missing"] == 0 for s in sums.values())', "    priced = True", "R"),
    ("the ledger leaves out the sales not made", '        for made, group in (("yes", arms[name]), ("no", missed[name])):', '        for made, group in (("yes", arms[name]),):', "R"),
    ("the description takes every later sale, not those after a harvest", '        if r["after"] == "HARVEST":\n            out[None', '        if r["after"] is not None:\n            out[None', "R"),
    ("the extreme band reaches half a day's move", "BANDS = ((None, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, None))", "BANDS = ((None, 0.5), (0.5, 1.0), (1.0, None))", "R"),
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
        mod.__file__ = str(REPO / "run_mp1p.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"MP1P {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
