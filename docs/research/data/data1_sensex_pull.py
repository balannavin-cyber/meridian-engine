#!/usr/bin/env python3
"""MR-DATA step 4: the SENSEX pull for gates S1, S1f, S4 and S7 and for check B, its cut and its load (page DATA1_SENSEX_step4_2026-12-31.md, sections 3 and 5a). SENSEX only.

Run on the Local PC FROM C:\\fyers_test, beside data1_g2c.py, data1_pull.py, data1_cut.py, data1_load.py and fyers_pull_chain_1m.py. One login, one sitting.
  python -u data1_sensex_pull.py plan                              lists expiries and contracts of every part; no bar is pulled
  python -u data1_sensex_pull.py pull                              files only, outside market hours, at most 300 calls a minute, stops at the first rate-limit answer
  python -u data1_sensex_pull.py cut                               local files only, no network, no database
  python -u data1_sensex_pull.py load gates --host H --user data1_w...     ONLY on the engine's word, after DATA1_SENSEX_window_PROPOSED.sql is applied
  python -u data1_sensex_pull.py load weeks --host H --user data1_w...     the same, a second word: the weeks are not needed before the months are built

PARTS, in this order, so that the gates' days come first:
  NOV26   30 October to 13 November 2026, bars to 15:40. 30 October gives only its 15:40 reading, the anchor of 2 November. Sessions: the nine of the page
  CLOSES  the closes of 8, 15, 22 and 29 October 2026: the contract that is next on that day, that day only. Of these only the 15:40 reading is written
  APR25 to FEB26   eight weeks of the older year, front, next and month-end, rows and moments of part B
PULL  First Fyers lists everything and the counts are printed. A part whose expiries are not the expected ones is left out and named. Over MOST contracts: nothing is
      pulled. A contract refused three times is named, its expiry stays unfinished, its part is NOT COMPLETE. The same command again asks for unfinished expiries only.
      The shared puller's limit of 15:30 is moved to 15:40 in memory, as in data1_g2c.py; its file is not changed. In the older year no reading after 15:30 is taken.
CUT   An incomplete part stops the cut. Every expected session must be there and no other. For the four October closes each row loaded on 26 Dec for that day and
      contract (data1_cut2_out/A_SENSEX) must be there again and equal. A contract that the loaded file lacks is named and its 15:40 reading is kept.
LOAD  data1_load.py does the work, unchanged. Before: none of the rows may be there. After: exactly the file's rows.
"""
import csv
import glob
import gzip
import json
import os
import shutil
import sys
from datetime import date, timedelta

sys.path.insert(0, os.getcwd())
import data1_cut as d  # noqa: E402
import data1_g2c as g  # noqa: E402

IDX, ROOT, OUT, LOADED = "SENSEX", "data1_sensex_out", "data1_sensex_cut", os.path.join("data1_cut2_out", "A_SENSEX.csv.gz")
PARTS = {"NOV26": (g.START, g.END, ("2026-11-05", "2026-11-12", "2026-11-19", "2026-11-26")),
         "APR25": ("2025-04-21", "2025-04-25", ("2025-04-22", "2025-04-29", "2025-05-06")), "MAY25": ("2025-05-19", "2025-05-23", ("2025-05-20", "2025-05-27", "2025-06-03")),
         "JUL25": ("2025-07-14", "2025-07-18", ("2025-07-15", "2025-07-22", "2025-07-29")), "AUG25": ("2025-08-18", "2025-08-22", ("2025-08-19", "2025-08-26", "2025-09-04")),
         "OCT25": ("2025-10-13", "2025-10-17", ("2025-10-16", "2025-10-23", "2025-10-30")), "NOV25": ("2025-11-10", "2025-11-14", ("2025-11-13", "2025-11-20", "2025-11-27")),
         "JAN26": ("2026-01-19", "2026-01-23", ("2026-01-22", "2026-01-29", "2026-02-05")), "FEB26": ("2026-02-09", "2026-02-13", ("2026-02-12", "2026-02-19", "2026-02-26"))}
WEEKS = tuple(t for t in PARTS if t != "NOV26")
CLOSES = {"2026-10-08": "2026-10-15", "2026-10-15": "2026-10-22", "2026-10-22": "2026-10-29", "2026-10-29": "2026-11-05"}
MOST, STOP = 18000, 15 * 60 + 40
FILES = {"gates": "gates_SENSEX.csv.gz", "weeks": "weeks_SENSEX.csv.gz"}
IST_DAY = "asof_ts between timestamptz '%s 00:00+05:30' and timestamptz '%s 23:59+05:30'"
SCOPE = {"gates": "asof_ts in (%s) or %s" % (", ".join("timestamptz '%s 15:40+05:30'" % x for x in [*CLOSES, g.ANCHOR]), IST_DAY % (g.SESSIONS[0], g.SESSIONS[-1])),
         "weeks": " or ".join(IST_DAY % PARTS[t][:2] for t in WEEKS)}


