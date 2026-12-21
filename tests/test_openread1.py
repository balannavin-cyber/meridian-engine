#!/usr/bin/env python3
"""OPEN-READ-1: four families read together over 09:15 to 09:55.

Rule 0 -- what each cell would catch:
  R1  a change smaller than the window's own step counts; three rows are enough; a family votes the wrong way round
      (gamma, pin, wall by colour, futures built or closed, breadth); a silent part is read as a vote
  R2  the score, the groups, D, "too few", the verdict's table or the shuffles depart from the definition
  R3  a row from before 09:15 or after 09:55 is used; a row stored after 10:00 is used; another expiry's pin and
      walls are used; a reserved day is read; the wall's open interest is read on the wrong leg; a column is aliased t
"""
from __future__ import annotations

import re
import sys
import types
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
import run_openread1 as S  # noqa: E402

SRC = (REPO / "run_openread1.py").read_text(encoding="utf-8")


def cyc(pin, spot, pw=100.0, cw=200.0):
    return {"pin": pin, "spot": spot, "pw": pw, "cw": cw}


def cells(M=S):
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except SystemExit as ex:
            ok, note = False, f"exited: {ex}"
        except Exception as ex:  # a mutant may raise
            ok, note = False, f"raised {type(ex).__name__}: {ex}"
        res.append((name, bool(ok), note))

    def r1():
        mv = M.moved
        ok = (mv([1, 2, 3, 10]) == 1 and mv([10, 9, 8, 1]) == -1 and mv([1, 5, 1, 5, 2]) == 0     # net 1 against a step of 4
              and mv([1, 2, 3]) is None and mv([]) is None and mv([5, 5, 5, 5]) == 0
              and mv([0, 2, 4, 2]) == 0)                                                           # net equal to the step is no change
        g = M.gamma_vote
        ok = ok and (g(["NEG", "NEG"]) == "CARRIES" and g(["POS", "NEG", "NEG"]) == "CARRIES" and g(["POS", "POS"]) == "FADES"
                     and g(["NEG", "POS"]) is None and g(["NEG", "POS", "NEG"]) is None and g([]) is None and g(["UNKNOWN"]) is None
                     and g(["UNKNOWN", "NEG"]) == "CARRIES")
        away = [cyc(150, 151), cyc(150, 152), cyc(150, 153), cyc(150, 160)]
        near = list(reversed([dict(x) for x in away]))
        ok = ok and M.pin_vote(away) == "CARRIES" and M.pin_vote(near) == "FADES"
        ok = ok and M.pin_vote(away[:3]) is None and M.pin_vote([cyc(150, 151), cyc(150, 152), cyc(150, 153), cyc(155, 160)]) is None
        ok = ok and M.pin_vote([cyc(150, 149), cyc(150, 148), cyc(150, 147), cyc(150, 140)]) == "CARRIES"    # away below counts too
        same = [cyc(150, 151)] * 4
        up, dn = [10, 11, 12, 20], [20, 12, 11, 10]
        w = M.wall_vote
        ok = ok and (w("GREEN", same, dn) == "CARRIES" and w("GREEN", same, up) == "FADES" and w("RED", same, dn) == "CARRIES" and w("RED", same, up) == "FADES"
                     and w("GREEN", same, [10, 10, 10, 10]) is None and w("GREEN", same, []) is None and w("NONE", same, dn) is None)
        cw_up = [cyc(150, 151, cw=200.0), cyc(150, 151, cw=250.0)]
        pw_up = [cyc(150, 151, pw=100.0), cyc(150, 151, pw=120.0)]
        ok = ok and w("GREEN", cw_up, up) == "CARRIES" and w("GREEN", list(reversed(cw_up)), dn) == "FADES"      # the strike's move wins over open interest
        ok = ok and w("RED", pw_up, dn) == "FADES" and w("RED", list(reversed(pw_up)), up) == "CARRIES"
        ok = ok and w("RED", cw_up, []) is None and M.wall_ahead("GREEN", cw_up) == (200.0, 250.0) and M.wall_ahead("RED", cw_up) == (100.0, 100.0)
        j = M.join_parts
        ok = ok and (j(["CARRIES", None]) == "CARRIES" and j([None, "FADES"]) == "FADES" and j(["CARRIES", "FADES"]) is None and j([None, None]) is None
                     and j(["CARRIES", "CARRIES"]) == "CARRIES")
        f = M.futures_vote
        ok = ok and (f("GREEN", "LONG_BUILD", 1) == "CARRIES" and f("GREEN", "LONG_BUILD", 0) == "CARRIES" and f("GREEN", "LONG_BUILD", -1) is None
                     and f("GREEN", "SHORT_BUILD", -1) == "FADES" and f("GREEN", "SHORT_BUILD", 0) == "FADES" and f("GREEN", "SHORT_BUILD", 1) is None
                     and f("RED", "SHORT_BUILD", -1) == "CARRIES" and f("RED", "SHORT_BUILD", 1) is None and f("RED", "LONG_BUILD", 1) == "FADES"
                     and f("GREEN", "SHORT_COVER", 1) == "CARRIES" and f("GREEN", "SHORT_COVER", 0) is None
                     and f("GREEN", "LONG_UNWIND", -1) == "FADES" and f("GREEN", "LONG_UNWIND", 0) is None
                     and f("RED", "LONG_UNWIND", -1) == "CARRIES" and f("RED", "SHORT_COVER", 1) == "FADES"
                     and f("GREEN", "UNKNOWN", 1) is None and f("GREEN", "LONG_BUILD", None) is None and f("NONE", "LONG_BUILD", 1) is None)
        b = M.breadth_vote
        ok = ok and (b("GREEN", up) == "CARRIES" and b("GREEN", dn) == "FADES" and b("RED", dn) == "CARRIES" and b("RED", up) == "FADES"
                     and b("GREEN", [1, 2, 3]) is None and b("GREEN", [5, 5, 5, 5]) is None)
        return ok, "the size rule; gamma, pin, wall, futures and breadth each vote the right way and stay silent when they should"
    cell("R1", r1)

    def r2():
        ok = (M.score_of({"gamma": "CARRIES", "structure": "FADES", "futures": None, "breadth": "CARRIES"}) == 1
              and M.score_of({"gamma": "FADES", "structure": "FADES", "futures": None, "breadth": None}) == -2
              and M.group_of(1) == "CARRY" and M.group_of(4) == "CARRY" and M.group_of(0) == "NO READ" and M.group_of(-1) == "FADE")
        d = M.d_of([("CARRY", 300.0)] * 8 + [("FADE", 100.0)] * 8 + [("NO READ", 999.0)] * 3)
        ok = ok and d["D"] == 200.0 and d["few"] is False and d["n"] == {"CARRY": 8, "FADE": 8, "NO READ": 3}
        ok = ok and M.d_of([("CARRY", 1.0)] * 7 + [("FADE", 1.0)] * 9)["few"] is True and M.d_of([("CARRY", 1.0)] * 9 + [("FADE", 1.0)] * 7)["few"] is True
        ok = ok and M.d_of([("CARRY", 1.0)])["D"] is None

        def c(dv, few=False):
            return {"D": dv, "few": few}
        v = M.verdict
        ok = ok and (v({"N": c(1), "S": c(1)}, 10.0, 5.0) == "READS" and v({"N": c(1), "S": c(1)}, 5.0, 5.0) == "MIXED"
                     and v({"N": c(1), "S": c(0)}, 10.0, 5.0) == "MIXED" and v({"N": c(0), "S": c(-1)}, 10.0, 5.0) == "DOES NOT READ"
                     and v({"N": c(1), "S": c(1, True)}, 10.0, 5.0) == "MIXED" and v({"N": c(-1), "S": c(-1, True)}, 10.0, 5.0) == "MIXED"
                     and v({"N": c(1), "S": c(1)}, None, 5.0) == "MIXED")
        a = {"NIFTY": [("CARRY", 1000.0)] * 10 + [("FADE", 0.0)] * 10, "SENSEX": [("CARRY", 7.0)] * 12 + [("FADE", 3.0)] * 9 + [("NO READ", 50.0)] * 4}
        s1 = M.shuffled(a)
        ok = ok and len(s1) == M.SHUFFLES == 2000 and s1 == M.shuffled(a) and M.SEED == 20261221 and len(set(s1)) > 5 and M.LINE == 95 and M.MIN_GROUP == 8
        b = {"NIFTY": [("CARRY", 500.0)] * 20, "SENSEX": [("CARRY", 0.0)] * 20 + [("FADE", 0.0)] * 20}
        ok = ok and all(abs(x - 250.0) < 1e-9 for x in M.shuffled(b, shuffles=40))                      # labels stay inside their index
        return ok, "score, groups, D, too few under 8, the verdict's table, 2,000 repeatable shuffles within each index"
    cell("R2", r2)

    def r3():
        day, wk = "2026-09-01", "2026-09-03"
        ts = lambda hm, d=day: f"{d}T{hm}:00+05:30"
        seen = []

        def db(extra_cycles=(), oi_rows=None, fut_ex="2026-09-24"):
            def read(q):
                seen.append(q)
                if "market_spot_snapshots" in q:
                    return [{"ts": ts(h), "spot": v} for h, v in (("09:10", 90.0), ("09:15", 151.0), ("09:25", 152.0), ("09:35", 153.0), ("09:50", 160.0), ("09:58", 500.0))]
                if "gex_cycle_history" in q:
                    base = [{"ts": ts(h), "created_at": ts(c), "expiry": wk, "pin": 150, "pw": 100, "cw": 200}
                            for h, c in (("09:15", "09:21"), ("09:25", "09:31"), ("09:35", "09:41"), ("09:50", "09:56"))]
                    return base + list(extra_cycles)
                if "gex_strike_v2" in q:
                    return [{"run_id": "a", "net": -50.0, "absnet": 100.0, "stored": ts("09:21")}, {"run_id": "b", "net": -60.0, "absnet": 100.0, "stored": ts("09:56")},
                            {"run_id": "c", "net": 90.0, "absnet": 100.0, "stored": ts("10:01")}, {"run_id": "x", "net": 90.0, "absnet": 100.0, "stored": ts("09:30")}, {"run_id": "n", "net": 90.0, "absnet": 100.0, "stored": None}]
                if "gex_run_v2" in q:
                    return [{"run_id": "a", "ts": ts("09:15"), "expiry": wk}, {"run_id": "b", "ts": ts("09:50"), "expiry": wk}, {"run_id": "c", "ts": ts("09:55"), "expiry": wk}, {"run_id": "n", "ts": ts("09:30"), "expiry": wk},
                            {"run_id": "x", "ts": ts("09:20"), "expiry": "2026-09-10"}]
                if "index_futures_snapshots" in q:
                    return ([{"ts": ts(h), "created_at": ts(h), "e": fut_ex, "b": v} for h, v in (("09:15", 0.10), ("09:25", 0.11), ("09:35", 0.12), ("09:50", 0.30))]
                            + [{"ts": ts("09:55"), "created_at": ts("10:02"), "e": fut_ex, "b": -9.0}, {"ts": ts("09:20"), "created_at": ts("09:20"), "e": "2026-10-29", "b": 5.0}])
                if "market_breadth_intraday" in q:
                    return [{"ts": ts(h), "adv": a, "dec": 100} for h, a in (("09:15", 900), ("09:20", 100), ("09:30", 110), ("09:40", 120), ("09:55", 300))]
                if "option_chain_snapshots" in q:
                    return oi_rows if oi_rows is not None else [{"ts": ts(h), "stored": ts(h), "oi": v} for h, v in (("09:15", 50), ("09:25", 49), ("09:35", 48), ("09:50", 20))] + [
                        {"ts": ts("09:55"), "stored": ts("10:03"), "oi": 9999}]
                raise AssertionError("unexpected query: " + q[:80])
            return read
        e = {"day": day, "week": wk, "left": 2, "colour": "GREEN", "put": {"rupees": 100.0}, "call": {"rupees": -40.0}}
        sheet = [{"week": wk, "sessions_left": "2", "fut_state": "LONG_BUILD", "fut_contract": "2026-09-24"}]
        o = M.gather("NIFTY", [e], sheet, db())[date(2026, 9, 1)]
        ok = (len(o["cycles"]) == 4 and [c["spot"] for c in o["cycles"]] == [151.0, 152.0, 153.0, 160.0] and o["signs"] == ["NEG", "NEG"]
              and o["basis"] == [0.10, 0.11, 0.12, 0.30] and o["breadth"] == [0.0, 10.0, 20.0, 200.0] and o["oi"] == [50.0, 49.0, 48.0, 20.0]
              and o["fut_state"] == "LONG_BUILD" and o["late"] == 4)
        v = M.votes_of(e, o)
        ok = ok and v == {"gamma": "CARRIES", "structure": "CARRIES", "futures": "CARRIES", "breadth": "CARRIES"}
        ok = ok and all(not re.search(r"\bas\s+t\b", q, re.I) for q in seen)
        oiq = [q for q in seen if "option_chain_snapshots" in q]
        ok = ok and len(oiq) == 1 and "strike = 200.0" in oiq[0] and "option_type <> 'PE'" in oiq[0] and f"expiry_date = '{wk}'" in oiq[0] \
            and "'2026-09-01 09:15:00+05:30'" in oiq[0] and "'2026-09-01 09:55:00+05:30'" in oiq[0]
        ok = ok and all("09:15:00" in q and "09:55:00" in q for q in seen if "option_chain_snapshots" not in q and "gex_strike_v2" not in q)
        # a red candle reads the put wall, on the put leg
        seen.clear()
        M.gather("NIFTY", [dict(e, colour="RED")], sheet, db())
        oiq = [q for q in seen if "option_chain_snapshots" in q]
        ok = ok and len(oiq) == 1 and "strike = 100.0" in oiq[0] and "option_type = 'PE'" in oiq[0]
        # rows outside the window, stored late, or of another expiry are not used; a wall that moved needs no open interest
        extra = [{"ts": ts("09:10"), "created_at": ts("09:12"), "expiry": wk, "pin": 999, "pw": 1, "cw": 999},
                 {"ts": ts("09:58"), "created_at": ts("09:59"), "expiry": wk, "pin": 999, "pw": 1, "cw": 999},
                 {"ts": ts("09:40"), "created_at": ts("10:05"), "expiry": wk, "pin": 999, "pw": 1, "cw": 999},
                 {"ts": ts("09:45"), "created_at": ts("09:46"), "expiry": "2026-09-10", "pin": 999, "pw": 1, "cw": 999}]
        o2 = M.gather("NIFTY", [e], sheet, db(extra_cycles=extra))[date(2026, 9, 1)]
        ok = ok and len(o2["cycles"]) == 4 and all(c["pin"] == 150 for c in o2["cycles"]) and o2["late"] == 5
        seen.clear()
        moved_wall = [{"ts": ts("09:54"), "created_at": ts("09:58"), "expiry": wk, "pin": 150, "pw": 100, "cw": 250}]
        o3 = M.gather("NIFTY", [e], sheet, db(extra_cycles=moved_wall))[date(2026, 9, 1)]
        ok = ok and not [q for q in seen if "option_chain_snapshots" in q] and o3["oi"] == [] and M.wall_vote("GREEN", o3["cycles"], o3["oi"]) == "CARRIES"
        # the sheet's contract is the one whose basis is read
        o4 = M.gather("NIFTY", [e], [dict(sheet[0], fut_contract="2026-10-29")], db())[date(2026, 9, 1)]
        ok = ok and o4["basis"] == [5.0]
        for sym, bad in (("NIFTY", "2026-11-27"), ("NIFTY", "2026-12-01"), ("SENSEX", "2026-12-01")):
            try:
                M.gather(sym, [dict(e, day=bad)], sheet, db())
                ok = False
            except SystemExit:
                pass
        return ok, "only 09:15 to 09:55 rows stored by 10:00, of the entry's own expiry; the wall's leg by colour; reserved days refused"
    cell("R3", r3)
    return res


