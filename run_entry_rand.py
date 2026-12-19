#!/usr/bin/env python3
"""RAND-1: is ENTRY-1's result better than random choices of the same size? File only. EXPLORATORY: used weeks.

Three separate comparisons, each against the registered ENTRY-1 classification (run_entry_join.load refuses any other):

  A  random participation   the same NUMBER of positions, drawn from all the index's baseline positions (any entry,
                            any side). Answers: is it just trading less?
  B  matched entries        the same number of call and put spreads at each sessions-left, on RANDOM entries of that
                            sessions-left (never both sides of one entry). Answers: did it pick better entries?
  C  side selection         MERIDIAN's own entries, the sides dealt at random with the same number of calls and puts.
                            Every possible deal is counted, not sampled. Answers: did it pick the better side?

A and B: DRAWS random draws per index, seed fixed below. "Place" is the share of random outcomes that MERIDIAN beat
(strictly), in per cent. The reading lines were written before the run: 95 or more "above random"; 80 to under 95
"above most random draws"; otherwise "not told apart from random". Draws ignore that positions of one week move
together, so the spread of random outcomes is understated; with 21 positions this is description, not proof.

  python3 run_entry_rand.py
"""
from __future__ import annotations

import itertools
import random
import sys
from decimal import Decimal

import run_entry_join as J

VERSION = "RAND-1-v1"
SEED = 20261219
DRAWS = 20000
MEASURES = (("rupees", "rupees", +1), ("losses", "sum of losses", +1), ("drawdown", "largest fall", -1),
            ("per_lakh_day", "rupees per lakh-day", +1), ("stopped", "positions stopped", -1))


def meridian_keys(cls: list) -> list:
    return [(c["week"], str(c["sessions_left"]), c["decision"]) for c in cls if c["decision"] != "FLAT"]


def draw_a(rng, n: int, results: dict) -> list:
    return rng.sample(sorted(results), n)


def draw_b(rng, cls: list, mine: list) -> list:
    """For each sessions-left: as many distinct random entries as MERIDIAN held there, its calls and puts dealt among them."""
    out = []
    for k in sorted({m[1] for m in mine}):
        sides = [m[2] for m in mine if m[1] == k]
        pool = sorted(c["week"] for c in cls if str(c["sessions_left"]) == k)
        weeks = rng.sample(pool, len(sides))
        rng.shuffle(sides)
        out += [(w, k, s) for w, s in zip(weeks, sides)]
    return out


def deals_c(mine: list) -> list:
    """Every way to deal MERIDIAN's own number of puts over its own entries."""
    n_put = sum(1 for m in mine if m[2] == "PUT")
    out = []
    for puts in itertools.combinations(range(len(mine)), n_put):
        out.append([(m[0], m[1], "PUT" if i in puts else "CALL") for i, m in enumerate(mine)])
    return out


def place(mine, others: list, sign: int) -> float:
    """Per cent of `others` that `mine` strictly beat. sign +1: higher is better; -1: lower is better."""
    vals = [v for v in others if v is not None]
    if mine is None or not vals:
        return float("nan")
    return 100.0 * sum(1 for v in vals if (mine - v) * sign > 0) / len(vals)


def reading(p: float) -> str:
    return "above random" if p >= 95 else "above most random draws" if p >= 80 else "not told apart from random"


def pct(vals: list, q: float):
    v = sorted(x for x in vals if x is not None)
    return v[min(len(v) - 1, int(q * len(v)))] if v else None


def show(title: str, mine: dict, sets: list, measures=MEASURES) -> dict:
    print(f"\n{title}  ({len(sets):,} random outcomes)")
    print("   measure               |  MERIDIAN | random: 5th pct    median  95th pct | place | reading")
    out = {}
    for key, name, sign in measures:
        vals = [s[key] for s in sets]
        p = place(mine[key], vals, sign)
        out[key] = p
        print(f"   {name:<21} | {J.n0(mine[key])} | {J.n0(pct(vals, 0.05), 16)} {J.n0(pct(vals, 0.5))} {J.n0(pct(vals, 0.95))} | {p:>5.1f} | {reading(p)}")
    return out


def add(a: dict, b: dict) -> dict:
    """Two indices together: rupees, losses, stops and lakh-days add; the fall is not combined."""
    md = a["lakh_days"] + b["lakh_days"]
    tot = a["rupees"] + b["rupees"]
    return {"rupees": tot, "losses": a["losses"] + b["losses"], "stopped": a["stopped"] + b["stopped"], "lakh_days": md,
            "per_lakh_day": tot / md if md else None, "drawdown": None}


def run(symbol: str, cls: list, results: dict, draws: int = DRAWS) -> dict:
    rng = random.Random(f"{SEED}-{symbol}")
    mine = meridian_keys(cls)
    me = J.stats([results[k] for k in mine])
    a = [J.stats([results[k] for k in draw_a(rng, len(mine), results)]) for _ in range(draws)]
    b = [J.stats([results[k] for k in draw_b(rng, cls, mine)]) for _ in range(draws)]
    c = [J.stats([results[k] for k in deal]) for deal in deals_c(mine)]
    return {"me": me, "A": a, "B": b, "C": c}


def main() -> int:
    got = {}
    for sym in ("NIFTY", "SENSEX"):
        cls, results, digest = J.load(sym)
        print(f"{VERSION} {sym}: classification sha256 {digest} (registered); seed {SEED}; {DRAWS:,} draws. EXPLORATORY: used weeks.")
        got[sym] = run(sym, cls, results)
        g = got[sym]
        print(f"MERIDIAN held {g['me']['n']} positions.")
        show(f"A. Random participation, {sym}", g["me"], g["A"])
        show(f"B. Matched entries, {sym}", g["me"], g["B"])
        show(f"C. Side selection on MERIDIAN's own entries, {sym} (every deal)", g["me"], g["C"])
        print()
    n, s = got["NIFTY"], got["SENSEX"]
    me = add(n["me"], s["me"])
    both = [m for m in MEASURES if m[0] != "drawdown"]
    print(f"{VERSION} BOTH INDICES (draw i of one index with draw i of the other; C: every pair of deals)")
    show("A. Random participation", me, [add(x, y) for x, y in zip(n["A"], s["A"])], both)
    show("B. Matched entries", me, [add(x, y) for x, y in zip(n["B"], s["B"])], both)
    show("C. Side selection", me, [add(x, y) for x in n["C"] for y in s["C"]], both)
    return 0


if __name__ == "__main__":
    sys.exit(main())
