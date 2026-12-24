#!/usr/bin/env python3
"""MP-1PM: the next sale made at the moment of a pull-back, from the chain store, on synthetic weeks. No network.

Rule 0 -- what each cell would catch:
  K  the spread chosen at a checkpoint is not the stored positions' own rule (delta, width, side); a sale is allowed
     without a usable quote or a credit; the week's checkpoints or index points are out of order or filled in
  W  the watch: a pull-back measured from the wrong extreme, over the wrong window, or not in day's moves; a sale made
     outside 10:00 to 15:00, on expiry day, at or before the harvest's own checkpoint, or below the line; a checkpoint
     with no spread or no run treated as a sale
  C  the chain: the reference arm not MP-1's; after a harvest the stored next-day sale made instead of the pull-back
     sale, or the side sold with no pull-back; the pull-back sale not entered at its checkpoint or not managed as every
     position; the rule applied to the first sale or after a stop; a stopped side sold again under NS; two positions
     of a side together; a sale that cannot be closed kept
  M  the margin: a side counted twice on a day it held one position after another; a pull-back sale given no margin or
     another position's; a session with no figure unseen
  R  the report from files: the store not held to the stored paths and strikes; a check that passes anything; the
     sales not made left out; the run does not go end to end
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import sys
import tempfile
import types
from datetime import time
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_mp1 as TM  # noqa: E402
import run_chain_store as CS  # noqa: E402
import run_mp1pm as S  # noqa: E402
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402

SRC = (REPO / "run_mp1pm.py").read_text(encoding="utf-8")
TC = T1.TC
D1, D2, D3 = T1.D1, T1.D2, T1.D3
RATES = dict(TC.RATES)
E1, E2 = T1.at(D1, 10, 0), T1.at(D2, 10, 0)
SLIP = Dec("0.05")
ALL_D3 = tuple((D3, f"{h:02d}:{m:02d}") for h in range(9, 16) for m in range(0, 60, 5))


def path(*steps):
    """The calm path with a level added from each (day, time) on, until the next step."""
    def f(ts):
        add = 0.0
        for d, t, pts in steps:
            if (ts.date(), ts.time()) >= (d, t):
                add = pts
        return TC.base_spot(ts) + add
    return f


WORLDS = {
    "calm": {},
    "back": {"spot": path((D1, time(10, 30), 150), (D1, time(13, 0), 40))},                # a rise, given back the same day
    "mirror": {"spot": path((D1, time(10, 30), -150), (D1, time(13, 0), -40))},            # a fall, recovered the same day
    "small": {"spot": path((D1, time(10, 30), 150), (D1, time(13, 0), 90))},               # a third of a day's move given back: under the line
    "held": {"spot": path((D1, time(10, 30), 150))},                                       # a rise that held
    "late": {"spot": path((D1, time(10, 30), 150), (D1, time(15, 5), 40))},                # given back after 15:00
    "early": {"spot": path((D1, time(10, 30), 150), (D2, time(9, 15), 30), (D2, time(10, 0), 150))},   # given back before 10:00 only
    "last": {"spot": path((D1, time(10, 30), 150), (D3, time(9, 15), 30))},                # given back on expiry day only
    "ease": {"spot": path((D1, time(10, 30), 150), (D3, time(9, 15), 50))},                # eases on expiry day: a sale runs to the 13:30 close
    "twice": {"spot": path((D1, time(10, 30), 150), (D1, time(11, 30), 40), (D1, time(12, 30), 260), (D1, time(14, 0), 150))},
    "then_stop": {"spot": path((D1, time(10, 30), 150), (D1, time(13, 0), 40), (D1, time(14, 0), -160))},
    "gone": {"spot": TM.rise(D1, time(11, 0), 150)},                                       # given back overnight: seen at 10:00
    "blind": {"spot": path((D1, time(10, 30), 150), (D1, time(13, 0), 40)), "no_run": ALL_D3},   # no stored run on expiry day
    "hole": {"spot": path((D1, time(10, 30), 150), (D1, time(13, 0), 40)), "no_run": ((D1, "13:00"), (D1, "13:05"))},
}
_BUILT: dict = {}


def own_strikes(side, run):
    """The stored positions' rule, written out here: 0.30 delta, the long leg about 1 % of the index away."""
    F, T = TC.ft(run)
    if side == "PUT":
        k = L.select_by_delta(L.put_deltas(run["rows"], F, T, run["spot"]), 0.30)
        return H.pick_put_spread(sorted(s for s, typ in run["rows"] if typ == "PE"), run["spot"], k, Dec("0.01"), strict=False)
    return C.pick_call_spread(run["rows"], run["spot"], F, T, 0.30, Dec("0.01"))


def own_legs(side, pick):
    return H.spread_legs(TC.EXP, pick) if side == "PUT" else C.call_legs(TC.EXP, pick)


def built(name, drop=None):
    """(meta, data, stored positions, cycles) of one world, as the store file gives them back. Worked out once: it
    depends on the synthetic week and the library only, never on the code under test."""
    key = (name, json.dumps(sorted((str(k), [str(x) for x in v]) for k, v in (drop or {}).items())))
    if key not in _BUILT:
        w = WORLDS[name]
        data, _ = TC.world(spot=w.get("spot") or TC.base_spot, drop=drop, no_run=w.get("no_run", ()))
        for d in data:
            for c in data[d]:
                if c["run"] is not None:
                    c["run"]["spot"] = float(c["run"]["spot"])                  # the database gives a number
        rec = CS.pack("NIFTY", TC.EXP, list(TC.DAYS), TC.STOP, TC.LOT, {k: str(v) for k, v in RATES.items()}, data)
        rec = json.loads(json.dumps(rec))
        meta, data = CS.unpack(rec)
        cyc = [c for d in TC.DAYS for c in data[d]]
        ps = []
        for e, left in ((E1, 2), (E2, 1)):
            run = next(c for c in cyc if c["cycle_ts"] == e)["run"]
            for side in ("PUT", "CALL"):
                p = TM.pos(own_legs(side, own_strikes(side, run)), cyc, side, e, left)
                p["symbol"] = "NIFTY"
                ps.append(p)
        _BUILT[key] = (meta, data, ps, cyc, rec)
    return _BUILT[key]


def week_of(M, name, drop=None):
    meta, data, ps, cyc, _ = built(name, drop)
    return M.Week(meta, data), ps, cyc


def own_move(legs, run, t):
    return TM.own_check(legs, run, t, run["spot"])["move"]


def own_watch(cyc, side, since, after, line=0.5):
    """The first checkpoint a sale may be made at, by an own working: (time, strikes, pull-back) or None."""
    for c in cyc:
        t, run = c["cycle_ts"], c["run"]
        if t <= after or t.date() >= D3 or not (time(10, 0) <= t.time() <= time(15, 0)) or run is None:
            continue
        pick = own_strikes(side, run)
        if pick is None:
            continue
        legs = own_legs(side, pick)
        q = H.leg_quotes(legs, run)
        if q is None or H.open_credit(q) <= 0:
            continue
        spot = float(run["spot"])
        pts = [float(x["run"]["spot"]) for x in cyc if x["run"] is not None and since <= x["cycle_ts"] <= t]
        back = (max(pts) - spot) if side == "PUT" else (spot - min(pts))
        depth = back / spot / own_move(legs, run, t)
        if depth >= line:
            return t, (pick["short"], pick["long"]), depth
    return None


def own_result(side, pick, cyc, t):
    """A position sold at checkpoint t under the arm's management, by an own policy: (exit time, reason, rupees)."""
    legs = own_legs(side, pick)
    pol = {"entry_from": t, "entry_until": t, "harvest_at": Dec("0.50"), "risk_at": Dec("2"), "exit_at": T1.at(D3, 13, 30), "last_exit": T1.at(D3, 15, 25)}
    r = H.simulate(legs, [c for c in cyc if c["cycle_ts"] >= t], pol, SLIP)
    rupees = None if r["status"] != "CLOSED" else K.campaign_rupees(legs, r["entry_quotes"], r["exit_quotes"], TC.LOT, RATES, "NSE", SLIP)
    return r["status"], r["entry_ts"], r["exit_ts"], r["exit_reason"], rupees


