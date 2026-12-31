"""Test of docs/research/data/DATA1_S1v_compare.sql on made-up rows. Needs a scratch PostgreSQL on this machine, never the real database: it takes no address, only a local
socket and its port, and makes a database of its own there, data1_s1v_scratch, which it drops at the end. Run: python tests/test_data1_s1v.py SOCKET_FOLDER PORT USER
Each case starts from good rows (both vendors alike, open interest up 5 % a day) and changes one thing."""
import pathlib, subprocess, sys

SQL = (pathlib.Path(__file__).resolve().parents[1] / "docs/research/data/DATA1_S1v_compare.sql").read_text(encoding="utf-8")
FOLDER, PORT, USER = sys.argv[1:4]
assert FOLDER.startswith("/"), "a local socket folder is needed"
BASE = """
create table public.instruments (id uuid primary key, symbol text);
insert into public.instruments values ('00000000-0000-0000-0000-000000000001', 'SENSEX'), ('00000000-0000-0000-0000-000000000002', 'NIFTY');
create table public.hist_option_bars_1m (instrument_id uuid, trade_date date, bar_ts timestamptz, expiry_date date, strike numeric, option_type text, oi bigint);
create table public.data1_overlap_bars (underlying text, asof_ts timestamptz, bar_ts timestamptz, expiry_date date, strike numeric, option_type text, oi bigint);
create temp table w as select * from (values (date '2025-06-17', date '2025-06-24', 1), (date '2025-09-18', date '2025-09-25', 3), (date '2025-12-18', date '2025-12-24', 3), (date '2026-03-12', date '2026-03-19', 3)) v(day, x, back);
create temp table legs as select w.day, w.x, w.day - b as s, w.back - b as nth, 80000 + 100 * k as strike, o as option_type, (10000 * power(1.05, w.back - b))::bigint as oi
  from w cross join generate_series(0, 3) b cross join generate_series(1, 20) k cross join (values ('CE'), ('PE')) t(o) where b <= w.back;
-- the older vendor: a bar at 15:28 (label second 59), a wrong one at 15:30 and later, one of another contract, one of the other index
insert into public.hist_option_bars_1m select '00000000-0000-0000-0000-000000000001', s, (s + time '15:28:59') at time zone 'UTC', x, strike, option_type, oi from legs;
insert into public.hist_option_bars_1m select '00000000-0000-0000-0000-000000000001', s, (s + time '10:00:59') at time zone 'UTC', x, strike, option_type, 1 from legs;
insert into public.hist_option_bars_1m select '00000000-0000-0000-0000-000000000001', s, (s + time '15:30:59') at time zone 'UTC', x, strike, option_type, 999999 from legs;
insert into public.hist_option_bars_1m select '00000000-0000-0000-0000-000000000001', s, (s + time '15:29:59') at time zone 'UTC', day, strike, option_type, 888888 from legs;
insert into public.hist_option_bars_1m select '00000000-0000-0000-0000-000000000002', s, (s + time '15:29:59') at time zone 'UTC', x, strike, option_type, 777777 from legs;
insert into public.data1_overlap_bars select 'SENSEX', (s + time '15:30') at time zone 'Asia/Kolkata', (s + time '15:29') at time zone 'Asia/Kolkata', x, strike, option_type, oi from legs;
insert into public.data1_overlap_bars select 'SENSEX', (s + time '15:10') at time zone 'Asia/Kolkata', (s + time '15:09') at time zone 'Asia/Kolkata', x, strike, option_type, 555555 from legs;
insert into public.data1_overlap_bars select 'NIFTY', (s + time '15:30') at time zone 'Asia/Kolkata', (s + time '15:29') at time zone 'Asia/Kolkata', x, strike, option_type, 444444 from legs;
"""
H, F = "public.hist_option_bars_1m", "public.data1_overlap_bars"
LEG = "strike = 80500 and option_type = 'CE' and expiry_date = date '2025-09-25'"
SX = "instrument_id = '00000000-0000-0000-0000-000000000001'"


DB = "data1_s1v_scratch"


def admin(sql):
    subprocess.run(["psql", "-h", FOLDER, "-p", PORT, "-U", USER, "-d", "postgres", "-X", "-q", "-c", sql], check=True)


def run(change="", sql=SQL):
    script = "\\set ON_ERROR_STOP on\nset timezone = 'UTC';\nbegin;\n" + BASE + change + ";\n" + sql + "\nrollback;\n"
    p = subprocess.run(["psql", "-h", FOLDER, "-p", PORT, "-U", USER, "-d", DB, "-X", "-q", "-A", "-t"], input=script, capture_output=True, text=True)
    if p.returncode: raise SystemExit(p.stderr)
    return [x.split("|") for x in p.stdout.strip().splitlines()]


