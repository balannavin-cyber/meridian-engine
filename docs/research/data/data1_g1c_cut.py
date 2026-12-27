#!/usr/bin/env python3
"""MR-DATA gate G1c (plan section 14.2): the cut of the four pulled weeks, and its load. NIFTY only.

Run on the Local PC FROM C:\\fyers_test, after data1_g1c_pull.py says G1c PULL COMPLETE; data1_cut.py, data1_load.py and data1_g1c_pull.py beside it.
  python -u data1_g1c_cut.py cut       makes data1_g1c_cut\\G1c_NIFTY.csv.gz; local files only, no network, no database
  python -u data1_g1c_cut.py load --host H --user data1_w...   ONLY after the engine has accepted DATA1_G1c_table_window_PROPOSED.sql

Rows, columns and moments are those of part B: data1_cut.py does the work, unchanged. A bar outside the four weeks stops the cut.
"""
import csv
import glob
import gzip
import json
import os
import sys

sys.path.insert(0, os.getcwd())
import data1_cut as d  # noqa: E402

ROOT, OUT, NAME = "data1_g1c_out", "data1_g1c_cut", "G1c_NIFTY.csv.gz"
WEEKS = [("W1", "2025-05-19", "2025-05-23"), ("W2", "2025-08-18", "2025-08-22"), ("W3", "2025-11-10", "2025-11-14"), ("W4", "2026-01-19", "2026-01-23")]
FILES = {"W1": 3, "W2": 3, "W3": 3, "W4": 3}                         # as the pull's manifest of 27 Dec 2026
SCOPE = " where " + " or ".join("asof_ts between timestamptz '%s 00:00+05:30' and timestamptz '%s 23:59+05:30'" % (a, b) for _, a, b in WEEKS)


class Keep:
    """Passes every row on, counts it, and stops at a day outside the week."""
    def __init__(self, w, a, b):
        self.w, self.a, self.b, self.n, self.days = w, a, b, 0, set()

    def writerow(self, r):
        day = d.datetime.fromisoformat(r[1] + ":00").astimezone(d.IST).date().isoformat()
        if not self.a <= day <= self.b:
            raise SystemExit("STOPPED: a bar of %s in the week %s to %s" % (day, self.a, self.b))
        self.w.writerow(r)
        self.n += 1
        self.days.add(day)


def cut():
    os.makedirs(OUT, exist_ok=True)
    path, bars, rows, tally = os.path.join(OUT, NAME), 0, 0, {}
    with gzip.open(path, "wt", newline="") as g:
        w = csv.writer(g, lineterminator="\n")
        w.writerow(d.COLS)
        for tag, a, b in WEEKS:
            files = sorted(glob.glob(os.path.join(ROOT, tag, "NIFTY", "*.csv.gz")))
            if len(files) != FILES[tag]:
                raise SystemExit("STOPPED: %s has %d files, the pull made %d" % (tag, len(files), FILES[tag]))
            k, rank_for = Keep(w, a, b), d.ranks(files)
            for p in files:
                with open(p[:-len(".csv.gz")] + ".json") as f:
                    want = json.load(f)["rows"]
                n = d.cut_file(p, tag, k, rank_for(os.path.basename(p)[:10]), tally)[0]
                if n != want:
                    raise SystemExit("STOPPED: %s holds %d bars, the pull recorded %d" % (p, n, want))
                bars += n
            print("%s  files %d  days %s  rows %d" % (tag, len(files), ", ".join(sorted(k.days)), k.n), flush=True)
            rows += k.n
    for rank in ("front", "next", "month-end"):
        if rank in tally:
            n, z, zp, dc, do = tally[rank]
            print("copied bars, %-9s  %5.1f %% of %d   price changed %d of %d   open interest changed %d" % (rank, 100 * z / n, n, dc, zp, do))
    with open(os.path.join(OUT, "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("%s  %s  rows %d\n" % (d.sha(path), NAME, rows))
    print("bars %d  rows %d\nG1c CUT COMPLETE  sha256 %s" % (bars, rows, d.sha(path)))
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
    import data1_g1c_pull
    import data1_load
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True)
    ap.add_argument("--user", required=True)
    a = ap.parse_args(args)
    if not a.user.startswith("data1_w"):
        raise SystemExit("STOPPED: this loader runs only as data1_w")
    data1_g1c_pull.p.check_hours()
    work = todo()
    import psycopg2
    conn = psycopg2.connect(host=a.host, port=5432, dbname="postgres", user=a.user, sslmode="require",
                            password=getpass.getpass("Password for data1_w (hidden): "))
    ok = data1_load.load(conn, work, SCOPE)
    conn.close()
    print("LOAD", "COMPLETE" if ok else "NOT COMPLETE")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["cut"]:
        sys.exit(cut())
    if sys.argv[1:2] == ["load"]:
        sys.exit(load(sys.argv[2:]))
    sys.exit("say one of: cut, load")
