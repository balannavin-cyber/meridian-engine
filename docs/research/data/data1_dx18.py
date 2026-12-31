#!/usr/bin/env python3
"""MR-DATA DX-18: why the old gamma table's sign and ours part in September and October 2025. The test of DATA1_DX18_test_2026-12-31.md. NIFTY, front, the older year.

Box, read-only (merdian_ro), ONCE, on the engine's word. Starts only between 15:55 and 01:00 IST and gives up at 05:30. It writes no file and no table; the output is kept by the shell:
  ( ulimit -v 700000; setsid nohup nice -n 10 python3 -B docs/research/data/data1_dx18.py run > ~/data1_dx18.out 2>&1 < /dev/null & )

Definitions, lines and verdicts are the page's; nothing is decided here. In the code:
  reading    a 5-minute mark where our stored series (files in git) has a net sign and hist_gamma_metrics a value for the minute just finished. The counts of the page
             (sessions, readings, same sign) must come out again exactly, or the run stops
  old side   backfill_gamma_metrics_PRE_TD-NEW-3.py, unchanged (sha256 in OLD_SHA), loaded without its .env and without a network: both are replaced by empty stand-ins.
             Its implied_vol, bs_gamma_greek and signed_gex do the work. The loop around them is written here, because its own does not say what it drops; on the first
             reading of each day it must give the figure of its own process_ts, or the run stops
  our side   data1_build's reading and carrying, data1_net's net on a given forward, unchanged. On our own forward it must give the stored net of EVERY reading, or the run
             stops: that is the check that B starts from our method
  R0 first   the first pass computes R0 for all readings. Only if it holds in all three groups does the second pass, with F, L, FL, B, D and M, begin
Readings of expiry days and of 1 to 16 April are computed too, and shown apart. 21 October, 23 April, 1 February and 10 March are left out altogether.
"""
import csv
import gzip
import hashlib
import math
import os
import pickle
import sys
import types
import zlib
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import data1_build as B  # noqa: E402
import data1_net as N  # noqa: E402

OLD_FILE, OLD_SHA = "backfill_gamma_metrics_PRE_TD-NEW-3.py", "f875a0b5438885dd751c08213fdf5b5e4b36faee1c0ec49a969df9c62ed9cc3f"
FIRST, LAST = date(2025, 4, 1), date(2026, 3, 27)
MONTHS = ["2025-%02d" % m for m in range(4, 13)] + ["2026-01", "2026-02", "2026-03"]
WEAK_MONTHS, SHORT = ("2025-09", "2025-10"), ("2025-04-01", "2025-04-16")
OUT = ("2025-10-21", "2025-04-23", "2026-02-01", "2026-03-10")
EXPECT = {"2025-09": (17, 1043, 795), "2025-10": (16, 989, 793), "other ten": (150, 9349, 9002)}     # sessions, readings, same sign: page, sections 1 and 3
GROUPS = ("2025-09", "2025-10", "other ten")
STEPS = ("F", "L", "FL", "B", "D", "M")
SAME, SAME_SHARE, SIGN_SHARE, OWN = 0.001, 99.0, 99.5, 1e-6
YEAR = 365.25 * 24 * 3600
GAPS = (10, 20, 30, 50)
OLDROWS = ("select string_agg((extract(epoch from bar_ts)::bigint % 86400)::text || '|' || net_gex::text, ' ' order by bar_ts) as px from public.hist_gamma_metrics "
           "where symbol = 'NIFTY' and trade_date = date '{day}' and net_gex is not null")
IST = timezone(timedelta(hours=5, minutes=30))
NOTE = "BUT NOT WITH BOTH"


# ------------------------------------------------------------------ the old method
def old_script(path=None):
    with open(path or os.path.join(ROOT, OLD_FILE), "rb") as f:
        src = f.read().replace(b"\r\n", b"\n")
    if hashlib.sha256(src).hexdigest() != OLD_SHA:
        raise SystemExit("STOPPED: %s is not the file the page names" % OLD_FILE)
    held = {k: sys.modules.get(k) for k in ("requests", "dotenv")}
    env = types.ModuleType("dotenv")
    env.load_dotenv = lambda *a, **k: False
    sys.modules.update(requests=types.ModuleType("requests"), dotenv=env)
    try:
        m = types.ModuleType("dx18_old")
        m.__file__ = os.path.join(ROOT, OLD_FILE)
        exec(compile(src, OLD_FILE, "exec"), m.__dict__)
    finally:
        for k, v in held.items():
            if v is None:
                del sys.modules[k]
            else:
                sys.modules[k] = v
    return m