def cohort_of(M, ps, side):
    return [M.M.manage(p, RATES, "H50") for p in ps if p["side"] == side]


def shape(held):
    return [(x["entry_ts"], x["exit_ts"], x["exit_reason"], x["after"], x["moment"], x["p"]["short"], x["p"]["long"]) for x in held]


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

    def k():
        ok = True
        for name in ("calm", "back", "mirror"):
            week, ps, cyc = week_of(M, name)
            for t in (E1, T1.at(D1, 13, 0), T1.at(D1, 15, 0), E2, T1.at(D2, 14, 55)):
                run = next(c for c in cyc if c["cycle_ts"] == t)["run"]
                for side in ("PUT", "CALL"):
                    want, got = own_strikes(side, run), M.strikes_at(side, run, TC.STOP)
                    ok = ok and got is not None and (got["short"], got["long"]) == (want["short"], want["long"])
                    sale = M.pick_at(side, run, TC.EXP, TC.STOP)
                    ok = ok and sale is not None and sale["pick"] == got and sale["legs"] == own_legs(side, want)
                    ok = ok and (want["short"] < run["spot"] < 21000 if side == "PUT" else want["short"] > run["spot"])
                    ok = ok and abs(abs(want["short"] - want["long"]) - Dec("200")) <= 50          # about 1 % of 20,000
        week, ps, cyc = week_of(M, "calm")
        run = next(c for c in cyc if c["cycle_ts"] == E1)["run"]
        for side, typ in (("PUT", "PE"), ("CALL", "CE")):
            pick = own_strikes(side, run)
            rows = {key: v for key, v in run["rows"].items()}                   # the long leg has no quote: the strikes stand, no sale
            rows[(pick["long"], typ)] = {"bid": None, "ask": None}
            got = M.strikes_at(side, dict(run, rows=rows), TC.STOP)
            ok = ok and (got["short"], got["long"]) == (pick["short"], pick["long"]) and M.pick_at(side, dict(run, rows=rows), TC.EXP, TC.STOP) is None
            rows = {key: v for key, v in run["rows"].items()}                   # the short has no quote: it has no delta, so the rule takes another strike
            rows[(pick["short"], typ)] = {"bid": None, "ask": None}
            got, want = M.strikes_at(side, dict(run, rows=rows), TC.STOP), own_strikes(side, dict(run, rows=rows))
            ok = ok and got["short"] != pick["short"] and (got["short"], got["long"]) == (want["short"], want["long"])
            rows = {key: v for key, v in run["rows"].items()}                   # the long costs more than the short pays: no sale
            rows[(pick["long"], typ)] = dict(rows[(pick["short"], typ)])
            got = M.strikes_at(side, dict(run, rows=rows), TC.STOP)
            ok = ok and got is not None and M.pick_at(side, dict(run, rows=rows), TC.EXP, TC.STOP) is None
            ok = ok and M.strikes_at(side, dict(run, rows={}), TC.STOP) is None and M.pick_at(side, dict(run, rows={}), TC.EXP, TC.STOP) is None
        # the week
        week, ps, cyc = week_of(M, "hole")
        runs = [c for c in cyc if c["run"] is not None]
        ok = ok and [x["cycle_ts"] for x in week.cycles] == [x["cycle_ts"] for x in cyc] == sorted(x["cycle_ts"] for x in cyc)
        ok = ok and week.series == [(c["cycle_ts"], float(c["run"]["spot"])) for c in runs] and len(week.series) == len(cyc) - 2
        ok = ok and (week.left(D1), week.left(D2), week.left(D3)) == (2, 1, 0) and week.at(E1)["cycle_ts"] == E1 and week.at(T1.at(D1, 10, 2)) is None
        ok = ok and week.pick("PUT", week.at(T1.at(D1, 13, 0))) is None                               # no run: no spread
        first = week.pick("PUT", week.at(E1))
        ok = ok and first is not None and week.pick("PUT", week.at(E1)) is first and week.pick("CALL", week.at(E1)) is not first
        ok = ok and week.pick("PUT", week.at(E2))["pick"] == own_strikes("PUT", next(c for c in cyc if c["cycle_ts"] == E2)["run"])
        ok = ok and M.move_stop(week, E1) == T1.at(D3, 15, 30) and week.symbol == "NIFTY" and week.lot == TC.LOT
        ok = ok and M.PULLBACK == 0.5 and (M.SELL_FROM, M.SELL_UNTIL) == (time(10, 0), time(15, 0)) and M.WIDTH == Dec("0.01") and M.HARVEST == "H50"
        return ok, "the spread at a checkpoint is the stored positions' own rule; a sale needs both quotes and a credit; the week is in order"
    cell("K", k)

    def w():
        ok, sold = True, 0
        h1 = T1.at(D1, 10, 30)
        cases = [("back", "PUT", E1, h1), ("back", "PUT", E1, T1.at(D1, 12, 55)), ("back", "PUT", E1, T1.at(D1, 13, 0)), ("back", "PUT", E1, T1.at(D1, 15, 0)),
                 ("back", "PUT", T1.at(D1, 13, 0), T1.at(D1, 13, 0)), ("back", "CALL", E1, h1), ("mirror", "CALL", E1, h1), ("mirror", "CALL", E1, T1.at(D1, 13, 0)),
                 ("mirror", "PUT", E1, h1), ("held", "PUT", E1, h1), ("late", "PUT", E1, h1), ("early", "PUT", E1, h1), ("last", "PUT", E1, h1),
                 ("twice", "PUT", E1, h1), ("twice", "PUT", T1.at(D1, 11, 30), T1.at(D1, 12, 30)), ("twice", "PUT", T1.at(D1, 12, 30), T1.at(D1, 12, 30)),
                 ("gone", "PUT", E1, T1.at(D1, 11, 0)), ("calm", "PUT", E1, T1.at(D2, 9, 15)), ("calm", "CALL", E1, E1), ("hole", "PUT", E1, h1), ("small", "PUT", E1, h1)]
        for name, side, since, after in cases:
            week, ps, cyc = week_of(M, name)
            c, choice, depth, seen = M.pullback_sale(week, side, since, after)
            want = own_watch(cyc, side, since, after)
            if want is None:
                ok = ok and c is None and choice is None and depth is None
            else:
                sold += 1
                ok = ok and c is not None and c["cycle_ts"] == want[0] and (choice["pick"]["short"], choice["pick"]["long"]) == want[1] and TM.near(depth, want[2], 1e-9)
                ok = ok and depth >= 0.5 and c["cycle_ts"] > after and time(10, 0) <= c["cycle_ts"].time() <= time(15, 0) and c["cycle_ts"].date() < D3
            end = want[0] if want else T1.at(D3, 0, 0)
            watched = [x for x in cyc if after < x["cycle_ts"] <= end and x["cycle_ts"].date() < D3 and time(10, 0) <= x["cycle_ts"].time() <= time(15, 0)]
            ok = ok and seen["watched"] == len(watched) and seen["no_run"] == sum(1 for x in watched if x["run"] is None) and seen["no_move"] == 0
        ok = ok and sold >= 9
        at = lambda name, side, since, after: (lambda r: None if r[0] is None else r[0]["cycle_ts"])(M.pullback_sale(week_of(M, name)[0], side, since, after))  # noqa: E731
        ok = ok and at("back", "PUT", E1, h1) == T1.at(D1, 13, 0) and at("back", "PUT", E1, T1.at(D1, 13, 0)) == T1.at(D1, 13, 5)   # strictly after
        ok = ok and at("back", "PUT", E1, T1.at(D1, 15, 0)) == E2 and at("late", "PUT", E1, h1) == E2                          # not at 15:05; not before 10:00
        ok = ok and at("mirror", "CALL", E1, h1) == T1.at(D1, 13, 0)
        ok = ok and at("small", "PUT", E1, h1) is None and 0.25 < own_watch(week_of(M, "small")[2], "PUT", E1, h1, 0.25)[2] < 0.5
        ok = ok and at("held", "PUT", E1, h1) is None and at("early", "PUT", E1, h1) is None and at("last", "PUT", E1, h1) is None
        ok = ok and at("held", "CALL", E1, h1) == T1.at(D1, 10, 35) and at("mirror", "PUT", E1, h1) == T1.at(D1, 10, 35)        # each side from its own extreme: a call from the low
        ok = ok and at("held", "CALL", T1.at(D1, 10, 30), h1) is None                                                           # the low lies before the window
        ok = ok and at("back", "PUT", T1.at(D1, 13, 0), T1.at(D1, 13, 0)) is None                                               # the high lies before the window
        ok = ok and at("hole", "PUT", E1, h1) == T1.at(D1, 13, 10)                                                              # no stored run: no sale there
        week, ps, cyc = week_of(M, "hole")
        ok = ok and M.pullback_sale(week, "PUT", E1, h1)[3] == {"watched": 32, "no_run": 2, "no_spread": 0, "no_move": 0}
        # pulled back, but the spread cannot be sold at that checkpoint: the next one
        week, ps, cyc = week_of(M, "back")
        pick = own_strikes("PUT", next(c for c in cyc if c["cycle_ts"] == T1.at(D1, 13, 0))["run"])
        week2 = M.Week(*CS.unpack(built("back")[4]))                                 # a copy of its own: the long leg's quote is blanked there
        week2.at(T1.at(D1, 13, 0))["run"]["rows"][(pick["long"], "PE")] = {"bid": None, "ask": None}
        c, choice, depth, seen = M.pullback_sale(week2, "PUT", E1, h1)
        ok = ok and c["cycle_ts"] == T1.at(D1, 13, 5) and seen["no_spread"] == 1 and seen["watched"] == 31
        # at the line exactly, and just above it
        week, ps, cyc = week_of(M, "back")
        c, choice, depth, seen = M.pullback_sale(week, "PUT", E1, h1)
        keep = M.PULLBACK
        try:
            M.PULLBACK = depth
            ok = ok and M.pullback_sale(week, "PUT", E1, h1)[0]["cycle_ts"] == T1.at(D1, 13, 0)
            M.PULLBACK = depth * (1 + 1e-12)
            ok = ok and M.pullback_sale(week, "PUT", E1, h1)[0]["cycle_ts"] > T1.at(D1, 13, 0)
        finally:
            M.PULLBACK = keep
        # the day's move cannot be formed: no sale there
        real = M.M.reward_to_risk
        try:
            M.M.reward_to_risk = lambda legs, run, t, stop, day_first=None: None if t == T1.at(D1, 13, 0) else real(legs, run, t, stop, day_first)
            c, choice, depth, seen = M.pullback_sale(week, "PUT", E1, h1)
            ok = ok and c["cycle_ts"] == T1.at(D1, 13, 5) and seen["no_move"] == 1
            clocks = []
            M.M.reward_to_risk = lambda legs, run, t, stop, day_first=None: clocks.append((t, stop)) or real(legs, run, t, stop, day_first)
            c, choice, depth, seen = M.pullback_sale(week, "PUT", E1, h1)
            ok = ok and clocks and all(stop == T1.at(D3, 15, 30) for _, stop in clocks) and clocks[-1][0] == T1.at(D1, 13, 0)
        finally:
            M.M.reward_to_risk = real
        return ok, "the first watched checkpoint at the line equals an own working, for puts and calls; 10:00 to 15:00, before expiry day, after the harvest"
    cell("W", w)

    def c():
        ok = True
        calls = []

        def spy(week, side, since, after):
            calls.append((side, since, after))
            return M.pullback_sale(week, side, since, after)

        def run(name, side, pb, ns, cohort=None, sale=None, drop=None):
            calls.clear()
            week, ps, cyc = week_of(M, name, drop)
            got = M.chain(cohort_of(M, ps, side) if cohort is None else cohort, week, side, RATES, pb, ns, sale=sale or spy)
            return got, list(calls), cyc, ps
        # the reference arm is MP-1's chain, in every world
        for name in WORLDS:
            for side in ("PUT", "CALL"):
                got, seen, cyc, ps = run(name, side, False, False)
                mine = M.M.chain(cohort_of(M, ps, side))
                ok = ok and [(x["entry_ts"], x["exit_ts"], x["after"], x["rupees"]) for x in got["held"]] == [(x["entry_ts"], x["exit_ts"], x["after"], x["rupees"]) for x in mine]
                ok = ok and not seen and got["not_made"] == [] and got["watches"] == [] and got["not_closable"] == 0 and not any(x["moment"] for x in got["held"])
        # a harvest, then the pull-back sale at its own checkpoint, in the strikes chosen there
        got, seen, cyc, ps = run("back", "PUT", True, False)
        t = T1.at(D1, 13, 0)
        pick = own_strikes("PUT", next(x for x in cyc if x["cycle_ts"] == t)["run"])
        st, en, ex, why, rupees = own_result("PUT", pick, cyc, t)
        h = got["held"]
        ok = ok and len(h) == 2 and not h[0]["moment"] and h[0]["after"] is None and h[0]["entry_ts"] == E1 and h[0]["exit_reason"] == "HARVEST"
        ok = ok and h[1]["moment"] and h[1]["after"] == "HARVEST" and (h[1]["entry_ts"], h[1]["exit_ts"], h[1]["exit_reason"]) == (t, ex, why) and st == "CLOSED" and en == t
        ok = ok and h[1]["rupees"] == rupees and (Dec(h[1]["p"]["short"]), Dec(h[1]["p"]["long"])) == (pick["short"], pick["long"]) and h[1]["depth"] >= 0.5
        ok = ok and h[1]["p"]["cohort"] == 2 and h[1]["p"]["lot"] == TC.LOT and h[1]["p"]["exchange"] == "NSE" and h[1]["p"]["week"] == TC.EXP and h[1]["p"]["side"] == "PUT"
        ok = ok and h[1]["harvest_ts"] == h[0]["exit_ts"] and h[1]["sessions"] == [D1, D2, D3] and h[0]["sessions"] == [D1]
        ok = ok and seen[0] == ("PUT", E1, T1.at(D1, 10, 30)) and seen[1] == ("PUT", t, ex) and len(seen) == 2
        ok = ok and [(x["p"]["cohort"], x["after"], x["moment"]) for x in got["not_made"]] == [(1, "HARVEST", False)]          # MP-1's next 10:00 sale, for the record
        ok = ok and [(x["harvest_ts"], x["sold_ts"]) for x in got["watches"]] == [(T1.at(D1, 10, 30), t), (ex, None)] and got["watches"][0]["watched"] == 30
        ok = ok and h[1]["p"]["margin_as"] == M.M.MV.campaign_id(ps[0]) and ps[0]["cohort"] == 2
        # the same at 10:00 the next day is the stored position of that day, to the rupee
        got, seen, cyc, ps = run("gone", "PUT", True, False)
        ref = run("gone", "PUT", False, False)[0]["held"]
        h = got["held"]
        ok = ok and len(h) == 2 and h[1]["moment"] and not ref[1]["moment"] and shape(h)[1][:4] == shape(ref)[1][:4] and h[1]["rupees"] == ref[1]["rupees"]
        ok = ok and (Dec(h[1]["p"]["short"]), Dec(h[1]["p"]["long"])) == (Dec(ref[1]["p"]["short"]), Dec(ref[1]["p"]["long"])) and h[1]["entry_ts"] == E2
        ok = ok and h[1]["p"]["margin_as"] == M.M.MV.campaign_id(ps[2]) and ps[2]["cohort"] == 1 and ps[2]["side"] == "PUT" and h[1]["p"]["cohort"] == 1
        only_first = [x for x in cohort_of(M, ps, "PUT") if x["p"]["cohort"] == 2]                   # no stored position that day: the latest before it
        got2 = run("gone", "PUT", True, False, cohort=only_first)[0]
        ok = ok and len(got2["held"]) == 2 and got2["held"][1]["p"]["margin_as"] == M.M.MV.campaign_id(ps[0]) and got2["not_made"] == []
        # no pull-back: the side stays empty, though MP-1 sold it at 10:00 the next day
        for name in ("held", "early", "last"):
            got, seen, cyc, ps = run(name, "PUT", True, False)
            ok = ok and len(got["held"]) == 1 and len(run(name, "PUT", False, False)[0]["held"]) == 2 and [x["sold_ts"] for x in got["watches"]] == [None]
            ok = ok and [(x["p"]["cohort"], x["after"]) for x in got["not_made"]] == [(1, "HARVEST")]
        # two pull-back sales in one day, each judged from the last sale held
        got, seen, cyc, ps = run("twice", "PUT", True, False)
        h = got["held"]
        ok = ok and [x["moment"] for x in h] == [False, True, True] and [x["entry_ts"] for x in h[1:]] == [T1.at(D1, 11, 30), T1.at(D1, 14, 0)]
        ok = ok and seen[:3] == [("PUT", E1, T1.at(D1, 10, 30)), ("PUT", T1.at(D1, 11, 30), h[1]["exit_ts"]), ("PUT", T1.at(D1, 14, 0), h[2]["exit_ts"])]
        ok = ok and all(a["exit_ts"] < b["entry_ts"] for a, b in zip(h, h[1:])) and len(got["watches"]) == 3 and len(got["not_made"]) == 2
        # after a stop: MP-1's next 10:00 sale, never a pull-back sale; under NS nothing
        got, seen, cyc, ps = run("back", "CALL", True, False)
        ok = ok and shape(got["held"]) == shape(run("back", "CALL", False, False)[0]["held"]) and [x["after"] for x in got["held"]] == [None, "RISK_EXIT"]
        ok = ok and all(a != T1.at(D1, 10, 30) for _, _, a in run("back", "CALL", True, False)[1])                              # no watch after the stop
        got, seen, cyc, ps = run("back", "CALL", False, True)
        ok = ok and len(got["held"]) == 1 and [(x["p"]["cohort"], x["after"]) for x in got["not_made"]] == [(1, "RISK_EXIT")] and not seen
        got, seen, cyc, ps = run("back", "CALL", True, True)
        ok = ok and len(got["held"]) == 1 and [(x["p"]["cohort"], x["after"]) for x in got["not_made"]] == [(1, "RISK_EXIT")]
        got, seen, cyc, ps = run("back", "PUT", False, True)                                                                   # a harvest ends nothing under NS
        ok = ok and shape(got["held"]) == shape(run("back", "PUT", False, False)[0]["held"]) and got["not_made"] == []
        # a pull-back sale that is stopped: the next stored 10:00 sale under PBM, nothing under PBM-NS
        got, seen, cyc, ps = run("then_stop", "PUT", True, False)
        h = got["held"]
        ok = ok and [(x["moment"], x["exit_reason"], x["after"]) for x in h] == [(False, "HARVEST", None), (True, "RISK_EXIT", "HARVEST"), (False, "HARVEST", "RISK_EXIT")] and h[2]["entry_ts"] == E2
        got, seen, cyc, ps = run("then_stop", "PUT", True, True)
        ok = ok and [(x["moment"], x["exit_reason"]) for x in got["held"]] == [(False, "HARVEST"), (True, "RISK_EXIT")]
        ok = ok and [(x["after"], x["p"]["cohort"]) for x in got["not_made"]] == [("HARVEST", 1), ("RISK_EXIT", 1)]
        # one at a time: the next stored sale must come strictly after the close
        week, ps, cyc = week_of(M, "back")
        co = cohort_of(M, ps, "CALL")
        tied = [dict(co[0], exit_ts=E2)] + co[1:]
        ok = ok and len(M.chain(tied, week, "CALL", RATES, False, False)["held"]) == 1 and len(M.chain(tied, week, "CALL", RATES, True, False)["held"]) == 1
        ok = ok and len(M.chain([dict(co[0], exit_ts=T1.at(D2, 9, 55))] + co[1:], week, "CALL", RATES, True, False)["held"]) == 2
        ok = ok and [x["entry_ts"] for x in M.chain([dict(co[0], status="NO_ENTRY")] + co[1:], week, "CALL", RATES, True, True)["held"]] == [E2]   # never opened: not held
        ok = ok and M.chain([], week, "CALL", RATES, True, True) == {"held": [], "not_made": [], "watches": [], "not_closable": 0}
        planned = [dict(co[0], exit_reason="PLANNED_EXIT", exit_ts=T1.at(D1, 12, 0))] + co[1:]
        calls.clear()
        ok = ok and len(M.chain(planned, week, "CALL", RATES, True, True, sale=spy)["held"]) == 2 and all(a != T1.at(D1, 12, 0) for _, _, a in calls)   # neither a harvest nor a stop: MP-1's next sale, no watch
        # the rule says nothing of the first sale of the week
        got, seen, cyc, ps = run("held", "CALL", True, True, cohort=[x for x in cohort_of(M, week_of(M, "held")[1], "CALL") if x["p"]["cohort"] == 1])
        ok = ok and [x["entry_ts"] for x in got["held"]] == [E2] and got["held"][0]["after"] is None and not got["held"][0]["moment"]
        # sold, but no stored run from then to the end: not held, counted, and the side ends
        got, seen, cyc, ps = run("blind", "PUT", True, False)
        ok = ok and len(got["held"]) == 1 and got["not_closable"] == 1 and got["watches"][0]["sold_ts"] == T1.at(D1, 13, 0) and len(got["watches"]) == 1
        # a made-up sale is entered at its own checkpoint only, and managed as every position
        ends = []
        for world, t in (("calm", T1.at(D2, 11, 0)), ("calm", T1.at(D2, 14, 55)), ("ease", T1.at(D2, 11, 0))):
            week, ps, cyc = week_of(M, world)
            co = cohort_of(M, ps, "PUT")
            cyc_c = next(x for x in week.cycles if x["cycle_ts"] == t)
            forced = lambda wk, side, since, after: (cyc_c, wk.pick(side, cyc_c), 0.9, {"watched": 1, "no_run": 0, "no_spread": 0, "no_move": 0}) if after < t else (None, None, None, {"watched": 0, "no_run": 0, "no_spread": 0, "no_move": 0})  # noqa: E731
            got = M.chain(co, week, "PUT", RATES, True, False, sale=forced)
            pick = own_strikes("PUT", cyc_c["run"])
            st, en, ex, why, rupees = own_result("PUT", pick, cyc, t)
            m = got["held"][1]
            ok = ok and (m["entry_ts"], m["exit_ts"], m["exit_reason"], m["rupees"]) == (t, ex, why, rupees) and m["depth"] == 0.9 and m["p"]["cohort"] == 1
            ok = ok and m["credit_quoted"] == H.open_credit(H.leg_quotes(own_legs("PUT", pick), cyc_c["run"])) and m["p"]["path"][0][0] == t.isoformat()
            ends.append((why, ex))
        ok = ok and ends[-1] == ("PLANNED_EXIT", T1.at(D3, 13, 30)) and ends[0][0] == "HARVEST"
        ok = ok and M.ARMS == (("ONE-H50", False, False), ("PBM", True, False), ("NS", False, True), ("PBM-NS", True, True))
        return ok, "the reference is MP-1's chain; after a harvest the sale waits for the pull-back and is made there; a stop is followed as in MP-1, or not at all"
    cell("C", c)

    def m():
        ok = True
        week, ps, cyc = week_of(M, "back")
        hist = {M.M.MV.campaign_id(p): {D1: Dec(100) + i, D2: Dec(110) + i, D3: Dec(200) + i} for i, p in enumerate(ps)}
        arms = {}
        for name, pb, ns in M.ARMS:
            arms[name] = [x for side in ("PUT", "CALL") for x in M.chain(cohort_of(M, ps, side), week, side, RATES, pb, ns)["held"]]
        ref = arms["ONE-H50"]
        ok = ok and M.book_of(ref, hist)["days"] == M.M.book_of(ref, hist)["days"] and M.book_of(ref, hist)["missing"] == 0     # no side held two that day
        a, b = M.summary(ref, hist), M.M.summary(ref, hist)
        ok = ok and all(a[key] == b[key] for key in b) and a["unpriced"] == 0
        # PBM: the put side was sold twice on D1 (10:00, then 13:00 at the stored D1 position's margin): once, not twice
        pbm = arms["PBM"]
        puts = [x for x in pbm if x["p"]["side"] == "PUT"]
        ok = ok and len(puts) == 2 and puts[1]["moment"] and puts[1]["entry_ts"].date() == puts[0]["exit_ts"].date() == D1
        book = M.book_of(pbm, hist)["days"]
        put_id, call2, call1 = M.M.MV.campaign_id(ps[0]), M.M.MV.campaign_id(ps[1]), M.M.MV.campaign_id(ps[3])
        ok = ok and book[D1] == hist[put_id][D1] + hist[call2][D1] and book[D2] == hist[put_id][D2] + hist[call1][D2] and book[D3] == hist[put_id][D3] + hist[call1][D3]
        bigger = dict(hist, **{"other": {D1: Dec(900), D2: Dec(900), D3: Dec(900)}})                  # the larger of the two that day
        moved = [puts[0], dict(puts[1], p=dict(puts[1]["p"], margin_as="other"))]
        ok = ok and M.book_of(moved, bigger)["days"] == {D1: Dec(900), D2: Dec(900), D3: Dec(900)}
        ok = ok and M.book_of([puts[0]], hist)["days"] == {D1: hist[put_id][D1]}
        two_weeks = pbm + [dict(x, p=dict(x["p"], week="2026-09-10")) for x in puts]                  # another expiry adds
        ok = ok and M.book_of(two_weeks, hist)["days"][D1] == book[D1] + hist[put_id][D1]
        gap = {key: dict(v) for key, v in hist.items()}
        gap[put_id][D2] = None
        ok = ok and M.book_of(pbm, gap)["missing"] == 1 and D2 in M.book_of(pbm, gap)["days"] and M.summary(pbm, gap)["missing"] == 1 and M.summary(pbm, gap)["unpriced"] == 1
        none = [puts[0], dict(puts[1], p=dict(puts[1]["p"], margin_as=None, cohort=7))]               # nothing to borrow: seen
        ok = ok and M.summary(none, hist)["unpriced"] == 1 and M.summary(pbm, hist)["unpriced"] == 0
        short = {key: {d: v for d, v in days.items() if d != D3} for key, days in hist.items()}       # a held session with no figure at all: seen
        ok = ok and M.summary(pbm, short)["unpriced"] >= 1 and M.summary(pbm, short)["missing"] == 0
        s = M.summary(pbm, hist)
        ok = ok and s["n"] == len(pbm) and s["rupees"] == sum(x["rupees"] for x in pbm) and s["peak"] == max(book.values()) and s["market_days"] == 3
        ok = ok and s["margin_days"] == sum(book.values()) and TM.near(s["per_lakh_day"], float(s["rupees"] / (sum(book.values()) / Dec(100000))), 1e-9)
        ok = ok and s["by_reason"]["RISK_EXIT"] == 1 and s["wins"] == sum(1 for x in pbm if x["rupees"] > 0)
        # the margin a pull-back sale borrows
        co = cohort_of(M, ps, "PUT")
        ok = ok and M.borrowed(co, D1) == M.M.MV.campaign_id(ps[0]) and M.borrowed(co, D2) == M.M.MV.campaign_id(ps[2]) and M.borrowed(co, D3) == M.M.MV.campaign_id(ps[2])
        ok = ok and M.borrowed(co[1:], D1) is None and M.borrowed(list(reversed(co)), D2) == M.M.MV.campaign_id(ps[2]) and M.borrowed([dict(co[0], status="NO_ENTRY", entry_ts=None)], D1) == M.M.MV.campaign_id(ps[0])
        return ok, "a side is counted once a day at the larger margin; a pull-back sale borrows the stored position's of that day; a missing figure is seen"
    cell("M", m)

    def r():
        keep = (M.WEEKS, M.POSITIONS, dict(M.RECORDED), CS.OUT_DIR, M.M.R.OUT_DIR, M.M.MV.STAGE4, M.DEFINITION_SHA256)

        def files(tmp, name="back", symbols=("NIFTY",)):
            meta, data, ps, cyc, rec = built(name)
            store = {"version": "x", "symbol": "NIFTY", "weeks": 1, "skipped": {}, "rates": [[a, b, str(v)] for (a, b), v in RATES.items()],
                     "positions": ps + [dict(ps[0], method="WALL")]}
            for sym in symbols:
                CS.write_week(dict(rec, symbol=sym), tmp)
            return store, {M.M.MV.campaign_id(p): {D1: Dec(100), D2: Dec(110), D3: Dec(200)} for p in ps}

        def said(b):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                good = M.checks("NIFTY", b)
            return good, out.getvalue()
        ok = True
        try:
            M.WEEKS, M.POSITIONS = 1, 4
            with tempfile.TemporaryDirectory() as tmp:
                store, hist = files(tmp)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    b = M.build("NIFTY", store, hist, tmp)
                    M.report_index("NIFTY", b)
                    rows = M.ledger_rows("NIFTY", b)
                text = out.getvalue()
                ok = ok and len(b["positions"]) == 4 and set(b["arms"]) == {n for n, _, _ in M.ARMS} and b["weeks"] == 1 and b["parity"] == {"n": 4, "paths": 4, "strikes": 4}
                ok = ok and all(x in text for x in ("1. THE ANSWER", "3. BY EXPIRY WEEK", "5. THE SALES AFTER A HARVEST", "b. PBM:", "b. PBM-NS:", "made on the day of the harvest", "6. THE SALES EACH RULE DID NOT MAKE"))
                ok = ok and "b. PBM: 3 harvests; 1 left a checkpoint to sell at and the side was watched; a pull-back sale followed 1; no pull-back came after 0; sold but could not be closed 0" in text
                ok = ok and len(rows) == sum(len(b["arms"][n]) + len(b["missed"][n]) for n in b["arms"]) and sum(1 for x in rows if x["made"] == "no") == sum(len(v) for v in b["missed"].values()) == 4
                ok = ok and sum(1 for x in rows if x["at_the_moment"] == "yes") == 2 and all(x["margin_as"] for x in rows if x["at_the_moment"] == "yes") and all(x["short"] and x["long"] for x in rows)
                ok = ok and [len(b["arms"][n]) for n, _, _ in M.ARMS] == [4, 4, 3, 3] and b["sums"]["PBM"]["rupees"] == sum(x["rupees"] for x in b["arms"]["PBM"])
                ok = ok and sum(1 for x in b["arms"]["PBM"] if x["moment"]) == 1 and not any(x["moment"] for x in b["arms"]["NS"] + b["arms"]["ONE-H50"])
                good, t = said(b)
                ok = ok and not good and all(x in t for x in ("position for position: YES", "its totals equal the record: NO", "never two positions of a side at once: YES",
                                                              "no sale follows a stop under NS: YES", "at a watched checkpoint at the line: YES", "no other sale was made at the moment: YES",
                                                              "gives back every stored path (4 of 4), 1 of 1 weeks on file: YES", "at every stored entry (4 of 4): YES", "4 positions: YES",
                                                              "every held session has a margin figure: YES"))
                sides = {s: int(round(sum((x["rupees"] for x in b["arms"]["ONE-H50"] if x["p"]["side"] == s), Dec(0)))) for s in ("PUT", "CALL")}
                M.RECORDED["NIFTY"] = {"n": 4, "PUT": sides["PUT"], "CALL": sides["CALL"]}
                ok = ok and said(b) == (True, said(b)[1]) and "its totals equal the record: YES" in said(b)[1]
                for wrong in ({"n": 5, "PUT": sides["PUT"], "CALL": sides["CALL"]}, {"n": 4, "PUT": sides["PUT"] + 1, "CALL": sides["CALL"]}, {"n": 4, "PUT": sides["PUT"], "CALL": sides["CALL"] - 1}):
                    M.RECORDED["NIFTY"] = wrong
                    ok = ok and not said(b)[0]
                M.RECORDED["NIFTY"] = {"n": 4, "PUT": sides["PUT"], "CALL": sides["CALL"]}
                arms = b["arms"]
                swap = lambda **kw: dict(b, arms=dict(arms, **kw))  # noqa: E731
                ok = ok and "position for position: NO" in said(swap(**{"ONE-H50": arms["ONE-H50"][:-1]}))[1] and not said(swap(**{"ONE-H50": arms["ONE-H50"][:-1]}))[0]
                ok = ok and "no sale follows a stop under NS: NO" in said(swap(NS=arms["ONE-H50"]))[1] and not said(swap(NS=arms["ONE-H50"]))[0]
                ok = ok and "never two positions of a side at once: NO" in said(swap(NS=arms["NS"] + arms["NS"][:1]))[1] and not said(swap(NS=arms["NS"] + arms["NS"][:1]))[0]
                mom = next(x for x in arms["PBM"] if x["moment"])
                rest = [x for x in arms["PBM"] if not x["moment"]]
                for bad in (dict(mom, depth=0.49), dict(mom, depth=None), dict(mom, moment=False), dict(mom, entry_ts=T1.at(D1, 15, 5)), dict(mom, entry_ts=T1.at(D1, 9, 55), exit_ts=mom["exit_ts"]),
                            dict(mom, entry_ts=T1.at(D3, 10, 0), exit_ts=T1.at(D3, 11, 0))):
                    t = said(swap(PBM=rest + [bad]))
                    ok = ok and "at a watched checkpoint at the line: NO" in t[1] and not t[0]
                ok = ok and "at a watched checkpoint at the line: YES" in said(swap(PBM=rest + [dict(mom, depth=0.5, entry_ts=T1.at(D1, 15, 0))]))[1]
                t = said(swap(NS=arms["NS"][:-1] + [dict(arms["NS"][-1], moment=True)]))
                ok = ok and "no other sale was made at the moment: NO" in t[1] and not t[0]
                t = said(swap(PBM=[dict(x, moment=True) if x["after"] == "RISK_EXIT" else x for x in arms["PBM"]]))
                ok = ok and "no other sale was made at the moment: NO" in t[1] and not t[0]
                for par in ({"n": 4, "paths": 3, "strikes": 4}, {"n": 3, "paths": 3, "strikes": 3}):
                    t = said(dict(b, parity=par))
                    ok = ok and "weeks on file: NO" in t[1] and not t[0]
                t = said(dict(b, parity={"n": 4, "paths": 4, "strikes": 3}))
                ok = ok and "at every stored entry (3 of 4): NO" in t[1] and "weeks on file: YES" in t[1] and not t[0]
                t = said(dict(b, weeks=0))
                ok = ok and "weeks on file: NO" in t[1] and not t[0]
                M.POSITIONS = 5
                ok = ok and "5 positions: NO" in said(b)[1] and not said(b)[0]
                M.POSITIONS = 4
                M.WEEKS = 2
                ok = ok and "weeks on file: NO" in said(b)[1]
                M.WEEKS = 1
                # a stored position whose strikes are not the rule's, and a store that is not the stored paths'
                off = dict(store, positions=[dict(p, short=str(Dec(p["short"]) - 50)) if i == 0 else p for i, p in enumerate(store["positions"])])
                with contextlib.redirect_stdout(io.StringIO()):
                    b2 = M.build("NIFTY", off, hist, tmp)
                ok = ok and b2["parity"]["strikes"] == 3 and b2["parity"]["paths"] == 3
                lot = dict(store, positions=[dict(p, lot=p["lot"] + 1) if i == 1 else p for i, p in enumerate(store["positions"])])
                with contextlib.redirect_stdout(io.StringIO()):
                    b3 = M.build("NIFTY", lot, hist, tmp)
                ok = ok and b3["parity"] == {"n": 4, "paths": 3, "strikes": 4}
                # a margin figure missing; no week on file
                hole = {key: dict(v) for key, v in hist.items()}
                hole[M.M.MV.campaign_id(store["positions"][0])][D2] = None
                with contextlib.redirect_stdout(io.StringIO()):
                    b4 = M.build("NIFTY", store, hole, tmp)
                ok = ok and "every held session has a margin figure: NO" in said(b4)[1] and not said(b4)[0]
                with tempfile.TemporaryDirectory() as empty, contextlib.redirect_stdout(io.StringIO()):
                    b5 = M.build("NIFTY", store, hist, empty)
                ok = ok and b5["weeks"] == 0 and all(v == [] for v in b5["arms"].values()) and not said(b5)[0]
            # end to end, both indices, from files
            with tempfile.TemporaryDirectory() as tmp:
                store, hist = files(os.path.join(tmp), symbols=("NIFTY", "SENSEX"))
                os.makedirs(os.path.join(tmp, "s1"))
                os.makedirs(os.path.join(tmp, "m"))
                for sym in ("NIFTY", "SENSEX"):
                    st = dict(store, symbol=sym, positions=[dict(p, symbol=sym) for p in store["positions"]])
                    with open(os.path.join(tmp, "s1", f"S1-paths-{sym}.json"), "w", encoding="utf-8") as fh:
                        json.dump(st, fh)
                with open(os.path.join(tmp, "m", "L1_position_days.csv"), "w", encoding="utf-8") as fh:
                    fh.write("campaign,date,bod_status,bod_total\n")
                    for sym in ("NIFTY", "SENSEX"):
                        for p in store["positions"][:4]:
                            for d, v in ((D1, 100), (D2, 110), (D3, 200)):
                                fh.write(f"{M.M.MV.campaign_id(dict(p, symbol=sym))},{d.strftime('%Y%m%d')},OK,{v}\n")
                CS.OUT_DIR, M.M.R.OUT_DIR, M.M.MV.STAGE4 = tmp, os.path.join(tmp, "s1"), os.path.join(tmp, "m")
                M.RECORDED["SENSEX"] = dict(M.RECORDED["NIFTY"])
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = M.main()
                text = out.getvalue()
                ok = ok and code == 0 and "all checks pass" in text and "BOTH INDICES TOGETHER" in text and text.count("================ ") == 4
                ok = ok and all(os.path.exists(os.path.join(tmp, "s1", f"MP1PM-{sym}-ledger.csv")) for sym in ("NIFTY", "SENSEX")) and "Definition sha256 matches" in text
                both = next(line for line in text.splitlines() if line.startswith("   PBM ") and "peak margin" in line)
                want = 2 * sum(x["rupees"] for x in b["arms"]["PBM"])
                ok = ok and f" {M.n0(want).strip()} on " in both
                M.RECORDED["SENSEX"] = {"n": 9, "PUT": 0, "CALL": 0}
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = M.main()
                ok = ok and code == 1 and "A CHECK FAILED" in out.getvalue()
                M.DEFINITION_SHA256 = "0" * 64
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = M.main()
                ok = ok and code == 1 and "DOES NOT MATCH" in out.getvalue() and "THE ANSWER" not in out.getvalue()
        finally:
            M.WEEKS, M.POSITIONS = keep[0], keep[1]
            M.RECORDED.clear()
            M.RECORDED.update(keep[2])
            CS.OUT_DIR, M.M.R.OUT_DIR, M.M.MV.STAGE4, M.DEFINITION_SHA256 = keep[3], keep[4], keep[5], keep[6]
        ok = ok and M.RECORDED == {"NIFTY": {"n": 72, "PUT": -9617, "CALL": 2265}, "SENSEX": {"n": 70, "PUT": -14142, "CALL": -14262}} and (M.WEEKS, M.POSITIONS) == (13, 92)
        ok = ok and M.BANDS == ((None, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, None))
        return ok, "the report runs from files, end to end; each check says NO when its rule is broken; the sales not made are in the ledger"
    cell("R", r)
    return res


