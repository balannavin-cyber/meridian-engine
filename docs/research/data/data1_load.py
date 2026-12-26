#!/usr/bin/env python3
"""MR-DATA DATA1: loads data1_cut2_out\\ into the two R6 tables, as role data1_w.

Run on the Local PC FROM C:\\fyers_test, after the engine has accepted the R6 tables and the operator has applied them.
Not between 08:30 and 15:45 IST on trading days. The password is typed at a hidden prompt and never stored.
Each file goes in pieces of 100,000 rows through a temporary table (COPY is refused on a table with row security), then
INSERT ... ON CONFLICT DO NOTHING. The role's 120-second limit stays: if one piece hits it, the loader stops and says so.
Safe to run again: rows already there are left as they are. At the end each table's count must equal the files' count.
"""
import argparse
import getpass
import gzip
import hashlib
import io
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from data1_cut import COLS, OUT, TABLE  # noqa: E402

PIECE = 100_000
STAGE = ("create temp table if not exists stage (underlying text, asof_ts timestamptz, expiry_date date, strike numeric, option_type text, "
         "bar_ts timestamptz, close numeric, oi bigint, source text, trade_ts timestamptz)")


def files():
    """[(path, table, rows)] from the cut's manifest, each file checked against its sha256."""
    out = []
    with open(os.path.join(OUT, "MANIFEST.txt"), encoding="utf-8") as f:
        for line in f:
            h, name, _, n = line.split()
            path = os.path.join(OUT, name)
            with open(path, "rb") as g:
                if hashlib.sha256(g.read()).hexdigest() != h:
                    raise SystemExit("STOPPED: %s is not the file the cut wrote" % name)
            out.append((path, TABLE[name.split("_")[0]], int(n)))
    if len(out) != 12:
        raise SystemExit("STOPPED: expected 12 files, the manifest has %d" % len(out))
    return out


def load(conn, todo, scope=""):
    """scope: a where-clause for the closing count, when the table already holds other rows (gate G2c)."""
    c, cols = conn.cursor(), ",".join(COLS)
    c.execute(STAGE)
    for path, table, n in todo:
        got = added = 0
        with gzip.open(path, "rt", newline="") as f:
            if next(f).strip() != cols:
                raise SystemExit("STOPPED: %s does not have the expected columns" % path)
            while True:
                part = list(itertools.islice(f, PIECE))
                if not part:
                    break
                try:
                    c.execute("truncate stage")
                    c.copy_expert("copy stage (%s) from stdin csv" % cols, io.StringIO("".join(part)))
                    c.execute("select count(*) from stage")
                    here = c.fetchone()[0]
                    if here != len(part):
                        raise SystemExit("STOPPED: %d of %d rows reached the server from %s" % (here, len(part), path))
                    c.execute("insert into public.%s (%s) select %s from stage on conflict do nothing" % (table, cols, cols))
                    added += c.rowcount
                    conn.commit()
                except Exception as e:
                    if getattr(e, "pgcode", None) == "57014":
                        raise SystemExit("STOPPED: the 120-second limit was hit in %s after %d rows. Do not raise it; report this." % (path, got))
                    raise
                got += here
        if got != n:
            raise SystemExit("STOPPED: %s holds %d rows, its manifest says %d" % (path, got, n))
        print("%-28s %-24s rows %8d  added %8d" % (os.path.basename(path), table, n, added), flush=True)
    ok = True
    for t in sorted(set(x[1] for x in todo)):
        want = sum(x[2] for x in todo if x[1] == t)
        c.execute("select count(*) from public.%s%s" % (t, scope))
        have = c.fetchone()[0]
        ok &= have == want
        print("%-24s in the table %d  in the files %d  %s" % (t, have, want, "OK" if have == want else "DIFFERENT"))
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", required=True)
    ap.add_argument("--user", required=True)
    ap.add_argument("--port", type=int, default=5432)
    ap.add_argument("--db", default="postgres")
    ap.add_argument("--sslmode", default="require")
    a = ap.parse_args()
    if not a.user.startswith("data1_w"):
        raise SystemExit("STOPPED: this loader runs only as data1_w")
    todo = files()
    import psycopg2
    conn = psycopg2.connect(host=a.host, port=a.port, dbname=a.db, user=a.user, sslmode=a.sslmode,
                            password=getpass.getpass("Password for data1_w (hidden): "))
    ok = load(conn, todo)
    conn.close()
    print("LOAD", "COMPLETE" if ok else "NOT COMPLETE")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