def closes_folder(day):
    return os.path.join(ROOT, "CLOSES", day)


def finished(folder, e):
    """The sidecar of a finished expiry, or None."""
    p = os.path.join(folder, IDX, e)
    if not (os.path.exists(p + ".json") and os.path.exists(p + ".csv.gz")):
        return None
    with open(p + ".json") as f:
        return json.load(f)


def state(tag):
    """(complete, lines)"""
    if tag == "CLOSES":
        have = {day: finished(closes_folder(day), e) for day, e in CLOSES.items()}
        good = all(s and (s["d0"], s["d1"]) == (day, day) for day, s in have.items())
        lines = ["CLOSES  %s  contract %s  contracts %d  bars %d" % (day, CLOSES[day], s["contracts"], s["rows"]) for day, s in have.items() if s]
        return good, lines + ["CLOSES  %s" % ("COMPLETE" if good else "NOT COMPLETE: closes finished %d of %d" % (len(lines), len(CLOSES)))]
    a, b, exps = PARTS[tag]
    folder, lines = os.path.join(ROOT, tag), []
    have = {e: s for e, s in ((e, finished(folder, e)) for e in exps) if s}
    lines = ["%s  %s  days %s..%s  contracts %d  bars %d" % (tag, e, s["d0"], s["d1"], s["contracts"], s["rows"]) for e, s in have.items()]
    span = [(date.fromisoformat(a) + timedelta(i)) for i in range((date.fromisoformat(b) - date.fromisoformat(a)).days + 1)]
    thin = [x for x in (y.isoformat() for y in span if y.weekday() < 5) if sum(e >= x and s["d0"] <= x <= s["d1"] for e, s in have.items()) < 2]
    extra = {os.path.basename(p)[:10] for p in glob.glob(os.path.join(folder, IDX, "*.csv.gz"))} - set(exps)
    good = len(have) == len(exps) and not thin and not extra
    return good, lines + ["%s  %s" % (tag, "COMPLETE" if good else "NOT COMPLETE: expiries finished %d of %d; days without front and next: %s%s" % (
        len(have), len(exps), ", ".join(thin) or "none", "; not expected: %s" % sorted(extra) if extra else ""))]


def pull(plan_only):
    m = g.patched_puller()
    import data1_pull as p
    p.check_hours()
    if "last = r" not in open(p.__file__, encoding="utf-8").read():
        raise SystemExit("STOPPED: data1_pull.py here is the old one. Copy the fixed file first")
    if shutil.disk_usage(".").free < p.MIN_FREE:
        raise SystemExit("STOPPED: less than 1 GB free on this disk")
    m.call = lambda fn, params: p.guarded_call(fn, g.capped(params, p.now_ist().date()))
    print("puller sha256 %s\ndata1_pull sha256 %s" % (p.sha(m.__file__), p.sha(p.__file__)))
    fy, idx, go, raws, total, bad, stopped = m.login(), m.UNDERLYINGS[IDX], [], {}, 0, 0, None
    print("##### data1_sensex_pull  %s\n\n##### WHAT FYERS LISTS" % p.now_ist().strftime("%Y-%m-%d %H:%M IST"), flush=True)

    def count(raw, e):
        syms, err = m.get_contracts(fy, idx, raw)
        if not syms:
            raise SystemExit("STOPPED: no contract list for %s: %s" % (e, err))
        return len(syms)
    try:
        for tag in ("NOV26", "CLOSES") + WEEKS:
            if tag == "CLOSES":
                for day, e in CLOSES.items():
                    m.START = m.END = day
                    opts, _ = m.get_expiries(fy, idx)
                    listed = sorted(x for x in opts if x >= day)[:2]
                    if listed != [day, e]:
                        print("CLOSES  %s  LEFT OUT: front and next listed %s, expected %s" % (day, listed, [day, e]))
                        bad += 1
                        continue
                    n = count(opts[e], e)
                    raws[day], total = opts[e], total + n
                    print("CLOSES  %s  contract %s: %d" % (day, e, n), flush=True)
                continue
            a, b, exps = PARTS[tag]
            m.START, m.END, m.OUT = a, b, os.path.join(ROOT, tag)
            opts, _ = m.get_expiries(fy, idx)
            need = sorted(m.build_plan(list(opts))[0])
            if tuple(need) != exps:
                print("%s  LEFT OUT: expiries listed %s, expected %s" % (tag, need, list(exps)))
                bad += 1
                continue
            n = [count(opts[e], e) for e in need]
            total += sum(n)
            go.append(tag)
            print("%s  %s to %s  %s  contracts %d" % (tag, a, b, "  ".join("%s: %d" % x for x in zip(need, n)), sum(n)), flush=True)
        print("contracts in all %d, about %d minutes" % (total, round(total / 235.0)), flush=True)
        if total > MOST:
            raise SystemExit("STOPPED: more than %d contracts. Nothing is pulled" % MOST)
        if plan_only:
            print("PLAN LISTED  no bar was pulled%s" % ("; a part is left out" if bad else ""))
            return 1 if bad else 0

        def week(tag):
            m.START, m.END, m.OUT = PARTS[tag][0], PARTS[tag][1], os.path.join(ROOT, tag)
            os.makedirs(m.OUT, exist_ok=True)
            return m.run(fy, only=IDX) or 0
        if "NOV26" in go:
            bad += week("NOV26")
        for day, raw in raws.items():
            m.START = m.END = day
            m.OUT = closes_folder(day)
            os.makedirs(m.OUT, exist_ok=True)
            bad += m.pull_expiry(fy, IDX, idx, CLOSES[day], raw, day, day, {"B"}) or 0
            m.flush_summary()
        for tag in WEEKS:
            if tag in go:
                bad += week(tag)
    except SystemExit as e:
        stopped = e
        print("\n%s" % e)
    print("\n##### RESULT")
    good = not bad and stopped is None
    for tag in ("NOV26", "CLOSES") + WEEKS:
        ok, lines = state(tag)
        good &= ok
        print("\n".join(lines))
    if os.path.exists(p.REFUSED):
        print("contracts refused, by name, this pull's and earlier ones: %s" % os.path.abspath(p.REFUSED))
    print("SENSEX PULL", "COMPLETE" if good else "NOT COMPLETE")
    return 0 if good else 1


