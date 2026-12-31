"""Test of docs/research/data/DATA1_S1_compare.sql and DATA1_S1f_compare.sql on a made-up chain. Needs a scratch PostgreSQL on this machine, never the real database: it takes
no address, only a local socket and its port, and makes a database of its own there, data1_s1_scratch, which it drops at the end.
Run: python tests/test_data1_s1.py SOCKET_FOLDER PORT USER
The good rows: both sources alike, open interest that moves every session, walls and max pain that move too. Each case changes one thing; each broken copy must fail its case."""
import io, pathlib, sys
from datetime import date, datetime, timedelta, timezone
import psycopg2

D = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data"
SQL = {n: (D / ("DATA1_%s_compare.sql" % n)).read_text(encoding="utf-8") for n in ("S1", "S1f")}
FOLDER, PORT, USER = sys.argv[1:4]; assert FOLDER.startswith("/"), "a local socket folder is needed"
DB = "data1_s1_scratch"
IST = timezone(timedelta(hours=5, minutes=30))
DAYS = ["2026-10-07", "2026-10-08", "2026-10-09", "2026-10-14", "2026-10-15", "2026-10-16", "2026-10-19", "2026-10-22", "2026-10-23", "2026-10-28", "2026-10-29", "2026-10-30", "2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05", "2026-11-06", "2026-11-09", "2026-11-11", "2026-11-12", "2026-11-13"]
EXPS = ["2026-10-08", "2026-10-15", "2026-10-22", "2026-10-29", "2026-11-05", "2026-11-12", "2026-11-19", "2026-11-26"]
STRIKES = [79000 + 100 * i for i in range(21)]
MARKS = list(range(560, 911, 5)) + [930, 940]
at = lambda day, m, s=0: datetime.fromisoformat(day).replace(tzinfo=IST) + timedelta(minutes=m, seconds=s)


def oi(n, m, k, o):
    """Session number n: the side grows 5 % a session and a little by the minute; the peak moves one strike a session, the put's five strikes below the call's."""
    peak, mid = 79900 + 100 * (n % 7) if o == "CE" else 79400 + 100 * (n % 7), 79600 + 300 * (n % 3)
    return int((1000 + (6000 if k == peak else 0) + (3000 if (k >= mid if o == "CE" else k <= mid) else 0)) * 1.05 ** n) + m - 560


def pain(rows):
    return min((sum(q * max(s - k, 0) if o == "CE" else q * max(k - s, 0) for k, o, q in rows), s) for s in STRIKES)[1]


def build(c):
    c.execute("""create function public.get_parameter_num(text) returns numeric language sql as 'select null::numeric';
      create table public.option_chain_snapshots (ts timestamptz, symbol text, run_id text, expiry_date date, strike numeric, option_type text, oi bigint);
      create table public.gex_cycle_history (symbol text, run_id text, expiry_date date, spot numeric, atm_iv numeric, dte int, put_wall_strike numeric, call_wall_strike numeric, max_pain_strike numeric);
      create table public.data1_overlap_bars (underlying text, asof_ts timestamptz, bar_ts timestamptz, expiry_date date, strike numeric, option_type text, oi bigint);""")
    snap, hist, bars = io.StringIO(), io.StringIO(), io.StringIO()
    for n, day in enumerate(DAYS):
        for rk, e in enumerate([x for x in EXPS if x >= day][:2]):
            for m in MARKS:
                ts, run = at(day, m, 20).isoformat(), "%s-%d" % (day, m); rows = [(k, o, oi(n, m, k, o) + 7 * rk) for k in STRIKES for o in ("CE", "PE")]
                for k, o, q in rows:
                    snap.write("%s\tSENSEX\t%s\t%s\t%d\t%s\t%d\n" % (ts, run, e, k, o, q)); snap.write("%s\tNIFTY\t%s\t%s\t%d\t%s\t%d\n" % (ts, run, e, k, o, 5)) if k == 79000 else None
                    if m != 940 or day in ("2026-10-08", "2026-10-15", "2026-10-22", "2026-10-29") and rk == 1 or day >= "2026-10-30":
                        bars.write("SENSEX\t%s\t%s\t%s\t%d\t%s\t%d\n" % (at(day, m).isoformat(), at(day, m - 1).isoformat(), e, k, o, q)); bars.write("NIFTY\t%s\t%s\t%s\t%d\t%s\t%d\n" % (at(day, m).isoformat(), at(day, m - 1).isoformat(), e, k, o, 9)) if k == 79000 else None
                if rk == 0 and m < 930:
                    w = {o: max((q, -k) for k, x, q in rows if x == o and abs(k - 80000) <= 1.5 * 80000 * .12 / 252 ** .5 * max((date.fromisoformat(e) - date.fromisoformat(day)).days, 1) ** .5) for o in ("CE", "PE")}
                    hist.write("SENSEX\t%s\t%s\t80000\t12\t%d\t%d\t%d\t%d\n" % (run, e, (date.fromisoformat(e) - date.fromisoformat(day)).days, -w["PE"][1], -w["CE"][1], pain(rows)))
    for t, f in (("option_chain_snapshots", snap), ("gex_cycle_history", hist), ("data1_overlap_bars", bars)): f.seek(0); c.copy_expert("copy public.%s from stdin" % t, f)
    # Fyers' rows of 21 October: our capture failed that day, and no gate may read them
    c.execute("insert into public.data1_overlap_bars select 'SENSEX', timestamptz '2026-10-21 15:30+05:30', timestamptz '2026-10-21 15:29+05:30', '2026-10-29', strike, option_type, oi from public.data1_overlap_bars where underlying = 'SENSEX' and expiry_date = '2026-10-29' and asof_ts = timestamptz '2026-10-22 15:40+05:30'")
    c.execute("create index on public.data1_overlap_bars (underlying, asof_ts, expiry_date, strike, option_type); create index on public.option_chain_snapshots (ts); create index on public.gex_cycle_history (run_id); analyze")


