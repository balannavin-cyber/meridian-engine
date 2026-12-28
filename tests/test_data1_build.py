"""Tests for data1_build.py (the builder), data1_build_check.py and data1_wallvol.py. No network, no database. Run: python tests/test_data1_build.py
An artificial market with a known forward, volatility and open interest. Each cell is also run against a broken copy of one script, and must fail there."""
import csv, gzip, importlib, math, os, pathlib, sys, tempfile, warnings
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path.insert(0, str(ROOT)); sys.dont_write_bytecode = True
import numpy as np
warnings.filterwarnings("ignore", category=RuntimeWarning)      # the artificial price at the very stop
NAMES = ("expiry_solver", "data1_solve", "data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g5", "data1_net", "data1_build", "data1_build_check", "data1_wallvol")
DAYS = [date(2025, 6, d) for d in (5, 6, 9, 10, 11, 12, 13)]            # the first two are before the "month"
EXPS = ("2025-06-12", "2025-06-19", "2025-06-26")
K = np.arange(24000, 26001, 50, dtype=float)
IV = {"2025-06-12": .14, "2025-06-19": .13, "2025-06-26": .125}
MARKS = [560, 565, 590, 595, 600, 605, 630, 660, 690, 695, 720, 750, 780, 810, 840, 870, 885, 890, 895, 900, 905, 910]      # enough of the 71 for every rule, and three times as fast
TIMES = sorted({m - 1 for m in range(560, 911, 5)} | {929})

def spot(i, t): return round(25000 + 40 * i + 30 * math.sin((t + 7 * i) / 40), 2)
def oi(e, k, o, i, t):
    top = {"CE": 25300, "PE": 24700}[o] + (50 if e == EXPS[1] else 0)
    return 10000 + int(k) % 700 * 7 + (90000 if k == top else 0) + (60000 if k == top + (50 if o == "CE" else -50) else 0) + 400 * i + 20 * (t - 555)

class Market:
    """bars[(day index, expiry)][(strike, type)] = {start minute: (price, open interest)}. Knobs move one thing each."""
    def __init__(self, m, thin=(), idle=(), nospot=(), late_start=(), newexp=False, basis=12.0, other=0.0, days=DAYS):
        es, self.days, self.bars, self.spots = m.expiry_solver, days, {}, {}
        for i, d in enumerate(days):
            self.spots[i] = {t: spot(i, t) for t in range(550, 911) if (i, t) not in nospot}
            for e in EXPS:
                if e < d.isoformat() or (newexp and e == EXPS[2] and i < 6): continue
                leg = self.bars[(i, e)] = {(k, o): {} for k in K for o in ("CE", "PE")}
                for t in TIMES:
                    y = ((date.fromisoformat(e) - d).days * 1440 + 930 - t - 1) / 525600.0; F = spot(i, t) + basis * y * 52; w = IV[e] * math.sqrt(y) * np.ones(len(K))
                    for o, call in (("CE", True), ("PE", False)):
                        for k, p in zip(K, es.b76(F, K, w, call)):
                            if (e, k, o) in idle and i >= 1 or (i, e, t) in late_start: continue
                            if (i, e, t) in thin and abs(k - spot(i, t)) > 60: continue
                            leg[(k, o)][t] = (max(round(float(p) + other, 6), .05), oi(e, k, o, i, t))
    def read(self, sql):
        i = next((i for i, d in enumerate(self.days) if "'%s 09:1" % d in sql or "date '%s'" % d in sql), None)
        if "hist_gamma" in sql: return [{"px": " ".join("%d|%d" % (m - 1, 5) for m in range(560, 911, 5))}]
        if i is None: return [{"px": None}] if "spot" in sql else []
        if "hist_spot" in sql: return [{"px": " ".join("%d|%r" % x for x in sorted(self.spots[i].items()))}]
        out = []
        for (j, e), legs in self.bars.items():
            if j != i: continue
            for (k, o), b in legs.items():
                if not b: continue
                row, t = {"expiry_date": e, "strike": "%g" % k, "option_type": o}, sorted(b)
                if "data1_overlap_bars" in sql:
                    r = []
                    for a in list(range(560, 911, 5)) + [930]:
                        g = [x for x in t if x < a]
                        if g: r.append("%d|%r|%d|%d" % (a, b[g[-1]][0], b[g[-1]][1], g[-1]))
                    row["readings"] = " ".join(r)
                elif "as q10" in sql:
                    f = lambda c: next((str(b[x][1]) for x in reversed(t) if x < c), None); row.update(q10=f(600), q15=f(900), qend=f(9999))
                elif "as last" in sql:
                    if not sql.split("expiry_date > date '")[1][:10] < e <= sql.split("expiry_date <= date '")[1][:10]: continue
                    row["last"] = "%d|%d" % (t[-1], b[t[-1]][1])
                else:
                    if e > sql.split("and date '")[1][:10]: continue
                    row["readings"] = " ".join("%d|%r|%d" % (x, b[x][0], b[x][1]) for x in t)
                out.append(row)
        return out