# ------------------------------------------------------------------ the cut
class Rows(list):
    """A writer that keeps the rows."""
    def writerow(self, r):
        self.append([str(x) for x in r])


def moments(tag):
    if tag == "NOV26":
        return g.MARKS
    both = sorted(set(d.MARKS) | set(d.TESTS))
    return both + [STOP] if tag == "CLOSES" else both


def cut_folder(tag, folder, w):
    """Cuts every file of a folder; the number of bars must be the one the pull recorded."""
    files, bars = sorted(glob.glob(os.path.join(folder, IDX, "*.csv.gz"))), 0
    rank_for = d.ranks(files)
    for p in files:
        with open(p[:-len(".csv.gz")] + ".json") as f:
            want = json.load(f)["rows"]
        n = d.cut_file(p, tag, w, rank_for(os.path.basename(p)[:10]), {})[0]
        if n != want:
            raise SystemExit("STOPPED: %s holds %d bars, the pull recorded %d" % (p, n, want))
        bars += n
    return bars


def against_loaded(day, e, rows, old):
    """The rows of 15:40 only. Stops unless every loaded row of that day and contract is there again and equal."""
    new = {tuple(r[:5]): r for r in rows}
    gone, other = [k for k in old if k not in new], [k for k in old if k in new and new[k] != old[k]]
    if not old or gone or other:
        raise SystemExit("STOPPED: %s, contract %s, is not what was loaded on 26 Dec: loaded rows %d, not there now %d, not equal %d. First: %s" % (day, e, len(old), len(gone), len(other), (gone + other + [None])[0]))
    held, late = {(k[3], k[4]) for k in old}, [r for r in rows if g.local(r[1])[1] == STOP]
    found = sorted({(float(r[3]), r[4]) for r in rows if (r[3], r[4]) not in held})
    print("CLOSES  %s  contract %s  loaded rows %d, all there and equal; rows of 15:40 %d; contracts the loaded file lacks: %s" % (day, e, len(old), len(late), ", ".join("%g %s" % x for x in found) or "none"))
    return late


def last_minutes(name, rows, days):
    """Each day must have a bar begun at 15:35 or later behind its 15:40 reading."""
    last = {}
    for r in rows:
        day, minute = g.local(r[1])
        if minute == STOP:
            last[day] = max(last.get(day, 0), g.local(r[5])[1])
    bad = [x for x in days if last.get(x, 0) < 15 * 60 + 35]
    print("%s  last bar behind the 15:40 reading: %s" % (name, "  ".join("%s %02d:%02d" % ((x,) + divmod(m, 60)) for x, m in sorted(last.items()))))
    if bad:
        raise SystemExit("STOPPED: %s: no bar of the last five minutes on %s" % (name, bad))


