"""Rehearsal of DATA1_step5_window_sensex_2025-06_PROPOSED.sql on a THROWAWAY local PostgreSQL. Never point it at a real database.
  python tests/sql_rehearsal/data1_step5_sensex_rehearsal.py HOST PORT
NIFTY's twelve real files are loaded under the rules in force; then this change. What is proven: nothing of NIFTY moves, by the change or by SENSEX rows; each rule takes the rows it should and refuses, by its own
name, a row that breaks it; the loader's check A3 reads the same for a NIFTY month with and without SENSEX in the table. SENSEX's file here is NIFTY's June under another name, cut by the real code: no SENSEX figure."""
import csv, glob, gzip, hashlib, io, os, pathlib, sys, tempfile
import psycopg2

D = pathlib.Path(__file__).resolve().parents[2] / "docs/research/data"; sys.path[:0] = [str(D), str(pathlib.Path(__file__).parent)]; sys.dont_write_bytecode = True
import data1_build as B, data1_build3 as B3, data1_month3 as M3, data1_build_check as C, data1_series_load as L
NAME = "DATA1_step5_window_sensex_2025-06_PROPOSED.sql"
SEQ = (("2025-06",), "DATA1_step5_window_2025-09_PROPOSED.sql", ("2025-09",), "DATA1_step5_window_six_months_PROPOSED.sql", ("2025-05", "2025-08", "2025-11", "2026-01", "2026-03", "2025-12"), "DATA1_step5_window_last_four_PROPOSED.sql", ("2025-07", "2025-10", "2026-02", "2025-04"))


def sensex():
    """NIFTY's June as SENSEX rows, cut and written by the real code."""
    B3.use(); rows = []
    with gzip.open(D / "data1_series_2025-06.csv.gz", "rt", newline="") as f:
        for r in csv.DictReader(f):
            x = {c: v if v != "" else None for c, v in r.items()}; x.update(symbol="SENSEX", expiry_rank=int(r["expiry_rank"]), labels=set(r["labels"].strip("{}").split(",")) - {""}, code_sha256=B.code_sha()); x = B3.cut(x); rows.append(B3.no_change(x) if x["trade_date"] == "2025-06-06" else x)      # 6 June as the real month will have it: no change, NO_PREV_CLOSE
    B.SMALL = set(); return B.write(rows, "sensex.csv.gz"), rows