def built(m, name="a.csv.gz", back=None, **kw):
    B = m.data1_build; B.MONTHS = {"2025-06": ("NIFTY", DAYS[2], DAYS[-1])}
    if back: B.SESSIONS_BACK = back
    mk, o = Market(m, **kw), []; rows = B.build(mk.read, "2025-06", o.append); sha = B.write(rows, name)
    return mk, {(r["trade_date"], r["expiry_rank"], r["ts"].hour * 60 + r["ts"].minute + 330): r for r in rows}, "\n".join(o), sha
def near(a, b, tol): assert abs(a - b) <= tol, (a, b)
def total(mk, i, e, o, t): return sum(b[(x := max(y for y in b if y < t))][1] for (k, oo), b in mk.bars[(i, e)].items() if oo == o)

def b_known(m):                                            # forward, volatility, open interest, walls, change and gross against the market's own truth
    mk, r, o, _ = built(m); x = r[("2025-06-10", 1, 660)]; t, i = 659, 3; y = (2 * 1440 + 930 - 660) / 525600.0
    near(x["forward"], spot(i, t) + 12 * y * 52, .01); near(x["atm_iv"], 14.0, .02); near(x["skew_put"], 0, .02); near(x["front_less_next"], 1.0, .03)
    assert (x["put_wall"], x["call_wall"], x["expiry_date"], x["minutes_to_stop"]) == (24700.0, 25300.0, EXPS[0], 2 * 1440 + 270), x
    assert x["call_oi"] == total(mk, i, EXPS[0], "CE", 660) and x["call_oi_chg"] == x["call_oi"] - total(mk, i - 1, EXPS[0], "CE", 930), x["call_oi_chg"]
    assert x["labels"] == set() and x["net_sign"] in (1, -1) and len(r) == 5 * 2 * len(MARKS) and "marks without a row 0" in o, (x["labels"], o)
    n = r[("2025-06-10", 2, 660)]; near(n["atm_iv"], 13.0, .02); assert n["put_wall"] == 24750.0 and n["gross_band_cr"] is None and n["pin_strike"] is None and n["dex_net_cr"] is not None and n["net_sign"] is None and n["front_less_next"] is None
def b_mark(m):                                             # nothing that is not over by the mark: bar, trade, spot
    mk, r, o, _ = built(m)
    for (d, k, a), x in r.items(): assert x["chain_bar_ts"] + timedelta(minutes=1) <= x["ts"] and x["spot_bar_ts"] + timedelta(minutes=1) == x["ts"] and x["spot"] == repr(spot([str(q) for q in DAYS].index(d), a - 1)), x
def b_open(m): mk, r, o, _ = built(m); a, b = r[("2025-06-11", 1, 595)], r[("2025-06-11", 1, 600)]; assert "OPENING" in a["labels"] and a["call_oi_chg"] is None and "OPENING" not in b["labels"] and b["call_oi_chg"] is not None
def b_expiry(m):
    mk, r, o, _ = built(m); a, b, c = (r[("2025-06-12", 1, t)] for t in (895, 900, 600))
    assert "LATE_EXPIRY" not in a["labels"] and "LATE_EXPIRY" in b["labels"] and b["wall_stop_status"] == "LATE_EXPIRY" and b["put_wall_stop"] is None and b["minutes_to_stop"] == 30, b
    assert "DEX_NOT_CHECKED" in c["labels"] and ("SKEW_NOT_CHECKED" in c["labels"]) == (c["skew_put"] is not None or c["skew_call"] is not None) and r[("2025-06-12", 2, 600)]["labels"] == set() and r[("2025-06-13", 1, 600)]["expiry_date"] == EXPS[1]
