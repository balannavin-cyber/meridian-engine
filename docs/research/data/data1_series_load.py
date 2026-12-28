#!/usr/bin/env python3
"""MR-DATA step 5: loads one accepted month into data1_series_5m, and check A3 (proposal section 4; the engine, 28 Dec 2026: from the Local PC, the file through git).

Run on the Local PC from C:\\GammaEnginePython, ONLY on the engine's word for the load:
  python -u docs/research/data/data1_series_load.py FILE.csv.gz --sha256 S --rows N --host H --user data1_w...

ONE transaction. Everything below holds, or nothing is written:
  before   the file's sha256 and its number of rows are those given; its header names every column of the table but loaded_at, in order; one build, one code sha256
  loading  the rows go into a temporary table with the real table's own types, and from there into the real table, whose rules refuse a bad row
  A3       the table holds what the file holds: for this build and these days the same number of rows, no row in one that is not in the other, every column
           compared; and the sum of every number column, printed for both
Rows already there are never changed: if the table holds ANY row of this index and these days, of whatever build, the load stops (engine, 28 Dec 2026). Weekdays 08:30 to 15:45 IST it refuses to start.
The password is typed at a hidden prompt and kept nowhere. The role's 120-second limit stays.
"""
import argparse
import csv
import getpass
import gzip
import hashlib
import io
import sys
from datetime import datetime, timedelta, timezone

TABLE = "public.data1_series_5m"
NUMBER = ("smallint", "integer", "bigint", "numeric", "real", "double precision")


def check_hours(now=None):
    t = now or datetime.now(timezone(timedelta(hours=5, minutes=30)))
    if t.weekday() < 5 and "08:30" <= t.strftime("%H:%M") < "15:45":
        raise SystemExit("STOPPED: %s is inside market hours" % t.strftime("%a %d %b %H:%M"))


def read_file(path, sha, rows):
    with open(path, "rb") as f:
        raw = f.read()
    if hashlib.sha256(raw).hexdigest() != sha.lower():
        raise SystemExit("STOPPED: the file's sha256 is %s, not the one given" % hashlib.sha256(raw).hexdigest())
    text = gzip.decompress(raw).decode()
    got = list(csv.reader(io.StringIO(text)))
    head, body = got[0], got[1:]
    if len(body) != rows:
        raise SystemExit("STOPPED: the file holds %d rows, not %d" % (len(body), rows))
    for c in ("build_id", "code_sha256", "symbol"):
        if len({r[head.index(c)] for r in body}) != 1:
            raise SystemExit("STOPPED: more than one %s in the file" % c)
    days = [r[head.index("trade_date")] for r in body]
    return text, head, body[0][head.index("build_id")], body[0][head.index("symbol")], min(days), max(days)


def load(conn, path, sha, rows, out=print):
    text, head, build, sym, a, b = read_file(path, sha, rows)
    c = conn.cursor()
    try:
        c.execute("select a.attname, format_type(a.atttypid, null) from pg_attribute a where a.attrelid = %s::regclass and a.attnum > 0 and not a.attisdropped order by a.attnum", (TABLE,))
        cols = [(n, t) for n, t in c.fetchall() if n != "loaded_at"]
        if [n for n, _ in cols] != head:
            raise SystemExit("STOPPED: the file's columns are not the table's")
        names, mine = ", ".join(head), "build_id = %s and symbol = %s and trade_date between %s and %s"
        c.execute("select count(*), string_agg(distinct build_id, ', ') from %s where symbol = %%s and trade_date between %%s and %%s" % TABLE, (sym, a, b))
        there, whose = c.fetchone()
        if there:
            raise SystemExit("STOPPED: the table already holds %d rows of %s, %s to %s (build %s). Nothing was changed" % (there, sym, a, b, whose))
        c.execute("create temp table stage on commit drop as select %s from %s where false" % (names, TABLE))
        c.copy_expert("copy stage (%s) from stdin with (format csv, header true, null '')" % names, io.StringIO(text))
        c.execute("insert into %s (%s) select %s from stage" % (TABLE, names, names))
        added = c.rowcount
        c.execute("select (select count(*) from stage), (select count(*) from {t} where {m}), (select count(*) from (select {n} from stage except all select {n} from {t} where {m}) x), "
                  "(select count(*) from (select {n} from {t} where {m} except all select {n} from stage) y)".format(t=TABLE, n=names, m=mine), (build, sym, a, b) * 3)
        in_file, in_table, only_file, only_table = c.fetchone()
        nums = [n for n, t in cols if t in NUMBER]
        sums = "select " + ", ".join("sum(%s)::numeric" % n for n in nums) + " from "
        c.execute(sums + "stage")
        x = c.fetchone()
        c.execute(sums + "%s where %s" % (TABLE, mine), (build, sym, a, b))
        y = c.fetchone()
        out("%s  build %s  %s to %s" % (sym, build, a, b))
        for n, p, q in zip(nums, x, y):
            # a sum of floating numbers depends in its last digits on the order of the rows; the row-by-row comparison above is the exact one
            same = p == q or (p is not None and q is not None and abs(p - q) <= abs(p) / 10 ** 5)
            out("  sum %-22s file %-28s table %-28s %s" % (n, p, q, "ok" if same else "DIFFERENT"))
            only_file += not same
        good = added == in_file == in_table == rows and not only_file and not only_table
        out("A3  rows: file %d, added %d, table %d.  Only in the file %d, only in the table %d   %s" % (in_file, added, in_table, only_file, only_table, "ok" if good else "FAIL"))
        if not good:
            raise SystemExit("LOAD NOT DONE: A3 failed, nothing was written")
        conn.commit()
    except BaseException:
        conn.rollback()
        raise
    out("LOAD COMPLETE")
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--sha256", required=True)
    ap.add_argument("--rows", required=True, type=int)
    ap.add_argument("--host", required=True)
    ap.add_argument("--user", required=True)
    a = ap.parse_args()
    if not a.user.startswith("data1_w"):
        raise SystemExit("STOPPED: this loader runs only as data1_w")
    check_hours()
    read_file(a.file, a.sha256, a.rows)
    import psycopg2
    conn = psycopg2.connect(host=a.host, port=5432, dbname="postgres", user=a.user, sslmode="require", password=getpass.getpass("Password for data1_w (hidden): "))
    load(conn, a.file, a.sha256, a.rows)
    conn.close()


if __name__ == "__main__":
    main()