MUTANTS = [
    ("the short strike is at 0.20 delta", "        k = L.select_by_delta(L.put_deltas(rows, F, T, spot) if F is not None else {}, K.TARGET_DELTA)", "        k = L.select_by_delta(L.put_deltas(rows, F, T, spot) if F is not None else {}, 0.20)", "K"),
    ("the call's short strike is at 0.20 delta", "    return C.pick_call_spread(rows, spot, F, T, K.TARGET_DELTA, WIDTH)", "    return C.pick_call_spread(rows, spot, F, T, 0.20, WIDTH)", "K"),
    ("the long leg is 2 % away", "WIDTH = K.WIDTH ", 'WIDTH = Decimal("0.02") ', "K"),
    ("the put's short strike must lie strictly below the delta strike", "spot, k, WIDTH, strict=False)", "spot, k, WIDTH, strict=True)", "K"),
    ("a put is sold with no credit or no quote", '        ok, legs = L.adequacy(pick, run["rows"])["status"] == "OK", H.spread_legs(expiry, pick)', "        ok, legs = True, H.spread_legs(expiry, pick)", "K"),
    ("a call is sold with no credit or no quote", '        ok, legs = C.call_adequacy(pick, run["rows"])["status"] == "OK", C.call_legs(expiry, pick)', "        ok, legs = True, C.call_legs(expiry, pick)", "K"),
    ("a call is given put legs", "C.call_legs(expiry, pick)\n    return", "H.spread_legs(expiry, pick)\n    return", "K"),
    ("the checkpoints are in reverse order", '        self.cycles = sorted((c for d in self.days for c in data[d]), key=lambda c: c["cycle_ts"])', '        self.cycles = sorted((c for d in self.days for c in data[d]), key=lambda c: c["cycle_ts"], reverse=True)', "K"),
    ("sessions left counts the expiry day", "        return len(self.days) - 1 - self.days.index(d)", "        return len(self.days) - self.days.index(d)", "K"),
    ("the two sides share one choice at a checkpoint", '        key = (side, c["cycle_ts"])', '        key = c["cycle_ts"]', "K"),
    ("the day's move runs to 15:30 of the checkpoint's own day", "    xd = week.days[-1]\n    return datetime(", "    xd = t.date()\n    return datetime(", "K"),
    ("calls are measured from the high", '            best = spot if best is None else (max(best, spot) if side == "PUT" else min(best, spot))', "            best = spot if best is None else max(best, spot)", "W"),
    ("puts are measured from the low", '            best = spot if best is None else (max(best, spot) if side == "PUT" else min(best, spot))', "            best = spot if best is None else min(best, spot)", "W"),
    ("the call's pull-back has the put's sign", '        back = (best - spot) if side == "PUT" else (spot - best)', "        back = best - spot", "W"),
    ("the window ignores where it starts", "        if spot is not None and t >= since:", "        if spot is not None:", "W"),
    ("the window starts at the harvest", "        if spot is not None and t >= since:", "        if spot is not None and t >= after:", "W"),
    ("a sale at the harvest's own checkpoint", "        if t <= after or t.date() >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "        if t < after or t.date() >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "W"),
    ("a sale on expiry day", "        if t <= after or t.date() >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "        if t <= after or t.date() > xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "W"),
    ("a sale at any hour", "        if t <= after or t.date() >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "        if t <= after or t.date() >= xd:", "W"),
    ("sales from 09:15", "SELL_FROM, SELL_UNTIL = time(10, 0), time(15, 0)", "SELL_FROM, SELL_UNTIL = time(9, 15), time(15, 0)", "W"),
    ("sales to 15:30", "SELL_FROM, SELL_UNTIL = time(10, 0), time(15, 0)", "SELL_FROM, SELL_UNTIL = time(10, 0), time(15, 30)", "W"),
    ("no sale at 15:00 itself", "not (SELL_FROM <= t.time() <= SELL_UNTIL):\n            continue\n        seen", "not (SELL_FROM <= t.time() < SELL_UNTIL):\n            continue\n        seen", "W"),
    ("the pull-back is a share of the index, not in day's moves", '        depth = back / spot / rr["move"]', "        depth = back / spot * 100", "W"),
    ("the pull-back is in points over the day's move", '        depth = back / spot / rr["move"]', '        depth = back / rr["move"] / 10000', "W"),
    ("the line is a quarter of a day's move", "PULLBACK = 0.5 ", "PULLBACK = 0.25 ", "W"),
    ("a pull-back at the line is passed over", "        if depth >= PULLBACK:\n            return c, choice, depth, seen", "        if depth > PULLBACK:\n            return c, choice, depth, seen", "W"),
    ("where the day's move cannot be formed the sale is made", '        if rr is None or not rr["move"]:\n            seen["no_move"] += 1\n            continue', '        if rr is None or not rr["move"]:\n            seen["no_move"] += 1\n            return c, choice, 1.0, seen', "W"),
    ("a checkpoint with no spread ends the watch", '            seen["no_spread"] += 1\n            continue', '            seen["no_spread"] += 1\n            break', "W"),
    ("a checkpoint with no run is not counted", '            seen["no_run"] += 1\n            continue', "            continue", "W"),
    ("the day's move uses the contract's stop of the store", '        rr = M.reward_to_risk(choice["legs"], run, t, move_stop(week, t))', '        rr = M.reward_to_risk(choice["legs"], run, t, week.stop.replace(hour=15, minute=25))', "W"),
    ("after a harvest the stored next-day sale is made, not the pull-back sale", '        elif prev["exit_reason"] == "HARVEST" and pullback:', '        elif prev["exit_reason"] == "HARVEST" and pullback and False:', "C"),
    ("the pull-back rule is always on", '        elif prev["exit_reason"] == "HARVEST" and pullback:', '        elif prev["exit_reason"] == "HARVEST":', "C"),
    ("the pull-back rule also governs the sale after a stop", '        elif prev["exit_reason"] == "HARVEST" and pullback:', '        elif prev["exit_reason"] in ("HARVEST", "RISK_EXIT") and pullback:', "C"),
    ("the watch starts at the first sale of the week", '            c, choice, depth, seen = sale(week, side, prev["entry_ts"], prev["exit_ts"])', '            c, choice, depth, seen = sale(week, side, held[0]["entry_ts"], prev["exit_ts"])', "C"),
    ("the watch is measured from the harvest", '            c, choice, depth, seen = sale(week, side, prev["entry_ts"], prev["exit_ts"])', '            c, choice, depth, seen = sale(week, side, prev["exit_ts"], prev["exit_ts"])', "C"),
    ("the watch begins at the last sale's entry", '            c, choice, depth, seen = sale(week, side, prev["entry_ts"], prev["exit_ts"])', '            c, choice, depth, seen = sale(week, side, prev["entry_ts"], prev["entry_ts"])', "C"),
    ("a stopped side is sold again under NS", '        elif prev["exit_reason"] == "RISK_EXIT" and no_second:', '        elif prev["exit_reason"] == "NEVER" and no_second:', "C"),
    ("the no-second-sale rule is always on", '        elif prev["exit_reason"] == "RISK_EXIT" and no_second:', '        elif prev["exit_reason"] == "RISK_EXIT":', "C"),
    ("a harvested side is ended under NS", '        elif prev["exit_reason"] == "RISK_EXIT" and no_second:', '        elif prev["exit_reason"] in ("RISK_EXIT", "HARVEST") and no_second:', "C"),
    ("a stored sale is made at the checkpoint that closed the last", '        return next((r for r in stored if after is None or after < r["entry_ts"]), None)', '        return next((r for r in stored if after is None or after <= r["entry_ts"]), None)', "C"),
    ("a position that never opened is held", '    stored = sorted((r for r in cohort if r["status"] == "CLOSED"), key=lambda r: r["entry_ts"])', '    stored = sorted((r for r in cohort if r["entry_ts"] is not None or r["status"] == "NO_ENTRY"), key=lambda r: r["p"]["entry_ts"])', "C"),
    ("a sale that cannot be closed is held", '            if r["status"] != "CLOSED":\n                not_closable += 1\n                break', '            if r["status"] != "CLOSED":\n                not_closable += 1', "C"),
    ("a sale that cannot be closed is not counted", '            if r["status"] != "CLOSED":\n                not_closable += 1\n                break', '            if r["status"] != "CLOSED":\n                break', "C"),
    ("the pull-back sale may be entered up to 10:30 only", '"entry_from": entry, "entry_until": entry, "harvest_at"', '"entry_from": entry, "entry_until": M.times_of(p)[1], "harvest_at"', "C"),
    ("the pull-back sale is harvested at three quarters", 'HARVEST = "H50"', 'HARVEST = "H75"', "C"),
    ("the pull-back sale has no stop", '"risk_at": M.RISK_AT, "exit_at": exit_at', '"risk_at": D("99"), "exit_at": exit_at', "C"),
    ("the pull-back sale is closed at 15:25 on expiry day", '"exit_at": exit_at, "last_exit": last}\n    res = H.simulate', '"exit_at": last, "last_exit": last}\n    res = H.simulate', "C"),
    ("the pull-back sale's path starts at the week's first checkpoint", '         "path": ST.path_of(choice["legs"], week.cycles, t), "moment": True', '         "path": ST.path_of(choice["legs"], week.cycles, week.cycles[0]["cycle_ts"]), "moment": True', "C"),
    ("the pull-back sale carries the expiry day's sessions left", '"side": side, "cohort": week.left(t.date()),', '"side": side, "cohort": 0,', "C"),
    ("what came before is the first position's end", '        held.append(dict(r, after=prev["exit_reason"] if prev else None,', '        held.append(dict(r, after=held[0]["exit_reason"] if prev else None,', "C"),
    ("MP-1's sale in its place is left off the record", '            if alt is not None:\n                not_made.append(dict(alt, after="HARVEST", depth=judged(alt, prev), moment=False))', "            if alt is not None:\n                pass", "C"),
    ("the sale not made after a stop is left off the record", '            if r is not None:\n                not_made.append(dict(r, after="RISK_EXIT", depth=judged(r, prev), moment=False))', "            if r is not None:\n                pass", "C"),
    ("no watch is recorded where no pull-back came", "            watches.append(dict(seen, harvest_ts", "            watches.append(dict(seen, harvest_ts) if c is not None else None) if False else c is not None and watches.append(dict(seen, harvest_ts", "C"),
    ("the two rules are crossed between the arms", '("PBM", True, False), ("NS", False, True)', '("PBM", False, True), ("NS", True, False)', "C"),
    ("a side is counted twice on a day it held one position after another", "                    side_day[key] = max(side_day.get(key, ZERO), days[d])", "                    side_day[key] = side_day.get(key, ZERO) + days[d]", "M"),
    ("the smaller of the day's two margins is kept", "                    side_day[key] = max(side_day.get(key, ZERO), days[d])", "                    side_day[key] = min(side_day.get(key, days[d]), days[d])", "M"),
    ("the two sides share a margin slot", '                    key = (r["p"]["symbol"], r["p"]["week"], r["p"]["side"], d)', '                    key = (r["p"]["symbol"], r["p"]["week"], d)', "M"),
    ("the expiries share a margin slot", '                    key = (r["p"]["symbol"], r["p"]["week"], r["p"]["side"], d)', '                    key = (r["p"]["symbol"], r["p"]["side"], d)', "M"),
    ("a pull-back sale's margin is not the one it borrows", '    return hist.get(r["p"].get("margin_as") or M.MV.campaign_id(r["p"]), {})', '    return hist.get(M.MV.campaign_id(r["p"]), {})', "M"),
    ("margin runs past the close", '            if r["entry_ts"].date() <= d <= r["exit_ts"].date():\n                if days[d] is None:', '            if r["entry_ts"].date() <= d:\n                if days[d] is None:', "M"),
    ("a day with no figure is not counted as missing", "                if days[d] is None:\n                    missing += 1", "                if days[d] is None:\n                    missing += 0", "M"),
    ("a held session with no figure goes unseen", '    unpriced = sum(1 for r in held if any(margin_days(r, hist).get(d) is None for d in r["sessions"]))', "    unpriced = 0", "M"),
    ("the borrowed margin is the earliest stored position's", "    return on_or_before[-1][1] if on_or_before else None", "    return on_or_before[0][1] if on_or_before else None", "M"),
    ("the borrowed margin may be a later day's", '                          if datetime.fromisoformat(r["p"]["entry_ts"]).date() <= day)', "                          )", "M"),
    ("the reference arm is not held to MP-1's", '    same = sorted(map(key, ref)) == sorted(map(key, arms["ONE-H50"]))', "    same = True", "R"),
    ("the record is not checked", '    rec = bool(want) and all(sides[s] == want[s] for s in ("PUT", "CALL")) and len(arms["ONE-H50"]) == want["n"]', "    rec = True", "R"),
    ("the record's count is not checked", ' and len(arms["ONE-H50"]) == want["n"]', "", "R"),
    ("the NS check passes anything", '    rule_ns = all(r["after"] != "RISK_EXIT" for name, _, ns in ARMS if ns for r in arms[name])', "    rule_ns = True", "R"),
    ("two positions of a side at once goes unseen", '            alone &= k not in last or last[k]["exit_ts"] < r["entry_ts"]', "            alone &= True", "R"),
    ("a stored sale after a harvest passes under PBM", '                rule_pbm &= bool(r["moment"] and r["depth"] is not None', '                rule_pbm &= bool(r["depth"] is not None', "R"),
    ("a sale below the line passes", 'r["depth"] >= PULLBACK and SELL_FROM', 'r["depth"] >= 0 and SELL_FROM', "R"),
    ("a sale that could not be judged passes", 'r["moment"] and r["depth"] is not None and r["depth"] >= PULLBACK', 'r["moment"] and (r["depth"] is None or r["depth"] >= PULLBACK)', "R"),
    ("a sale outside the hours passes", ' and SELL_FROM <= r["entry_ts"].time() <= SELL_UNTIL\n', "\n", "R"),
    ("a sale on expiry day passes", '                                 and r["entry_ts"].date() < M.times_of(r["p"])[4])', "                                 )", "R"),
    ("a sale at the moment elsewhere goes unseen", '                plain &= not r["moment"]', "                plain &= True", "R"),
    ("the store is not held to the stored paths", '    stored = par["n"] == len(positions) and par["paths"] == par["n"] and b["weeks"] == b["weeks_wanted"] == WEEKS', '    stored = b["weeks"] == b["weeks_wanted"] == WEEKS', "R"),
    ("a week not on file goes unseen", ' and b["weeks"] == b["weeks_wanted"] == WEEKS', "", "R"),
    ("the strikes are not held to the stored ones", '    strikes = par["n"] == len(positions) and par["strikes"] == par["n"]', "    strikes = True", "R"),
    ("a path that differs counts as the same", '        out["paths"] += rebuilt == p["path"] and week.lot == p["lot"]', '        out["paths"] += 1', "R"),
    ("the lot is not compared", '        out["paths"] += rebuilt == p["path"] and week.lot == p["lot"]', '        out["paths"] += rebuilt == p["path"]', "R"),
    ("a strike that differs counts as the same", '(pick["short"], pick["long"]) == (D(p["short"]), D(p["long"]))', '(pick["long"],) == (D(p["long"]),)', "R"),
    ("a missing margin figure goes unseen", '    priced = all(s["missing"] == 0 and s["unpriced"] == 0 for s in sums.values())', "    priced = True", "R"),
    ("the number of positions is not checked", " and strikes and len(positions) == POSITIONS and priced", " and strikes and priced", "R"),
    ("the ledger leaves out the sales not made", '        for made, group in (("yes", b["arms"][name]), ("no", b["missed"][name])):', '        for made, group in (("yes", b["arms"][name]),):', "R"),
    ("a failed check still returns success", "    return 0 if ok_all else 1\n\n\nif __name__", "    return 0\n\n\nif __name__", "R"),
    ("the run goes on with another definition", "    if got != DEFINITION_SHA256:\n        return 1", "    if got != DEFINITION_SHA256:\n        pass", "R"),
    ("the stored WALL positions are taken in", '    positions = [p for p in store["positions"] if p["method"] == "DELTA-0.30"]', '    positions = list(store["positions"])', "R"),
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
        mod.__file__ = str(REPO / "run_mp1pm.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"MP1PM {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