def b_stop(m):                                             # the window to the stop is 1.5 x the straddle / 0.798, and narrower than the full day's
    B = m.data1_build; call, put = {24900.: 9., 25000.: 1., 25100.: 5., 25300.: 50.}, {24700.: 50., 24900.: 7., 25000.: 8., 25100.: 1.}; v = {"blank": None, "forward": 25004.0, "exp. move": 80.0}
    assert B.stop_walls(call, put, 25000.0, v, 300.0, 200) == (25000.0, 24900.0, 120.0, "OK") and B.stop_walls(call, put, 25000.0, v, 100.0, 200)[3] == "MOVE_ABOVE_FULL_DAY" and B.stop_walls(call, put, 25000.0, v, 300.0, 30)[::3] == (None, "LATE_EXPIRY")
    assert B.stop_walls(call, put, 25000.0, dict(v, **{"exp. move": None}), 300.0, 200)[3] == "NO_USABLE_QUOTE" and B.stop_walls(call, put, 25000.0, {"blank": "THIN_FWD"}, 300.0, 200)[3] == "NO_FORWARD" and B.stop_walls(call, {24700.: 5.}, 25000.0, v, 300.0, 200)[3] == "WINDOW_EMPTY"
    assert B.stop_walls(call, put, 25000.0, dict(v, forward=25500.0), 300.0, 200)[3] == "STRIKE_FAR"
def b_pain(m): P = m.data1_build.max_pain; assert P({100.: 5}, {200.: 5}) == 100.0 and P({100.: 1, 300.: 9}, {200.: 4, 300.: 9}) == 300.0 and P({100.: 9}, {200.: 1}) == 100.0
def b_wall(m): L = m.data1_build.largest; assert L({1.: 5, 2.: 5, 3.: 4}, 0, 9) == (1.0, 1.0) and L({1.: 5, 9.: 50}, 0, 5) == (1.0, 0.0) and L({1.: 0}, 0, 5) == (None, 0.0) and L({1.: 100, 2.: 98}, 0, 5)[1] == .98
def b_carry(m):                                            # a leg that stopped trading: counted from the session before, then dropped after the agreed number of sessions
    idle = {(EXPS[0], 25500.0, "CE")}; mk, r, o, _ = built(m, idle=idle, back=3); x, y = r[("2025-06-09", 1, 660)], r[("2025-06-11", 1, 660)]
    assert x["n_legs_no_bar"] == 1 and x["oldest_carry_date"] == date(2025, 6, 5) and x["n_legs"] == 82 and x["call_oi"] == total_c(mk, 2, 660) + oi(EXPS[0], 25500, "CE", 0, 929) and x["carried_oi_pct"] > 0, x
    assert y["n_legs"] == 81 and y["n_legs_no_bar"] == 0 and y["oldest_carry_date"] is None, y
def total_c(mk, i, t): return sum(b[max(y for y in b if y < t)][1] for (k, o), b in mk.bars[(i, EXPS[0])].items() if o == "CE" and b)
def b_later(m):                                            # an expiry far ahead is read for its last value, so that it has a previous close when it becomes "next"
    mk, r, o, _ = built(m, idle={(EXPS[2], 25500.0, "CE")}); x = r[("2025-06-13", 2, 660)]; assert x["n_legs"] == 82 and x["n_legs_no_bar"] == 1 and x["oldest_carry_date"] == date(2025, 6, 5)      # it traded on 5 June only, 21 days ahead
    assert x["expiry_date"] == EXPS[2] and x["prev_close_ts"] is not None and x["put_oi_chg"] == x["put_oi"] - total(mk, 5, EXPS[2], "PE", 930), x["prev_close_ts"]
def b_new(m): mk, r, o, _ = built(m, newexp=True); x = r[("2025-06-13", 2, 660)]; assert "NO_PREV_CLOSE" in x["labels"] and x["put_oi_chg"] is None and x["prev_close_ts"] is None
def b_thin(m):
    mk, r, o, _ = built(m, thin={(3, EXPS[0], t) for t in range(640, 700)}); x = r[("2025-06-10", 1, 695)]; assert x["solve_status"] == "THIN" and "THIN" in x["labels"] and x["max_pain"] and x["call_oi"] and all(x[c] is None for c in ("put_wall", "atm_iv", "net_cr", "dex_net_cr", "forward", "front_less_next")), x
def b_gap(m):
    mk, r, o, _ = built(m, nospot={(3, t) for t in range(650, 662)}, late_start={(4, EXPS[1], 559)}); assert ("2025-06-10", 1, 660) not in r and "NO ROW: 2025-06-10 11:00 2025-06-12: no spot" in o and "NO ROW: 2025-06-11 09:20 2025-06-19: no option bar yet" in o and "marks without a row 3" in o, o
