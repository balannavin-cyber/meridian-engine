"""Tests for data1_spot_pull.py, data1_spot.py (gate SP1) and data1_fwd_diag.py. No network, no database. Run: python tests/test_data1_spot.py
Artificial prices with a known answer. Each cell is also run against a broken copy of one script, and must fail there."""
import contextlib, csv, gzip, importlib, io, math, os, pathlib, sys, tempfile, types
from datetime import date, datetime, timedelta, timezone

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path.insert(0, str(ROOT)); sys.dont_write_bytecode = True
NAMES = ("expiry_solver", "data1_solve", "data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g5", "data1_net", "data1_fwd_diag", "data1_spot", "data1_pull", "data1_spot_pull")
DAYS = [(date(2025, 4, 1) + timedelta(n)).isoformat() for n in range(80) if (date(2025, 4, 1) + timedelta(n)).weekday() < 5][:50]

# ------------------------------------------------------------------------- gate SP1
def level(i, m): return 24000 + 300 * math.sin(i * 1.7) + 9 * math.sin(m * 2.1) + 0.3 * m
def sp(m, off=0.0, clock=0, wide=(), late=(), holes=(), gone=(), same=False, spike=()):
    ref = {s: {d: {k: level(0 if same else i, k) for t in m.data1_spot.MARKS for k in (t - 2, t - 1, t)} for i, d in enumerate(DAYS)} for s in ("NIFTY", "SENSEX")}
    def read(sql):
        d = sql.split("bar_ts >= '")[1][:10]; i = DAYS.index(d); s = 0 if same else i
        if i in gone: return [{"px": None}]
        c = clock + (1 if i in late else 0)
        return [{"px": " ".join("%d|%.2f" % (k, level(s, k + c) * (1 + off + (.0003 if i in wide else 0) + (.0006 if i in spike and k % 60 == 59 else 0))) for k in range(551, 911) if not (i in holes and k > 640))}]
    o = []; return m.data1_spot.main(read, ref, o.append), "\n".join(o)
miss = lambda o: " / ".join(l.split("missed or open: ")[1] for l in o.split("\n") if "missed or open: " in l)
OK = {"NIFTY": "PASS", "SENSEX": "PASS"}
def s_pass(m): r, o = sp(m); assert r == OK and "judged 50" in o and "NAMED" not in o and "100.00 % (98)" in o, o
def s_mark(m):                                             # the bar that begins AT the mark is not over: it must not be used
    assert m.data1_spot.stored_at([(558, 1.0), (559, 2.0), (560, 3.0)], 560) == 2.0 and m.data1_spot.stored_at([(554, 1.0)], 560) is None and m.data1_spot.stored_at([(555, 1.0)], 560) == 1.0
def s_off(m): r, o = sp(m, off=.0002); assert set(r.values()) == {"FAIL"} and "day line" in o and "mark line" not in miss(o), o
def s_clock(m): r, o = sp(m, clock=1); assert set(r.values()) == {"FAIL"} and miss(o).count("clock") == 2, o
def s_one_late(m): r, o = sp(m, late=(7,)); assert set(r.values()) == {"FAIL"} and "NAMED: %s" % DAYS[7] in o and "misses the clock" in o and miss(o).count("clock") == 2, o
def s_one_wide(m): r, o = sp(m, wide=(3,)); assert r == OK and "NAMED: %s" % DAYS[3] in o and "98.00 % (98)" in o, o     # one day of 50 may miss, and is named
def s_two_wide(m): r, o = sp(m, wide=(3, 9)); assert set(r.values()) == {"FAIL"}, o
def s_spike(m): r, o = sp(m, spike=range(0, 50)); assert set(r.values()) == {"FAIL"} and "missed or open: mark line" in o, o
def s_holes(m): r, o = sp(m, holes=range(0, 8)); assert set(r.values()) == {"INCONCLUSIVE"} and miss(o).count("coverage") == 2, o
def s_gone(m): r, o = sp(m, gone=(1, 2, 3)); assert set(r.values()) == {"INCONCLUSIVE"} and "NO STORED SPOT" in o and "days not judged" in o, o
def s_control(m): r, o = sp(m, same=True); assert set(r.values()) == {"NO VERDICT"}, o

def s_ref(m):
    for d, ok in (("2026-03-27", True), ("2026-03-30", False)):
        with gzip.open("r.gz", "wt") as f: f.write("underlying,day,minute,close\nNIFTY,%s,559,1.5\n" % d)
        try: assert m.data1_spot.reference("r.gz")["NIFTY"][d][559] == 1.5 and ok
        except SystemExit: assert not ok

