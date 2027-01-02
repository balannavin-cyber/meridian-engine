"""Tests for data1_build3.py (the cut for SENSEX) and data1_month3.py. No network, no database. Run: python tests/test_data1_month3.py
Uses the artificial market of test_data1_build.py. Each cell also runs against a broken copy of one script and must fail there.
The engine, 2 Jan 2027: NIFTY's June rebuilt by this code equals the loaded rows. Offline that is n_nifty and n_equal, on the artificial market; on the real rows it is "compare 2025-06" on the box."""
import csv, gzip, hashlib, json, os, pathlib, shutil, sys, warnings
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parents[1]; HERE = ROOT / "docs/research/data"
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]; sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
import test_data1_build as T
from test_data1_month import with_week, stops, own_day
T.NAMES = tuple(n for n in T.NAMES if n not in ("data1_build2", "data1_month", "data1_build3", "data1_month3")) + ("data1_build2", "data1_month", "data1_build3", "data1_month3")
B3, M3 = "data1_build3.py", "data1_month3.py"
CUT = {"net_cr", "net_sign", "dex_net_cr", "dex_gross_cr", "put_wall_stop", "call_wall_stop", "wall_stop_window_pts", "wall_stop_status"}
NEXT = {"call_oi", "put_oi", "call_oi_chg", "put_oi_chg", "carried_oi_pct", "oldest_carry_date", "max_pain", "put_wall", "call_wall", "wall_window_pts"}
GONE = {"NET_SMALL", "DEX_NOT_CHECKED", "WALL_STOP_NOT_CHECKED"}

def pair(m, sym="SENSEX", **kw):       # the same month by the second version and by the third: [(row, row)]
    B = m.data1_build; B.MONTHS = {"2025-06": (sym, T.DAYS[2], T.DAYS[-1])}; mk = T.Market(m, **kw); mk.read = own_day(mk.read, T.DAYS); o = []
    a = m.data1_build2.build(mk.read, "2025-06", lambda t: None); m.data1_build3.use(); b = B.build(mk.read, "2025-06", o.append); assert len(a) == len(b) == 220; return list(zip(a, b)), "\n".join(o)
def mark(x): return x["ts"].hour * 60 + x["ts"].minute + 330
def n_nifty(m):                        # NIFTY goes through untouched
    for a, b in pair(m, "NIFTY")[0]: assert {k: v for k, v in a.items() if k != "code_sha256"} == {k: v for k, v in b.items() if k != "code_sha256"} and b["code_sha256"] == m.data1_build3.code_sha() != a["code_sha256"]
def n_never(m):                        # no net gamma, sign, DEX or wall to the stop; the second version did have them
    p = pair(m)[0]; assert all(any(a[c] is not None for a, _ in p) for c in CUT) and all(b[c] is None for _, b in p for c in CUT) and not any(b["labels"] & GONE for _, b in p) and any(a["labels"] & GONE for a, _ in p)
def n_next(m):                         # no open interest in a next row; all of it in a front row
    for a, b in pair(m)[0]:
        if b["expiry_rank"] == 2: assert all(b[c] is None for c in NEXT) and a["call_oi"] and a["max_pain"] and "NEXT_PRICES_ONLY" in b["labels"] and "WALL_NEAR_TIE" not in b["labels"], b
        else: assert all(a[c] == b[c] for c in NEXT) and "NEXT_PRICES_ONLY" not in b["labels"]
def n_rest(m):                         # every figure that stays is the second version's own, and so is every older label that stays
    new = {"WALL_WINDOW_NOT_PROVEN", "SKEW_PUT_OPENING", "SKEW_WEAK_CONTROL", "NEXT_PRICES_ONLY"}
    for a, b in pair(m)[0]:
        early = b["expiry_rank"] == 1 and mark(b) < 600 and b["trade_date"] != b["expiry_date"]; off = CUT | (NEXT if b["expiry_rank"] == 2 else set()) | ({"skew_put"} if early else set()) | {"code_sha256", "labels"}
        assert all(a[c] == b[c] for c in a if c not in off) and (a["skew_put"] is not None or not early), b
        assert b["labels"] - new == a["labels"] - GONE - ({"WALL_NEAR_TIE"} if b["expiry_rank"] == 2 else set())