B, S, H = "public.data1_overlap_bars", "public.option_chain_snapshots", "public.gex_cycle_history"
clock = lambda c, t="asof_ts": "(%s at time zone 'Asia/Kolkata')::time %s" % (t, c)
day = lambda d, t="asof_ts": "(%s at time zone 'Asia/Kolkata')::date in (%s)" % (t, ", ".join("date '%s'" % x for x in d.split()))
SX = "underlying = 'SENSEX'"
ORD = "2026-11-02 2026-11-03 2026-11-04 2026-11-06 2026-11-09 2026-11-11 2026-11-13"
OK = ["ok"] * 4
both = lambda o, x: lambda g: g["ordinary days"][3:7] == o and g["expiry days"][3:7] == x
# gate, name, the change, the verdict, what else must hold
CASES = [
 ("S1", "alike", "", "PASS", lambda g: both(OK, OK)(g) and g["ordinary days"][12] == 630 and g["expiry days"][12] == 244 and g["ordinary days"][20] == 497 and g["expiry days"][20] == 138 and g["ordinary days"][7] and g["2026-11-06"][25] == 100 and g["2026-11-06"][11] is None),
 ("S1", "one close, one side, 0.7 %", f"update {B} set oi = round(oi * 1.007) where {SX} and option_type = 'PE' and asof_ts = timestamptz '2026-11-13 15:40+05:30'", "FAIL", both(["FAIL", "ok", "ok", "ok"], OK)),
 ("S1", "one close, 0.5 %", f"update {B} set oi = round(oi * 1.005) where {SX} and asof_ts = timestamptz '2026-11-13 15:40+05:30'", "PASS", None),
 ("S1", "30 October's close is judged", f"update {B} set oi = round(oi * 1.007) where {SX} and asof_ts = timestamptz '2026-10-30 15:40+05:30'", "FAIL", lambda g: g["ordinary days"][3] == "FAIL"),
 ("S1", "the change on a tenth of the marks", f"update {B} set oi = round(oi * 1.02) where {SX} and {day('2026-11-03')} and {clock('between time ' + chr(39) + '10:00' + chr(39) + ' and time ' + chr(39) + '15:10' + chr(39))}", "FAIL", lambda g: g["ordinary days"][4] == "FAIL" and g["ordinary days"][11] == 80 and g["expiry days"][4] == "ok"),
 ("S1", "before 10:00 the change is shown only", f"update {B} set oi = round(oi * 1.02) where {SX} and {day('2026-11-03')} and {clock('< time ' + chr(39) + '10:00' + chr(39))}", "PASS", lambda g: g["ordinary days"][24] < 100),
 ("S1", "the change of 6 and 13 November is not judged", f"update {B} set oi = round(oi * 1.02) where {SX} and {day('2026-11-06 2026-11-13')} and {clock('<= time ' + chr(39) + '15:10' + chr(39))}", "PASS", lambda g: g["ordinary days"][25] == 0),
 ("S1", "the walls on 3 of 100 runs", f"update {B} set oi = 90000 where {SX} and option_type = 'CE' and strike = 80200 and {day('2026-11-04')} and {clock('between time ' + chr(39) + '09:20' + chr(39) + ' and time ' + chr(39) + '10:50' + chr(39))}", "FAIL", lambda g: g["ordinary days"][5] == "FAIL" and g["ordinary days"][14] < 98),
 ("S1", "max pain far away on one run", f"update {B} set oi = oi * 90 where {SX} and option_type = 'PE' and strike >= 80500 and asof_ts = timestamptz '2026-11-04 09:30+05:30'", "FAIL", lambda g: g["ordinary days"][6] == "FAIL" and g["ordinary days"][16] > 95 and g["ordinary days"][17] > 1),
 ("S1", "the Board's stored wall is another", f"update {H} set put_wall_strike = 79000 where run_id = '2026-11-05-600'", "FAIL", lambda g: g["expiry days"][7] is False and g["expiry days"][3:7] == OK),
 ("S1", "the Board's stored max pain is another", f"update {H} set max_pain_strike = 79000 where run_id = '2026-11-05-600'", "FAIL", lambda g: g["expiry days"][7] is False),
 ("S1", "no window on an eighth of the runs", f"update {H} set atm_iv = null where run_id like '2026-11-03%'", "NO VERDICT", lambda g: g["ordinary days"][5] == "INCONCLUSIVE" and g["ordinary days"][21] == 71),
 ("S1", "a day of our own chain is missing", f"delete from {S} where {day('2026-11-04', 'ts')}", "NO VERDICT", lambda g: g["ordinary days"][3].startswith("NOT JUDGED") and g["ordinary days"][4] == "INCONCLUSIVE"),
 ("S1", "our 15:40 run of one day is missing", f"delete from {S} where ts = timestamptz '2026-11-04 15:40:20+05:30'", "NO VERDICT", lambda g: g["ordinary days"][3] == "NOT JUDGED 2026-11-04" and g["expiry days"][4] == "INCONCLUSIVE"),
 ("S1", "Fyers' bars of one day end at 15:34", f"update {B} set bar_ts = bar_ts - interval '6 minutes' where asof_ts = timestamptz '2026-11-04 15:40+05:30'", "NO VERDICT", lambda g: g["ordinary days"][3] == "NOT JUDGED 2026-11-04" and g["expiry days"][4] == "INCONCLUSIVE"),
 ("S1", "a run 70 seconds after its mark is no run", f"update {S} set ts = ts + interval '50 seconds' where {day('2026-11-03', 'ts')} and {clock('< time ' + chr(39) + '15:15' + chr(39), 'ts')}", "NO VERDICT", lambda g: g["ordinary days"][20] == 426 and g["ordinary days"][5] == "INCONCLUSIVE"),
 ("S1", "nothing moves on the expiry days", f"update {S} set oi = 1000 + (strike = 80100)::int * 5000 where {day('2026-11-04 2026-11-05 2026-11-11 2026-11-12', 'ts')} and symbol = 'SENSEX'; update {B} set oi = 1000 + (strike = 80100)::int * 5000 where {day('2026-11-04 2026-11-05 2026-11-11 2026-11-12')} and {SX}; update {H} set put_wall_strike = 80100, call_wall_strike = 80100, max_pain_strike = 80100 where left(run_id, 10) in ('2026-11-04', '2026-11-05', '2026-11-11', '2026-11-12')", "NO VERDICT", lambda g: g["expiry days"][3:7] == ["NO CONTROL"] * 4),
 ("S1", "a leg without a bar keeps its earlier reading", f"delete from {B} where {SX} and strike = 79000 and option_type = 'CE' and {day('2026-11-03')}", "PASS", lambda g: 0 < g["2026-11-03"][8] < .6),
 ("S1", "a strike that we do not store", f"insert into {B} select 'SENSEX', asof_ts, bar_ts, expiry_date, 90000, 'CE', 99999 from {B} where {SX} and strike = 79000 and option_type = 'CE' and expiry_date = '2026-11-12'", "PASS", lambda g: g["2026-11-09"][28] == "1 legs, 99999"),
 ("S1f", "alike", "", "PASS", lambda g: g["_"] == ["2026-11-05", "2026-11-12", "GATE S1f", "2026-10-08", "2026-10-15", "2026-10-22", "2026-10-29"] and g["GATE S1f"][8] == 756 and g["GATE S1f"][2].startswith("6 of 6") and "October was likely to pass" in g["GATE S1f"][2] and g["2026-10-22"][2].endswith("control 2026-10-19") and g["2026-10-22"][6] > 0.6),
 ("S1f", "one close, one side, 0.7 %", f"update {B} set oi = round(oi * 1.007) where {SX} and option_type = 'CE' and expiry_date = '2026-10-22' and asof_ts = timestamptz '2026-10-15 15:40+05:30'", "FAIL", lambda g: g["2026-10-15"][1] == "closing MISSED" and g["2026-10-15"][5] == 0),
 ("S1f", "one close, 0.5 %", f"update {B} set oi = round(oi * 1.005) where {SX} and expiry_date = '2026-10-22' and asof_ts = timestamptz '2026-10-15 15:40+05:30'", "PASS", None),
 ("S1f", "the change on one first session", f"update {B} set oi = round(oi * 1.02) where {SX} and {day('2026-11-06')} and expiry_date = '2026-11-12' and {clock('between time ' + chr(39) + '10:00' + chr(39) + ' and time ' + chr(39) + '15:10' + chr(39))}", "FAIL", lambda g: g["2026-11-05"][7] == 0 and g["2026-11-05"][1] == "closing ok" and "change MISSED" in g["GATE S1f"][2]),
 ("S1f", "one session without our 15:40 run", f"delete from {S} where ts = timestamptz '2026-10-08 15:40:20+05:30'", "PASS", lambda g: g["2026-10-08"][1].startswith("NOT JUDGED") and g["GATE S1f"][8] == 630 and g["GATE S1f"][2].startswith("5 of 6")),
 ("S1f", "two sessions not judged", f"delete from {S} where ts = timestamptz '2026-10-08 15:40:20+05:30'; update {B} set bar_ts = bar_ts - interval '6 minutes' where asof_ts = timestamptz '2026-10-29 15:40+05:30'", "NO VERDICT", lambda g: "no Fyers bar" in g["2026-10-29"][2] and "five are needed" in g["GATE S1f"][2]),
 ("S1f", "56 of 63 marks on a first session", f"delete from {S} where {day('2026-11-13', 'ts')} and {clock('between time ' + chr(39) + '10:00' + chr(39) + ' and time ' + chr(39) + '10:31' + chr(39), 'ts')}", "PASS", lambda g: g["2026-11-12"][1] == "NOT JUDGED" and "fewer than 57" in g["2026-11-12"][2] and g["2026-11-12"][12] == 56),
 ("S1f", "no movement since the session before", f"update {S} set oi = 5000 where symbol = 'SENSEX' and expiry_date = '2026-11-19'; update {B} set oi = 5000 where {SX} and expiry_date = '2026-11-19'", "NO VERDICT", lambda g: "control does not miss" in g["2026-11-12"][1]),
 ("S1f", "a leg without a bar on the closing day", f"delete from {B} where {SX} and strike = 79000 and option_type = 'CE' and expiry_date = '2026-10-29' and {day('2026-10-22')}", "PASS", lambda g: g["2026-10-22"][13] == 1 and 0.05 < g["2026-10-22"][4] < .6)]