def years(expiry, day, secs):
    """The old script's clock: seconds from the bar's label to 15:30 of the expiry day."""
    return max((((date.fromisoformat(expiry) - day).days * 86400 + 55800) - secs) / YEAR, 1e-6)


def old_net(O, spot, formula_spot, T, rows):
    """rows: [(strike, type, price, open interest)]. Spot in the option formula: formula_spot; in the scale: spot. (net or None, contracts, dropped, open interest, of it dropped)"""
    net, n, lost, oi_all, oi_lost, kept = 0.0, 0, 0, 0.0, 0.0, 0
    for k, o, p, q in rows:
        if p <= 0 or k <= 0 or q <= 0:
            continue
        n, oi_all = n + 1, oi_all + q
        iv = O.implied_vol(formula_spot, k, T, O.RISK_FREE_RATE, p, o)
        if iv is None or iv <= 0:
            lost, oi_lost = lost + 1, oi_lost + q
            continue
        kept += 1
        net += O.signed_gex(O.bs_gamma_greek(formula_spot, k, T, O.RISK_FREE_RATE, iv), q, spot, o)
    return (net if kept else None), n, lost, oi_all, oi_lost


# ------------------------------------------------------------------ the verdict: pure
def share(good, n):
    return 100.0 * good / n if n else 0.0


def cured(x, r):
    return (x - r) / (100.0 - r)


def verdict(F, B_, L, FL, r):
    """One month. Agreements in %, r: R0. (row, name, words, the step the harm line looks at)"""
    e = 1e-9
    weak = lambda x: x < 90 - e and cured(x, r) < 0.5 - e
    words = "" if FL >= 90 - e else NOTE
    if F >= 95 - e and B_ >= 95 - e and L < 90 - e:
        return 1, "THE FORWARD", words, "F"
    if L >= 95 - e and F < 90 - e and B_ < 90 - e:
        return 2, "THE CONTRACTS", words, "L"
    if FL >= 95 - e and F < 95 - e and L < 95 - e and min(FL - F, FL - L) / (100.0 - r) >= 0.25 - e:
        return 3, "BOTH TOGETHER", "", "FL"
    if F >= 90 - e and L >= 90 - e:
        return 4, "NOT SEPARATED", "", None
    if (F >= 90 - e and weak(B_)) or (B_ >= 90 - e and weak(F)):
        return 5, "THE ROADS DISAGREE", "", None
    if weak(F) and weak(B_):
        return 6, "REFUTED: NOT THE FORWARD", "", None
    return 7, "PART OF THE CAUSE", "", None


# ------------------------------------------------------------------ reading
def series(folder=HERE):
    """{(day, mark): our stored front row} for every row with a sign, and how many front rows have none."""
    got, none = {}, defaultdict(int)
    for m in MONTHS:
        with gzip.open(os.path.join(folder, "data1_series_%s.csv.gz" % m), "rt", newline="") as f:
            for r in csv.DictReader(f):
                if r["expiry_rank"] != "1":
                    continue
                if not r["net_sign"]:
                    none[m] += 1
                    continue
                mark = int(r["ts"][11:13]) * 60 + int(r["ts"][14:16]) + 330
                got[(r["trade_date"], mark)] = {"e": r["expiry_date"], "spot": r["spot"], "sign": int(r["net_sign"]), "net": float(r["net_cr"]), "fwd": float(r["forward"])}
    return got, none


def group_of(day, expiry):
    if day == expiry:
        return "expiry days"
    if SHORT[0] <= day <= SHORT[1]:
        return "1 to 16 April"
    return day[:7] if day[:7] in WEAK_MONTHS else "other ten"