def n_labels(m):                       # the put skew is blank exactly where its label stands; the walls' and the next skew's labels; SKEW_NOT_CHECKED stays on the expiry day
    p = [b for _, b in pair(m)[0]]; f = lambda l: {(b["trade_date"], b["expiry_rank"], mark(b)) for b in p if l in b["labels"]}; days = [d.isoformat() for d in T.DAYS[2:]]; o = [d for d in days if d != "2025-06-12"]; K = T.MARKS
    assert f("SKEW_PUT_OPENING") == {(d, 1, k) for d in o for k in K if k < 600} == {(b["trade_date"], 1, mark(b)) for b in p if b["expiry_rank"] == 1 and b["skew_put"] is None and b["skew_call"] is not None}
    assert f("WALL_WINDOW_NOT_PROVEN") == {(d, 1, k) for d in o for k in K} and f("SKEW_WEAK_CONTROL") == f("NEXT_PRICES_ONLY") == {(d, 2, k) for d in days for k in K}
    x = dict.fromkeys(m.data1_build.COLS); x.update(trade_date="2025-06-12", expiry_date="2025-06-12", expiry_rank=1, put_wall=1.0, skew_put=1.0, skew_call=2.0, labels={"OPENING", "SKEW_NOT_CHECKED", "DEX_NOT_CHECKED"}); y = m.data1_build3.cut(x)      # an expiry day's row by hand: the artificial market has no skew there
    assert y["labels"] == {"OPENING", "SKEW_NOT_CHECKED"} and (y["skew_put"], y["skew_call"], y["put_wall"]) == (1.0, 2.0, 1.0) and "DEX_NOT_CHECKED" in x["labels"], y
def n_thin(m):                         # a run that cannot be solved has no wall and no skew: neither label, but the opening's stays
    p = {(b["trade_date"], b["expiry_rank"], mark(b)): b["labels"] for _, b in pair(m, thin={(3, e, t) for e in T.EXPS[:2] for t in range(555, 700)})[0]}
    assert "THIN" in p[("2025-06-10", 1, 660)] and "WALL_WINDOW_NOT_PROVEN" not in p[("2025-06-10", 1, 660)] and "SKEW_PUT_OPENING" in p[("2025-06-10", 1, 590)] and p[("2025-06-10", 2, 660)] >= {"THIN", "NEXT_PRICES_ONLY"} and "SKEW_WEAK_CONTROL" not in p[("2025-06-10", 2, 660)]
def n_spot(m):                         # Fyers' closes on 28 April 2025 alone, and for SENSEX alone
    shutil.copy(HERE / "spot_fyers.csv.gz", m.data1_build.HERE); D, seen = m.data1_build3, []; D.STORED_SPOT = lambda read, sym, day: seen.append((sym, day.isoformat())) or {}
    with gzip.open(HERE / "spot_fyers.csv.gz", "rt") as f: px = {int(r["minute"]): float(r["close"]) for r in csv.DictReader(f) if r["underlying"] == "SENSEX" and r["day"] == "2025-04-28"}
    got = D.spot_day(None, "SENSEX", date(2025, 4, 28)); assert len(got) == len(T.MARKS) and got[660] == (repr(px[659]), 659) and not seen
    D.spot_day(None, "SENSEX", date(2025, 4, 29)); D.spot_day(None, "NIFTY", date(2025, 4, 28)); assert seen == [("SENSEX", "2025-04-29"), ("NIFTY", "2025-04-28")]
def n_source(m):                       # and only that day's rows say so
    D, B = m.data1_build3, m.data1_build; D.NO_SPOT = date(2025, 6, 11); D.fyers_spot = lambda: B.spots_at([(t, T.spot(4, t)) for t in range(550, 911)]); p = [b for _, b in pair(m)[0]]
    assert {b["trade_date"] for b in p if b["spot_source"] == "fyers_index_candles"} == {"2025-06-11"} and {b["spot_source"] for b in p if b["trade_date"] != "2025-06-11"} == {"hist_spot_bars_1m"}

