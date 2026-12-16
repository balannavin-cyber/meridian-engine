#!/usr/bin/env python3
"""EXPLORE-1: when did the options price more movement than followed, and what was known beforehand?

S110, discovery mode (consultant ruling C2, operator's word 16 Dec 2026). EXPLORATORY: nothing here is a test,
a pass or a trading rule. Reads the pin study's 12-month run file only (no database, no option quotes), so it
describes PRICE PATHS against the movement the at-the-money options were pricing. It says nothing about spread P&L.

The one quantity everything is measured against:
  VR = realised variance of the index from the observation to 15:15 on expiry day (sum of squared 15-minute
       changes, overnight gaps included) divided by the variance the at-the-money volatility implied for the same
       span (S^2 * sigma^2 * minutes / 525600). VR below 1: less movement followed than was priced.
Also: D = |end - start| and M = largest |S_t - start|, each divided by the same span's implied one-sigma move.

Everything named a "predictor" uses runs at or before the observation only (checked by --selftest).

Usage:
  python3 docs/research/s110/explore1/explore1_expiry_paths.py --selftest
  python3 docs/research/s110/explore1/explore1_expiry_paths.py --file ~/meridian-cc/docs/research/pin_proof/lookback_v5/runs.csv
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import math
import os
import sys
from datetime import date, datetime, timedelta
from statistics import mean, median

FROZEN_SHA256 = "305dc48d561112906352fa3a3e90832a8cc409118fb6c368ebf5b7f698d7cd9f"
SLOTS = [f"{h:02d}:{m:02d}" for h in range(9, 16) for m in (0, 15, 30, 45) if (9, 30) <= (h, m) <= (15, 15)]
END = "15:15"
YEAR_MIN = 525600
OBS = [("D0 10:00", 0, "10:00"), ("D0 13:15", 0, "13:15"), ("D0 14:15", 0, "14:15"),
       ("D1 10:00", 1, "10:00"), ("D1 14:15", 1, "14:15"), ("D2 10:00", 2, "10:00")]
TERCILE_OBS = ("D0 10:00", "D0 13:15", "D1 14:15")
PIN_OBS = ("D0 10:00", "D0 13:15", "D0 14:15")
PREDICTORS = ("iv", "vr_recent", "gap_abs", "prox", "lead", "share", "held", "wall_dist", "approach")
SEGMENTS = [("09:30", "11:00"), ("11:00", "13:15"), ("13:15", "14:15"), ("14:15", "15:15")]
BIG = 1.5   # an excursion of 1.5 implied one-sigma moves, a reference line fixed before the read


def _f(v):
    try:
        x = float(v)
        return x if math.isfinite(x) else None
    except (TypeError, ValueError):
        return None


def load(rows) -> dict:
    out: dict = {}
    for r in rows:
        d = date.fromisoformat(r["day"])
        run = {"day": d, "t": r["tname"], "valid": str(r.get("valid", "")).strip() == "1", "S": _f(r.get("S")),
               "sigma": _f(r.get("sigma_atm")), "T": _f(r.get("T_minutes")), "dte_cal": _f(r.get("dte_cal")),
               "dte_sess": _f(r.get("dte_sess")), "pin": _f(r.get("T_g")), "lead": _f(r.get("T_g_lead")),
               "share": _f(r.get("T_g_share")), "put_wall": _f(r.get("put_wall")), "call_wall": _f(r.get("call_wall")),
               "wall_ok": str(r.get("wall_defined", "")).strip() == "1" and str(r.get("wall_inverted", "")).strip() == "0"}
        s = out.setdefault(r["symbol"], {"days": set(), "runs": {}})
        s["days"].add(d)
        s["runs"][(d, run["t"])] = run
    for s in out.values():
        s["days"] = sorted(s["days"])
    return out


def ok(r) -> bool:
    return bool(r) and r["valid"] and r["S"] is not None and r["S"] > 0


def when(r) -> datetime:
    return datetime(r["day"].year, r["day"].month, r["day"].day, int(r["t"][:2]), int(r["t"][3:]))


def expiry_of(r):
    return None if r is None or r["dte_cal"] is None else r["day"] + timedelta(days=int(r["dte_cal"]))


def step(i, s, k):
    n = i * len(SLOTS) + s + k
    return None if n < 0 else divmod(n, len(SLOTS))


def at(sym, pos):
    if pos is None or pos[0] >= len(sym["days"]):
        return None
    return sym["runs"].get((sym["days"][pos[0]], SLOTS[pos[1]]))


def path(sym, a, b) -> list:
    """Valid runs from position a to position b inclusive, in order."""
    out, pos = [], a
    while pos is not None and pos <= b:
        r = at(sym, pos)
        if ok(r):
            out.append(r)
        pos = step(pos[0], pos[1], 1)
    return out


def variance_ratio(pts: list, S0: float, sigma: float):
    """Realised over implied variance along pts, both over the calendar minutes the points span."""
    if len(pts) < 2 or not sigma:
        return None
    mins = (when(pts[-1]) - when(pts[0])).total_seconds() / 60
    if mins <= 0:
        return None
    real = sum((b["S"] - a["S"]) ** 2 for a, b in zip(pts, pts[1:]))
    return real / (S0 * S0 * sigma * sigma * mins / YEAR_MIN)


def observe(sym, expiry: date, back: int, t: str):
    """Predictors at the observation (runs at or before it) and outcomes after it. None if not usable."""
    i_exp = sym["days"].index(expiry)
    i, s = i_exp - back, SLOTS.index(t)
    if i < 0:
        return None
    r0 = at(sym, (i, s))
    end = sym["runs"].get((expiry, END))
    if not ok(r0) or not ok(end) or expiry_of(r0) != expiry or not r0["sigma"] or not r0["T"] or r0["T"] <= 15:
        return None
    S0, sg = r0["S"], r0["sigma"]
    E = S0 * sg * math.sqrt(r0["T"] / YEAR_MIN)                       # one-sigma move to expiry, for distances
    # ---- predictors: nothing after the observation ----
    back8 = path(sym, step(i, s, -8) or (0, 0), (i, s))
    held, pos = 0, (i, s)
    while pos is not None and held < 48:
        r = at(sym, pos)
        if not ok(r) or expiry_of(r) != expiry or r["pin"] != r0["pin"]:
            break
        held += 1
        pos = step(pos[0], pos[1], -1)
    first = sym["runs"].get((r0["day"], SLOTS[0]))
    prev_last = sym["runs"].get((sym["days"][i - 1], END)) if i > 0 else None
    r4 = at(sym, step(i, s, -4))
    p = {"iv": sg, "vr_recent": variance_ratio(back8, S0, sg) if len(back8) >= 6 else None,
         "gap_abs": abs(first["S"] - prev_last["S"]) / E if ok(first) and ok(prev_last) else None,
         "prox": abs(S0 - r0["pin"]) / E if r0["pin"] is not None else None, "lead": r0["lead"], "share": r0["share"],
         "held": float(held),
         "wall_dist": min(S0 - r0["put_wall"], r0["call_wall"] - S0) / E
         if r0["wall_ok"] and r0["put_wall"] is not None and r0["call_wall"] is not None else None,
         "approach": (abs(r4["S"] - r0["pin"]) - abs(S0 - r0["pin"])) / E if ok(r4) and r0["pin"] is not None else None}
    # ---- outcomes: from the observation to 15:15 on expiry day ----
    pts = path(sym, (i, s), (i_exp, SLOTS.index(END)))
    sched = (i_exp - i) * len(SLOTS) + SLOTS.index(END) - s + 1
    if len(pts) < 0.9 * sched or pts[-1] is not end:
        return None
    mins = (when(end) - when(r0)).total_seconds() / 60
    e_span = S0 * sg * math.sqrt(mins / YEAR_MIN)
    moves = [q["S"] - S0 for q in pts[1:]]
    trav = sum(abs(b["S"] - a["S"]) for a, b in zip(pts, pts[1:]))
    toward = None
    if r0["pin"] is not None and r0["pin"] != S0 and end["S"] != S0:
        toward = 1.0 if (end["S"] - S0) * (r0["pin"] - S0) > 0 else 0.0
    o = {"VR": variance_ratio(pts, S0, sg), "D": abs(end["S"] - S0) / e_span, "M": max(abs(m) for m in moves) / e_span,
         "ER": abs(end["S"] - S0) / trav if trav > 0 else None, "toward": toward}
    return {"expiry": expiry, "p": p, "o": o}


def collect(data: dict) -> dict:
    out = {}
    for symbol, sym in sorted(data.items()):
        days = sorted({r["day"] for r in sym["runs"].values() if r["valid"] and r["dte_sess"] == 0})
        for label, back, t in OBS:
            out[(symbol, label)] = [x for x in (observe(sym, d, back, t) for d in days) if x]
    return out


def ranks(v: list) -> list:
    order = sorted(range(len(v)), key=lambda k: v[k])
    r, k = [0.0] * len(v), 0
    while k < len(v):
        j = k
        while j + 1 < len(v) and v[order[j + 1]] == v[order[k]]:
            j += 1
        for m in range(k, j + 1):
            r[order[m]] = (k + j) / 2 + 1
        k = j + 1
    return r


def spearman(x: list, y: list):
    pairs = [(a, b) for a, b in zip(x, y) if a is not None and b is not None]
    if len(pairs) < 10:
        return None, len(pairs)
    rx, ry = ranks([a for a, _ in pairs]), ranks([b for _, b in pairs])
    mx, my = mean(rx), mean(ry)
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return (sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / den if den else None), len(pairs)


def terciles(obs: list, key: str) -> list:
    v = sorted((o for o in obs if o["p"][key] is not None), key=lambda o: o["p"][key])
    n = len(v)
    return [v[: n // 3], v[n // 3: n - n // 3], v[n - n // 3:]] if n >= 9 else []


def _m(vals, f=mean):
    vals = [v for v in vals if v is not None]
    return f(vals) if vals else None


def _s(v, w=6) -> str:
    return f"{'-':>{w}}" if v is None else f"{v:>{w}.2f}"


def report(obs_by: dict, data: dict) -> None:
    symbols = sorted({k[0] for k in obs_by})
    print("\nT1  All expiries. VR below 1 means less movement followed than the at-the-money options priced.")
    print("index  obs        n | VR mean  median  share<1 | D mean  median | M mean  median  share>=1.5 | straightness")
    for sym in symbols:
        for label, _, _ in OBS:
            g = obs_by[(sym, label)]
            vr, D, M = [o["o"]["VR"] for o in g], [o["o"]["D"] for o in g], [o["o"]["M"] for o in g]
            print(f"{sym:<6} {label:<9} {len(g):>3} | {_s(_m(vr))} {_s(_m(vr, median))} {_s(_m([1.0 if v < 1 else 0.0 for v in vr]))}   |"
                  f" {_s(_m(D))} {_s(_m(D, median))} | {_s(_m(M))} {_s(_m(M, median))} {_s(_m([1.0 if v >= BIG else 0.0 for v in M]))}"
                  f"      | {_s(_m([o['o']['ER'] for o in g], median))}")
    print("\nT2  Expiry day by part of the session: VR inside each part, priced at the part's own start.")
    print("index  part            n | VR mean  median  share<1")
    for sym in symbols:
        s = data[sym]
        days = sorted({r["day"] for r in s["runs"].values() if r["valid"] and r["dte_sess"] == 0})
        for a, b in SEGMENTS:
            vals = []
            for d in days:
                i = s["days"].index(d)
                pts = path(s, (i, SLOTS.index(a)), (i, SLOTS.index(b)))
                if len(pts) >= 3 and pts[0]["t"] == a and pts[-1]["t"] == b and pts[0]["sigma"]:
                    vals.append(variance_ratio(pts, pts[0]["S"], pts[0]["sigma"]))
            print(f"{sym:<6} {a}-{b}  {len(vals):>3} | {_s(_m(vals))} {_s(_m(vals, median))} {_s(_m([1.0 if v < 1 else 0.0 for v in vals]))}")
    for outcome, title in (("VR", "movement against what was priced (VR)"), ("M", "largest excursion (M)")):
        print(f"\nT3  Rank correlation of each reading at the observation with {title}. About +-0.28 is two standard errors at n=53.")
        print("index  reading     " + "  ".join(f"{label:>9}" for label, _, _ in OBS))
        for sym in symbols:
            for key in PREDICTORS:
                cells = []
                for label, _, _ in OBS:
                    g = obs_by[(sym, label)]
                    rho, _n = spearman([o["p"][key] for o in g], [o["o"][outcome] for o in g])
                    cells.append(f"{'-':>9}" if rho is None else f"{rho:>+9.2f}")
                print(f"{sym:<6} {key:<11} " + "  ".join(cells))
    print("\nT4  Thirds of four readings (low, middle, high), fixed by the reading alone.")
    print("index  obs       reading     third  n | VR mean  median | M mean  share>=1.5")
    for sym in symbols:
        for label in TERCILE_OBS:
            for key in ("vr_recent", "iv", "gap_abs", "prox"):
                for name, g in zip(("low", "mid", "high"), terciles(obs_by[(sym, label)], key)):
                    vr, M = [o["o"]["VR"] for o in g], [o["o"]["M"] for o in g]
                    print(f"{sym:<6} {label:<9} {key:<11} {name:<5} {len(g):>2} | {_s(_m(vr))} {_s(_m(vr, median))} |"
                          f" {_s(_m(M))} {_s(_m([1.0 if v >= BIG else 0.0 for v in M]))}")
    print("\nT5  Pin conditions met (spot nearer the pin than the median, lead above its median, held longer than the median).")
    print("index  obs       met  n | VR mean  median | M mean  share>=1.5 | share ending nearer the pin's side")
    for sym in symbols:
        for label in PIN_OBS:
            g = [o for o in obs_by[(sym, label)] if None not in (o["p"]["prox"], o["p"]["lead"], o["p"]["held"])]
            if len(g) < 12:
                continue
            mp, ml, mh = (median([o["p"][k] for o in g]) for k in ("prox", "lead", "held"))
            for k in range(4):
                c = [o for o in g if (o["p"]["prox"] <= mp) + (o["p"]["lead"] > ml) + (o["p"]["held"] > mh) == k]
                vr, M = [o["o"]["VR"] for o in c], [o["o"]["M"] for o in c]
                print(f"{sym:<6} {label:<9} {k:>3} {len(c):>2} | {_s(_m(vr))} {_s(_m(vr, median))} | {_s(_m(M))}"
                      f" {_s(_m([1.0 if v >= BIG else 0.0 for v in M]))}       | {_s(_m([o['o']['toward'] for o in c]))}")
    print("\nT6  Does the index end on the pin's side of where it started? 0.50 is what no attraction gives.")
    print("index  obs       spot-to-pin distance  n | share toward the pin")
    for sym in symbols:
        for label in PIN_OBS:
            g = obs_by[(sym, label)]
            every = [o["o"]["toward"] for o in g if o["o"]["toward"] is not None]
            print(f"{sym:<6} {label:<9} {'all':<20} {len(every):>2} | {_s(_m(every))}")
            for name, t in zip(("nearest third", "middle third", "farthest third"), terciles(g, "prox")):
                v = [o["o"]["toward"] for o in t if o["o"]["toward"] is not None]
                print(f"{sym:<6} {label:<9} {name:<20} {len(v):>2} | {_s(_m(v))}")


def selftest() -> int:
    def sess(sym, day, exp, left, S, pin=20000.0, sigma=0.2):
        rows = []
        for t in SLOTS:
            mins = (datetime(exp.year, exp.month, exp.day, 15, 30) - datetime(day.year, day.month, day.day, int(t[:2]), int(t[3:]))).total_seconds() / 60
            rows.append({"symbol": sym, "day": day.isoformat(), "tname": t, "valid": "1", "S": str(S(t)), "sigma_atm": str(sigma),
                         "T_minutes": str(mins), "dte_cal": str((exp - day).days), "dte_sess": str(left), "T_g": str(pin),
                         "T_g_lead": "0.2", "T_g_share": "0.15", "put_wall": "19800", "call_wall": "20300",
                         "wall_defined": "1", "wall_inverted": "0"})
        return rows
    d1, d2 = date(2025, 4, 2), date(2025, 4, 3)
    # after 10:00 on expiry day the index steps +a, -a, ... with a chosen so realised variance equals implied: VR = 1
    a = 20000.0 * 0.2 * math.sqrt(15 / YEAR_MIN)

    def zig(t, bump=0.0):
        k = SLOTS.index(t) - SLOTS.index("10:00")
        return 20000.0 if k <= 0 else 20000.0 + (a if k % 2 else 0.0) + bump
    base = sess("NIFTY", d1, d2, 1, lambda t: 19990.0) + sess("NIFTY", d2, d2, 0, zig)
    later = sess("NIFTY", d1, d2, 1, lambda t: 19990.0) + sess("NIFTY", d2, d2, 0, lambda t: zig(t, 40.0))
    x, y = observe(load(base)["NIFTY"], d2, 0, "10:00"), observe(load(later)["NIFTY"], d2, 0, "10:00")
    checks = {"VR is 1 when realised equals implied": abs(x["o"]["VR"] - 1.0) < 1e-9,
              "a zig-zag ends where it began, so straightness is small": x["o"]["ER"] < 0.1,
              "largest excursion is one 15-minute sigma over the span": abs(x["o"]["M"] - math.sqrt(15 / 315)) < 1e-9,
              "PREFIX: later runs change no predictor": x["p"] == y["p"],
              "later runs do change the outcome": x["o"]["M"] != y["o"]["M"],
              "held counts back into the session before": x["p"]["held"] == 27.0,
              "gap is measured 15:15 to 09:30": abs(x["p"]["gap_abs"] - 10.0 / (20000.0 * 0.2 * math.sqrt(330 / YEAR_MIN))) < 1e-9,
              "rank correlation of a rising pair is +1": abs(spearman(list(range(12)), [v * v for v in range(12)])[0] - 1.0) < 1e-12}
    for name, good in checks.items():
        print(f"  {'PASS' if good else 'FAIL'} {name}")
    good = all(checks.values())
    print(f"EXPLORE1 SELFTEST {'PASS' if good else 'FAIL'} ({sum(checks.values())}/{len(checks)})")
    return 0 if good else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--file")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    path_ = os.path.expanduser(a.file)
    with open(path_, "rb") as fh:
        got = hashlib.sha256(fh.read()).hexdigest()
    if got != FROZEN_SHA256:
        print(f"STOP: not the pin study's run file. sha256 {got}")
        return 2
    with open(path_, newline="", encoding="utf-8") as fh:
        data = load(list(csv.DictReader(fh)))
    print("EXPLORE-1 (exploratory, price paths only, no option P&L). File hash matches.")
    report(collect(data), data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
