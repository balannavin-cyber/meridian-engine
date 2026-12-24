#!/usr/bin/env python3
"""ET-1: the entry-time map, on synthetic weeks. No network.

Rule 0 -- what each cell would catch:
  S  the sales: a sale that is not the rule's spread at its own checkpoint, not managed as every position, made on
     expiry day or outside 09:20 to 15:00; a state at the sale measured from the wrong point, in the wrong unit or with
     the wrong sign for the side; a checkpoint with no run or no spread turned into a sale or left uncounted
  T  the tables: a group's share stopped, its days and its days above zero miscounted; a band or a half hour with the
     wrong edge; the comparison with 10:00 not made on the same day and side; the place of 10:00 misplaced
  R  the run from files: the check against the stored positions passing anything; the previous close carried wrongly
     between weeks; a check that cannot fail; the run not going end to end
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
import test_mp1pm as TP  # noqa: E402
import run_chain_store as CS  # noqa: E402
import run_et1 as E  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402

SRC = (REPO / "run_et1.py").read_text(encoding="utf-8")
T1, TC, near = TP.T1, TP.TC, TP.TM.near
D1, D2, D3, E1, E2, RATES = TP.D1, TP.D2, TP.D3, TP.E1, TP.E2, TP.RATES
SIDES = ("PUT", "CALL")


def own_sales(cyc, prev, every=1):
    """Every sale the map should hold, by an own working: {(time, side): (strikes, exit, reason, rupees, states)}."""
    out, week_pts, before = {}, [], prev
    for d in (D1, D2, D3):
        day = [c for c in cyc if c["cycle_ts"].date() == d]
        pts, p45, p75 = [], None, None
        for i, c in enumerate(day):
            t, run = c["cycle_ts"], c["run"]
            if run is None:
                continue
            spot = float(run["spot"])
            pts.append(spot)
            week_pts.append(spot)
            p45 = spot if t.time() == time(10, 0) else p45
            p75 = spot if t.time() == time(10, 30) else p75
            if d == D3 or not (time(9, 20) <= t.time() <= time(15, 0)) or (i - 1) % every:
                continue
            for side in SIDES:
                pick = TP.own_strikes(side, run)
                legs = TP.own_legs(side, pick)
                st, en, ex, why, rupees = TP.own_result(side, pick, cyc, t)
                mv, f = TP.own_move(legs, run, t), (1.0 if side == "PUT" else -1.0)
                wa = lambda now, then: None if now is None or then is None or now == then else ("WITH" if f * (now - then) > 0 else "AGAINST")  # noqa: E731
                out[(t, side)] = {"short": pick["short"], "long": pick["long"], "exit_ts": ex, "exit_reason": why, "rupees": rupees, "status": st,
                                  "credit": H.open_credit(H.leg_quotes(legs, run)), "move": mv, "moved": f * (spot - pts[0]) / spot / mv,
                                  "back_day": ((max(pts) - spot) if side == "PUT" else (spot - min(pts))) / spot / mv,
                                  "back_week": ((max(week_pts) - spot) if side == "PUT" else (spot - min(week_pts))) / spot / mv,
                                  "c45": wa(p45, pts[0]), "c75": wa(p75, pts[0]), "pc": wa(spot, before), "left": {D1: 2, D2: 1}[d], "day": d}
        before = pts[-1] if pts else before
    return out, before


def same(r, w):
    return ((r["short"], r["long"], r["exit_ts"], r["exit_reason"], r["rupees"], r["credit"], r["left"], r["day"], r["c45"], r["c75"], r["pc"])
            == (w["short"], w["long"], w["exit_ts"], w["exit_reason"], w["rupees"], w["credit"], w["left"], w["day"], w["c45"], w["c75"], w["pc"])
            and all(near(r[k], w[k], 1e-9) for k in ("move", "moved", "back_day", "back_week")))


def rec(day, hm, side, rupees, reason="HARVEST", **kw):
    r = {"symbol": "NIFTY", "week": "w", "day": day, "left": 2, "hm": hm, "ts": T1.at(day, hm.hour, hm.minute), "side": side, "short": Dec(1), "long": Dec(0),
         "credit": Dec(1), "exit_ts": T1.at(D3, 13, 30), "exit_reason": reason, "rupees": Dec(rupees), "move": 0.01, "moved": None, "back_day": None,
         "back_week": None, "c45": None, "c75": None, "pc": None}
    r.update(kw)
    return r


def cells(M=E, only=None):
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
        ok = True
        for name, prev, every in (("back", 19990.0, 2), ("mirror", None, 6), ("gaps", 20100.0, 6)):
            if name == "gaps":                                              # a copy of its own, with three checkpoints blanked
                week = M.S.Week(*CS.unpack(TP.built("back")[4]))
                for gone in (T1.at(D2, 9, 15), T1.at(D1, 10, 0), T1.at(D1, 10, 30)):
                    week.at(gone)["run"] = None
                cyc = week.cycles
            else:
                week, ps, cyc = TP.week_of(M.S, name)
            sales, skipped, last = M.sales_of(week, RATES, "NSE", prev)
            got = {(r["ts"], r["side"]): r for r in sales}
            want, close = own_sales(cyc, prev, every)
            ok = ok and len(got) == len(sales) and all(w["status"] == "CLOSED" for w in want.values()) and near(last, close)
            ok = ok and all(k in got and same(got[k], w) for k, w in want.items())
            ok = ok and all(r["day"] in (D1, D2) and time(9, 20) <= r["hm"] <= time(15, 0) and r["ts"].time() == r["hm"] and r["symbol"] == "NIFTY" and r["week"] == TC.EXP for r in sales)
            if name == "back":
                ok = ok and len(sales) == 276 and len(want) == 140 and (T1.at(D1, 9, 20), "PUT") in want and not skipped and {r["hm"] for r in sales} == {c["cycle_ts"].time() for c in cyc if time(9, 20) <= c["cycle_ts"].time() <= time(15, 0)}
                ok = ok and {v["c45"] for v in want.values()} == {None, "WITH", "AGAINST"} and {v["pc"] for v in want.values()} == {"WITH", "AGAINST"}
                ok = ok and any(v["back_week"] > v["back_day"] + 0.2 for v in want.values()) and any(abs(v["moved"]) > 0.5 for v in want.values())
            if name == "mirror":
                ok = ok and all(r["pc"] is None for r in sales if r["day"] == D1) and all(r["pc"] is not None for r in sales if r["day"] == D2)
            if name == "gaps":                                              # no run at D1 10:00 and 10:30, none at D2 09:15
                ok = ok and skipped == {"no stored run": 4} and len(sales) == 272 and all(r["c45"] is None and r["c75"] is None for r in sales if r["day"] == D1)
                ok = ok and (T1.at(D1, 10, 0), "PUT") not in got and any(r["c45"] is not None for r in sales if r["day"] == D2)
        # a leg with no quote at one checkpoint: that side is left out there and counted, the other side is sold
        week = M.S.Week(*CS.unpack(TP.built("back")[4]))
        t = T1.at(D1, 11, 0)
        pick = TP.own_strikes("PUT", week.at(t)["run"])
        week.at(t)["run"]["rows"][(pick["long"], "PE")] = {"bid": None, "ask": None}
        sales, skipped, last = M.sales_of(week, RATES, "NSE", None)
        got = {(r["ts"], r["side"]) for r in sales}
        ok = ok and skipped == {"no spread could be sold": 1} and (t, "PUT") not in got and (t, "CALL") in got and len(sales) == 275
        # no stored run on expiry day: what cannot be closed is not a sale, and is counted
        week, ps, cyc = TP.week_of(M.S, "blind")
        sales, skipped, last = M.sales_of(week, RATES, "NSE", None)
        ok = ok and 0 < len(sales) < 276 and skipped == {"sold but could not be closed": 276 - len(sales)} and all(r["rupees"] is not None and r["exit_ts"].date() <= D2 for r in sales)
        ok = ok and M.with_or_against("PUT", 5.0, 5.0) is None and M.with_or_against("PUT", None, 5.0) is None and M.with_or_against("CALL", 5.0, None) is None
        ok = ok and (M.with_or_against("PUT", 6.0, 5.0), M.with_or_against("PUT", 4.0, 5.0), M.with_or_against("CALL", 6.0, 5.0), M.with_or_against("CALL", 4.0, 5.0)) == ("WITH", "AGAINST", "AGAINST", "WITH")
        ok = ok and (M.SELL_FROM, M.SELL_UNTIL, M.REF, M.C45, M.C75) == (time(9, 20), time(15, 0), time(10, 0), time(10, 0), time(10, 30)) and M.HARVEST == "H50"
        return ok, "every checkpoint from 09:20 to 15:00 before expiry day is the rule's spread sold there; each state at the sale equals an own working"
    cell("S", s)

    def t():
        ok = True
        a, b_, c_ = time(9, 55), time(10, 0), time(10, 35)
        g = [rec(D1, a, "PUT", 100), rec(D1, a, "CALL", -300, "RISK_EXIT"), rec(D2, a, "PUT", 50), rec(D2, a, "CALL", -50, "PLANNED_EXIT"),
             rec(D1, b_, "PUT", 80), rec(D1, b_, "CALL", -100, "RISK_EXIT"), rec(D2, b_, "PUT", 50),
             rec(D1, c_, "PUT", -20, "RISK_EXIT"), rec(D2, c_, "PUT", 500), rec(D2, c_, "CALL", 70)]
        c = M.cell(g[:4])
        ok = ok and (c["n"], c["rupees"], c["each"], c["stopped"], c["harvested"], c["days"], c["days_up"]) == (4, Dec(-200), Dec(-50), 0.25, 0.5, 2, 0)
        c = M.cell(g[7:])
        ok = ok and (c["n"], c["rupees"], c["days"], c["days_up"]) == (3, Dec(550), 2, 1) and near(c["stopped"], 1 / 3) and near(c["harvested"], 2 / 3)
        e = M.cell([])
        ok = ok and (e["n"], e["rupees"], e["each"], e["stopped"], e["harvested"], e["days"], e["days_up"]) == (0, Dec(0), None, None, None, 0, 0)
        # bands and half hours
        ok = ok and M.band_of(None, M.BACK) is None and M.band_of(0.0, M.BACK) == (None, 0.25) and M.band_of(0.25, M.BACK) == (0.25, 0.5) and M.band_of(0.4999, M.BACK) == (0.25, 0.5)
        ok = ok and M.band_of(0.5, M.BACK) == (0.5, 1.0) and M.band_of(1.0, M.BACK) == (1.0, None) and M.band_of(7.0, M.BACK) == (1.0, None)
        ok = ok and M.band_of(-0.5, M.MOVED) == (-0.5, -0.25) and M.band_of(-0.51, M.MOVED) == (None, -0.5) and M.band_of(-0.25, M.MOVED) == (-0.25, 0.25)
        ok = ok and M.band_of(0.25, M.MOVED) == (0.25, 0.5) and M.band_of(0.5, M.MOVED) == (0.5, None) and M.band_of(0.0, M.MOVED) == (-0.25, 0.25)
        ok = ok and M.MOVED == ((None, -0.5), (-0.5, -0.25), (-0.25, 0.25), (0.25, 0.5), (0.5, None)) and M.BACK == ((None, 0.25), (0.25, 0.5), (0.5, 1.0), (1.0, None))
        ok = ok and [M.block_of(x) for x in (time(9, 20), time(9, 55), time(10, 0), time(10, 25), time(10, 30), time(14, 25), time(14, 30), time(15, 0))] == \
            [time(9, 20), time(9, 20), time(10, 0), time(10, 0), time(10, 30), time(14, 0), time(14, 30), time(14, 30)]
        ok = ok and len(M.BLOCKS) == 11 and M.BLOCKS[0] == time(9, 20) and M.BLOCKS[-1] == time(14, 30) and list(M.BLOCKS) == sorted(M.BLOCKS)
        # against the 10:00 sale of the same day and side
        p = M.paired(g, a)                                               # D1 PUT +20, D1 CALL -200, D2 PUT 0; D2 CALL has no 10:00 sale
        ok = ok and p["pairs"] == 3 and p["mean"] == Dec(-60) and near(p["better"], 1 / 3)
        p = M.paired(g, c_)                                              # D1 PUT -100, D2 PUT +450; D2 CALL has no 10:00 sale
        ok = ok and p["pairs"] == 2 and p["mean"] == Dec(175) and near(p["better"], 0.5)
        p = M.paired(g, b_)
        ok = ok and p["pairs"] == 3 and p["mean"] == Dec(0) and p["better"] == 0
        ok = ok and M.paired(g, time(12, 0)) == {"pairs": 0, "mean": None, "better": None} and M.paired(g[:4], a) == {"pairs": 0, "mean": None, "better": None}
        rows = M.clock(g)
        ok = ok and [r[0] for r in rows] == [a, b_, c_] and [r[1]["rupees"] for r in rows] == [Dec(-200), Dec(30), Dec(550)] and rows[0][2]["pairs"] == 3
        pl = M.place_of_ref(rows)
        ok = ok and (pl["times"], pl["ref"], pl["place"], pl["best"], pl["worst"]) == (3, Dec(30), 2, (c_, Dec(550)), (a, Dec(-200)))
        many = [[time(9 + i // 12, (i % 12) * 5), {"rupees": Dec(v)}, None] for i, v in enumerate((50, 10, 90, 30, 70, 20, 60, 40, 80))] + [[b_, {"rupees": Dec(60)}, None]]
        pl = M.place_of_ref(many)                                        # sorted: 90 80 70 60 60 50 40 30 20 10
        ok = ok and (pl["place"], pl["times"], pl["upper"], pl["lower"]) == (4, 10, Dec(70), Dec(30)) and pl["best"][1] == Dec(90) and pl["worst"][1] == Dec(10)
        ok = ok and M.place_of_ref(rows[:1])["place"] is None and M.place_of_ref(rows[:1])["ref"] is None
        # by state
        st = [rec(D1, a, "PUT", 1, moved=-0.6, back_day=0.1, back_week=0.6, c45="WITH", c75=None, pc="AGAINST"),
              rec(D1, b_, "PUT", 2, moved=0.3, back_day=0.3, back_week=1.2, c45="AGAINST", c75="WITH", pc="WITH", left=1),
              rec(D2, b_, "CALL", 4, moved=None, back_day=None, back_week=None, c45=None, c75="AGAINST", pc=None, left=4)]
        bs = M.by_state(st)
        sizes = [[len(grp) for _, grp in groups] for _, groups in bs]
        ok = ok and len(bs) == 7 and sizes == [[1, 0, 0, 1, 0], [1, 1, 0, 0], [0, 0, 1, 1], [1, 1], [1, 1], [1, 1], [1, 1, 1]]
        ok = ok and [lab for lab, _ in bs[3][1]] == ["WITH", "AGAINST"] and bs[3][1][0][1][0]["rupees"] == 1 and bs[4][1][0][1][0]["rupees"] == 2 and bs[5][1][0][1][0]["rupees"] == 2
        ok = ok and [lab for lab, _ in bs[6][1]] == ["4 left", "2 left", "1 left"] and bs[1][1][0][1][0]["rupees"] == 1 and bs[2][1][2][1][0]["rupees"] == 1
        ok = ok and [lab for lab, _ in bs[0][1]] == ["under -0.5", "-0.5 to -0.25", "-0.25 to 0.25", "0.25 to 0.5", "0.5 and over"]
        ok = ok and "the day's extreme" in bs[1][0] and "the week's extreme" in bs[2][0] and "45 minutes" in bs[3][0] and "75 minutes" in bs[4][0] and "previous session" in bs[5][0]
        ok = ok and M.favour("PUT") == 1.0 and M.favour("CALL") == -1.0 and M.pct(None).strip() == "-" and M.pct(0.254).strip() == "25"
        return ok, "a group's rupees, stops and days; band and half-hour edges; the comparison with 10:00 on the same day and side; the place of 10:00"
    cell("T", t)

    def r():
        keep = (M.WEEKS, CS.OUT_DIR, M.M.R.OUT_DIR, M.DEFINITION_SHA256)
        meta, data, ps, cyc, packed = TP.built("back")
        store = {"version": "x", "symbol": "NIFTY", "rates": [[a, b, str(v)] for (a, b), v in RATES.items()],
                 "positions": ps + [dict(ps[0], method="WALL", short=str(Dec(ps[0]["short"]) - 50))]}

        def said(b):
            with contextlib.redirect_stdout(io.StringIO()) as out:
                good = M.checks("NIFTY", b)
            return good, out.getvalue()
        ok = True
        try:
            M.WEEKS = 1
            with tempfile.TemporaryDirectory() as tmp:
                CS.write_week(packed, tmp)
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    b = M.build("NIFTY", store, tmp)
                    M.report_index("NIFTY", b["sales"], b["skipped"])
                text = out.getvalue()
                ok = ok and len(b["sales"]) == 276 and b["weeks"] == b["weeks_wanted"] == 1 and b["checkpoints"] == 138 and b["stored"] == (4, 4) and not b["skipped"]
                ok = ok and all(x in text for x in ("1. BY THE CLOCK", "2. BY HALF HOUR", "3. BY WHAT THE INDEX HAD DONE", "276 sales on 2 days; left out: none", "place ", " of 69 start times",
                                                    "   09:20 ", "   15:00 ", "14:30 to 15:00", "WITH", "2 left"))
                at10 = sum(x["rupees"] for x in b["sales"] if x["hm"] == time(10, 0))
                ok = ok and f"10:00 made {M.n0(at10).strip()}: place" in text and text.count(" | ") > 100
                good, tx = said(b)
                ok = ok and good and tx.count("YES") == 5 and "to the rupee (4 of 4): YES" in tx and "1 of 1 weeks on file: YES" in tx
                first = next(i for i, x in enumerate(b["sales"]) if x["ts"] == E1 and x["side"] == "PUT")
                bent = b["sales"][:first] + [dict(b["sales"][first], rupees=b["sales"][first]["rupees"] + 1)] + b["sales"][first + 1:]
                ok = ok and M.stored_check("NIFTY", store, bent) == (3, 4) and M.stored_check("NIFTY", store, b["sales"][:first] + b["sales"][first + 1:]) == (3, 4)
                for key, val in (("exit_reason", "PLANNED_EXIT"), ("exit_ts", T1.at(D3, 13, 30)), ("short", Dec(1)), ("long", Dec(1))):
                    ok = ok and M.stored_check("NIFTY", store, b["sales"][:first] + [dict(b["sales"][first], **{key: val})] + b["sales"][first + 1:]) == (3, 4)
                row0 = ps[0]["path"][0]
                late = dict(ps[0], path=[[row0[0], row0[1], None, None, None, None, row0[6]]] + ps[0]["path"][1:])      # opened a checkpoint late: not compared
                ok = ok and M.stored_check("NIFTY", dict(store, positions=store["positions"] + [late]), b["sales"]) == (4, 4)
                for bad, word in ((dict(b, stored=(3, 4)), "(3 of 4): NO"), (dict(b, stored=(0, 0)), "(0 of 0): NO"), (dict(b, weeks=0), "0 of 1 weeks on file: NO"),
                                  (dict(b, sales=b["sales"] + [dict(b["sales"][0], hm=time(9, 15), ts=T1.at(D1, 9, 15))], checkpoints=138.5), "before expiry day: NO"),
                                  (dict(b, sales=b["sales"] + [dict(b["sales"][0], hm=time(15, 5), ts=T1.at(D1, 15, 5))], checkpoints=138.5), "before expiry day: NO"),
                                  (dict(b, sales=b["sales"] + [dict(b["sales"][0], left=0, ts=T1.at(D3, 9, 20), day=D3)], checkpoints=138.5), "before expiry day: NO"),
                                  (dict(b, sales=b["sales"][1:]), "counted as left out: NO"), (dict(b, checkpoints=139), "counted as left out: NO"),
                                  (dict(b, sales=b["sales"][1:] + b["sales"][-1:]), "sold twice: NO")):
                    good, tx = said(bad)
                    ok = ok and not good and word in tx and tx.count("NO") == 1
                M.WEEKS = 2
                ok = ok and not said(b)[0] and "weeks on file: NO" in said(b)[1]
                M.WEEKS = 1
                # the previous close goes from one stored week to the next, and not across a week that is not on file
                CS.write_week(dict(packed, expiry="2026-09-10"), tmp)
                CS.write_week(dict(packed, expiry="2026-09-24"), tmp)
                more = dict(store, positions=ps + [dict(p, week=w) for w in ("2026-09-10", "2026-09-17", "2026-09-24") for p in ps])
                with contextlib.redirect_stdout(io.StringIO()):
                    b2 = M.build("NIFTY", more, tmp)
                d1 = lambda w: {x["pc"] for x in b2["sales"] if x["week"] == w and x["day"] == D1}  # noqa: E731
                ok = ok and (b2["weeks"], b2["weeks_wanted"], b2["checkpoints"]) == (3, 4, 414) and d1(TC.EXP) == {None} and d1("2026-09-10") == {"WITH", "AGAINST"} and d1("2026-09-24") == {None}
                ok = ok and len(b2["sales"]) == 3 * 276 and not said(b2)[0]
                with tempfile.TemporaryDirectory() as empty, contextlib.redirect_stdout(io.StringIO()):
                    b3 = M.build("NIFTY", store, empty)
                ok = ok and b3["weeks"] == 0 and b3["sales"] == [] and b3["stored"] == (0, 4) and not said(b3)[0]
            # end to end, both indices, from files
            with tempfile.TemporaryDirectory() as tmp:
                os.makedirs(os.path.join(tmp, "s1"))
                for sym in ("NIFTY", "SENSEX"):
                    CS.write_week(dict(packed, symbol=sym), tmp)
                    with open(os.path.join(tmp, "s1", f"S1-paths-{sym}.json"), "w", encoding="utf-8") as fh:
                        json.dump(dict(store, symbol=sym, positions=[dict(p, symbol=sym) for p in store["positions"]]), fh)
                CS.OUT_DIR, M.M.R.OUT_DIR = tmp, os.path.join(tmp, "s1")
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = M.main()
                text = out.getvalue()
                ok = ok and code == 0 and "all checks pass" in text and "BOTH INDICES TOGETHER" in text and "Definition sha256 matches" in text and text.count("1. BY THE CLOCK") == 2
                ok = ok and f"10:00 made {M.n0(2 * at10).strip()}: place" in text
                for sym in ("NIFTY", "SENSEX"):
                    with open(os.path.join(tmp, "s1", f"ET1-{sym}-sales.csv"), encoding="utf-8") as fh:
                        lines = fh.read().splitlines()
                    ok = ok and len(lines) == 277 and lines[0] == "symbol,week,day,left,hm,side,short,long,credit,exit_ts,exit_reason,rupees,move,moved,back_day,back_week,c45,c75,pc" and len(lines[1].split(",")) == 19 and lines[1].startswith(f"{sym},{TC.EXP},{D1.isoformat()},2,09:20:00,PUT,")
                M.WEEKS = 2
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = M.main()
                ok = ok and code == 1 and "A CHECK FAILED" in out.getvalue()
                M.WEEKS = 1
                M.DEFINITION_SHA256 = "0" * 64
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = M.main()
                ok = ok and code == 1 and "DOES NOT MATCH" in out.getvalue() and "BY THE CLOCK" not in out.getvalue()
        finally:
            M.WEEKS, CS.OUT_DIR, M.M.R.OUT_DIR, M.DEFINITION_SHA256 = keep
        ok = ok and M.WEEKS == 13
        return ok, "the map runs from files, end to end; its sale at a stored entry is the stored position; each check says NO when its rule is broken"
    cell("R", r)
    return res


MUTANTS = [
    ("a sale on expiry day", "            if d >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "            if d > xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "S"),
    ("sales from 09:15", "SELL_FROM, SELL_UNTIL = time(9, 20), time(15, 0)", "SELL_FROM, SELL_UNTIL = time(9, 15), time(15, 0)", "S"),
    ("sales to 15:30", "SELL_FROM, SELL_UNTIL = time(9, 20), time(15, 0)", "SELL_FROM, SELL_UNTIL = time(9, 20), time(15, 30)", "S"),
    ("no sale at 15:00 itself", "            if d >= xd or not (SELL_FROM <= t.time() <= SELL_UNTIL):", "            if d >= xd or not (SELL_FROM <= t.time() < SELL_UNTIL):", "S"),
    ("a checkpoint with no run is counted once", '                skipped["no stored run"] += len(SIDES)', '                skipped["no stored run"] += 1', "S"),
    ("a side with no spread ends the checkpoint", '                    skipped["no spread could be sold"] += 1\n                    continue', '                    skipped["no spread could be sold"] += 1\n                    break', "S"),
    ("a sale that cannot be closed is kept", '                    skipped["sold but could not be closed"] += 1\n                    continue', '                    skipped["sold but could not be closed"] += 1', "S"),
    ("a sale that cannot be closed is not counted", '                    skipped["sold but could not be closed"] += 1\n                    continue', "                    continue", "S"),
    ("the move since the open has the put's sign for calls", '                    "moved": None if move is None else f * (spot - first) / spot / move,', '                    "moved": None if move is None else (spot - first) / spot / move,', "S"),
    ("the move since the open is in per cent, not day's moves", '                    "moved": None if move is None else f * (spot - first) / spot / move,', '                    "moved": None if move is None else f * (spot - first) / spot * 100,', "S"),
    ("the move since the open is from the previous close", '                    "moved": None if move is None else f * (spot - first) / spot / move,', '                    "moved": None if move is None else f * (spot - (before or first)) / spot / move,', "S"),
    ("calls are measured back from the day's high", '                    "back_day": None if move is None else ((hi - spot) if side == "PUT" else (spot - lo)) / spot / move,', '                    "back_day": None if move is None else (hi - spot) / spot / move,', "S"),
    ("puts are measured back from the day's low", '                    "back_day": None if move is None else ((hi - spot) if side == "PUT" else (spot - lo)) / spot / move,', '                    "back_day": None if move is None else (spot - lo) / spot / move,', "S"),
    ("the week's extreme is the day's", '                    "back_week": None if move is None else ((wk_hi - spot) if side == "PUT" else (spot - wk_lo)) / spot / move,', '                    "back_week": None if move is None else ((hi - spot) if side == "PUT" else (spot - lo)) / spot / move,', "S"),
    ("the week's extreme forgets the days before", "                wk_hi, wk_lo = (spot, spot) if wk_hi is None else (max(wk_hi, spot), min(wk_lo, spot))", "                wk_hi, wk_lo = hi, lo", "S"),
    ("the day's extreme leaves out the points before 09:20", "                hi, lo = (spot, spot) if hi is None else (max(hi, spot), min(lo, spot))", "                hi, lo = (spot, spot) if hi is None or t.time() <= SELL_FROM else (max(hi, spot), min(lo, spot))", "S"),
    ("the day's open is the 09:20 point", "                first = spot if first is None else first", "                first = spot if first is None or t.time() <= SELL_FROM else first", "S"),
    ("the first 45 minutes are read at the latest point", "                p45 = spot if t.time() == C45 else p45", "                p45 = spot if t.time() >= C45 else p45", "S"),
    ("the first 75 minutes end at 10:15", "C45, C75 = time(10, 0), time(10, 30)", "C45, C75 = time(10, 0), time(10, 15)", "S"),
    ("the first 45 minutes end at 09:45", "C45, C75 = time(10, 0), time(10, 30)", "C45, C75 = time(9, 45), time(10, 30)", "S"),
    ("the 75-minute reading uses the 45-minute point", '                    "c75": with_or_against(side, p75, first),', '                    "c75": with_or_against(side, p45, first),', "S"),
    ("the previous close is the day's own open", '                    "pc": with_or_against(side, spot, before)})', '                    "pc": with_or_against(side, spot, first)})', "S"),
    ("the previous close moves within the day", '                    "pc": with_or_against(side, spot, before)})', '                    "pc": with_or_against(side, spot, last)})', "S"),
    ("the close carried forward is the day's open", "                last = spot\n", "                last = first\n", "S"),
    ("WITH and AGAINST are swapped", '    return "WITH" if favour(side) * (now - then) > 0 else "AGAINST"', '    return "WITH" if favour(side) * (now - then) < 0 else "AGAINST"', "S"),
    ("a call is favoured by a rise", '    return 1.0 if side == "PUT" else -1.0', "    return 1.0", "S"),
    ("no change counts as AGAINST", "    if now is None or then is None or now == then:", "    if now is None or then is None:", "S"),
    ("sessions left counts the expiry day", '"day": d, "left": week.left(d), "hm": t.time()', '"day": d, "left": week.left(d) + 1, "hm": t.time()', "S"),
    ("the sale records the long strike as the short", '"short": choice["pick"]["short"], "long": choice["pick"]["long"]', '"short": choice["pick"]["long"], "long": choice["pick"]["long"]', "S"),
    ("the sale records the price to close as its credit", '"credit": r["credit_quoted"], "exit_ts"', '"credit": r["cost_quoted"], "exit_ts"', "S"),
    ("the share stopped counts the harvests", '            "stopped": (sum(1 for r in g if r["exit_reason"] == "RISK_EXIT") / len(g)) if g else None,', '            "stopped": (sum(1 for r in g if r["exit_reason"] == "HARVEST") / len(g)) if g else None,', "T"),
    ("the share harvested counts every close", '            "harvested": (sum(1 for r in g if r["exit_reason"] == "HARVEST") / len(g)) if g else None,', '            "harvested": (sum(1 for r in g if r["exit_reason"] != "RISK_EXIT") / len(g)) if g else None,', "T"),
    ("a day that made nothing counts as a day above zero", '"days_up": sum(1 for v in days.values() if v > 0)}', '"days_up": sum(1 for v in days.values() if v >= 0)}', "T"),
    ("days are counted as sales", '            "days": len(days), "days_up"', '            "days": len(g), "days_up"', "T"),
    ("days above zero are counted sale by sale", "        days[r[\"day\"]] = days.get(r[\"day\"], ZERO) + r[\"rupees\"]", "        days[(r[\"day\"], r[\"side\"], r[\"hm\"])] = r[\"rupees\"]", "T"),
    ("a band takes in its upper edge", "    return next(b for b in bands if (b[0] is None or x >= b[0]) and (b[1] is None or x < b[1]))", "    return next(b for b in bands if (b[0] is None or x >= b[0]) and (b[1] is None or x <= b[1]))", "T"),
    ("a half hour starts after its first checkpoint", "    return max(b for b in BLOCKS if b <= hm)", "    return max((b for b in BLOCKS if b < hm), default=BLOCKS[0])", "T"),
    ("the comparison with 10:00 is the other way round", '    d = [r["rupees"] - ref[(r["day"], r["side"])] for r in sales', '    d = [ref[(r["day"], r["side"])] - r["rupees"] for r in sales', "T"),
    ("a tie with 10:00 counts as better", '"better": (sum(1 for x in d if x > 0) / len(d)) if d else None}', '"better": (sum(1 for x in d if x >= 0) / len(d)) if d else None}', "T"),
    ("the comparison clock is 10:05", "REF = time(10, 0) ", "REF = time(10, 5) ", "T"),
    ("the place of 10:00 counts ties above it", '"place": None if mine is None else 1 + sum(1 for x in tot if x > mine),', '"place": None if mine is None else 1 + sum(1 for x in tot if x >= mine),', "T"),
    ("best and worst start times are swapped", "    tot = sorted((c[\"rupees\"] for _, c, _ in rows), reverse=True)", "    tot = sorted(c[\"rupees\"] for _, c, _ in rows)", "T"),
    ("the middle half is the upper half", '            "upper": q(0.25) if tot else None, "lower": q(0.75) if tot else None}', '            "upper": q(0.0) if tot else None, "lower": q(0.5) if tot else None}', "T"),
    ("the start times are not in order", '    return [[hm, cell([r for r in sales if r["hm"] == hm]), paired(sales, hm)] for hm in sorted({r["hm"] for r in sales})]', '    return [[hm, cell([r for r in sales if r["hm"] == hm]), paired(sales, hm)] for hm in sorted({r["hm"] for r in sales}, reverse=True)]', "T"),
    ("the day's extreme table reads the week's", '[r for r in sales if band_of(r["back_day"], BACK) == b]', '[r for r in sales if band_of(r["back_week"], BACK) == b]', "T"),
    ("the move table reads the day's extreme", '[r for r in sales if band_of(r["moved"], MOVED) == b]', '[r for r in sales if band_of(r["back_day"], MOVED) == b]', "T"),
    ("WITH holds the sales that were AGAINST", '        out.append((head, [(lab, [r for r in sales if r[key] == lab]) for lab in ("WITH", "AGAINST")]))', '        out.append((head, [(lab, [r for r in sales if r[key] is not None and r[key] != lab]) for lab in ("WITH", "AGAINST")]))', "T"),
    ("the 75-minute table reads the 45-minute state", '("c75", "the first 75 minutes of the day (sales from 10:30)")', '("c45", "the first 75 minutes of the day (sales from 10:30)")', "T"),
    ("the stored check passes anything", "WEEKS and equal == of and of > 0 and hours and counted and once", "WEEKS and of > 0 and hours and counted and once", "R"),
    ("the stored check passes with nothing compared", "WEEKS and equal == of and of > 0 and hours and counted and once", "WEEKS and equal == of and hours and counted and once", "R"),
    ("the hours are not checked", "WEEKS and equal == of and of > 0 and hours and counted and once", "WEEKS and equal == of and of > 0 and counted and once", "R"),
    ("the count of checkpoints is not checked", "WEEKS and equal == of and of > 0 and hours and counted and once", "WEEKS and equal == of and of > 0 and hours and once", "R"),
    ("a checkpoint sold twice goes unseen", "WEEKS and equal == of and of > 0 and hours and counted and once", "WEEKS and equal == of and of > 0 and hours and counted", "R"),
    ("a week not on file goes unseen", '    ok = b["weeks"] == b["weeks_wanted"] == WEEKS and equal == of', "    ok = equal == of", "R"),
    ("a sale at 15:05 passes the hours check", "    hours = all(SELL_FROM <= r[\"hm\"] <= SELL_UNTIL and r[\"left\"] >= 1", "    hours = all(SELL_FROM <= r[\"hm\"] and r[\"left\"] >= 1", "R"),
    ("a sale on expiry day passes the hours check", "    hours = all(SELL_FROM <= r[\"hm\"] <= SELL_UNTIL and r[\"left\"] >= 1", "    hours = all(SELL_FROM <= r[\"hm\"] <= SELL_UNTIL and r[\"left\"] >= 0", "R"),
    ("the stored check compares the strikes only", '(s["short"], s["long"], s["exit_ts"], s["exit_reason"], s["rupees"]) == (Decimal(p["short"]), Decimal(p["long"]), r["exit_ts"], r["exit_reason"], r["rupees"])', '(s["short"], s["long"]) == (Decimal(p["short"]), Decimal(p["long"]))', "R"),
    ("the stored check leaves out the strikes", '(s["short"], s["long"], s["exit_ts"], s["exit_reason"], s["rupees"]) == (Decimal(p["short"]), Decimal(p["long"]), r["exit_ts"], r["exit_reason"], r["rupees"])', '(s["exit_ts"], s["exit_reason"], s["rupees"]) == (r["exit_ts"], r["exit_reason"], r["rupees"])', "R"),
    ("the stored check takes in the wall positions", '        if p["method"] != "DELTA-0.30":\n            continue\n        r = M.manage', '        if False:\n            continue\n        r = M.manage', "R"),
    ("the stored check takes in a position that opened late", '        if r["status"] != "CLOSED" or r["entry_ts"] != datetime.fromisoformat(p["entry_ts"]):', '        if r["status"] != "CLOSED":', "R"),
    ("the stored positions are managed at three quarters", "HARVEST = S.HARVEST", 'HARVEST = "H75"', "R"),
    ("the previous close is not carried to the next week", '        sales, skipped, last = sales_of(week, rates, positions[0]["exchange"], last)', '        sales, skipped, last = sales_of(week, rates, positions[0]["exchange"], None)', "R"),
    ("the previous close is carried over a week that is not on file", "            last = None\n            continue", "            continue", "R"),
    ("the checkpoints counted take in expiry day", "        b[\"checkpoints\"] += sum(1 for c in week.cycles if c[\"cycle_ts\"].date() < week.days[-1] and SELL_FROM", "        b[\"checkpoints\"] += sum(1 for c in week.cycles if SELL_FROM", "R"),
    ("a failed check still returns success", "    return 0 if ok_all else 1\n\n\nif __name__", "    return 0\n\n\nif __name__", "R"),
    ("the run goes on with another definition", "    if got != DEFINITION_SHA256:\n        return 1", "    if got != DEFINITION_SHA256:\n        pass", "R"),
    ("the ledger leaves out the states", '"rupees", "move", "moved", "back_day", "back_week", "c45", "c75", "pc")', '"rupees")', "R"),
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
        mod.__file__ = str(REPO / "run_et1.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"ET1 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