CASE = {(g, n): x for g, n, *x in CASES}
BROKEN = [("S1", "q.judged\n", "true\n", "Fyers' bars of one day end at 15:34"), ("S1", "when 'FAIL' in (closing, oi_change, walls, max_pain) or not formula then 'FAIL'", "when 'FAIL' in (closing, oi_change, walls, max_pain) then 'FAIL'", "the Board's stored wall is another"),
 ("S1", "when coalesce(c_close, 0) <= 0.6 then 'NO CONTROL'", "", "nothing moves on the expiry days"), ("S1", "when coalesce(c_walls, 100) >= 98 then 'NO CONTROL'", "", "nothing moves on the expiry days"), ("S1", "when coalesce(c_chg, 100) >= 95 then 'NO CONTROL'", "", "nothing moves on the expiry days"),
 ("S1", "when coalesce(c_mp, 100) >= 95 and coalesce(c_far, 0) <= 1 then 'NO CONTROL'", "", "nothing moves on the expiry days"), ("S1", "and mp_far <= 1", "", "max pain far away on one run"), ("S1", "< interval '60 seconds'", "< interval '90 seconds'", "a run 70 seconds after its mark is no run"),
 ("S1", "coalesce(b_oi, p_oi, 0) as bar_oi", "coalesce(b_oi, 0) as bar_oi", "a leg without a bar keeps its earlier reading"), ("S1", "between time '15:35' and time '15:40', false) as has_bar", "is not null, false) as has_bar", "Fyers' bars of one day end at 15:34"),
 ("S1", "x.ok::int) filter (where not x.new_front and x.clock >= time '10:00') as chg_ok", "x.ok::int) filter (where x.clock >= time '10:00') as chg_ok", "the change of 6 and 13 November is not judged"), ("S1", "when g.xd then 2 else 8 end", "when g.xd then 2 else 7 end", "alike"), ("S1", "mp.a = h_mp", "true", "the Board's stored max pain is another"),
 ("S1f", "<> date '2026-10-21'", "is not null", "a leg without a bar on the closing day"), ("S1f", "l.s <= c.before", "l.s <= day", "alike"), ("S1f", "when n < 5 then 'NO VERDICT'", "when n < 1 then 'NO VERDICT'", "two sessions not judged"), ("S1f", "marks >= 57", "marks >= 1", "56 of 63 marks on a first session"),
 ("S1f", "ce <= 0.6 and pe <= 0.6", "pe <= 0.6", "one close, one side, 0.7 %"), ("S1f", "when not misses or x_chg >= 95 then 'NO VERDICT'", "", "no movement since the session before"), ("S1f", "case part when 'C' then p_oi else u_oi end", "null", "a leg without a bar on the closing day"),
 ("S1f", "has_run and has_bar and marks", "has_run and marks", "two sessions not judged"), ("S1f", "when holds and chg_ok >= 95 then 'PASS'", "when holds then 'PASS'", "the change on one first session")]