def n_gap(m):                          # a session with a spot and no option bar: the next day's change is blank, and no other day's. Without the spot it was no session, and nothing is blank
    B, D = m.data1_build, m.data1_build3; B.MONTHS = {"2025-06": ("SENSEX", T.DAYS[2], T.DAYS[-1])}; mk = T.Market(m); own = own_day(mk.read, T.DAYS); D.use()
    for traded in (True, False):
        o = []; rows = B.build(lambda q: [] if "trade_date = date '2025-06-10'" in q or "hist_spot" in q and "'2025-06-10 09:1" in q and not traded else own(q), "2025-06", o.append)
        f = lambda d: [x for x in rows if x["trade_date"] == d]; assert not f("2025-06-10") and len(rows) == 4 * 44
        for d in ("2025-06-09", "2025-06-11", "2025-06-12", "2025-06-13"):
            off = traded and d == "2025-06-11"; y = f(d); assert all(("NO_PREV_CLOSE" in x["labels"]) == off == (x["prev_close_ts"] is None) for x in y), (d, traded)
            assert all((x["call_oi_chg"] is None) == (off or mark(x) < 600) and x["call_oi"] and x["max_pain"] for x in y if x["expiry_rank"] == 1), (d, traded)
        assert any("NO CHANGE on 2025-06-11: the option table has nothing of the session of 2025-06-10" in t for t in o) == traded, o

# ------------------------------------------------------------------------- the month
def sx(m, want=(88, 66), **kw):
    m.data1_month3.MONTHS = {"2025-06": ("SENSEX", T.DAYS[2], T.DAYS[-1], T.DAYS[2:], want)}; mk = T.Market(m, **kw); mk.read = with_week(own_day(mk.read, T.DAYS)); return mk
