"""Test of docs/research/data/DATA1_S1_ties.sql on the made-up chain of tests/test_data1_s1.py. Scratch PostgreSQL on this machine only. Run: python tests/test_data1_s1_ties.py SOCKET_FOLDER PORT USER"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); sys.dont_write_bytecode = True
import psycopg2
import test_data1_s1 as T

SQL = (T.D / "DATA1_S1_ties.sql").read_text(encoding="utf-8"); S1 = T.SQL["S1"]; DB = "data1_ties_scratch"
head = S1[S1.index("with par as ("):S1.index("), cum as (")]; assert SQL.count(head) == 1, "the query is not S1's up to the walls"


def tie(day, side, marks):
    """On these marks the stored runner-up holds 99 % of the leader, and the bars have the two the other way round."""
    n = T.DAYS.index(day); base = 79900 if side == "CE" else 79400; k1 = base + 100 * (n % 7); k2 = k1 + (100 if side == "CE" else -100); out = ""
    for m in marks:
        ts, mk = T.at(day, m, 20).isoformat(), T.at(day, m).isoformat(); e = next(x for x in T.EXPS if x >= day)
        for t, col, a, b in ((T.S, "ts = '%s' and symbol = 'SENSEX'" % ts, 30000, 29700), (T.B, "asof_ts = '%s' and underlying = 'SENSEX'" % mk, 29700, 30000)):
            for k, q in ((k1, a), (k2, b)): out += "update %s set oi = %d where %s and expiry_date = '%s' and option_type = '%s' and strike = %d;" % (t, q, col, e, side, k)
    return out


def main():
    a = psycopg2.connect(host=T.FOLDER, port=T.PORT, user=T.USER, dbname="postgres"); a.autocommit = True; z = a.cursor(); z.execute("drop database if exists " + DB); z.execute("create database " + DB)
    con = psycopg2.connect(host=T.FOLDER, port=T.PORT, user=T.USER, dbname=DB); c = con.cursor(); T.build(c)
    def ask(change="", sql=SQL):
        c.execute("savepoint x")
        if change: c.execute(change)
        c.execute(sql); r = [[float(v) if type(v).__name__ == "Decimal" else v for v in x] for x in c.fetchall()]; c.execute("rollback to savepoint x"); return r
    r = ask(); assert r == [["ordinary days", 497, 0, 0, 0, 0, 0, 100.0, 100.0, None], ["expiry days", 138, 0, 0, 0, 0, 0, 100.0, 100.0, None], ["all", 635, 0, 0, 0, 0, 0, 100.0, 100.0, None]], r; print("ok    no tie: nothing by the rule")
    change = tie("2026-11-04", "CE", [600, 605, 610]) + tie("2026-11-04", "PE", [610, 615]) + tie("2026-11-05", "PE", [600]); r = ask(change)
    assert r[0][:7] == ["ordinary days", 497, 2, 3, 2, 3, 4] and r[0][7:] == [99.2, 100.0, "2026-11-04"] and r[1][:7] == ["expiry days", 138, 1, 0, 1, 0, 1] and r[1][9] == "2026-11-05" and r[2][:7] == ["all", 635, 3, 3, 3, 3, 5], r; print("ok    six ties on five runs, sides and days apart")
    only = "".join(x + ";" for x in tie("2026-11-04", "CE", [600]).split(";") if T.S in x); r = ask(only); assert r[0][2:8] == [0, 1, 0, 0, 0, 100.0], r; print("ok    a near-tie that the bars do not turn is not 'by the rule'")
    for old, new in (("wl.tp and wl.bp = wl.sp[2]", "wl.tp"), ("filter (where rp or rc) as by_rule_runs", "filter (where rp and rc) as by_rule_runs"), ("filter (where rc) as by_rule_call", "filter (where rp) as by_rule_call")):
        assert SQL.count(old) >= 1; b = ask(change, SQL.replace(old, new)); r2 = ask(change); b0, only_put = ask("".join(x + ";" for x in tie("2026-11-04", "PE", [600]).split(";") if T.S in x), SQL.replace(old, new)), ask("".join(x + ";" for x in tie("2026-11-04", "PE", [600]).split(";") if T.S in x))
        assert b != r2 or b0 != only_put, old; print("ok    broken copy differs:", old)
    con.rollback(); con.close(); z.execute("drop database " + DB); print("ALL OK")


if __name__ == "__main__":
    main()
