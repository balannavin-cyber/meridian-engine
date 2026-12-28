"""Rehearsal of docs/research/data/data1_series_load.py on a THROWAWAY local PostgreSQL, with the accepted table definition. Never point it at a real database.
  python tests/sql_rehearsal/data1_series_load_rehearsal.py HOST PORT          The file is made by the builder from artificial prices (tests/test_data1_build.py)."""
import csv, gzip, hashlib, io, os, pathlib, sys, tempfile, warnings
from datetime import datetime, timedelta, timezone
import psycopg2

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT), str(ROOT / "tests"), str(ROOT / "docs/research/data")]; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import test_data1_build as T
import data1_series_load as L


def main(host, port):
    os.chdir(tempfile.mkdtemp(prefix="ld")); m = T.M()
    for n in T.NAMES: setattr(m, n, __import__(n))
    m.data1_build.MARKS = T.MARKS; _, rows, _, sha = T.built(m); n = len(rows)
    adm = psycopg2.connect(host=host, port=port, dbname="postgres", user="postgres"); adm.autocommit = True; k = adm.cursor()
    k.execute("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'"); assert k.fetchone()[0], "not a local database"
    k.execute("drop table if exists public.data1_series_5m")
    for r in ("anon", "authenticated", "service_role", "merdian_ro", "data1_w"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    k.execute("alter role data1_w login"); k.execute((ROOT / "docs/research/data/DATA1_step5_table_PROPOSED.sql").read_text(encoding="utf-8"))
    count = lambda: (k.execute("select count(*) from public.data1_series_5m"), k.fetchone()[0])[1]
    con = lambda: psycopg2.connect(host=host, port=port, dbname="postgres", user="data1_w")
    def spoil(change, name="bad.csv.gz"):
        r = list(csv.reader(io.StringIO(gzip.open("a.csv.gz", "rt").read()))); change(r); s = io.StringIO(); csv.writer(s, lineterminator="\n").writerows(r)
        with gzip.open(name, "wt", newline="") as f: f.write(s.getvalue())
        return name, hashlib.sha256(open(name, "rb").read()).hexdigest(), len(r) - 1
    bad = []
    def refuse(what, words, *a):
        try: L.load(con(), *a, out=lambda t: None); got = "loaded"
        except SystemExit as e: got = str(e)
        except psycopg2.Error as e: got = str(e)
        if words not in got or count() != want[0]: bad.append("%s: %s, table %d" % (what, got[:120], count()))
    want = [0]
    refuse("another sha256", "sha256 is", "a.csv.gz", "0" * 64, n)
    refuse("another number of rows", "rows, not", "a.csv.gz", sha, n + 1)
    c = lambda r, name: r[0].index(name)
    refuse("a row the table refuses", "data1_series_sign", *spoil(lambda r: next(x for x in r[1:] if x[c(r, "net_sign")] == "1").__setitem__(c(r, "net_sign"), "-1")))
    refuse("a row twice", "duplicate key", *spoil(lambda r: r.append(list(r[-1]))))
    refuse("the other index", "data1_series_window", *spoil(lambda r: [x.__setitem__(c(r, "symbol"), "SENSEX") for x in r[1:]]))
    refuse("two builds", "more than one build_id", *spoil(lambda r: r[-1].__setitem__(c(r, "build_id"), "other")))
    refuse("a column missing", "columns are not", *spoil(lambda r: [x.pop() for x in r]))
    # the table changes a value on its way in: only the row-by-row comparison can see it
    k.execute("create function pg_temp.f() returns trigger language plpgsql as $$ begin new.max_pain := new.max_pain + 50; return new; end $$; create trigger t before insert on public.data1_series_5m for each row when (new.expiry_rank = 2) execute function pg_temp.f()")
    refuse("a value changed on the way", "A3 failed", "a.csv.gz", sha, n); k.execute("drop trigger t on public.data1_series_5m")
    o = []; done = L.load(con(), "a.csv.gz", sha, n, out=o.append); want[0] = n
    if not done or count() != n or "A3  rows: file %d, added %d, table %d.  Only in the file 0, only in the table 0   ok" % (n, n, n) not in "\n".join(o): bad.append("the good file: %s" % o[-3:])
    refuse("the same month again", "already holds", "a.csv.gz", sha, n)
    # engine, 28 Dec: the same month under a second build_id is refused too
    refuse("the same month, another build", "already holds", *spoil(lambda r: [x.__setitem__(c(r, "build_id"), "data1-v2") for x in r[1:]]))
    # one day of the month only, another build: still those days of that index
    refuse("one day of it, another build", "already holds", *spoil(lambda r: r.__setitem__(slice(1, None), [x[:c(r, "build_id")] + ["data1-v3"] + x[c(r, "build_id") + 1:] for x in r[1:] if x[c(r, "trade_date")] == r[1][c(r, "trade_date")]])))
    ist = timezone(timedelta(hours=5, minutes=30))
    for t, ok in ((datetime(2026, 12, 28, 8, 29, tzinfo=ist), 1), (datetime(2026, 12, 28, 8, 30, tzinfo=ist), 0), (datetime(2026, 12, 28, 15, 44, tzinfo=ist), 0), (datetime(2026, 12, 28, 15, 45, tzinfo=ist), 1), (datetime(2026, 12, 27, 11, 0, tzinfo=ist), 1)):
        try: L.check_hours(t); got = 1
        except SystemExit: got = 0
        if got != ok: bad.append("hours %s" % t)
    k.execute("drop table public.data1_series_5m; alter role data1_w nologin")
    print("\n".join(o[-3:]) + "\n" + "\n".join(bad) + "\nDATA1-SERIES-LOAD %s: 1 good load, 11 refusals that leave the table as it was, 5 clock readings" % ("PASS" if not bad else "FAIL"))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
