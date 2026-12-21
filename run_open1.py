#!/usr/bin/env python3
"""OPEN-1: the first 45 minutes of the entry day as the choice of side at the 10:00 entry. EXPLORATORY, IN-SAMPLE.

The frozen definition is docs/research/s110/meridian_trade_OPEN1_first45_entry_side_v0.1_FOR_FREEZE_2026-12-21.md
(operator, 2026-12-21 07:49 IST: "freeze"). The same thirteen weeks and 184 positions on which the reading was found
(register addendum 82): it can show the idea failing; it cannot confirm it. No position is repriced: each keeps its
recorded result (0.30 delta, 1 % wide, one lot, 2 x stop, 13:30 expiry-day close).

One database read: the one-minute index snapshots, 09:15 to 10:00 IST, of the baseline's entry days. No index level
is printed or stored.

  python3 -u run_open1.py
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
from collections import Counter
from datetime import date, datetime, time

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_pm1_stage0 as PM  # noqa: E402

VERSION = "OPEN1-v1 (definition v0.1)"
DEFINITION_SHA256 = "4794c9fa00fed374557b748379c1ad60336a67b31f9cdf22d8ddecc92ac43a97"
FROM = date(2026, 8, 24)
T0, T1 = time(9, 15), time(10, 0)                                # the candle: at or after 09:15, before 10:00
MIN_POINTS = 30
STRONG_SHARE = 0.75
DRAWS, SEED = 20000, 20261221
SIDE_OF = {"GREEN": "PUT", "RED": "CALL"}
OTHER = {"PUT": "CALL", "CALL": "PUT"}


# ------------------------------------------------------------------ the candle
def candle_of(points: list) -> dict:
    """points: [(time of day IST, level)] of one day. Only those at or after 09:15 and before 10:00 are used."""
    xs = [v for t, v in sorted(points) if T0 <= t < T1]
    if len(xs) < MIN_POINTS or xs[-1] == xs[0]:
        return {"colour": "NONE", "strong": False, "n": len(xs)}
    rng = max(xs) - min(xs)
    return {"colour": "GREEN" if xs[-1] > xs[0] else "RED", "strong": rng > 0 and abs(xs[-1] - xs[0]) / rng >= STRONG_SHARE, "n": len(xs)}


# ------------------------------------------------------------------ the arms
def arms_of(entries: list) -> dict:
    """entries: [{"week", "left", "colour", "strong", "PUT": position or None, "CALL": position or None}]."""
    out = {"BOTH": [], "OPEN-SIDE": [], "MIRROR": [], "STRONG": []}
    for e in entries:
        out["BOTH"] += [e[s] for s in ("PUT", "CALL") if e[s] is not None]
        side = SIDE_OF.get(e["colour"])
        if side is None:
            continue
        if e[side] is not None:
            out["OPEN-SIDE"].append(e[side])
            if e["strong"]:
                out["STRONG"].append(e[side])
        if e[OTHER[side]] is not None:
            out["MIRROR"].append(e[OTHER[side]])
    return out


def measures(ps: list) -> dict:
    by_week = Counter()
    for p in ps:
        by_week[p["week"]] += p["rupees"]
    total = sum(p["rupees"] for p in ps)
    return {"n": len(ps), "rupees": total, "wins": sum(p["rupees"] > 0 for p in ps), "stops": sum(p["stopped"] for p in ps),
            "losses": sum(p["rupees"] for p in ps if p["rupees"] < 0), "worst_week": min(by_week.values()) if by_week else 0.0,
            "per_position": total / len(ps) if ps else None, "puts": sum(p["side"] == "PUT" for p in ps)}


def weeks_better(a: list, b: list, weeks: list) -> int:
    """In how many of `weeks` the positions of a made strictly more than those of b."""
    wa, wb = Counter(), Counter()
    for p in a:
        wa[p["week"]] += p["rupees"]
    for p in b:
        wb[p["week"]] += p["rupees"]
    return sum(wa[w] > wb[w] for w in weeks)


def random_sides(entries: list, draws: int = DRAWS, seed: int = SEED) -> list:
    """[(rupees, sum of losses)] of random side choices at the entries where OPEN-SIDE holds a position, keeping its
    own number of put spreads. Only entries that have both sides can be drawn; the others keep OPEN-SIDE's position."""
    held = [e for e in entries if SIDE_OF.get(e["colour"]) and e[SIDE_OF[e["colour"]]] is not None]
    free = [e for e in held if e["PUT"] is not None and e["CALL"] is not None]
    fixed = [e[SIDE_OF[e["colour"]]] for e in held if e not in free]
    k = sum(SIDE_OF[e["colour"]] == "PUT" for e in free)
    base = (sum(p["rupees"] for p in fixed), sum(p["rupees"] for p in fixed if p["rupees"] < 0))
    rng, out, idx = random.Random(seed), [], list(range(len(free)))
    for _ in range(draws):
        puts = set(rng.sample(idx, k))
        r = [free[i]["PUT" if i in puts else "CALL"]["rupees"] for i in idx]
        out.append((base[0] + sum(r), base[1] + sum(x for x in r if x < 0)))
    return out


