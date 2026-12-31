"""Rehearsal of DATA1_SENSEX_window_PROPOSED.sql and of the load of data1_sensex_pull.py on a THROWAWAY local PostgreSQL, with made-up rows.
  python tests/sql_rehearsal/data1_sensex_window_rehearsal.py HOST PORT          Never point it at a real database. It makes and drops a database of its own."""
import contextlib, csv, gzip, io, os, pathlib, re, sys, tempfile
import psycopg2

ROOT = pathlib.Path(__file__).resolve().parents[2]; D = ROOT / "docs/research/data"
sys.path.insert(0, str(D)); sys.dont_write_bytecode = True
read = lambda n: (D / n).read_text(encoding="utf-8")
NEW, OLD, DB = read("DATA1_SENSEX_window_PROPOSED.sql"), read("DATA1_overlap_four_weeks_window_PROPOSED.sql"), "data1_window_scratch"
TABLE = re.search(r"CREATE TABLE public\.data1_overlap_bars \(.*?\n\);", read("DATA1_R6_tables_PROPOSED.sql"), re.S).group(0)
NINE = [("2026-11-02", "2026-11-13"), ("2025-05-19", "2025-05-23"), ("2025-08-18", "2025-08-22"), ("2025-11-10", "2025-11-14"), ("2026-01-19", "2026-01-23"), ("2025-04-21", "2025-04-25"), ("2025-07-14", "2025-07-18"), ("2025-10-13", "2025-10-17"), ("2026-02-09", "2026-02-13")]


def main(host, port):
    con = lambda user="postgres", db=DB: psycopg2.connect(host=host, port=port, dbname=db, user=user)
    a = con(db="postgres"); a.autocommit = True; z = a.cursor(); bad = []
    z.execute("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'"); assert z.fetchone()[0], "not a local database"
    z.execute("drop database if exists " + DB); z.execute("create database " + DB)
    z.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = 'data1_other') then create role data1_other superuser; end if; if not exists (select 1 from pg_roles where rolname = 'data1_w') then create role data1_w; end if; end $$")
    c = con(); c.autocommit = True; k = c.cursor()
    k.execute(TABLE); k.execute("alter table public.data1_overlap_bars add column trade_ts timestamptz"); k.execute("grant select, insert on public.data1_overlap_bars to data1_w; grant temp on database %s to data1_w" % DB)
    def stops(words, what):
        try: k.execute(NEW); bad.append(what + ": applied")
        except psycopg2.Error as e:
            if words not in str(e): bad.append("%s: %s" % (what, e))
        k.execute("rollback")
    def put(day, name="SENSEX", clock="11:00"):
        try: k.execute("insert into public.data1_overlap_bars values (%s, %s::timestamptz, '2027-01-01', 1, 'CE', %s::timestamptz - interval '1 minute', 1, 1)", (name, "%s %s+05:30" % (day, clock), "%s %s+05:30" % (day, clock))); return "in"
        except psycopg2.errors.CheckViolation as e: return e.diag.constraint_name
    W = "data1_overlap_window"
    stops("not the one of 29 Dec", "on the first table"); k.execute(OLD)
    for day in (x for p in NINE for x in p):
        if (put(day), put(day, "NIFTY")) != (W, "in"): bad.append("before: %s" % day)
    k.execute("set role data1_other"); stops("apply as postgres", "another role"); k.execute("reset role")
    def one(q): k.execute(q); return k.fetchone()
    state = lambda: one("select (select md5(string_agg(t::text, '|' order by t::text)) from public.data1_overlap_bars t), (select string_agg(conname || pg_get_constraintdef(oid), '|' order by conname) from pg_constraint where conrelid = 'public.data1_overlap_bars'::regclass and conname <> 'data1_overlap_window')")
    was = state(); k.execute(NEW)
    if state() != was: bad.append("something else changed")
    from datetime import date, timedelta
    for p in NINE:
        lo, hi = map(date.fromisoformat, p)
        got = [put(str(lo - timedelta(1)), clock="23:59"), put(p[0], clock="00:01"), put(p[1], clock="23:59"), put(str(hi + timedelta(1)), clock="00:01")]
        if got != [W, "in", "in", W]: bad.append("%s: %s" % (p, got))
    for day in ("2026-03-30", "2026-05-25", "2026-08-21", "2026-11-26", "2026-12-01", "2027-01-29"):
        if put(day) != W: bad.append("%s went in" % day)
    for day in ("2026-10-08", "2026-10-15", "2026-10-22", "2026-10-29", "2026-10-30"):
        if put(day, clock="15:40") != "in": bad.append("%s 15:40 refused" % day)
    stops("not the one of 29 Dec", "a second time")
    # ---- the load, as data1_w, from files such as the cut writes
    k.execute("delete from public.data1_overlap_bars where underlying = 'SENSEX'"); here = os.getcwd()
    with tempfile.TemporaryDirectory() as t:
        import data1_cut as d, data1_sensex_pull as s
        os.chdir(t); os.makedirs(s.OUT)
        def u(day, clock): import datetime as T; return (T.datetime.fromisoformat("%s %s+05:30" % (day, clock)).astimezone(T.timezone.utc)).strftime("%Y-%m-%d %H:%M:%S+00")
        def row(day, clock, before): return ["SENSEX", u(day, clock), "2027-01-01", "80000", "CE", u(day, before), "1", "5", "fyers_expired", ""]
        sets = {"gates": [row(x, "15:40", "15:39") for x in [*s.CLOSES, s.g.ANCHOR] + s.g.SESSIONS] + [row(x, "11:00", "10:59") for x in s.g.SESSIONS], "weeks": [row(p[i], "11:00", "10:59") for t_, p in s.PARTS.items() if t_ != "NOV26" for i in (0, 1)]}
        with open(s.OUT + "/MANIFEST.txt", "w") as m:
            for what, rows in sets.items():
                with gzip.open("%s/%s" % (s.OUT, s.FILES[what]), "wt", newline="") as f: w = csv.writer(f, lineterminator="\n"); w.writerow(d.COLS); w.writerows(rows)
                m.write("%s  %s  rows %d\n" % (d.sha("%s/%s" % (s.OUT, s.FILES[what])), s.FILES[what], len(rows)))
        l = con(); l.cursor().execute("set session role data1_w"); l.commit()
        def go(what):
            with contextlib.redirect_stdout(io.StringIO()):
                try: return s.load_into(l, what)
                except SystemExit as e: l.rollback(); return str(e)
        for r in ("2026-10-08", "15:30"), ("2026-10-30", "15:30"), ("2025-06-17", "11:00"): put(r[0], clock=r[1])             # rows of 26 Dec: they must not be counted
        first = go("gates")
        if first is not True or one("select count(*) from public.data1_overlap_bars where underlying = 'SENSEX'")[0] != 3 + len(sets["gates"]): bad.append("gates: %s" % first)
        if "Nothing was added" not in str(go("gates")): bad.append("gates twice")
        if go("weeks") is not True: bad.append("weeks")
        with open("%s/%s" % (s.OUT, s.FILES["weeks"]), "ab") as f: f.write(b"x")
        if "not the file the cut wrote" not in str(go("weeks")): bad.append("another file was loaded")
        l.close(); os.chdir(here)
    c.close(); z.execute("drop database " + DB); z.execute("drop role data1_other")
    print("\n".join(bad) + "\nDATA1-SENSEX-WINDOW %s: nine windows opened for SENSEX to the day, other days refused, rows and other rules unchanged; 3 wrong runs stopped; gates and weeks loaded one by one, a second load and a changed file stopped" % ("FAIL" if bad else "PASS"))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
