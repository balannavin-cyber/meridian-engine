#!/usr/bin/env python3
"""TD-DATA1-NEW-15 (fix lane, FIX1, 27 Dec): tools/fyers_pull/fyers_pull_chain_1m.py must not file an
'error -99' answer as 'no data'. Offline: a fake Fyers client; no network, no price read, sleeps stubbed.

What each cell would catch (CLAUDE.md rule 0):
  M1 a contract answered -99 on every attempt: the expiry is NOT finished (no .csv.gz, no .json sidecar; an .err file
     instead), it counts as failed (pull_expiry returns 1) and is not counted as empty   -- red on the intake file
  M2 the failed contract's symbol is named in the run log                                -- red on the intake file
  M3 a contract answered -99 once, then with bars: it is asked again and its bars are kept; the expiry finishes
                                                                                        -- red on the intake file
  M4 a genuine 'no data' answer (s=no_data, or s=ok with no candles) still counts as empty and the expiry finishes
     (the fix must not turn real emptiness into failure)
  M5 run() returns a non-zero unfinished count when a contract is still failing, so the process exits 1
Run: python3 tests/test_fyers_pull_chain_1m_m99.py   (exit 0 PASS, 1 FAIL)
"""
import os
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools" / "fyers_pull"))
import fyers_pull_chain_1m as P  # noqa: E402

P.time.sleep = lambda s: None
P.MIN_INTERVAL = 0.0

NAME, IDX, EXP = "NIFTY", "NSE:NIFTY50-INDEX", "2026-04-07"
S_OK, S_BAD, S_EMPTY, S_FLAKY = ("NSE:NIFTY2640722000CE", "NSE:NIFTY2640722000PE",
                                 "NSE:NIFTY2640722100CE", "NSE:NIFTY2640722100PE")
BAR = [1775533500, 10.0, 11.0, 9.5, 10.5, 100, 5000]   # 2026-04-07 03:45 UTC = 09:15 IST
M99 = {"s": "error", "code": -99, "message": "Something went wrong"}


class Fake:
    def __init__(self, contracts, answers):
        self.contracts, self.answers, self.asked = contracts, answers, {}

    def history_underlying_symbols(self, p):
        return {"s": "ok", "data": {"contracts": {"options": [{"symbol": s} for s in self.contracts]}}}

    def fno_historical_data(self, p):
        s = p["symbol"]
        n = self.asked.get(s, 0)
        self.asked[s] = n + 1
        seq = self.answers[s]
        return dict(seq[min(n, len(seq) - 1)])


def ok():
    return {"s": "ok", "candles": [list(BAR)], "columns": ["t", "o", "h", "l", "c", "v", "open_interest"]}


def run_case(answers):
    tmp = tempfile.mkdtemp()
    P.OUT = tmp
    del P._lines[:]
    fy = Fake(sorted(answers), answers)
    bad = P.pull_expiry(fy, NAME, IDX, EXP, EXP, "2026-04-01", "2026-04-07", {"F"})
    folder = os.path.join(tmp, NAME)
    files = sorted(os.listdir(folder)) if os.path.isdir(folder) else []
    lines = list(P._lines)
    shutil.rmtree(tmp, ignore_errors=True)
    return bad, files, lines, fy.asked


fails = []
bad, files, lines, asked = run_case({S_OK: [ok()], S_BAD: [M99]})
finished = (EXP + ".csv.gz") in files or (EXP + ".json") in files
if bad != 1 or finished or (EXP + ".csv.gz.err") not in files:
    fails.append("M1 always -99: bad=%s files=%s (want bad=1, only an .err file)" % (bad, files))
if not any(S_BAD in ln for ln in lines):
    fails.append("M2 the failed contract %s is not named in the log" % S_BAD)
bad, files, lines, asked = run_case({S_OK: [ok()], S_FLAKY: [M99, ok()]})
summary = " ".join(lines)
if bad != 0 or (EXP + ".csv.gz") not in files or asked.get(S_FLAKY, 0) < 2 or "with_data 2 " not in summary:
    fails.append("M3 -99 then bars: bad=%s asked=%s files=%s (want asked twice, both contracts with data)"
                 % (bad, asked.get(S_FLAKY), files))
bad, files, lines, asked = run_case({S_OK: [ok()], S_EMPTY: [{"s": "no_data", "candles": []}],
                                     S_FLAKY: [{"s": "ok", "candles": []}]})
if bad != 0 or (EXP + ".csv.gz") not in files or "with_data 1 " not in " ".join(lines):
    fails.append("M4 genuine no-data: bad=%s files=%s (want finished, 1 with data)" % (bad, files))

tmp = tempfile.mkdtemp()
P.OUT = tmp


class FakeRun(Fake):
    def expiry_dates(self, p):
        return {"s": "ok", "data": {"expiry_dates": {"options": ["2026-04-07", "2026-04-09"], "futures": []}}}


P.START, P.END = "2026-04-06", "2026-04-06"
rf = FakeRun([S_OK, S_BAD], {S_OK: [ok()], S_BAD: [M99]})
P.build_plan = lambda isos: ({EXP: {"d0": "2026-04-06", "d1": "2026-04-06", "roles": {"F"}}}, [])
total = P.run(rf, only="NIFTY")
shutil.rmtree(tmp, ignore_errors=True)
if total < 1:
    fails.append("M5 run() reports %s unfinished items with a still-failing contract (want >= 1)" % total)

for f in fails:
    print("FAIL", f)
print("FYERS CHAIN 1M -99 PASS (5/5)" if not fails else "FYERS CHAIN 1M -99 FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
