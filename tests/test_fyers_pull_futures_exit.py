#!/usr/bin/env python3
"""Fix lane FIX1, 27 Dec (engine ruling on TD-DATA1-NEW-15): the two Fyers futures pullers must exit non-zero when a
contract's chunk still fails after the retries, or when an index's expiry list cannot be read. Offline: a fake
fyers_apiv3 module, no network, no login, no price read, sleeps stubbed, run in a temporary folder.

What each cell would catch (CLAUDE.md rule 0):
  F1 fyers_pull_futures.py, a contract's chunk answered s=error on every attempt: exit code 1 and the contract
     named in the output                                        -- red today (main() returns, exit 0)
  F2 fyers_pull_futures.py, one index's expiry_dates fails: exit 1 (that index is skipped whole)  -- red today
  F3 fyers_pull_futures.py, everything answers: exit 0          (the fix must not fail a clean run)
  E1 fyers_pull_futures_e5.py, an expired contract's chunk fails: exit 1, contract named          -- red today
  E2 fyers_pull_futures_e5.py, a live contract's chunk fails: exit 1                              -- red today
  E3 fyers_pull_futures_e5.py, everything answers: exit 0
  E4 fyers_pull_futures_e5.py, one index's expiry_dates fails (it goes on with the known live contracts, so the
     expired ones are missed): exit 1                                                             -- red today
  S1 fyers_pull_futures.py, a failing chunk: the "FAILED after retries" line and the contract are in
     fyers_futures_out/fut_summary.txt, not only on the screen (futures lane review, 27 Dec)      -- red on b204465
  S2 fyers_pull_futures_e5.py, the same for fyers_futures_out_e5/fut_summary.txt                 -- red on b204465
  S3 a clean run's summary carries no FAILED line, in either file
Run: python3 tests/test_fyers_pull_futures_exit.py   (exit 0 PASS, 1 FAIL)
"""
import contextlib
import importlib
import io
import os
import sys
import tempfile
import types
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "tools" / "fyers_pull"
sys.path.insert(0, str(HERE))
ERR = {"s": "error", "code": -99, "message": "Something went wrong"}
BAR = [1775533500, 10.0, 11.0, 9.5, 10.5, 100, 5000]
COLS = ["t", "o", "h", "l", "c", "v", "open_interest"]
SC = {}


class FakeFy:
    def __init__(self, *a, **k):
        pass

    def expiry_dates(self, p):
        if p["symbol"] in SC.get("bad_expiry_idx", ()):
            return dict(ERR)
        return {"s": "ok", "data": {"expiry_dates": {"futures": ["2026-11-24"], "options": []}}}

    def history_underlying_symbols(self, p):
        return {"s": "ok", "data": {"contracts": {"futures": []}}}

    def fno_historical_data(self, p):
        if SC.get("bad_expired") and p["symbol"].startswith(SC["bad_expired"]):
            return dict(ERR)
        return {"s": "ok", "candles": [list(BAR)], "columns": COLS}

    def history(self, p):
        if SC.get("bad_live") and p["symbol"].startswith(SC["bad_live"]):
            return dict(ERR)
        return {"s": "ok", "candles": [list(BAR)]}


class FakeSession:
    def __init__(self, *a, **k):
        pass

    def generate_authcode(self):
        return "https://example.invalid/login"

    def set_token(self, c):
        pass

    def generate_token(self):
        return {"access_token": "fake"}


fm = types.ModuleType("fyers_apiv3.fyersModel")
fm.FyersModel, fm.SessionModel = FakeFy, FakeSession
pkg = types.ModuleType("fyers_apiv3")
pkg.fyersModel = fm
sys.modules["fyers_apiv3"], sys.modules["fyers_apiv3.fyersModel"] = pkg, fm


def run(modname, scenario):
    SC.clear()
    SC.update(scenario)
    mod = importlib.import_module(modname)
    mod.time.sleep = lambda s: None
    if hasattr(mod, "getpass"):
        mod.getpass.getpass = lambda prompt="": "fake"
    if hasattr(mod, "_read"):
        mod._read = lambda name: "fake"
    import builtins
    builtins.input = lambda prompt="": "https://127.0.0.1/?auth_code=fake"
    old, tmp = os.getcwd(), tempfile.mkdtemp()
    os.chdir(tmp)
    out = io.StringIO()
    code = 0
    try:
        with contextlib.redirect_stdout(out):
            mod.main()
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
    finally:
        os.chdir(old)
    summ = ""
    for d in ("fyers_futures_out", "fyers_futures_out_e5"):
        f = os.path.join(tmp, d, "fut_summary.txt")
        if os.path.exists(f):
            summ = open(f).read()
    return code, out.getvalue(), summ


fails = []
SUMM = {}
cases = [
    ("F1", "fyers_pull_futures", {"bad_expired": "NSE:NIFTY"}, 1, "NSE:NIFTY26NOVFUT"),
    ("F2", "fyers_pull_futures", {"bad_expiry_idx": ("BSE:SENSEX-INDEX",)}, 1, None),
    ("F3", "fyers_pull_futures", {}, 0, None),
    ("E1", "fyers_pull_futures_e5", {"bad_expired": "BSE:SENSEX"}, 1, "BSE:SENSEX26NOVFUT"),
    ("E2", "fyers_pull_futures_e5", {"bad_live": "NSE:NIFTY27JAN"}, 1, "NSE:NIFTY27JANFUT"),
    ("E3", "fyers_pull_futures_e5", {}, 0, None),
    ("E4", "fyers_pull_futures_e5", {"bad_expiry_idx": ("NSE:NIFTY50-INDEX",)}, 1, None),
]
for cell, modname, scen, want, name in cases:
    code, text, summ = run(modname, scen)
    SUMM[cell] = summ
    if code != want:
        fails.append("%s %s: exit %s, want %s" % (cell, modname, code, want))
    elif name and name not in text:
        fails.append("%s %s: contract %s not named" % (cell, modname, name))
for cell, name in (("F1", "NSE:NIFTY26NOVFUT"), ("E1", "BSE:SENSEX26NOVFUT")):
    s = SUMM.get(cell, "")
    if "FAILED after retries" not in s or name not in s.split("FAILED after retries")[-1]:
        fails.append("%s the FAILED line naming %s is not in fut_summary.txt" % ("S1" if cell == "F1" else "S2", name))
if "FAILED" in SUMM.get("F3", "") + SUMM.get("E3", ""):
    fails.append("S3 a clean run's fut_summary.txt carries a FAILED line")

for f in fails:
    print("FAIL", f)
print("FYERS FUTURES EXIT PASS (10/10)" if not fails else "FYERS FUTURES EXIT FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