def place(mine: float, others: list) -> float:
    """The per cent of the random outcomes strictly beaten (higher is better for rupees and for the sum of losses)."""
    return 100.0 * sum(mine > x for x in others) / len(others) if others else None


def reading(p) -> str:
    return "none" if p is None else "above random" if p >= 95 else "above most random draws" if p >= 80 else "not told apart from random"


# ------------------------------------------------------------------ build
def build(symbol: str, store: dict, cls: list, read=None) -> dict:
    import replay_situations as RS
    import run_x1_put_wall as X1
    read = read or RS.psql_json
    hi = date.fromisoformat(X1.WINDOW_END[symbol])
    rates = {(i, e): v for i, e, v in store["rates"]}
    ents, lives = {}, []
    for p in store["positions"]:
        if p["method"] != "DELTA-0.30":
            continue
        L = PM.life(p, rates)
        if L is None:
            continue
        lives.append(L)
        day = datetime.fromisoformat(p["entry_ts"]).date()
        RS.refuse_reserved(symbol, day)
        assert FROM <= day < hi, f"{symbol} {day} is outside the window"
        e = ents.setdefault((p["week"], int(p["cohort"])), {"week": p["week"], "left": int(p["cohort"]), "day": day, "PUT": None, "CALL": None})
        e[p["side"]] = {"week": p["week"], "left": int(p["cohort"]), "side": p["side"], "rupees": float(L["rupees"]), "stopped": bool(L["stopped"])}
    import run_read1_stage0 as RD
    pts = {}
    for a, b in RD.chunks(FROM, hi, 31):                           # one bounded read a month; only the first 45 minutes of each day
        for r in read("select ts, spot from public.market_spot_snapshots "
                      f"where symbol = '{symbol}' and {RD.rng('ts', a, b)} and spot is not null "
                      "and (ts at time zone 'Asia/Kolkata')::time >= time '09:15' and (ts at time zone 'Asia/Kolkata')::time < time '10:00'"):
            t = RS.ts(r["ts"]).astimezone(RS.IST)
            pts.setdefault(t.date(), []).append((t.time(), float(r["spot"])))
    entries = []
    for key in sorted(ents, key=lambda k: (ents[k]["day"], k)):
        e = ents[key]
        e.update(candle_of(pts.get(e["day"], [])))
        entries.append(e)
    taken = {(c["week"], int(c["sessions_left"])): c["decision"] for c in cls if c["decision"] in ("PUT", "CALL")}
    with_entry = []
    for e in entries:
        d = taken.get((e["week"], e["left"]))
        if d is not None and e[d] is not None:
            fav = SIDE_OF.get(e["colour"])
            with_entry.append(dict(e[d], candle="NONE" if fav is None else "AGREES" if fav == d else "OPPOSES"))
    return {"symbol": symbol, "entries": entries, "arms": arms_of(entries), "lives": lives, "with_entry": with_entry, "hi": hi,
            "weeks": sorted({e["week"] for e in entries})}


# ------------------------------------------------------------------ report
def row(name: str, m: dict) -> str:
    pp = "      -" if m["per_position"] is None else f"{m['per_position']:>7,.0f}"
    return (f"  {name:<10} positions {m['n']:>3} (puts {m['puts']:>2}) | rupees {m['rupees']:>9,.0f} | wins {m['wins']:>3} | stops {m['stops']:>3} | "
            f"sum of losses {m['losses']:>9,.0f} | worst week {m['worst_week']:>8,.0f} | per position {pp}")


