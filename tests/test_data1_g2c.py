"""Tests for docs/research/data/data1_g2c.py. No network, no database. Run: python tests/test_data1_g2c.py
Each cell is also run against a broken copy of the script, and must fail there."""
import contextlib, csv, gzip, importlib.util, io, json, os, pathlib, sys, tempfile
from datetime import datetime

HERE = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data"
SRC = HERE / "data1_g2c.py"
HEAD = ["underlying", "expiry", "strike", "opt", "ts_utc", "open", "high", "low", "close", "volume", "oi"]
PULLER = '''
import json, os
START = END = OUT = None
UNDERLYINGS = {"NIFTY": 1, "SENSEX": 2}
SKIP = ()
RAN = []
SENT = []
LOOK = "2026-12-28"
def call(fn, p): raise RuntimeError("the puller's own call was used")
def login(): return FY
def flush_summary(): pass
def keep(hm):
    if hm >= "15:30":
        return False
    return True
def run(fy, plan_only=False, test=False, only=None):
    SENT.append(call(lambda p: dict(p, s="ok"), {"range_from": "2026-10-30", "range_to": LOOK})["range_to"])
    for name in UNDERLYINGS:
        if only and name != only: continue
        RAN.append((name, START, END, plan_only))
        if plan_only: continue
        for e in ("2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23"):
            if e in SKIP: continue
            call(lambda p: {"s": "ok"}, {})
            d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
            open(os.path.join(d, e + ".csv.gz"), "wb").write(b"x")
            json.dump({"contracts": 1, "rows": 2}, open(os.path.join(d, e + ".json"), "w"))
    return 0
'''
DAYS = ["2026-10-30", "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"]


