"""Tests for data1_solve.py, data1_g3_own.py and data1_g1b.py (docs/research/data). No network, no database.
Run: python tests/test_data1_own_solve.py
An artificial market with a known answer. Each cell is also run against a broken copy of one script, and must fail there."""
import contextlib, hashlib, importlib, io, math, os, pathlib, shutil, sys, tempfile
from datetime import date, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path.insert(0, str(ROOT))
import numpy as np
from merdian_compute import gamma_v2 as V
NAMES = ("expiry_solver", "data1_solve", "data1_g3_formula", "data1_g3_own", "data1_g1b", "data1_g3_sign", "data1_g3_forward", "data1_g1b_legs")
sys.dont_write_bytecode = True


def smile(K, F, w0): return w0 * (1 + 0.4 * np.abs(np.log(np.asarray(K, float) / F)) / 0.05 * 0.1)

def market(ES, spot=25080.0, w0=0.012, step=100, wide=1500, shift=0):
    """{(strike, type): [price, open interest, 0]}, and the true gamma per leg, on forward = spot + 20."""
    F = spot + 20.0; K = np.arange(25000 - wide, 25000 + wide + 1, step, dtype=float); w = smile(K, F, w0); legs, g = {}, {}
    for o, call in (("CE", True), ("PE", False)):
        for k, p, x in zip(K, ES.b76(F, K, w, call), ES.leg_gamma(spot, F, K, w)):
            legs[(k, o)] = [float(p), (5000 if call else 3000) + int(abs(k - 25200 - shift) < 1) * 9000 + int(k) // 100 * (3 if o == "CE" else 1), None]; g[(k, o)] = float(x)
    return legs, g

def legs(ES, mark=700, age=2, **kw):
    return {k: (p, q, mark - age) for k, (p, q, _) in market(ES, **kw)[0].items()}

def truth(ES, spot="25080.0", **kw):
    l, g = market(ES, spot=float(spot), **kw)
    return V.summarise_v2_run(V.build_v2_strike_rows([{"strike": str(k), "option_type": o, "oi": v[1], "gamma": g[(k, o)], "spot": spot} for (k, o), v in l.items()], spot))

def near(a, b, tol): assert abs(a / b - 1) < tol, (a, b)

# --- the solve -------------------------------------------------------------------------------------------------------------
def s_known(m):
    r = m.data1_solve.solve_mark("25080.0", legs(m.expiry_solver), 700); t = truth(m.expiry_solver)
    assert r["blank"] is None and r["pin"] == 25200.0 and not r["filled_high"], r
    near(r["forward"], 25100.0, 1e-9); near(r["gross_band_cr"], t["gross_band_cr"], 2e-3); near(r["net_cr"], t["net_cr"], 2e-3)

def s_stale(m):                                            # a wrong price 16 minutes old must not touch the answer; its open interest stays
    l = legs(m.expiry_solver); good = m.data1_solve.solve_mark("25080.0", l, 700)
    for o in ("CE", "PE"): l[(25400.0, o)] = (900.0, l[(25400.0, o)][1], 684)
    r = m.data1_solve.solve_mark("25080.0", l, 700); near(r["gross_band_cr"], good["gross_band_cr"], 5e-3); assert r["n_filled"] == good["n_filled"] + 1, r["n_filled"]
    l[(25400.0, "CE")] = l[(25400.0, "PE")] = (900.0, 0, 684); assert m.data1_solve.solve_mark("25080.0", l, 700)["gross_band_cr"] < 0.99 * good["gross_band_cr"]

def s_forward(m):                                          # fresh, but 6 to 15 minutes old: good for a volatility, not for the forward
    r = m.data1_solve.solve_mark("25080.0", legs(m.expiry_solver, age=6), 700); assert r == {"blank": "THIN_FWD"}, r

def s_forward_two(m):
    l = {k: (v if abs(k[0] - 25000) < 1 or abs(k[0] / 25080 - 1) > .004 else (v[0], v[1], 690)) for k, v in legs(m.expiry_solver).items()}
    assert m.data1_solve.solve_mark("25080.0", l, 700) == {"blank": "THIN_FWD"}

def s_thin(m):
    l = {k: (v if k[0] in (25000, 25100, 24900, 25200) or abs(k[0] - 25100) > 600 else (v[0], v[1], 600)) for k, v in legs(m.expiry_solver).items()}
    assert m.data1_solve.solve_mark("25080.0", l, 700) == {"blank": "THIN"}, m.data1_solve.solve_mark("25080.0", l, 700)

def s_thin_atm(m):                                         # call and put fresh at every strike, but no price above the forward can be solved
    l = {k: ((v[0] if k[0] <= 25100 else max(0.0, (25100 - k[0]) * (1 if k[1] == "CE" else -1)) + 0.05, v[1], v[2])) for k, v in legs(m.expiry_solver, step=50).items() if k[0] != 25100}
    assert m.data1_solve.solve_mark("25080.0", l, 700) == {"blank": "THIN_ATM"}, m.data1_solve.solve_mark("25080.0", l, 700)

def s_one_leg(m):                                          # one fresh leg carries its strike: not a filled strike
    l = legs(m.expiry_solver); n0 = m.data1_solve.solve_mark("25080.0", l, 700)["n_filled"]; l[(25400.0, "PE")] = (1.0, 5000, 600)
    r = m.data1_solve.solve_mark("25080.0", l, 700); assert r["n_filled"] == n0, r["n_filled"]

def s_high(m):
    l = {k: (v if k[0] != 25200 else (v[0], v[1] * 50, 600)) for k, v in legs(m.expiry_solver).items()}
    r = m.data1_solve.solve_mark("25080.0", l, 700); assert r["filled_high"] and r["filled_share"] > .5, r["filled_share"]

def s_future(m):                                           # a trade that starts at the mark is not yet known at the mark
    l = {k: (v[0], v[1], 700) for k, v in legs(m.expiry_solver).items()}; assert m.data1_solve.solve_mark("25080.0", l, 700) == {"blank": "THIN_FWD"}

# --- gate G3 ---------------------------------------------------------------------------------------------------------------
DAYS = [date(2026, 10, 5), date(2026, 10, 12), date(2026, 10, 13), date(2026, 10, 14)]
MARKS3 = (560, 575, 590, 600, 660, 700, 720, 760, 905)

def g3_world(m, gross=1.0, thin=(), pinned=None, flip=False, same_days=False, tie=False, top=1.0, third=False, ctl_gross=False, oi_up=1.0, g_up=1.0, hide=False, wide=1500, rate=None):
    bars, runs, strikes = [], [], []
    for n, day in enumerate(DAYS):
        exp, mid = "2026-10-13" if n < 3 else "2026-10-19", (day.toordinal() - 719163) * 86400 - 19800
        leg = {}
        for mk in MARKS3:
            i = 0 if same_days else n; kw = dict(spot=25080.0, w0=.012 - .0025 * i * (not ctl_gross) + (mk - 560) * 1e-6, shift=100 * i, wide=wide)
            l, g = market(m.expiry_solver, **kw)
            for k, (p, q, _) in l.items():
                tr = mk - 2 if (n, mk) not in thin else mk - 40
                leg.setdefault(k, []).append("%d|%.6f|%d|%d" % (mk, p, q, tr))
            if rate is not None:                         # the stored side as a vendor on spot x exp(rate x T) would make it, from the same prices
                es, mins = m.expiry_solver, (date.fromisoformat(exp) - day).days * 1440 + 940 - mk; up = math.exp(rate * mins / 525600.0); Fv = 25080.0 * up
                g = {(k, o): float(es.leg_gamma(25080.0, Fv, np.array([k]), es.solve_w(np.array([v[0] * up]), Fv, np.array([k]), o == "CE"))[0]) for (k, o), v in l.items()}
                g = {k: (v if math.isfinite(v) else None) for k, v in g.items()}
            rows = V.build_v2_strike_rows([{"strike": str(int(k)), "option_type": o, "oi": v[1], "gamma": g[(k, o)], "spot": "25080.0"} for (k, o), v in l.items()], "25080.0")
            f, rid = V.summarise_v2_run(rows), "r%d_%d" % (n, mk)
            runs.append({"run_id": rid, "expiry_date": exp, "at_s": mid + mk * 60 + 7, "spot": "25080.0", "net_cr": repr(-f["net_cr"] if flip else f["net_cr"]),
                         "gross_band_cr": repr(f["gross_band_cr"] * gross), "gross_top_share": repr(f["gross_top_share"] * top)})
            best = max((r for r in rows if r["in_band"]), key=lambda r: r["gross_cr"]); moved = pinned and (n, mk) in pinned
            for r in rows:
                x = r["gross_cr"]
                if r["strike"] == best["strike"] - 100: x = best["gross_cr"] * (1.5 if moved else 1.02 if tie else 0.5)
                if third and r["strike"] == best["strike"] - 200: x = best["gross_cr"] * 1.03
                strikes.append({"run_id": rid, "strike": str(r["strike"]), "in_band": r["in_band"], "gross_cr": repr(x), "oi_call": str(r["oi_call"] * oi_up), "oi_put": str(r["oi_put"]),
                                "gamma_strike": None if r["gamma_strike"] is None or (hide and not r["in_band"]) else repr(r["gamma_strike"] * (g_up if r["strike"] > 25100 else 1))})
        bars += [{"day": day.isoformat(), "expiry_date": exp, "strike": str(int(k[0])), "option_type": k[1], "readings": " ".join(v)} for k, v in leg.items()]
    return {"bars": bars, "runs": runs, "strikes": strikes}

def g3(m, script="data1_g3_own", **kw):
    w, o = g3_world(m, **kw), []
    def read(sql):
        n = next(i for i, d in enumerate(DAYS) if "'%s " % d in sql)
        if "data1_overlap_bars" in sql: return [r for r in w["bars"] if r["day"] == DAYS[n].isoformat()]
        return [r for r in w["runs" if "gex_run_v2" in sql else "strikes"] if r["run_id"].startswith("r%d_" % n)]
    return getattr(m, script).main(read, DAYS, o.append), "\n".join(o)

ALL4 = [(a, b) for a in ("ordinary days", "expiry days") for b in ("before 10:00", "from 10:00")]
def g_pass(m): r, o = g3(m); assert [r[k] for k in ALL4] == ["PASS"] * 4 and "THIN_ATM 0 of 12 runs" in o and "THIN_ATM 0 of 5 runs" in o, o
def g_first(m): r, o = g3(m); assert "2026-10-05  2026-10-13        9       9         0     0         0            0         0" in o and o.count("of 12 runs") == 1, o
def g_gross(m): r, o = g3(m, gross=1.06); assert [r[k] for k in ALL4[:3]] == ["FAIL"] * 3 and "gross median" in o, o
def g_tail(m): r, o = g3(m, thin=[(1, 600)]); assert r[ALL4[1]] == "PASS" and "THIN_FWD 1, THIN 0, THIN_ATM 0 of 12 runs" in o, o
def g_blank(m): r, o = g3(m, thin=[(2, 600), (2, 660)]); assert r[ALL4[3]] == "INCONCLUSIVE" and "blanks" in o, o
def g_pin(m): r, o = g3(m, pinned=[(2, 600)]); assert r[ALL4[3]] == "FAIL" and r[ALL4[1]] == "PASS", o
def g_tie(m): r, o = g3(m, tie=True); assert set(r.values()) == {"PASS"} and " 100.0       -  100.00" in o, o      # stored leader swapped with its near-equal: either counts
def g_tie_third(m): r, o = g3(m, tie=True, third=True); assert set(r.values()) == {"FAIL"} and ", pin" in o, o             # near-tied, but ours is neither of the two
def g_ctl_gross(m): r, o = g3(m, ctl_gross=True); assert set(r.values()) == {"NO VERDICT"} and "NO MISS      top share, pin" in o, o     # (A) the control misses pin and share, not gross
def g_scope(m): r, o = g3(m); assert "VERDICT, own solve of G3\nSCOPE: NIFTY, front expiry, October 2026, Fyers bars, stored spot" in o, o
def s_near_tie(m):                                         # label on our own row; no market needed beyond two equal strikes
    l = legs(m.expiry_solver); r = m.data1_solve.solve_mark("25080.0", l, 700); assert not r["near_tie"]
    a = l[(25200.0, "CE")][1] + l[(25200.0, "PE")][1]; k = r["K"].tolist(); g = m.expiry_solver.leg_gamma(25080., r["forward"], r["K"], r["wc"])
    q = 0.97 * a * g[k.index(25200.)] / g[k.index(25000.)] / 2; l[(25000.0, "CE")] = (l[(25000.0, "CE")][0], q, 698); l[(25000.0, "PE")] = (l[(25000.0, "PE")][0], q, 698)
    r = m.data1_solve.solve_mark("25080.0", l, 700); assert r["near_tie"] and r["pin"] == 25200.0, r["pin"]
def g_sign(m): r, o = g3(m, flip=True); assert set(r.values()) == {"FAIL"} and "net sign" in o, o
def g_top(m): r, o = g3(m, top=1.2); assert set(r.values()) == {"FAIL"} and "top share" in o, o
def g_control(m): r, o = g3(m, same_days=True); assert r[ALL4[3]] == "NO VERDICT", o

# --- the diagnosis: each cause put in on purpose must show up in its own column, and the parts must add up ---
def col(r, p): return max(abs(x["parts"][p]) for v in r.values() for x in v)
def d_none(m): r, o = g3(m, "data1_g3_sign"); assert max(col(r, p) for p in m.data1_g3_sign.PARTS) < 0.1 and sum(map(len, r.values())) == 26 and "within 0.000000" in o, o
def d_oi(m): r, o = g3(m, "data1_g3_sign", oi_up=1.1); assert col(r, "OI") > 2 and col(r, "gamma in") < 0.1, o
def d_gamma(m): r, o = g3(m, "data1_g3_sign", g_up=1.1); assert col(r, "gamma in") > 0.5 and col(r, "OI") < 0.1, o
def d_hide(m): r, o = g3(m, "data1_g3_sign", hide=True, wide=2500); assert col(r, "no vendor") > 1e-9 and col(r, "gamma out") == 0, o
def d_wrong(m): r, o = g3(m, "data1_g3_sign", flip=True); assert o.count("   expiry day") == 8 and "0 / 0 of 18" not in o, o
def d_views(m):
    r, o = g3(m, "data1_g3_sign", flip=True); assert "expiry             -/" not in o and "expiry             3/3" in o and "2026-10-13 E" in o and "ordinary days, from 10:00    WRONG     12" in o and "right      0       -" in o, o
def d_filled(m):                                           # far strikes cannot be solved (price at one tick): they are filled, outside the band, and must be counted there
    r, o = g3(m, "data1_g3_sign", wide=3000); assert max(abs(x["fo"]) for v in r.values() for x in v) > 1e-12, [x["fo"] for v in r.values() for x in v][:5]
    r, o = g3(m, "data1_g3_sign", wide=1100); assert max(abs(x["fo"]) for v in r.values() for x in v) == 0

def f_ten(m):                                              # the vendor's forward put in on purpose: r = 10 % must explain it, r = 0 must not
    r, o = g3(m, "data1_g3_forward", rate=0.10); far = [max(abs(x["net"][i] - x["a"]) for x in r) for i in range(4)]
    assert len(r) == 26 and far[3] < 0.05 and min(far[:3]) > 5 * far[3], far
def f_parity(m):                                           # the stored side on the true forward: ours must fit and r = 10 % must not
    r, o = g3(m, "data1_g3_forward"); far = [max(abs(x["net"][i] - x["a"]) for x in r) for i in range(4)]; assert far[0] < 0.05 and far[1] > 1, far

# --- gate G1b --------------------------------------------------------------------------------------------------------------
MON = date(2025, 6, 16)
def g1b(m, oi_off=0.0, clock=0, few=False, gone=0.0, same_days=False, p_off=0.0, extra=False, zig=0.0, last_day=False, script="data1_g1b", fy_gone=(), quiet=False):
    """Two expiries, 60 strikes, a trade every minute; price and open interest move each minute."""
    days, ex, o = [(MON + timedelta(n)).isoformat() for n in range(5)], ("2025-06-17", "2025-06-24", "2025-07-01"), []
    asof = sorted(set(range(560, 911, 5)) | {930} | {h + d for h in range(570, 901, 30) for d in (-3, -1, 1)})
    pr = lambda i, s, t: 100 + i + 0.5 * t + 40 * s
    q = lambda i, s, t: 100000 + 500 * i + 5000 * (t - 550) + (0 if same_days else 90000 * s)
    def read(sql):
        s = next(i for i, d in enumerate(days) if "'%s 09:15" % d in sql); out = []
        for e in ex:
            if e < days[s]: continue
            for i in range(60):
                for opt in ("CE", "PE"):
                    row = {"expiry_date": e, "strike": str(24000 + 50 * i), "option_type": opt}
                    if quiet and i == 50 and s > 0 and "hist_option" in sql: continue        # trades only on the week's first day; Fyers has no bar for it later either
                    if "hist_option_bars_1m" in sql:
                        if e > sql.split("and date '")[1][:10] or (gone and i < 60 * gone): continue
                        step = 7 if few else 1
                        row["readings"] = " ".join("%d|%.2f|%d" % (t + clock, pr(i, s, t) + p_off * t % 7, q(i, s, t) * (1 + oi_off + (zig if i % 2 else -zig) + (.05 if last_day and s == 4 and t % 30 < 20 else 0))) for t in range(555 + i % 2, 930 - clock, step))
                    elif (i, opt) in fy_gone or (quiet and i == 50 and s > 0): continue
                    else:
                        row["readings"] = " ".join("%d|%.2f|%d|%d" % (a, pr(i, s, a - 1), q(i, s, a - 1), a - 1) for a in asof)
                    out.append(row)
            if extra and "hist_option" in sql: out.append({"expiry_date": days[s][:8] + "20", "strike": "1", "option_type": "CE", "readings": "600|1|1"})
        return out
    return getattr(m, script).main(read, "NIFTY", (MON,), o.append), "\n".join(o)

def b_pass(m): r, o = g1b(m); assert r == {"front": "PASS", "next": "PASS"} and "OI lines 4 of 4" in o and "5 of 5 tested" in o and "100.0 %" in o, o
def b_leg(m): r, o = g1b(m, zig=.012); assert "front  OI lines 0 of 4" in o and "next   OI lines 4 of 4" in o, o
def b_rank(m): r, o = g1b(m, gone=.0); assert r["front"] == "PASS"; r, o = g1b(m, gone=.017); assert r == {"front": "FAIL", "next": "FAIL"} and "absent" in o, o
def b_side(m): r, o = g1b(m, oi_off=.004); assert set(r.values()) == {"FAIL"} and " 0.400" in o and o.count("OI lines 0 of 4") == 2, o
def b_clock(m): r, o = g1b(m, clock=1); assert set(r.values()) == {"FAIL"} and "minute test 0 of 5" in o, o
def b_few(m): r, o = g1b(m, few=True); assert set(r.values()) <= {"NOT PROVEN", "FAIL"} and "not tested" in o and "PASS" not in o, o
def b_control(m): r, o = g1b(m, same_days=True); assert set(r.values()) == {"FAIL"} and "OI lines 4 of 4" in o and "control misses on 0" in o, o
def b_extra(m): r, o = g1b(m, extra=True); assert "also holds 2025-06-20" in o, o
def b_last(m): r, o = g1b(m, last_day=True); assert set(r.values()) == {"FAIL"} and o.count("OI lines 3 of 4") == 2 and "minute test 5 of 5" in o, o
def b_carry(m):                                            # a leg that traded only before its expiry became "next" is carried for BOTH vendors
    r, o = g1b(m, quiet=True); assert r == {"front": "PASS", "next": "PASS"} and "OI lines 4 of 4" in o, o
def b_done(m):                                             # a bar is used only when its minute is over
    a = m.data1_g1b.at_marks([(598, 1., 1), (599, 2., 2), (600, 3., 3)], (600, 605)); assert a == {600: (2., 2, 599), 605: (3., 3, 600)}, a

def l_named(m):                                            # one contract missing at Fyers: named, and the gap closes without it
    r, o = g1b(m, script="data1_g1b_legs", fy_gone={(7, "CE")}); assert "24350 CE  100.0 % of the gap" in o and "Fyers never" in o and "older never" not in o and "(1): gap 0.000 %, CE 0.000, PE 0.000" in o, o
def l_minute(m):
    r, o = g1b(m, script="data1_g1b_legs", oi_off=.05); assert "MISSES THE MINUTE TEST: 1440 of 1440 readings" in o and "minute before" in o, o
def l_clean(m): r, o = g1b(m, script="data1_g1b_legs"); assert "no cell with a gap" in o and "front PASS, next PASS" in o, o

def queries(m):
    import re
    for q in (m.data1_g3_own.bars_sql("NIFTY", DAYS[0]), m.data1_g3_own.bars_sql("SENSEX", DAYS[0], True), m.data1_g3_own.RUNS.format(w="x"), m.data1_g1b.OLD.format(sym="NIFTY", day="2025-06-16", last="2025-06-24"), m.data1_g3_sign.STRIKES.format(w="x")):
        assert not re.search(r"\bas t\b|%%|[{}]", q), q
    assert "% 300 = 0" in m.data1_g3_own.bars_sql("NIFTY", DAYS[0])

def solver_same(m): assert hashlib.sha256(pathlib.Path(m.expiry_solver.__file__).read_bytes().replace(b"\r\n", b"\n")).hexdigest().startswith("620c4756")

S, G, B, N = "data1_solve.py", "data1_g3_own.py", "data1_g1b.py", "data1_g3_sign.py"
W, L = "data1_g3_forward.py", "data1_g1b_legs.py"
CELLS = [
    (s_known, S, "K[five] + C[five] - P[five]", "K[five]"), (s_stale, S, "<= FRESH_MIN:", "<= 99:"), (s_forward, S, "FRESH_MIN, FORWARD_MIN = 15, 5", "FRESH_MIN, FORWARD_MIN = 15, 15"),
    (s_forward_two, S, "FORWARD_STRIKES = 2 ", "FORWARD_STRIKES = 1 "), (s_thin, S, "THIN_STRIKES = 0.02, 5", "THIN_STRIKES = 0.02, 4"), (s_thin_atm, S, "or not len(hi) or", "or len(hi) and"),
    (s_one_leg, S, "np.where(np.isfinite(wc), wc, wp))", "np.nan)"), (s_high, S, "FILLED_HIGH = 0.20", "FILLED_HIGH = 0.99"), (s_future, S, "and tr < mark", ""),
    (g_pass, G, '(900 if r["expiry_date"]', '(910 if r["expiry_date"]'), (g_first, G, "        if d <= first:\n            continue\n", ""), (g_gross, G, '> 5.0)', '> 9.0)'),
    (g_tail, G, "blank[g][o[\"blank\"]] += 1", "blank[g][None] += 1"), (g_blank, G, "MAX_BLANK * (n + blanks)", "n"), (g_pin, G, 'v["pin, tie rule"] < 95.0', 'v["pin, tie rule"] < 50.0'),
    (g_tie, G, 'bad += ["pin"] * (v["pin, tie rule"]', 'bad += ["pin"] * ((v["pin, no near-tie"] or 0.0)'), (g_tie_third, G, 'v["pin, tie rule"] < 95.0', "False"),
    (g_ctl_gross, G, '{"gross median", "gross within 10 %"} & set(', 'set('), (g_scope, G, "stored spot. Nothing", "Nothing"), (s_near_tie, S, "NEAR_TIE = 0.95", "NEAR_TIE = 0.99"), (g_sign, G, 'v["net sign"] < 95.0', "False"), (g_top, G, "> 1.0)", "> 90.0)"),
    (g_control, G, 'if c != "MISSES":', "if False:"),
    (d_none, N, "if d <= first or m is None", "if m is None"), (d_oi, N, 'out["OI"] += b', 'out["gamma in"] += b'), (d_gamma, N, "(go - (gs or 0.0)) * ds", "0.0 * ds"),
    (d_hide, N, '"no vendor" if gs is None else ', ''), (d_wrong, N, '(r["b"] > 0) != (r["a"] > 0):', 'False:'),
    (d_views, N, '"wrong": abs(a) >= 5.0 and', '"wrong": abs(a) >= 500.0 and'), (d_filled, N, "if k in filled and not band", "if k in filled and band is None"),
    (f_ten, W, "p * grow", "p"), (f_parity, W, 'figs = [o] +', 'figs = [on_rate(s["spot"], legs, m, o, minutes, 0.0)] +'),
    (l_named, L, "if k not in lone:", "if True:"), (l_minute, L, "a[1] != f[m][1]:", "a[1] == f[m][1]:"), (l_clean, L, '> 0.05:', '> -1:'),
    (b_pass, B, "f[m][2] != m - 1", "f[m][2] != m"), (b_leg, B, '"front": 1.0', '"front": 1.3'), (b_rank, B, '"front": 1.0, "next": 1.5', '"front": 9.0, "next": 9.5'), (b_side, B, '{"front": 1.0, "next": 1.5}, 0.3', '{"front": 1.0, "next": 1.5}, 0.5'),
    (b_clock, B, '+ 1 <= m', '+ 2 <= m'), (b_few, B, "= 100, 8, {", "= 1, 1, {"), (b_control, B, "and k and missed == len(k)", ""),
    (b_extra, B, "if extra:", "if False:"), (b_last, B, "all(c[\"ok\"] for c in j)", "any(c[\"ok\"] for c in j)"), (b_carry, B, 'max(k[0] for k in fy[d])', 'pair[-1]'), (b_done, B, '+ 1 <= m', '<= m'),
    (queries, G, "% 300 = 0", "%% 300 = 0"), (solver_same, "expiry_solver.py", "TICK = 0.05", "TICK = 0.06")]


class M: pass
def load(d):
    m = M(); sys.path.insert(0, str(d))
    try:
        for n in NAMES: sys.modules.pop(n, None)
        for n in NAMES: setattr(m, n, importlib.import_module(n))
    finally: sys.path.remove(str(d))
    return m

def main():
    bad = 0
    for cell, name, old, new in CELLS:
        text = (HERE / name).read_text(encoding="utf-8"); assert old in text and old != new, (cell.__name__, "mutation target missing"); res = []
        for broken in (False, True):
            with tempfile.TemporaryDirectory(prefix="own") as t:
                d = pathlib.Path(t) / "docs/research/data"; d.mkdir(parents=True)
                for n in NAMES: shutil.copyfile(HERE / (n + ".py"), d / (n + ".py"))
                if broken: (d / name).write_bytes(text.replace(old, new, 1).encode("utf-8"))
                keep = list(sys.path)
                try: cell(load(d)); res.append(True)
                except (AssertionError, SystemExit, TypeError, ZeroDivisionError, IndexError, StopIteration, ValueError) as e:
                    res.append(False)
                    if not broken: print(cell.__name__, type(e).__name__, str(e)[:3500])
                finally: sys.path[:] = keep
        good = res == [True, False]; bad += not good
        print("%-14s good copy %s, broken copy %s" % (cell.__name__, "passes" if res[0] else "FAILS", "caught" if not res[1] else "NOT CAUGHT"))
    print("DATA1-OWN", "PASS (%d/%d)" % (len(CELLS), len(CELLS)) if not bad else "FAIL")
    return bad


if __name__ == "__main__":
    sys.exit(1 if main() else 0)
