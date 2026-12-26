#!/usr/bin/env python3
"""MR-DATA: asks Fyers once more for four NIFTY contracts the pull of 26 Dec 2026 holds no bar of (engine, 26 Dec, ~22:25 IST).

Run on the Local PC FROM C:\\fyers_test, beside data1_pull.py and fyers_pull_chain_1m.py (used unchanged).   python -u data1_ask.py
Outside market hours, under the limits of data1_pull.py. Loads nothing. The question: does Fyers refuse these contracts for good, or did
the first pull fail on them once?
Only the four named contracts are asked for. The puller walks through every contract of the week; for all the others this script answers
"no data" itself, and no call is made. The lists of expiries and contracts are asked for as usual.
"""
import json
import os
import re
import sys
from datetime import datetime

sys.path.insert(0, os.getcwd())
import data1_pull as p  # noqa: E402

WANTED = [("2025-12-16", "27400CE"), ("2025-12-16", "27400PE"), ("2025-12-16", "27450CE"), ("2025-12-30", "17000CE")]
OUT, NAME = "data1_ask_out", re.compile(r"(?:NSE|BSE):[A-Z]+[0-9A-Z]+?(?:CE|PE)$")
where, answers, sent = {}, {}, {"lists": 0, "bars": 0, "answered here": 0}


def names(x):
    if isinstance(x, str):
        return [x] if NAME.match(x) else []
    return [n for y in (x.values() if isinstance(x, dict) else x if isinstance(x, (list, tuple)) else ()) for n in names(y)]


def ask(fn, params):
    sym = str(params.get("symbol"))
    if not NAME.match(sym):                          # a list of expiries or of contracts, asked by the index name
        sent["lists"] += 1
        r = p.guarded_call(fn, params)
        if "expiry_date" in params:
            for n in names(r):
                where[n] = p.m.to_iso(params["expiry_date"])
        return r
    if sym not in where:
        raise p.Stop("STOPPED: bars asked for a contract that is in no list: %s" % sym)
    key = next((w for w in WANTED if w[0] == where[sym] and sym.endswith(w[1])), None)
    if key is None:
        sent["answered here"] += 1
        return {"s": "no_data", "candles": []}
    sent["bars"] += 1
    if sent["bars"] > 8:
        raise p.Stop("STOPPED: more bar calls than four contracts can need")
    r = p.guarded_call(fn, params)
    answers.setdefault(key, []).append((sym, params["range_from"], params.get("range_to"), r))
    return r


def say(key):
    if key not in answers:
        return "%s %-8s NOT IN FYERS' LIST: never asked" % key
    out = []
    for sym, a, b, r in answers[key]:
        c = r.get("candles") or []
        t = [datetime.fromtimestamp(x[0], p.IST).strftime("%d %b %H:%M") for x in (c[0], c[-1])] if c else ["-", "-"]
        out.append("%s %-8s %s  %s to %s  status %s  code %s  bars %d  first %s  last %s  %s" % (
            key + (sym, a, b, r.get("s"), r.get("code"), len(c), t[0], t[1], str(r.get("message", ""))[:80])))
    return "\n".join(out)


def main():
    p.check_hours()
    p.m.call, p.m.START, p.m.END, p.m.OUT = ask, "2025-12-15", "2025-12-19", OUT
    os.makedirs(OUT, exist_ok=True)
    fy = p.m.login()
    p.m.run(fy, only="NIFTY")
    print("\n##### ANSWERS, asked %s" % p.now_ist().strftime("%Y-%m-%d %H:%M IST"))
    for key in WANTED:
        print(say(key))
    print("calls made: %s" % json.dumps(sent))
    got = sum(bool(r.get("candles")) for v in answers.values() for *_, r in v)
    print("ASK COMPLETE  contracts with bars now: %d of %d" % (got, len(WANTED)) if len(answers) == len(WANTED) else "ASK INCOMPLETE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
