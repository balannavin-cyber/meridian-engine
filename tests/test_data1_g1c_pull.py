"""Tests for docs/research/data/data1_g1c_pull.py. No network. Run: python tests/test_data1_g1c_pull.py
A stand-in for the puller writes one file an expiry and, like the real one, leaves an expiry unfinished when a call failed."""
import contextlib, importlib, io, json, os, pathlib, sys, tempfile, types

HERE = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data"
sys.dont_write_bytecode = True
EXP = {"2025-05-19": ["2025-05-22", "2025-05-29"], "2025-08-18": ["2025-08-21", "2025-08-28"], "2025-11-10": ["2025-11-11", "2025-11-18", "2025-11-25"], "2026-01-19": ["2026-01-20", "2026-01-27", "2026-02-03", "2026-02-24"]}
EXP["2025-05-19"].append("2025-06-05"); EXP["2025-08-18"].append("2025-09-02")

def go(answer=lambda e, k: {"s": "ok", "candles": [1]}, skip=()):
    m, n = types.ModuleType("fyers_pull_chain_1m"), {}
    m.login, m.flush_summary = (lambda: 1), (lambda: None)
    def run(fy, only=None):
        assert only == "NIFTY"; bad = 0
        for e in EXP[m.START]:
            if e in skip: continue
            d = os.path.join(m.OUT, "NIFTY"); os.makedirs(d, exist_ok=True); path = os.path.join(d, e + ".csv.gz")
            if os.path.exists(path): continue
            n[e] = n.get(e, 0) + 1
            r = m.call(lambda q: answer(e, n[e]), {"symbol": "NSE:NIFTYX%sCE" % e, "range_from": m.START, "range_to": m.END})
            if r.get("_failed"): open(path + ".err", "w").write("x"); bad += 1; continue
            open(path, "wb").write(b"x"); json.dump({"d0": m.START, "d1": min(e, m.END), "contracts": 400, "rows": 5}, open(path[:-7] + ".json", "w"))
        return bad
    m.run = run; sys.modules["fyers_pull_chain_1m"] = m
    for x in ("data1_pull", "data1_g1c_pull"): sys.modules.pop(x, None)
    g = importlib.import_module("data1_g1c_pull"); g.p.check_hours = lambda t=None: None; g.p.INTERVAL = 0
    g.p.time = types.SimpleNamespace(monotonic=__import__("time").monotonic, sleep=lambda s: None)
    def once():
        o = io.StringIO()
        with contextlib.redirect_stdout(o): rc = g.main()
        return rc, o.getvalue()
    return once, n

def complete():
    f, n = go(); rc, o = f(); assert rc == 0 and "G1c PULL COMPLETE" in o and "files 13  contracts 5200" in o, o
def missing():
    f, n = go(skip=("2025-11-18", "2025-11-25")); rc, o = f(); assert rc == 1 and "W3  NOT COMPLETE: no front and next for 2025-11-10, 2025-11-11, 2025-11-12" in o, o
def resumed():                                              # a lasting error leaves the expiry open; the next run asks for that one only
    f, n = go(lambda e, k: {"s": "error", "code": -99} if e == "2026-02-24" and k == 1 else {"s": "ok", "candles": [1]}); rc, o = f(); assert rc == 1 and "NOT COMPLETE: run the same command again" in o, o
    rc, o = f(); assert rc == 0 and n["2026-02-24"] == 2 and sum(n.values()) == 14, (n, o)
def limit():
    f, n = go(lambda e, k: {"s": "error", "code": 429, "message": "limit"} if e == "2025-08-28" else {"s": "ok", "candles": [1]}); rc, o = f(); assert rc == 1 and "rate-limit" in o and "2025-09-02" not in n, (n, o)
def old_file():
    s = pathlib.Path("data1_pull.py").read_text(); pathlib.Path("data1_pull.py").write_text(s.replace("last = r\n", "return r\n")); f, n = go()
    try: f()
    except SystemExit as e: assert "old one" in str(e); return
    raise AssertionError("ran with the old puller guard")
CELLS = [(complete, '("W4", "2026-01-19", "2026-01-23")', '("W4", "2026-01-19", "2026-02-28")'), (missing, "< 2:", "< 1:"), (resumed, "not bad and stopped", "stopped"), (limit, "good = check() and not bad and stopped is None", "good = True"),
         (old_file, 'if "last = r" not in', 'if "zzz" in')]

def main():
    here, bad = os.getcwd(), 0
    for cell, old, new in CELLS:
        res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="g1c") as t:
                for n in ("data1_pull.py", "data1_g1c_pull.py"):
                    s = (HERE / n).read_text(encoding="utf-8")
                    if n == "data1_g1c_pull.py": assert s.count(old) == 1, (cell.__name__, "mutation target"); s = s.replace(old, new) if broken else s
                    (pathlib.Path(t) / n).write_text(s, encoding="utf-8")
                os.chdir(t); keep = list(sys.path); sys.path.insert(0, t)
                try: cell(); res.append(True)
                except (AssertionError, SystemExit, KeyError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, str(e)[:1200])
                finally: os.chdir(here); sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-9s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-G1C-PULL", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
