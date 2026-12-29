"""Tests for data1_month.py. No network, no database. Run: python tests/test_data1_month.py
Uses the artificial market of test_data1_build.py. Each cell also runs against a broken copy and must fail there."""
import os, pathlib, sys, tempfile, warnings
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import test_data1_build as T
T.NAMES = T.NAMES + ("data1_build2", "data1_month")
M, B2 = "data1_month.py", "data1_build2.py"

def with_week(read, days=5, legs=0):          # answers the question whether the Fyers week is loaded
    return lambda q: [{"days": days, "legs": legs}] if "as legs" in q else read(q)
def june(m, want=(88, 66)): m.data1_month.MONTHS = {"2025-06": ("NIFTY", T.DAYS[2], T.DAYS[-1], T.DAYS[2:], want)}; mk = T.Market(m); mk.read = with_week(mk.read); return mk
def stops(f, words):
    try: f()
    except SystemExit as e: assert words in str(e), str(e); return
    raise AssertionError("not stopped")
def t_same(m):          # the month handed over gives the builder's own file, byte for byte
    mk = june(m); a = m.data1_month.build(mk.read, "2025-06", "x.csv.gz", lambda t: None); b = T.built(m)[3]; assert a == b
def t_check(m):         # check B runs on the days of the list, not on June's own week
    mk = june(m); [m.data1_month.build(mk.read, "2025-06", n, lambda t: None) for n in ("a.csv.gz", "b.csv.gz")]; o = []
    assert m.data1_month.check(mk.read, "2025-06", "a.csv.gz", "b.csv.gz", o.append) and "FYERS' BARS, 2025-06-09 to 2025-06-13" in "\n".join(o) and o[0] == "CHECK B SHOULD JUDGE: front 88, next 66" and o[-1].endswith("enough"), o
def t_other(m): stops(lambda: m.data1_month.build(lambda s: [], "2025-06", "x.csv.gz"), "not a month the engine has accepted")
def t_code(m): p = pathlib.Path("data1_net.py"); p.write_text(p.read_text() + "\n# x\n"); stops(lambda: m.data1_month.take("2025-09"), "not those of June 2025")
def t_checks(m): p = pathlib.Path("data1_build_check.py"); p.write_text(p.read_text() + "\n# x\n"); stops(lambda: m.data1_month.take("2025-09"), "not those of June 2025")
def t_week(m): m.data1_month.MONTHS = {"2025-09": ("NIFTY", date(2025, 9, 1), date(2025, 9, 30), [date(2025, 8, 18), date(2025, 8, 19)], (1, 1))}; stops(lambda: m.data1_month.take("2025-09"), "does not lie in the month")
def t_few(m):           # all lines hold, but too few runs were judged: not a pass
    mk = june(m, (99, 66)); [m.data1_month.build(mk.read, "2025-06", n, lambda t: None) for n in ("a.csv.gz", "b.csv.gz")]; o = []
    assert not m.data1_month.check(mk.read, "2025-06", "a.csv.gz", "b.csv.gz", o.append) and "INCONCLUSIVE" in o[-1] and "ALL HOLD" in o[-2], o
def t_waits(m):         # no build while a day of the Fyers week, or a lost contract of December, is not loaded
    b = m.data1_month.build; stops(lambda: b(with_week(None, 4), "2025-07", "x.csv.gz"), "4 of 5 days"); stops(lambda: b(with_week(None, 5, 3), "2025-12", "x.csv.gz"), "3 of 4"); assert not os.path.exists("x.csv.gz")
def t_code2(m): p = pathlib.Path("data1_build2.py"); p.write_text(p.read_text() + "\n# x\n"); stops(lambda: m.data1_month.take("2025-09"), "second version is not the accepted one")
# ---- the second version. The artificial month: sessions 5, 6 (before it), 9 to 13 June
def own_day(read, days):     # the stand-in finds any date in a query; a day it does not hold must stay empty, though its expiry range names another day
    import re
    return lambda q: read(q) if (re.search(r"'(\d{4}-\d\d-\d\d) 09:1", q) or [0, ""])[1] in {d.isoformat() for d in days} or "hist_gamma" in q else []
def two(m, days=T.DAYS, special=(), first=T.DAYS[2]):
    m.data1_build.MONTHS = {"2025-06": ("NIFTY", first, days[-1])}; mk = T.Market(m, days=days); mk.read = own_day(mk.read, days); a, b = [], []; one = m.data1_build.build(mk.read, "2025-06", a.append) if special != "no" else None
    m.data1_build2.SPECIAL = special if special != "no" else (); m.data1_build2.use(); return mk, one, m.data1_build.build(mk.read, "2025-06", b.append), "\n".join(b)
def bare(rows): return [{k: v for k, v in r.items() if k not in ("labels", "code_sha256")} for r in rows]
def v_same(m):          # no figure differs from the first version's; the only new label is the short carry of a market with few sessions
    _, one, new, _ = two(m); assert bare(one) == bare(new) and len(new) == 220 and all(y["labels"] - x["labels"] == {"SHORT_CARRY"} and not x["labels"] - y["labels"] for x, y in zip(one, new)) and {r["code_sha256"] for r in new} == {m.data1_month.CODE2}
def v_carry(m):         # the label goes when ten sessions lie before the day, and stays with nine
    m.data1_build.SESSIONS_BACK = 4; _, _, new, _ = two(m); got = {r["trade_date"]: "SHORT_CARRY" in r["labels"] for r in new}; assert got == {"2025-06-09": True, "2025-06-10": True, "2025-06-11": False, "2025-06-12": False, "2025-06-13": False}, got
