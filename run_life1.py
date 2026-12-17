#!/usr/bin/env python3
"""LIFE-1: the daily life of every CARRY-1 position. Read-only replay on stored history. DESCRIPTIVE.

S110_LIFE1. Same entries and same used weeks as CARRY-1 (run_carry1.py): per index and weekly expiry, a put credit
spread and a call credit spread entered at 10:00 with 4, 3, 2 and 1 sessions remaining, short strike nearest 0.30 own
delta, long leg 1 % of spot further out, one lot, held to 14:30 on expiry day. No hypothesis, no result word, no rule.

It prints where a position's money is made and lost (entry day, each night, each session, the parts of expiry day),
what was available at each close and what was given back, each day's extremes on 5-minute quotes, and the two legs
apart. It writes every mark, segment and day to CSV files under runtime/life1/.

Usage:  python3 run_life1.py --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import os
import sys
from collections import Counter
from datetime import time
from statistics import mean, median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import lifecycle as LF  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "LIFE1-v1"
OUT_DIR = os.path.join(ENGINE, "runtime", "life1")
SLIP = D("0.05")
METHOD = "DELTA-0.30"
SIDES = ("PUT", "CALL")
# CARRY-1's HOLD totals as printed on 17 Dec 2026 (register addendum 27). LIFE-1 rebuilds the same positions by its
# own code path; equality here is the parity check between the two (rule 0: a parity claim is a comparison).
CARRY1_HOLD = {"NIFTY": {"PUT": -22563, "CALL": -2151}, "SENSEX": {"PUT": -79461, "CALL": -46947}}
CURVE = ("EOD-4", "EOD-3", "EOD-2", "EOD-1", "EXP 10:00", "EXP 13:30", "EXP 14:15", "EXP 14:30", "EXP 15:15")
DIP, SWING, HALF = 0.10, 0.25, D("0.5")     # descriptive bins for the printout; nothing is selected by them


def r(v, w=9) -> str:
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w},.0f}"


def f(v, w=6, p=2) -> str:
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w}.{p}f}"


def avg(xs):
    xs = [float(x) for x in xs if x is not None]
    return mean(xs) if xs else None


def share(xs, cond):
    xs = [x for x in xs if x is not None]
    return (sum(1 for x in xs if cond(x)) / len(xs)) if xs else None


# ------------------------------------------------------------------ build (database reads; same entries as CARRY-1)
def build(symbol: str) -> tuple:
    import replay_situations as RS
    import run_co1_overlay as CO
    import run_pa1_premium as PA
    import run_x1_put_wall as X1
    import run_x4_x3 as X4
    small = {}

    def read(sql):
        if sql not in small:
            small[sql] = RS.psql_json(sql)
        return small[sql]
    cycles, _closed = X4.cycles_of(symbol, read)
    positions, skipped = [], Counter()
    for expiry, days in cycles:
        stop = PA.stop_ts(symbol, expiry, read)
        lot, rates, _ = X1.reference_tables(symbol, expiry, read)
        data = CO.week_data(symbol, days, expiry, RS.psql_json)
        mkt = CO.Market(expiry, stop)
        for left in PA.SESSIONS_LEFT:
            e = PA.run_entry(symbol, expiry, days, left, stop, read)
            if e["status"] != "OK":
                skipped[e["status"]] += 1
                continue
            cyc = next((c for c in data[e["day"]] if c["cycle_ts"] == e["cycle_ts"] and c["run"] is not None), None)
            if cyc is None:
                skipped["NO_ENTRY_CYCLE"] += 1
                continue
            meta = {"symbol": symbol, "week": expiry, "lot": lot, "rates": rates, "exchange": RS.EXCHANGE[symbol]}
            x = e["methods"].get(METHOD, {})
            if x.get("short") is None or x.get("status") != "OK":
                skipped[f"PUT:{x.get('status')}"] += 1
            else:
                pick = {"short": x["short"], "long": x["long"], "width": x["width"]}
                positions.append(LF.life("PUT", H.spread_legs(expiry, pick), pick, cyc, days, data, mkt.ft, meta))
            F, T = mkt.ft(cyc["run"])
            cp = C.pick_call_spread(cyc["run"]["rows"], cyc["run"]["spot"], F, T, K.TARGET_DELTA, K.WIDTH)
            if cp is None:
                skipped["CALL:NO_PICK"] += 1
            else:
                positions.append(LF.life("CALL", C.call_legs(expiry, cp), cp, cyc, days, data, mkt.ft, meta))
        del data
    return positions, skipped, len(cycles)


# ------------------------------------------------------------------ flatten
def flatten(positions: list) -> dict:
    """Rupee rows for every mark, segment and day of every usable position. Sums nothing."""
    marks, segs, days, summ = [], [], [], []
    for n, p in enumerate(positions):
        if p["status"] != "OK":
            continue
        lot, W = p["lot"], p["width"]
        key = {"pos": n, "symbol": p["symbol"], "week": p["week"], "side": p["side"], "cohort": p["cohort"],
               "short": p["short"], "long": p["long"], "width": W, "lot": lot, "credit_rs": p["credit"] * lot}
        prev = None
        spot0 = p["marks"][0]["spot"]
        for m in p["marks"]:
            cum, legs = LF.cumulative(p, m), LF.leg_pnl(p, m)
            row = dict(key, label=m["label"], kind=m["kind"], ts=m["ts"], left=m["left"], why=m["why"],
                       cost_to_close=m["L"], cum_rs=None if cum is None else cum * lot,
                       incr_rs=None if cum is None or prev is None else (cum - prev) * lot,
                       net_rs=LF.net_if_closed(p, m, SLIP),
                       short_rs=None if legs is None else legs["short"] * lot, long_rs=None if legs is None else legs["long"] * lot)
            if m["L"] is not None:
                row.update(short_bid=m["short_bid"], short_ask=m["short_ask"], long_bid=m["long_bid"], long_ask=m["long_ask"],
                           spot=m["spot"], spot_chg=m["spot"] / spot0 - 1, dist=m["dist"], short_delta=m["short_delta"],
                           atm_vol=m["atm_vol"], l_over_w=float(m["L"] / W), intrinsic=m["intrinsic"], time_value=m["time_value"])
                prev = cum
            marks.append(row)
        for s in LF.segments(p):
            a = s["attr"]
            segs.append(dict(key, type=s["type"], frm=s["from"], to=s["to"], left=s["left"], day=s["day"],
                             rs=None if s["gain"] is None else s["gain"] * lot,
                             **{k: (None if a is None else a[k] * lot) for k in ("spot", "time", "vol", "other")}))
        for d in p["days"]:
            if d["start"] is None:
                continue
            days.append(dict(key, day=d["day"], left=d["left"], n=d["n"], start=d["start"], end=d["end"], best=d["best"],
                             worst=d["worst"], best_ts=d["best_ts"], worst_ts=d["worst_ts"],
                             gain_w=float((d["start"] - d["end"]) / W), adverse_w=float((d["worst"] - d["start"]) / W),
                             fav_w=float((d["start"] - d["best"]) / W), swing_w=float((d["worst"] - d["best"]) / W),
                             dip_w=float((d["worst"] - max(d["start"], d["end"])) / W)))
        pk, rc = LF.peaks(p, SLIP), LF.reconcile(p)
        end = LF.by_label(p, LF.PLANNED)
        summ.append(dict(key, **pk, entry_spread_rs=LF.entry_spread(p) * lot, credit_w=float(p["credit"] / W),
                         gross_rs=None if end is None or end["L"] is None else (p["credit"] - end["L"]) * lot,
                         reconciles=None if rc is None else rc["lines"] == rc["credit_minus_cost"]))
    return {"marks": marks, "segs": segs, "days": days, "summ": summ}


def write_csv(path: str, rows: list) -> None:
    cols = []
    for row in rows:
        for k in row:
            if k not in cols:
                cols.append(k)
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for row in rows:
            w.writerow({k: ("" if v is None else v) for k, v in row.items()})


# ------------------------------------------------------------------ the printed tables
def report(symbol: str, positions: list, skipped: Counter, weeks: int, flat: dict) -> dict:
    summ, marks, segs, days = flat["summ"], flat["marks"], flat["segs"], flat["days"]
    out = {}
    print(f"{VERSION} {symbol}: {weeks} weeks, {len(summ)} positions with an entry quote "
          f"(not built: {dict(skipped)}; no entry quote: {sum(p['status'] != 'OK' for p in positions)}).")
    print("DESCRIPTIVE. Used weeks, overlapping positions. Rupees, one lot. Nothing here is a rule.")

    print("\nA. The trade at entry and what holding to 14:30 on expiry day delivered (after costs)")
    print("   side  entered with   n | credit Rs  credit/width | mean result  share won     worst      total")
    parity = {}
    for side in SIDES:
        for cohort in (4, 3, 2, 1, None):
            g = [s for s in summ if s["side"] == side and (cohort is None or s["cohort"] == cohort)]
            fin = [s["final"] for s in g if s["final"] is not None]
            if not g:
                continue
            tot = sum(fin) if fin else None
            print(f"   {side:<5} {('ALL' if cohort is None else str(cohort) + ' left'):<12} {len(g):>3} | {r(avg(s['credit_rs'] for s in g))} {f(avg(s['credit_w'] for s in g), 12, 3)}"
                  f" | {r(avg(fin), 11)} {f(share(fin, lambda v: v > 0), 9)} {r(min(fin, default=None))} {r(tot, 10)}")
            if cohort is None:
                parity[side] = None if tot is None else int(round(float(tot)))
    want = CARRY1_HOLD.get(symbol, {})
    ok = all(parity.get(s) == want.get(s) for s in SIDES)
    out["parity"] = {"life1": parity, "carry1": want, "equal": ok}
    print(f"   PARITY WITH CARRY-1 HOLD: {'EQUAL' if ok else 'NOT EQUAL'} (LIFE-1 {parity}; CARRY-1 {want})")

    print("\nB. The life curve: mean result if closed at that mark, after costs (second line: share of positions ahead)")
    print("   side  entered with " + " ".join(f"{c:>9}" for c in CURVE))
    for side in SIDES:
        for cohort in (4, 3, 2, 1):
            g = [m for m in marks if m["side"] == side and m["cohort"] == cohort]
            if not g:
                continue
            vals = {c: [m["net_rs"] for m in g if m["label"] == c and m["net_rs"] is not None] for c in CURVE}
            print(f"   {side:<5} {cohort} left       " + " ".join(r(avg(vals[c])) if vals[c] else f"{'':>9}" for c in CURVE))
            print(f"   {'':<5} {'':<12} " + " ".join(f(share(vals[c], lambda v: v > 0), 9) if vals[c] else f"{'':>9}" for c in CURVE))

    print("\nC. Where the money was made and lost (before costs; spot / time / volatility / other is a model explanation)")
    print("   side  part of life                    n unknown |     total      mean  share+ |      spot      time       vol     other  (n)")
    out["money"] = {}
    for side in SIDES:
        g = [s for s in summ if s["side"] == side]
        es = [s["entry_spread_rs"] for s in g]
        print(f"   {side:<5} {'ENTRY SPREAD':<30} {len(es):>3} {0:>7} | {r(sum(es))} {r(avg(es))} {f(None)} |")
        mine = [s for s in segs if s["side"] == side]
        rows = [(t, [s for s in mine if s["type"] == t]) for t in LF.SEGMENT_TYPES]
        for t, lo in (("OVERNIGHT", None), ("SESSION", None)):
            for left in (4, 3, 2, 1):
                sub = [s for s in mine if s["type"] == t and s["left"] == left]
                if sub:
                    rows.append((f"  {t.lower()} after {left}-left close" if t == "OVERNIGHT" else f"  session with {left} left", sub))
        for name, sub in rows:
            known = [s for s in sub if s["rs"] is not None]
            at = [s for s in known if s["spot"] is not None]
            if not sub:
                continue
            tot = sum(s["rs"] for s in known) if known else None
            out["money"][f"{side}:{name.strip()}"] = None if tot is None else float(tot)
            print(f"   {side:<5} {name:<30} {len(known):>3} {len(sub) - len(known):>7} | {r(tot)} {r(avg(s['rs'] for s in known))} {f(share([s['rs'] for s in known], lambda v: v > 0))} |"
                  f" {r(sum(s['spot'] for s in at) if at else None)} {r(sum(s['time'] for s in at) if at else None)} {r(sum(s['vol'] for s in at) if at else None)} {r(sum(s['other'] for s in at) if at else None)}  ({len(at)})")
        gross = [s["gross_rs"] for s in g if s["gross_rs"] is not None]
        net = [s["final"] for s in g if s["final"] is not None]
        bad = sum(1 for s in g if s["reconciles"] is False)
        gaps = sum(1 for s in g if s["reconciles"] is None)
        print(f"   {side:<5} {'GROSS to 14:30':<30} {len(gross):>3} {len(g) - len(gross):>7} | {r(sum(gross) if gross else None)}")
        print(f"   {side:<5} {'COSTS (in and out)':<30} {len(net):>3} {'':>7} | {r((sum(net) - sum(gross)) if net and len(net) == len(gross) else None)}")
        print(f"   {side:<5} {'NET to 14:30':<30} {len(net):>3} {'':>7} | {r(sum(net) if net else None)}   lines do not add up: {bad}; positions with a gap: {gaps}")
        out[f"reconcile_bad_{side}"] = bad

    print("\nD. What was available at a close before expiry day, and what was given back (after costs)")
    print("   side  entered with   n | ahead at some close  mean best close  mean final  given back (minus: gained more after) | ended in loss  of those: were ahead  ahead by half the credit | best close was at")
    for side in SIDES:
        for cohort in (4, 3, 2, 1, None):
            g = [s for s in summ if s["side"] == side and (cohort is None or s["cohort"] == cohort) and s["peak_eod"] is not None and s["final"] is not None]
            if not g:
                continue
            lose = [s for s in g if s["final"] < 0]
            where = Counter(s["peak_label"] for s in g)
            print(f"   {side:<5} {('ALL' if cohort is None else str(cohort) + ' left'):<12} {len(g):>3} | {sum(1 for s in g if s['ever_ahead']):>19} {r(avg(s['peak_eod'] for s in g), 16)} {r(avg(s['final'] for s in g), 11)} {r(avg(s['giveback'] for s in g), 16)}"
                  f" | {len(lose):>13} {sum(1 for s in lose if s['peak_eod'] > 0):>20} {sum(1 for s in lose if s['peak_eod'] >= HALF * s['credit_rs']):>25} | "
                  + ", ".join(f"{k} {v}" for k, v in sorted(where.items())))

    print(f"\nE. Inside the day, on 5-minute quotes (share of width; 'dip' = worst point at least {DIP:.0%} of width worse than both the day's start and end)")
    print("   side  day               n | mean day gain  mean worst vs start  mean best vs start | days with a dip  days swinging over 25 % of width")
    for side in SIDES:
        for name, cond in (("before expiry day", lambda d: d["left"] > 0), ("expiry day to 14:30", lambda d: d["left"] == 0)):
            g = [d for d in days if d["side"] == side and cond(d)]
            if g:
                print(f"   {side:<5} {name:<19} {len(g):>3} | {f(avg(d['gain_w'] for d in g), 13, 3)} {f(avg(d['adverse_w'] for d in g), 20, 3)} {f(avg(d['fav_w'] for d in g), 19, 3)}"
                      f" | {sum(1 for d in g if d['dip_w'] >= DIP):>15} {sum(1 for d in g if d['swing_w'] >= SWING):>33}")

    print("\nF. The two legs apart (sold leg + bought leg = the position, exactly)")
    print("   side  mark          n | mean sold leg  mean bought leg  bought leg in profit | losing positions  their sold-leg loss  their bought-leg gain  share covered")
    for side in SIDES:
        for label in ("EOD-1", "EXP 10:00", "EXP 14:30"):
            g = [m for m in marks if m["side"] == side and m["label"] == label and m["cum_rs"] is not None]
            if not g:
                continue
            lose = [m for m in g if m["cum_rs"] < 0]
            sl, lg = sum(m["short_rs"] for m in lose), sum(m["long_rs"] for m in lose)
            print(f"   {side:<5} {label:<11} {len(g):>3} | {r(avg(m['short_rs'] for m in g), 13)} {r(avg(m['long_rs'] for m in g), 16)} {sum(1 for m in g if m['long_rs'] > 0):>21}"
                  f" | {len(lose):>16} {r(sl, 20)} {r(lg, 22)} {f((float(lg) / -float(sl)) if lose and sl < 0 else None, 14)}")

    print("\nG. State at each mark (means): cost to close over width, short-strike delta, distance of short strike from spot, at-the-money volatility, absolute spot change since entry")
    print("   side  mark          n |  cost/width  delta  distance %  atm vol  |spot chg| %  time value share")
    for side in SIDES:
        for label in ("ENTRY",) + CURVE:
            g = [m for m in marks if m["side"] == side and m["label"] == label and m["cum_rs"] is not None]
            if g:
                tv = [m["time_value"] / float(m["cost_to_close"]) for m in g if m["cost_to_close"]]
                print(f"   {side:<5} {label:<11} {len(g):>3} | {f(avg(m['l_over_w'] for m in g), 11, 3)} {f(avg(m['short_delta'] for m in g), 6)} {f(avg(m['dist'] * 100 for m in g), 11)} {f(avg(m['atm_vol'] for m in g), 8, 3)}"
                      f" {f(avg(abs(m['spot_chg']) * 100 for m in g), 13)} {f(avg(tv), 17)}")

    print("\nH. By expiry week (after costs; 'best close' = sum over positions of the best result available at a close before expiry day)")
    print("   week        puts     calls      both | best close   given back")
    for wk in sorted({s["week"] for s in summ}):
        g = [s for s in summ if s["week"] == wk and s["final"] is not None]
        pk = [s for s in g if s["peak_eod"] is not None]
        tot = sum(s["final"] for s in g)
        print(f"   {wk} {r(sum(s['final'] for s in g if s['side'] == 'PUT'))} {r(sum(s['final'] for s in g if s['side'] == 'CALL'))} {r(tot)} | {r(sum(s['peak_eod'] for s in pk), 10)} {r(sum(s['giveback'] for s in pk), 12)}")
    print("\nI. If every position had been closed at one fixed mark instead (after costs; compared with 14:30 on positions that have both marks)")
    print("   side  close at       n |     total      mean  worst week | against 14:30  without its biggest week  weeks better of weeks")
    out["exit"] = {}
    for side in SIDES + ("BOTH",):
        mine = [m for m in marks if side == "BOTH" or m["side"] == side]
        base = {m["pos"]: m["net_rs"] for m in mine if m["label"] == LF.PLANNED and m["net_rs"] is not None}
        for label in ("EOD-1", "EXP 10:00", "EXP 13:30", "EXP 14:15", "EXP 14:30", "EXP 15:15"):
            g = [m for m in mine if m["label"] == label and m["net_rs"] is not None]
            if not g:
                continue
            wk, dw = {}, {}
            for m in g:
                wk[m["week"]] = wk.get(m["week"], 0) + m["net_rs"]
                if m["pos"] in base:
                    dw[m["week"]] = dw.get(m["week"], 0) + m["net_rs"] - base[m["pos"]]
            diff = sum(dw.values()) if dw else None
            big = max(dw.values(), key=abs) if dw else None
            tot = sum(m["net_rs"] for m in g)
            out["exit"][f"{side}:{label}"] = float(tot)
            print(f"   {side:<5} {label:<11} {len(g):>4} | {r(tot)} {r(avg(m['net_rs'] for m in g))} {r(min(wk.values()), 11)} | {r(diff, 13)} {r(None if diff is None else diff - big, 24)}"
                  f" {sum(1 for v in dw.values() if v > 0):>13} of {len(dw)}")
    unknown = Counter((m["label"], m["why"]) for m in marks if m["why"])
    print(f"\nmarks with no usable quote or no run: {dict(unknown) if unknown else 'none'}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    a = ap.parse_args()
    positions, skipped, weeks = build(a.symbol)
    flat = flatten(positions)
    os.makedirs(OUT_DIR, exist_ok=True)
    for name in ("marks", "segs", "days", "summ"):
        write_csv(os.path.join(OUT_DIR, f"LIFE1-{a.symbol}-{name}.csv"), flat[name])
    out = report(a.symbol, positions, skipped, weeks, flat)
    print(f"\nwritten {OUT_DIR}{os.sep}LIFE1-{a.symbol}-marks.csv, -segs.csv, -days.csv, -summ.csv")
    return 0 if out["parity"]["equal"] and not any(out.get(f"reconcile_bad_{s}") for s in SIDES) else 1


if __name__ == "__main__":
    sys.exit(main())
