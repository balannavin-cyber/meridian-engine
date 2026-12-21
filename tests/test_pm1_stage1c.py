#!/usr/bin/env python3
"""PM-1 stage 1, part 2b: the fresh spread, the premium test, the walls, skew.

Rule 0 -- what each cell would catch:
  C1  the fresh spread is not the baseline's (other strikes, the wrong legs' quotes, an unusable quote priced)
  C2  a quote run stored after the checkpoint's end is used; a run of another five-minute point is taken; no step back
  C3  the premium test differs from the frozen rules (later entries used, another count of sessions left, a thin
      premium traded); the answer is set against the position wrongly
  C4  an observation is lost; a reference stored late is used; skew or the wall change is mis-signed; an answer on the
      expiry day; the parity checks cannot fail; an outcome word reaches the file
"""
from __future__ import annotations

import json
import sys
import types
from datetime import datetime, time, timedelta
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import test_s1 as T1  # noqa: E402
import test_s2a as T2  # noqa: E402
import run_pm1_stage0 as PM  # noqa: E402
import run_pm1_stage1a as A1  # noqa: E402
import run_pm1_stage1c as S  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402

TC = T1.TC
SRC = (REPO / "run_pm1_stage1c.py").read_text(encoding="utf-8")
IST = T1.IST


def at(d, hh, mm, ss=0):
    return datetime(d.year, d.month, d.day, hh, mm, ss, tzinfo=IST)


