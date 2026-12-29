#!/usr/bin/env python3
"""MR-DATA: the Fyers weeks still missing for check B (engine, 28 and 29 Dec 2026), NIFTY only, in one sitting and one login.

Run on the Local PC FROM C:\\fyers_test, beside data1_pull.py, data1_cut.py, data1_load.py and fyers_pull_chain_1m.py (the last from tools/fyers_pull/ on main).
  python -u data1_weeks.py pull                             files only, outside market hours, at most 300 calls a minute, stops at the first rate-limit answer
  python -u data1_weeks.py cut                              local files only, no network, no database
  python -u data1_weeks.py load --host H --user data1_w...  ONLY on the engine's word, after DATA1_overlap_four_weeks_window_PROPOSED.sql is applied

FOUR NEW WEEKS: 21 to 25 April, 14 to 18 July, 13 to 17 October 2025, 9 to 13 February 2026.
DECEMBER, 15 to 19 December 2025: pulled whole a second time. The first pull (26 Dec 2026) lost five NIFTY contracts, and one of them has no name on record
(TD-DATA1-NEW-15): only asking for every contract again can find it.

PULL  First Fyers lists the expiries and contracts of every week, and the counts are printed. A week whose expiries are not the expected ones is left out and
      named; the others go on. Over MOST contracts in all: nothing is pulled. A contract refused three times is failed: named here and in data1_refused.csv,
      its expiry stays unfinished, its week is NOT COMPLETE. The same command again asks for unfinished expiries only.
CUT   Rows, columns and moments of part B: data1_cut.py does the work, unchanged. An incomplete week stops the cut.
      December is held against the file loaded on 26 Dec (data1_cut2_out/B3_NIFTY): every loaded row must be there again and equal; the rows that are new must
      belong to contracts the loaded file lacks altogether. Only those rows are written, their contracts named. Anything else stops the cut.
LOAD  data1_load.py does the work, unchanged: rows are added, none is changed. Before: none of the new rows may be there and December must hold what was loaded.
      After: the four weeks hold the file's rows, December the loaded ones and the new ones.
"""
import csv
import glob
import gzip
import json
import os
import sys
from datetime import date, timedelta

sys.path.insert(0, os.getcwd())

ROOT, OUT, LOADED = "data1_weeks_out", "data1_weeks_cut", os.path.join("data1_cut2_out", "B3_NIFTY.csv.gz")
WEEKS = {"APR": ("2025-04-21", "2025-04-25", ("2025-04-24", "2025-04-30", "2025-05-08")), "JUL": ("2025-07-14", "2025-07-18", ("2025-07-17", "2025-07-24", "2025-07-31")),
         "OCT": ("2025-10-13", "2025-10-17", ("2025-10-14", "2025-10-20", "2025-10-28")), "FEB": ("2026-02-09", "2026-02-13", ("2026-02-10", "2026-02-17", "2026-02-24")),
         "DEC": ("2025-12-15", "2025-12-19", ("2025-12-16", "2025-12-23", "2025-12-30"))}
NEW, MOST = ("APR", "JUL", "OCT", "FEB"), 8500
FILES = ("four_weeks_NIFTY.csv.gz", "december_NIFTY.csv.gz")
SPAN = "asof_ts between timestamptz '%s 00:00+05:30' and timestamptz '%s 23:59+05:30'"


def state(tag):
    """(complete, lines): every expected expiry finished, and a front and a next expiry pulled for each of the five days."""
    a, b, exps = WEEKS[tag]
    folder, have, lines = os.path.join(ROOT, tag, "NIFTY"), {}, []
    for e in exps:
        side = os.path.join(folder, e + ".json")
        if os.path.exists(side) and os.path.exists(os.path.join(folder, e + ".csv.gz")):
            with open(side) as f:
                s = json.load(f)
            have[e] = (s["d0"], s["d1"])
            lines.append("%s  %s  days %s..%s  contracts %d  bars %d" % (tag, e, s["d0"], s["d1"], s["contracts"], s["rows"]))
    days = [(date.fromisoformat(a) + timedelta(i)).isoformat() for i in range((date.fromisoformat(b) - date.fromisoformat(a)).days + 1)]
    thin = [d for d in days if sum(e >= d and x <= d <= y for e, (x, y) in have.items()) < 2]
    extra = {os.path.basename(p)[:10] for p in glob.glob(os.path.join(folder, "*.csv.gz"))} - set(exps)
    good = len(have) == len(exps) and not thin and not extra
    lines.append("%s  %s" % (tag, "COMPLETE" if good else "NOT COMPLETE: expiries finished %d of %d; days without front and next: %s%s" % (len(have), len(exps), ", ".join(thin) or "none", "; not expected: %s" % sorted(extra) if extra else "")))
    return good, lines


