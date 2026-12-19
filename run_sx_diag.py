#!/usr/bin/env python3
"""SX-DIAG: where the SENSEX difference lies, and what the losing positions showed first. File only. EXPLORATORY.

The frozen definition is docs/research/s110/meridian_trade_SXDIAG_sensex_diagnosis_v0.2_FOR_FREEZE_2026-12-19.md
(frozen by the operator 2026-12-19 13:43 IST). This file measures what that text lists and labels by its section 4.
It reads the stored baseline positions (S1-paths), the v2 evidence sheets, the registered ENTRY-1 classification and
the margin history. It reads nothing from the database, simulates no new exit and changes no rule.

Every position is the baseline's own, managed as in ENTRY-1: 2 x stop, 13:30 expiry-day close ("stopped arm"), beside
the same position with no stop and the same 13:30 close ("no-stop arm").

  executable   the sold leg at its bid to open and its ask to close; the bought leg the reverse
  booked       executable, less one tick a leg, less charges: the result used everywhere else in S110
  MFE / MAE    best / worst booked result the position showed at any 5-minute checkpoint while open

  python3 run_sx_diag.py
"""
from __future__ import annotations

import csv
import json
import os
import sys
from datetime import date, datetime
from decimal import Decimal
from statistics import median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_s1 as R  # noqa: E402
import run_s2a as S2  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402

VERSION = "SX-DIAG-v1.1 (definition v0.2)"
DEFINITION_SHA256 = "09dae96b99ab183b997b517c0d7f7d99ac706ed49b2a3d1ee72cc3f4bcd5ec01"
MIN_N = 8                         # section 4: fewer positions behind a figure in either index -> insufficient evidence
MAX_UNDEFINED = 0.25              # ... or the figure undefined for more than a quarter of what it should cover
BANDS = (0.25, 0.50, 0.75, 0.90)  # descriptive only; not exit rules
ZERO = Decimal(0)
TICK = Decimal("0.05")


def fnum(v):
    return None if v is None else float(v)


