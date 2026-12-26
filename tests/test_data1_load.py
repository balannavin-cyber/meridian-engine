"""Tests for docs/research/data/data1_load.py: the checks made before and around the load. No database. Run: python tests/test_data1_load.py
Each cell is also run against a broken copy, and must fail there. The load itself was tested on a scratch PostgreSQL 16 (26 Dec 2026)."""
import contextlib, gzip, hashlib, importlib.util, io, os, pathlib, shutil, sys, tempfile

D = pathlib.Path(__file__).resolve().parents[1] / "docs/research/data"


COLS = "underlying,asof_ts,expiry_date,strike,option_type,bar_ts,close,oi,source,trade_ts"


def plant(t, skip=0, rows=5):
    (t / "data1_cut2_out").mkdir(); man = []
    for p in ("A", "B1", "B2", "B3", "B4", "C"):
        for n in ("NIFTY", "SENSEX"):
            f = t / "data1_cut2_out" / ("%s_%s.csv.gz" % (p, n)); f.write_bytes(gzip.compress((COLS + "\n" + "x\n" * rows).encode()))
            man.append("%s  %s  rows 5" % (hashlib.sha256(f.read_bytes()).hexdigest(), f.name))
    (t / "data1_cut2_out" / "MANIFEST.txt").write_text("\n".join(man[skip:]) + "\n")


class Conn:
    """Answers the counts it is told to; adds nothing."""
    def __init__(s, stage, table, pgcode=None): s.stage, s.table, s.rowcount, s.pgcode, s.pieces = stage, table, 0, pgcode, []
    def cursor(s): return s
    def commit(s): pass
    def execute(s, q):
        if "insert" in q and s.pgcode:
            e = RuntimeError("canceled"); e.pgcode = s.pgcode; raise e
        s.last = (s.pieces[-1] if s.stage is None else s.stage) if "from stage" in q else s.table
    def copy_expert(s, q, f): s.pieces.append(len(f.read().split()))
    def fetchone(s): return (s.last,)


def stops(fn, word):
    try:
        with contextlib.redirect_stdout(io.StringIO()): fn()
    except SystemExit as e: assert word in str(e), e; return
    assert False, "did not stop"

def changed_file(L, t):
    plant(t); (t / "data1_cut2_out" / "B2_SENSEX.csv.gz").write_bytes(b"x"); stops(L.files, "not the file the cut wrote")
def missing_file(L, t):
    plant(t, skip=1); stops(L.files, "expected 12")
def tables(L, t):
    plant(t); x = L.files()
    assert [a[1] for a in x].count("data1_next_expiry_fill") == 2 and x[0][1] == "data1_overlap_bars"
def short_copy(L, t):
    plant(t); stops(lambda: L.load(Conn(4, 0), L.files()), "4 of 5 rows reached")
def short_file(L, t):
    plant(t, rows=4); stops(lambda: L.load(Conn(None, 0), L.files()), "manifest says 5")
def in_pieces(L, t):
    plant(t); L.PIECE = 2; c = Conn(None, 60)
    with contextlib.redirect_stdout(io.StringIO()): L.load(c, L.files())
    assert c.pieces == [2, 2, 1] * 12, c.pieces[:6]
def time_limit(L, t):
    plant(t); stops(lambda: L.load(Conn(None, 0, "57014"), L.files()), "Do not raise it")
def short_table(L, t):
    plant(t)
    with contextlib.redirect_stdout(io.StringIO()):
        assert L.load(Conn(5, 49), L.files()) is False
def other_role(L, t):
    def never(*_): raise AssertionError("asked for a password")
    L.getpass.getpass = never
    sys.modules.setdefault("psycopg2", type(sys)("psycopg2"))
    plant(t); sys.argv = ["x", "--host", "h", "--user", "postgres.x"]; stops(L.main, "only as data1_w")


CELLS = [(changed_file, "!= h:", "== 0:"), (missing_file, "if len(out) != 12:", "if False:"), (tables, 'TABLE[name.split("_")[0]]', '"data1_overlap_bars"'),
         (short_copy, "if here != len(part):", "if False:"), (short_file, "if got != n:", "if False:"), (in_pieces, "islice(f, PIECE)", "islice(f, 10**9)"),
         (time_limit, '== "57014"', '== "0"'), (short_table, "ok &= have == want", "ok &= True"),
         (other_role, 'if not a.user.startswith("data1_w"):\n', 'if False:\n')]


def main():
    text, here, bad = (D / "data1_load.py").read_text(encoding="utf-8"), os.getcwd(), 0
    for cell, old, new in CELLS:
        res = []; assert text.count(old) == 1, cell.__name__
        for src in (text, text.replace(old, new)):
            with tempfile.TemporaryDirectory() as t:
                t = pathlib.Path(t); (t / "L.py").write_text(src, encoding="utf-8"); shutil.copy(D / "data1_cut.py", t)
                sp = importlib.util.spec_from_file_location("L", t / "L.py"); L = importlib.util.module_from_spec(sp); sp.loader.exec_module(L)
                os.chdir(t)
                try: cell(L, t); res.append(True)
                except Exception: res.append(False)
                finally: os.chdir(here)
        good = res == [True, False]; bad += not good
        print("%-13s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-LOAD", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    sys.exit(1 if main() else 0)
