"""Rehearsal of DATA1_step5_window_last_four_PROPOSED.sql on a THROWAWAY local PostgreSQL: the accepted table, the real files of June and September 2025, the six-months change, then this one.
  python tests/sql_rehearsal/data1_step5_last_four_rehearsal.py HOST PORT          Never point it at a real database."""
import pathlib, sys
from datetime import date, timedelta
import psycopg2

D = pathlib.Path(__file__).resolve().parents[2] / "docs/research/data"; sys.path[:0] = [str(D), str(pathlib.Path(__file__).parent)]; sys.dont_write_bytecode = True
import data1_series_load as L
import data1_step5_six_months_rehearsal as S
NAME, NEW = "DATA1_step5_window_last_four_PROPOSED.sql", ("data1_series_window", "data1_series_label_names", "data1_series_short_carry", "data1_series_special")


def main(host, port):
    con = lambda u="postgres": psycopg2.connect(host=host, port=port, dbname="postgres", user=u); c = con(); c.autocommit = True; k = c.cursor(); bad = []
    def one(q): k.execute(q); return k.fetchone()
    assert one("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'")[0], "not a local database"
    sql = lambda f: k.execute((D / f).read_text(encoding="utf-8"))
    k.execute("drop table if exists public.data1_series_5m")
    for r in ("anon", "authenticated", "service_role", "merdian_ro", "data1_w"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    sql("DATA1_step5_table_PROPOSED.sql"); k.execute("alter role data1_w login"); put = lambda n: L.load(con("data1_w"), str(D / S.FILES[n][0]), *S.FILES[n][1:], out=lambda t: None)
    put("june"); sql("DATA1_step5_window_2025-09_PROPOSED.sql"); put("sept")
    try: sql(NAME); bad.append("applied before the six months")
    except psycopg2.Error as e:
        if "six months are not allowed yet" not in str(e): bad.append(str(e))
    k.execute("rollback"); sql("DATA1_step5_window_six_months_PROPOSED.sql")
    state = lambda: one("select (select md5(string_agg(t::text, '|' order by ts, expiry_rank)) from public.data1_series_5m t), (select string_agg(conname || pg_get_constraintdef(oid), '|' order by conname) from pg_constraint where conrelid = 'public.data1_series_5m'::regclass and conname not in ('%s')), "
                        "(select string_agg(grantee || privilege_type, ',' order by grantee, privilege_type) from information_schema.role_table_grants where table_name = 'data1_series_5m'), (select relrowsecurity from pg_class where oid = 'public.data1_series_5m'::regclass), (select count(*) from pg_policies where tablename = 'data1_series_5m')" % "', '".join(NEW))
    before = state(); sql(NAME)
    if state() != before: bad.append("something else changed")
    # every day of 2025 and 2026, both indices, with no label, with each and with both: what the four rules take together
    k.execute("select string_agg(pg_get_expr(conbin, conrelid), ' AND ') from pg_constraint where conrelid = 'public.data1_series_5m'::regclass and conname = any (%s)", (list(NEW),)); rule = k.fetchone()[0]
    k.execute("select symbol, trade_date, array_to_string(labels, '+') from (select u as symbol, d::date as trade_date, l::text[] as labels from generate_series(date '2025-01-01', date '2026-12-31', interval '1 day') d, (values ('NIFTY'), ('SENSEX')) x(u), "
              "(values ('{}'), ('{SHORT_CARRY}'), ('{SPECIAL_SESSION}'), ('{SHORT_CARRY,SPECIAL_SESSION}'), ('{OTHER}')) y(l)) t where " + rule)
    got, want, d = set(k.fetchall()), set(), date(2025, 4, 1)
    while d <= date(2026, 3, 27): want.add(("NIFTY", d, "SHORT_CARRY" if d <= date(2025, 4, 16) else "SPECIAL_SESSION" if d == date(2025, 10, 21) else "")); d += timedelta(1)
    if got != want: bad.append("days and labels: %s" % sorted(got ^ want)[:4])
    k.execute("drop table public.data1_series_5m; alter role data1_w nologin")
    print("\n".join(bad) + "\nDATA1-WINDOW-LAST-FOUR %s: %d days, each with exactly the label its rule demands; loaded rows, the other rules, grants and row security unchanged; refused before the six months" % ("FAIL" if bad else "PASS", len(got)))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
