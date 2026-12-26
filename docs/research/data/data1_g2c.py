#!/usr/bin/env python3
"""MR-DATA gate G2c (plan section 10): the November pull, its cut and its load. NIFTY only.

Run on the Local PC FROM C:\\fyers_test, where fyers_pull_chain_1m.py, data1_pull.py, data1_cut.py and data1_load.py live.
  python -u data1_g2c.py plan      lists the contracts; pulls no bar
  python -u data1_g2c.py pull      30 Oct to 13 Nov 2026, into data1_g2c_out\\ (a finished expiry is skipped on a re-run)
  python -u data1_g2c.py cut       makes data1_g2c_cut\\D_NIFTY.csv.gz; local files only
  python -u data1_g2c.py load --host H --user data1_w...   only after the engine has accepted DATA1_G2c_table_window_PROPOSED.sql

The shared puller drops every bar from 15:30 on; contracts traded to 15:40 in this window. Its file is NOT changed: this script
reads it, moves that one limit to 15:40 in memory, and stops if the line is not there exactly once.
Fyers refuses a range that ends today or later. The puller looks for expiries some weeks past END, so that one date is capped at yesterday
(26 Dec 2026: 13 Nov plus the look-ahead passes today). Every wanted expiry is long past, so nothing is lost.
The engine's pull limits are those of data1_pull.py: outside market hours, at most 300 calls a minute, stop at the first rate-limit error.
30 October gives only its 15:40 reading: it is the anchor for 2 November. A day not in SESSIONS (Muhurat, for one) is left out and named.
"""
import csv
import glob
import gzip
import json
import os
import shutil
import sys
import types

sys.path.insert(0, os.getcwd())
import data1_cut as d  # noqa: E402

PULLER = "fyers_pull_chain_1m.py"
OLD, NEW = 'if hm >= "15:30":', 'if hm >= "15:40":'
START, END, ROOT, OUT, NAME = "2026-10-30", "2026-11-13", "data1_g2c_out", "data1_g2c_cut", "D_NIFTY.csv.gz"
ANCHOR = "2026-10-30"
SESSIONS = ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"]
EXPIRIES = ["2026-11-03", "2026-11-09", "2026-11-17", "2026-11-23"]
MARKS = list(range(9 * 60 + 20, 15 * 60 + 11, 5)) + [15 * 60 + 30, 15 * 60 + 40]
SCOPE = " where asof_ts >= timestamptz '2026-10-30 15:40+05:30'"      # nothing loaded before this gate is that late


def patched_puller():
    with open(PULLER, encoding="utf-8") as f:
        src = f.read()
    if src.count(OLD) != 1:
        raise SystemExit("STOPPED: %s does not hold the line %s exactly once" % (PULLER, OLD))
    m = types.ModuleType("fyers_pull_chain_1m")
    m.__file__ = os.path.abspath(PULLER)
    sys.modules["fyers_pull_chain_1m"] = m
    exec(compile(src.replace(OLD, NEW), PULLER, "exec"), m.__dict__)
    return m


def capped(params, today):
    """The same request, with a range_to of today or later moved to yesterday. Text dates and epoch seconds are both understood."""
    if not isinstance(params, dict) or "range_to" not in params:
        return params
    old = str(params["range_to"])
    last = today - d.timedelta(days=1)
    if len(old) == 10 and old[4] == "-":
        return dict(params, range_to=last.isoformat()) if old >= today.isoformat() else params
    if old.isdigit():
        midnight = int(d.datetime(today.year, today.month, today.day, tzinfo=d.IST).timestamp())
        return dict(params, range_to=type(params["range_to"])(midnight - 1)) if int(old) >= midnight else params
    raise SystemExit("STOPPED: range_to is written in a way this script does not know: %s" % old[:20])


def pull(plan_only):
    m = patched_puller()
    import data1_pull as p
    p.check_hours()
    if shutil.disk_usage(".").free < p.MIN_FREE:
        raise SystemExit("STOPPED: less than 1 GB free on this disk")
    m.call = lambda fn, params: p.guarded_call(fn, capped(params, p.now_ist().date()))
    m.START, m.END, m.OUT = START, END, ROOT
    os.makedirs(ROOT, exist_ok=True)
    fy = m.login()
    if plan_only:
        m.run(fy, plan_only=True, only="NIFTY")
        print("PLAN LISTED  no bar was pulled")
        return 0
    bad = m.run(fy, only="NIFTY")
    have, con, rows = [], 0, 0
    for path in sorted(glob.glob(os.path.join(ROOT, "NIFTY", "*.csv.gz"))):
        side = path[:-len(".csv.gz")] + ".json"
        if os.path.exists(side):
            with open(side) as f:
                s = json.load(f)
            have.append(os.path.basename(path)[:10])
            con, rows = con + s["contracts"], rows + s["rows"]
            print("%s  contracts %d  bars %d  sha256 %s" % (have[-1], s["contracts"], s["rows"], d.sha(path)))
    miss = [e for e in EXPIRIES if e not in have]
    good = not bad and not miss
    print("expiries %d  missing %s  contracts %d  bars %d" % (len(have), miss or "none", con, rows))
    print("PULL", "COMPLETE" if good else "NOT COMPLETE")
    return 0 if good else 1


