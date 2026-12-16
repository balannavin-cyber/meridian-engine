#!/usr/bin/env python3
"""PIN-1: states, outcomes and the result rules, on synthetic run files. No network, no database.

Rule 0 -- what each cell would catch:
  F1  FIRM is given without eight same-strike runs, or with a lead under 0.05
  F2  PREFIX PROPERTY (rule 0a): a run after the observation changes a state or a count
  F3  a scheduled run that is absent or invalid inside the sequence is skipped over
  F4  an expiry is mapped to the wrong date, or a run of another expiry counts toward HELD
  F5  the two indices are pooled, or the benchmark median comes from the wrong index
  O1  an outcome is taken from the wrong day or time, or in the wrong unit
  M1  the rank-sum test points the wrong way
  V1  a result word is given that the counts or the benchmark cells do not support
  S0  stage 0 reads an outcome, or stage 1 reads outcomes for an index whose groups are too small
  E1  the whole path, file rows to result word, does not reach NOMINATED on a planted firm-and-contained world
"""
from __future__ import annotations

import math
import sys
import types
from datetime import date, datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
SRC = {"P": (REPO / "merdian_compute" / "situations" / "pintest.py").read_text(encoding="utf-8"),
       "R": (REPO / "run_pin1.py").read_text(encoding="utf-8")}
IMPORT = "from merdian_compute.situations import pintest as P  # noqa: E402\n"
SLOTS = [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in (0, 15, 30, 45) if (9, 30) <= (h, m) <= (15, 15)]


def load(p_src: str, r_src: str):
    p = types.ModuleType("pintest_under_test")
    exec(compile(p_src, "pintest.py", "exec"), p.__dict__)
    assert r_src.count(IMPORT) == 1
    r = types.ModuleType("run_pin1_under_test")
    r.__dict__["__file__"] = str(REPO / "run_pin1.py")
    r.__dict__["P"] = p
    exec(compile(r_src.replace(IMPORT, ""), "run_pin1.py", "exec"), r.__dict__)
    return p, r


def session(sym, day: date, exp: date, left: int, S, pin, lead=0.2, sigma=0.12, drop=(), bad=()) -> list:
    """One session's 24 rows. S and pin are numbers or functions of the time name."""
    rows = []
    for t in SLOTS:
        if t in drop:
            continue
        hh, mm = int(t[:2]), int(t[3:])
        mins = (datetime(exp.year, exp.month, exp.day, 15, 30) - datetime(day.year, day.month, day.day, hh, mm)).total_seconds() / 60
        s = S(t) if callable(S) else S
        k = pin(t) if callable(pin) else pin
        ld = lead(t) if callable(lead) else lead
        step = 50 if sym == "NIFTY" else 100
        rows.append({"symbol": sym, "day": day.isoformat(), "tname": t, "valid": "0" if t in bad else "1", "S": f"{s:.2f}",
                     "sigma_atm": f"{sigma:.6f}", "T_minutes": f"{mins:.0f}", "dte_cal": str((exp - day).days),
                     "dte_sess": str(left), "ATM": f"{round(s / step) * step:.0f}", "T_g": f"{k:.0f}", "T_g_lead": f"{ld:.6f}"})
    return rows


D1, D2, D3 = date(2025, 4, 1), date(2025, 4, 2), date(2025, 4, 3)          # expiry A = D3
FRI, TUE = date(2025, 4, 4), date(2025, 4, 8)                             # expiry B = TUE; Monday is a holiday


def d3_path(t):
    return {"09:30": 23490.0, "09:45": 23485.0, "10:00": 23480.0, "10:15": 23400.0, "12:00": 23600.0, "15:15": 23540.0}.get(t, 23480.0)


def d2_path(t):
    return {"10:00": 23450.0, "14:15": 23478.0, "15:15": 23470.0}.get(t, 23460.0)


def world(lead_at_obs=0.2, pin_d2=23500.0, d2_drop=(), d2_bad=(), after=None, sensex=False) -> list:
    """Expiry A: pin 23500 through D2 afternoon and D3 morning. Expiry B: pin moves on Friday afternoon."""
    lead3 = (lambda t: lead_at_obs if t == "10:00" else 0.2)
    s3, p3 = d3_path, 23500.0
    if after:                                                       # change only runs after 10:00 on D3
        s3 = (lambda t: d3_path(t) + (after if t > "10:00" else 0.0))
        p3 = (lambda t: 23500.0 if t <= "10:00" else 23650.0)
    rows = session("NIFTY", D1, D3, 2, 23460.0, 23500.0)
    rows += session("NIFTY", D2, D3, 1, d2_path, pin_d2, drop=d2_drop, bad=d2_bad)
    rows += session("NIFTY", D3, D3, 0, s3, p3, lead=lead3)
    rows += session("NIFTY", FRI, TUE, 1, lambda t: 23540.0 if t < "15:00" else 23640.0, lambda t: 23500.0 if t < "15:00" else 23600.0)
    rows += session("NIFTY", TUE, TUE, 0, 23600.0, 23600.0)
    if sensex:
        rows += session("SENSEX", D2, D3, 1, lambda t: 80000.0 if t < "14:30" else 82000.0, 80000.0)
        rows += session("SENSEX", D3, D3, 0, 82000.0, 80000.0)
        rows += session("SENSEX", FRI, TUE, 1, lambda t: 82000.0 if t < "14:30" else 79500.0, 80000.0)
        rows += session("SENSEX", TUE, TUE, 0, 79500.0, 80000.0)
    return rows


