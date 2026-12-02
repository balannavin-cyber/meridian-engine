# pk: lane=expiry; git=meridian-engine:docs/research/expiry/q1q2/extract_f.py
"""Extraction for the frozen Q1-F study (expiry lane, gate b2: Fyers chain bars). Read-only.

Every statement goes through bin/roq.sh as merdian_ro (30 s statement timeout, never raised), by way of
extract.py's roq(), parse(), market_hours() and ts_in_index_cond(), imported unchanged. Writes CSV files and
a manifest under OUTDIR, outside every git tree. Prints counts only, never a data row. Computes nothing.

  python3 docs/research/expiry/q1q2/extract_f.py OUTDIR            step 0, plan checks, then the extraction
  python3 docs/research/expiry/q1q2/extract_f.py OUTDIR --step0    step 0 and plan checks only

Pulls, per weekday 2026-06-01 .. 2026-08-28 and index: every fyers_chain_bars_3m row of the IST session
(the table holds the nearest expiry only), and the session's hist_spot_bars_1m bars (true UTC in this
window, per the coverage read of 2026-12-02 05:52). SENSEX 2026-08-27 is never pulled (seen).
Exit codes as extract.py; 3 also when merdian_ro cannot select fyers_chain_bars_3m, or can but sees no rows
on 2026-06-02 (a grant without a row-level policy returns nothing, silently).
"""
from __future__ import annotations
import csv, hashlib, os, subprocess, sys
from datetime import date, timedelta

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract import roq, parse, day_bounds, ts_in_index_cond, pull, SPOT_ID  # noqa: E402

FY, SPOTB = "fyers_chain_bars_3m", "hist_spot_bars_1m"
D0, D1 = date(2026, 6, 1), date(2026, 8, 28)
SYMBOLS = ("NIFTY", "SENSEX")
SKIP = {("SENSEX", "2026-08-27")}
FY_REQ = ("underlying", "expiry_date", "strike", "option_type", "ts", "close", "oi", "volume")


def fy_sql(sym, d):
    a, b = day_bounds(d)
    return ("SELECT to_char(ts AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS') AS ts_utc, expiry_date, strike, "
            "option_type, close, oi, volume FROM %s WHERE underlying = '%s' AND ts >= TIMESTAMPTZ '%s' "
            "AND ts < TIMESTAMPTZ '%s' ORDER BY 1, 3, 4;" % (FY, sym, a, b))


def spot_sql(sym, d):
    a, b = day_bounds(d)
    return ("SELECT to_char(bar_ts AT TIME ZONE 'UTC', 'YYYY-MM-DD\"T\"HH24:MI:SS') AS bar_utc, close FROM %s "
            "WHERE instrument_id = '%s' AND bar_ts >= TIMESTAMPTZ '%s' AND bar_ts < TIMESTAMPTZ '%s' ORDER BY 1;"
            % (SPOTB, SPOT_ID[sym], a, b))


def step0(out):
    log = []
    _, rows = parse(roq("SELECT table_name, column_name, data_type FROM information_schema.columns "
                        "WHERE table_schema = 'public' AND table_name IN ('%s', '%s') ORDER BY 1, 2;" % (FY, SPOTB)))
    have = {}
    for t, c, ty in rows:
        have.setdefault(t, {})[c] = ty
    log += ["%s: %s" % (t, ", ".join("%s %s" % kv for kv in sorted(have.get(t, {}).items())) or "NOT VISIBLE")
            for t in (FY, SPOTB)]
    _, pr = parse(roq("SELECT has_table_privilege('public.%s', 'SELECT') AS can_select;" % FY))
    log.append("merdian_ro can select %s: %s" % (FY, pr[0][0]))
    missing = [c for c in FY_REQ if c not in have.get(FY, {})]
    if pr[0][0] != "t" or missing:
        open(os.path.join(out, "step0.txt"), "w").write("\n".join(log) + "\n"); print("\n".join(log))
        print("STOP: %s not readable or columns missing: %s" % (FY, missing)); sys.exit(3)
    _, ot = parse(roq("SELECT underlying, option_type, count(*) AS n FROM %s WHERE ts >= TIMESTAMPTZ '2026-06-01 "
                      "18:30:00+00' AND ts < TIMESTAMPTZ '2026-06-02 18:30:00+00' GROUP BY 1, 2 ORDER BY 1, 2;" % FY))
    log += ["option_type on 2026-06-02: %s %s %s rows" % tuple(r) for r in ot]
    if sum(int(r[2]) for r in ot) == 0:   # the coverage read (05:52) counted 21,735 NIFTY and 28,997 SENSEX rows that day
        open(os.path.join(out, "step0.txt"), "w").write("\n".join(log) + "\n"); print("\n".join(log))
        print("STOP: no %s rows visible on 2026-06-02 (select granted without a row-level policy?)" % FY); sys.exit(3)
    _, idx = parse(roq("SELECT indexdef FROM pg_indexes WHERE schemaname = 'public' AND tablename = '%s' ORDER BY 1;" % FY))
    log += ["index: %s" % r[0] for r in idx]
    plan = roq("EXPLAIN " + fy_sql("NIFTY", date(2026, 6, 2)))
    open(os.path.join(out, "plan_fyers.txt"), "w").write(plan)
    ok = ts_in_index_cond(plan) and "Seq Scan on %s" % FY not in plan
    log.append("plan %s: %s" % (FY, "day's ts range in an index condition" if ok else "DOES NOT BOUND THE DAY"))
    open(os.path.join(out, "step0.txt"), "w").write("\n".join(log) + "\n"); print("\n".join(log))
    if not ok:
        print("STOP: plan check failed; no data was read."); sys.exit(4)
    print("STEP 0 PASS")


def main():
    if len(sys.argv) < 2:
        print(__doc__); sys.exit(2)
    out = os.path.abspath(sys.argv[1]); os.makedirs(out, exist_ok=True)
    if subprocess.run(["git", "-C", out, "rev-parse", "--is-inside-work-tree"], capture_output=True).returncode == 0:
        print("STOP: OUTDIR is inside a git tree; data never goes into git."); sys.exit(7)
    step0(out)
    if "--step0" in sys.argv:
        return
    mpath = os.path.join(out, "manifest.tsv"); done = set()
    if os.path.exists(mpath):
        done = {tuple(l.split("\t")[:3]) for l in open(mpath).read().splitlines()[1:]}
    fh = open(mpath, "a", newline=""); man = csv.writer(fh, delimiter="\t")
    if not done:
        man.writerow(["source", "symbol", "day", "front_expiry", "rows", "stamps", "first", "last", "seconds", "sha256"])
    d = D0
    while d <= D1:
        for sym in SYMBOLS:
            if d.weekday() < 5 and (sym, str(d)) not in SKIP:
                pull(out, man, done, "fyers", sym, d, fy_sql(sym, d)); fh.flush()
                pull(out, man, done, "spotbars", sym, d, spot_sql(sym, d)); fh.flush()
        d += timedelta(days=1)
    fh.close()
    n = sum(1 for _ in open(mpath)) - 1
    print("EXTRACT DONE: %d manifest lines, manifest sha256 %s" % (n, hashlib.sha256(open(mpath, "rb").read()).hexdigest()))


if __name__ == "__main__":
    main()