# ------------------------------------------------------------------ one position
def facts(p: dict, rates: dict, margin_days=None) -> dict:
    legs = R.legs_of(p)
    cyc = ST.cycles_from(legs, p["path"])
    entry = datetime.fromisoformat(p["entry_ts"])
    xd = date.fromisoformat(p["expiry_day"])

    def at(d, hm):
        return datetime(d.year, d.month, d.day, hm[0], hm[1], tzinfo=entry.tzinfo)
    args = (legs, cyc, entry, at(entry.date(), R.ENTRY_UNTIL), at(xd, S2.EXITS["S2a"]), at(xd, R.LAST_EXIT))
    res = ST.staged_stop(*args, ST.constant("2"), R.SLIP)
    hold = ST.staged_stop(*args, ST.constant(ST.NO_STOP), R.SLIP)
    out = {"week": p["week"], "left": int(p["cohort"]), "side": p["side"], "ok": res["status"] == "CLOSED"}
    if not out["ok"]:
        return out
    lot, ex = int(p["lot"]), p["exchange"]
    qo, qc = res["entry_quotes"], res["exit_quotes"]

    def booked(q):
        return K.campaign_rupees(legs, qo, q, lot, rates, ex, R.SLIP)
    rows = [(i, c["cycle_ts"], H.leg_quotes(legs, c["run"]), p["path"][i][6]) for i, c in enumerate(cyc)]
    i_in = next(i for i, t, q, s in rows if t == res["entry_ts"])
    i_out = next(i for i, t, q, s in rows if t == res["exit_ts"])
    live = [(i, t, q, booked(q), H.close_cost(q)) for i, t, q, s in rows if i_in < i <= i_out and q is not None]
    credit_r = res["credit_quoted"] * lot
    rupees = booked(qc)
    best = max(live, key=lambda x: (x[3], -x[0]))
    worst = min(live, key=lambda x: (x[3], x[0]))

    def leg(q, side, k):
        return next((b, a) for g, b, a in q if g["side"] == side)[k]
    sb_in, sa_in, lb_in, la_in = leg(qo, "SHORT", 0), leg(qo, "SHORT", 1), leg(qo, "LONG", 0), leg(qo, "LONG", 1)
    sb_out, sa_out, lb_out, la_out = leg(qc, "SHORT", 0), leg(qc, "SHORT", 1), leg(qc, "LONG", 0), leg(qc, "LONG", 1)
    sold, bought = (sb_in - sa_out) * lot, (lb_out - la_in) * lot
    allowance = 4 * Decimal(R.SLIP) * lot
    ch = H.charges(H.position_orders(legs, qo, qc, R.SLIP), rates, lot, ex)
    mid = ((sb_in + sa_in) / 2 - (sb_out + sa_out) / 2 + (lb_out + la_out) / 2 - (lb_in + la_in) / 2) * lot
    spots = [float(s) for i, t, q, s in rows if i_in <= i <= i_out and s is not None]
    s0 = float(rows[i_in][3])
    strike = float(p["short"])
    dist = abs(s0 - strike)
    toward = (s0 - min(spots)) if p["side"] == "PUT" else (max(spots) - s0)
    h_i = next((i for i, t, q, s in rows if hold["exit_ts"] is not None and t == hold["exit_ts"]), None)
    out.update({
        "rupees": rupees, "credit_r": credit_r, "width": Decimal(str(p["width"])), "credit_q": res["credit_quoted"], "lot": lot,
        "entry_day": entry.date(), "exit_ts": res["exit_ts"], "stopped": res["exit_reason"] == "RISK_EXIT",
        "exit_when": "entry day" if res["exit_ts"].date() == entry.date() else "expiry day" if res["exit_ts"].date() == xd else "a later day",
        "hold_rupees": K.campaign_rupees(legs, qo, hold["exit_quotes"], lot, rates, ex, R.SLIP) if hold["status"] == "CLOSED" else None,
        "sold": sold, "bought": bought, "allowance": allowance, "charges": ch["total"], "charge_kinds": ch, "mid": mid,
        "crossing": mid - (sold + bought), "recon": sold + bought - allowance - ch["total"] - rupees,
        "w_in_ticks": (float((sa_in - sb_in) / TICK), float((la_in - lb_in) / TICK)),
        "w_out_ticks": (float((sa_out - sb_out) / TICK), float((la_out - lb_out) / TICK)),
        "w_in": (sa_in - sb_in + la_in - lb_in) * lot, "w_out": (sa_out - sb_out + la_out - lb_out) * lot,
        "hedge_cost_share": float(la_in / sb_in) if sb_in else None,
        "mfe": best[3], "mae": worst[3], "mfe_share": float(best[3] / credit_r), "mae_share": float(worst[3] / credit_r),
        "min_to_mfe": (best[0] - i_in) * 5, "min_mfe_to_exit": (i_out - best[0]) * 5, "at_risk_at_mfe": best[4] * lot,
        "given_back": best[3] - rupees,
        "s0": s0, "dist_pct": dist / s0 * 100, "travel_share": toward / dist if dist else None, "reached": toward >= dist if dist else None,
        "s_hold": float(rows[h_i][3]) if h_i is not None and rows[h_i][3] is not None else None,
        "missing_life": sum(1 for i, t, q, s in rows if i_in < i <= i_out and q is None) / max(1, i_out - i_in),
        "margin_days": margin_days,
    })
    if out["stopped"]:
        day = res["exit_ts"].date()
        earlier_today = [x for x in live if x[1].date() == day and x[0] < i_out]
        before = [x for x in live if x[1].date() < day]
        first = day > entry.date() and not earlier_today
        pre = [(i, q) for i, t, q, s in rows if max(i_in, i_out - 12) <= i < i_out]
        after = [(i, t, q, booked(q), H.close_cost(q)) for i, t, q, s in rows
                 if i > i_out and q is not None and hold["exit_ts"] is not None and t <= hold["exit_ts"]]
        prof = next((x for x in after if x[3] > 0), None)
        upto = [x for x in after if prof is None or x[0] <= prof[0]]
        out.update({
            "overshoot": float(res["cost_quoted"] / res["credit_quoted"]), "first_of_session": first,
            "night_rupees": (res["cost_quoted"] - before[-1][4]) * lot if first and before else None,
            "profit_before_night": (before[-1][3] > 0) if first and before else None,
            "missing_pre_stop": sum(1 for i, q in pre if q is None) / len(pre) if pre else None,
            "after_n": len(after), "back_to_credit": any(x[4] <= res["credit_quoted"] for x in after),
            "profit_exit": prof is not None, "min_to_profit": (prof[0] - i_out) * 5 if prof else None,
            "worst_before_profit": min((x[3] for x in upto), default=None), "worst_after": min((x[3] for x in after), default=None),
        })
    return out


# ------------------------------------------------------------------ groups of positions
def ssum(xs):
    return sum(xs, ZERO)


