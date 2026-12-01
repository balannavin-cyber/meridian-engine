# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/extract.py
"""Extraction for the frozen Q1 and Q2 studies (expiry lane). Read-only.

Every statement goes through bin/roq.sh as merdian_ro (30 s statement timeout, never raised).
Writes CSV files and a manifest under OUTDIR, which must be outside every git tree.
Prints counts only, never a data row. Computes no statistic. Standard library only.

  python3 docs/research/expiry/q1q2/extract.py OUTDIR            step 0, plan checks, then the extraction
  python3 docs/research/expiry/q1q2/extract.py OUTDIR --step0    step 0 and plan checks only

Exit codes: 0 done | 3 a required column or table is missing | 4 a plan scans a large table whole, or finds
            the front expiry without the day's ts range in an index condition | 5 market hours | 6 roq.sh failed
            7 OUTDIR is inside a git tree

Amendment 1 (Wed 2026-12-02, Q1 section 11 "a split of a statement"): each snapshot day is two statements,
first the front expiry from that day's rows only, then the day's rows for that expiry. The single statement
found the front expiry by min() over an expiry-date index with the day only as a filter; on an exchange
holiday (no rows) that walked the whole index and passed the 30 s limit (NIFTY 2026-09-14, twice; plans
read 2026-12-02). The rows returned for a trading day are the same. A day with no front expiry gets a
manifest line with 0 rows and no file, as before.
"""
from __future__ import annotations
import csv, hashlib, os, subprocess, sys, time
from datetime import date, datetime, timedelta, timezone

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
ROQ = os.path.join(ROOT, "bin", "roq.sh")
IST = timezone(timedelta(hours=5, minutes=30))
SYMBOLS = ("NIFTY", "SENSEX")
HOCS, OCS, BARS, SPOTB = ("historical_option_chain_snapshots", "option_chain_snapshots",
                          "hist_option_bars_1m", "hist_spot_bars_1m")
# Frozen samples. hocs: gates (a), (b1) and Q2's period R1. ocs: gate (b3); Q2 descriptive.
RANGES = {"hocs": (HOCS, date(2026, 3, 16), date(2026, 6, 3)), "ocs": (OCS, date(2026, 8, 26), date(2026, 11, 30))}
# Seen expiry days: never extracted (Q1 section 5).
SKIP = {("NIFTY", "2026-08-27"), ("SENSEX", "2026-08-27"), ("NIFTY", "2026-09-29"), ("SENSEX", "2026-10-01")}
# Gate (a), vendor bars: the five day-index pairs of the coverage read.
BAR_DAYS = (("NIFTY", "2026-03-23"), ("NIFTY", "2026-03-24"),
            ("SENSEX", "2026-03-23"), ("SENSEX", "2026-03-24"), ("SENSEX", "2026-03-25"))
SPOT_ID = {"NIFTY": "9992f600-51b3-4009-b487-f878692a0bc5", "SENSEX": "73a1390a-30c9-46d6-9d3f-5f03c3f5ad71"}
SNAP_REQ = ("ts", "symbol", "expiry_date", "strike", "option_type", "spot", "ltp", "oi", "iv", "gamma")
SNAP_OPT = ("bid", "ask", "delta", "theta", "vega")
REQUIRED = {HOCS: SNAP_REQ, OCS: SNAP_REQ,
            BARS: ("instrument_id", "trade_date", "bar_ts", "expiry_date", "strike", "option_type", "close", "oi"),
            SPOTB: ("instrument_id", "bar_ts", "close"), "instruments": ("id", "symbol")}
LARGE = (HOCS, OCS, BARS)          # a plan may not scan these whole


def market_hours(now=None):
    n = (now or datetime.now(timezone.utc)).astimezone(IST)
    return n.weekday() < 5 and (8, 30) <= (n.hour, n.minute) < (15, 40)


def roq(sql):
    if market_hours():
        print("STOP: 08:30-15:40 IST on a weekday; nothing sent."); sys.exit(5)
    p = subprocess.run(["bash", ROQ], input=sql, capture_output=True, text=True)
    if p.returncode != 0:
        print("STOP: roq.sh exit %d: %s" % (p.returncode, p.stderr.strip()[:300])); sys.exit(6)
    return p.stdout


def parse(text):
    """psql aligned output -> (header, rows). Empty cell = NULL = ''. Checks the '(N rows)' footer."""
    lines = text.splitlines()        # blank lines kept: a single NULL cell prints as a blank row
    sep = next(i for i, l in enumerate(lines) if l.strip() and set(l.strip()) <= set("-+") and "-" in l)
    header = [c.strip() for c in lines[sep - 1].split("|")]
    rows, foot = [], None
    for l in lines[sep + 1:]:
        if l.startswith("(") and l.rstrip().endswith(("rows)", "row)")):
            foot = int(l[1:].split()[0]); break
        rows.append([c.strip() for c in l.split("|")])
    if foot is None or foot != len(rows) or any(len(r) != len(header) for r in rows):
        print("STOP: could not parse roq output (footer %s, rows %d)" % (foot, len(rows))); sys.exit(6)
    return header, rows


