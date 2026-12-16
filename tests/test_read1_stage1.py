#!/usr/bin/env python3
"""READ-1 stage 1: outcomes after an observation and the comparisons on them. No network.

Rule 0 -- what each cell would catch:
  O1  an outcome is measured from the wrong price or to the wrong time, or in the wrong unit
  O2  PREFIX PROPERTY (rule 0a): a price at or before the decision time changes an outcome
  O3  the nomination count is not the smallest with a one-sided binomial chance of 0.05 or less
  C1  an effect has the wrong sign for its outcome, or a thin or one-state week is counted as paired
  C2  a verdict is given that the counts or the benchmark cells do not support
  C3  the runner tests a reading stage 0 set aside, or reads the sealed futures reading
"""
from __future__ import annotations

import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
IST = timezone(timedelta(hours=5, minutes=30))
SRC = {"T": (REPO / "merdian_compute" / "situations" / "readtest.py").read_text(encoding="utf-8"),
       "S": (REPO / "run_read1_stage1.py").read_text(encoding="utf-8")}


def load(t_src: str, s_src: str):
    t = types.ModuleType("readtest_under_test")
    t.__dict__["__name__"] = "readtest_under_test"
    sys.modules["readtest_under_test"] = t
    exec(compile(t_src, "readtest.py", "exec"), t.__dict__)
    s = types.ModuleType("stage1_under_test")
    s.__dict__.update({"__name__": "stage1_under_test", "__file__": str(REPO / "run_read1_stage1.py")})
    exec(compile(s_src.replace("from merdian_compute.situations import readtest as T", "import readtest_under_test as T"),
                 "run_read1_stage1.py", "exec"), s.__dict__)
    return t, s


D1, D2, D3 = date(2026, 9, 1), date(2026, 9, 2), date(2026, 9, 8)


def path(day: date, f) -> list:
    t, out = datetime.combine(day, time(9, 15), IST), []
    while t.time() <= time(15, 30):
        out.append((t + timedelta(seconds=2), float(f(t))))
        t += timedelta(minutes=1)
    return out


def world(shift_before=0.0):
    dec = datetime(2026, 9, 1, 10, 5, 12, tzinfo=IST)
    def f1(t):                                                    # day 1: 1000 until 10:05, 1010 at 10:06, 990 at 10:36, low 970 at 12:00, last point before 15:30 1004
        if t + timedelta(seconds=2) <= dec:
            return 1000 + shift_before
        hm = (t.hour, t.minute)
        return 1010 if hm == (10, 6) else 990 if hm == (10, 36) else 970 if hm == (12, 0) else 1004 if hm >= (15, 29) else 1002
    f2 = lambda t: 1040 if (t.hour, t.minute) == (9, 19) else 950 if (t.hour, t.minute) == (9, 30) else 1030 if (t.hour, t.minute) == (9, 59) else 900 if (t.hour, t.minute) == (10, 30) else 1020
    f3 = lambda t: 1110 if (t.hour, t.minute) == (14, 29) else 1100
    return {D1: path(D1, f1), D2: path(D2, f2), D3: path(D3, f3)}, dec


def obs_set(weeks: int, first_vals, second_vals, bench_ok=True, thin_week=False):
    out = []
    for w in range(weeks):
        for i, (s, v) in enumerate([("POS", first_vals[w]), ("POS", first_vals[w]), ("NEG", second_vals[w]), ("NEG", second_vals[w])]):
            out.append({"week": f"w{w}", "grid": "10:00", "states": {"H1": s, "B_PREV": "UP" if i % 2 == 0 else "DOWN"},
                        "out": {"size_next": v if (bench_ok or i % 2 == 0) else (1.2 if s == "POS" else 1.1), "dir_next": v}})
    if thin_week:
        out += [{"week": "thin", "grid": "10:00", "states": {"H1": s, "B_PREV": "UP"}, "out": {"size_next": v, "dir_next": v}} for s, v in (("POS", 9.0), ("NEG", 0.0))]
        out += [{"week": "one", "grid": "10:00", "states": {"H1": "POS", "B_PREV": "UP"}, "out": {"size_next": 9.0, "dir_next": 9.0}} for _ in range(5)]
    return out


