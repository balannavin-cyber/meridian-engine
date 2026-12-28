#!/usr/bin/env python3
"""MR-DATA step 5: the checks of a built month, before any load (proposal of 28 Dec 2026, section 4). Box, read-only. Nothing is written.

  ( ulimit -v 700000; nice -n 10 python3 -B docs/research/data/data1_build_check.py 2025-06 FIRST.csv.gz SECOND.csv.gz )

A1  every session has 71 marks x 2 expiries; a mark without a row is named. No row twice
A2  the two files are the same, byte for byte, and carry the sha256 of the code that is here
A4  open interest of each side at 10:00 and 15:00 of every session, both expiries, by another road: the database itself picks each leg's last bar before
    the mark (and the day's last), one query a day; ten sessions are carried by six lines of their own. Equal to the unit, or A4 fails
B   THE SAME CODE ON FYERS' BARS, 16 to 20 June 2025 (part B1, in data1_overlap_bars): the file's rows against the rows the builder makes from Fyers. Lines are
    those of the accepted gates. Front and next apart. Figures that rest on open interest are judged only where Fyers had the contract in the session before:
    so not 16 June, and not a contract's first pulled day. Volatility, which needs none, is judged on the same rows, so that one set is judged.
    walls 98 % (on a near-tie either tied strike: its open interest at Fyers is 98 % or more of the leader's); max pain 95 % and never over one strike away;
    open-interest change within 0.6 % of the side, 95 %, from 10:00; gross median 5 % and 90 % within 10 %; pin 95 % (either tied strike, 95 %); top share median
    1 point; net within 2.5 % of gross (5.0 % on the expiry day), 95 %; DEX net within 3 % of gross, 95 %, without the expiring contract on its expiry day
    (G4); ATM IV median 2 % and within 5 % on 95 %; skew and front less next median 0.5 points, skew without the expiring contract on its expiry day (G5)
    A figure, or a run, that only one side has fails the check. A miss stops the step; no line is moved
C   reported: for each series the engine's coverage (present on 90 % of runs on 90 % of days = usable); how often each label and blank fires; for EVERY THIN
    blank its day, time and expiry (engine, 28 Dec); carried open interest
D   shown: our net beside hist_gamma_metrics, one bar a minute, another method and unit
"""
import csv
import gzip
import os
import sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from statistics import median

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import data1_build as B  # noqa: E402
from data1_g3_own import day_bars  # noqa: E402

FYERS = [date(2025, 6, d) for d in (16, 17, 18, 19, 20)]
ROAD = ("select expiry_date::text as expiry_date, option_type, strike::text as strike, "
        "(array_agg(oi order by bar_ts desc) filter (where bar_ts < '{day} 10:00+00'))[1]::text as q10, (array_agg(oi order by bar_ts desc) filter (where bar_ts < '{day} 15:00+00'))[1]::text as q15, "
        "(array_agg(oi order by bar_ts desc))[1]::text as qend from public.hist_option_bars_1m where instrument_id = (select id from public.instruments where symbol = '{sym}') and trade_date = date '{day}' "
        "and bar_ts >= '{day} 09:15+00' and bar_ts < '{day} 15:30+00' and expiry_date between date '{day}' and date '{day}' + 32 group by 1, 2, 3")
OLDNET = ("select string_agg((extract(epoch from bar_ts)::bigint % 86400 / 60)::text || '|' || net_gex::text, ' ' order by bar_ts) as px from public.hist_gamma_metrics "
          "where symbol = '{sym}' and trade_date = date '{day}' and net_gex is not null")
SERIES = [("open interest", "call_oi", (1, 2), 560), ("open-interest change", "call_oi_chg", (1, 2), 600), ("max pain", "max_pain", (1, 2), 560), ("walls", "put_wall call_wall", (1, 2), 560), ("walls to the stop", "put_wall_stop call_wall_stop", (1,), 560),
          ("gross, pin, top share", "gross_band_cr pin_strike", (1,), 560), ("net gamma", "net_cr", (1,), 560), ("net sign", "net_sign", (1,), 560), ("DEX", "dex_net_cr", (1, 2), 560), ("ATM IV", "atm_iv", (1, 2), 560), ("skew, put side", "skew_put", (1, 2), 560),
          ("skew, call side", "skew_call", (1, 2), 560), ("front less next", "front_less_next", (1,), 560), ("expected move", "exp_move_pts", (1, 2), 560)]