def made(m, mk): [m.data1_month3.build(mk.read, "2025-06", n, lambda t: None) for n in ("a.csv.gz", "b.csv.gz")]
def spoil(f):
    with gzip.open("a.csv.gz", "rt", newline="") as g: rows = list(csv.DictReader(g))
    for x in rows: f(x)
    for n in ("a.csv.gz", "b.csv.gz"):
        with gzip.open(n, "wt", newline="") as g: w = csv.DictWriter(g, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
def run(m, mk=None, change=None):
    mk = mk or sx(m); made(m, mk); change and spoil(change); o = []; return m.data1_month3.check(mk.read, "2025-06", "a.csv.gz", "b.csv.gz", o.append), "\n".join(o)
def m_ok(m):
    ok, o = run(m); assert ok and "ALL HOLD" in o and "A5  blanks and labels of SENSEX: 220 rows, broken: none   ok" in o and "A4  open interest by another road: 10 of 10" in o and sum(l.startswith("B   front") for l in o.split("\n")) == 10 and sum(l.startswith("B   next") for l in o.split("\n")) == 3, o
    assert "C   EXPIRY DAYS, SENSEX: the width of the wall window is not proven" in o and "net gamma" not in o.split("LABELS, rows")[0].split("COVERAGE")[1] and "carried open interest, next" not in o and "carried open interest, front" in o, o
def m_same(m):                         # part B's words are data1_build_check's own, figure for figure, on the same NIFTY rows; also where they miss
    for other in (0.0, 6.0):
        B, C, D = m.data1_build, m.data1_build_check, m.data1_month3; B.MONTHS = {"2025-06": ("NIFTY", T.DAYS[2], T.DAYS[-1])}; mk, fy = T.Market(m), T.Market(m, other=other); B.write(B.build(mk.read, "2025-06", lambda t: None), "n.csv.gz"); rows = C.load("n.csv.gz")
        read = lambda s: (fy if "data1_overlap" in s else mk).read(s); a, b = [], []; C.part_b(read, rows, "NIFTY", a.append, T.DAYS[2:]); D.part_b(read, rows, "NIFTY", b.append, T.DAYS[2:])
        mine = [l for l in b if l.startswith("B   ") or l.startswith("\nB ")]; assert len(mine) == 14 + sum("only one side" in l for l in mine) and all(l in a for l in mine) and any("FAIL" in l for l in mine) == (other > 0), (mine, a)
def m_wall(m): ok, o = run(m, change=lambda x: x["call_wall"] and x["ts"][14:16] == "30" and x.update(call_wall="25400")); assert not ok and any(l.startswith("B   front walls") and l.endswith("FAIL") for l in o.split("\n")) and "THE STEP STOPS" in o, o
def m_lone(m): ok, o = run(m, change=lambda x: x["expiry_rank"] == "2" and x["ts"].startswith("2025-06-11 05:30") and x.update(atm_iv="")); assert not ok and "B   next  only one side has atm_iv on 1 runs, first 2025-06-11 11:00   FAIL" in o, o
def a5(field, value, where): return lambda x: where(x) and x.update({field: value})
def m_a5(m):                           # each thing the cut promises, broken once in the file
    M = m.data1_month3; made(m, sx(m)); keep = open("a.csv.gz", "rb").read(); at = lambda d, r, t: lambda x: (x["trade_date"], x["expiry_rank"], x["ts"][11:16]) == (d, r, t); W = "2025-06-11"
    swap = lambda old, new: lambda x: x.update(labels=x["labels"].replace(old, new)) if at(W, "1", "04:20")(x) else None
    for what, f in (("net gamma, sign, DEX or a wall to the stop 1", a5("net_cr", "5", at(W, "1", "05:30"))), ("open interest in a next row 1", a5("call_oi", "5", at(W, "2", "05:30"))), ("no open interest in a front row 1", a5("put_oi", "", at(W, "1", "05:30"))), ("put skew before 10:00 1", a5("skew_put", "1", at(W, "1", "04:20"))),
                    ("another index 1", a5("symbol", "NIFTY", at(W, "1", "05:30"))), ("spot source 1", a5("spot_source", "fyers_index_candles", at(W, "1", "05:30"))), ("a label of a blank figure 1", swap("OPENING,", "OPENING,NET_SMALL,")), ("SKEW_PUT_OPENING 1", swap(",SKEW_PUT_OPENING", "")), ("WALL_WINDOW_NOT_PROVEN 1", swap("WALL_WINDOW_NOT_PROVEN,", "")),
                    ("SKEW_WEAK_CONTROL 1", lambda x: at(W, "2", "05:30")(x) and x.update(labels="{NEXT_PRICES_ONLY}")), ("NEXT_PRICES_ONLY 1", lambda x: at(W, "2", "05:30")(x) and x.update(labels="{SKEW_WEAK_CONTROL}")), ("SKEW_NOT_CHECKED 1", lambda x: at("2025-06-12", "1", "05:30")(x) and x.update(skew_call="1"))):
        open("a.csv.gz", "wb").write(keep); spoil(f); o = []; assert not M.part_a5(m.data1_build_check.load("a.csv.gz"), o.append) and "broken: %s   FAIL" % what in o[0], (what, o)
def m_few(m): ok, o = run(m, sx(m, (99, 66))); assert not ok and "INCONCLUSIVE" in o and "B ok" in o, o
def m_waits(m): mk = sx(m); stops(lambda: m.data1_month3.build(with_week(None, 4), "2025-06", "x.csv.gz"), "4 of 5 days"); assert not os.path.exists("x.csv.gz")
def m_other(m): stops(lambda: m.data1_month3.take("2025-09"), "not a SENSEX month the engine has accepted")
def m_code(m): p = pathlib.Path("data1_build3.py"); p.write_text(p.read_text() + "\n# x\n"); stops(lambda: m.data1_month3.take("2025-06"), "third version is not the accepted one")
def m_code2(m): p = pathlib.Path("data1_net.py"); p.write_text(p.read_text() + "\n# x\n"); stops(lambda: m.data1_month3.take("2025-06"), "first two versions or the checks are not")
def m_list(m): M = m.data1_month3; s, a, b, w, n = M.MONTHS["2025-06"]; assert list(M.MONTHS) == ["2025-06"] and (s, a, b) == ("SENSEX", date(2025, 6, 1), date(2025, 6, 30)) and w == [date(2025, 6, d) for d in range(16, 21)] and n == (284, 213) and M.take("2025-06") == w
def m_count(m):
    bars = {"2025-06-09": [("2025-06-12", 9, 555, 929), ("2025-06-19", 5, 556, 920)], "2025-06-10": [("2025-06-12", 9, 555, 929)]}; mk = sx(m); o = []
    read = lambda q: [dict(zip(("expiry_date", "bars", "a", "z"), x)) for x in next((v for d, v in bars.items() if "'%s'" % d in q), [])] if "count(*) as bars" in q else mk.read(q)
    assert not m.data1_month3.count(read, "2025-06", o.append) and "2025-06-10 Tue" in o[1] and "ONE EXPIRY ONLY" in o[1] and "2025-06-12: 9 bars, 09:15 to 15:29   2025-06-19: 5 bars, 09:16 to 15:20" in o[0] and "no option bar" in o[2] and "sessions 2, at most" in o[-1] and o[-1].endswith("one expiry only 1"), o
def loaded(m, hurt=None):              # a NIFTY month by the first version stands in for the file in git
    B, M = m.data1_build, m.data1_month3; B.SESSIONS_BACK = 2; B.MONTHS = {"2025-06": ("NIFTY", T.DAYS[2], T.DAYS[-1])}; mk = T.Market(m); mk.read = own_day(mk.read, T.DAYS); B.write(B.build(mk.read, "2025-06", lambda t: None), "old.csv.gz")
    if hurt:
        with gzip.open("old.csv.gz", "rt", newline="") as f: rows = list(csv.reader(f))
        rows[7][B.COLS.index(hurt)] = "9"
        with gzip.open("old.csv.gz", "wt", newline="") as f: csv.writer(f, lineterminator="\n").writerows(rows)
    M.CODE3 = m.data1_build3.code_sha()                      # so that a broken copy is caught by its rows, not by its sha256
    M.M1.LOADED = {"2025-06": ("NIFTY", T.DAYS[2], T.DAYS[-1], hashlib.sha256(open("old.csv.gz", "rb").read()).hexdigest())}; o = []; return M.compare(mk.read, "2025-06", "new.csv.gz", o.append, loaded="old.csv.gz"), o[-1]
def n_equal(m): ok, o = loaded(m); assert ok and "COMPARE NIFTY 2025-06  rows loaded 220, rebuilt 220; columns compared 48, with a difference: none" in o and o.endswith("EQUAL"), o
def n_differs(m): ok, o = loaded(m, "max_pain"); assert not ok and "max_pain 1" in o and o.endswith("DIFFERENT"), o
def n_symbol(m):                       # every question of this code to the database names its index, or a day's bars of one index
    m.data1_month3.CODE3 = m.data1_build3.code_sha(); q = []; mk = sx(m); real = mk.read; mk.read = lambda s: q.append(s) or real(s); made(m, mk); m.data1_month3.check(mk.read, "2025-06", "a.csv.gz", "b.csv.gz", lambda t: None); m.data1_month3.count(lambda s: q.append(s) or [], "2025-06", lambda t: None)
    assert len(q) > 50 and all("'SENSEX'" in s and "NIFTY" not in s for s in q), [s for s in q if "'SENSEX'" not in s][:1]

# ------------------------------------------------------------------------- may a job start
def h_rules(m):
    S = m.data1_month3.may_start; at = lambda day: [h for h in (0, 459, 500, 829, 1200, 1554, 1555, 2359) if S(h, day, [])[0]]; night = [0, 459, 1555, 2359]
    assert at("closed") == [0, 459, 500, 829, 1200, 1554, 1555, 2359] and at("open") == at("unknown") == night and at("special") == [] and S(1200, "closed", ["x.py"]) == (False, "another job is running: x.py")
def h_jobs(m):
    ps = "\n".join(("1 900000 /sbin/init", "7 900000 /usr/bin/python3 /usr/bin/networkd-dispatcher --run", "8 900000 /usr/bin/python3 /usr/share/unattended-upgrades/unattended-upgrade-shutdown", "9 90000 python3 kite_callback.py --port 1", "20 5 python3 -B docs/research/data/data1_s7.py", "21 30 python3 ingest_live.py",
                    "22 61 python3 compute_breadth.py --key HIDDEN", "23 3 python3 scripts/rebuild_breadth_from_kite.py", "24 2 pg_dump --table x", "25 4000 bash docs/research/data/data1_sensex_run.sh 2025-06", "26 1 python3 -B docs/research/data/data1_month3.py hours", "27 90 psql"))
    assert m.data1_month3.heavy(ps, {26}) == ["data1_s7.py", "compute_breadth.py", "rebuild_breadth_from_kite.py", "pg_dump", "psql"]
def h_gate(m):                         # the real gate module's answers, from a stand-in of the production checkout
    M = m.data1_month3; e = pathlib.Path("engine"); (e / "core").mkdir(parents=True); M.ENGINE = str(e.resolve()); g = e / "core/trading_calendar_gate.py"; j = e / "trading_calendar.json"; j.write_text(json.dumps({"holidays": [], "special_sessions": [{"date": "2026-11-08"}]}))
    g.write_text("import sys\ndef is_trading_day(d):\n    if d == '2027-01-04': print('[gate] no Supabase creds; failing open (allow run)', file=sys.stderr)\n    if d == '2027-01-05': raise SystemExit(1)\n    return d not in ('2027-01-02', '2026-11-08')\n")
    assert [M.gate(d) for d in ("2027-01-02", "2027-01-01", "2026-11-08", "2027-01-04", "2027-01-05")] == ["closed", "open", "special", "unknown", "unknown"]; j.unlink(); assert M.gate("2027-01-02") == "unknown"
T.CELLS = [(n_gap, B3, "if lost.get(x[\"trade_date\"]) else x for x in rows]", "if False else x for x in rows]"), (n_nifty, B3, 'rows = [cut(x) if x["symbol"] == "SENSEX" else x for x in rows]', "rows = [cut(x) for x in rows]"), (n_equal, B3, 'if x["symbol"] == "SENSEX" else x for x in rows]', "for x in rows]"), (n_differs, M3, "and not any(bad.values()) ", ""), (n_symbol, B3, "return fyers_spot() if", 'sym = "NIFTY"; return fyers_spot() if'),
           (n_never, B3, '"dex_net_cr", "dex_gross_cr", "put_wall_stop"', '"dex_net_cr", "put_wall_stop"'), (n_next, B3, 'NOT_NEXT = ("call_oi", ', "NOT_NEXT = ("), (n_rest, B3, 'y = dict(x, labels=set(x["labels"]) - GONE)', 'y = dict(x, labels=set(x["labels"]) - GONE, spot=1)'), (n_labels, B3, 'elif y["trade_date"] != y["expiry_date"]:', "else:"),
           (n_thin, B3, 'if y["put_wall"] is not None or y["call_wall"] is not None:', "if True:"), (n_spot, B3, 'sym == "SENSEX" and day == NO_SPOT', "day >= NO_SPOT"), (n_source, B3, 'x["trade_date"] == NO_SPOT.isoformat()', 'x["trade_date"] >= NO_SPOT.isoformat()'),
           (m_ok, M3, 'fy = {k: dict(B3.cut(f), judged=f["judged"])', 'fy = {k: dict(f, judged=f["judged"])'), (m_same, M3, "100 * abs(y[0] / y[1] - 1))\n        for c, name", "101 * abs(y[0] / y[1] - 1))\n        for c, name"), (m_wall, M3, '"walls": lambda x: (share(x) >= 98', '"walls": lambda x: (share(x) >= 8'), (m_lone, M3, 'g["lone " + c].append(k)', "pass"),
           (m_a5, M3, '("SKEW_NOT_CHECKED" in r["lab"]) != (last_day and skew)', "False"), (m_few, M3, "b and enough", "b"), (m_waits, M3, 'if int(got["days"]) != len(week):', "if False:"), (m_other, M3, "if month not in MONTHS:", "if False:"), (m_code, M3, "if B3.code_sha() != CODE3:", "if False:"), (m_code2, M3, "B3.SECOND_SHA() != M1.CODE2 or ", ""),
           (m_list, M3, "(284, 213))}", "(284, 284))}"), (m_count, M3, "thin += len(got) < 2", "thin += len(got) < 1"),
           (h_rules, M3, 'if day == "special":', "if False:"), (h_jobs, M3, "int(x[1]) > 60", "int(x[1]) > 600"), (h_gate, M3, ' and "failing open" not in p.stderr', "")]
if __name__ == "__main__":
    bad = T.main(); print("DATA1-MONTH3", "FAIL" if bad else "PASS (%d/%d)" % (len(T.CELLS), len(T.CELLS))); sys.exit(1 if bad else 0)
