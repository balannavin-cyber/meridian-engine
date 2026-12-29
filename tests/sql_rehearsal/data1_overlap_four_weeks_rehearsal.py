"""Rehearsal of DATA1_overlap_four_weeks_window_PROPOSED.sql on a THROWAWAY local PostgreSQL, over the accepted table and its later changes. Never point it at a real database.
  python tests/sql_rehearsal/data1_overlap_four_weeks_rehearsal.py HOST PORT
Every day from 1 Jan 2025 to 31 Dec 2026 is tried for both indices, before and after: only the four weeks, NIFTY, may turn from refused to taken."""
import pathlib, sys
from datetime import date, timedelta
import psycopg2

D = pathlib.Path(__file__).resolve().parents[2] / "docs/research/data"
OLD = ("DATA1_R6_tables_PROPOSED.sql", "DATA1_D_trade_time_PROPOSED.sql", "DATA1_G2c_table_window_PROPOSED.sql", "DATA1_G1c_table_window_PROPOSED.sql")
WEEKS = ((date(2025, 4, 21), date(2025, 4, 25)), (date(2025, 7, 14), date(2025, 7, 18)), (date(2025, 10, 13), date(2025, 10, 17)), (date(2026, 2, 9), date(2026, 2, 13)))


def main(host, port):
    c = psycopg2.connect(host=host, port=port, dbname="postgres", user="postgres"); c.autocommit = True; k = c.cursor()
    k.execute("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'"); assert k.fetchone()[0], "not a local database"
    k.execute("drop table if exists public.data1_overlap_bars, public.data1_next_expiry_fill, public.data1_series_5m; do $$ begin if exists (select 1 from pg_roles where rolname = 'data1_w') then execute 'drop owned by data1_w'; drop role data1_w; end if; end $$")
    for r in ("anon", "authenticated", "service_role", "merdian_ro"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    for f in OLD: k.execute((D / f).read_text(encoding="utf-8"))
    def taken():
        k.execute("select pg_get_expr(conbin, conrelid) from pg_constraint where conname = 'data1_overlap_window'"); rule = k.fetchone()[0]
        k.execute("select underlying, (asof_ts at time zone 'Asia/Kolkata')::date from (select u as underlying, (d::date + time '11:00') at time zone 'Asia/Kolkata' as asof_ts from generate_series(date '2025-01-01', date '2026-12-31', interval '1 day') d, (values ('NIFTY'), ('SENSEX')) x(u)) t where " + rule)
        return set(k.fetchall())
    a = taken(); k.execute("insert into public.data1_overlap_bars (underlying, asof_ts, expiry_date, strike, option_type, bar_ts, close, oi) values ('SENSEX', '2025-06-16 11:00+05:30', '2025-06-19', 80000, 'CE', '2025-06-16 10:59+05:30', 1, 1)")
    k.execute((D / "DATA1_overlap_four_weeks_window_PROPOSED.sql").read_text(encoding="utf-8")); b = taken()
    want = {("NIFTY", x + timedelta(i)) for x, y in WEEKS for i in range((y - x).days + 1)}
    k.execute("select count(*) from public.data1_overlap_bars"); ok = b - a == want and not a - b and k.fetchone()[0] == 1 and not {d for _, d in b} & {date(2026, 3, 30) + timedelta(i) for i in range(145)}
    k.execute("drop table public.data1_overlap_bars, public.data1_next_expiry_fill; drop owned by data1_w; drop role data1_w; create role data1_w")
    print("days taken before %d, after %d, new %d\nDATA1-OVERLAP-FOUR-WEEKS %s" % (len(a), len(b), len(b - a), "PASS" if ok else "FAIL"))
    return not ok


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