def cells(mod=None) -> list:
    M = mod or S
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))
    world, _ = TC.world()
    entry_run = next(c["run"] for c in world[TC.D1] if c["cycle_ts"] == T1.ENTRY)
    pl, cl, cyc = T1.setup()

    def c1():
        F, T = TC.ft(entry_run)
        f = M.fresh_spreads(entry_run["rows"], entry_run["spot"], F, T)
        ps, plg = pl[0]["strike"], pl[1]["strike"]
        want = float((Dec(entry_run["rows"][(ps, "PE")]["bid"]) - Dec(entry_run["rows"][(plg, "PE")]["ask"])) / (ps - plg) * 100)
        rows = dict(entry_run["rows"])
        rows[(plg, "PE")] = dict(rows[(plg, "PE")], bid="0")
        g = M.fresh_spreads(rows, entry_run["spot"], F, T)
        ok = (f["put"]["status"] == "OK" and (f["put"]["short"], f["put"]["long"]) == (float(ps), float(plg)) and abs(f["put"]["credit_pct_width"] - want) < 1e-9
              and (f["call"]["short"], f["call"]["long"]) == (float(cl[0]["strike"]), float(cl[1]["strike"])) and f["call"]["credit_pct_width"] > 0
              and g["put"]["status"] == "NO_QUOTE" and "credit_pct_width" not in g["put"] and M.fresh_spreads(rows, entry_run["spot"], None, T)["put"]["status"] == "NO_PICK")
        return ok, "the baseline's strikes; the short's bid less the long's ask over the width; no price from an unusable quote"
    cell("C1", c1)

    def c2():
        T = at(TC.D1, 11, 0)
        mk = lambda g, stored: {"run_ts": g + timedelta(seconds=4), "stored": stored}
        table = {T: mk(T, T + timedelta(minutes=5, seconds=1)), T - timedelta(minutes=5): mk(T - timedelta(minutes=5), T - timedelta(minutes=4))}
        f, st, age = M.quote_run(T, table.get)
        runs = [{"ts": at(TC.D1, 9, 10), "run_id": "pre"}, {"ts": at(TC.D1, 9, 16), "run_id": "a"}, {"ts": at(TC.D1, 11, 0, 4), "run_id": "b"}, {"ts": at(TC.D1, 11, 2), "run_id": "b2"},
                {"ts": at(TC.D1, 11, 5), "run_id": "c"}]
        ok = (st == "OK" and age == 5 and f["run_ts"] == T - timedelta(minutes=5) + timedelta(seconds=4)
              and M.quote_run(T, {T: mk(T, T + timedelta(minutes=5))}.get)[1:] == ("OK", 0)
              and M.quote_run(T, {T: mk(T, T + timedelta(minutes=9))}.get)[1:] == ("LATE", None) and M.quote_run(T, {}.get)[1:] == ("MISSING", None)
              and M.quote_run(T, {T - timedelta(minutes=20): mk(T, T)}.get)[1] == "MISSING"
              and M.run_at(runs, T)["run_id"] == "b" and M.run_at(runs, at(TC.D1, 10, 55)) is None and M.run_at(runs, M.FIRST)["run_id"] == "a")
        return ok, "stored by the checkpoint's end or step back, at most three; the run of the point itself; the first run from 09:15"
    cell("C2", c2)

    def c3():
        T = at(TC.D2, 11, 0)
        sheet = [{"entry_ts": at(TC.D1, 10, 0).isoformat(), "sessions_left": "2", "put_credit_pct_width": "20", "call_credit_pct_width": "10"},
                 {"entry_ts": (at(TC.D1, 10, 0) - timedelta(days=7)).isoformat(), "sessions_left": "2", "put_credit_pct_width": "22", "call_credit_pct_width": "12"},
                 {"entry_ts": (at(TC.D1, 10, 0) - timedelta(days=14)).isoformat(), "sessions_left": "2", "put_credit_pct_width": "24", "call_credit_pct_width": "14"},
                 {"entry_ts": at(TC.D1, 10, 0).isoformat(), "sessions_left": "1", "put_credit_pct_width": "90", "call_credit_pct_width": "90"},
                 {"entry_ts": at(TC.D3, 10, 0).isoformat(), "sessions_left": "2", "put_credit_pct_width": "1", "call_credit_pct_width": "1"}]
        fr = lambda p, c=None: {"put": {"status": "OK", "credit_pct_width": p}, "call": {"status": "OK", "credit_pct_width": c} if c is not None else {"status": "NO_QUOTE"}}
        put, call, flat = {"answer": "PUT", "reason": "premium not yet tested"}, {"answer": "CALL", "reason": "x"}, {"answer": "NO TRADE", "reason": "no lean"}
        a = M.final_answer(put, 2, T, fr(22.0), sheet)
        ok = (a["answer"] == "PUT" and a["premium_test"] == "RICH" and a["earlier"] == 3
              and M.final_answer(put, 2, T, fr(21.99996), sheet)["answer"] == "PUT" and M.final_answer(put, 2, T, fr(21.99994), sheet)["answer"] == "NO TRADE"
              and M.as_sheet(16.80626) == 16.8063 and M.as_sheet(16.80624) == 16.8062 and M.as_sheet(None) is None
              and M.final_answer(put, 2, T, fr(21.9), sheet)["reason"] == "premium thin" and M.final_answer(put, 2, T, fr(21.9), sheet)["answer"] == "NO TRADE"
              and M.final_answer(call, 2, T, fr(99.0, 11.9), sheet)["reason"] == "premium thin" and M.final_answer(call, 2, T, fr(1.0, 12.0), sheet)["answer"] == "CALL"
              and M.final_answer(call, 2, T, fr(99.0), sheet)["reason"] == "cannot read" and M.final_answer(put, 2, T, None, sheet)["reason"] == "cannot read"
              and M.final_answer(put, 1, T, fr(50.0), sheet)["premium_test"] == "UNTESTED" and M.final_answer(put, 1, T, fr(50.0), sheet)["answer"] == "PUT"
              and M.final_answer(put, 2, at(TC.D1, 10, 0), fr(22.5), sheet)["earlier"] == 2 and M.final_answer(put, 2, at(TC.D1, 10, 0), fr(1.0), sheet)["premium_test"] == "UNTESTED"
              and M.final_answer(flat, 2, T, fr(99.0), sheet) == {"answer": "NO TRADE", "reason": "no lean", "premium_test": "", "earlier": None}
              and M.final_answer(None, 2, T, fr(99.0), sheet) is None
              and [M.against_position(x, "PUT") for x in (a, {"answer": "CALL"}, {"answer": "NO TRADE"}, None)] == ["SAME SIDE", "OTHER SIDE", "NO TRADE", "NOT APPLIED"]
              and [M.change(*x) for x in ((2, 1), (1, 2), (1, 1), (None, 1))] == ["UP", "DOWN", "SAME", None]
              and abs(M.skew_of({"at": {"k|PE": {"iv": 0.20}}, "atm_iv": 0.15}, "k|PE") - 5.0) < 1e-9
              and M.skew_of({"at": {}, "atm_iv": 0.15}, "k|PE") is None and M.skew_of(None, "k|PE") is None and M.skew_of({"at": {"k|PE": {"iv": 0.2}}, "atm_iv": None}, "k|PE") is None)
        return ok, "at or above the median of strictly earlier entries with the same sessions left; fewer than three is untested and trades"
    cell("C3", c3)

    def c4(late_ref=False, shift_sheet=0.0):
        store = {"positions": [T2.pos(pl, cyc), T2.pos(cl, cyc, side="CALL")], "rates": [[k[0], k[1], v] for k, v in TC.RATES.items()]}
        rates = {(i, e): v for i, e, v in store["rates"]}
        moms = A1.moments_of("NIFTY", store["positions"], rates)
        hi = TC.D3 + timedelta(days=1)
        runs_all = {c["run"]["run_id"]: c["run"] for d in TC.DAYS for c in world[d]}
        Ts = sorted({m["ts"] for m in moms})
        late_T, back_T, ref_T = Ts[0], Ts[2], Ts[3]
        pw, cw = float(pl[0]["strike"]) - 100.0, float(cl[0]["strike"]) + 100.0
        part1 = {"rows": [{"moment": {"pos": m["pos"], "kind": m["kind"], "ts": m["ts"].isoformat()}, "board": {"status": "OK", "pw": pw, "cw": cw}} for m in moms]}
        part2a = {"moments": [{"week": TC.EXP, "ts": T.isoformat(), "status": "OK", "run_ts": T.isoformat(),
                               "answer": None if T.date() == TC.D3 else {"answer": "PUT", "reason": "premium not yet tested"}} for T in Ts]}
        F, Ty = TC.ft(entry_run)
        f0 = S.fresh_spreads(entry_run["rows"], entry_run["spot"], F, Ty)
        sheet = [{"week": TC.EXP, "sessions_left": "2", "entry_ts": T1.ENTRY.isoformat(), "put_credit_pct_width": f"{f0['put']['credit_pct_width'] + shift_sheet:.4f}",
                  "call_credit_pct_width": f"{f0['call']['credit_pct_width']:.4f}"}]

        def stored(run):
            g = PM.key5(run["run_ts"])
            if g in (late_T - timedelta(minutes=5 * k) for k in range(4)):
                return run["run_ts"] + timedelta(minutes=40)
            if g == back_T:
                return back_T + timedelta(minutes=6)
            if late_ref and g == ref_T - timedelta(minutes=30):
                return ref_T + timedelta(minutes=6)
            return run["run_ts"] + timedelta(seconds=20)

        def read(sql):
            if "option_chain_snapshots" in sql:
                out = []
                for rid, run in runs_all.items():
                    if f"'{rid}'" in sql:
                        day_n = TC.DAYS.index(run["run_ts"].date())
                        out += [{"run_id": rid, "strike": str(k), "option_type": typ, "bid": q["bid"], "ask": q["ask"], "oi": 1000 + 10 * day_n,
                                 "created_at": stored(run).isoformat()} for (k, typ), q in run["rows"].items()]
                return out
            if "gex_run_v2" in sql:
                return [{"ts": r["run_ts"].isoformat(), "expiry": e, "gross": g, "top_share": 0.25} for r in runs_all.values() for e, g in ((TC.EXP, 60.0), ("2026-09-10", 40.0))]
            return []

        class Data:
            def __init__(self, symbol, lo, hi_, rd, vix):
                self.runs = {(d, TC.EXP): [{"run_id": c["run"]["run_id"], "ts": c["run"]["run_ts"] + timedelta(seconds=4), "spot": c["run"]["spot"]} for c in world[d]] for d in TC.DAYS}
                self.closed = set()

            def bad_days(self):
                return {}

            def stop(self, week):
                return TC.STOP
        import run_read1_stage0 as RD
        import run_x1_put_wall as X1
        RDs = types.SimpleNamespace(Data=Data, chunks=RD.chunks, rng=RD.rng)
        old, oldw = sys.modules["run_read1_stage0"], X1.WINDOW_END["NIFTY"]
        sys.modules["run_read1_stage0"], X1.WINDOW_END["NIFTY"] = RDs, hi.isoformat()
        try:
            r = M.build("NIFTY", store, part1, part2a, sheet, read=read)
        finally:
            sys.modules["run_read1_stage0"], X1.WINDOW_END["NIFTY"] = old, oldw
        return r, moms, (late_T, back_T, ref_T)

    def c4_cell():
        r, moms, (late_T, back_T, ref_T) = c4()
        Mm, rows = r["moments"], r["rows"]
        chk = dict(M.checks(r, len(moms)))
        r_shift, _, _ = c4(shift_sheet=0.0001)
        r_late, _, _ = c4(late_ref=True)
        by = {(x["moment"]["pos"], x["moment"]["kind"], x["moment"]["ts"]): x for x in rows}
        rl = {(x["moment"]["pos"], x["moment"]["kind"], x["moment"]["ts"]): x for x in r_late["rows"]}
        text, rep = M.evidence(r), "\n".join(M.report(r))
        good = [x for x in rows if x["status"] == "OK" and x["moment"]["ts"].date() != TC.D1]
        some = next(k for k, x in by.items() if x["moment"]["ts"] == ref_T)
        put_rows = [x for x in good if x["moment"]["side"] == "PUT"]
        ok = (len(rows) == len(moms) > 6 and all(chk.values()) and not all(dict(M.checks(r, len(moms) + 1)).values())
              and not dict(M.checks(r_shift, len(moms)))[[k for k in chk if k.startswith("and quotes")][0]]
              and Mm[(TC.EXP, late_T)]["status"] == "LATE" and Mm[(TC.EXP, late_T)]["fresh"] is None and Mm[(TC.EXP, back_T)]["age_min"] == 5
              and all(x["answer"] is None for (w, t), x in Mm.items() if t.date() == TC.D3) and all(x["answer"] is not None for (w, t), x in Mm.items() if t.date() != TC.D3)
              and all(x["sessions_left"] == {TC.D1: 2, TC.D2: 1, TC.D3: 0}[t.date()] for (w, t), x in Mm.items())
              and all(x["front_share"] == 0.6 and x["conc_top1_v2"] == 0.25 for x in Mm.values())
              and all(x["skew_now"] is not None and x["skew_chg_session"] is not None and x["skew_chg_entry"] is not None for x in good)
              and all(x["put_wall"]["oi"] is not None and x["put_wall"]["iv"] is not None for x in Mm.values() if x["status"] == "OK")
              and put_rows and all(x["wall_oi_since_entry"] == "UP" for x in good)
              and all(x["rules_vs_position"] in ("SAME SIDE", "NO TRADE") for x in put_rows if x["moment"]["ts"].date() != TC.D3)
              and any(x["rules_vs_position"] == "OTHER SIDE" for x in rows if x["moment"]["side"] == "CALL")
              and all(x["rules_vs_position"] == "NOT APPLIED" for x in rows if x["moment"]["ts"].date() == TC.D3)
              and by[some]["skew_chg_m30"] is not None and rl[some]["skew_chg_m30"] is None
              and not any(w in text.lower() for w in ("ihv", "final_", "rupees", "stopped", "worse")) and json.loads(text)["rows"]
              and "strikes differ on 0" in rep and str(int(float(pl[0]["strike"]))) not in rep)
        return ok, "every observation has a row; late runs and late references unused; signs right; no answer on expiry day; parity can fail"
    cell("C4", c4_cell)
    return res