def v_sunday(m):        # Sunday 8 June in place of Friday 6 June: the first version loses it, the second builds it, carries from it and A4 agrees
    d = [date(2025, 6, x) for x in (5, 8, 9, 10, 11, 12, 13)]; mk, one, new, o = two(m, d, first=date(2025, 6, 7)); f = lambda rows, day: next(r for r in rows if r["trade_date"] == day and r["ts"].hour * 60 + r["ts"].minute == 330)
    assert "2025-06-08" not in {r["trade_date"] for r in one} and "2025-06-08 Sun  rows" in o and sum(r["trade_date"] == "2025-06-08" for r in new) == 44
    assert f(new, "2025-06-09")["prev_close_ts"].date() == date(2025, 6, 8) and f(one, "2025-06-09")["prev_close_ts"].date() == date(2025, 6, 5) and f(new, "2025-06-09")["call_oi_chg"] != f(one, "2025-06-09")["call_oi_chg"]
    q = []; B = m.data1_build; B.write(new, "s.csv.gz"); C = m.data1_build_check; assert C.part_a4(mk.read, C.load("s.csv.gz"), "NIFTY", q.append), q
def v_special(m): _, _, new, _ = two(m, special=(date(2025, 6, 11),)); assert {r["trade_date"] for r in new if "SPECIAL_SESSION" in r["labels"]} == {"2025-06-11"} and sum("SPECIAL_SESSION" in r["labels"] for r in new) == 44
def loaded(m, spoil=None):   # a month built by the first version stands in for the file in git
    import gzip, csv, hashlib
    m.data1_build.SESSIONS_BACK = 2; mk = june(m); m.data1_month.MONTHS["2025-06"] = m.data1_month.MONTHS["2025-06"]; m.data1_month.build(mk.read, "2025-06", "old.csv.gz", lambda t: None)
    if spoil:
        with gzip.open("old.csv.gz", "rt", newline="") as f: rows = list(csv.reader(f))
        rows[7][spoil] = "9"
        with gzip.open("old.csv.gz", "wt", newline="") as f: csv.writer(f, lineterminator="\n").writerows(rows)
    M = m.data1_month; M.LOADED = {"2025-06": ("NIFTY", T.DAYS[2], T.DAYS[-1], hashlib.sha256(open("old.csv.gz", "rb").read()).hexdigest())}; M.MONTHS["2025-10"] = ("NIFTY", date(2025, 10, 1), date(2025, 10, 31), [date(2025, 10, 13), date(2025, 10, 14)], (1, 1)); o = []
    return M.compare(mk.read, "2025-06", "new.csv.gz", o.append, loaded="old.csv.gz"), o[-1]
def v_equal(m): ok, o = loaded(m); assert ok and "rows loaded 220, rebuilt 220" in o and "with a difference: none" in o and o.endswith("EQUAL"), o
def v_differs(m): ok, o = loaded(m, m.data1_build.COLS.index("max_pain")); assert not ok and "max_pain 1" in o and o.endswith("DIFFERENT"), o
def t_list(m):          # each month: whole calendar month (March to the 27th), a Fyers week of five weekdays, counts of whole days, nothing from 30 March 2026 on
    L = m.data1_month.MONTHS; assert list(L) == ["2025-09", "2025-05", "2025-08", "2025-11", "2026-01", "2026-03", "2025-12", "2025-07", "2025-10", "2026-02", "2025-04"]
    for k, (sym, a, b, w, n) in L.items():
        end = date(2026, 3, 27) if k == "2026-03" else date(a.year + a.month // 12, a.month % 12 + 1, 1) - T.timedelta(1)
        assert sym == "NIFTY" and a.isoformat() == k + "-01" and b == end and b < date(2026, 3, 30) and [d.weekday() for d in w] == [0, 1, 2, 3, 4] and n in ((284, 284), (284, 213)), k
        assert m.data1_month.take(k) == w and (m.data1_build.build is m.data1_build2.build) == (k in ("2025-10", "2026-02", "2025-04")) and m.data1_build.MONTHS == {k: (sym, a, b)}
T.CELLS = [(t_same, M, "got = B.write(B.build(read, month, out), path)", "got = B.write(B.build(read, month, out)[:-1], path)"), (t_check, M, "functools.partial(real, days=week)", "real"),
           (t_other, M, "if month not in MONTHS:", "if False:"), (t_code, M, "B2.FIRST_SHA() != CODE or ", ""), (t_checks, M, " or checks != CHECKS", ""),
           (t_week, M, "if not all(first <= d <= last for d in week) or len(week) < 2:", "if False:"), (t_few, M, "return ok and enough", "return ok"), (t_waits, M, "!= (len(week), len(legs)):", "== (0, 0):"), (t_code2, M, "if B2.code_sha() != CODE2:", "if False:"),
           (v_same, B2, 'y["labels"] = y["labels"] | more', 'y["labels"] = y["labels"] | more; y["max_pain"] += 50'), (v_carry, B2, "len(carry.sessions) < B.SESSIONS_BACK", "len(carry.sessions) <= B.SESSIONS_BACK"),
           (v_sunday, B2, "        got = read(C.ROAD.format(sym=sym, day=d))", "        got = read(C.ROAD.format(sym=sym, day=d)) if d.weekday() < 5 else []"), (v_special, B2, "if day in SPECIAL else set()", "if day > SPECIAL[0] else set()"),
           (v_equal, M, 'if c != "code_sha256"]', "]"), (v_differs, M, "and not any(bad.values()) ", ""),
           (t_list, M, "if month in SECOND:", "if month in SECOND[1:]:")]
if __name__ == "__main__":
    bad = T.main(); print("DATA1-MONTH", "FAIL" if bad else "PASS (%d/%d)" % (len(T.CELLS), len(T.CELLS))); sys.exit(1 if bad else 0)
