"""Tests for docs/research/data/data1_dx18.py (DX-18). No network, no database, no secret. Run: python tests/test_data1_dx18.py
An artificial market in which the cause is planted: the forward, the contracts, both together, either of them, neither. Each must be named. Then the verdict table case by
case, and broken copies of the script: each must fail the test that is there for it."""
import csv, gzip, math, os, pathlib, re, sys, tempfile, types
from collections import defaultdict
from datetime import date, datetime, timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
HERE = ROOT / "docs/research/data"
sys.path[:0] = [str(HERE), str(ROOT)]; sys.dont_write_bytecode = True
import numpy as np
import data1_solve as S
SRC = (HERE / "data1_dx18.py").read_text(encoding="utf-8")


def load(old=None, new=None):
    src = SRC
    if old is not None:
        assert src.count(old) == 1, "the broken copy cannot be made, found %d times: %s" % (src.count(old), old)
        src = src.replace(old, new)
    m = types.ModuleType("dx18"); m.__file__ = str(HERE / "data1_dx18.py")
    exec(compile(src, "data1_dx18.py", "exec"), m.__dict__)
    return m


SPOT, K = 24000.0, np.arange(23000, 25601, 50.0)
MISS = ((24100.0, "CE"), (24200.0, "CE"))
# reading: (open-interest tilt, true forward less the 6.5 % one, two large calls untraded in the last minute, open interest of a misprinted put beyond 5 %)
PLUS, FWD, CON, BOTH, EITHER, NEITHER = (0, 0, 0, 0), (-.1, 60, 0, 0), (-.05, 30, 1, 0), (-.1, 60, 1, 0), (0, 30, 1, 0), (0, 30, 0, 200000)
CLOCK = lambda hhmm=1600: types.SimpleNamespace(now=lambda: datetime(2026, 12, 31, hhmm // 100, hhmm % 100))
GONE = (24400.0, "PE")                                                              # traded on 3 September only: on the 4th its open interest is carried


def market(m, weak, scale=None, octo=None):
    """Bars, spot, the old table (made by the old script itself) and our series (made by our own solve) for a few days."""
    O, days, five = m.old_script(), {}, [PLUS] * 5
    plan = {"2025-04-08": ("2025-04-09", five), "2025-09-03": ("2025-09-09", five + [weak]), "2025-09-04": ("2025-09-09", [weak] * 4), "2025-10-08": ("2025-10-14", five + [octo or weak]),
            "2025-10-09": ("2025-10-14", [octo or weak] * 4), "2025-10-21": ("2025-10-28", [weak] * 3), "2025-11-05": ("2025-11-11", five * 2), "2025-11-11": ("2025-11-11", five)}
    carried, series = {}, defaultdict(list)
    for day, (e, specs) in plan.items():
        d, legs_of, spots, old = date.fromisoformat(day), defaultdict(list), [], []
        for i, (q, basis, miss, far) in enumerate(specs):
            mk = 570 + 10 * i; secs = (mk - 1) * 60 + 59; T = m.years(e, d, secs); F = SPOT * math.exp(.065 * T) + basis; legs = {}
            for o, c in (("CE", True), ("PE", False)):
                for k, p in zip(K, S.ES.b76(F, K, .12 * math.sqrt(T) * np.ones(len(K)), c) * math.exp(-.065 * T)):
                    k = float(k); oi = int((4000 if (k >= SPOT if c else k <= SPOT) else 200) * (1 + q if c else 1 - q)); tr = mk - 1
                    if (k, o) == GONE:
                        if day != "2025-09-03": continue
                        oi = 900
                    if miss and (k, o) in MISS: tr, oi = mk - 3, 6000
                    if far and (k, o) == (25500.0, "PE"): p, oi = p + 400, far
                    p = max(round(float(p), 4), 0.05); legs[(k, o)] = (p, oi, tr); legs_of[(k, o)].append((tr, p, oi))
            full = {**({GONE: (None, 900, None)} if day == "2025-09-04" else {}), **legs}
            s = S.solve_mark(repr(SPOT), full, mk); assert not s["blank"], s
            x = O.process_ts("%sT%02d:%02d:59+00:00" % (day, (mk - 1) // 60, (mk - 1) % 60), SPOT, [{"close": p, "strike": k, "oi": n, "option_type": o} for (k, o), (p, n, tr) in legs.items() if tr == mk - 1], e, "NIFTY", "x", day)
            old.append("%d|%r" % (secs, x["net_gex"] * (scale or {}).get(day[:7], 1))); spots.append("%d|%r" % (mk - 1, SPOT))
            t = datetime(d.year, d.month, d.day) + timedelta(minutes=mk - 330)
            series[day[:7]].append({"ts": t.strftime("%Y-%m-%d %H:%M:%S+00"), "trade_date": day, "expiry_date": e, "expiry_rank": 1, "spot": repr(SPOT), "net_sign": 1 if s["net_cr"] > 0 else -1, "net_cr": "%.15g" % s["net_cr"], "forward": "%.15g" % s["forward"]})
        days[day] = dict(e=e, legs=legs_of, spots=" ".join(spots), old=" ".join(old))
    return days, series


def go(m, weak, change=None, expect=None, hhmm=1600, **k):
    days, series = market(m, weak, **k)
    if change: change(days, series)
    asked = []
    def read(sql):
        day = (re.search(r"trade_date = date '([\d-]+)'", sql) or re.search(r"(?:bar_ts|ts) >= '([\d-]+) ", sql)).group(1); x = days.get(day); asked.append((day, sql))
        if "fyers_futures" in sql: return [{"expiry_date": x["e"], "px": " ".join("%d|%r" % (n, SPOT + 5) for n in range(560, 680))}] if day == "2025-11-05" else []
        if x is None: return []
        if "hist_gamma_metrics" in sql: return [{"px": x["old"]}]
        if "hist_spot_bars" in sql: return [{"px": x["spots"]}]
        if "array_agg(" in sql.replace("string_agg(", ""): return []
        return [{"expiry_date": x["e"], "strike": str(k), "option_type": o, "readings": " ".join("%d|%r|%d" % b for b in v)} for (k, o), v in x["legs"].items()]
    text = []
    with tempfile.TemporaryDirectory() as tmp:
        for mo in m.MONTHS:
            with gzip.open(os.path.join(tmp, "data1_series_%s.csv.gz" % mo), "wt", newline="") as f:
                w = csv.DictWriter(f, ["ts", "trade_date", "expiry_date", "expiry_rank", "spot", "net_sign", "net_cr", "forward"]); w.writeheader(); w.writerows(series[mo])
        clock = m.Clock(CLOCK(hhmm).now)
        v = m.run(read, text.append, tmp, expect or {"2025-09": (2, 10, 5), "2025-10": (2, 10, 5), "other ten": (1, 10, 10)}, clock, date(2025, 4, 1), date(2025, 11, 30))
    return v, "\n".join(text), asked


def stops(word, *a, **k):
    try: go(*a, **k)
    except SystemExit as ex: assert word in str(ex), ex; return
    raise AssertionError("it did not stop: %s" % word)


# ---------------------------------------------------------------- the planted causes
def t_forward(m):
    v, o, _ = go(m, FWD); assert v == "THE FORWARD" and o.count("row 1: THE FORWARD") == 2 and "can be ruled on again" in o, o
    assert "R0 50.0   F 100.0   B 100.0   L 50.0   FL 100.0   D 0.0" in o, o
def t_contracts(m):
    v, o, _ = go(m, CON); assert v == "THE CONTRACTS" and "R0 50.0   F 50.0   B 50.0   L 100.0   FL 100.0" in o, o
def t_both(m):
    v, o, _ = go(m, BOTH); assert v == "BOTH TOGETHER" and "F 50.0   B 50.0   L 50.0   FL 100.0" in o and "harm, step FL" in o, o
def t_either(m): v, o, _ = go(m, EITHER); assert v == "NOT SEPARATED" and "L4 stays" in o, o
def t_neither(m): v, o, _ = go(m, NEITHER); assert v == "REFUTED: NOT THE FORWARD" and "L4 stays" in o, o
def t_differ(m): v, o, _ = go(m, FWD, octo=CON); assert v == "THE MONTHS DIFFER" and "2025-09 THE FORWARD; 2025-10 THE CONTRACTS" in o and "L4 stays" in o, o


# ---------------------------------------------------------------- R0 comes first
def t_unit(m):
    v, o, q = go(m, FWD, scale={"2025-04": 1e-7, "2025-09": 1e-7, "2025-10": 1e-7, "2025-11": 1e-7}); assert v == "NO VERDICT" and "THE STEPS" not in o and "1e-07" in o, o
    assert not [s for _, s in q if "futures" in s]                                    # the second pass was not begun
def t_writer(m):
    v, o, q = go(m, FWD, scale={"2025-09": 1.01}); assert v == "ANOTHER WRITER" and "ROWS OF 2025-09. " in o and "THE STEPS" not in o and not [s for _, s in q if "futures" in s], o
def t_ten_first(m): v, o, _ = go(m, FWD, scale={"2025-09": 1.01, "2025-11": 1.01}); assert v == "NO VERDICT", o
def t_small(m): v, o, _ = go(m, FWD, scale={"2025-09": 1.0009}); assert v == "THE FORWARD", o   # inside 0.1 %


# ---------------------------------------------------------------- what stops the run
def t_counts(m): stops("not the readings of the page", m, FWD, expect={"2025-09": (2, 10, 6), "2025-10": (2, 10, 5), "other ten": (1, 10, 10)})
def t_own(m):
    def ch(days, series): series["2025-09"][7]["net_cr"] = repr(float(series["2025-09"][7]["net_cr"]) * 1.00001)
    stops("our method on our own forward", m, FWD, change=ch)
def t_expiry(m):
    def ch(days, series): series["2025-10"][2]["expiry_date"] = "2025-10-28"
    stops("the front expiry read", m, FWD, change=ch)
def t_hours(m):
    for h in (100, 900, 1554): stops("starts between", m, FWD, hhmm=h)
    c = m.Clock(CLOCK(529).now); c.check(); c = m.Clock(CLOCK(530).now)
    try: c.check()
    except SystemExit: return
    raise AssertionError("05:30 did not stop it")
def t_sha(m):
    with tempfile.TemporaryDirectory() as tmp:
        p = os.path.join(tmp, "x.py"); b = (ROOT / m.OLD_FILE).read_bytes(); open(p, "wb").write(b.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")); m.old_script(p)
        open(p, "wb").write(b + b"\n#")
        try: m.old_script(p)
        except SystemExit: return
    raise AssertionError("another file was taken")
def t_secret(m):                                                                    # neither its .env nor a network is reachable through the old script
    was = {k: sys.modules.get(k) for k in ("requests", "dotenv")}; O = m.old_script(); assert not hasattr(O.requests, "get") and O.load_dotenv("x") is False and {k: sys.modules.get(k) for k in was} == was
def t_left_out(m):
    _, o, q = go(m, FWD); assert not [d for d, s in q if d == "2025-10-21" and "hist_gamma" in s] and [d for d, s in q if d == "2025-10-21"], q      # not judged, but its open interest is carried
    assert re.search(r"1 TO 16 APRIL.*\n.*\nall +5 ", o) and re.search(r"EXPIRY DAYS\n.*\n2025-11 +5 .*\nall +5 ", o) and re.search(r"other ten +10 .*\n?", o[o.index("THE FUTURE"):]), o


# ---------------------------------------------------------------- one step, by hand
def t_scale(m):                                                                     # only the formula takes the changed spot; the scale stays
    O = m.old_script(); T, r = .02, O.RISK_FREE_RATE; p = O.bs_price(24060, 24100, T, r, .13, "CE"); z = m.old_net(O, 24000.0, 24060.0, T, [(24100.0, "CE", p, 10.0), (24100.0, "PE", 0.001, 7.0), (24200.0, "PE", 1.0, 5.0), (24300.0, "CE", 0, 9.0)])
    assert abs(z[0] / (O.bs_gamma_greek(24060, 24100, T, r, O.implied_vol(24060, 24100, T, r, p, "CE")) * 10 * 24000.0 ** 2) - 1) < 1e-12 and z[1:] == (3, 2, 22.0, 12.0), z
def t_clock(m): assert abs(m.years("2025-09-09", date(2025, 9, 8), 55800) * m.YEAR - 86400) < 1e-6 and m.years("2025-09-09", date(2025, 9, 9), 55800) == 1e-6


# ---------------------------------------------------------------- the verdict table, case by case. R0 80 %
def t_table(m):
    for F, B, L, FL, row, words in [
        (95, 95, 89.9, 95, 1, ""), (95, 95, 80, 90, 1, ""), (95, 95, 80, 89.9, 1, m.NOTE), (94.9, 95, 80, 94.9, 7, ""), (95, 94.9, 80, 95, 7, ""),
        (89.9, 89.9, 95, 95, 2, ""), (80, 80, 97, 89, 2, m.NOTE), (89.9, 90, 95, 95, 5, ""), (90, 90, 89, 95, 3, ""), (90, 91, 95, 95, 4, ""), (80, 90, 95, 95, 5, ""),
        (85, 85, 85, 97, 3, ""), (60, 60, 60, 97, 3, ""), (90, 85, 85, 95, 3, ""), (90.1, 95, 85, 95, 7, ""), (85, 85, 85, 94.9, 6, ""),
        (90, 90, 90, 94, 4, ""), (95, 95, 90, 97, 4, ""), (97, 97, 97, 97, 4, ""),
        (97, 85, 80, 80, 5, ""), (85, 97, 80, 80, 5, ""), (89.9, 97, 80, 80, 5, ""),
        (89.9, 89.9, 80, 80, 6, ""), (80, 80, 94, 94, 6, ""), (92, 92, 80, 92, 7, "")]:
        v = m.verdict(F, B, L, FL, 80.0); assert (v[0], v[2]) == (row, words), ((F, B, L, FL), row, v)
    v = m.verdict(89, 89, 50, 89, 76.2); assert v[0] == 7, v                          # under 90 %, but more than half is cured: not weak


def fake(F=100, B=100, L=0, FL=100, D=0, blank=0, turn=0, months=("2025-09", "2025-10")):
    """100 readings a month, 50 of them agreeing as stored; a step's number says how many agree. Other ten: 200, all agreeing, `turn` turned by every step."""
    out = []
    for mo in ("2025-09", "2025-10"):
        a = dict(F=F, B=B, L=L, FL=FL, D=D) if mo in months else dict(F=100, B=100, L=0, FL=100, D=0)
        for i in range(100):
            r = {"g": mo, "sign": 1, "old": 1.0 if i < 50 else -1.0}
            for s, n in a.items(): r[s] = (1.0 if i < n else -1.0) * (r["old"] if s == "B" else 1)
            if i >= 100 - blank: r["F"] = None
            out.append(r)
    return out + [dict({"g": "other ten", "sign": 1, "old": 1.0}, **{s: -1.0 if i < turn else 1.0 for s in ("F", "B", "L", "FL", "D")}) for i in range(200)]

def j(m, **k): o = []; return m.judge(fake(**k), o.append), "\n".join(o)
def t_judge(m):
    assert j(m)[0] == "THE FORWARD"
    v, o = j(m, FL=89); assert v == "THE FORWARD BUT NOT WITH BOTH" and "2025-09 (89.0 %) and 2025-10" in o and "L4 stays" in o, o
    v, o = j(m, FL=89, months=("2025-10",)); assert v == "THE FORWARD BUT NOT WITH BOTH" and "in 2025-10 (89.0 %)" in o and "L4 stays" in o, o
    v, o = j(m, turn=4); assert v == "THE FORWARD" and "4 of 200" in o, o
    v, o = j(m, turn=5); assert v == "THE FORWARD BUT WITH HARM" and "L4 stays" in o, o
    v, o = j(m, FL=89, F=50, B=50, L=100); assert v == "THE CONTRACTS BUT NOT WITH BOTH", o
    assert j(m, D=48)[0] == "THE FORWARD" and j(m, D=49)[0] == "NO VERDICT" and j(m, D=49, months=("2025-10",))[0] == "NO VERDICT"
    assert j(m, blank=5)[0] == "THE FORWARD" and j(m, blank=11)[0] == "NO VERDICT" and "BLANKS over 10" in j(m, blank=11)[1]
def t_blank(m): assert m.agree([{"sign": 1, "old": 1, "F": None}, {"sign": -1, "old": 1, "F": -2.0}], "F") == 50.0


TESTS = {k[2:]: v for k, v in list(globals().items()) if k.startswith("t_")}
BROKEN = [  # what is broken, by what, the test that must fail
    ('todo = {"F": (r["fwd"] * back, now)', 'todo = {"F": (S0, now)', "forward"), ('"L": (S0, last)', '"L": (S0, now)', "contracts"), ('"FL": (r["fwd"] * back, last)', '"FL": (S0, last)', "both"),
    ('r["ospot"], legs, m, float(r["ospot"]) * math.exp(0.065 * T), 1.0)', 'r["ospot"], legs, m, r["fwd"], 1.0)', "forward"), ("signed_gex(O.bs_gamma_greek(formula_spot, k, T, O.RISK_FREE_RATE, iv), q, spot, o)", "signed_gex(O.bs_gamma_greek(formula_spot, k, T, O.RISK_FREE_RATE, iv), q, formula_spot, o)", "scale"),
    ('words = "" if FL >= 90 - e else NOTE', 'words = ""', "table"), ('words = "" if FL >= 90 - e else NOTE', 'words = ""', "judge"), ('OUT = ("2025-10-21", ', "OUT = (", "left_out"),
    ('if not ok["other ten"]:', "if False:", "ten_first"), ("if not all(ok.values()):", "if False:", "writer"), ("if got != expect:", "if False:", "counts"), ("abs(own - o[\"net\"]) > OWN", "abs(own - o[\"net\"]) > 1", "own"),
    ("held = {k[1:]: q for k, (q, _) in carry.now()[0].items() if k[0] == e}", "held = {}", "forward"), ('if o["e"] != e:', "if False:", "expiry"), ('a["D"] > a["stored"] - 2 + 1e-9', "False", "judge"), ("if b > 10:", "if False:", "judge"),
    ("> 2 + 1e-9", "> 200", "judge"), ('(r["old"] if step == "B" else r["sign"])', 'r["sign"]', "forward"), ("(S0 - size[day[:7]] * back, now)", "(S0, now)", "forward"), ("and min(FL - F, FL - L) / (100.0 - r) >= 0.25 - e", "", "table"),
    ("if 100 <= h < 1555:", "if False:", "hours"), ("!= OLD_SHA:", '== "":', "sha"), ("held = {k: sys.modules.get(k)", "raise SystemExit('x'); held = {k: sys.modules.get(k)", "secret")]

if __name__ == "__main__":
    good = load()
    for n, t in TESTS.items(): t(good); print("ok   ", n)
    for old, new, n in BROKEN:
        try: TESTS[n](load(old, new))
        except (AssertionError, SystemExit, KeyError): print("ok    broken copy fails:", n, "|", old[:60]); continue
        raise SystemExit("A BROKEN COPY PASSED: %s with %s" % (n, old))
    print("ALL %d TESTS AND %d BROKEN COPIES OK" % (len(TESTS), len(BROKEN)))
