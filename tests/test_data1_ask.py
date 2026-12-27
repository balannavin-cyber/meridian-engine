"""Tests for data1_ask.py and the refused-contract log of data1_pull.py. No network. Run: python tests/test_data1_ask.py
A stand-in for the puller lists two expiries and walks through every contract. Each cell must fail on a broken copy."""
import contextlib, importlib, io, os, pathlib, sys, tempfile, types

HERE = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data"
sys.dont_write_bytecode = True
CODE = {"2025-12-16": "25D16", "2025-12-23": "25D23", "2025-12-30": "25DEC"}

def puller(asked, answer):
    m = types.ModuleType("fyers_pull_chain_1m"); m.__file__ = "x"; m.to_iso = lambda x: str(x)[:10]
    class Fy:
        def options(self, q): return {"s": "ok", "data": {"contracts": {"options": ["NSE:NIFTY%s%d%s" % (CODE[q["expiry_date"]], k, t) for k in (17000, 27400, 27450, 27500) for t in ("CE", "PE")]}}}
        def expiries(self, q): return {"s": "ok", "data": {"expiry_dates": {"options": list(CODE)}}}
        def bars(self, q): asked.append(q["symbol"]); return answer(q["symbol"])
    m.login = Fy
    def run(fy, only=None):
        assert only == "NIFTY"
        for e in m.call(fy.expiries, {"symbol": "NSE:NIFTY50-INDEX", "range_from": m.START, "range_to": "2026-02-02", "date_format": "1"})["data"]["expiry_dates"]["options"]:
            r = m.call(fy.options, {"symbol": "NSE:NIFTY50-INDEX", "expiry_date": e})
            for s in r["data"]["contracts"]["options"]:
                m.call(fy.bars, {"symbol": s, "resolution": "1", "range_from": m.START, "range_to": min(m.END, e)})
        return 0
    m.run = run; m.flush_summary = lambda: None
    return m

def go(d, answer=lambda s: {"s": "error", "code": -99, "message": "refused"}):
    asked = []; sys.modules["fyers_pull_chain_1m"] = puller(asked, answer)
    for n in ("data1_pull", "data1_ask"): sys.modules.pop(n, None)
    a = importlib.import_module("data1_ask"); a.p.check_hours = lambda t=None: None; a.p.INTERVAL = 0
    a.p.time = types.SimpleNamespace(monotonic=__import__("time").monotonic, sleep=lambda x: None)      # no real waiting between retries
    o = io.StringIO()
    with contextlib.redirect_stdout(o): a.main()
    return asked, o.getvalue(), a

FOUR = ["NSE:NIFTY25D1627400CE", "NSE:NIFTY25D1627400PE", "NSE:NIFTY25D1627450CE", "NSE:NIFTY25DEC17000CE"]
def only_four(d):
    asked, o, _ = go(d); assert asked == [s for s in FOUR for _ in range(3)] and '"lists": 4, "bars": 4, "answered here": 20' in o and "with bars now: 0 of 4" in o and "code -99" in o, (asked, o)
def data_back(d):
    asked, o, _ = go(d, lambda s: {"s": "ok", "candles": [[1765770300, 1, 1, 1, 1, 5, 7], [1765792740, 1, 1, 1, 1, 5, 7]]}); assert "with bars now: 4 of 4" in o and "bars 2  first 15 Dec 09:15  last 15 Dec 15:29" in o and not os.path.exists("data1_refused.csv"), o
def named(d):
    go(d); x = open("data1_refused.csv", encoding="utf-8").read().splitlines(); assert len(x) == 5 and x[0].startswith("asked_ist,symbol") and all(s in "\n".join(x) for s in FOUR) and ",error,-99,refused" in x[1], x
def plain(d):                                              # 'no data' is not a refusal
    go(d, lambda s: {"s": "no_data", "candles": []}); assert not os.path.exists("data1_refused.csv")
def unknown(d):
    _, _, a = go(d)
    try: a.ask(lambda q: {"s": "ok"}, {"symbol": "NSE:NIFTY26JAN20000CE", "range_from": "x"})
    except SystemExit as e: assert "in no list" in str(e); return
    raise AssertionError("a contract outside the lists was let through")

A, P = "data1_ask.py", "data1_pull.py"
CELLS = [(only_four, A, "if not NAME.match(sym):", 'if "range_from" not in params:'), (data_back, A, 'bool(r.get("candles"))', "False"), (named, P, "    note_refused(params, r)\n", ""),
         (plain, P, ' or (r.get("s") == "no_data" and r.get("code") in (None, 200))', ""), (unknown, A, "if sym not in where:", "if False:")]

def main():
    here, bad = os.getcwd(), 0
    for cell, name, old, new in CELLS:
        res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="ask") as t:
                for n in (A, P):
                    s = (HERE / n).read_text(encoding="utf-8")
                    if n == name: assert s.count(old) == 1, (cell.__name__, "mutation target"); s = s.replace(old, new) if broken else s
                    (pathlib.Path(t) / n).write_text(s, encoding="utf-8")
                os.chdir(t); keep = list(sys.path); sys.path.insert(0, t)
                try: cell(t); res.append(True)
                except (AssertionError, SystemExit, KeyError, FileNotFoundError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, str(e)[:900])
                finally: os.chdir(here); sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-10s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-ASK", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
