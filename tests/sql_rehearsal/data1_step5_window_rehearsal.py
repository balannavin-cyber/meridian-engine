"""Rehearsal of DATA1_step5_window_2025-09_PROPOSED.sql on a THROWAWAY local PostgreSQL: the accepted table, the real file of June 2025, then the change.
  python tests/sql_rehearsal/data1_step5_window_rehearsal.py HOST PORT          Never point it at a real database."""
import pathlib, sys
from datetime import date, timedelta
import psycopg2

ROOT = pathlib.Path(__file__).resolve().parents[2]; D = ROOT / "docs/research/data"
sys.path[:0] = [str(D), str(ROOT / "tests/sql_rehearsal")]; sys.dont_write_bytecode = True
import data1_series_load as L
import data1_step5_table_rehearsal as R
SQL = (D / "DATA1_step5_window_2025-09_PROPOSED.sql").read_text(encoding="utf-8")


def main(host, port):
    con = lambda u="postgres": psycopg2.connect(host=host, port=port, dbname="postgres", user=u)
    c = con(); c.autocommit = True; k = c.cursor(); bad = []
    k.execute("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'"); assert k.fetchone()[0], "not a local database"
    k.execute("drop table if exists public.data1_series_5m")
    for r in ("anon", "authenticated", "service_role", "merdian_ro", "data1_w"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    k.execute((D / "DATA1_step5_table_PROPOSED.sql").read_text(encoding="utf-8")); k.execute("alter role data1_w login")
    def one(q): k.execute(q); return k.fetchone()
    def stops(words, what):
        try: k.execute(SQL); bad.append(what + ": applied")
        except psycopg2.Error as e:
            if words not in str(e): bad.append("%s: %s" % (what, e))
        k.execute("rollback")
    stops("does not hold June 2025 alone", "an empty table")
    L.load(con("data1_w"), str(D / "data1_series_2025-06.csv.gz"), "3beeda846a790f83e2ace75956bccc8800347fa9cda57bd1942314c16f3a5545", 2982, out=lambda t: None)
    k.execute("create role other superuser") if not one("select count(*) from pg_roles where rolname = 'other'")[0] else None
    k.execute("set role other"); stops("apply as postgres", "another role"); k.execute("reset role")
    state = lambda: one("select (select md5(string_agg(t::text, '|' order by ts, expiry_rank)) from public.data1_series_5m t), (select string_agg(conname || pg_get_constraintdef(oid), '|' order by conname) from pg_constraint where conrelid = 'public.data1_series_5m'::regclass and conname <> 'data1_series_window'), "
                        "(select string_agg(grantee || privilege_type, ',' order by grantee, privilege_type) from information_schema.role_table_grants where table_name = 'data1_series_5m'), (select relrowsecurity from pg_class where oid = 'public.data1_series_5m'::regclass), (select count(*) from pg_policies where tablename = 'data1_series_5m')")
    before = state(); k.execute(SQL)
    if state() != before: bad.append("something else changed")
    def put(day, **kw):
        t = lambda h, d=day: "%s %s+05:30" % (d, h)
        r = R.row(ts=t("11:00"), trade_date=day, expiry_date=(date.fromisoformat(day) + timedelta(2)).isoformat(), chain_bar_ts=t("10:59"), last_trade_ts=t("10:59"), spot_bar_ts=t("10:59"), fwd_oldest_trade_ts=t("10:56"),
                  prev_close_ts=t("15:29", (date.fromisoformat(day) - timedelta(1)).isoformat()), oldest_carry_date=(date.fromisoformat(day) - timedelta(1)).isoformat(), build_id="t", **kw)
        try: k.execute("insert into public.data1_series_5m (%s) values (%s)" % (", ".join(r), ", ".join(["%s"] * len(r))), list(r.values())); return "in"
        except psycopg2.errors.CheckViolation as e: return e.diag.constraint_name
    for day, want in (("2025-06-02", "in"), ("2025-06-30", "in"), ("2025-09-01", "in"), ("2025-09-30", "in"), ("2025-05-30", 0), ("2025-07-01", 0), ("2025-08-29", 0), ("2025-10-01", 0), ("2026-04-01", 0), ("2026-06-01", 0), ("2026-12-28", 0)):
        got = put(day)
        if got != (want or "data1_series_window"): bad.append("%s: %s" % (day, got))
    if put("2025-09-02", symbol="SENSEX") != "data1_series_window": bad.append("SENSEX went in")
    stops("does not hold June 2025 alone", "a second time")
    k.execute("drop table public.data1_series_5m; alter role data1_w nologin; drop role other")
    print("\n".join(bad) + "\nDATA1-WINDOW-2025-09 %s: June's rows, the other rules, grants and row security unchanged; 4 days taken, 7 days and SENSEX refused; 3 wrong runs stopped" % ("FAIL" if bad else "PASS"))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