def cut():
    for tag in ("NOV26", "CLOSES") + WEEKS:
        ok, lines = state(tag)
        if not ok:
            raise SystemExit("STOPPED: %s" % lines[-1])
    with open(os.path.join(os.path.dirname(LOADED), "MANIFEST.txt"), encoding="utf-8") as f:
        want = [x.split() for x in f if x.split()[1] == os.path.basename(LOADED)]
    if len(want) != 1 or d.sha(LOADED) != want[0][0]:
        raise SystemExit("STOPPED: %s is not the file that was loaded" % LOADED)
    d.moments = moments
    nov = Rows()
    k = g.Keep(nov)
    bars = cut_folder("NOV26", os.path.join(ROOT, "NOV26"), k)
    days = sorted({g.local(r[1])[0] for r in nov})
    print("NOV26  bars %d  rows %d  days left out %s" % (bars, len(nov), sorted(k.left_out) or "none"))
    if days != [g.ANCHOR] + g.SESSIONS:
        raise SystemExit("STOPPED: NOV26 holds the days %s" % days)
    last_minutes("NOV26", nov, days)
    old = {day: {} for day in CLOSES}
    with gzip.open(LOADED, "rt", newline="") as f:
        for r in list(csv.reader(f))[1:]:
            day = g.local(r[1])[0]
            if CLOSES.get(day) == r[2]:
                old[day][tuple(r[:5])] = r
    late = []
    for day, e in CLOSES.items():
        x = Rows()
        cut_folder("CLOSES", closes_folder(day), x)
        if {g.local(r[1])[0] for r in x} != {day} or {r[2] for r in x} != {e}:
            raise SystemExit("STOPPED: the close of %s holds another day or contract" % day)
        late += against_loaded(day, e, x, old[day])
    last_minutes("CLOSES", late, list(CLOSES))
    weeks = []
    for tag in WEEKS:
        x = Rows()
        bars = cut_folder(tag, os.path.join(ROOT, tag), x)
        a = date.fromisoformat(PARTS[tag][0])
        days, five = sorted({g.local(r[1])[0] for r in x}), [(a + timedelta(i)).isoformat() for i in range(5)]
        print("%s  bars %d  days %d  rows %d" % (tag, bars, len(days), len(x)), flush=True)
        if days != five:
            raise SystemExit("STOPPED: %s holds the days %s, expected %s" % (tag, days, five))
        weeks += x
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "MANIFEST.txt"), "w", encoding="utf-8", newline="\n") as man:
        for what, rows in (("gates", nov + late), ("weeks", weeks)):
            path = os.path.join(OUT, FILES[what])
            with gzip.open(path, "wt", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(d.COLS)
                w.writerows(rows)
            man.write("%s  %s  rows %d\n" % (d.sha(path), FILES[what], len(rows)))
            print("%s  %s  rows %d" % (d.sha(path), FILES[what], len(rows)))
    print("SENSEX CUT COMPLETE")
    return 0


# ------------------------------------------------------------------ the load
def load_into(conn, what):
    import data1_load
    with open(os.path.join(OUT, "MANIFEST.txt"), encoding="utf-8") as f:
        h, name, _, n = next(x.split() for x in f if x.split()[1] == FILES[what])
    path, scope = os.path.join(OUT, name), " where underlying = 'SENSEX' and (%s)" % SCOPE[what]
    if d.sha(path) != h:
        raise SystemExit("STOPPED: %s is not the file the cut wrote" % name)
    c = conn.cursor()
    c.execute("select count(*) from public.data1_overlap_bars" + scope)
    there = c.fetchone()[0]
    if there:
        raise SystemExit("STOPPED: before the load %d rows of these days are there, 0 expected. Nothing was added" % there)
    return data1_load.load(conn, [(path, "data1_overlap_bars", int(n))], scope)


def load(args):
    import argparse
    import getpass
    import data1_pull
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=sorted(FILES))
    ap.add_argument("--host", required=True)
    ap.add_argument("--user", required=True)
    a = ap.parse_args(args)
    if not a.user.startswith("data1_w"):
        raise SystemExit("STOPPED: this loader runs only as data1_w")
    data1_pull.check_hours()
    import psycopg2
    conn = psycopg2.connect(host=a.host, port=5432, dbname="postgres", user=a.user, sslmode="require", password=getpass.getpass("Password for data1_w (hidden): "))
    ok = load_into(conn, a.what)
    conn.close()
    print("SENSEX LOAD", a.what, "COMPLETE" if ok else "NOT COMPLETE")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1:] in (["plan"], ["pull"]):
        sys.exit(pull(sys.argv[1] == "plan"))
    if sys.argv[1:] == ["cut"]:
        sys.exit(cut())
    if sys.argv[1:2] == ["load"]:
        sys.exit(load(sys.argv[2:]))
    sys.exit("say one of: plan, pull, cut, load gates, load weeks")
