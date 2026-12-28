#!/usr/bin/env python3
"""Fix lane FIX1, 27 Dec (engine ruling): tools/fyers_pull/fyers_pull_chain.py, the 3-minute chain puller that filled
fyers_chain_bars_3m, is retired. It must refuse to run, before any login or call, and name the 1-minute puller.
  R1 loading the file stops with a non-zero SystemExit                              -- red today (it loads)
  R2 the message names fyers_pull_chain_1m.py                                       -- red today
  R3 the refusal comes before the imports: no fyers_apiv3, no getpass is needed to reach it
Run: python3 tests/test_fyers_pull_chain_retired.py   (exit 0 PASS, 1 FAIL)
"""
import importlib.util
import sys
from pathlib import Path

F = Path(__file__).resolve().parents[1] / "tools" / "fyers_pull" / "fyers_pull_chain.py"
fails = []
spec = importlib.util.spec_from_file_location("retired_chain3m", F)
mod = importlib.util.module_from_spec(spec)
sys.modules["getpass"] = None          # R3: importing getpass would now fail loudly
msg, code = None, None
try:
    spec.loader.exec_module(mod)
except SystemExit as e:
    code, msg = e.code, str(e.code)
except ImportError as e:
    fails.append("R3 the file reached its imports before refusing: %s" % e)
if not fails:
    if code in (None, 0):
        fails.append("R1 the file loaded without refusing (exit %r)" % code)
    elif "fyers_pull_chain_1m.py" not in (msg or ""):
        fails.append("R2 the refusal does not name fyers_pull_chain_1m.py: %r" % msg)
for f in fails:
    print("FAIL", f)
print("FYERS CHAIN 3M RETIRED PASS (3/3)" if not fails else "FYERS CHAIN 3M RETIRED FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