def report(res: dict, rnd: dict) -> list:
    Lr = []
    for sym, r in res.items():
        a = r["arms"]
        Lr.append(f"\n===== {sym} =====")
        Lr.append(f"entries {len(r['entries'])}; candle: " + ", ".join(f"{k} {n}" for k, n in sorted(Counter(e["colour"] for e in r["entries"]).items()))
                  + f"; strong {sum(e['strong'] for e in r['entries'])}; fewest snapshots in a window {min(e['n'] for e in r['entries'])}")
        for name in ("BOTH", "OPEN-SIDE", "MIRROR", "STRONG"):
            Lr.append(row(name, measures(a[name])))
        mo, mm = measures(a["OPEN-SIDE"]), measures(a["MIRROR"])
        Lr.append(f"  OPEN-SIDE less MIRROR: {mo['rupees'] - mm['rupees']:+,.0f} rupees; OPEN-SIDE did better in {weeks_better(a['OPEN-SIDE'], a['MIRROR'], r['weeks'])} of {len(r['weeks'])} weeks, "
                  f"MIRROR in {weeks_better(a['MIRROR'], a['OPEN-SIDE'], r['weeks'])}")
        pr, pl = place(mo["rupees"], [x[0] for x in rnd[sym]]), place(mo["losses"], [x[1] for x in rnd[sym]])
        xs = sorted(x[0] for x in rnd[sym])
        Lr.append(f"  against {len(xs):,} random side choices: rupees place {pr:.1f} ({reading(pr)}); sum of losses place {pl:.1f} ({reading(pl)}); "
                  f"random rupees 5th {xs[int(0.05 * len(xs))]:,.0f}, median {xs[len(xs) // 2]:,.0f}, 95th {xs[int(0.95 * len(xs))]:,.0f}")
        Lr.append("  the positions ENTRY-1 took, by the candle (described only): " + ("none" if not r["with_entry"] else "; ".join(
            f"{k} {len(g)}: {sum(p['rupees'] for p in g):+,.0f}, {sum(p['rupees'] > 0 for p in g)} won"
            for k in ("AGREES", "OPPOSES", "NONE") for g in [[p for p in r["with_entry"] if p["candle"] == k]] if g)))
    if len(res) > 1:
        syms = list(res)
        Lr.append("\n===== BOTH INDICES =====")
        for name in ("BOTH", "OPEN-SIDE", "MIRROR", "STRONG"):
            Lr.append(row(name, measures([p for s in syms for p in res[s]["arms"][name]])))
        mo = measures([p for s in syms for p in res[s]["arms"]["OPEN-SIDE"]])
        mm = measures([p for s in syms for p in res[s]["arms"]["MIRROR"]])
        pair = [tuple(sum(rnd[s][i][j] for s in syms) for j in (0, 1)) for i in range(min(len(rnd[s]) for s in syms))]
        pr, pl = place(mo["rupees"], [x[0] for x in pair]), place(mo["losses"], [x[1] for x in pair])
        Lr.append(f"  OPEN-SIDE less MIRROR: {mo['rupees'] - mm['rupees']:+,.0f} rupees")
        Lr.append(f"  against random side choices (draw i of one index with draw i of the other): rupees place {pr:.1f} ({reading(pr)}); sum of losses place {pl:.1f} ({reading(pl)})")
    return Lr


def evidence(res: dict) -> str:
    out = {"version": VERSION, "indices": {sym: [{"week": e["week"], "left": e["left"], "day": e["day"].isoformat(), "colour": e["colour"], "strong": e["strong"],
                                                  "points": e["n"], "put": e["PUT"], "call": e["CALL"]} for e in r["entries"]] for sym, r in res.items()}}
    return json.dumps(out, indent=1, sort_keys=True)


def checks(res: dict, rnd: dict) -> list:
    out = []
    for sym, r in res.items():
        a = r["arms"]
        sides = all(int(round(float(sum(L["rupees"] for L in r["lives"] if L["side"] == s)))) == want for s, want in PM.RECORDED.get(sym, {}).items())
        coloured = [e for e in r["entries"] if e["colour"] in SIDE_OF]
        out += [(f"{sym}: 92 positions at 46 entries, and their totals by side equal stage 0's record", sides and len(r["lives"]) == 92 and len(r["entries"]) == 46),
                (f"{sym}: no entry day on or after the window end", all(e["day"] < r["hi"] for e in r["entries"])),
                (f"{sym}: OPEN-SIDE and MIRROR together are every position at an entry with a colour",
                 len(a["OPEN-SIDE"]) + len(a["MIRROR"]) == sum((e["PUT"] is not None) + (e["CALL"] is not None) for e in coloured) > 0
                 and abs(measures(a["OPEN-SIDE"])["rupees"] + measures(a["MIRROR"])["rupees"] - sum(p["rupees"] for e in coloured for p in (e["PUT"], e["CALL"]) if p)) < 1e-6),
                (f"{sym}: every candle has at least {MIN_POINTS} snapshots or is NONE", all(e["n"] >= MIN_POINTS or e["colour"] == "NONE" for e in r["entries"])),
                (f"{sym}: {DRAWS:,} random draws", len(rnd[sym]) == DRAWS)]
    return out


def main() -> int:
    import run_entry_join as J
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_OPEN1_first45_entry_side_v0.1_FOR_FREEZE_2026-12-21.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}. EXPLORATORY, IN-SAMPLE: the same weeks the reading was found on.")
    if got != DEFINITION_SHA256:
        return 1
    s1, res, rnd = os.path.join(ENGINE, "runtime", "s1"), {}, {}
    for sym in ("NIFTY", "SENSEX"):
        cls, _, _ = J.load(sym)
        with open(os.path.join(s1, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            store = json.load(fh)
        res[sym] = build(sym, store, cls)
        rnd[sym] = random_sides(res[sym]["entries"])
    print("\n".join(report(res, rnd)))
    body = evidence(res)
    with open(os.path.join(s1, "OPEN1-entries.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"\nwritten runtime/s1/OPEN1-entries.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    ok = True
    for name, good in checks(res, rnd):
        ok &= good
        print(f"check: {name}: {'YES' if good else 'NO'}")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
