"""Tests for docs/research/data/data1_pull.py. No network. Run: python tests/test_data1_pull.py
Each cell is also run against a broken copy of the script, and must fail there."""
import contextlib, importlib.util, io, os, pathlib, sys, tempfile
from datetime import datetime

SRC = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data/data1_pull.py"
STUB = '''
import json, os
START = END = OUT = None
SKIP = ()
def call(fn, p): raise RuntimeError("the puller's own call was used")
def login(): return FY
def flush_summary(): pass
def run(fy):
    tag = os.path.basename(OUT)
    for name in ("NIFTY", "SENSEX"):
        n, c = EXP[(tag, name)]
        for i in range(n):
            if (tag, name, i) in SKIP: continue
            r = call(fy.fno, {})
            d = os.path.join(OUT, name); os.makedirs(d, exist_ok=True)
            open(os.path.join(d, "e%d.csv.gz" % i), "wb").write(b"x")
            json.dump({"contracts": c - (n - 1) if i == 0 else 1, "rows": 2}, open(os.path.join(d, "e%d.json" % i), "w"))
    return 0
'''


class Clock:
    def __init__(s): s.t = 1000.0
    def monotonic(s): return s.t
    def sleep(s, x): s.t += x


class Fy:
    def __init__(s, clock): s.calls, s.limit_at, s.clock, s.raise_it, s.ranges = [], None, clock, False, []
    def answer(s):
        s.calls.append(s.clock.t)
        if s.limit_at and len(s.calls) >= s.limit_at:
            if s.raise_it: raise IOError("HTTP 429")
            return {"s": "error", "code": 429, "message": "request limit reached"}
        return {"s": "ok"}
    def fno(s, p): return s.answer()
    def history(s, data):
        s.ranges.append((data["range_from"], data["range_to"]))
        r = s.answer()
        return dict(r, candles=[[1756093500, 1, 1, 1, 100.0, 1], [1756179900, 1, 1, 1, 50.0, 1]]) if r["s"] == "ok" else r


def load(tmp, src):
    (tmp / "fyers_pull_chain_1m.py").write_text(STUB)
    (tmp / "d.py").write_text(src)
    os.chdir(tmp)
    for k in ("fyers_pull_chain_1m", "d"): sys.modules.pop(k, None)
    sys.path[:] = [p for p in sys.path if "data1t" not in p]
    sys.path.insert(0, str(tmp))
    sp = importlib.util.spec_from_file_location("d", tmp / "d.py"); d = importlib.util.module_from_spec(sp); sp.loader.exec_module(d)
    c = Clock(); d.time = c; fy = Fy(c)
    d.m.FY, d.m.EXP = fy, d.EXPECTED
    d.now_ist = lambda: datetime(2026, 12, 24, 21, 0, tzinfo=d.IST)
    return d, fy, c


def go(d):
    o = io.StringIO()
    with contextlib.redirect_stdout(o):
        rc = d.main()
    return rc, o.getvalue()


def complete(d, fy, c):
    rc, o = go(d)
    assert rc == 0 and "RESULT COMPLETE" in o and "contracts 22670" in o and "files 49" in o, o
    assert "largest move -50.0 %" in o

def pace(d, fy, c):
    for _ in range(700): d.guarded_call(fy.fno, {})
    for i in range(len(fy.calls)):
        assert sum(1 for t in fy.calls[i:i + 400] if t < fy.calls[i] + 60) <= 300

def limit_stops(d, fy, c):
    fy.limit_at = 5
    rc, o = go(d)
    assert len(fy.calls) == 5, len(fy.calls)
    assert rc == 1 and "NOT COMPLETE" in o and "rate-limit" in o

def limit_raised_stops(d, fy, c):
    fy.limit_at, fy.raise_it = 5, True
    rc, o = go(d)
    assert len(fy.calls) == 5 and rc == 1

def hours(d, fy, c):
    T = lambda *a: datetime(*a, tzinfo=d.IST)
    for t, stop in ((T(2026, 12, 24, 8, 29), 0), (T(2026, 12, 24, 8, 30), 1), (T(2026, 12, 24, 15, 44), 1), (T(2026, 12, 24, 15, 45), 0),
                    (T(2026, 12, 25, 11, 0), 0), (T(2026, 12, 26, 11, 0), 0), (T(2026, 12, 28, 11, 0), 1)):
        try: d.check_hours(t); got = 0
        except SystemExit: got = 1
        assert got == stop, t

def hours_mid_run(d, fy, c):
    d.now_ist = lambda: datetime(2026, 12, 28, 8, 29 if len(fy.calls) < 3 else 30, tzinfo=d.IST)
    rc, o = go(d)
    assert len(fy.calls) == 3 and rc == 1 and "market hours" in o

def missing_expiry(d, fy, c):
    d.m.SKIP = (("B4", "NIFTY", 3),)
    rc, o = go(d)
    assert rc == 1 and "DIFFERENT" in o

def windows(d, fy, c):
    go(d)
    assert [p[1:] for p in d.PARTS][-1] == ("2026-08-31", "2026-09-22")
    assert max(b for _, _, b in d.PARTS) <= "2026-10-30" and max(b for _, b in fy.ranges) <= "2025-12-31"


def error_retried(d, fy, c):                              # one passing error is asked again; a lasting one is FAILED, never "no data"
    seen = []
    def once(p): seen.append(1); return {"s": "error", "code": -99, "message": "x"} if len(seen) == 1 else {"s": "ok", "candles": [1]}
    r = d.guarded_call(once, {}); assert r["s"] == "ok" and len(seen) == 2, (r, seen)
    r = d.guarded_call(lambda p: {"s": "error", "code": -99, "message": "x"}, {}); assert r.get("_failed") and r["code"] == -99, r
    assert d.guarded_call(lambda p: {"s": "no_data", "candles": []}, {}) == {"s": "no_data", "candles": []}


CELLS = [(complete, 'print("%-11s daily', 'continue; print("%-11s daily'),
         (pace, "MAX_PER_MIN = 300\n", "MAX_PER_MIN = 9999\nINTERVAL = 0.15\n"),
         (limit_stops, "        if is_rate_limit(r):\n            raise Stop(", "        if is_rate_limit(r):\n            continue\n            raise Stop("),
         (limit_raised_stops, "if is_rate_limit(repr(e)):", "if False:"),
         (hours, '"08:30" <=', '"09:15" <='),
         (hours_mid_run, "    for k in range(RETRIES):\n        check_hours()", "    for k in range(RETRIES):\n        pass"),
         (error_retried, 'if r.get("s") == "error" and not', 'if False and not'),
         (missing_expiry, "ok &= good", "ok &= True"),
         (windows, '"2026-10-30")', '"2026-12-02")')]


def main():
    text, here, bad = SRC.read_text(encoding="utf-8"), os.getcwd(), 0
    for cell, old, new in CELLS:
        res = []
        assert text.count(old) >= 1, (cell.__name__, "mutation target missing")
        for src in (text, text.replace(old, new, 1)):
            with tempfile.TemporaryDirectory(prefix="data1t") as t:
                try: cell(*load(pathlib.Path(t), src)); res.append(True)
                except (AssertionError, SystemExit): res.append(False)
                finally: os.chdir(here)
        good = res == [True, False]; bad += not good
        print("%-20s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-PULL", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