class Keep:
    """Passes on the wanted rows only, and remembers what it saw."""
    def __init__(self, w):
        self.w, self.n, self.left_out, self.late = w, 0, set(), {}

    def writerow(self, r):
        day, minute = local(r[1])
        if day == ANCHOR and minute != 15 * 60 + 40:
            return
        if day != ANCHOR and day not in SESSIONS:
            self.left_out.add(day)
            return
        if minute == 15 * 60 + 40:
            self.late[day] = max(self.late.get(day, 0), local(r[5])[1])
        self.w.writerow(r)
        self.n += 1


def local(text):
    """'2026-11-02 03:50:00+00' -> ('2026-11-02', minutes after 00:00 IST)"""
    t = d.datetime.fromisoformat(text + ":00").astimezone(d.IST)
    return t.date().isoformat(), t.hour * 60 + t.minute


def cut():
    d.moments = lambda part: MARKS
    files = sorted(glob.glob(os.path.join(ROOT, "NIFTY", "*.csv.gz")))
    miss = [e for e in EXPIRIES if not any(os.path.basename(p).startswith(e) for p in files)]
    if miss:
        raise SystemExit("STOPPED: not pulled: %s" % miss)
    os.makedirs(OUT, exist_ok=True)
    path, rank_for, bars = os.path.join(OUT, NAME), d.ranks(files), 0
    with gzip.open(path, "wt", newline="") as g:
        w = csv.writer(g, lineterminator="\n")
        w.writerow(d.COLS)
        k = Keep(w)
        for p in files:
            with open(p[:-len(".csv.gz")] + ".json") as f:
                want = json.load(f)["rows"]
            n = d.cut_file(p, "D", k, rank_for(os.path.basename(p)[:10]), {})[0]
            if n != want:
                raise SystemExit("STOPPED: %s holds %d bars, the pull recorded %d" % (p, n, want))
            bars += n
    absent = [x for x in [ANCHOR] + SESSIONS if x not in k.late]
    early = {x: "%02d:%02d" % divmod(m, 60) for x, m in k.late.items() if m < 15 * 60 + 35}
    print("bars %d  rows %d  days left out %s" % (bars, k.n, sorted(k.left_out) or "none"))
    print("last bar behind the 15:40 reading:", {x: "%02d:%02d" % divmod(m, 60) for x, m in sorted(k.late.items())})
    if absent or early:
        raise SystemExit("STOPPED: no bar of the last minutes. Days missing %s, days ending early %s" % (absent, early))
    with open(os.path.join(OUT, "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("%s  %s  rows %d\n" % (d.sha(path), NAME, k.n))
    print("CUT COMPLETE  sha256 %s" % d.sha(path))
    return 0


def todo():
    with open(os.path.join(OUT, "MANIFEST.txt"), encoding="utf-8") as f:
        h, name, _, n = f.read().split()
    path = os.path.join(OUT, name)
    if d.sha(path) != h:
        raise SystemExit("STOPPED: %s is not the file the cut wrote" % name)
    return [(path, "data1_overlap_bars", int(n))]


def load(args):
    import argparse
    import getpass
    import data1_load
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True)
    ap.add_argument("--user", required=True)
    a = ap.parse_args(args)
    if not a.user.startswith("data1_w"):
        raise SystemExit("STOPPED: this loader runs only as data1_w")
    work = todo()
    import psycopg2
    conn = psycopg2.connect(host=a.host, port=5432, dbname="postgres", user=a.user, sslmode="require",
                            password=getpass.getpass("Password for data1_w (hidden): "))
    ok = data1_load.load(conn, work, SCOPE)
    conn.close()
    print("LOAD", "COMPLETE" if ok else "NOT COMPLETE")
    return 0 if ok else 1


def main(argv):
    what = argv[0] if argv else ""
    if what in ("plan", "pull"):
        return pull(what == "plan")
    if what == "cut":
        return cut()
    if what == "load":
        return load(argv[1:])
    raise SystemExit("say one of: plan, pull, cut, load")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