def find(obs, symbol, expiry: date, oid):
    return next(o for o in obs if o["symbol"] == symbol and o["expiry"] == expiry.isoformat() and o["obs"] == oid)


def E_of(S, sigma, mins):
    return S * sigma * math.sqrt(mins / 525600)


def vobs(spec) -> list:
    """spec: (firm, quiet, [D...]) groups -> observations for verdict()."""
    return [{"firm": f, "quiet": q, "D": d} for f, q, ds in spec for d in ds]


def nominate_world() -> list:
    """24 NIFTY expiries: 12 firm and contained, 12 not firm and moving; half of each quiet before the observation."""
    rows, day = [], date(2025, 5, 5)
    for n in range(24):
        firm, quiet = n < 12, n % 2 == 0
        prev, exp = day, day + timedelta(days=1)
        base = 20000.0 + 10 * n
        before = base - (5.0 if quiet else 150.0) - 0.1 * n          # spot at 14:15 the session before
        end = base + (8.0 + 0.3 * n if firm else 140.0 + 0.3 * n)    # spot at 15:15 on expiry day
        rows += session("NIFTY", prev, exp, 1, lambda t, b=before, c=base: b if t <= "14:15" else c,
                        lambda t, f=firm, c=base: c if (f or t < "15:00") else c + 100.0)
        rows += session("NIFTY", exp, exp, 0, lambda t, c=base, e=end: e if t == "15:15" else c, base if firm else base + 100.0)
        day += timedelta(days=7)
    return rows