def main():
    a = psycopg2.connect(host=FOLDER, port=PORT, user=USER, dbname="postgres"); a.autocommit = True; z = a.cursor(); z.execute("drop database if exists " + DB); z.execute("create database " + DB)
    con = psycopg2.connect(host=FOLDER, port=PORT, user=USER, dbname=DB); c = con.cursor(); bad = 0
    def ask(gate, change, sql):
        c.execute("savepoint x")
        if change: c.execute(change)
        c.execute(sql); r = c.fetchall(); c.execute("rollback to savepoint x")
        n = 1 if gate == "S1" else 0
        g = {(str(x[1]) if n and x[1] else x[0]): [float(v) if type(v).__name__ == "Decimal" else v for v in x] for x in r}; g["_"] = [x[0] for x in r]; return g, r
    def good(gate, name, sql):
        change, verdict, more = CASE[(gate, name)]; g, r = ask(gate, change, sql); head = g["GATE " + gate]
        return head[2 if gate == "S1" else 1] == verdict and (more is None or bool(more(g))), r
    build(c)
    for gate, name, *_ in CASES:
        ok, r = good(gate, name, SQL[gate]); bad += not ok; print("ok   " if ok else "FAIL ", gate, name, flush=True)
        if not ok: print("\n".join(str([str(v) for v in x]) for x in r[:9]))
    n = 0
    for gate, old, new, name in BROKEN:
        assert SQL[gate].count(old) == 1, (gate, SQL[gate].count(old), old); n += 1
        try: ok = good(gate, name, SQL[gate].replace(old, new))[0]
        except (TypeError, psycopg2.Error): con.rollback(); raise
        bad += ok; print("ok    broken copy fails:" if not ok else "FAIL  A BROKEN COPY PASSED:", gate, name, "|", old[:60].strip(), flush=True)
    con.rollback(); con.close(); z.execute("drop database " + DB)
    print("ALL %d CASES AND %d BROKEN COPIES OK" % (len(CASES), n) if not bad else "FAILED: %d" % bad); return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