def case(name, change, verdict, day=None, starts=None, more=None, sql=SQL):
    r = run(change, sql); got = {x[0]: x for x in r}
    assert len(r) == 5 and r[0][1] == verdict, (name, r)
    if day: assert got[day][1].startswith(starts), (name, got[day])
    if more: assert more(got), (name, r)
    print("ok   ", name)


SEP = "2025-09-18"
CASES = [
    ("both vendors alike", "", "PASS", SEP, "ok", lambda g: g[SEP][4:6] == ["0.000", "0.000"] and abs(float(g[SEP][6]) - 4.762) < .01 and g[SEP][18:20] == ["15:28", "15:29"] and g["S1v SENSEX"][2].startswith("4 of 4")),
    ("one leg missing at the older vendor: the line is missed", f"delete from {H} where {LEG} and {SX}", "FAIL", SEP, "MISS", lambda g: g[SEP][4] == "5.000" and g[SEP][5] == "0.000" and g[SEP][14] == "1" and g["2025-06-17"][1] == "ok"),
    ("one leg missing at Fyers: the line is missed", f"delete from {F} where {LEG} and underlying = 'SENSEX'", "FAIL", SEP, "MISS", lambda g: float(g[SEP][4]) > 5 and g[SEP][12] == "1"),
    ("one leg not traded that day at either: carried on both sides", f"delete from {H} where {LEG} and {SX} and trade_date = date '{SEP}'; delete from {F} where {LEG} and underlying = 'SENSEX' and asof_ts::date = date '{SEP}'", "PASS", SEP, "ok", lambda g: g[SEP][16:18] == ["1", "1"]),
    ("the put side is judged too", f"update {H} set oi = oi * 1.01 where option_type = 'PE' and trade_date = date '2026-03-12' and {SX}", "FAIL", "2026-03-12", "MISS", lambda g: g["2026-03-12"][4] == "0.000"),
    ("0.59 % holds", f"update {H} set oi = round(oi * 1.0059) where trade_date = date '{SEP}' and {SX}", "PASS", SEP, "ok", None),
    ("0.61 % does not", f"update {H} set oi = round(oi * 1.0061) where trade_date = date '{SEP}' and {SX}", "FAIL", SEP, "MISS", None),
    ("the older vendor stops at 15:20: not judged, no verdict", f"update {H} set bar_ts = bar_ts - interval '8 minutes' where trade_date = date '{SEP}' and extract(hour from bar_ts) = 15 and extract(minute from bar_ts) = 28", "NO VERDICT", SEP, "NOT JUDGED", lambda g: g["S1v SENSEX"][2].startswith("3 of 4")),
    ("Fyers stops at 15:20: not judged, no verdict", f"update {F} set bar_ts = bar_ts - interval '9 minutes' where asof_ts::date = date '{SEP}'", "NO VERDICT", SEP, "NOT JUDGED", None),
    ("a day is missing at one vendor", f"delete from {F} where asof_ts::date = date '2025-12-18'", "NO VERDICT", "2025-12-18", "NOT JUDGED", lambda g: "Fyers has no bar" in g["2025-12-18"][2]),
    ("no movement since the day before: the control does not miss", f"update {H} h set oi = 10000 where trade_date between date '2025-06-16' and date '2025-06-17' and {SX} and expiry_date = date '2025-06-24'; update {F} set oi = 10000 where asof_ts::date between date '2025-06-16' and date '2025-06-17' and underlying = 'SENSEX'", "NO VERDICT", "2025-06-17", "ok, control does not miss", None),
    ("the session before is missing: no control, no verdict", f"delete from {H} where trade_date = date '2025-06-16'", "NO VERDICT", "2025-06-17", "ok, control does not miss", lambda g: g["2025-06-17"][2] == "no session before"),
]
BROKEN = [("full join fyers f using", "join fyers f using", 1), ("time '15:30') at time zone 'UTC'", "time '15:35') at time zone 'UTC'", 0),
          ("ce <= 0.6 and pe <= 0.6", "ce <= 0.6", 4), ("o_last >= 925 and f_last >= 925", "true", 7), ("where s <= before", "where true", 0), ("and h.expiry_date = ses.x", "", 0), ("b.underlying = 'SENSEX' and ", "", 0),
          ("when not misses then 'NO VERDICT'", "", 10), ("order by day, strike, option_type, s desc),\nfyers", "order by day, strike, option_type, s),\nfyers", 0)]
admin("create database " + DB)
import atexit; atexit.register(admin, "drop database " + DB)
for c in CASES: case(*c)
for old, new, i in BROKEN:
    assert SQL.count(old) == 1, (SQL.count(old), old)
    try: case(*CASES[i], sql=SQL.replace(old, new))
    except AssertionError: print("ok    broken copy fails:", CASES[i][0], "|", old[:50]); continue
    raise SystemExit("A BROKEN COPY PASSED: %s" % old)
print("ALL %d CASES AND %d BROKEN COPIES OK" % (len(CASES), len(BROKEN)))
