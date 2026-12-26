"""Tests for docs/research/data/data1_g3_formula.py and data1_topup.py. No network, no database. Run: python tests/test_data1_g3_formula.py
Each cell is also run against a broken copy of the script, and must fail there."""
import contextlib, copy, csv, gzip, importlib.util, io, os, pathlib, sys, tempfile
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path.insert(0, str(ROOT))
from merdian_compute import gamma_v2 as V

DAYS = [date(2026, 10, 12), date(2026, 10, 13), date(2026, 10, 14)]
BASE = 1791763200 + 19800 * 0          # 12 Oct 2026 00:00 UTC; the clock below adds the IST minute


def world():
    """Three sessions, a run every five minutes, chain rows and the stored rows the engine's own code makes of them."""
    chain, runs, strikes = [], [], []
    for n, day in enumerate(DAYS):
        exp = "2026-10-13" if day <= date(2026, 10, 13) else "2026-10-19"
        midnight = (day.toordinal() - 719163) * 86400 - 19800
        for m in list(range(560, 600, 5)) + list(range(600, 640, 5)) + [905]:
            rid, rows = "r%d_%d" % (n, m), []
            for k in range(23000, 27001, 200):
                for o in ("CE", "PE"):
                    g = None if (k, o) == (25000, "PE") else "%.8f" % (0.0009 / (1 + abs(k - 25100 - 40 * n) / 300.0) + m * 1e-9)
                    rows.append({"run_id": rid, "expiry_date": exp, "at_s": midnight + m * 60 + 7, "strike": str(k), "option_type": o,
                                 "oi": str(1000 + (k // 50) * (3 if o == "CE" else 2) + 37 * n + m), "gamma": g, "spot": "25081.35"})
            chain += rows
            s = V.build_v2_strike_rows(rows, "25081.35")
            strikes += [dict(run_id=rid, strike=str(r["strike"]), in_band=r["in_band"], **{f: None if r[f] is None else repr(r[f]) for f in ("gamma_strike", "net_cr", "gross_cr")}) for r in s]
            z = V.summarise_v2_run(s)
            runs.append(dict({k: (v if k in ("n_map", "n_zero") else repr(v)) for k, v in z.items()}, run_id=rid, expiry_date=exp, rule_version="v2-1.2-gss", at_s=midnight + m * 60))
    return {"chain": chain, "runs": runs, "strikes": strikes}


def reader(w):
    day_of = {r["run_id"]: r["run_id"].split("_")[0] for r in w["chain"]}
    def read(sql):
        n = next(i for i, d in enumerate(DAYS) if "ts >= '%s " % d in sql)
        rows = w["chain"] if "option_chain_snapshots" in sql else w["runs"] if "gex_run_v2" in sql else w["strikes"]
        return copy.deepcopy([r for r in rows if r["run_id"].startswith("r%d_" % n)])
    return read


def load(name, src, tmp):
    p = tmp / "docs/research/data"; p.mkdir(parents=True, exist_ok=True); (p / name).write_text(src)
    sp = importlib.util.spec_from_file_location("x", p / name); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g); return g


def go(g, w):
    o = []; g.main(reader(w), DAYS, lambda s: o.append(s)); return "\n".join(o)


def clean(g, tmp):
    o = go(g, world()); assert "G3 FORMULA PASS" in o and "nothing" in o, o
    assert "expiry day  before 10:00  judged     8" in o and "ordinary    from 10:00    judged    18" in o, o     # 15:05 is judged on ordinary days only

def off(field, f):
    def cell(g, tmp):
        w = world(); r = w["runs"][3]; r[field] = f(r[field]); o = go(g, w); assert "NOT PASSED" in o and field in o, o
    cell.__name__ = "off_" + field; return cell

def strike_off(g, tmp):
    w = world(); r = next(x for x in w["strikes"] if x["run_id"] == "r1_600" and x["strike"] == "25200.0"); r["gross_cr"] = repr(float(r["gross_cr"]) * 1.00001)
    o = go(g, w); assert "strike values" in o and "NOT PASSED" in o, o

def strike_gone(g, tmp):
    w = world(); w["strikes"].remove(next(x for x in w["strikes"] if x["run_id"] == "r1_600")); o = go(g, w); assert "'strikes': 1" in o, o

def input_error(g, tmp):
    w = world(); next(x for x in w["chain"] if x["run_id"] == "r2_605")["spot"] = "25000"; o = go(g, w)
    assert "NOT PASSED" in o and "distinct spot" in o and "not computable 1" in o, o

def not_stored(g, tmp):
    w = world(); w["runs"] = [r for r in w["runs"] if r["run_id"] != "r2_605"]; o = go(g, w); assert "G3 FORMULA PASS" in o and "     16          1" in o, o

def control(g, tmp):
    w = world()
    for x in ("chain", "runs", "strikes"):                          # the second session repeats the first: the control cannot tell them apart
        w[x] = [r for r in w[x] if not r["run_id"].startswith("r1_")]
        w[x] += [dict(r, run_id="r1_" + r["run_id"][3:], **({"at_s": r["at_s"] + 86400} if "at_s" in r else {})) for r in w[x] if r["run_id"].startswith("r0_")]
    o = go(g, w); assert "NOT PASSED" in o and "control: gross differs on 0" in o, o

def no_column_t(g, tmp):
    """The box's reader aggregates 't', the row: a column of that name would hide it (26 Dec, first box run)."""
    import re
    for q in (g.CHAIN, g.RUNS, g.STRIKES): assert not re.search(r"\bas t\b", q), q

HEAD = ["underlying", "expiry", "strike", "opt", "ts_utc", "close", "volume", "oi"]
def topup(g, days=("2026-08-24", "2026-08-25"), clock="10:09"):
    d = pathlib.Path("data1_topup_out/NIFTY"); d.mkdir(parents=True)
    for e in ("2026-08-25", "2026-09-01"):
        with gzip.open(d / (e + ".csv.gz"), "wt", newline="") as f:
            csv.writer(f).writerows([HEAD] + [["NIFTY", e, 1, "CE", "%sT%s:00Z" % (x, clock), 1, 1, 1] for x in days])
    with contextlib.redirect_stdout(io.StringIO()): return g.check()

def top_ok(g, tmp): assert topup(g) and (g.g.START, g.g.END) == ("2026-08-24", "2026-08-25")
def top_early(g, tmp): assert not topup(g, clock="09:59")
def top_holdout(g, tmp): assert not topup(g, ("2026-08-21", "2026-08-24", "2026-08-25"))


A, B = "data1_g3_formula.py", "data1_topup.py"
CELLS = [(A, clean, 'else 910', 'else 900'), (A, off("net_cr", lambda v: repr(float(v) * 1.00001)), "TOL = 1e-6", "TOL = 1e-3"), (A, off("n_zero", lambda v: v + 1), 'COUNTS = ("n_map", "n_zero")', 'COUNTS = ("n_map",)'),
         (A, off("gross_hhi", lambda v: repr(float(v) * 1.01)), ', "gross_hhi")\n', ")\n"), (A, strike_off, '"net_cr", "gross_cr")):', '"net_cr")):'), (A, strike_gone, 'bad.append("strikes")', "pass"),
         (A, input_error, 'part["error"] += rid in stored', 'part["error"] += 0'), (A, not_stored, 'if rid not in stored:\n                n["none"] += 1\n                continue', 'if rid not in stored:\n                part["judged"] += 1\n                continue'),
         (A, control, 'ctl["differs"] == ctl["runs"]', "True"), (A, no_column_t, "as at_s,", "as t,"), (B, top_ok, '"2026-08-24", "2026-08-25", "data1', '"2026-08-03", "2026-08-25", "data1'),
         (B, top_early, "if m >= 15 * 60 + 35]", "]"), (B, top_holdout, "seen == set(DAYS) and ", "")]


def main():
    here, bad = os.getcwd(), 0
    for name, cell, old, new in CELLS:
        text = (HERE / name).read_text(encoding="utf-8"); assert text.count(old) >= 1, (cell.__name__, "mutation target missing"); res = []
        for src in (text, text.replace(old, new, 1)):
            with tempfile.TemporaryDirectory(prefix="g3t") as t:
                t = pathlib.Path(t); os.chdir(t)
                for n in ("data1_cut.py", "data1_g2c.py"): (t / n).write_text((HERE / n).read_text(encoding="utf-8")); sys.modules.pop(n[:-3], None)
                sys.path.insert(0, str(t))
                try: cell(load(name, src, t), t); res.append(True)
                except (AssertionError, SystemExit): res.append(False)
                finally: os.chdir(here); sys.path.remove(str(t))
        good = res == [True, False]; bad += not good
        print("%-14s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-G3F", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
