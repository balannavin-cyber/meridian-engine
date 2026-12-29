"""Rehearsal of DATA1_step5_window_six_months_PROPOSED.sql on a THROWAWAY local PostgreSQL: the accepted table, the real files of June and September 2025, then the change.
  python tests/sql_rehearsal/data1_step5_six_months_rehearsal.py HOST PORT          Never point it at a real database.
Every day of 2025 and 2026 is tried for both indices: exactly the eight months, NIFTY, may be taken."""
import pathlib, sys
from datetime import date, timedelta
import psycopg2

D = pathlib.Path(__file__).resolve().parents[2] / "docs/research/data"; sys.path[:0] = [str(D)]; sys.dont_write_bytecode = True
import data1_series_load as L
FILES = {"june": ("data1_series_2025-06.csv.gz", "3beeda846a790f83e2ace75956bccc8800347fa9cda57bd1942314c16f3a5545", 2982), "sept": ("data1_series_2025-09.csv.gz", "d1470ebf3029d2e24c72a5d717bac02d73e649fb528949e0dc17993265b16e5c", 3124)}
MONTHS = ("2025-05", "2025-06", "2025-08", "2025-09", "2025-11", "2025-12", "2026-01", "2026-03")


def main(host, port):
    con = lambda u="postgres": psycopg2.connect(host=host, port=port, dbname="postgres", user=u)
    c = con(); c.autocommit = True; k = c.cursor(); bad = []
    def one(q): k.execute(q); return k.fetchone()
    assert one("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'")[0], "not a local database"
    sql = lambda f: k.execute((D / f).read_text(encoding="utf-8"))
    k.execute("drop table if exists public.data1_series_5m")
    for r in ("anon", "authenticated", "service_role", "merdian_ro", "data1_w"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    sql("DATA1_step5_table_PROPOSED.sql"); k.execute("alter role data1_w login")
    put = lambda n: L.load(con("data1_w"), str(D / FILES[n][0]), *FILES[n][1:], out=lambda t: None)
    def stops(what):
        try: sql("DATA1_step5_window_six_months_PROPOSED.sql"); bad.append(what + ": applied")
        except psycopg2.Error as e:
            if "does not hold June" not in str(e): bad.append("%s: %s" % (what, e))
        k.execute("rollback")
    stops("an empty table"); put("june"); stops("June alone"); sql("DATA1_step5_window_2025-09_PROPOSED.sql"); put("sept")
    state = lambda: one("select (select md5(string_agg(t::text, '|' order by ts, expiry_rank)) from public.data1_series_5m t), (select string_agg(conname || pg_get_constraintdef(oid), '|' order by conname) from pg_constraint where conrelid = 'public.data1_series_5m'::regclass and conname <> 'data1_series_window'), "
                        "(select string_agg(grantee || privilege_type, ',' order by grantee, privilege_type) from information_schema.role_table_grants where table_name = 'data1_series_5m'), (select relrowsecurity from pg_class where oid = 'public.data1_series_5m'::regclass), (select count(*) from pg_policies where tablename = 'data1_series_5m')")
    before = state(); sql("DATA1_step5_window_six_months_PROPOSED.sql")
    if state() != before: bad.append("something else changed")
    rule = one("select pg_get_expr(conbin, conrelid) from pg_constraint where conname = 'data1_series_window'")[0]
    k.execute("select symbol, trade_date from (select u as symbol, d::date as trade_date from generate_series(date '2025-01-01', date '2026-12-31', interval '1 day') d, (values ('NIFTY'), ('SENSEX')) x(u)) t where " + rule)
    got, all_days = set(k.fetchall()), [date(2025, 1, 1) + timedelta(i) for i in range(730)]
    want = {("NIFTY", d) for d in all_days if d.isoformat()[:7] in MONTHS and d <= date(2026, 3, 27)}
    if got != want: bad.append("days: %s" % sorted(got ^ want)[:5])
    k.execute("insert into public.data1_series_5m select (jsonb_populate_record(t, '{\"build_id\": \"x\"}')).* from public.data1_series_5m t limit 1"); stops("a row more than the two months")
    k.execute("drop table public.data1_series_5m; alter role data1_w nologin")
    print("\n".join(bad) + "\nDATA1-WINDOW-SIX-MONTHS %s: %d days taken, NIFTY only; both months' rows, the other rules, grants and row security unchanged; 3 wrong runs stopped" % ("FAIL" if bad else "PASS", len(got)))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