# ------------------------------------------------------------------------- the pull
def pull(m, bad=None, stray=False):
    p, sent = m.data1_pull, []
    p.check_hours = lambda t=None: None; p.time = types.SimpleNamespace(monotonic=__import__("time").monotonic, sleep=lambda s: None); p.INTERVAL = 0
    class F:
        def history(self, data):
            sent.append(data)
            if bad and data["symbol"] == bad: return {"s": "error", "code": -99, "message": "x"}
            a = datetime.fromisoformat(data["range_from"] + "T00:00:00+05:30"); z = int(a.timestamp())
            t = [z + k * 60 for k in (555, 557, 558, 559, 560, 561, 910, 911, 929)] + ([z - 86400 * 3 + 33600] if stray else [])
            return {"s": "ok", "candles": [[x, 1, 1, 1, 20000 + x % 977, 0] for x in t]}
    p.m.login = lambda: F()
    with contextlib.redirect_stdout(io.StringIO()) as o: rc = m.data1_spot_pull.main()
    return rc, o.getvalue(), sent
def p_ok(m):
    rc, o, sent = pull(m); assert rc == 0 and "SPOT PULL COMPLETE" in o, o
    r = [(x["range_from"], x["range_to"]) for x in sent if "NIFTY50" in x["symbol"]]; assert r[0][0] == "2025-04-01" and r[-1][1] == "2026-03-27" and len(sent) == 2 * len(r) and all((date.fromisoformat(b) - date.fromisoformat(a)).days < 100 for a, b in r), r
    assert all(date.fromisoformat(y[0]) - date.fromisoformat(x[1]) == timedelta(1) for x, y in zip(r, r[1:])), r
    a = open("data1_spot_out/spot_fyers.csv.gz", "rb").read(); g = m.data1_spot.reference("data1_spot_out/spot_fyers.csv.gz")["NIFTY"]["2025-04-01"]; assert sorted(g) == [558, 559, 560, 910], g
    pull(m); assert open("data1_spot_out/spot_fyers.csv.gz", "rb").read() == a
def p_error(m): rc, o, _ = pull(m, bad="BSE:SENSEX-INDEX"); assert rc == 1 and "NOT COMPLETE" in o, o
def p_stray(m):
    try: pull(m, stray=True)
    except SystemExit as e: assert "not asked for" in str(e); return
    raise AssertionError("a bar outside the year went through")

# ------------------------------------------------------------------------- the diagnosis
def diag(m, gap=0.0, half=0.5, lag=0, tilt=0.0, carry=0.0, days=(date(2026, 11, 20), date(2026, 11, 23))):
    """gap: the future above the options' forward. half: half a leg's spread. lag: the future's bars are that many minutes late. tilt: strikes above the forward off by it."""
    es, e = m.expiry_solver, "2026-11-23"
    path = lambda t: 24000 + 40 * math.sin(t / 7.0)
    import numpy as np
    def read(sql):
        d = next(x for x in days if x.isoformat() in sql); z = (d.toordinal() - 719163) * 86400 - 19800; left = lambda t: ((date.fromisoformat(e) - d).days * 1440 + 940 - t) / 60.0
        if "fyers_futures" in sql: return [{"expiry_date": e, "px": " ".join("%d|%.4f" % (t, path(t + 1 - lag) + gap + carry * left(t + 1)) for t in range(555, 911))}]
        rows = []
        for t in range(560, 911, 5):
            F = path(t); K = np.arange(23500, 24501, 50, dtype=float); w = .011 * np.ones(len(K)); q = []
            c, p = es.b76(F, K, w, True), es.b76(F, K, w, False)
            for k, x, y in zip(K, c, p):
                x = x + (tilt if k > F else 0)
                for o, v in (("CE", x), ("PE", y)):
                    if v - half > 0: q.append("%d|%s|%.6f|%.6f" % (k, o, v - half, v + half))
            rows.append({"at_s": z + t * 60 + 8, "expiry_date": e, "spot": repr(F), "quotes": " ".join(q)})
        return rows
    o = []; got = m.data1_fwd_diag.main(read, list(days), o.append); return got, "\n".join(o)
part = lambda o, n: o.split("\n%d " % n)[1].split("\n\n")[0]
row = lambda o, n, d="2026-11-20": [l for l in part(o, n).split("\n") if l.startswith(d)][0]
def d_inside(m): g, o = diag(m, gap=.6); assert "100.0 %       0       0" in row(o, 1) and "-0.6" in row(o, 1) and "     2.0 " in row(o, 1), o
def d_above(m): g, o = diag(m, gap=6.0); assert "  0.0 %      71       0         71" in row(o, 1) and "-6.0" in row(o, 1), o
def d_below(m): g, o = diag(m, gap=-6.0); assert "  0.0 %       0      71          0" in row(o, 1) and row(o, 1).rstrip().endswith("71"), o
def d_clock(m):                                            # the future's bars come a minute late: its bar AT the mark fits best
    for lag, best in ((1, 3), (0, 2)):
        g, o = diag(m, lag=lag); x = [float(v[1:-1]) for v in row(o, 2).split() if v.startswith("(") and "." in v]; assert x.index(min(x)) == best and x[best] < .01 and " 8 (most 8)" in o, (x, o)