def econ(F: list) -> dict:
    """Wins, losses and the break-even win rate they imply. Positions at exactly zero are counted apart."""
    w = [f["rupees"] for f in F if f["rupees"] > 0]
    l = [f["rupees"] for f in F if f["rupees"] < 0]
    n = len(w) + len(l)
    mw, ml = (float(ssum(w)) / len(w) if w else None), (float(-ssum(l)) / len(l) if l else None)
    be = ml / (ml + mw) * 100 if mw and ml else None
    wr = len(w) / n * 100 if n else None
    return {"n": len(F), "zero": len(F) - n, "wins": len(w), "rupees": ssum(f["rupees"] for f in F), "losing_rupees": ssum(l),
            "mean_win": mw, "mean_loss": ml, "win_rate": wr, "breakeven": be, "gap": wr - be if wr is not None and be is not None else None,
            "stops": sum(1 for f in F if f["stopped"]),
            "lakh_days": float(ssum(f["margin_days"] for f in F if f["margin_days"] is not None)) / 1e5}


def lean_rows(cls: list, by_key: dict) -> list:
    """One row per classified entry with a lean: did the index move the lean's way from the entry to the planned exit."""
    out = []
    for c in cls:
        put = by_key.get((c["week"], str(c["sessions_left"]), "PUT"))
        if put is None or put.get("s_hold") is None:
            move = None
        else:
            move = put["s_hold"] - put["s0"]
        row = {"week": c["week"], "lean": c["lean"], "standing": c["standing"] == "STANDING", "move": move, "fam": {}}
        for fam in ("price_family", "positioning_family", "participation_family"):
            v = c[fam]
            if v in ("UP", "DOWN"):
                row["fam"][fam] = None if move is None or move == 0 else (move > 0) == (v == "UP")
        if c["lean"] in ("UP", "DOWN"):
            side = by_key.get((c["week"], str(c["sessions_left"]), "CALL" if c["lean"] == "DOWN" else "PUT"))
            row["hit"] = None if move is None or move == 0 else (move > 0) == (c["lean"] == "UP")
            row["against_share"] = None
            if move is not None and side is not None and side["dist_pct"]:
                adverse = move if c["lean"] == "DOWN" else -move                     # toward the lean-aligned side's sold strike
                row["against_share"] = adverse / (side["dist_pct"] / 100 * side["s0"])
        out.append(row)
    return out


def rate(flags: list) -> tuple:
    """(per cent true, n defined, n in all) of a list of True/False/None."""
    d = [x for x in flags if x is not None]
    return (100.0 * sum(d) / len(d) if d else None, len(d), len(flags))


def metrics(F: list, leans: list, cls: list) -> dict:
    """The quantities section 4 labels, each as (value, n defined, n it should cover)."""
    F = [f for f in F if f["ok"]]
    e = econ(F)
    stops = [f for f in F if f["stopped"]]
    lost_sold = [f for f in F if f["sold"] < 0]
    losing = -float(e["losing_rupees"])
    one = -float(ssum(f["rupees"] for f in F if f["rupees"] < 0 and f["left"] == 1))
    credit = float(ssum(f["credit_r"] for f in F))
    fr = float(ssum(f["mid"] - f["rupees"] for f in F))
    cov = float(ssum(f["bought"] for f in lost_sold)) / float(-ssum(f["sold"] for f in lost_sold)) * 100 if lost_sold else None
    return {
        "L1": rate([r.get("hit") for r in leans if r["standing"] and r["lean"] in ("UP", "DOWN")]),
        "L2": (one / losing * 100 if losing else None, sum(1 for f in F if f["rupees"] < 0), sum(1 for f in F if f["rupees"] < 0)),
        "L3": (e["gap"], e["n"] - e["zero"], e["n"]),
        "L4": (fr / credit * 100 if credit else None, len(F), len(F)),
        "L5a": (sum(f["overshoot"] for f in stops) / len(stops) if stops else None, len(stops), len(stops)),
        "L5b": rate([f["profit_exit"] if f["after_n"] else None for f in stops]),
        "L5c": rate([f["first_of_session"] for f in stops]),
        "L6": (cov, len(lost_sold), len(lost_sold)),
        "L7": (float(sum(1 for c in cls if c["reason"] != "cannot read")), len(cls), len(cls)),
    }


RULES = {  # section 4, frozen. (kind, line): "abs" = that many apart; L4 also by ratio; L7 is a count of entries.
    "L1": ("abs", 15.0), "L2": ("abs", 20.0), "L3": ("abs", 10.0), "L4": ("ratio_or_abs", 1.5, 5.0),
    "L5a": ("abs", 0.25), "L5b": ("abs", 15.0), "L5c": ("abs", 15.0), "L6": ("abs", 10.0), "L7": ("abs", 5.0)}
