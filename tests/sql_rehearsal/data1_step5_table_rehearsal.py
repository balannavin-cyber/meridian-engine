"""Rehearsal of docs/research/data/DATA1_step5_table_PROPOSED.sql on a THROWAWAY local PostgreSQL. Never point it at a real database.
  python tests/sql_rehearsal/data1_step5_table_rehearsal.py HOST PORT          (host: a socket folder or 127.0.0.1)
One good row goes in for each kind of reading; every rule is then broken once and must be refused by the constraint named for it."""
import pathlib, sys
import psycopg2

SQL = pathlib.Path(__file__).resolve().parents[2] / "docs/research/data/DATA1_step5_table_PROPOSED.sql"
T = lambda h, d="2025-06-12": "%s %s+05:30" % (d, h)
def row(**k):
    r = dict(symbol="NIFTY", ts=T("11:00"), trade_date="2025-06-12", expiry_date="2025-06-19", expiry_rank=1, minutes_to_stop=10350, build_id="b", code_sha256="x", chain_source="hist_option_bars_1m", chain_bar_ts=T("10:59"),
             last_trade_ts=T("10:59"), spot=25000, spot_source="hist_spot_bars_1m", spot_bar_ts=T("10:59"), fwd_oldest_trade_ts=T("10:56"), prev_close_ts=T("15:29", "2025-06-11"), n_legs=200, n_legs_no_bar=3, carried_oi_pct=.1,
             oldest_carry_date="2025-06-11", call_oi=10, put_oi=9, call_oi_chg=1, put_oi_chg=-1, max_pain=25000, put_wall=24800, call_wall=25200, solve_status="OK", forward=25010.0, atm_iv=14, skew_put=1, skew_call=-1, front_less_next=.5,
             gross_band_cr=100, net_cr=20, net_sign=1, gross_top_share=.2, pin_strike=25000, dex_net_cr=5, dex_gross_cr=50, labels=[])
    r.update(k); return r
EXP = dict(expiry_date="2025-06-12", minutes_to_stop=270, labels=["SKEW_NOT_CHECKED", "DEX_NOT_CHECKED", "WALL_STOP_NOT_CHECKED"], put_wall_stop=24900, call_wall_stop=25100, wall_stop_status="OK")
OFF = dict(atm_iv=None, skew_put=None, skew_call=None, front_less_next=None, gross_band_cr=None, net_cr=None, net_sign=None, gross_top_share=None, pin_strike=None, dex_net_cr=None, dex_gross_cr=None, put_wall=None, call_wall=None, forward=None, fwd_oldest_trade_ts=None)
NEXT = dict(expiry_rank=2, expiry_date="2025-06-26", gross_band_cr=None, net_cr=None, net_sign=None, gross_top_share=None, pin_strike=None, front_less_next=None)
GOOD = [row(), row(**NEXT), row(ts=T("11:05"), chain_bar_ts=T("11:04"), last_trade_ts=T("11:03"), spot_bar_ts=T("11:04"), fwd_oldest_trade_ts=T("11:00"), **EXP),
        row(ts=T("09:20"), chain_bar_ts=T("09:19"), last_trade_ts=T("09:19"), spot_bar_ts=T("09:19"), fwd_oldest_trade_ts=T("09:16"), call_oi_chg=None, put_oi_chg=None, labels=["OPENING"]),
        row(ts=T("15:00"), chain_bar_ts=T("14:59"), last_trade_ts=T("14:59"), spot_bar_ts=T("14:59"), fwd_oldest_trade_ts=T("14:56"), **{**EXP, "minutes_to_stop": 30, "labels": EXP["labels"] + ["LATE_EXPIRY"]}),
        row(ts=T("11:10"), chain_bar_ts=T("11:09"), last_trade_ts=T("11:09"), spot_bar_ts=T("11:09"), solve_status="THIN", labels=["THIN"], **OFF),
        row(ts=T("11:15"), chain_bar_ts=T("11:14"), last_trade_ts=T("11:14"), spot_bar_ts=T("11:14"), fwd_oldest_trade_ts=T("11:10"), net_cr=.5, net_sign=None, labels=["NET_SMALL", "NEAR_TIE"]),
        row(ts=T("11:20"), chain_bar_ts=T("11:19"), last_trade_ts=T("11:19"), spot_bar_ts=T("11:19"), fwd_oldest_trade_ts=T("11:16"), prev_close_ts=None, call_oi_chg=None, put_oi_chg=None, labels=["NO_PREV_CLOSE"], spot_source="fyers_index_candles")]
