"""Tests for docs/research/data/data1_open_lag.py. No network, no database. Run: python tests/test_data1_open_lag.py
Each cell is also run against a broken copy of the script, and must fail there."""
import contextlib, csv, gzip, importlib.util, io, os, pathlib, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data"
SRC = HERE / "data1_open_lag.py"
HEAD = ["underlying", "expiry", "strike", "opt", "ts_utc", "close", "volume", "oi"]


def bar(day, ist, oi, k="25000", opt="PE"):
    h, m = map(int, ist.split(":")); u = h * 60 + m - 330
    return ["NIFTY", "x", k, opt, "%sT%02d:%02d:00Z" % (day, u // 60, u % 60), 1, 1, oi]


def load(tmp, src):
    (tmp / "data1_cut.py").write_text((HERE / "data1_cut.py").read_text(encoding="utf-8"))
    os.chdir(tmp); sys.modules.pop("data1_cut", None); sys.path[:] = [p for p in sys.path if "lagt" not in p]
    (tmp / "g.py").write_text(src)
    sp = importlib.util.spec_from_file_location("g", tmp / "g.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
    return g


D, P = "2026-10-06", "2026-10-05"
# our 09:20 total is 1000; the bars stand at 900 at 09:20 (gap -10 %) and pass 1000 with the 09:22 bar, finished at 09:23
ROWS = [bar(D, "09:15", 700), bar(D, "09:19", 800), bar(D, "09:20", 850), bar(D, "09:21", 890), bar(D, "09:22", 905), bar(D, "09:40", 990),
        bar(P, "15:29", 100, "25100"), bar(P, "10:00", 40, "25100"), bar(D, "09:19", 9999, "25000", "CE")]


def plant(g, tmp, gap=-10.0, rows=ROWS):
    d = tmp / "data1_pull_out" / "A" / "NIFTY"; d.mkdir(parents=True)
    with gzip.open(d / (D + ".csv.gz"), "wt", newline="") as f:
        csv.writer(f).writerows([HEAD] + rows)
    g.FAILING = [(D, "front", D, "PE", gap)]


def go(g):
    with contextlib.redirect_stdout(io.StringIO()) as o: g.main()
    return o.getvalue()


def minute(g, tmp):
    plant(g, tmp); o = go(g)
    assert "09:23" in o and "largest 3 min" in o, o

def finished_only(g, tmp):
    plant(g, tmp); t = g.totals([((r[2], r[3]), g.epoch(r[4]), r[7]) for r in ROWS if r[3] == "PE"], D)
    assert (t[560], t[561], t[563]) == (900, 950, 1005), (t[560], t[561], t[563])

def carried(g, tmp):
    t = g.totals([((r[2], r[3]), g.epoch(r[4]), r[7]) for r in ROWS if r[3] == "PE"], D)
    assert t[560] - 800 == 100

def own_side(g, tmp):
    plant(g, tmp); assert "-5.000" in go(g)      # 950 of 1000 one minute later

def never(g, tmp):
    plant(g, tmp, -60.0); assert "never" in go(g)


CELLS = [(minute, "tot[m] >= target", "tot[m] > target * 1.02"), (finished_only, "// 60 + 1, []", "// 60, []"),
         (carried, "now[leg] = oi                                                     #", "pass  #"),
         (own_side, "if r[0][1] == side]", "]"), (never, "if hit else \"never\"", "if hit else \"15:10\"")]


def main():
    text, here, bad = SRC.read_text(encoding="utf-8"), os.getcwd(), 0
    for cell, old, new in CELLS:
        assert text.count(old) >= 1, (cell.__name__, "mutation target missing"); res = []
        for src in (text, text.replace(old, new, 1)):
            with tempfile.TemporaryDirectory(prefix="lagt") as t:
                try: cell(load(pathlib.Path(t), src), pathlib.Path(t)); res.append(True)
                except (AssertionError, SystemExit): res.append(False)
                finally: os.chdir(here)
        good = res == [True, False]; bad += not good
        print("%-14s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-LAG", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