def day_bounds(d):
    a = datetime(d.year, d.month, d.day, tzinfo=IST).astimezone(timezone.utc)
    f = lambda x: x.strftime("%Y-%m-%d %H:%M:%S+00")
    return f(a), f(a + timedelta(days=1))


def front_sql(table, sym, d):
    """The day's front expiry from the day's own rows (OFFSET 0 keeps min() off an expiry-date index walk)."""
    a, b = day_bounds(d)
    return ("SELECT min(expiry_date) AS front FROM (SELECT expiry_date FROM %s WHERE symbol = '%s' "
            "AND ts >= TIMESTAMPTZ '%s' AND ts < TIMESTAMPTZ '%s' OFFSET 0) x WHERE expiry_date >= DATE '%s';"
            % (table, sym, a, b, d))


def snap_sql(table, sym, d, opt, front):
    a, b = day_bounds(d)
    cols = "".join(", s.%s" % c if c in opt else ", NULL AS %s" % c for c in SNAP_OPT)
    return ("SELECT to_char(s.ts AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS') AS ts_utc, s.expiry_date, s.strike, "
            "s.option_type, s.spot, s.ltp, s.oi, s.iv, s.gamma%s FROM %s s WHERE s.symbol = '%s' "
            "AND s.ts >= TIMESTAMPTZ '%s' AND s.ts < TIMESTAMPTZ '%s' AND s.expiry_date = DATE '%s' "
            "ORDER BY 1, 3, 4;" % (cols, table, sym, a, b, front))


def ts_in_index_cond(plan):
    """True if some Index Cond line of the plan bounds ts (the day's range is used to find rows)."""
    return any("Index Cond" in l and "ts >=" in l and "ts <" in l for l in plan.splitlines())


def bars_sql(sym, d):
    inst = "(SELECT id FROM instruments WHERE symbol = '%s')" % sym
    return ("WITH f AS (SELECT min(expiry_date) AS front FROM %s WHERE instrument_id = %s AND trade_date = DATE '%s' "
            "AND expiry_date >= DATE '%s') SELECT to_char(b.bar_ts AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS') "
            "AS bar_label, b.expiry_date, b.strike, b.option_type, b.close, b.oi FROM %s b, f WHERE b.instrument_id = %s "
            "AND b.trade_date = DATE '%s' AND b.expiry_date = f.front ORDER BY 1, 3, 4;" % (BARS, inst, d, d, BARS, inst, d))


def spot_sql(sym, d):
    return ("SELECT to_char(bar_ts AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS') AS bar_label, close FROM %s "
            "WHERE instrument_id = '%s' AND bar_ts >= TIMESTAMPTZ '%s 00:00:00+00' AND bar_ts < TIMESTAMPTZ '%s 00:00:00+00' "
            "ORDER BY 1;" % (SPOTB, SPOT_ID[sym], d, date.fromisoformat(d) + timedelta(days=1)))


