#!/usr/bin/env python3
"""MR-DATA DATA1: the overlap pull (plan section 4, DX-13 and DX-16) and the ten-name stock probe.

Run on the Local PC FROM C:\\fyers_test, where fyers_pull_chain_1m.py lives; that file is used unchanged.
Writes local files only, under data1_pull_out\\. Touches no database.

Engine conditions, 24 Dec 2026 (ruling on R5), enforced here in the one function every chain call goes through:
  - outside market hours: no call Mon-Fri 08:30 to 15:45 IST, except on a listed closed day;
  - at most 300 calls in any minute (paced at 0.21 s, and counted);
  - the first rate-limit answer stops the run. Nothing is retried after it.
A finished expiry is skipped on a re-run, so a stopped run is resumed by running it again.
"""
import collections
import glob
import hashlib
import json
import os
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.getcwd())
import fyers_pull_chain_1m as m  # noqa: E402

IST = timezone(timedelta(hours=5, minutes=30))
ROOT = "data1_pull_out"
INTERVAL = 0.21
MAX_PER_MIN = 300
RETRIES = 3
MIN_FREE = 1_000_000_000
CLOSED_DAYS = {"2026-12-25"}
PARTS = [("A", "2026-10-05", "2026-10-30"), ("B1", "2025-06-16", "2025-06-20"), ("B2", "2025-09-15", "2025-09-19"),
         ("B3", "2025-12-15", "2025-12-19"), ("B4", "2026-03-09", "2026-03-13"), ("C", "2026-08-31", "2026-09-22")]
# expiries and contracts listed by the plan-only run of 24 Dec 2026, 18:17 IST
EXPECTED = {("A", "NIFTY"): (7, 3526), ("A", "SENSEX"): (7, 3016), ("B1", "NIFTY"): (3, 1501), ("B1", "SENSEX"): (3, 1222),
            ("B2", "NIFTY"): (3, 1428), ("B2", "SENSEX"): (3, 1124), ("B3", "NIFTY"): (3, 1411), ("B3", "SENSEX"): (3, 1256),
            ("B4", "NIFTY"): (4, 2200), ("B4", "SENSEX"): (3, 1712), ("C", "NIFTY"): (5, 2400), ("C", "SENSEX"): (5, 1874)}
PROBE = ["HDFCBANK", "BAJFINANCE", "RELIANCE", "INFY", "TCS", "SBIN", "ETERNAL", "ZOMATO", "TMPV", "TATAMOTORS"]

_sent = collections.deque()


class Stop(SystemExit):
    pass


def now_ist():
    return datetime.now(IST)


def check_hours(t=None):
    t = t or now_ist()
    if t.weekday() < 5 and t.date().isoformat() not in CLOSED_DAYS and "08:30" <= t.strftime("%H:%M") < "15:45":
        raise Stop("STOPPED: %s is inside market hours (08:30 to 15:45 IST)" % t.strftime("%a %d %b %H:%M"))


def is_rate_limit(r):
    if isinstance(r, dict):
        msg = str(r.get("message", "")).lower()
        return r.get("code") == 429 or "limit" in msg or "too many" in msg
    return "429" in str(r) or "too many" in str(r).lower()


def guarded_call(fn, params):
    """Takes the place of the puller's call(): same answers, but no retry after a rate-limit error."""
    last = {"s": "exception", "message": "not called"}
    for k in range(RETRIES):
        check_hours()
        if _sent:
            wait = INTERVAL - (time.monotonic() - _sent[-1])
            if wait > 0:
                time.sleep(wait)
        while _sent and time.monotonic() - _sent[0] >= 60:
            _sent.popleft()
        if len(_sent) >= MAX_PER_MIN:
            time.sleep(max(0.0, 60 - (time.monotonic() - _sent[0])))
        _sent.append(time.monotonic())
        try:
            r = fn(params)
        except Exception as e:  # network or SDK error
            if is_rate_limit(repr(e)):
                raise Stop("STOPPED at the first rate-limit error: %s" % repr(e)[:200])
            last = {"s": "exception", "message": repr(e)[:200]}
            time.sleep(2 * (k + 1))
            continue
        if not isinstance(r, dict):
            last = {"s": "bad_type", "message": str(r)[:200]}
            time.sleep(2 * (k + 1))
            continue
        if is_rate_limit(r):
            raise Stop("STOPPED at the first rate-limit error: %s" % json.dumps(r)[:200])
        return r
    return dict(last, _failed=True)


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def pull(fy):
    bad = 0
    for tag, a, b in PARTS:
        m.START, m.END, m.OUT = a, b, os.path.join(ROOT, tag)
        if shutil.disk_usage(".").free < MIN_FREE:
            raise Stop("STOPPED: less than 1 GB free on this disk")
        print("\n##### part", tag, flush=True)
        bad += m.run(fy)
    return bad