NAMES = {"L1": "1 direction: lean hit rate (%)", "L2": "2 time: share of losing rupees at one session left (%)",
         "L3": "3 premium: actual less break-even win rate (points)", "L4": "4 costs: friction as a share of credit (%)",
         "L5a": "5 stops: mean cost at the stop, x credit", "L5b": "5 stops: later offered a profitable exit (%)",
         "L5c": "5 stops: at a session's first checkpoint (%)", "L6": "6 bought leg: cover, ratio of sums (%)",
         "L7": "7 readings: entries that could be read"}


def label(key: str, a: tuple, b: tuple) -> str:
    for v, n, full in (a, b):
        if v is None or (key != "L7" and n < MIN_N) or (full and (full - n) / full > MAX_UNDEFINED):
            return "insufficient evidence"
    rule = RULES[key]
    gap = abs(a[0] - b[0])
    if rule[0] == "abs":
        return "differs" if gap >= rule[1] else "no clear difference"
    lo, hi = sorted((abs(a[0]), abs(b[0])))
    return "differs" if (lo > 0 and hi / lo >= rule[1]) or gap >= rule[2] else "no clear difference"


def leave_one_out(data: dict) -> dict:
    """{line: [(index, week, label)]} for every repeat whose label is not the full-sample label."""
    full = {k: label(k, data["NIFTY"]["m"][k], data["SENSEX"]["m"][k]) for k in RULES}
    out = {k: [] for k in RULES}
    for sym in ("NIFTY", "SENSEX"):
        other = "SENSEX" if sym == "NIFTY" else "NIFTY"
        d = data[sym]
        for w in sorted({f["week"] for f in d["F"]}):
            m = metrics([f for f in d["F"] if f["week"] != w], [r for r in d["leans"] if r["week"] != w], [c for c in d["cls"] if c["week"] != w])
            for k in RULES:
                if k == "L7":
                    continue                                 # a count of entries; removing a week only shortens the count
                pair = (m[k], data[other]["m"][k]) if sym == "NIFTY" else (data[other]["m"][k], m[k])
                lab = label(k, *pair)
                if lab != full[k]:
                    out[k].append((sym, w, lab))
    return {"full": full, "changes": out}


# ------------------------------------------------------------------ printing
def n0(v, w=9):
    return f"{'-':>{w}}" if v is None else f"{float(v):>{w},.0f}"


def n1(v, w=7, p=1):
    return f"{'-':>{w}}" if v is None else f"{float(v) + 0.0:>{w}.{p}f}"