def bar(day, ist, oi, e):
    h, m = map(int, ist.split(":")); u = h * 60 + m - 330
    return ["NIFTY", e, "25000", "CE", "%sT%02d:%02d:00Z" % (day, u // 60, u % 60), 1, 1, 1, 5, 1, oi]


def plant(tmp, days=DAYS, last="15:39"):
    d = tmp / "data1_g2c_out" / "NIFTY"; d.mkdir(parents=True)
    for e in ("2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23"):
        rows = [b for x in days for b in (bar(x, "09:19", 100, e), bar(x, "15:29", 200, e), bar(x, last, 300, e))]
        with gzip.open(d / (e + ".csv.gz"), "wt", newline="") as f: csv.writer(f).writerows([HEAD] + rows)
        (d / (e + ".json")).write_text(json.dumps({"rows": len(rows), "contracts": 1, "d0": "2026-10-30", "d1": "2026-11-13"}))


def load(tmp, src, puller=PULLER):
    for n in ("data1_cut.py", "data1_pull.py", "data1_load.py"): (tmp / n).write_text((HERE / n).read_text(encoding="utf-8"))
    (tmp / "fyers_pull_chain_1m.py").write_text(puller); (tmp / "g.py").write_text(src); os.chdir(tmp)
    for k in ("data1_cut", "data1_pull", "data1_load", "fyers_pull_chain_1m", "g"): sys.modules.pop(k, None)
    sys.path[:] = [p for p in sys.path if "g2ct" not in p]; sys.path.insert(0, str(tmp))
    sp = importlib.util.spec_from_file_location("g", tmp / "g.py"); g = importlib.util.module_from_spec(sp); sp.loader.exec_module(g)
    import data1_pull as p
    p.now_ist = lambda: datetime(2026, 12, 26, 14, 0, tzinfo=p.IST); p.time = type("T", (), {"monotonic": staticmethod(lambda: 0.0), "sleep": staticmethod(lambda s: None)})
    return g


def run(g, *a):
    real = g.patched_puller
    def with_login():
        m = real(); m.FY = object(); g.M = m; return m
    g.patched_puller = with_login
    with contextlib.redirect_stdout(io.StringIO()) as o: rc = g.main(list(a))
    return rc, o.getvalue()


def cut_rows(tmp):
    with gzip.open(tmp / "data1_g2c_cut" / "D_NIFTY.csv.gz", "rt") as f: return list(csv.DictReader(f))


def stop_1540(g, tmp):
    assert g.patched_puller().keep("15:39") and not g.patched_puller().keep("15:40")
    assert '"15:30"' in (tmp / "fyers_pull_chain_1m.py").read_text()

def line_gone(g, tmp):
    (tmp / "fyers_pull_chain_1m.py").write_text(PULLER.replace('"15:30"', '"15:35"'))
    try: g.patched_puller()
    except SystemExit as e: assert "exactly once" in str(e); return
    assert False

def nifty_only(g, tmp):
    rc, o = run(g, "pull"); assert rc == 0 and "PULL COMPLETE" in o, o
    assert g.M.RAN == [("NIFTY", "2026-10-30", "2026-11-13", False)], g.M.RAN

def plan_pulls_nothing(g, tmp):
    rc, o = run(g, "plan"); assert g.M.RAN == [("NIFTY", "2026-10-30", "2026-11-13", True)] and "PLAN LISTED" in o

def today_capped(g, tmp):
    run(g, "plan"); assert g.M.SENT == ["2026-12-25"], g.M.SENT
    import datetime as t
    day = t.date(2026, 12, 26); c = lambda v: g.capped({"range_to": v}, day)["range_to"]
    assert c("2026-12-25") == "2026-12-25" and c("2026-12-26") == "2026-12-25" and c("2026-11-13") == "2026-11-13"
    mid = int(t.datetime(2026, 12, 26, tzinfo=g.d.IST).timestamp())
    assert c(mid + 5) == mid - 1 and c(str(mid + 5)) == str(mid - 1) and c(mid - 9) == mid - 9
    assert g.capped({"symbol": "x"}, day) == {"symbol": "x"}

def missing(g, tmp):
    real = g.patched_puller
    def skip():
        m = real(); m.SKIP = ("2026-11-17",); return m
    g.patched_puller = skip; rc, o = run(g, "pull"); assert rc == 1 and "PULL NOT COMPLETE" in o, o

def hours(g, tmp):
    import data1_pull as p
    p.now_ist = lambda: datetime(2026, 12, 28, 11, 0, tzinfo=p.IST)
    try: run(g, "pull")
    except SystemExit as e: assert "market hours" in str(e) and not os.path.isdir("data1_g2c_out"); return
    assert False

def anchor_only(g, tmp):
    plant(tmp); run(g, "cut"); r = [x for x in cut_rows(tmp) if x["asof_ts"].startswith("2026-10-30")]
    assert {x["asof_ts"] for x in r} == {"2026-10-30 10:10:00+00"} and all(x["oi"] == "300" for x in r) and len(r) == 4, r

def muhurat_out(g, tmp):
    plant(tmp, DAYS + ["2026-11-08"]); rc, o = run(g, "cut")
    assert "2026-11-08" in o and not any("2026-11-08" in x["asof_ts"] for x in cut_rows(tmp)), o

def last_minutes(g, tmp):
    plant(tmp, last="15:28")
    try: run(g, "cut")
    except SystemExit as e: assert "last minutes" in str(e); return
    assert False

def day_missing(g, tmp):
    plant(tmp, [x for x in DAYS if x != "2026-11-11"])
    try: run(g, "cut")
    except SystemExit as e: assert "2026-11-11" in str(e); return
    assert False


CELLS = [(stop_1540, "'if hm >= \"15:40\":'", "'if hm >= \"15:30\":'"), (line_gone, "src.count(OLD) != 1", "False"),
         (nifty_only, 'bad = m.run(fy, only="NIFTY")', "bad = m.run(fy)"), (plan_pulls_nothing, "plan_only=True, ", ""),
         (today_capped, "p.guarded_call(fn, capped(params, p.now_ist().date()))", "p.guarded_call(fn, params)"), (missing, "good = not bad and not miss", "good = not bad"), (hours, "    p.check_hours()\n", ""),
         (anchor_only, "if day == ANCHOR and minute != 15 * 60 + 40:", "if False:"), (muhurat_out, "if day != ANCHOR and day not in SESSIONS:", "if False:"),
         (last_minutes, "if absent or early:", "if absent:"), (day_missing, "if absent or early:", "if early:")]


def main():
    text, here, bad = SRC.read_text(encoding="utf-8"), os.getcwd(), 0
    for cell, old, new in CELLS:
        assert text.count(old) >= 1, (cell.__name__, "mutation target missing"); res = []
        for src in (text, text.replace(old, new, 1)):
            with tempfile.TemporaryDirectory(prefix="g2ct") as t:
                try: cell(load(pathlib.Path(t), src), pathlib.Path(t)); res.append(True)
                except (AssertionError, SystemExit, RuntimeError): res.append(False)
                finally: os.chdir(here)
        good = res == [True, False]; bad += not good
        print("%-19s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-G2C", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