def cells(p_src=None, r_src=None) -> list:
    P, R = load(p_src or SRC["P"], r_src or SRC["R"])
    res = []

    def cell(name, fn):
        try:
            ok, note = fn()
        except Exception as e:  # a mutant may crash; that is a caught cell
            ok, note = False, f"error: {type(e).__name__}: {e}"
        res.append((name, bool(ok), note))

    def f1():
        a = find(R.stage0(world())["obs"], "NIFTY", D3, "P")
        thin = find(R.stage0(world(lead_at_obs=0.049))["obs"], "NIFTY", D3, "P")
        moved = find(R.stage0(world(pin_d2=lambda t: 23450.0 if t == "14:30" else 23500.0))["obs"], "NIFTY", D3, "P")
        ok = (a["held"] and a["clear"] and a["firm"] and a["crosses"] and a["sessions"] == [D2.isoformat(), D3.isoformat()]
              and thin["held"] and not thin["clear"] and not thin["firm"] and not moved["held"] and not moved["firm"])
        return ok, f"firm={a['firm']} thin-lead firm={thin['firm']} moved-pin held={moved['held']}"
    cell("F1", f1)

    def f2():
        keys = ("held", "clear", "firm", "quiet_fig", "quiet", "E", "S", "pin", "lead", "excluded")
        a, b = R.stage0(world()), R.stage0(world(after=75.0))
        oa, ob = find(a["obs"], "NIFTY", D3, "P"), find(b["obs"], "NIFTY", D3, "P")
        # Runs after expiry A's 10:00 observation are still before expiry B's observation at S1, so only A's own
        # state and the counts and cut at P (whose sequences do not reach those runs) must be unchanged.
        same = (all(oa[k] == ob[k] for k in keys) and a["counts"]["NIFTY:P"] == b["counts"]["NIFTY:P"]
                and a["cuts"]["NIFTY:P"] == b["cuts"]["NIFTY:P"])
        return same and oa["firm"], f"A's state and the counts at P unchanged by later runs: {same}"
    cell("F2", f2)

    def f3():
        gone = find(R.stage0(world(d2_drop=("14:45",)))["obs"], "NIFTY", D3, "P")
        bad = find(R.stage0(world(d2_bad=("14:45",)))["obs"], "NIFTY", D3, "P")
        return (not gone["held"] and not gone["firm"] and not bad["held"] and gone["excluded"] is None), \
            f"absent run held={gone['held']} invalid run held={bad['held']}"
    cell("F3", f3)

    def f4():
        s0 = R.stage0(world())
        s1 = find(s0["obs"], "NIFTY", TUE, "S1")
        days = [o["expiry"] for o in s0["obs"] if o["obs"] == "P"]
        ok = (days == [D3.isoformat(), TUE.isoformat()] and s1["excluded"] is None and s1["day"] == FRI.isoformat()
              and not s1["held"])
        return ok, f"expiries {days}; B at S1 excluded={s1['excluded']} held={s1.get('held')}"
    cell("F4", f4)

    def f5():
        alone, both = R.stage0(world()), R.stage0(world(sensex=True))
        a, b = find(both["obs"], "NIFTY", D3, "P"), find(both["obs"], "NIFTY", TUE, "P")
        want = (a["quiet_fig"] + b["quiet_fig"]) / 2
        ok = (abs(both["cuts"]["NIFTY:P"] - want) < 1e-12 and both["cuts"]["NIFTY:P"] == alone["cuts"]["NIFTY:P"]
              and a["quiet"] is True and b["quiet"] is False and both["counts"]["NIFTY:P"] == alone["counts"]["NIFTY:P"]
              and both["counts"]["NIFTY:P"]["valid"] == 2 and both["cuts"]["SENSEX:P"] > 5 * want)
        return ok, f"NIFTY cut {both['cuts']['NIFTY:P']:.4f} want {want:.4f}; SENSEX cut {both['cuts']['SENSEX:P']:.2f}"
    cell("F5", f5)

    def o1():
        s0 = R.stage0(world())
        sym = s0["data"]["NIFTY"]
        a, s1 = find(s0["obs"], "NIFTY", D3, "P"), find(s0["obs"], "NIFTY", D3, "S1")
        oa, os1 = P.outcome(sym, a), P.outcome(sym, s1)
        Ea, Es = E_of(23480.0, 0.12, 330), E_of(23450.0, 0.12, 330 + 1440)
        want = {"D": 60 / Ea, "max_up": 120 / Ea, "max_down": 80 / Ea, "max_abs": 120 / Ea, "pin_steps": 0.8, "atm_steps": 0.8,
                "toward_pin": (20 - 40) / Ea, "gap": 20 / Ea, "morning": -10 / Ea, "start_dist": 20 / Ea}
        ok = all(abs(oa[k] - v) < 1e-9 for k, v in want.items()) and abs(a["E"] - Ea) < 1e-9
        ok = ok and abs(os1["D"] - 90 / Es) < 1e-9 and abs(os1["max_up"] - 150 / Es) < 1e-9 and abs(os1["max_down"] - 50 / Es) < 1e-9
        return ok, f"D at P {oa['D']:.4f} want {60 / Ea:.4f}; D at S1 {os1['D']:.4f} want {90 / Es:.4f}"
    cell("O1", o1)

    def m1():
        lo, hi = P.rank_sum([1.0, 2.0, 3.0], [4.0, 5.0, 6.0]), P.rank_sum([4.0, 5.0, 6.0], [1.0, 2.0, 3.0])
        ok = lo["share_firm_less"] == 1.0 and lo["p"] < 0.05 and hi["share_firm_less"] == 0.0 and hi["p"] > 0.95
        return ok, f"firm smaller: share {lo['share_firm_less']} p {lo['p']:.3f}; firm larger: p {hi['p']:.3f}"
    cell("M1", m1)

    def v1():
        lo = lambda n, b=5.0: [b + 0.1 * i for i in range(n)]
        cases = {
            "NOMINATED": [(True, True, lo(8)), (True, False, lo(8, 6.0)), (False, True, lo(8, 100.0)), (False, False, lo(8, 110.0))],
            "COUNT MET, BENCHMARK NOT": [(True, True, lo(12)), (True, False, lo(5, 120.0)), (False, True, lo(5, 100.0)), (False, False, lo(12, 110.0))],
            "COUNT MET, BENCHMARK INADEQUATE": [(True, True, lo(13)), (True, False, lo(4, 6.0)), (False, True, lo(4, 100.0)), (False, False, lo(13, 110.0))],
            "NOT SHOWN": [(True, True, [float(i) for i in range(8)]), (True, False, [float(i) for i in range(8, 16)]),
                          (False, True, [float(i) + 2 for i in range(8)]), (False, False, [float(i) + 2 for i in range(8, 16)])],
            "INADEQUATE": [(True, True, lo(4)), (False, True, lo(12, 100.0)), (False, False, lo(12, 110.0))],
        }
        got = {want: P.verdict(vobs(spec))["result"] for want, spec in cases.items()}
        p_ns = P.verdict(vobs(cases["NOT SHOWN"]))["test"]["p"]
        ok = all(k == v for k, v in got.items()) and 0.05 < p_ns < 0.5
        return ok, "; ".join(f"{k} -> {v}" for k, v in got.items() if k != v) or f"all five words; NOT SHOWN p {p_ns:.3f}"
    cell("V1", v1)

    def s0():
        st0 = R.stage0(world())
        leak = [k for o in st0["obs"] for k in P.OUTCOME_KEYS if k in o]
        st1 = R.stage1(world())
        r = st1["results"]["NIFTY"]
        ok = not leak and r["result"] == "INADEQUATE" and "by_observation" not in r and r["note"] == "outcomes not read"
        return ok, f"outcome keys in stage 0: {len(leak)}; small groups -> {r['result']}"
    cell("S0", s0)

    def e1():
        st1 = R.stage1(nominate_world())
        r = st1["results"]["NIFTY"]
        c = st1["counts"]["NIFTY:P"]
        ok = (r["result"] == "NOMINATED" and c["firm"] == 12 and c["not_firm"] == 12 and c["valid"] == 24
              and c["firm_quiet"] == 6 and c["firm_not_quiet"] == 6 and c["not_firm_quiet"] == 6 and c["not_firm_not_quiet"] == 6)
        return ok, f"{r['result']}; firm {c['firm']} not firm {c['not_firm']}; cells {c['firm_quiet']}/{c['firm_not_quiet']}/{c['not_firm_quiet']}/{c['not_firm_not_quiet']}"
    cell("E1", e1)
    return res