def step0(out):
    """Columns, indexes, instrument ids. Returns the optional snapshot columns each table has."""
    log = []; opt = {}
    names = ", ".join("'%s'" % t for t in REQUIRED)
    _, rows = parse(roq("SELECT table_name, column_name, data_type FROM information_schema.columns "
                        "WHERE table_schema = 'public' AND table_name IN (%s) ORDER BY 1, 2;" % names))
    have = {}
    for t, c, ty in rows:
        have.setdefault(t, {})[c] = ty
    missing = [(t, c) for t, req in REQUIRED.items() for c in req if c not in have.get(t, {})]
    for t in REQUIRED:
        log.append("%s: %s" % (t, ", ".join("%s %s" % kv for kv in sorted(have.get(t, {}).items())) or "NOT VISIBLE"))
    for t in (HOCS, OCS):
        opt[t] = [c for c in SNAP_OPT if c in have.get(t, {})]
        log.append("%s optional present: %s; absent: %s" % (t, opt[t], [c for c in SNAP_OPT if c not in opt[t]]))
    _, idx = parse(roq("SELECT tablename, indexdef FROM pg_indexes WHERE schemaname = 'public' AND tablename IN (%s) "
                       "ORDER BY 1, 2;" % names))
    log += ["index %s: %s" % (t, d) for t, d in idx]
    _, ins = parse(roq("SELECT symbol, id FROM instruments WHERE symbol IN ('NIFTY', 'SENSEX') ORDER BY 1;"))
    log += ["instrument %s: %s (spot-bar id used: %s)" % (s, i, SPOT_ID.get(s)) for s, i in ins]
    open(os.path.join(out, "step0.txt"), "w").write("\n".join(log) + "\n")
    print("\n".join(log))
    if missing:
        print("STOP: missing required columns: %s" % missing); sys.exit(3)
    # plan checks: EXPLAIN only, no data read
    # front-expiry probes on exchange holidays (no rows): the day's ts range must be an index condition
    for t, d in ((HOCS, date(2026, 4, 3)), (OCS, date(2026, 9, 14))):
        plan = roq("EXPLAIN " + front_sql(t, "NIFTY", d))
        open(os.path.join(out, "plan_front_%s.txt" % t), "w").write(plan)
        ok = ts_in_index_cond(plan) and not any("Seq Scan on %s" % big in plan for big in LARGE)
        print("plan front %s %s: %s" % (t, d, "day's ts range in an index condition" if ok else "DOES NOT BOUND THE DAY"))
        if not ok:
            print("STOP: plan check failed; no data was read."); sys.exit(4)
    probes = [(HOCS, snap_sql(HOCS, "NIFTY", date(2026, 3, 31), opt[HOCS], "2026-03-31")),
              (OCS, snap_sql(OCS, "NIFTY", date(2026, 9, 1), opt[OCS], "2026-09-01")), (BARS, bars_sql("NIFTY", "2026-03-24"))]
    for t, q in probes:
        plan = roq("EXPLAIN " + q)
        bad = [big for big in LARGE if "Seq Scan on %s" % big in plan]
        print("plan %s: %s" % (t, "SCANS %s WHOLE" % bad if bad else "no whole-table scan of a large table"))
        open(os.path.join(out, "plan_%s.txt" % t), "w").write(plan)
        if bad:
            print("STOP: plan check failed; no data was read."); sys.exit(4)
    print("STEP 0 PASS")
    return opt


def pull(out, man, done, source, sym, day, sql, tscol=0, front_q=None):
    key = (source, sym, str(day))
    if key in done:
        return
    t0 = time.time(); header, rows = [], []
    if front_q is not None:
        _, fr = parse(roq(front_q))
        if fr and fr[0][0]:
            header, rows = parse(roq(sql(fr[0][0])))
    else:
        header, rows = parse(roq(sql))
    secs = time.time() - t0
    sha = ""
    if rows:
        os.makedirs(os.path.join(out, source), exist_ok=True)
        path = os.path.join(out, source, "%s_%s.csv" % (sym, day))
        with open(path, "w", newline="") as fh:
            w = csv.writer(fh); w.writerow(header); w.writerows(rows)
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    ts = sorted({r[tscol] for r in rows})
    front = rows[0][1] if rows and source != "spotbars" else ""
    rec = [source, sym, str(day), front, len(rows), len(ts), ts[0] if ts else "", ts[-1] if ts else "", "%.1f" % secs, sha]
    man.writerow(rec); done.add(key)
    print("%-8s %-6s %s front %-10s rows %7d stamps %4d %5.1f s" % tuple(rec[:6] + [secs]), flush=True)
    if secs > 25:
        print("NOTE: %.1f s is close to the 30 s limit" % secs)


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    if subprocess.run(["git", "-C", out, "rev-parse", "--is-inside-work-tree"], capture_output=True).returncode == 0:
        print("STOP: OUTDIR is inside a git tree; data never goes into git."); sys.exit(7)
    opt = step0(out)
    if "--step0" in sys.argv:
        return
    mpath = os.path.join(out, "manifest.tsv"); done = set()
    if os.path.exists(mpath):
        done = {tuple(l.split("\t")[:3]) for l in open(mpath).read().splitlines()[1:]}
    fh = open(mpath, "a", newline=""); man = csv.writer(fh, delimiter="\t")
    if not done:
        man.writerow(["source", "symbol", "day", "front_expiry", "rows", "stamps", "first", "last", "seconds", "sha256"])
    for source, (table, d0, d1) in RANGES.items():
        d = d0
        while d <= d1:
            for sym in SYMBOLS:
                if d.weekday() < 5 and (sym, str(d)) not in SKIP:
                    pull(out, man, done, source, sym, d,
                         lambda fr, t=table, y=sym, dd=d: snap_sql(t, y, dd, opt[t], fr), front_q=front_sql(table, sym, d))
                    fh.flush()
            d += timedelta(days=1)
    for sym, day in BAR_DAYS:
        pull(out, man, done, "bars", sym, day, bars_sql(sym, day)); fh.flush()
        pull(out, man, done, "spotbars", sym, day, spot_sql(sym, day)); fh.flush()
    fh.close()
    n = sum(1 for _ in open(mpath)) - 1
    print("EXTRACT DONE: %d manifest lines, manifest sha256 %s" % (n, hashlib.sha256(open(mpath, "rb").read()).hexdigest()))


if __name__ == "__main__":
    main()