def cells(t_src=None, s_src=None) -> list:
    T, S = load(t_src or SRC["T"], s_src or SRC["S"])
    res = []
    paths, dec = world()
    o = T.outcomes(paths, D1, D2, D3, dec, 20.0, 50.0, IST)
    eq = lambda a, b: a is not None and abs(a - b) < 1e-9
    o1 = [o["start"] == 1010.0 and o["start_ts"] == datetime(2026, 9, 1, 10, 6, 2, tzinfo=IST),
          eq(o["size_30m"], 1.0), eq(o["dir_close"], -0.3), eq(o["size_close"], 0.3), eq(o["down_close"], 2.0),
          eq(o["dir_next"], 1.0), eq(o["size_next"], 1.0), eq(o["down_next"], 3.0), o["tail_down"] == 1.0,
          eq(o["overnight"], 1.8), o["gap_tail"] == 1.0, eq(o["exp_ratio"], 2.0),
          T.outcomes(paths, D1, None, D3, dec, 20.0, 50.0, IST)["size_next"] is None,
          T.outcomes(paths, D1, D2, D3, dec, None, 50.0, IST)["size_close"] is None,
          T.outcomes(paths, D1, D2, D3, dec, 20.0, None, IST)["exp_ratio"] is None,
          T.outcomes(paths, D1, D2, D1, dec, 20.0, 50.0, IST)["exp_ratio"] is None,
          T.outcomes(paths, D1, D2, D3, datetime(2026, 9, 1, 15, 10, tzinfo=IST), 20.0, 50.0, IST)["size_30m"] is None]
    res.append(("O1", all(o1), f"{sum(o1)}/{len(o1)}"))
    p2, _ = world(shift_before=500.0)
    o_b = T.outcomes(p2, D1, D2, D3, dec, 20.0, 50.0, IST)
    p3 = {k: list(v) for k, v in paths.items()}
    i = next(i for i, (t, _) in enumerate(p3[D1]) if t > dec)
    p3[D1][i] = (p3[D1][i][0], 1500.0)
    o2 = [all(o[k] == o_b[k] for k in o), T.outcomes(p3, D1, D2, D3, dec, 20.0, 50.0, IST)["start"] == 1500.0,
          T.at([(dec, 5.0)], dec + timedelta(minutes=5), dec) == 5.0, T.at([(dec, 5.0)], dec + timedelta(minutes=5, seconds=1), dec) is None,
          T.at([(dec, 5.0)], dec + timedelta(minutes=1), dec + timedelta(seconds=1)) is None]
    res.append(("O2", all(o2), f"{sum(o2)}/{len(o2)}"))
    o3 = [T.need(6) is None, [T.need(n) for n in range(7, 14)] == [7, 7, 8, 9, 9, 10, 10]]
    res.append(("O3", all(o3), f"{sum(o3)}/{len(o3)}"))
    B = {"B_PREV": ("UP", "DOWN")}
    c = T.compare(obs_set(8, [1.0] * 8, [2.0] * 8, thin_week=True), "H1", "size_next", ("POS", "NEG"), B)
    d = T.compare(obs_set(8, [1.0] * 8, [2.0] * 8), "H1", "dir_next", ("POS", "NEG"), B)
    c1 = [c["paired_weeks"] == 8, c["weeks_hypothesised_sign"] == 8, abs(c["mean_weekly_effect"] - 1.0) < 1e-9, c["need"] == 7,
          c["n_obs"] == (22, 17), c["weeks_with"] == (10, 9), d["weeks_hypothesised_sign"] == 0 and abs(d["pooled_effect"] + 1.0) < 1e-9,
          T.effect([1.0], [3.0], "tail_down") == 2.0, T.effect([1.0], [3.0], "dir_close") == -2.0, T.effect([], [3.0], "dir_close") is None]
    res.append(("C1", all(c1), f"{sum(c1)}/{len(c1)}"))
    mixed = [1.0] * 4 + [3.0] * 4
    c2 = [T.compare(obs_set(8, [1.0] * 8, [2.0] * 8), "H1", "size_next", ("POS", "NEG"), B)["verdict"] == "NOMINATED",
          T.compare(obs_set(8, [1.0] * 8, [2.0] * 8, bench_ok=False), "H1", "size_next", ("POS", "NEG"), B)["verdict"] == "COUNT MET, BENCHMARKS NOT",
          T.compare(obs_set(8, mixed, [2.0] * 8), "H1", "size_next", ("POS", "NEG"), B)["verdict"] == "ADDS NOTHING",
          T.compare(obs_set(8, [1.0] * 6 + [3.0] * 2, [2.0] * 8), "H1", "size_next", ("POS", "NEG"), B)["verdict"] == "UNDECIDED",
          T.compare(obs_set(6, [1.0] * 6, [2.0] * 6), "H1", "size_next", ("POS", "NEG"), B)["verdict"].startswith("DESCRIPTIVE"),
          d["verdict"] == "UNDECIDED"]
    res.append(("C2", all(c2), f"{sum(c2)}/{len(c2)}"))
    c3 = [not ({"H3", "H5", "H8"} & set(S.TESTS)), set(S.NOT_RUN) == {"H3", "H5", "H8"},
          all(S.TESTS[k][0] in ("size_next", "dir_next", "down_next", "exp_ratio", "overnight") for k in S.TESTS),
          S.TESTS["H1"][0] == "size_next" and S.TESTS["H4"][0] == "dir_next" and S.TESTS["H7"][0] == "down_next" and S.TESTS["H10"] == ("exp_ratio",)]
    res.append(("C3", all(c3), f"{sum(c3)}/{len(c3)}"))
    return res