MUTANTS = [
    ("a change equal to the step counts", "    return 0 if abs(net) <= step else 1 if net > 0 else -1", "    return 0 if abs(net) < step else 1 if net > 0 else -1", "R1"),
    ("any change counts", "    return 0 if abs(net) <= step else 1 if net > 0 else -1", "    return 0 if net == 0 else 1 if net > 0 else -1", "R1"),
    ("three rows are enough", "MIN_ROWS = 4", "MIN_ROWS = 3", "R1"),
    ("negative gamma fades", '        return "CARRIES"\n    return "FADES" if all(x == "POS" for x in s) else None', '        return "FADES"\n    return "CARRIES" if all(x == "POS" for x in s) else None', "R1"),
    ("a turn to positive carries", '(s[0] == "POS" and s[-1] == "NEG")', '(s[0] == "NEG" and s[-1] == "POS")', "R1"),
    ("a mixed gamma morning fades", '    return "FADES" if all(x == "POS" for x in s) else None', '    return "FADES"', "R1"),
    ("toward the pin carries", '    return "CARRIES" if m == 1 else "FADES" if m == -1 else None\n\n\ndef wall_ahead', '    return "CARRIES" if m == -1 else "FADES" if m == 1 else None\n\n\ndef wall_ahead', "R1"),
    ("a pin that changed still votes", '    if len(c) < MIN_ROWS or float(c[0]["pin"]) != float(c[-1]["pin"]):', "    if len(c) < MIN_ROWS:", "R1"),
    ("the distance is signed", '    m = moved([abs(float(x["spot"]) - float(x["pin"])) for x in c])', '    m = moved([float(x["spot"]) - float(x["pin"]) for x in c])', "R1"),
    ("green reads the put wall", '    k = "cw" if colour == "GREEN" else "pw"', '    k = "pw" if colour == "GREEN" else "cw"', "R1"),
    ("a wall moving toward price carries", '        return "CARRIES" if (w[1] - w[0]) * DIRN[colour] > 0 else "FADES"', '        return "CARRIES" if (w[1] - w[0]) * DIRN[colour] < 0 else "FADES"', "R1"),
    ("a wall gaining open interest carries", '    return "CARRIES" if m == -1 else "FADES" if m == 1 else None\n\n\ndef join_parts', '    return "CARRIES" if m == 1 else "FADES" if m == -1 else None\n\n\ndef join_parts', "R1"),
    ("two parts that disagree still vote", '    return "CARRIES" if got == {"CARRIES"} else "FADES" if got == {"FADES"} else None', '    return "CARRIES" if "CARRIES" in got else "FADES" if "FADES" in got else None', "R1"),
    ("built with the candle carries even against the basis", "        if with_candle and b >= 0:", "        if with_candle:", "R1"),
    ("built against fades even when basis is with the candle", "        return \"FADES\" if (not with_candle and b <= 0) else None", "        return \"FADES\" if not with_candle else None", "R1"),
    ("closing counts without the basis", "        if with_candle and b == 1:", "        if with_candle and b >= 0:", "R1"),
    ("short build is read as buying", 'BUILT = {"LONG_BUILD": 1, "SHORT_BUILD": -1}', 'BUILT = {"LONG_BUILD": 1, "SHORT_BUILD": 1}', "R1"),
    ("a missing basis is no change", "    if colour not in DIRN or basis_move is None:", "    if colour not in DIRN:\n        return None\n    basis_move = basis_move or 0\n    if False:", "R1"),
    ("breadth against the candle carries", '    return "CARRIES" if m * DIRN[colour] > 0 else "FADES"', '    return "CARRIES" if m * DIRN[colour] < 0 else "FADES"', "R1"),
    ("red is up", 'DIRN = {"GREEN": 1, "RED": -1}', 'DIRN = {"GREEN": 1, "RED": 1}', "R1"),
    ("the score adds the fades", '    return sum(v == "CARRIES" for v in votes.values()) - sum(v == "FADES" for v in votes.values())', '    return sum(v == "CARRIES" for v in votes.values()) + sum(v == "FADES" for v in votes.values())', "R2"),
    ("a score of zero is a carry", '    return "CARRY" if score >= 1 else "FADE" if score <= -1 else "NO READ"', '    return "CARRY" if score >= 0 else "FADE"', "R2"),
    ("D is FADE less CARRY", 'gap["CARRY"] - gap["FADE"]}', 'gap["FADE"] - gap["CARRY"]}', "R2"),
    ("too few is under 5", "MIN_GROUP = 8", "MIN_GROUP = 5", "R2"),
    ("too few needs both groups thin", 'len(by["CARRY"]) < MIN_GROUP or len(by["FADE"]) < MIN_GROUP,', 'len(by["CARRY"]) < MIN_GROUP and len(by["FADE"]) < MIN_GROUP,', "R2"),
    ("reads at the line", "pooled_d > line:\n        return \"READS\"", "pooled_d >= line:\n        return \"READS\"", "R2"),
    ("reads on one index", "    if up == len(cells) == 2 and pooled_d", "    if up >= 1 and pooled_d", "R2"),
    ("one index against is a failure", '    return "DOES NOT READ" if down == len(cells) == 2 else "MIXED"', '    return "DOES NOT READ" if down >= 1 else "MIXED"', "R2"),
    ("a thin index counts for", '    up = sum(1 for c in cells.values() if not c["few"] and c["D"] is not None and c["D"] > 0)', '    up = sum(1 for c in cells.values() if c["D"] is not None and c["D"] > 0)', "R2"),
    ("a thin index counts against", '    down = sum(1 for c in cells.values() if not c["few"] and c["D"] is not None and c["D"] <= 0)', '    down = sum(1 for c in cells.values() if c["D"] is not None and c["D"] <= 0)', "R2"),
    ("1,000 shuffles", "SHUFFLES, SEED, LINE = 2000, 20261221, 95", "SHUFFLES, SEED, LINE = 1000, 20261221, 95", "R2"),
    ("scores are shuffled across the indices", "            rng.shuffle(groups)\n            pooled += list(zip(groups, (c for _, c in rows_by_index[sym])))\n        out.append(d_of(pooled)[\"D\"])",
     "            pooled += list(rows_by_index[sym])\n        groups = [g for g, _ in pooled]\n        rng.shuffle(groups)\n        pooled = list(zip(groups, (c for _, c in pooled)))\n        out.append(d_of(pooled)[\"D\"])", "R2"),
    ("the shuffles are not seeded", "    rng, out = random.Random(seed), []", "    rng, out = random.Random(), []", "R2"),
    ("rows to 10:00 are in the window", "W_FROM, W_TO, KNOWN_BY = time(9, 15), time(9, 55), time(10, 0)", "W_FROM, W_TO, KNOWN_BY = time(9, 15), time(10, 0), time(10, 0)", "R3"),
    ("rows from 09:00 are in the window", "W_FROM, W_TO, KNOWN_BY = time(9, 15), time(9, 55), time(10, 0)", "W_FROM, W_TO, KNOWN_BY = time(9, 0), time(9, 55), time(10, 0)", "R3"),
    ("rows stored by 10:10 are used", "W_FROM, W_TO, KNOWN_BY = time(9, 15), time(9, 55), time(10, 0)", "W_FROM, W_TO, KNOWN_BY = time(9, 15), time(9, 55), time(10, 10)", "R3"),
    ("a row with no stored time is used", "    return stored is not None and stored <= datetime.combine(day, KNOWN_BY, IST)", "    return stored is None or stored <= datetime.combine(day, KNOWN_BY, IST)", "R3"),
    ("another expiry's pin and walls are used", "            if t.date() not in out or r[\"expiry\"] != week[t.date()] or not in_window(t):", "            if t.date() not in out or not in_window(t):", "R3"),
    ("another expiry's gamma is used", "                if RS.ts(r[\"ts\"]).date() in out and r[\"expiry\"] == week[RS.ts(r[\"ts\"]).date()] and in_window(RS.ts(r[\"ts\"]))]", "                if RS.ts(r[\"ts\"]).date() in out and in_window(RS.ts(r[\"ts\"]))]", "R3"),
    ("breadth from 09:15", "BREADTH_FROM = time(9, 20)", "BREADTH_FROM = time(9, 15)", "R3"),
    ("a reserved day is read", "        RS.refuse_reserved(symbol, d)\n        if d >= end:\n            raise SystemExit(f\"REFUSED: {symbol} {d} is on or after the window end {end}\")\n", "        pass\n", "R3"),
    ("the wall's open interest is read on the other leg", '            leg = "option_type <> \'PE\'" if colour[d] == "GREEN" else "option_type = \'PE\'"', '            leg = "option_type = \'PE\'" if colour[d] == "GREEN" else "option_type <> \'PE\'"', "R3"),
    ("price after the run is used", "            before = [v for t, v in pts if t <= c[\"ts\"]]", "            before = [v for t, v in pts]", "R3"),
    ("any contract's basis is read", "        series = sorted((t, b) for t, ex, b in o[\"basis\"] if contract is None or ex == contract)", "        series = sorted((t, b) for t, ex, b in o[\"basis\"])", "R3"),
    ("a column is named t, which the reader's own wrapper uses", 'f"select ts, spot from public.market_spot_snapshots', 'f"select ts as t, spot from public.market_spot_snapshots', "R3"),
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
        mod.__file__ = str(REPO / "run_openread1.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"OPENREAD1 {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