def main(host, port):
    os.chdir(tempfile.mkdtemp(prefix="sx")); con = lambda u="postgres": psycopg2.connect(host=host, port=port, dbname="postgres", user=u); c = con(); c.autocommit = True; k = c.cursor(); bad = []
    def one(q): k.execute(q); return k.fetchone()
    assert one("select inet_server_addr() is null or host(inet_server_addr()) = '127.0.0.1'")[0], "not a local database"
    sql = lambda f: k.execute((D / f).read_text(encoding="utf-8"))
    k.execute("drop table if exists public.data1_series_5m")
    for r in ("anon", "authenticated", "service_role", "merdian_ro", "data1_w"): k.execute("do $$ begin if not exists (select 1 from pg_roles where rolname = '%s') then create role %s; end if; end $$" % (r, r))
    sql("DATA1_step5_table_PROPOSED.sql"); k.execute("alter role data1_w login")
    def put(path, out=lambda t: None):
        raw = open(path, "rb").read(); return L.load(con("data1_w"), str(path), hashlib.sha256(raw).hexdigest(), len(gzip.decompress(raw).decode().splitlines()) - 1, out=out)
    month = lambda m, out=lambda t: None: put(D / ("data1_series_%s.csv.gz" % m), out)
    for s in SEQ:
        if isinstance(s, tuple): [month(m) for m in s]
        elif s != NAME: sql(s)
        if s == ("2025-09",):
            try: sql(NAME); bad.append("applied in the wrong state")
            except psycopg2.Error as e:
                if "not in the state" not in str(e): bad.append(str(e))
            k.execute("rollback")
    counts = "select string_agg(d || ' ' || n || ' ' || a || ' ' || b, '|' order by d) from (select trade_date d, count(*) n, count(call_oi) a, count(net_sign) b from public.data1_series_5m where symbol = 'NIFTY' group by 1) x"
    fixed = ("data1_series_rank", "data1_series_mark", "data1_series_no_future", "data1_series_sources", "data1_series_status", "data1_series_opening", "data1_series_late", "data1_series_prev", "data1_series_unsolved", "data1_series_front_only", "data1_series_sign", "data1_series_expiry_day", "data1_series_short_carry", "data1_series_special", "data1_series_5m_pkey")
    state = lambda: one("select (select md5(string_agg(t::text, '|' order by ts, expiry_rank)) from public.data1_series_5m t where symbol = 'NIFTY'), (%s), (select string_agg(conname || pg_get_constraintdef(oid), '|' order by conname) from pg_constraint where conrelid = 'public.data1_series_5m'::regclass and conname in ('%s')), "
                        "(select string_agg(grantee || privilege_type, ',' order by grantee, privilege_type) from information_schema.role_table_grants where table_name = 'data1_series_5m'), (select relrowsecurity from pg_class where oid = 'public.data1_series_5m'::regclass), (select count(*) from pg_policies where tablename = 'data1_series_5m')" % (counts, "', '".join(fixed)))
    before = state(); nifty = one("select count(*) from public.data1_series_5m")[0]; sql(NAME)
    if state() != before: bad.append("the change moved something of NIFTY, a rule, a grant or row security")
    if "WIDTH OF THE WALL WINDOW IS NOT PROVEN" not in one("select obj_description('public.data1_series_5m'::regclass)")[0]: bad.append("the comment")
    # A3 of a NIFTY month, without SENSEX in the table and then with it
    def a3():
        o = []
        k.execute("delete from public.data1_series_5m where symbol = 'NIFTY' and trade_date between '2025-06-01' and '2025-06-30'"); month("2025-06", o.append); return o
    alone = a3(); sha, rows = sensex(); said = []; put("sensex.csv.gz", said.append); n = one("select count(*) from public.data1_series_5m where symbol = 'SENSEX'")[0]; beside = a3()
    loaded_at = lambda s: [x for i, x in enumerate(s) if i]           # the rows' own text holds loaded_at, which a new load changes; everything else must be equal
    if alone != beside or not any("A3  rows: file 2982, added 2982, table 2982.  Only in the file 0, only in the table 0   ok" in x for x in beside): bad.append("A3 of NIFTY: %s / %s" % (alone[-2:], beside[-2:]))
    if loaded_at(state()) != loaded_at(before) or one("select count(*) from public.data1_series_5m where symbol = 'NIFTY'")[0] != nifty: bad.append("SENSEX rows moved a NIFTY count")
    if n != len(rows) or not any("A3 " in x and x.endswith("ok") for x in said): bad.append("SENSEX's load: %d of %d" % (n, len(rows)))
    try: put("sensex.csv.gz"); bad.append("SENSEX's month twice")
    except SystemExit as e:
        if "already holds" not in str(e): bad.append(str(e))
    o = []                                                           # the check's own reading of the cut agrees with the table's rules
    if not M3.part_a5(C.load("sensex.csv.gz"), o.append): bad.append(o[-1])
    # each rule broken once. Where: which SENSEX row; what: the change; by: the rule that must refuse it
    F, N = "expiry_rank = 1 and trade_date <> expiry_date and solve_status = 'OK' and ", "expiry_rank = 2 and solve_status = 'OK' and "; X = "expiry_rank = 1 and trade_date = expiry_date and skew_call is not null and "
    late, early = "(ts at time zone 'Asia/Kolkata')::time = '11:00'", "(ts at time zone 'Asia/Kolkata')::time = '09:30'"; drop = lambda l: "labels = array_remove(labels, '%s')" % l; add = lambda l: "labels = labels || '%s'::text" % l
    BAD = [(F + late, "net_cr = 5, net_sign = 1", "sensex_never"), (F + late, "dex_net_cr = 5", "sensex_never"), (F + late, add("NET_SMALL"), "sensex_never"), (X + late, "wall_stop_status = 'OK'", "sensex_never"), (N + late, "call_oi = 5", "oi"), (N + late, "max_pain = 5", "oi"),
           (N + late, "put_wall = 5", "oi"), (N + late, "carried_oi_pct = 0", "oi"), (N + late, "wall_window_pts = 5", "oi"), (F + late, "call_oi = null", "oi"), (F + late, "carried_oi_pct = null", "oi"), (F + late, "max_pain = null", "oi"), (F + late, drop("WALL_WINDOW_NOT_PROVEN"), "wall_window"),
           (X + late, add("WALL_WINDOW_NOT_PROVEN"), "wall_window"), (F + early, "skew_put = 1", "skew_opening"), (F + early, drop("SKEW_PUT_OPENING"), "skew_opening"), (F + late, add("SKEW_PUT_OPENING"), "skew_opening"), (X + early, add("SKEW_PUT_OPENING"), "skew_opening"), (N + late, drop("SKEW_WEAK_CONTROL"), "skew_control"),
           (F + late, add("SKEW_WEAK_CONTROL"), "skew_control"), (N + late, drop("NEXT_PRICES_ONLY"), "next_prices"), (F + late, add("NEXT_PRICES_ONLY"), "next_prices"), (X + late, drop("SKEW_NOT_CHECKED"), "expiry_day"), (F + late, add("SKEW_NOT_CHECKED"), "expiry_day"), (F + late, "spot_source = 'fyers_index_candles'", "sensex_sources"),
           (F + late, add("GOOD"), "label_names"), (F + late, "trade_date = trade_date + 30, expiry_date = expiry_date + 30, ts = ts + interval '30 days', chain_bar_ts = chain_bar_ts + interval '30 days', last_trade_ts = last_trade_ts + interval '30 days', spot_bar_ts = spot_bar_ts + interval '30 days', fwd_oldest_trade_ts = fwd_oldest_trade_ts + interval '30 days'", "window")]
    NB = [("expiry_rank = 2 and trade_date = '2025-06-11' and " + late, "call_oi = null", "oi"), ("expiry_rank = 1 and trade_date = '2025-06-11' and " + late, "put_oi = null", "oi"), ("expiry_rank = 2 and trade_date = '2025-06-11' and " + late, add("NEXT_PRICES_ONLY"), "next_prices"), ("expiry_rank = 1 and trade_date = '2025-06-11' and " + late, add("WALL_WINDOW_NOT_PROVEN"), "wall_window")]
    for sym, cases in (("SENSEX", BAD), ("NIFTY", NB)):
        for where, what, rule in cases:
            try:
                k.execute("update public.data1_series_5m set %s where ctid = (select ctid from public.data1_series_5m where symbol = '%s' and %s order by ts limit 1)" % (what, sym, where)); got = "ACCEPTED, %d row" % k.rowcount
            except psycopg2.errors.CheckViolation as e: got = e.diag.constraint_name.replace("data1_series_", "")
            if got != rule: bad.append("%s %s: %s, not %s" % (sym, what[:50], got, rule))
    k.execute("drop table public.data1_series_5m; alter role data1_w nologin")
    print("\n".join(bad) + "\nDATA1-STEP5-SENSEX %s: NIFTY %d rows, %d SENSEX rows beside them; NIFTY's rows, counts and A3 the same before and after; %d broken rows, each refused by its own rule" % ("FAIL" if bad else "PASS", nifty, n, len(BAD) + len(NB)))
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
