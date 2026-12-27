"""Tests for data1_g1c.py (the gate) and data1_g1c_cut.py (the cut). No network, no database. Run: python tests/test_data1_g1c.py
Artificial vendors with a known answer. Each cell is also run against a broken copy of one script, and must fail there."""
import contextlib, csv, gzip, importlib, io, json, os, pathlib, sys, tempfile
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path.insert(0, str(ROOT)); sys.dont_write_bytecode = True
NAMES = ("expiry_solver", "data1_solve", "data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g1c", "data1_cut", "data1_g1c_cut")
MON = date(2025, 5, 19)
EX = ("2025-05-22", "2025-05-29", "2025-06-05")

def gate(m, fy_gone=(), old_gone=(), lead=0, behind=0, weight=1, oi=0.0, same=False, clock=0, quiet=False):
    """60 strikes, a trade every minute. Fyers' open interest moves every third minute, so that a lead can be told from an ordinary figure."""
    days, o = [(MON + timedelta(n)).isoformat() for n in range(5)], []
    asof = sorted(set(range(560, 911, 5)) | {930} | {h + d for h in range(570, 901, 30) for d in (-3, -1, 1)})
    pr = lambda i, s, t: 100 + i + .5 * t + 40 * s
    base = lambda i, s, t: (100000 + 500 * i + 9000 * ((t + i) // 3) + (0 if same else 2000000 * s))
    def read(sql):
        s = next(i for i, d in enumerate(days) if "'%s 09:15" % d in sql); rows = []
        for e in EX:
            if e < days[s]: continue
            for i in range(60):
                for opt in ("CE", "PE"):
                    row, q = {"expiry_date": e, "strike": str(24000 + 50 * i), "option_type": opt}, lambda t: int(base(i, s, t) * (weight if (i, opt) in fy_gone else 1))
                    if "hist_option_bars_1m" in sql:
                        if (i, opt) in old_gone: continue
                        def x(t):
                            if i < lead and q(t + 1) != q(t) == q(t - 1): return q(t + 1)
                            if i < behind and q(t - 1) != q(t): return q(t - 1)
                            return int(q(t) * (1 + oi))
                        row["readings"] = " ".join("%d|%.2f|%d" % (t + clock, pr(i, s, t), x(t)) for t in range(555, 930 - clock) if not (quiet and i % 2 and t % 30 == 29))
                    elif (i, opt) in fy_gone: continue
                    else: row["readings"] = " ".join("%d|%.2f|%d|%d" % (a, pr(i, s, a - 1), q(a - 1), a - 1) for a in asof)
                    rows.append(row)
        return rows
    return m.data1_g1c.main(read, (MON,), o.append), "\n".join(o)

BOTH = {"front": "PASS", "next": "PASS"}
def clean(m): r, o = gate(m); assert r == BOTH and "LEADS both   0 of" in o and "taken out, with the older vendor's mean open interest: none" in o and "5 of 5 tested" in o, o
def fyers_lacks(m):                                        # one leg of 60 a side, 1.7 %: taken out, named, passes
    r, o = gate(m, fy_gone={(7, "CE")}); assert r == BOTH and "   24350 CE   2025-05-19 (" in o and "over the cap 0" in o, o
def cap(m):                                                # the same leg with twice the open interest, 3.3 % of the call side: no cell is tested
    r, o = gate(m, fy_gone={(7, "CE")}, weight=2); assert r == {"front": "NOT PROVEN", "next": "NOT PROVEN"} and "over the cap 5" in o and "NOT TESTED, over the cap" in o, o
def older_lacks(m): r, o = gate(m, old_gone={(7, "CE")}); assert set(r.values()) == {"FAIL"} and "OI lines 0 of 4" in o, o
def leads_few(m):                                          # one strike of 60 leads on a third of its minutes: 0.6 % of readings
    r, o = gate(m, lead=1); assert r == BOTH and "LEADS both   0 of" not in o, o
    x = [l for l in o.split("\n") if l.startswith("2025-05-20  front") and l.endswith("pass")]; assert x and " 0 " in x[-1], o
def leads_sum(m):                                          # left out of the sums: open interest at the same minute is then exactly equal
    r, o = gate(m, lead=1); l = [l for l in o.split("MINUTE TEST")[1].split("\n") if l.startswith("2025-05-20  front")][0].split(); assert l[8] == "0", l
def leads_many(m): r, o = gate(m, lead=9); assert set(r.values()) == {"FAIL"} and "minute test 0 of 5 tested" in o, o
def behind(m):
    r, o = gate(m, behind=2); assert "LEADS both   0 of" in o and "behind 0," not in o, o
    l = [l for l in o.split("MINUTE TEST")[1].split("\n") if l.startswith("2025-05-20  front")][0].split(); assert float(l[8]) > 0, l
def control(m): r, o = gate(m, same=True); assert set(r.values()) == {"FAIL"} and "control misses on 0" in o, o
def side(m): r, o = gate(m, oi=.004); assert set(r.values()) == {"FAIL"} and "OI lines 0 of 4" in o, o
def shift(m): r, o = gate(m, clock=1); assert set(r.values()) == {"FAIL"} and "minute test 0 of 5" in o, o
def stale(m):                                              # half of the legs do not trade in the tested minute at the older vendor: they are not used
    r, o = gate(m, quiet=True); assert r == BOTH and o.split("MINUTE TEST")[1].split("2025-05-20  front")[1].split()[0] == "720", o
def weeks(m): assert [w.isoformat() for w in m.data1_g1c.WEEKS] == ["2025-05-19", "2025-08-18", "2025-11-10", "2026-01-19"] == [w[1] for w in m.data1_g1c_cut.WEEKS]

HEAD = ["underlying", "expiry", "strike", "opt", "ts_utc", "open", "high", "low", "close", "volume", "oi"]
def plant(m, extra=None, drop=False):
    for tag, a, b in m.data1_g1c_cut.WEEKS:
        d = pathlib.Path("data1_g1c_out") / tag / "NIFTY"; d.mkdir(parents=True)
        for n in range(3 - (drop and tag == "W3")):
            e = (date.fromisoformat(b) + timedelta(7 * n)).isoformat()
            rows = [["NIFTY", e, "25000", "CE", "%sT%s:00Z" % (x, h), 1, 1, 1, c, v, q] for x in (a, b) for h, c, v, q in (("03:45", 5, 1, 10), ("03:46", 5, 0, 10), ("09:59", 7, 2, 30))]
            if extra and tag == "W2": rows.append(["NIFTY", e, "25000", "CE", extra + "T04:00:00Z", 1, 1, 1, 5, 1, 10])
            with gzip.open(d / (e + ".csv.gz"), "wt", newline="") as f: csv.writer(f).writerows([HEAD] + rows)
            (d / (e + ".json")).write_text(json.dumps({"rows": len(rows), "contracts": 1, "d0": a, "d1": b}))
def cutting(m):
    with contextlib.redirect_stdout(io.StringIO()) as s: rc = m.data1_g1c_cut.cut()
    return rc, s.getvalue()
def cut_ok(m):
    plant(m); rc, o = cutting(m); assert rc == 0 and "G1c CUT COMPLETE" in o, o
    with gzip.open("data1_g1c_cut/G1c_NIFTY.csv.gz", "rt") as f: r = list(csv.DictReader(f))
    assert len(r) == 24 * 108 and "rows 2592" in o, len(r)                       # 4 weeks x 3 expiries x 2 days x (72 marks + 36 test minutes)
    x = [y for y in r if y["asof_ts"] == "2025-05-19 03:50:00+00"][0]; assert (x["bar_ts"], x["trade_ts"]) == ("2025-05-19 03:46:00+00", "2025-05-19 03:45:00+00"), x
    assert m.data1_g1c_cut.todo() == [("data1_g1c_cut" + os.sep + "G1c_NIFTY.csv.gz", "data1_overlap_bars", 2592)]
def cut_day(m):
    plant(m, extra="2025-08-25")
    try: cutting(m)
    except SystemExit as e: assert "2025-08-25 in the week" in str(e); return
    raise AssertionError("a day outside the week went through")
def cut_file_gone(m):
    plant(m, drop=True)
    try: cutting(m)
    except SystemExit as e: assert "W3 has 2 files" in str(e); return
    raise AssertionError("a missing file went through")
def cut_changed(m):
    plant(m); cutting(m); open("data1_g1c_cut/G1c_NIFTY.csv.gz", "ab").write(b"x")
    try: m.data1_g1c_cut.todo()
    except SystemExit as e: assert "not the file the cut wrote" in str(e); return
    raise AssertionError("a changed file would be loaded")

C, K = "data1_g1c.py", "data1_g1c_cut.py"
CELLS = [(clean, C, '"minute": ok', '"minute": not ok'), (fyers_lacks, C, "k not in fy and k not in carry_f})", "False})"), (cap, C, "CAP, LEADS = 2.0, 2.0", "CAP, LEADS = 9.0, 2.0"),
         (older_lacks, C, "fy[d], o2, carry_f, c2, nxt", "{k: v for k, v in fy[d].items() if k in o2}, o2, {k: v for k, v in carry_f.items() if k in c2}, c2, nxt"),
         (leads_few, C, 'n["leads"] += 1', 'n["leads"] += 0'), (leads_sum, C, "                continue\n            for name, x in ((\"now\", now)", "            for name, x in ((\"now\", now)"),
         (leads_many, C, "CAP, LEADS = 2.0, 2.0", "CAP, LEADS = 2.0, 90.0"), (behind, C, "q != now and q == after and now == before", "q != now"), (control, C, "or missed != len(k)", ""),
         (side, C, 'any(not c["ok"] for c in j) or any(not c["minute"] for c in t) or', ''), (shift, C, 'for x in "pq"', 'for x in ""'), (stale, C, "a[2] != m - 1 or", ""), (weeks, C, "date(2025, 8, 18)", "date(2025, 9, 15)"),
         (cut_ok, K, "cut_file(p, tag,", 'cut_file(p, "C",'), (cut_day, K, "if not self.a <= day <= self.b:", "if False:"), (cut_file_gone, K, "if len(files) != FILES[tag]:", "if not files:"),
         (cut_changed, K, "if d.sha(path) != h:", "if False:")]

class M: pass
def load(d):
    m = M(); sys.path.insert(0, d)
    for n in NAMES: sys.modules.pop(n, None)
    for n in NAMES: setattr(m, n, importlib.import_module(n))
    return m

def main():
    here, bad = os.getcwd(), 0
    for cell, name, old, new in CELLS:
        res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="g1cg") as t:
                for n in NAMES:
                    s = (HERE / (n + ".py")).read_text(encoding="utf-8")
                    if n + ".py" == name: assert s.count(old) == 1, (cell.__name__, "mutation target", s.count(old)); s = s.replace(old, new) if broken else s
                    (pathlib.Path(t) / (n + ".py")).write_text(s, encoding="utf-8")
                os.chdir(t); keep = list(sys.path)
                try: cell(load(t)); res.append(True)
                except (AssertionError, SystemExit, KeyError, IndexError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, str(e)[-1800:])
                finally: os.chdir(here); sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-14s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-G1C", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