def b_small(m):
    mk, r, o, _ = built(m); n = 0
    for x in r.values():
        if x["net_cr"] is None: continue
        s = abs(x["net_cr"]) < (.05 if x["trade_date"] == x["expiry_date"] else .025) * x["gross_band_cr"]; n += s; assert s == ("NET_SMALL" in x["labels"]) == (x["net_sign"] is None), x
    B = m.data1_build; real = B.S.solve_mark
    def nudge(f):
        def g(*a):
            s = real(*a); return s if s["blank"] else dict(s, net_cr=f * s["gross_band_cr"])
        B.S.solve_mark = g
        try: return B.one_row(DAYS[3], EXPS[0], 1, 660, repr(spot(3, 659)), {k: (b[659][0], b[659][1], 659) for k, b in mk.bars[(3, EXPS[0])].items()}, None, [])
        finally: B.S.solve_mark = real
    assert nudge(.024)["net_sign"] is None and nudge(.026)["net_sign"] == 1 and nudge(-.026)["net_sign"] == -1 and "NET_SMALL" in nudge(-.024)["labels"]
def b_month(m):
    try: m.data1_build.build(lambda s: [], "2025-07", lambda t: None)
    except SystemExit as e: assert "not a month the engine has accepted" in str(e); return
    raise AssertionError("another month was built")
def b_reserve(m):
    m.data1_build.MONTHS = {"2026-04": ("NIFTY", date(2026, 4, 1), date(2026, 4, 30))}
    try: m.data1_build.build(lambda s: [], "2026-04", lambda t: None)
    except SystemExit as e: assert "outside the older year" in str(e); return
    raise AssertionError("the reserve was built")
def b_same(m):
    a, b = built(m, "a.csv.gz")[3], built(m, "b.csv.gz")[3]; assert a == b and open("a.csv.gz", "rb").read() == open("b.csv.gz", "rb").read()
    with gzip.open("a.csv.gz", "rt") as f: h = f.readline().strip().split(",")
    assert h == m.data1_build.COLS and "loaded_at" not in h
def b_sha(m): a = m.data1_build.code_sha(); p = pathlib.Path(m.data1_build.HERE) / "data1_net.py"; p.write_text(p.read_text() + "\n# x\n"); assert m.data1_build.code_sha() != a

# ------------------------------------------------------------------------- the checks
def check(m, fyers=None, spoil=None, second=None, road=None):
    mk, r, o, _ = built(m); C = m.data1_build_check; built(m, "b.csv.gz")
    if spoil:
        with gzip.open("a.csv.gz", "rt", newline="") as f: rows = list(csv.DictReader(f))
        for x in rows: spoil(x)
        for n in ("a.csv.gz", "b.csv.gz"):
            with gzip.open(n, "wt", newline="") as f: w = csv.DictWriter(f, m.data1_build.COLS, lineterminator="\n"); w.writeheader(); w.writerows(rows)
    if second: open("b.csv.gz", "ab").write(b"x")
    fy = fyers or mk
    read = lambda s: (fy if "data1_overlap" in s else mk).read(s) if not (road and "as q10" in s) else [dict(x, q10=str(int(x["q10"]) + 1)) if x["strike"] == "25000" else x for x in mk.read(s)]
    C.FYERS[:] = DAYS[2:]; q = []; real = C.part_b; C.part_b.__defaults__ = (DAYS[2:],); return C.main(read, "2025-06", "a.csv.gz", "b.csv.gz", q.append), "\n".join(q)
def c_ok(m): ok, o = check(m); assert ok and "ALL HOLD" in o and "A4  open interest by another road: 20 of 20" in o and "EVERY THIN BLANK: 0" in o and sum(l.endswith("ok") for l in o.split("\n")) == 22 and "walls to the stop      front  runs" in o, o
def c_two(m): ok, o = check(m, second=True); assert not ok and "DIFFERENT" in o and "THE STEP STOPS" in o, o
def c_road(m): ok, o = check(m, road=True); assert not ok and "A4  open interest by another road: 10 of 20" in o, o
def c_vol(m): ok, o = check(m, fyers=Market(m, other=6.0)); assert not ok and any(l.startswith("B   front ATM IV") and l.endswith("FAIL") for l in o.split("\n")), o
def c_wall(m):
    def s(x):
        if x["call_wall"] and x["ts"][14:16] == "30": x["call_wall"] = "25400"
    ok, o = check(m, spoil=s); assert not ok and any(l.startswith("B   front walls") and l.endswith("FAIL") for l in o.split("\n")), o