def check_and_manifest():
    """Counts every finished expiry against the plan-only run, and records each file's sha256."""
    ok, lines, tot_c, tot_r, tot_b = True, [], 0, 0, 0
    print("\n##### CHECK")
    for (tag, name), (n_exp, n_con) in EXPECTED.items():
        folder = os.path.join(ROOT, tag, name)
        done = []
        for p in sorted(glob.glob(os.path.join(folder, "*.csv.gz"))):
            side = p[:-len(".csv.gz")] + ".json"
            if not os.path.exists(side):
                continue
            with open(side) as f:
                s = json.load(f)
            done.append(s["contracts"])
            tot_r += s["rows"]
            tot_b += os.path.getsize(p)
            lines.append("%s  %s  rows %d" % (sha(p), p.replace("\\", "/"), s["rows"]))
        good = (len(done), sum(done)) == (n_exp, n_con)
        ok &= good
        tot_c += sum(done)
        print("%-3s %-6s expiries %d of %d  contracts %d of %d  %s" % (
            tag, name, len(done), n_exp, sum(done), n_con, "OK" if good else "DIFFERENT"))
    lines.append("%s  fyers_pull_chain_1m.py" % sha(m.__file__))
    lines.append("%s  data1_pull.py" % sha(os.path.abspath(__file__)))
    man = os.path.join(ROOT, "MANIFEST.txt")
    with open(man, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("files %d  contracts %d  rows %d  MB %.0f  manifest sha256 %s" % (len(lines) - 2, tot_c, tot_r, tot_b / 1e6, sha(man)))
    return ok


def candles(fy, sym, res, ranges):
    out, note = [], ""
    for a, b in ranges:
        r = guarded_call(lambda p: fy.history(data=p), {"symbol": sym, "resolution": res, "date_format": "1",
                                                      "range_from": a, "range_to": b, "cont_flag": "0"})
        if r.get("candles"):
            out += r["candles"]
        else:
            note = "%s/%s %s" % (r.get("s"), r.get("code"), str(r.get("message", ""))[:60])
    return out, note


def describe(cs):
    """Sessions, first and last day, and the largest move between one session's last close and the next."""
    day = {}
    for c in cs:
        day.setdefault(datetime.fromtimestamp(c[0], IST).date(), []).append(c[4])
    ds = sorted(day)
    if not ds:
        return "none"
    big = max(((abs(day[y][-1] / day[x][-1] - 1), y, day[y][-1] / day[x][-1] - 1) for x, y in zip(ds, ds[1:])), default=(0, ds[0], 0))
    return "days %d  %s..%s  bars %d  largest move %+.1f %% on %s" % (len(ds), ds[0], ds[-1], len(cs), 100 * big[2], big[1])


def probe(fy):
    """2025 only. An unadjusted 1:1 bonus shows as a move of about -50 %."""
    print("\n##### STOCK PROBE")
    for s in PROBE:
        sym = "NSE:%s-EQ" % s
        d, n1 = candles(fy, sym, "D", [("2025-01-01", "2025-12-31")])
        i, n2 = candles(fy, sym, "5", [("2025-04-01", "2025-06-30"), ("2025-07-01", "2025-09-30"), ("2025-10-01", "2025-12-31")])
        print("%-11s daily  %s %s" % (s, describe(d), n1), flush=True)
        print("%-11s 5-min  %s %s" % ("", describe(i), n2), flush=True)


def main():
    check_hours()
    m.call = guarded_call
    os.makedirs(ROOT, exist_ok=True)
    fy = m.login()
    print("##### data1_pull  %s" % now_ist().strftime("%Y-%m-%d %H:%M IST"), flush=True)
    bad, stopped = 1, None
    try:
        bad = pull(fy)
    except SystemExit as e:
        stopped = e
        m.flush_summary()
        print("\n%s" % e)
    ok = check_and_manifest()
    if stopped is None:
        try:
            probe(fy)
        except SystemExit as e:
            stopped = e
            print("\n%s" % e)
    good = ok and not bad and stopped is None
    print("\nfinished %s  RESULT %s" % (now_ist().strftime("%H:%M IST"), "COMPLETE" if good else "NOT COMPLETE"))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