def d_tilt(m): g, o = diag(m, tilt=4.0); x = row(o, 3).split(); assert abs(float(x[-1]) - 4) < .11 and abs(float(x[-3])) < .11, x
def d_hours(m):
    g, o = diag(m, carry=2.0); r = row(o, 4, "2026-11-23"); assert "0 to 1 h: -1.6 (4)" in r and "6 to 7 h: " in r and "before 10:00: " in row(o, 4), r
def d_same(m):                                             # refuses to describe strikes that are not those of N2
    real = m.data1_fwd_diag.strikes; m.data1_fwd_diag.strikes = lambda s, q: {k: (a + (3 if k > 23990 else 0), b, c) for k, (a, b, c) in real(s, q).items()}
    try: diag(m)
    except SystemExit as e: assert "do not give N2's forward" in str(e); return
    raise AssertionError("went on")
def d_days(m): assert [x.isoformat() for x in m.data1_fwd_diag.DAYS] == ["2026-09-23", "2026-09-24", "2026-09-25", "2026-09-28", "2026-09-29", "2026-11-18", "2026-11-19", "2026-11-20", "2026-11-23"]

G, P, Q = "data1_spot.py", "data1_spot_pull.py", "data1_fwd_diag.py"
CELLS = [(s_pass, G, "< 0.005", "< 0.005 and False or v"), (s_mark, G, "<= m <= mark - 1", "<= m <= mark"), (s_off, G, "DAY_LINE, MARK_LINE = 5, 30, 0.010", "DAY_LINE, MARK_LINE = 5, 30, 0.10"),
         (s_clock, G, 'r["clock"] = r["now"] < r["before"] and r["now"] < r["after"]', 'r["clock"] = True'), (s_one_late, G, '["clock"] * bool(late)', '["clock"] * (len(late) > 5)'),
         (s_one_wide, G, "for d in sorted(set(wide) | set(late)):", "for d in sorted(set(late)):"), (s_two_wide, G, "(day_ok < 98.0)", "(day_ok < 95.0)"), (s_spike, G, "(inside(gaps) < 99.0)", "(inside(gaps) < 1.0)"),
         (s_holes, G, "(cover < 90.0)", "(cover < 50.0)"), (s_gone, G, "> 0.05 * len(full)", "> 0.5 * len(full)"), (s_control, G, '"NO VERDICT" if not misses else ', ""), (s_ref, G, '<= "2026-03-27"', '<= "2026-04-27"'),
         (p_ok, P, "if m in KEEP]", "]"), (p_error, P, "good &= bool(cs) and not note", "pass"), (p_stray, P, "if not FIRST <= t.date() <= LAST:", "if False:"),
         (d_inside, Q, "k + ca - pb)", "k + ca - pa)"), (d_above, Q, '"above" if x["f"] > x["buy"]', '"above" if x["f"] > x["buy"] + 9'), (d_below, Q, 'sum(x["f"] < x["top_sell"] for x in r)', '0'),
         (d_clock, Q, "futs[e].get(m + k)", "futs[e].get(m - k)"), (d_tilt, Q, "if k > F]", "if k < F]"), (d_hours, Q, '(N.stop(day) - m) / 60.0', '(930 - m) / 60.0'), (d_same, Q, "> 1e-6:", "> 1e6:"),
         (d_days, Q, "(23, 24, 25, 28, 29)", "(22, 23, 24, 25, 28)")]

class M: pass
def load(d):
    s = types.ModuleType("fyers_pull_chain_1m"); s.__file__ = os.path.join(d, "puller.py"); open(s.__file__, "w").write("x"); sys.modules["fyers_pull_chain_1m"] = s
    m = M(); sys.path.insert(0, d)
    for n in NAMES: sys.modules.pop(n, None)
    for n in NAMES: setattr(m, n, importlib.import_module(n))
    return m

def main():
    here, bad = os.getcwd(), 0
    for cell, name, old, new in CELLS:
        res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="spt") as t:
                d = pathlib.Path(t) / "docs/research/data"; d.mkdir(parents=True)
                for n in NAMES:
                    s = (HERE / (n + ".py")).read_text(encoding="utf-8")
                    if n + ".py" == name: assert s.count(old) == 1, (cell.__name__, "mutation target", s.count(old)); s = s.replace(old, new) if broken else s
                    (d / (n + ".py")).write_text(s, encoding="utf-8")
                os.chdir(d); keep = list(sys.path)
                try: cell(load(str(d))); res.append(True)
                except (AssertionError, SystemExit, KeyError, IndexError, ValueError, NameError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, type(e).__name__, str(e)[-1500:])
                finally: os.chdir(here); sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-12s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-SPOT", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