def c_lone(m):
    def s(x):
        if x["ts"].startswith("2025-06-11 05:30"): x["exp_move_pts"] = ""; x["skew_put"] = ""
    ok, o = check(m, spoil=s); assert not ok and "only one side has skew_put on 1 runs" in o, o
def c_thin(m):
    def s(x):
        if x["ts"].startswith("2025-06-11 05:30") and x["expiry_rank"] == "2": x["solve_status"] = "THIN_ATM"; x["labels"] = "{THIN_ATM}"
    ok, o = check(m, spoil=s); assert "EVERY THIN BLANK: 1" in o and "2025-06-11  expiry 2025-06-19  THIN_ATM  11:00" in o, o
def c_cover(m):
    def s(x):
        if x["ts"][:10] in ("2025-06-10",) and x["ts"][11:13] in ("04", "05"): x["atm_iv"] = ""
    ok, o = check(m, spoil=s); l = [l for l in o.split("\n") if l.startswith("C   ATM IV                 front")][0]; assert "runs   104 of   110" in l and "days  4 of  5   NOT USABLE, thin" in l, l

# ------------------------------------------------------------------------- gate W1
def walls(m, iv=14.0, far=0, same=False):
    """The stored side: the same open interest, and a window from the volatility given. far: a huge call leg just outside the right window."""
    N, W = m.data1_net, m.data1_wallvol; days = [date(2025, 6, d) for d in (9, 10, 11, 12)]; mk = Market(m)
    for (i, e), legs in mk.bars.items():
        for (k, o), b in legs.items():
            for t in b:
                if far and e == EXPS[0] and o == "CE" and k == far: b[t] = (b[t][0], 900000)
                if not same and (k, o) == (25100.0 + 50 * i, "PE" if i % 2 else "CE"): b[t] = (b[t][0], 200000)
    def read(sql):
        if "data1_overlap" in sql: return mk.read(sql)
        i = next(i for i, d in enumerate(DAYS) if "%s 09:15" % d in sql); out = []
        z = (DAYS[i].toordinal() - 719163) * 86400 - 19800
        for t in range(560, 911, 5):
            for e in EXPS:
                if (i, e) not in mk.bars: continue
                if "gex_cycle" in sql: out.append({"run_id": "r%d" % t, "expiry_date": e, "spot": repr(spot(i, t - 1)), "atm_iv": str(iv), "dte": (date.fromisoformat(e) - DAYS[i]).days}); continue
                if e not in sql: continue
                out.append({"at_s": z + t * 60 + 5, "run_id": "r%d" % t, "expiry_date": e, "spot": repr(spot(i, t - 1)), "legs": " ".join("%g|%s|%d|%.2f" % (k, o, b[t - 1][1], 13.0) for (k, o), b in mk.bars[(i, e)].items() if t - 1 in b)})
        return out
    o = []; return W.main(read, days, o.append, DAYS[1]), "\n".join(o)
def w_ok(m): r, o = walls(m); assert set(r.values()) == {"PASS"} and len(r) == 3 and o.count("misses 0") == 3, o
def w_window(m):                                           # the stored window is much wider and holds a larger call: ours misses it, and the stored window would cure it
    r, o = walls(m, iv=60.0, far=25900.0); assert r["front, ordinary days"] == "FAIL" and "of which right with the stored window: 66" in o and r["next"] == "PASS", o
def w_control(m): r, o = walls(m, same=True); assert "NO VERDICT" in r.values(), o
def w_tie(m): W = m.data1_wallvol; assert W.two({1.: 100, 2.: 98}, 1, 5) == (1.0, 2.0) and W.two({1.: 100, 2.: 97}, 1, 5) == (1.0, None) and W.two({1.: 5, 2.: 5}, 1, 5) == (1.0, 2.0) and W.two({9.: 5}, 1, 5) == (None, None)