def pull():
    import shutil
    import data1_pull as p
    p.check_hours()
    if "last = r" not in open(p.__file__, encoding="utf-8").read():
        raise SystemExit("STOPPED: data1_pull.py here is the old one. Copy the fixed file first")
    if shutil.disk_usage(".").free < p.MIN_FREE:
        raise SystemExit("STOPPED: less than 1 GB free on this disk")
    m = p.m
    m.call = p.guarded_call
    print("puller sha256 %s\ndata1_pull sha256 %s" % (p.sha(m.__file__), p.sha(p.__file__)))
    fy, go, total, bad, stopped = m.login(), [], 0, 0, None
    print("##### data1_weeks pull  %s\n\n##### WHAT FYERS LISTS" % p.now_ist().strftime("%Y-%m-%d %H:%M IST"), flush=True)
    try:
        for tag, (a, b, exps) in WEEKS.items():
            m.START, m.END, m.OUT = a, b, os.path.join(ROOT, tag)
            opts, _ = m.get_expiries(fy, m.UNDERLYINGS["NIFTY"])
            need = sorted(m.build_plan(list(opts))[0])
            if tuple(need) != exps:
                print("%s  LEFT OUT: expiries listed %s, expected %s" % (tag, need, list(exps)))
                bad += 1
                continue
            n = []
            for e in need:
                syms, err = m.get_contracts(fy, m.UNDERLYINGS["NIFTY"], opts[e])
                if not syms:
                    raise SystemExit("STOPPED: no contract list for %s: %s" % (e, err))
                n.append(len(syms))
            total += sum(n)
            go.append(tag)
            print("%s  %s to %s  %s  contracts %d" % (tag, a, b, "  ".join("%s: %d" % x for x in zip(need, n)), sum(n)), flush=True)
        print("contracts in all %d, about %d minutes" % (total, round(total / 235.0)), flush=True)
        if total > MOST:
            raise SystemExit("STOPPED: more than %d contracts. Nothing is pulled" % MOST)
        for tag in go:
            m.START, m.END, m.OUT = WEEKS[tag][0], WEEKS[tag][1], os.path.join(ROOT, tag)
            os.makedirs(m.OUT, exist_ok=True)
            bad += m.run(fy, only="NIFTY") or 0
    except SystemExit as e:
        stopped = e
        print("\n%s" % e)
    print("\n##### RESULT")
    good = not bad and stopped is None
    for tag in WEEKS:
        ok, lines = state(tag)
        good &= ok
        print("\n".join(lines))
    if os.path.exists(p.REFUSED):
        print("contracts refused, by name: %s" % os.path.abspath(p.REFUSED))
    print("WEEKS PULL", "COMPLETE" if good else "NOT COMPLETE")
    return 0 if good else 1


class Keep:
    """Collects the cut's rows, and stops at a day outside the week."""
    def __init__(self, d, a, b):
        self.d, self.a, self.b, self.rows, self.days = d, a, b, [], set()

    def writerow(self, r):
        day = self.d.datetime.fromisoformat(r[1] + ":00").astimezone(self.d.IST).date().isoformat()
        if not self.a <= day <= self.b:
            raise SystemExit("STOPPED: a bar of %s in the week %s to %s" % (day, self.a, self.b))
        self.days.add(day)
        self.rows.append([str(x) for x in r])


def lost_only(rows, path):
    """The rows of contracts that the loaded file lacks. Stops unless every loaded row is among `rows`, equal in every column, and nothing else differs."""
    with gzip.open(path, "rt", newline="") as f:
        old = {tuple(r[:5]): r for r in list(csv.reader(f))[1:]}
    new = {tuple(r[:5]): r for r in rows}
    gone, other = [k for k in old if k not in new], [k for k in old if k in new and new[k] != old[k]]
    held = {(k[2], k[3], k[4]) for k in old}
    late = [k for k in new if k not in old and (k[2], k[3], k[4]) in held]
    if gone or other or late:
        raise SystemExit("STOPPED: December differs from the loaded file in more than lost contracts: loaded rows not there %d, not equal %d, new rows of a contract already loaded %d. First: %s" % (
            len(gone), len(other), len(late), (gone + other + late)[0]))
    return [r for r in rows if (r[2], r[3], r[4]) not in held], len(old)


