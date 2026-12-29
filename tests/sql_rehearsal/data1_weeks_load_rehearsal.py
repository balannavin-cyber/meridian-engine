"""Rehearsal of data1_weeks.py load on a THROWAWAY local PostgreSQL: the accepted overlap table with all its changes, files made by the real pull and cut from a stand-in for Fyers.
  python tests/sql_rehearsal/data1_weeks_load_rehearsal.py HOST PORT          Never point it at a real database."""
import contextlib, io, os, pathlib, shutil, sys, tempfile
import psycopg2

ROOT = pathlib.Path(__file__).resolve().parents[2]; D = ROOT / "docs/research/data"
sys.path[:0] = [str(ROOT / "tests"), str(ROOT / "tests/sql_rehearsal")]; sys.dont_write_bytecode = True
import test_data1_weeks as T
import data1_overlap_four_weeks_rehearsal as R


def main(host, port):
    con = lambda u: psycopg2.connect(host=host, port=port, dbname="postgres", user=u); c = con("postgres"); c.autocommit = True; k = c.cursor(); bad = []
    k.execute("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'"); assert k.fetchone()[0], "not a local database"
    k.execute("drop table if exists public.data1_overlap_bars, public.data1_next_expiry_fill, public.data1_series_5m; do $$ begin if exists (select 1 from pg_roles where rolname = 'data1_w') then execute 'drop owned by data1_w'; drop role data1_w; end if; end $$")
    for r in ("anon", "authenticated", "service_role", "merdian_ro"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    for f in R.OLD: k.execute((D / f).read_text(encoding="utf-8"))
    os.chdir(tempfile.mkdtemp(prefix="wl")); sys.path.insert(0, os.getcwd())
    for n in T.MODS: shutil.copy((ROOT / "tools/fyers_pull" if n.startswith("fyers") else D) / (n + ".py"), ".")
    T.run("pull", T.Fyers()); whole, had = T.loaded(T.LOST); T.run("cut")
    import data1_load, data1_weeks as W
    def quiet(f):
        o = io.StringIO()
        with contextlib.redirect_stdout(o):
            try: r = f()
            except (SystemExit, psycopg2.Error) as e: r = str(e)
        return r, o.getvalue()
    def total(): k.execute("select count(*), md5(string_agg(t::text, '|' order by asof_ts, expiry_date, strike, option_type)) from (select underlying, asof_ts, expiry_date, strike, option_type, bar_ts, close, oi, trade_ts from public.data1_overlap_bars where asof_ts between '2025-12-01' and '2025-12-31') t"); return k.fetchone()
    count = lambda: (k.execute("select count(*) from public.data1_overlap_bars"), k.fetchone()[0])[1]
    def want(what, r, words, n):
        if words not in str(r) or count() != n: bad.append("%s: %s, table %d of %d" % (what, r, count(), n))
    load = lambda: quiet(lambda: W.load_into(con("data1_w")))
    want("without December's loaded rows", load()[0], "before the load", 0)
    quiet(lambda: data1_load.load(con("data1_w"), [("data1_cut2_out/B3_NIFTY.csv.gz", "data1_overlap_bars", had)])); assert count() == had
    want("before the table change", load()[0], "data1_overlap_window", had)
    k.execute((D / "DATA1_overlap_four_weeks_window_PROPOSED.sql").read_text(encoding="utf-8")); first = total()
    n4 = len(T.out("four_weeks_NIFTY.csv.gz")); r, o = load(); want("the load", r, "True", n4 + whole)
    if "December %d of %d (loaded before %d, added %d)" % (whole, whole, had, whole - had) not in o: bad.append(o)
    k.execute("select count(distinct (asof_ts at time zone 'Asia/Kolkata')::date) from public.data1_overlap_bars"); days = k.fetchone()[0]
    want("a second load", load()[0], "before the load", n4 + whole)
    # December now equals a whole cut of a complete pull, and the rows loaded first are as they were
    k.execute("select count(*) from public.data1_overlap_bars where asof_ts between '2025-12-01' and '2025-12-31' and (expiry_date::text, strike::text, option_type) not in (%s)" % ", ".join("('%s', '%s', '%s')" % x for x in sorted(T.LOST)))
    if k.fetchone()[0] != first[0] or days != 25: bad.append("December's first rows, or the days: %d" % days)
    k.execute("drop table public.data1_overlap_bars, public.data1_next_expiry_fill; drop owned by data1_w; drop role data1_w; create role data1_w")
    print("\n".join(str(b) for b in bad) + "\nDATA1-WEEKS-LOAD %s: four weeks %d rows, December %d + %d; 3 wrong loads refused, nothing added by them" % ("FAIL" if bad else "PASS", n4, had, whole - had))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