class Clock:
    """Holds the run to its hours."""
    def __init__(self, now=lambda: datetime.now(IST)):
        self.now = now

    def start(self):
        h = self.now().hour * 100 + self.now().minute
        if 100 <= h < 1555:
            raise SystemExit("STOPPED: %04d IST. This run starts between 15:55 and 01:00" % h)

    def check(self):
        h = self.now().hour * 100 + self.now().minute
        if 530 <= h < 1555:
            raise SystemExit("STOPPED: 05:30 IST is reached. No verdict; nothing of the second pass is printed")


def first_pass(read, O, ours, out, clock, first=FIRST, last=LAST):
    """Reads every session once, in order. Gives the readings with R0, and per day what the second pass needs, packed."""
    carry, days, readings, d = B.Carry(), {}, [], first
    while d <= last:
        clock.check()
        x = B.vendor_day(read, "NIFTY", d)
        if not x:
            d += timedelta(1)
            continue
        day, at = d.isoformat(), x[0]
        marks = sorted(m for (dd, m) in ours if dd == day) if day not in OUT else []
        if marks:
            old = {int(s) // 60: (int(s), float(v)) for s, v in (y.split("|") for y in ((read(OLDROWS.format(day=day)) or [{}])[0].get("px") or "").split())}
            spots = {int(m): float(c) for m, c in (y.split("|") for y in ((read(B.SPOT.format(sym="NIFTY", day=day)) or [{}])[0].get("px") or "").split())}
            e = min(k[0] for k in at if k[0] >= day)
            front = {k[1:]: v for k, v in at.items() if k[0] == e}
            held = {k[1:]: q for k, (q, _) in carry.now()[0].items() if k[0] == e}
            fresh = True
            for m in marks:
                if m - 1 not in old:
                    continue
                o = ours[(day, m)]
                if o["e"] != e:
                    raise SystemExit("STOPPED: %s: the front expiry read is %s, the stored one %s" % (day, e, o["e"]))
                legs = {**{k: (None, q, None) for k, q in held.items()}, **{k: v[m] for k, v in front.items() if m in v}}
                own = N.net_gamma(o["spot"], legs, m, o["fwd"], 1.0)
                if own is None or abs(own - o["net"]) > OWN * abs(o["net"]):
                    raise SystemExit("STOPPED: %s mark %d: our method on our own forward gives %s, stored is %s" % (day, m, own, o["net"]))
                secs, value = old[m - 1]
                T, spot, r0 = years(e, d, secs), spots.get(m - 1), None
                rows = [(k[0], k[1], v[m][0], v[m][1]) for k, v in front.items() if m in v and v[m][2] == m - 1]
                z = old_net(O, spot, spot, T, rows) if spot else (None, 0, 0, 0.0, 0.0)
                r0 = z[0]
                if fresh and spot:
                    fresh = False
                    ts = "%sT%02d:%02d:%02d+00:00" % (day, secs // 3600, secs // 60 % 60, secs % 60)
                    p = O.process_ts(ts, spot, [{"close": c, "strike": k, "oi": q, "option_type": t} for k, t, c, q in rows], e, "NIFTY", "x", day)
                    if (p is None) != (r0 is None) or (p and abs(p["net_gex"] - r0) > 0.01 + 1e-9 * abs(r0)):
                        raise SystemExit("STOPPED: %s mark %d: the loop here is not the old script's own" % (day, m))
                readings.append({"day": day, "mark": m, "e": e, "g": group_of(day, e), "secs": secs, "T": T, "spot": spot, "old": value, "sign": o["sign"], "fwd": o["fwd"], "ospot": o["spot"], "R0": r0, "drop R0": z[1:]})
            days[day] = zlib.compress(pickle.dumps((front, held), 4))
        carry.close(d, x[1])
        d += timedelta(1)
    return readings, days


def same(r, step):
    """Does the step's sign agree with the sign it is held against? Nothing: no."""
    if step == "stored":
        return (r["old"] > 0) == (r["sign"] > 0)
    v = r.get(step)
    if v is None:
        return False
    return (v > 0) == ((r["old"] if step == "B" else r["sign"]) > 0)


def agree(rows, step):
    return share(sum(same(r, step) for r in rows), len(rows))


def ordinary(readings):
    return {g: [r for r in readings if r["g"] == g] for g in GROUPS}


def r0_holds(rows):
    fig = share(sum(r["R0"] is not None and abs(r["R0"] - r["old"]) <= SAME * abs(r["old"]) for r in rows), len(rows))
    sign = share(sum(r["R0"] is not None and (r["R0"] > 0) == (r["old"] > 0) for r in rows), len(rows))
    return bool(rows) and fig >= SAME_SHARE - 1e-9 and sign >= SIGN_SHARE - 1e-9, fig, sign


def flat(r):
    """The 6.5 % forward of a reading."""
    return r["spot"] * math.exp(0.065 * r["T"])


def second_pass(O, readings, days, clock, read=None):
    size = {}
    for m in sorted({r["day"][:7] for r in readings}):
        x = [abs(r["fwd"] - flat(r)) for r in readings if r["day"][:7] == m and r["g"] in GROUPS and r["spot"] and not same(r, "stored")]
        size[m] = median(x) if x else None
    by = defaultdict(list)
    for r in readings:
        by[r["day"]].append(r)
    for day in sorted(by):
        clock.check()
        front, held = pickle.loads(zlib.decompress(days[day]))
        futs = {}
        if read is not None:
            f = {x["expiry_date"]: N.pairs(x["px"]) for x in read(N.FUTS.format(day=day))}
            futs = f.get(by[day][0]["e"], {}) if f and min(f) == by[day][0]["e"] else {}
        for r in by[day]:
            if not r["spot"]:
                continue
            m, S0, T, back = r["mark"], r["spot"], r["T"], math.exp(-0.065 * r["T"])
            now = [(k[0], k[1], v[m][0], v[m][1]) for k, v in front.items() if m in v and v[m][2] == m - 1]
            last = [(k[0], k[1], v[m][0], v[m][1]) for k, v in front.items() if m in v]
            todo = {"F": (r["fwd"] * back, now), "L": (S0, last), "FL": (r["fwd"] * back, last), "M": ((2 * flat(r) - r["fwd"]) * back, now)}
            if size[day[:7]] is not None:
                todo["D"] = (S0 - size[day[:7]] * back, now)
            fut = N.at(futs, m) if futs else None
            if fut is not None:
                todo["future"] = (fut * back, now)
            for s, (sp, rows) in todo.items():
                z = old_net(O, S0, sp, T, rows)
                r[s], r["drop " + s] = z[0], z[1:]
            legs = {**{k: (None, q, None) for k, q in held.items()}, **{k: v[m] for k, v in front.items() if m in v}}
            r["B"] = N.net_gamma(r["ospot"], legs, m, float(r["ospot"]) * math.exp(0.065 * T), 1.0)
    return size


# ------------------------------------------------------------------ the report
def line(name, rows, steps):
    return "%-22s %6d  %s" % (name, len(rows), "  ".join("%6.1f" % agree(rows, s) if rows and any(r.get(s) is not None for r in rows) or s == "stored" and rows else "     -" for s in steps))


def judge(readings, out):
    g = ordinary(readings)
    res, blank, weak_control = {}, [], []
    for m in WEAK_MONTHS:
        a = {s: agree(g[m], s) for s in ("stored",) + STEPS}
        for s in ("F", "L", "FL", "B", "D"):
            b = share(sum(r.get(s) is None for r in g[m]), len(g[m]))
            if b > 10:
                blank.append("%s step %s: %.1f %%" % (m, s, b))
        if a["D"] > a["stored"] - 2 + 1e-9:
            weak_control.append("%s: D %.1f, R0 %.1f" % (m, a["D"], a["stored"]))
        v = verdict(a["F"], a["B"], a["L"], a["FL"], a["stored"])
        res[m] = v
        out("%s   R0 %.1f   F %.1f   B %.1f   L %.1f   FL %.1f   D %.1f     share cured: F %.0f %%  B %.0f %%  L %.0f %%  FL %.0f %%" % (
            (m,) + tuple(a[s] for s in ("stored", "F", "B", "L", "FL", "D")) + tuple(100 * cured(a[s], a["stored"]) for s in ("F", "B", "L", "FL"))))
        out("          row %d: %s%s" % (v[0], v[1], " " + v[2] if v[2] else ""))
    if blank:
        out("BLANKS over 10 %%: %s" % "; ".join(blank))
    if weak_control:
        out("THE CONTROL DOES NOT MISS: %s" % "; ".join(weak_control))
    if blank or weak_control:
        out("\nVERDICT DX-18: NO VERDICT. L4 stays.")
        return "NO VERDICT"
    a, b = (res[m] for m in WEAK_MONTHS)
    if a[0] != b[0]:
        name = "THE MONTHS DIFFER"
        out("\nVERDICT DX-18: THE MONTHS DIFFER: %s" % "; ".join("%s %s%s" % (m, res[m][1], " " + res[m][2] if res[m][2] else "") for m in WEAK_MONTHS))
    else:
        name = a[1]
        out("\nVERDICT DX-18: %s" % name)
        short = [m for m in WEAK_MONTHS if res[m][2]]
        if short:
            name += " " + NOTE
            out("   %s: with both changes together fewer than 90 %% agree in %s" % (NOTE, " and ".join("%s (%.1f %%)" % (m, agree(g[m], "FL")) for m in short)))
    for step in sorted({res[m][3] for m in WEAK_MONTHS if res[m][3]}):
        was = [r for r in g["other ten"] if same(r, "stored")]
        turned = sum(not same(r, step) for r in was)
        harm = share(turned, len(was)) > 2 + 1e-9
        out("   harm, step %s, other ten months: %d of %d agreeing readings turn, %.2f %% (line 2 %%)%s" % (step, turned, len(was), share(turned, len(was)), ": BUT WITH HARM" if harm else ""))
        if harm:
            name += " BUT WITH HARM"
    keeps = a[0] != b[0] or a[0] > 3 or " BUT " in name
    out("   L4 %s" % ("stays." if keeps else "can be ruled on again, by the engine."))
    return name


def shown(readings, size, out):
    steps = ("stored",) + STEPS
    head = "%-22s %6s  %s" % ("", "n", "  ".join("%6s" % ("R0" if s == "stored" else s) for s in steps))
    g = ordinary(readings)
    plain = [r for x in g.values() for r in x]
    ed = [r for r in readings if r["g"] == "expiry days"]
    blocks = [("SHOWN, NO LINE. Agreement in %. ORDINARY DAYS BY MONTH", [(m, [r for r in plain if r["day"][:7] == m]) for m in MONTHS])]
    for name, rows in [(m, g[m]) for m in GROUPS]:
        dte = lambda r: (date.fromisoformat(r["e"]) - date.fromisoformat(r["day"])).days
        gap = lambda r: r["fwd"] - flat(r) if r["spot"] else 0.0
        edges = (0,) + GAPS + (10 ** 9,)
        blocks += [(name + ", CALENDAR DAYS TO EXPIRY", [("%d days" % k, [r for r in rows if dte(r) == k]) for k in sorted({dte(r) for r in rows})]),
                   (name + ", CLOCK", [("before 10:00", [r for r in rows if r["mark"] < 600]), ("from 10:00", [r for r in rows if r["mark"] >= 600])]),
                   (name + ", OUR FORWARD LESS THE 6.5 % FORWARD, POINTS, SIZE", [("%d to %s" % (a, b if b < 10 ** 9 else "more"), [r for r in rows if a <= abs(gap(r)) < b]) for a, b in zip(edges, edges[1:])]),
                   (name + ", OUR FORWARD LIES", [("above", [r for r in rows if gap(r) > 0]), ("below", [r for r in rows if gap(r) <= 0])])]
    blocks += [("EXPIRY DAYS", [(m, [r for r in ed if r["day"][:7] == m]) for m in MONTHS] + [("all", ed)]), ("1 TO 16 APRIL 2025 (SHORT_CARRY)", [("all", [r for r in readings if r["g"] == "1 to 16 April"])])]
    for title, rows in blocks:
        out("\n%s\n%s" % (title, head))
        for n, x in rows:
            if x:
                out(line(n, x, steps))
    out("\nTHE FUTURE IN PLACE OF OUR FORWARD, days on which it expires with the option, readings with a future not older than 5 minutes. The only look that does not rest on our forward")
    out("%-22s %6s  %6s  %6s  %s" % ("", "n", "R0", "F", "with the future"))
    for name, rows in [(m, g[m]) for m in GROUPS] + [("expiry days", ed)]:
        x = [r for r in rows if r.get("drop future") is not None]
        if x:
            out("%-22s %6d  %6.1f  %6.1f  %6.1f" % (name, len(x), agree(x, "stored"), agree(x, "F"), agree(x, "future")))
    out("\nCONTRACTS WITHOUT A VOLATILITY, in % of the contracts used and of their open interest; and the size of D in points")
    for m in MONTHS:
        x = [r for r in plain if r["day"][:7] == m]
        cells = []
        for s in ("R0", "F", "L", "FL", "D", "M"):
            z = [r["drop " + s] for r in x if r.get("drop " + s)]
            cells.append("%s %.1f / %.2f" % (s, share(sum(q[1] for q in z), sum(q[0] for q in z)), share(sum(q[3] for q in z), sum(q[2] for q in z))) if z else "%s -" % s)
        if x:
            out("%s   %s   size of D %s" % (m, "   ".join(cells), "%.1f" % size[m] if size.get(m) is not None else "-"))


def run(read, out=print, folder=HERE, expect=None, clock=None, first=FIRST, last=LAST):
    clock, expect = clock or Clock(), EXPECT if expect is None else expect
    clock.start()
    O, (ours, none) = old_script(), series(folder)
    out("DX-18, NIFTY front, %s to %s. Our series: files in git. Old table: hist_gamma_metrics. Started %s" % (first, last, clock.now().strftime("%d %b %Y %H:%M IST")))
    out("front rows without a clear sign of ours, not judged: %s" % "  ".join("%s %d" % (m, none[m]) for m in MONTHS))
    readings, days = first_pass(read, O, ours, out, clock, first, last)
    g = ordinary(readings)
    got = {k: (len({r["day"] for r in x}), len(x), sum(same(r, "stored") for r in x)) for k, x in g.items()}
    out("sessions, readings, same sign as stored: %s" % "   ".join("%s %d, %d, %d" % ((k,) + got[k]) for k in GROUPS))
    if got != expect:
        raise SystemExit("STOPPED: these are not the readings of the page: %s" % expect)
    out("our method on our own forward gives our stored net on all %d readings: ok" % len(readings))
    out("\nR0, THE OLD METHOD AS WRITTEN, AGAINST THE STORED FIGURE. Lines: within 0.1 %% on %.0f %%, same sign on %.1f %%" % (SAME_SHARE, SIGN_SHARE))
    ok = {}
    for k in GROUPS:
        ok[k], fig, sign = r0_holds(g[k])
        out("%-12s within 0.1 %%: %6.2f %%   same sign: %6.2f %%   no figure: %d   %s" % (k, fig, sign, sum(r["R0"] is None for r in g[k]), "holds" if ok[k] else "MISSES"))
    for m in MONTHS:
        x = [r for k in GROUPS for r in g[k] if r["day"][:7] == m]
        q = [r["old"] / r["R0"] for r in x if r["R0"]]
        if x:
            out("   %s  within 0.1 %%: %6.2f %%   same sign: %6.2f %%   stored / computed, median: %s" % ((m,) + r0_holds(x)[1:] + ("%.6g" % median(q) if q else "-",)))
    if not ok["other ten"]:
        out("\nVERDICT DX-18: NO VERDICT. The old method as written does not give the stored figures of the other ten months. The other steps are not run. L4 stays.")
        return "NO VERDICT"
    if not all(ok.values()):
        out("\nVERDICT DX-18: ANOTHER WRITER FOR THE ROWS OF %s. The other steps are not run. L4 stays." % " AND ".join(k for k in WEAK_MONTHS if not ok[k]))
        return "ANOTHER WRITER"
    size = second_pass(O, readings, days, clock, read)
    out("\nTHE STEPS, ordinary days. R0: the old stored sign against ours")
    v = judge(readings, out)
    shown(readings, size, out)
    out("\nAgreement shows what makes the two methods part, not which of them is right. ENDED %s" % clock.now().strftime("%d %b %Y %H:%M IST"))
    return v


if __name__ == "__main__":
    if sys.argv[1:] != ["run"]:
        sys.exit("say: run")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        run(gate.read, lambda t: print(t, flush=True))
        print("RUN COMPLETE")
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
