#!/usr/bin/env python3
"""PM-1 stage 1, part 2a: readings at a moment and the entry rules' answer before the premium test.

Rule 0 -- what each cell would catch:
  B1  the breadth row is taken from after the checkpoint, from before 09:20, or when it is stale
  B2  a reading stored after the checkpoint's end is used; a late or missing reading keeps a state
  B3  the answer differs from the frozen entry rules (run_entry_apply.classify) anywhere before the premium test
  B4  an answer is given on the expiry day; the window end is read; a moment is lost; the two gamma signs are mis-joined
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
import test_entry_apply as TA  # noqa: E402
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_entry_apply as AP  # noqa: E402
import run_entry_sheet as ES  # noqa: E402
import run_pm1_stage1a as A1  # noqa: E402
import run_pm1_stage1b as B  # noqa: E402

SRC = (REPO / "run_pm1_stage1b.py").read_text(encoding="utf-8")
IST = T1.IST
D1 = date(2026, 10, 6)


def at(hh, mm, ss=0, d=D1):
    return datetime(d.year, d.month, d.day, hh, mm, ss, tzinfo=IST)


def rec(decision, **k):
    r = {"states": {n: "POS" if n == "H1" else "ABOVE" if n == "H10" else "UNKNOWN" for n in ES.READINGS}, "decision_ts": decision.isoformat() if decision else None,
         "run_ts": at(11, 0, 4).isoformat(), "em": 150.0, "spot": 20000.0, "run_id": "r1", "gamma_r": 0.2, "realised_vol_5d": 0.1, "expected_move_pct": 0.75,
         "ret_5d_pct": -1.0, "ret_1d_pct": -0.2, "gap_pct": -0.2, "range_pos_10d": 0.2, "vix": 12.0, "vix_prev_close": 12.0, "vix_chg_pct": 0.0,
         "since_open_pct": -0.1, "fut_state": "UNKNOWN", "fut_contract": None, "fut_reading_day": None, "breadth": {"regime": "BEARISH"}, "v2_net_sign": "POS"}
    r.update(k)
    return r


def cells(mod=None) -> list:
    M = mod or B
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def b1():
        rows = [{"ts": at(9, 10), "regime": "EARLY"}, {"ts": at(10, 40), "regime": "A"}, {"ts": at(11, 4), "regime": "B"}, {"ts": at(11, 6), "regime": "C"},
                {"ts": at(11, 4, d=D1 - timedelta(days=1)), "regime": "YESTERDAY"}]
        ok = (M.breadth_at(rows, at(11, 0))["regime"] == "B" and M.breadth_at(rows, at(11, 5))["regime"] == "C" and M.breadth_at(rows, at(10, 30)) is None
              and M.breadth_at(rows, at(11, 40)) is None and M.breadth_at(rows[:1], at(9, 15)) is None and M.breadth_at(rows, at(11, 35))["regime"] == "C")
        return ok, "the latest row of the day from 09:20, at or before the checkpoint's end, no older than 30 minutes"
    cell("B1", b1)

    def b2():
        T = at(11, 0)
        ok_row = M.sheet_row("X", "w", 2, T, rec(at(11, 4, 59)))
        late_row = M.sheet_row("X", "w", 2, T, rec(at(11, 5, 1)))
        older = rec(at(10, 56), run_ts=at(10, 55, 4).isoformat())  # the run before, stored well before the checkpoint
        made = {at(11, 0): rec(at(11, 5, 30)), at(10, 55): older}  # gamma of the 11:00 run is stored half a minute too late
        ok = (M.status_of(rec(at(11, 5)), T) == "OK" and M.status_of(rec(at(11, 5, 1)), T) == "LATE" and M.status_of(rec(None), T) == "MISSING"
              and M.status_of(rec(at(11, 6), run_ts=at(11, 4, 30).isoformat()), T) == "LATE" and M.status_of(older, T, at(10, 55)) == "OK"
              and M.status_of(rec(at(11, 4), run_ts=at(11, 5, 2).isoformat()), T) == "MISSING"
              and M.newest_known(T, lambda g: made.get(g, {})) == (older, "OK", 5)
              and M.newest_known(T, lambda g: rec(g + timedelta(minutes=30), run_ts=(g + timedelta(seconds=4)).isoformat()))[1:] == ("LATE", None)
              and M.newest_known(T, lambda g: {})[1:] == ("MISSING", None) and M.newest_known(at(9, 20), lambda g: {})[1] == "MISSING"
              and M.newest_known(T, lambda g: rec(at(11, 9), run_ts=(g + timedelta(seconds=4)).isoformat()) if g > at(10, 45) else rec(at(10, 46), run_ts=at(10, 45, 4).isoformat()))[2] == 15
              and M.status_of({"left_out": "x"}, T) == "LEFT OUT" and ok_row["H10"] == "ABOVE" and ok_row["gap_pct"] == -0.2
              and late_row["H10"] == "LATE" and late_row["gap_pct"] is None and late_row["ret_5d_pct"] == -1.0
              and M.lean_stage(late_row)["answer"] == "NO TRADE" and M.lean_stage(ok_row)["answer"] == "CALL"
              and M.sheet_row("X", "w", 2, T, {"left_out": "x"})["H1"] == "LEFT OUT")
        return ok, "a reading counts only if stored by the checkpoint's end; a late one carries no state and no answer"
    cell("B2", b2)

    def b3():
        E = TA.E
        cases = [E(1), E(2, H10="BELOW"), E(3, breadth_regime="BULLISH"), E(4, breadth_regime="NEUTRAL", ret_5d_pct=0.5, range_pos_10d=0.1),
                 E(5, gap_pct=0.3, since_open_pct=0.2), E(6, H1="LEFT OUT"), E(7, read_ts=""), E(8, H10="UNKNOWN"), E(9, gap_pct=None),
                 E(10, ret_5d_pct=1.0, range_pos_10d=0.8, breadth_regime="BULLISH", gap_pct=0.2, since_open_pct=0.1), E(11, fut_state="SHORT_BUILD", breadth_regime="NEUTRAL"),
                 E(12, call_credit_pct_width=None), E(13, call_credit_pct_width=1), E(14, call_credit_pct_width=1), E(15, call_credit_pct_width=1),
                 E(16, call_credit_pct_width=0.1), E(17, ret_5d_pct=1.0, range_pos_10d=0.8, breadth_regime="BULLISH", gap_pct=-0.3, since_open_pct=-0.2)]
        n, bad = M.parity("X", cases)
        got = [M.lean_stage(c)["answer"] for c in cases]
        thin = AP.classify(cases)[15]
        ok = (n == 17 and bad == 0 and got[0] == "CALL" and got[1] == "NO TRADE" and got[9] == "PUT" and got[15] == "CALL" and thin["reason"] == "premium thin"
              and M.lean_stage(cases[2])["reason"] == "contested" and M.lean_stage(cases[4])["reason"] == "contested" and M.lean_stage(cases[3])["reason"] == "no lean"
              and M.lean_stage(cases[1])["reason"] == "not paid" and M.lean_stage(cases[16])["answer"] == "NO TRADE")
        return ok, "the same answer as the frozen entry rules on 17 built entries; a thin premium is a candidate here, flat there"
    cell("B3", b3)

    def b4():
        pl, cl, cyc = T1.setup()
        store = {"positions": [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")], "rates": [[k[0], k[1], v] for k, v in T1.TC.RATES.items()]}
        rates = {(i, e): v for i, e, v in store["rates"]}
        moms = A1.moments_of("NIFTY", store["positions"], rates)
        week, hi = store["positions"][0]["week"], T1.D3 + timedelta(days=1)
        part1 = {"rows": [{"moment": {"week": m["week"], "ts": m["ts"].isoformat()}, "board": {"net_v1_sign": "NEG"}} for m in moms]}
        late_T, once_T = sorted({m["ts"] for m in moms})[0], sorted({m["ts"] for m in moms})[2]
        late_set = {late_T - timedelta(minutes=5 * k) for k in range(4)} | {once_T}

        class Data:
            def __init__(self, symbol, lo, hi_, read, vix):
                self.runs = {(d, week): [{"run_id": f"{d}-{k}", "ts": datetime.combine(d, time(9, 15), IST) + timedelta(minutes=5 * k, seconds=4), "spot": 20000.0}
                                         for k in range(76)] for d in T1.TC.DAYS}
                self.spot = {d: [(datetime.combine(d, time(9, 15), IST), 20000.0), (datetime.combine(d, time(15, 25), IST), 20010.0)] for d in T1.TC.DAYS}
                self.closed, self.vix_run, self.vix_close, self.fut, self.v2, self.chain, self.loaded = set(), {}, {}, {}, {}, {}, []

            def bad_days(self):
                return {}

            def load_v2(self, ids, a, b):
                self.v2.update({i: {"net": 5.0, "absnet": 10.0} for i in ids})

            def load_chain(self, expiry, runs, a, b):
                self.loaded.append(len([r for r in runs if r]))

        def observe(data, d, prev, grid, expiry, chain):
            T = datetime.combine(d, grid, IST)
            run = RDs.pick_run(data.runs.get((d, expiry), []), T)
            stored = T + timedelta(minutes=30 if T in late_set else 1)
            return {"states": {n: "POS" if n == "H1" else "ABOVE" if n == "H10" else "UNKNOWN" for n in ES.READINGS}, "decision_ts": stored.isoformat(),
                    "run_ts": run["ts"].isoformat(), "run_id": run["run_id"], "em": 150.0, "spot": 20000.0, "r": 0.5, "rv": 0.1}
        import run_read1_stage0 as RD
        import run_x1_put_wall as X1
        RDs = types.SimpleNamespace(Data=Data, observe=observe, pick_run=RD.pick_run, last_run=RD.last_run, chunks=RD.chunks, rng=RD.rng, CHAIN_FROM=RD.CHAIN_FROM)
        old, oldw = sys.modules["run_read1_stage0"], X1.WINDOW_END["NIFTY"]
        sys.modules["run_read1_stage0"], X1.WINDOW_END["NIFTY"] = RDs, hi.isoformat()
        try:
            res = M.build("NIFTY", store, part1, read=lambda sql: [])
        finally:
            sys.modules["run_read1_stage0"], X1.WINDOW_END["NIFTY"] = old, oldw
        n = len({(m["week"], m["ts"]) for m in moms})
        Mm = res["moments"]
        text, rep = M.evidence(res), "\n".join(M.report(res))
        exp = [x for x in Mm.values() if x["expiry_day"]]
        ok = (n > 4 and all(g for _, g in M.checks(res, n, (1, 0))) and not all(g for _, g in M.checks(res, n + 1, (1, 0))) and not all(g for _, g in M.checks(res, n, (1, 1)))
              and Mm[(week, late_T)]["status"] == "LATE" and Mm[(week, late_T)]["v2_net_sign"] is None and sum(x["status"] == "OK" for x in Mm.values()) == n - 1
              and Mm[(week, once_T)]["status"] == "OK" and Mm[(week, once_T)]["age_min"] == 5 and Mm[(week, late_T)]["age_min"] is None
              and exp and all(x["answer"] is None for x in exp) and all(x["answer"] is not None for x in Mm.values() if not x["expiry_day"])
              and all(x["v1_net_sign"] == "NEG" for x in Mm.values()) and all(x["v2_net_sign"] == "POS" for x in Mm.values() if x["status"] == "OK")
              and not any(w in text.lower() for w in ("ihv", "final", "rupees", "stopped", "worse")) and json.loads(text)["moments"]
              and "disagree " + str(n - 1) in rep and "20000" not in rep)
        return ok, "every moment has a row; a late one has no state; none answered on expiry day; the two gamma signs joined; no outcome word"
    cell("B4", b4)
    return res


MUTANTS = [
    ("breadth is taken from after the checkpoint", '    ok = [r for r in rows if r["ts"].date() == T.date() and r["ts"].time() >= ES.BREADTH_FROM and r["ts"] <= T + FIVE]',
     '    ok = [r for r in rows if r["ts"].date() == T.date() and r["ts"].time() >= ES.BREADTH_FROM]', "B1"),
    ("a stale breadth row is used", '    return r if T - r["ts"] <= BREADTH_MAX_AGE else None', "    return r", "B1"),
    ("pre-open breadth is used", ' and r["ts"].time() >= ES.BREADTH_FROM and r["ts"] <= T + FIVE]', ' and r["ts"] <= T + FIVE]', "B1"),
    ("a reading stored after the checkpoint's end is used", '    return "LATE" if datetime.fromisoformat(rec["decision_ts"]) > T + FIVE else "OK"', '    return "OK"', "B2"),
    ("the clock runs from the reading's own stamp", '    return "LATE" if datetime.fromisoformat(rec["decision_ts"]) > T + FIVE else "OK"',
     '    return "LATE" if datetime.fromisoformat(rec["decision_ts"]) > datetime.fromisoformat(rec["run_ts"]) + FIVE else "OK"', "B2"),
    ("a run of the next window is accepted", ' or datetime.fromisoformat(rec["run_ts"]) >= g + FIVE:', ":", "B2"),
    ("no step back is taken", "    for back in range(A1.STEPS_BACK + 1):\n        g = T - back * FIVE", "    for back in range(1):\n        g = T - back * FIVE", "B2"),
    ("the read steps back four runs", "    for back in range(A1.STEPS_BACK + 1):\n        g = T - back * FIVE", "    for back in range(A1.STEPS_BACK + 2):\n        g = T - back * FIVE", "B4"),
    ("the sheet row accepts a reading stored fifteen minutes on", '"entry_ts": (T + FIVE).isoformat()}', '"entry_ts": (T + timedelta(minutes=15)).isoformat()}', "B2"),
    ("implied below realised still trades", '    if row["H10"] == "BELOW":', '    if row["H10"] == "NEVER":', "B3"),
    ("a contested lean trades", '    if out["lean"] == "CONTESTED":', '    if out["lean"] == "NEVER":', "B3"),
    ("an overturned lean trades", '    if out["standing"] == "OVERTURNED":', '    if out["standing"] == "NEVER":', "B3"),
    ("a down lean sells puts", '    return done("CALL" if out["lean"] == "DOWN" else "PUT", "premium not yet tested")', '    return done("PUT" if out["lean"] == "DOWN" else "CALL", "premium not yet tested")', "B3"),
    ("an unreadable entry gets an answer", ' or row.get("H10") not in ("ABOVE", "BELOW"):', ":", "B3"),
    ("the expiry day gets an answer", "            ans = lean_stage(row) if d.isoformat() != week else None", "            ans = lean_stage(row)", "B4"),
    ("a late reading keeps its content", '    return {}, ("LATE" if "LATE" in seen else "MISSING"), None', '    return rec, ("LATE" if "LATE" in seen else "MISSING"), None', "B4"),
    ("the earlier gamma sign is joined by week only", '    v1 = {(r["moment"]["week"], r["moment"]["ts"]): r["board"].get("net_v1_sign") for r in part1["rows"]}',
     '    v1 = {(r["moment"]["week"], "x"): r["board"].get("net_v1_sign") for r in part1["rows"]}', "B4"),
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
        m = types.ModuleType("run_pm1_stage1b_under_test")
        m.__file__ = str(REPO / "run_pm1_stage1b.py")
        exec(compile(SRC.replace(old, new), "run_pm1_stage1b.py", "exec"), m.__dict__)
        got = {n: ok for n, ok, _ in cells(m)}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(x[1] for x in res) and caught == len(MUTANTS)
    print(f"PM1-STAGE1B {'PASS' if ok else 'FAIL'} ({sum(x[1] for x in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