B = dict(build_id="bad")
BAD = [("window", dict(symbol="SENSEX")), ("window", dict(ts=T("11:00", "2025-07-01"), trade_date="2025-07-01", expiry_date="2025-07-03", chain_bar_ts=T("10:59", "2025-07-01"), last_trade_ts=T("10:59", "2025-07-01"), spot_bar_ts=T("10:59", "2025-07-01"), fwd_oldest_trade_ts=T("10:57", "2025-07-01"))),
       ("rank", dict(**{**NEXT, "expiry_rank": 3})), ("rank", dict(expiry_date="2025-06-11")), ("mark", dict(ts=T("11:02"), spot_bar_ts=T("11:00"), fwd_oldest_trade_ts=T("10:58"))), ("mark", dict(ts=T("15:15"), chain_bar_ts=T("15:14"), spot_bar_ts=T("15:14"), fwd_oldest_trade_ts=T("15:12"))),
       ("no_future", dict(chain_bar_ts=T("11:00"))), ("no_future", dict(spot_bar_ts=T("11:00"))), ("no_future", dict(spot_bar_ts=T("10:54"))), ("no_future", dict(fwd_oldest_trade_ts=T("10:54"))), ("no_future", dict(prev_close_ts=T("09:16"))), ("no_future", dict(last_trade_ts=T("11:00"))),
       ("sources", dict(spot_source="guess")), ("label_names", dict(labels=["GOOD"])), ("status", dict(solve_status="THIN", **OFF)), ("opening", dict(labels=["OPENING"], call_oi_chg=None, put_oi_chg=None)),
       ("opening", dict(ts=T("09:55"), chain_bar_ts=T("09:54"), last_trade_ts=T("09:54"), spot_bar_ts=T("09:54"), fwd_oldest_trade_ts=T("09:52"))), ("opening", dict(ts=T("09:55"), chain_bar_ts=T("09:54"), last_trade_ts=T("09:54"), spot_bar_ts=T("09:54"), fwd_oldest_trade_ts=T("09:52"), labels=["OPENING"])),
       ("late", dict(ts=T("15:00"), chain_bar_ts=T("14:59"), spot_bar_ts=T("14:59"), fwd_oldest_trade_ts=T("14:56"), **{**EXP, "minutes_to_stop": 30})), ("late", dict(labels=["LATE_EXPIRY"])), ("prev", dict(prev_close_ts=None, call_oi_chg=None, put_oi_chg=None)),
       ("unsolved", dict(solve_status="THIN_FWD", labels=["THIN_FWD"], **{**OFF, "atm_iv": 14})), ("front_only", dict(**{**NEXT, "pin_strike": 25000})), ("sign", dict(net_sign=-1)), ("sign", dict(net_sign=None)), ("sign", dict(labels=["NET_SMALL"])),
       ("expiry_day", dict(**{**EXP, "labels": ["DEX_NOT_CHECKED", "WALL_STOP_NOT_CHECKED"]})), ("expiry_day", dict(put_wall_stop=24900, labels=["WALL_STOP_NOT_CHECKED"]))]


def main(host, port):
    c = psycopg2.connect(host=host, port=port, dbname="postgres", user="postgres"); c.autocommit = True; k = c.cursor()
    k.execute("select current_setting('server_version_num')::int, inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'"); assert k.fetchone()[1], "not a local database"
    k.execute("drop table if exists public.data1_series_5m")
    for r in ("anon", "authenticated", "service_role", "merdian_ro", "data1_w"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    k.execute("alter default privileges in schema public grant all on tables to anon, authenticated, service_role")      # as Supabase does
    k.execute(SQL.read_text(encoding="utf-8"))
    def put(r): k.execute("insert into public.data1_series_5m (%s) values (%s)" % (", ".join(r), ", ".join(["%s"] * len(r))), list(r.values()))
    for r in GOOD: put(r)
    bad = 0
    for want, change in BAD:
        try: put({**row(**change), **B}); got = "ACCEPTED"
        except psycopg2.errors.CheckViolation as e: got = e.diag.constraint_name.replace("data1_series_", "")
        if got != want: bad += 1; print("rule %-12s broken by %s: %s" % (want, sorted(change), got))
    k.execute("select grantee, string_agg(privilege_type, ',' order by privilege_type) from information_schema.role_table_grants where table_name = 'data1_series_5m' and grantee <> 'postgres' group by 1 order by 1"); grants = k.fetchall()
    ok = grants == [("data1_w", "INSERT,SELECT"), ("merdian_ro", "SELECT")]
    k.execute("select relrowsecurity, (select count(*) from pg_policies where tablename = 'data1_series_5m') from pg_class where oid = 'public.data1_series_5m'::regclass"); rls = k.fetchone()
    k.execute("set role merdian_ro; select count(*) from public.data1_series_5m"); seen = k.fetchone()[0]
    try: k.execute("insert into public.data1_series_5m (symbol) values ('x')"); ro = False
    except psycopg2.errors.InsufficientPrivilege: ro = True
    k.execute("reset role; set role data1_w"); put(row(build_id="w")); w = True
    for s in ("update public.data1_series_5m set spot = 1", "delete from public.data1_series_5m"):
        try: k.execute(s); w = False
        except psycopg2.errors.InsufficientPrivilege: pass
    k.execute("reset role; alter default privileges in schema public revoke all on tables from anon, authenticated, service_role; drop table public.data1_series_5m")
    good = not bad and ok and rls == (True, 3) and seen == len(GOOD) and ro and w
    print("good rows %d in, broken rows refused by the right rule %d of %d, grants %s, row security %s, reader %s, writer %s\nDATA1-STEP5-TABLE %s" % (
        len(GOOD), len(BAD) - bad, len(BAD), "right" if ok else grants, rls, "reads only" if ro else "CAN WRITE", "adds only" if w else "CAN CHANGE", "PASS" if good else "FAIL"))
    return not good


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