def load(path):
    with gzip.open(path, "rt", newline="") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["mark"] = (int(r["ts"][11:13]) * 60 + int(r["ts"][14:16]) + 330)
        r["lab"] = set(r["labels"].strip("{}").split(",")) - {""}
    return rows


def num(r, c):
    v = r.get(c)
    return None if v is None or v == "" else float(v)


def part_a(rows, first, second, out):
    days, key = sorted({r["trade_date"] for r in rows}), Counter((r["trade_date"], r["mark"], r["expiry_rank"]) for r in rows)
    miss = ["%s %02d:%02d rank %s" % (d, m // 60, m % 60, k) for d in days for m in B.MARKS for k in "12" if (d, m, k) not in key]
    twice = [k for k, n in key.items() if n > 1]
    out("A1  sessions %d  rows %d of %d  twice %d  without a row %d   %s" % (len(days), len(rows), len(days) * 2 * len(B.MARKS), len(twice), len(miss), "ok" if not twice and len(rows) + len(miss) == len(days) * 2 * len(B.MARKS) else "FAIL"))
    for x in miss:
        out("      no row: %s" % x)
    with open(first, "rb") as f, open(second, "rb") as g:
        same = f.read() == g.read()
    code = {r["code_sha256"] for r in rows} == {B.code_sha()}
    out("A2  the two files are %s; the code is %s   %s" % ("the same" if same else "DIFFERENT", "the one here" if code else "NOT the one here", "ok" if same and code else "FAIL"))
    return not twice and same and code


def part_a4(read, rows, sym, out):
    want = {(r["trade_date"], r["expiry_date"], r["mark"]): (int(r["call_oi"]), int(r["put_oi"])) for r in rows if r["mark"] in (600, 900)}
    days = sorted({r["trade_date"] for r in rows})
    d, seen, held, bad, n = date.fromisoformat(days[0]) - timedelta(30), [], {}, [], 0
    while d <= date.fromisoformat(days[-1]):
        got = read(ROAD.format(sym=sym, day=d)) if d.weekday() < 5 else []
        if got:
            x = d.isoformat()
            for (dd, e, m), (c, p) in want.items():
                if dd == x:
                    q, tot = {(g["option_type"], float(g["strike"])): g["q10" if m == 600 else "q15"] for g in got if g["expiry_date"] == e}, {"CE": 0, "PE": 0}
                    for k in {k[1:] for k in held if k[0] == e} | set(q):
                        o = q.get(k) if q.get(k) is not None else held[(e,) + k][0] if (e,) + k in held and held[(e,) + k][1] in seen[-10:] else 0
                        tot[k[0]] += int(float(o))
                    n += 1
                    if (tot["CE"], tot["PE"]) != (c, p):
                        bad.append("%s %02d:00 %s: file %d / %d, database %d / %d" % (x, m // 60, e, c, p, tot["CE"], tot["PE"]))
            held.update({(g["expiry_date"], g["option_type"], float(g["strike"])): (g["qend"], x) for g in got})
            seen.append(x)
        d += timedelta(1)
    out("A4  open interest by another road: %d of %d readings equal to the unit   %s" % (n - len(bad), len(want), "ok" if not bad and n == len(want) else "FAIL"))
    for x in bad[:20]:
        out("      %s" % x)
    return not bad and n == len(want)


def fyers_rows(read, sym, days):
    """The builder on Fyers' bars; and the legs' open interest and prices, for the tie rules."""
    carry, out, legs = B.Carry(), {}, {}
    for d in days:
        at = day_bars(read, d, sym)
        old, seen = carry.now()
        rows, _ = B.day_rows(d, {k: {m: v for m, v in x.items() if m <= 910} for k, x in at.items()}, old, seen, B.spot_day(read, sym, d), "fyers_chain_bars_1m", "hist_spot_bars_1m", "-", sym)
        for r in rows:
            m = int((r["ts"].hour * 60 + r["ts"].minute) + 330)
            out[(d.isoformat(), r["expiry_date"], m)] = dict(r, judged=r["expiry_date"] in seen)
            e = r["expiry_date"]
            legs[(d.isoformat(), e, m)] = {**{k[1:]: (None, q, None) for k, (q, _) in old.items() if k[0] == e}, **{k[1:]: x[m] for k, x in at.items() if k[0] == e and m in x}}
        carry.close(d, {k: (x[max(x)][1], x[max(x)][2] or 929) for k, x in at.items() if x})
    return out, legs


def part_b(read, rows, sym, out, days=FYERS):
    fy, legs = fyers_rows(read, sym, days)
    ours = {(r["trade_date"], r["expiry_date"], r["mark"]): r for r in rows}
    got, miss = {1: defaultdict(list), 2: defaultdict(list)}, []
    for k, f in sorted(fy.items()):
        o, rank, last_day = ours.get(k), f["expiry_rank"], k[0] == k[1]
        if not f["judged"]:
            continue
        g = got[rank]
        if o is None or int(o["expiry_rank"]) != rank:
            miss.append("%s %02d:%02d %s" % (k[0], k[2] // 60, k[2] % 60, k[1]))
            continue
        oi = {s: {a: q or 0 for (a, t), (_, q, _) in legs[k].items() if t == s} for s in ("CE", "PE")}
        def both(c):
            a, b = num(o, c), f[c]
            if (a is None) != (b is None):
                g["lone " + c].append(k)
            return (a, float(b)) if a is not None and b is not None else None
        w = [both("put_wall"), both("call_wall")]
        if all(w):
            g["walls"].append(all(a == b or oi[s].get(a, 0) >= B.WALL_TIE * oi[s].get(b, 0) > 0 for (a, b), s in zip(w, ("PE", "CE"))))
        a, b = both("max_pain")
        K = sorted(set(oi["CE"]) | set(oi["PE"]))
        g["max pain"].append(abs(K.index(a) - K.index(b)) if a in K else 99)
        if k[2] >= 600:
            for c, s in (("call_oi_chg", "call_oi"), ("put_oi_chg", "put_oi")):
                y = both(c)
                if y:
                    g["change"].append(abs(y[0] - y[1]) <= 0.006 * f[s])
        y = both("atm_iv")
        if y:
            g["ATM IV"].append(100 * abs(y[0] / y[1] - 1))
        for c, name in (("skew_put", "skew, put"), ("skew_call", "skew, call")):
            y = both(c) if not last_day else None
            if y:
                g[name].append(abs(y[0] - y[1]))
        y = both("dex_net_cr") if not last_day else None
        if y:
            g["DEX"].append(100 * abs(y[0] - y[1]) / f["dex_gross_cr"])
        if rank == 1:
            y = both("front_less_next")
            if y:
                g["front less next"].append(abs(y[0] - y[1]))
            y, n, t, p = both("gross_band_cr"), both("net_cr"), both("gross_top_share"), both("pin_strike")
            if y:
                g["gross"].append(100 * abs(y[0] / y[1] - 1))
                g["net"].append(100 * abs(n[0] - n[1]) / y[1] <= (5.0 if last_day else 2.5))
                g["top share"].append(100 * abs(t[0] - t[1]))
                ok = p[0] == p[1]
                if not ok and "NEAR_TIE" in f["labels"]:
                    s = B.S.solve_mark(f["spot"], legs[k], k[2])
                    ok = B.S.pin(B.gross_rows(f["spot"], legs[k], s))[1] == p[0]
                g["pin"].append(ok)
    asked = {k[:2]: f["expiry_rank"] for k, f in fy.items() if f["judged"]}
    lack = ["%s %02d:%02d %s" % (k[0], k[2] // 60, k[2] % 60, k[1]) for k in sorted(ours) if k[:2] in asked and k not in fy]
    share = lambda x: 100.0 * sum(x) / len(x)
    inside = lambda x, w: 100.0 * sum(v <= w for v in x) / len(x)
    lines = {"walls": lambda x: (share(x) >= 98, "same %.2f %% (98)" % share(x)), "max pain": lambda x: (share([v == 0 for v in x]) >= 95 and max(x) <= 1, "same %.2f %% (95), furthest %d strikes (1)" % (share([v == 0 for v in x]), max(x))),
             "change": lambda x: (share(x) >= 95, "within 0.6 %%: %.2f %% (95)" % share(x)), "gross": lambda x: (median(x) <= 5 and inside(x, 10) >= 90, "median %.3f %% (5), within 10 %%: %.2f %% (90)" % (median(x), inside(x, 10))),
             "pin": lambda x: (share(x) >= 95, "same %.2f %% (95)" % share(x)), "top share": lambda x: (median(x) <= 1, "median %.3f points (1)" % median(x)), "net": lambda x: (share(x) >= 95, "inside %.2f %% (95)" % share(x)),
             "DEX": lambda x: (inside(x, 3) >= 95, "within 3 %%: %.2f %% (95), median %.3f" % (inside(x, 3), median(x))), "ATM IV": lambda x: (median(x) <= 2 and inside(x, 5) >= 95, "median %.3f %% (2), within 5 %%: %.2f %% (95)" % (median(x), inside(x, 5)))}
    lines.update({k: lambda x: (median(x) <= 0.5, "median %.3f points (0.5)" % median(x)) for k in ("skew, put", "skew, call", "front less next")})
    good = not miss and not lack
    out("\nB   THE SAME CODE ON FYERS' BARS, %s to %s. Runs judged: front %d, next %d. Runs the file lacks: %d. Runs Fyers lacks: %d" % (days[0], days[-1], len(got[1]["max pain"]), len(got[2]["max pain"]), len(miss), len(lack)))
    for x in (miss + lack)[:20]:
        out("      only one side has the run: %s" % x)
    for rank in (1, 2):
        for name, fn in lines.items():
            if rank == 2 and name in ("gross", "net", "pin", "top share", "front less next"):
                continue
            x = got[rank][name]
            ok, words = fn(x) if x else (False, "NOTHING TO JUDGE")
            good &= ok
            out("B   %-5s %-16s %5d  %-62s %s" % ("front" if rank == 1 else "next", name, len(x), words, "ok" if ok else "FAIL"))
        for name in sorted(got[rank]):
            if name.startswith("lone "):
                x = got[rank][name]
                good = False
                out("B   %-5s only one side has %s on %d runs, first %s %02d:%02d   FAIL" % ("front" if rank == 1 else "next", name[5:], len(x), x[0][0], x[0][2] // 60, x[0][2] % 60))
    return good


def part_c(rows, out):
    out("\nC   COVERAGE. usable = the reading exists on 90 % of runs on 90 % of days. Open-interest change: runs from 10:00. Walls to the stop: expiry days only")
    for name, cols, ranks, start in SERIES:
        for rank in ranks:
            by = defaultdict(list)
            for r in rows:
                if int(r["expiry_rank"]) == rank and r["mark"] >= start and (name != "walls to the stop" or r["trade_date"] == r["expiry_date"]):
                    by[r["trade_date"]].append(all(r[c] != "" for c in cols.split()))
            n, full = sum(len(x) for x in by.values()), sum(sum(x) >= 0.9 * len(x) for x in by.values())
            if n:
                out("C   %-22s %-5s  runs %5d of %5d  %6.2f %%   days %2d of %2d   %s" % (name, "front" if rank == 1 else "next", sum(sum(x) for x in by.values()), n, 100.0 * sum(sum(x) for x in by.values()) / n, full, len(by),
                                                                                        "usable" if full >= 0.9 * len(by) else "NOT USABLE, thin"))
    groups = [(rank, xd, half) for rank in (1, 2) for xd in (False, True) for half in ("before", "from")]
    size, hit = Counter(), Counter()
    for r in rows:
        g = (int(r["expiry_rank"]), r["trade_date"] == r["expiry_date"], "before" if r["mark"] < 600 else "from")
        size[g] += 1
        for l in r["lab"]:
            hit[(g, l)] += 1
        if r["wall_stop_status"]:
            hit[(g, "stop walls: " + r["wall_stop_status"])] += 1
    groups = [g for g in groups if size[g]]
    out("\nC   LABELS, rows that carry each\n    %-34s%s" % ("", "".join("%-20s" % ("%s%s, %s 10" % ("front" if g[0] == 1 else "next", " expiry" if g[1] else "", g[2])) for g in groups)))
    out("    %-34s%s" % ("rows", "".join("%-20d" % size[g] for g in groups)))
    for l in list(B.LABELS) + sorted({k[1] for k in hit if k[1].startswith("stop")}):
        out("    %-34s%s" % (l, "".join("%-20s" % ("%d (%.1f %%)" % (hit[(g, l)], 100.0 * hit[(g, l)] / size[g])) for g in groups)))
    thin = [r for r in rows if r["solve_status"] != "OK"]
    out("\nC   EVERY THIN BLANK: %d" % len(thin))
    by = defaultdict(list)
    for r in thin:
        by[(r["trade_date"], r["expiry_date"], r["solve_status"])].append("%02d:%02d" % (r["mark"] // 60, r["mark"] % 60))
    for (d, e, s), t in sorted(by.items()):
        out("    %s  expiry %s  %-8s  %s" % (d, e, s, " ".join(t)))
    for rank in (1, 2):
        x = [num(r, "carried_oi_pct") for r in rows if int(r["expiry_rank"]) == rank]
        out("C   carried open interest, %-5s  median %.3f %%  largest %.3f %%   oldest %s" % ("front" if rank == 1 else "next", median(x), max(x), min((r["oldest_carry_date"] for r in rows if int(r["expiry_rank"]) == rank and r["oldest_carry_date"]), default="-")))


def part_d(read, rows, sym, out):
    out("\nD   OUR NET BESIDE hist_gamma_metrics (another method and unit; no line)")
    all_n = all_s = 0
    for d in sorted({r["trade_date"] for r in rows}):
        old = {int(m): float(v) for m, v in (x.split("|") for x in ((read(OLDNET.format(sym=sym, day=d)) or [{}])[0].get("px") or "").split())}
        x = [(int(r["net_sign"]), old[r["mark"] - 1]) for r in rows if r["trade_date"] == d and r["expiry_rank"] == "1" and r["net_sign"] and r["mark"] - 1 in old]
        s = sum((a > 0) == (b > 0) for a, b in x)
        all_n, all_s = all_n + len(x), all_s + s
        out("D   %s  readings with a sign of ours and an old value: %2d   same sign %2d" % (d, len(x), s))
    out("D   all  %d of %d the same sign%s" % (all_s, all_n, ", %.1f %%" % (100.0 * all_s / all_n) if all_n else ""))


def main(read, month, first, second, out=print):
    sym, rows = B.MONTHS[month][0], load(first)
    out("SCOPE: %s, %s, %d rows. File sha256s are printed by the builder." % (sym, month, len(rows)))
    a = part_a(rows, first, second, out)
    b = part_b(read, rows, sym, out)
    part_c(rows, out)
    part_d(read, rows, sym, out)
    out("")
    a4 = part_a4(read, rows, sym, out)
    out("CHECKS  A1, A2 %s   A4 %s   B %s   %s" % ("ok" if a else "FAIL", "ok" if a4 else "FAIL", "ok" if b else "FAIL", "ALL HOLD: to the engine" if a and a4 and b else "THE STEP STOPS: to the engine, no line is moved"))
    return a and a4 and b


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit("give the month and the two files")
    from replay_situations import psql_json
    import run_chain_store as CS
    gate = CS.Gate(psql_json)
    try:
        sys.exit(0 if main(gate.read, *sys.argv[1:], out=lambda t: print(t, flush=True)) else 1)
    except CS.Stop as ex:
        print("STOPPED: %s" % ex)
        sys.exit(3)