MUTANTS = [
    ("the long's bid is paid instead of its ask", '    credit, width = D(s["bid"]) - D(lg["ask"]), abs(pick["short"] - pick["long"])', '    credit, width = D(s["bid"]) - D(lg["bid"]), abs(pick["short"] - pick["long"])', "C1"),
    ("an unusable long quote is priced", ' or not usable_quote(lg.get("bid"), lg.get("ask"))[0]:', ":", "C1"),
    ("the put is picked at another delta", "L.select_by_delta(L.put_deltas(rows, F, T, spot), K.TARGET_DELTA)", "L.select_by_delta(L.put_deltas(rows, F, T, spot), 0.15)", "C1"),
    ("a quote run stored late is used", '        if f["stored"] <= T + FIVE:\n            return f, "OK", back * 5', '        if True:\n            return f, "OK", back * 5', "C2"),
    ("no step back is taken", "    for back in range(A1.STEPS_BACK + 1):\n        g = T - back * FIVE\n        if g.time()", "    for back in range(1):\n        g = T - back * FIVE\n        if g.time()", "C2"),
    ("four steps back are taken", "    for back in range(A1.STEPS_BACK + 1):\n        g = T - back * FIVE\n        if g.time()", "    for back in range(A1.STEPS_BACK + 2):\n        g = T - back * FIVE\n        if g.time()", "C2"),
    ("a run of the next point is taken", "        ok = [r for r in day_runs if g <= r[\"ts\"] < g + FIVE]", "        ok = [r for r in day_runs if g <= r[\"ts\"]]", "C2"),
    ("the pre-open run is the session's first", '        ok = [r for r in day_runs if r["ts"].time() >= time(9, 15)]', "        ok = list(day_runs)", "C2"),
    ("later entries enter the premium test", '    earlier = [x for x in sheet if datetime.fromisoformat(x["entry_ts"]) < T]', "    earlier = list(sheet)", "C3"),
    ("the moment's own entry enters the premium test", '    earlier = [x for x in sheet if datetime.fromisoformat(x["entry_ts"]) < T]', '    earlier = [x for x in sheet if datetime.fromisoformat(x["entry_ts"]) <= T]', "C3"),
    ("a thin premium trades", '    if test == "THIN":', '    if test == "NEVER":', "C3"),
    ("no quote trades", '    if test == "NO_QUOTE":', '    if test == "NEVER":', "C3"),
    ("the other side's credit is tested", '    q = (fresh or {}).get(side) or {}', '    q = (fresh or {}).get("put") or {}', "C3"),
    ("the rules' side is set against the position wrongly", '("SAME SIDE" if ans["answer"] == side else "OTHER SIDE")', '("OTHER SIDE" if ans["answer"] == side else "SAME SIDE")', "C3"),
    ("a reference stored late is used", ' and f["stored"] <= T + FIVE and f["run_ts"] <= T + FIVE else None)', " else None)", "C4"),
    ("skew is at-the-money less the sold strike", "(iv - f[\"atm_iv\"]) * 100", "(f[\"atm_iv\"] - iv) * 100", "C3"),
    ("the wall change is entry against now", '        row["wall_oi_since_entry"] = change(a["oi"], e["oi"]) if a and e else None', '        row["wall_oi_since_entry"] = change(e["oi"], a["oi"]) if a and e else None', "C4"),
    ("sessions left counts the day itself", "        return sum(1 for s in sessions if day < s <= date.fromisoformat(week))", "        return sum(1 for s in sessions if day <= s <= date.fromisoformat(week))", "C4"),
    ("the expiry share is next over both", 'fs = float(front["gross"]) / (float(front["gross"]) + float(n["gross"]))', 'fs = float(n["gross"]) / (float(front["gross"]) + float(n["gross"]))', "C4"),
    ("the credit parity cannot fail", '            par["credit_diff"] += not (', '            par["credit_diff"] += 0 and not (', "C4"),
    ("the credit parity allows a difference", '            par["credit_diff"] += not (as_sheet(q.get("credit_pct_width")) == want_pct)',
     '            par["credit_diff"] += not (q.get("credit_pct_width") is not None and abs(q["credit_pct_width"] - want_pct) <= 1e-3)', "C4"),
    ("the fresh credit meets the sheet's numbers unrounded", 'f"{side}_credit_pct_width": as_sheet(q.get("credit_pct_width"))}', 'f"{side}_credit_pct_width": q.get("credit_pct_width")}', "C3"),
    ("a late moment keeps its fresh quote", '"fresh": now.get("fresh") if now else None, "answer": ans,', '"fresh": (now or facts.get((day, week, T)) or {}).get("fresh"), "answer": ans,', "C4"),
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
        mod.__file__ = str(REPO / "run_pm1_stage1c.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"PM1-STAGE1C {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