def mean(xs):
    xs = [float(x) for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def med(xs):
    xs = [float(x) for x in xs if x is not None]
    return median(xs) if xs else None


def section_time(F: list) -> None:
    tot_losing = -float(ssum(f["rupees"] for f in F if f["rupees"] < 0))
    print("   left side |   n  share |    rupees  per pos | mean loss | stops  rate | credit/width | per lakh-day | share of losing rupees")
    for left in (4, 3, 2, 1):
        for side in ("PUT", "CALL", "both"):
            g = [f for f in F if f["left"] == left and side in (f["side"], "both")]
            if not g:
                continue
            e = econ(g)
            cw = mean(float(f["credit_q"] / f["width"]) * 100 for f in g)
            print(f"   {left:>4} {side:<4} | {len(g):>3} {100 * len(g) / len(F):>5.1f}% | {n0(e['rupees'])} {n0(float(e['rupees']) / len(g), 8)} | {n0(e['mean_loss'])}"
                  f" | {e['stops']:>5} {100 * e['stops'] / len(g):>4.0f}% | {n1(cw, 11)}% | {n0(float(e['rupees']) / e['lakh_days'] if e['lakh_days'] else None, 12)}"
                  f" | {n1(-float(e['losing_rupees']) / tot_losing * 100 if tot_losing else None, 8)}%")
    st = [f for f in F if f["stopped"]]
    print("   stops fell on: " + ", ".join(f"{k} {sum(1 for f in st if f['exit_when'] == k)}" for k in ("entry day", "a later day", "expiry day")))


def report_index(sym: str, d: dict) -> None:
    F, taken = d["F"], d["taken"]
    bad = [f for f in d["all"] if not f["ok"]]
    print(f"\n================ {sym}: {len(F)} baseline positions; the read took {len(taken)}; positions with no result: {len(bad)}")
    e = econ(F)
    print(f"0. Check: booked total {n0(e['rupees']).strip()}; by side " + ", ".join(
        f"{k} {int(round(ssum(f['rupees'] for f in F if f['side'] == k))):,} (recorded {v:,})" for k, v in S2B.get(sym, {}).items()) + "; "
          f"largest reconciliation error {max((abs(f['recon']) for f in F), default=ZERO):.6f}; positions at exactly zero: {e['zero']}")
    print("\n1. Direction: did the index move the lean's way, entry to planned exit")
    for name, rows in (("standing leans", [r for r in d["leans"] if r["standing"] and r["lean"] in ("UP", "DOWN")]),
                       ("all leans", [r for r in d["leans"] if r["lean"] in ("UP", "DOWN")])):
        h = rate([r.get("hit") for r in rows])
        print(f"   {name:<16} {h[1]:>3} judged of {h[2]:>3}: moved the lean's way {n1(h[0])}%; mean move toward the lean-aligned sold strike,"
              f" as a share of its distance {n1(mean(r.get('against_share') for r in rows), 6, 2)}")
    for fam in ("price_family", "positioning_family", "participation_family"):
        h = rate([r["fam"].get(fam) for r in d["leans"] if fam in r["fam"]])
        print(f"   {fam:<22} spoke {h[2]:>3} times, judged {h[1]:>3}: right {n1(h[0])}%")
    print("\n2. Time to expiry")
    section_time(F)
    print("\n3. Premium against the move that followed")
    for name, g in (("all", F), ("puts", [f for f in F if f["side"] == "PUT"]), ("calls", [f for f in F if f["side"] == "CALL"]), ("the read's", taken)):
        x = econ(g)
        if not g:
            continue
        print(f"   {name:<10} n {len(g):>3} | credit/width {n1(mean(float(f['credit_q'] / f['width']) * 100 for f in g))}% | distance {n1(mean(f['dist_pct'] for f in g), 5, 2)}% of spot, {n1(mean(f.get('dist_moves') for f in g), 5, 2)} expected moves"
              f" | index travel toward the strike / distance: mean {n1(mean(f['travel_share'] for f in g), 5, 2)}, reached the strike {n1(rate([f['reached'] for f in g])[0])}%"
              f" | win rate {n1(x['win_rate'])}% mean win {n0(x['mean_win'], 6)} mean loss {n0(x['mean_loss'], 6)} break-even {n1(x['breakeven'])}% gap {n1(x['gap'], 6)}")
    print("\n4. Costs: the reconciliation (rupees, all positions)")
    sold, bought, allow, chg, mid = (ssum(f[k] for f in F) for k in ("sold", "bought", "allowance", "charges", "mid"))
    print(f"   sold leg at executable quotes   {n0(sold, 11)}\n   bought leg at executable quotes {n0(bought, 11)}\n   one-tick allowance              {n0(-allow, 11)}"
          f"\n   charges                         {n0(-chg, 11)}\n   = booked result                 {n0(sold + bought - allow - chg, 11)}   (booked total {n0(e['rupees']).strip()})")
    credit = ssum(f["credit_r"] for f in F)
    print(f"   beside it: the same positions at mid prices {n0(mid).strip()}; cost of crossing the quotes {n0(mid - sold - bought).strip()}")
    print(f"   as a share of the credit taken ({n0(credit).strip()}): crossing {n1(float(mid - sold - bought) / float(credit) * 100)}%, allowance {n1(float(allow) / float(credit) * 100)}%,"
          f" charges {n1(float(chg) / float(credit) * 100)}%, all friction {n1(float(mid - e['rupees']) / float(credit) * 100)}%")
    kinds = {k: ssum(f["charge_kinds"][k] for f in F) for k in ("brokerage", "stt", "exchange", "sebi", "stamp", "ipft", "gst")}
    print("   charges by kind: " + ", ".join(f"{k} {n0(v).strip()}" for k, v in kinds.items()))
    print(f"   quote width, ticks (median): entry sold {n1(med(f['w_in_ticks'][0] for f in F))} bought {n1(med(f['w_in_ticks'][1] for f in F))};"
          f" exit sold {n1(med(f['w_out_ticks'][0] for f in F))} bought {n1(med(f['w_out_ticks'][1] for f in F))}."
          f" Both legs' width as a share of credit: entry {n1(float(ssum(f['w_in'] for f in F)) / float(credit) * 100)}%, exit {n1(float(ssum(f['w_out'] for f in F)) / float(credit) * 100)}%")
    st = [f for f in F if f["stopped"]]
    print(f"\n5. Stops: {len(st)} of {len(F)} ({100 * len(st) / len(F):.0f}%)")
    print(f"   cost to close at the stop, x credit: mean {n1(mean(f['overshoot'] for f in st), 5, 2)}, median {n1(med(f['overshoot'] for f in st), 5, 2)}, largest {n1(max((f['overshoot'] for f in st), default=None), 5, 2)}")
    fs = [f for f in st if f["first_of_session"]]
    print(f"   at a session's first checkpoint: {len(fs)}; later in a session: {len(st) - len(fs)}")
    print(f"      first-checkpoint stops: booked {n0(ssum(f['rupees'] for f in fs)).strip()}; value lost across the night (quoted) {n0(ssum(f['night_rupees'] for f in fs if f['night_rupees'] is not None)).strip()};"
          f" in profit before the night: {sum(1 for f in fs if f['profit_before_night'])} of {sum(1 for f in fs if f['profit_before_night'] is not None)}")
    print(f"      later-in-session stops: booked {n0(ssum(f['rupees'] for f in st if not f['first_of_session'])).strip()}")
    seen = [f for f in st if f["after_n"]]
    print(f"   after the stop ({len(seen)} with a later quote before the planned exit): cost came back to the entry credit {sum(1 for f in seen if f['back_to_credit'])};"
          f" offered an exit in profit {sum(1 for f in seen if f['profit_exit'])} (median wait {n0(med(f['min_to_profit'] for f in seen), 5).strip()} session minutes;"
          f" worst value before it, mean {n0(mean(f['worst_before_profit'] for f in seen if f['profit_exit'])).strip()})")
    print(f"      worst value after the stop, mean {n0(mean(f['worst_after'] for f in seen)).strip()}, single worst {n0(min((f['worst_after'] for f in seen), default=None)).strip()}")
    hs = [f for f in st if f["hold_rupees"] is not None]
    print(f"   IN RUPEES, the {len(hs)} stopped positions: stopped {n0(ssum(f['rupees'] for f in hs)).strip()}; not stopped {n0(ssum(f['hold_rupees'] for f in hs)).strip()};"
          f" stopping was better by {n0(ssum(f['rupees'] - f['hold_rupees'] for f in hs)).strip()}. Not stopped ended better on {sum(1 for f in hs if f['hold_rupees'] > f['rupees'])}, in profit on {sum(1 for f in hs if f['hold_rupees'] > 0)}")
    ls = [f for f in F if f["sold"] < 0]
    print(f"\n6. The bought leg, on the {len(ls)} positions whose sold leg lost (the other {len(F) - len(ls)}: bought leg {n0(ssum(f['bought'] for f in F if f['sold'] >= 0)).strip()})")
    for name, g in (("all", ls), ("stopped", [f for f in ls if f["stopped"]])) + tuple((f"{k} left", [f for f in ls if f["left"] == k]) for k in (4, 3, 2, 1)):
        if g:
            print(f"   {name:<8} n {len(g):>3} | sold leg {n0(ssum(f['sold'] for f in g))} bought leg {n0(ssum(f['bought'] for f in g))} | cover: ratio of sums {n1(float(ssum(f['bought'] for f in g)) / float(-ssum(f['sold'] for f in g)) * 100)}%,"
                  f" median position {n1(med(float(f['bought'] / -f['sold']) * 100 for f in g))}%, bought leg lost on {sum(1 for f in g if f['bought'] < 0)}")
    print(f"   bought leg's entry premium as a share of the sold leg's: mean {n1(mean(f['hedge_cost_share'] for f in F) * 100 if F else None)}%")
    print("\n7. Readings and quotes")
    cls, sheet = d["cls"], d["sheet"]
    print(f"   entries readable {sum(1 for c in cls if c['reason'] != 'cannot read')} of {len(cls)}; families spoke: " + ", ".join(
        f"{k.split('_')[0]} {sum(1 for c in cls if c[k] in ('UP', 'DOWN'))}" for k in ("price_family", "positioning_family", "participation_family")))
    ages = [(datetime.fromisoformat(r["entry_ts"]) - datetime.fromisoformat(r["read_ts"])).total_seconds() / 60 for r in sheet if r.get("read_ts")]
    lag = [(datetime.fromisoformat(r["known_by"]) - datetime.fromisoformat(r["read_ts"])).total_seconds() / 60 for r in sheet if r.get("read_ts") and r.get("known_by")]
    fut = [(date.fromisoformat(r["entry_day"]) - date.fromisoformat(r["fut_reading_day"])).days for r in sheet if r.get("fut_reading_day")]
    print(f"   read formed before the entry by (minutes): median {n1(med(ages))}, largest {n1(max(ages, default=None))}; stored after it was formed by: median {n1(med(lag))}, largest {n1(max(lag, default=None))};"
          f" futures reading age in calendar days: median {n1(med(fut))}, largest {n1(max(fut, default=None))}")
    print(f"   checkpoints with no usable quote while open: {n1(mean(f['missing_life'] for f in F) * 100)}% (mean per position); in the hour before a stop: {n1((mean(f['missing_pre_stop'] for f in st) or 0) * 100)}%")
    dd = [f for f in F if any(a <= f["entry_day"] <= b for a, b in R.OI_DEFECT.get(sym, []))]
    if dd:
        rest = [f for f in F if f not in dd]
        print(f"   defect-day entries: {len(dd)} positions, booked {n0(ssum(f['rupees'] for f in dd)).strip()}, stops {sum(1 for f in dd if f['stopped'])};"
              f" the other {len(rest)}: booked {n0(ssum(f['rupees'] for f in rest)).strip()}, win rate {n1(econ(rest)['win_rate'])}% (diagnostic only)")
    print("\nA. What a position showed before it ended (booked result at each checkpoint, as a share of the credit)")
    print("   group              n | best: mean median | worst: mean median | min to best  best to exit | still at risk at best | given back | had shown >=25% 50% 75% 90%")
    for name, g in (("all", F), ("winners", [f for f in F if f["rupees"] > 0]), ("losers", [f for f in F if f["rupees"] < 0]), ("stopped", st),
                    ("stopped, first chk", fs), ("stopped, in session", [f for f in st if not f["first_of_session"]]), ("the read's losers", [f for f in taken if f["rupees"] < 0])):
        if g:
            print(f"   {name:<18} {len(g):>3} | {n1(mean(f['mfe_share'] for f in g) * 100, 6)}% {n1(med(f['mfe_share'] for f in g) * 100, 5)}% | {n1(mean(f['mae_share'] for f in g) * 100, 7)}% {n1(med(f['mae_share'] for f in g) * 100, 5)}%"
                  f" | {n0(med(f['min_to_mfe'] for f in g), 11)} {n0(med(f['min_mfe_to_exit'] for f in g), 13)} | {n0(mean(f['at_risk_at_mfe'] for f in g), 21)} | {n0(mean(f['given_back'] for f in g), 10)} | "
                  + " ".join(f"{sum(1 for f in g if f['mfe_share'] >= b):>7}" for b in BANDS))
    print("\nD. Expiry weeks: share of the index's losing rupees")
    wk = {}
    for f in F:
        wk.setdefault(f["week"], [ZERO, ZERO])
        wk[f["week"]][0] += f["rupees"]
        wk[f["week"]][1] += min(f["rupees"], ZERO)
    tot = float(-ssum(v[1] for v in wk.values()))
    order = sorted(wk.items(), key=lambda kv: kv[1][1])
    print("   " + "; ".join(f"{w} {n0(v[0]).strip()} ({100 * float(-v[1]) / tot:.0f}%)" for w, v in sorted(wk.items())))
    print("   worst one, two, three weeks: " + ", ".join(f"{100 * float(-ssum(v[1] for _, v in order[:k])) / tot:.0f}%" for k in (1, 2, 3)))
    print("\nE4. The read's side on its own entries")
    print("   policy            n |    rupees | credit/width  distance | failed | mean loss when it lost")
    keys = [(f["week"], f["left"]) for f in taken]
    opp = {"PUT": "CALL", "CALL": "PUT"}
    groups = (("the read's side", taken), ("the opposite side", [d["by"][(w, str(k), opp[f["side"]])] for f, (w, k) in zip(taken, keys)]),
              ("calls at each", [d["by"][(w, str(k), "CALL")] for w, k in keys]), ("puts at each", [d["by"][(w, str(k), "PUT")] for w, k in keys]))
    for name, g in groups:
        g = [f for f in g if f["ok"]]
        if g:
            x = econ(g)
            print(f"   {name:<17} {len(g):>3} | {n0(x['rupees'])} | {n1(mean(float(f['credit_q'] / f['width']) * 100 for f in g), 11)}% {n1(mean(f['dist_pct'] for f in g), 8, 2)}% | {len(g) - x['wins'] - x['zero']:>6} | {n0(x['mean_loss'])}")


S2B = {"NIFTY": {"PUT": 1854, "CALL": 25781}, "SENSEX": {"PUT": -46670, "CALL": -1823}}        # addendum 33


def load(sym: str) -> dict:
    import run_entry_join as J
    import run_margin_view as MV
    cls, _, digest = J.load(sym)
    with open(os.path.join(R.OUT_DIR, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
        store = json.load(fh)
    with open(os.path.join(R.OUT_DIR, f"ENTRY-SHEET-v2-{sym}.csv"), newline="", encoding="utf-8") as fh:
        sheet = list(csv.DictReader(fh))
    rates = {(i, e): v for i, e, v in store["rates"]}
    hist = MV.load_days(os.path.join(MV.STAGE4, "L1_position_days.csv"))
    allf = []
    for p in store["positions"]:
        if p["method"] != "DELTA-0.30":
            continue
        f = facts(p, rates)
        if f["ok"]:
            days = hist.get(MV.campaign_id(p))
            f["margin_days"] = MV.tied_up(days, f["entry_day"], f["exit_ts"].date())["margin_days"] if days is not None else None
        allf.append(f)
    return build(sym, allf, cls, sheet)


def build(sym: str, allf: list, cls: list, sheet: list) -> dict:
    F = [f for f in allf if f["ok"]]
    by = {(f["week"], str(f["left"]), f["side"]): f for f in allf}
    taken = [by[(c["week"], str(c["sessions_left"]), c["decision"])] for c in cls if c["decision"] != "FLAT"]
    taken = [f for f in taken if f["ok"]]
    moves = {(r.get("week"), str(r.get("sessions_left"))): r for r in sheet}
    for f in F:
        v = (moves.get((f["week"], str(f["left"]))) or {}).get("put_dist_in_moves" if f["side"] == "PUT" else "call_dist_in_moves")
        f["dist_moves"] = float(v) if v not in (None, "") else None
    leans = lean_rows(cls, {k: v for k, v in by.items() if v["ok"]})
    return {"all": allf, "F": F, "by": by, "taken": taken, "cls": cls, "sheet": sheet, "leans": leans, "m": metrics(F, leans, cls)}


def totals_match(F: list, recorded: dict) -> bool:
    """Each side's booked total, rounded, equals that side's recorded total. Compared side by side, as the record was
    written: the two recorded figures are each rounded, so their sum can differ by a rupee from the rounded sum."""
    return all(int(round(ssum(f["rupees"] for f in F if f["side"] == side))) == want for side, want in recorded.items())


def report_labels(data: dict) -> int:
    loo = leave_one_out(data)
    print("\n================ LABELS (section 4 of the frozen definition). 'Differs' does not mean 'causes'.")
    print("   line                                                     |   NIFTY (n) |  SENSEX (n) | label")
    for k in RULES:
        a, b = data["NIFTY"]["m"][k], data["SENSEX"]["m"][k]
        ch = loo["changes"][k]
        lab = loo["full"][k]
        note = ""
        if ch:
            note = f"  [changes in {len(ch)} of the leave-one-week-out repeats: " + "; ".join(f"without {s} {w}: {l}" for s, w, l in ch[:4]) + ("; ..." if len(ch) > 4 else "") + "]"
            if lab == "differs" and any(l == "no clear difference" for s, w, l in ch):
                lab = "differs (rests on one week)"
        print(f"   {NAMES[k]:<56} | {n1(a[0], 7, 2)} ({a[1]:>2}) | {n1(b[0], 7, 2)} ({b[1]:>2}) | {lab}{note}")
    print("\n   Directly measured in rupees (not shares of the loss, and they overlap): NIFTY / SENSEX")
    for name, fn in (("cost of crossing the quotes", lambda F: ssum(f["crossing"] for f in F)), ("one-tick allowance", lambda F: ssum(f["allowance"] for f in F)),
                     ("charges", lambda F: ssum(f["charges"] for f in F)), ("sold leg", lambda F: ssum(f["sold"] for f in F)), ("bought leg", lambda F: ssum(f["bought"] for f in F)),
                     ("stopping against not stopping, stopped positions", lambda F: ssum(f["rupees"] - f["hold_rupees"] for f in F if f["stopped"] and f["hold_rupees"] is not None))):
        print(f"   {name:<50} {n0(fn(data['NIFTY']['F']))} / {n0(fn(data['SENSEX']['F']))}")
    ok = all(abs(f["recon"]) < Decimal("0.000001") for s in data for f in data[s]["F"]) and all(totals_match(data[s]["F"], S2B[s]) for s in data)
    print(f"\n   checks: every position reconciles to the rupee and the totals equal the record: {'YES' if ok else 'NO - the tables above are not to be used'}")
    return 0 if ok else 1


def main() -> int:
    print(f"{VERSION}. EXPLORATORY: used weeks. Definition sha256 {DEFINITION_SHA256}. One lot. No exit is simulated; no rule is changed.")
    data = {sym: load(sym) for sym in ("NIFTY", "SENSEX")}
    for sym in data:
        report_index(sym, data[sym])
    return report_labels(data)


if __name__ == "__main__":
    sys.exit(main())