B, C, W = "data1_build.py", "data1_build_check.py", "data1_wallvol.py"
CELLS = [(b_known, B, "F = s[\"forward\"]\n    x.update(forward=F, atm_iv=v[\"ATM IV\"]", "F = s[\"forward\"]\n    x.update(forward=F, atm_iv=1.01 * v[\"ATM IV\"]"), (b_mark, B, "if m - 5 <= t <= m - 1]", "if m - 5 <= t <= m]"), (b_open, B, "if mark < 600:", "if mark <= 600:"),
         (b_expiry, B, "if late_day and left <= 30:", "if late_day and left < 30:"), (b_stop, B, "w, step = BAND * move,", "w, step = move,"), (b_pain, B, "np.maximum(x - K, 0)) + np.sum(p", "np.maximum(x - K, 0)) - np.sum(p"),
         (b_wall, B, "sorted((-q, k) for k, q in oi.items()", "sorted((-q, -k) for k, q in oi.items()"), (b_carry, B, "if v[1] in keep and", "if"), (b_later, B, "last[(r[\"expiry_date\"], float(r[\"strike\"]), r[\"option_type\"])] = (int(float(q)), int(m))", "pass"),
         (b_new, B, "if prev is None:\n        lab.add(\"NO_PREV_CLOSE\")", "if prev is None:\n        pass"), (b_thin, B, 'x["solve_status"] = s["blank"] or "OK"', 'x["solve_status"] = "OK"'), (b_gap, B, "if not now or m not in spots:", "if not now:"),
         (b_small, B, "(0.05 if late_day else 0.025)", "(0.05 if late_day else 0.03)"), (b_month, B, "if month not in MONTHS:", "if False:"), (b_reserve, B, "if end >= date(2026, 3, 30):", "if False:"), (b_same, B, "mtime=0", "mtime=__import__('time').time_ns() // 1000 % 4000000000"),
         (b_sha, B, '"data1_g5.py", "data1_net.py")', '"data1_g5.py")'),
         (c_ok, C, "if m <= 910}", "if m <= 700}"), (c_two, C, "same = f.read() == g.read()", "same = True"), (c_road, C, "if (tot[\"CE\"], tot[\"PE\"]) != (c, p):", "if False:"), (c_vol, C, "median(x) <= 2 and inside(x, 5) >= 95", "True"),
         (c_wall, C, "(share(x) >= 98, \"same", "(share(x) >= 8, \"same"), (c_lone, C, 'g["lone " + c].append(k)', "pass"), (c_thin, C, 'if r["solve_status"] != "OK"]', 'if r["solve_status"] == "THIN"]'), (c_cover, C, "sum(sum(x) >= 0.9 * len(x)", "sum(sum(x) >= 0.1 * len(x)"),
         (w_ok, W, "[d.isoformat() for d in days], defaultdict(list)", "[d.isoformat() for d in days][:1], defaultdict(list)"), (w_window, W, "win = board.get((r[\"run_id\"], e))", "win = board.get((r[\"run_id\"], e)) and (s, 14.0, (B.date.fromisoformat(e) - day).days)"),
         (w_control, W, '"NO VERDICT" if not misses else ', ""), (w_tie, W, "x[1][0] <= B.WALL_TIE * x[0][0]", "x[1][0] < B.WALL_TIE * x[0][0]")]

class M: pass
def load(d):
    m = M(); sys.path.insert(0, d)
    for n in NAMES: sys.modules.pop(n, None)
    for n in NAMES: setattr(m, n, importlib.import_module(n))
    m.data1_build.MARKS = MARKS; return m

def main():
    here, bad = os.getcwd(), 0
    only = set(sys.argv[1:])
    for cell, name, old, new in CELLS:
        if only and cell.__name__ not in only: continue
        res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="bld") as t:
                d = pathlib.Path(t) / "docs/research/data"; d.mkdir(parents=True); (pathlib.Path(t) / "merdian_compute").mkdir(); (pathlib.Path(t) / "merdian_compute/gamma_v2.py").write_bytes((ROOT / "merdian_compute/gamma_v2.py").read_bytes())
                for n in NAMES:
                    s = (HERE / (n + ".py")).read_text(encoding="utf-8")
                    if n + ".py" == name: assert s.count(old) == 1, (cell.__name__, "mutation target", s.count(old)); s = s.replace(old, new) if broken else s
                    (d / (n + ".py")).write_text(s, encoding="utf-8")
                os.chdir(d); keep = list(sys.path)
                try: cell(load(str(d))); res.append(True)
                except (AssertionError, SystemExit, KeyError, IndexError, ValueError, TypeError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, type(e).__name__, str(e)[-1500:])
                finally: os.chdir(here); sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-12s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"), flush=True)
    print("DATA1-BUILD", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