def cut():
    import data1_cut as d
    for tag in WEEKS:
        ok, lines = state(tag)
        if not ok:
            raise SystemExit("STOPPED: %s" % lines[-1])
    with open(os.path.join(os.path.dirname(LOADED), "MANIFEST.txt"), encoding="utf-8") as f:
        want = [x.split() for x in f if x.split()[1] == os.path.basename(LOADED)]
    if len(want) != 1 or d.sha(LOADED) != want[0][0]:
        raise SystemExit("STOPPED: %s is not the file that was loaded" % LOADED)
    os.makedirs(OUT, exist_ok=True)
    got = {}
    for tag, (a, b, _) in WEEKS.items():
        files, k, bars = sorted(glob.glob(os.path.join(ROOT, tag, "NIFTY", "*.csv.gz"))), Keep(d, a, b), 0
        rank_for, tally = d.ranks(files), {}
        for p in files:
            with open(p[:-len(".csv.gz")] + ".json") as f:
                n_want = json.load(f)["rows"]
            n = d.cut_file(p, tag, k, rank_for(os.path.basename(p)[:10]), tally)[0]
            if n != n_want:
                raise SystemExit("STOPPED: %s holds %d bars, the pull recorded %d" % (p, n, n_want))
            bars += n
        got[tag] = k.rows
        print("%s  files %d  bars %d  days %d  rows %d" % (tag, len(files), bars, len(k.days), len(k.rows)), flush=True)
    lost, loaded = lost_only(got["DEC"], LOADED)
    print("DEC  loaded rows %d, all there and equal; rows of lost contracts %d" % (loaded, len(lost)))
    for leg in sorted({(r[2], float(r[3]), r[4]) for r in lost}):
        print("     lost and found: %s %g %s" % leg)
    with open(os.path.join(OUT, "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as man:
        for name, rows in zip(FILES, ([r for t in NEW for r in got[t]], lost)):
            path = os.path.join(OUT, name)
            with gzip.open(path, "wt", newline="") as g:
                w = csv.writer(g, lineterminator="\n")
                w.writerow(d.COLS)
                w.writerows(rows)
            man.write("%s  %s  rows %d  loaded %d\n" % (d.sha(path), name, len(rows), 0 if name == FILES[0] else loaded))
            print("%s  %s  rows %d" % (d.sha(path), name, len(rows)))
    print("WEEKS CUT COMPLETE")
    return 0


def load_into(conn):
    import data1_load
    import data1_cut as d
    todo = []
    with open(os.path.join(OUT, "MANIFEST.txt"), encoding="utf-8") as f:
        for line in f:
            h, name, _, n, _, held = line.split()
            path = os.path.join(OUT, name)
            if d.sha(path) != h:
                raise SystemExit("STOPPED: %s is not the file the cut wrote" % name)
            todo.append((path, int(n), int(held)))
    c = conn.cursor()

    def count(where):
        c.execute("select count(*) from public.data1_overlap_bars where underlying = 'NIFTY' and (%s)" % where)
        return c.fetchone()[0]
    four, dec = " or ".join(SPAN % WEEKS[t][:2] for t in NEW), SPAN % WEEKS["DEC"][:2]
    (p4, n4, _), (pd, nd, held) = todo
    now = count(four), count(dec)
    if now != (0, held):
        raise SystemExit("STOPPED: before the load the four weeks hold %d rows (0 expected), December %d (%d expected). Nothing was added" % (now + (held,)))
    ok = data1_load.load(conn, [(p4, "data1_overlap_bars", n4)], " where underlying = 'NIFTY' and (%s)" % four)
    if nd:
        with gzip.open(pd, "rt", newline="") as f:
            legs = sorted({(r[2], r[3], r[4]) for r in list(csv.reader(f))[1:]})
        ok &= data1_load.load(conn, [(pd, "data1_overlap_bars", nd)], " where underlying = 'NIFTY' and %s and (expiry_date, strike, option_type) in (%s)" % (dec, ", ".join("(date '%s', %s, '%s')" % x for x in legs)))
    after = count(four), count(dec)
    print("AFTER  four weeks %d of %d   December %d of %d (loaded before %d, added %d)" % (after[0], n4, after[1], held + nd, held, nd))
    return ok and after == (n4, held + nd)


def load(args):
    import argparse
    import getpass
    import data1_pull
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True)
    ap.add_argument("--user", required=True)
    a = ap.parse_args(args)
    if not a.user.startswith("data1_w"):
        raise SystemExit("STOPPED: this loader runs only as data1_w")
    data1_pull.check_hours()
    import psycopg2
    conn = psycopg2.connect(host=a.host, port=5432, dbname="postgres", user=a.user, sslmode="require", password=getpass.getpass("Password for data1_w (hidden): "))
    ok = load_into(conn)
    conn.close()
    print("WEEKS LOAD", "COMPLETE" if ok else "NOT COMPLETE")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:] == ["pull"]:
        sys.exit(pull())
    if sys.argv[1:] == ["cut"]:
        sys.exit(cut())
    if sys.argv[1:2] == ["load"]:
        sys.exit(load(sys.argv[2:]))
    sys.exit("say one of: pull, cut, load")