MUTANTS = [
    ("a run after the observation enters the sequence", "P", "range(SEQ - 1, -1, -1)", "range(SEQ - 2, -2, -1)", "F2"),
    ("a missing scheduled run is skipped over", "P", "held = False  # a gap", "pass  # a gap", "F3"),
    ("the expiry is mapped with sessions, not calendar days", "P", 'timedelta(days=run["dte_cal"])', 'timedelta(days=run["dte_sess"])', "F4"),
    ("the benchmark median pools the two indices", "P", 'if o["symbol"] == symbol and o["obs"] == oid and not o["excluded"] and o["quiet_fig"] is not None]',
     'if o["obs"] == oid and not o["excluded"] and o["quiet_fig"] is not None]', "F5"),
    ("the benchmark median comes from the other index", "P", 'if o["symbol"] == symbol and o["obs"] == oid and not o["excluded"] and o["quiet_fig"] is not None]',
     'if o["symbol"] != symbol and o["obs"] == oid and not o["excluded"] and o["quiet_fig"] is not None]', "F5"),
    ("the groups pool the two indices", "P", 'return [o for o in all_obs if o["symbol"] == symbol and o["obs"] == oid and not o["excluded"]]',
     'return [o for o in all_obs if o["obs"] == oid and not o["excluded"]]', "F5"),
    ("the outcome is taken from the observation day", "P", 'end = sym["runs"].get((expiry, END))', 'end = sym["runs"].get((sym["days"][o["i_obs"]], END))', "O1"),
    ("the expected move uses trading minutes", "P", "YEAR_MIN = 525600 ", "YEAR_MIN = 94500  ", "O1"),
    ("the lead line is dropped", "P", "LEAD_MIN = 0.05 ", "LEAD_MIN = 0.0  ", "F1"),
    ("the rank test points the wrong way", "P", "(1.0 if a < b else 0.5 if a == b else 0.0)", "(1.0 if a > b else 0.5 if a == b else 0.0)", "M1"),
    ("the benchmark cells need only one expiry", "P", "CELL_MIN = 5 ", "CELL_MIN = 1 ", "V1"),
    ("a group needs only two expiries", "P", "GROUP_MIN = 10 ", "GROUP_MIN = 2  ", "V1"),
    ("the test line is loosened to 0.5", "P", "ALPHA = 0.05", "ALPHA = 0.5 ", "V1"),
    ("stage 1 reads outcomes for groups that are too small", "R", "if not P.large_enough(c):", "if False:", "S0"),
]


def main() -> int:
    res = cells()
    for name, ok, note in res:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for name, which, old, new, cell in MUTANTS:
        if SRC[which].count(old) != 1:
            print(f"  MUTANT ANCHOR {name}: count {SRC[which].count(old)}")
            continue
        src = dict(SRC)
        src[which] = SRC[which].replace(old, new)
        got = {n: ok for n, ok, _ in cells(src["P"], src["R"])}
        hit = not got.get(cell, True)
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {name} (cell {cell})")
    ok = all(r[1] for r in res) and caught == len(MUTANTS)
    print(f"PIN1 {'PASS' if ok else 'FAIL'} ({sum(r[1] for r in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