MUTANTS = [
    ("M1 outcome starts at the decision time itself", "T", "if t > decision_ts and t.time() <= SESSION_CLOSE]", "if t >= decision_ts - timedelta(minutes=1) and t.time() <= SESSION_CLOSE]", "O2"),
    ("M2 overnight measured from the start price", "T", 'out["overnight"] = abs(pg - close) / unit', 'out["overnight"] = abs(pg - s0) / unit', "O1"),
    ("M3 expiry ratio in the VIX unit", "T", 'abs(pe - s0) / em', 'abs(pe - s0) / unit', "O1"),
    ("M4 deepest fall ignores the next morning", "T", "min([p for _, p in today] + upto)", "min([p for _, p in today])", "O1"),
    ("M5 tail at 3.5 units", "T", "TAIL_DOWN_UNITS = 1.5 ", "TAIL_DOWN_UNITS = 3.5 ", "O1"),
    ("M6 a stale price accepted", "T", "if ts >= not_before and t - ts <= NEAR:", "if ts >= not_before:", "O2"),
    ("M7 nomination at 0.10", "T", "/ 2 ** n <= 0.05", "/ 2 ** n <= 0.10", "O3"),
    ("M8 effect sign for smaller-is-better outcomes", "T", "return (b - a) if outcome in SMALLER else (a - b)", "return (a - b)", "C1"),
    ("M9 thin week counted", "T", "if d[a] and d[b] and len(d[a]) + len(d[b]) >= VALID_MIN}", "if d[a] and d[b]}", "C1"),
    ("M11 nominated without the benchmarks", "T", "elif pos >= k and holds:", "elif pos >= k:", "C2"),
    ("M12 sealed futures reading tested", "S", '"H4": ("dir_next", "dir_close"), "H6"', '"H4": ("dir_next", "dir_close"), "H5": ("dir_next",), "H6"', "C3"),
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
        src[which] = src[which].replace(old, new)
        try:
            got = dict((n, ok) for n, ok, _ in cells(src["T"], src["S"]))
            hit, why = got.get(cell) is False, "failed " + ",".join(n for n, ok in got.items() if not ok)
        except Exception as e:
            hit, why = False, f"crashed {type(e).__name__}: {e}"
        caught += hit
        print(f"  {'caught' if hit else 'NOT CAUGHT'} {name} -> {cell} ({why})")
    ok = all(r[1] for r in res) and caught == len(MUTANTS)
    print(f"READ1 STAGE1 {'PASS' if ok else 'FAIL'} ({sum(r[1] for r in res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
