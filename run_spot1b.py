#!/usr/bin/env python3
"""SPOT-1b: does a candle's far end hold better than a plain level at the same distance? EXPLORATORY.

The frozen definition is docs/research/s110/meridian_trade_SPOT1b_chance_comparison_v0.1_FOR_FREEZE_2026-12-20.md
(frozen by the operator 2026-12-20 06:40 IST: "freeze"). This file builds what that text defines and nothing else.
Same table, sessions, candles and window as SPOT-1 (run_spot1.py); real bars only.

Entry timestamp expression (rule 0a): a level's distance uses the candle's own bars and the ranges of EARLIER candles
only; every break is read from bars whose index is at or after the candle's end index.

  far end     green: the candle's low (side "dn"); red: its high (side "up"). d = distance from the close, in units of r
  r           median range of the previous 20 candles of the same kind (75-minute: same time slot)
  mirror      the level at the same d on the other side of the close
  baseline    the share of ALL candles of the same kind and slot after which a level at that d, on that side,
              measured in that candle's own r, was broken in the same look-ahead

  python3 -u run_spot1b.py
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from bisect import bisect_right
from datetime import date, timedelta
from statistics import median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_spot1 as S  # noqa: E402

VERSION = "SPOT1B-v1 (definition v0.1)"
DEFINITION_SHA256 = "7ac60e9bca52cd7492fb094f8ad4fdb91bad5281302dd77b1637b5c28f43ba5d"
KINDS = ("75m", "F45", "D")
LOOKS = {k: S.LOOKS[k] for k in KINDS}
MEASURES = ("traded", "closed")
STRONG = ("75-85", "85-95", ">=95")
ROWS = S.BANDS + ("STRONG",)
PRIMARY = [("75m", "same session"), ("75m", "to next session end"), ("F45", "same session"), ("F45", "to next session end"),
           ("D", "1 session"), ("D", "2 sessions")]
DECIDING = ("75m", "F45")
Z = 2.0
MIN_DISCORDANT = 4                               # below this the mirror comparison cannot reach Z even if all go one way
OTHER = {"dn": "up", "up": "dn"}
NEG = float("-inf")


# ------------------------------------------------------------------ per candle
def add_refs(cands: list) -> None:
    """r = median range of the previous 20 candles of the same kind and slot; None without 20 earlier ones."""
    seen = {}
    for c in cands:
        past = seen.setdefault(c["slot"], [])
        m = median(past[-S.SIZE_BACK:]) if len(past) >= S.SIZE_BACK else None
        c["r"] = m if m and m > 0 else None
        past.append(c["h"] - c["l"])


def windows(c: dict, span: dict, days: list, pos: dict, by_kind: dict) -> list:
    """[(look-ahead, a, b, closers)]: the same look-aheads as run_spot1.outcomes_of, wholly inside held sessions."""
    out, i = [], pos[c["day"]]

    def put(name, a, b, closers):
        if b > a:
            out.append((name, a, b, [x for x in closers if c["b"] < x["b"] <= b]))
    if c["kind"] in ("75m", "F45"):
        same = [x for x in by_kind["75m"] if x["day"] == c["day"] and x["b"] > c["b"]]
        put("same session", c["b"], span[c["day"]][1], same)
        if S.unbroken(days, i, i + 1):
            put("to next session end", c["b"], span[days[i + 1]][1], same + [x for x in by_kind["75m"] if x["day"] == days[i + 1]])
    else:
        for n in (1, 2, 3, 5):
            if S.unbroken(days, i, i + n):
                put(f"{n} session" + ("s" if n > 1 else ""), c["b"], span[days[i + n]][1], [x for x in by_kind["D"] if c["day"] < x["day"] <= days[i + n]])
    return out


def excursions(c: dict, stream: list, a: int, b: int, closers: list) -> dict:
    """How far beyond the close, in units of r, price went on each side after the candle: traded and on a close."""
    assert a >= c["b"], "a look-ahead may not start inside the candle"
    C, r = c["c"], c["r"]
    lo, hi = min(stream[i][3] for i in range(a, b)), max(stream[i][2] for i in range(a, b))
    cl = [x["c"] for x in closers]
    return {"traded": {"dn": (C - lo) / r, "up": (hi - C) / r},
            "closed": {"dn": (C - min(cl)) / r if cl else NEG, "up": (max(cl) - C) / r if cl else NEG}}


def far_of(c: dict) -> tuple:
    """(side, d): the far end's side and its distance from the close in units of r."""
    if c["c"] > c["o"]:
        return "dn", (c["c"] - c["l"]) / c["r"]
    return "up", (c["h"] - c["c"]) / c["r"]


def broken(exc: float, d: float) -> bool:
    return exc > d                               # beyond the level; touching it is not a break


# ------------------------------------------------------------------ the study
def study(by_kind: dict, stream: list, span: dict, days: list) -> tuple:
    """-> (cells, parity). cells[(kind, look, measure, row)] = counts for comparisons A and B."""
    pos = {d: i for i, d in enumerate(days)}
    obs, base = [], {}                           # base[(kind, slot, look, measure, side)] = [excursion of every candle]
    parity = {"closed checked": 0, "closed differ": 0, "taken out first but not traded through": 0}
    for kind in KINDS:
        add_refs(by_kind[kind])
        for c in by_kind[kind]:
            if c["r"] is None or c["h"] - c["l"] <= 0:
                continue
            col = S.colour_of(c)
            old = S.outcomes_of(c, stream, span, days, pos, by_kind) if col else {}
            for look, a, b, closers in windows(c, span, days, pos, by_kind):
                exc = excursions(c, stream, a, b, closers)
                for m in MEASURES:
                    for side in ("dn", "up"):
                        base.setdefault((kind, c["slot"], look, m, side), []).append(exc[m][side])
                if col is None:
                    continue
                side, d = far_of(c)
                obs.append((kind, c["slot"], look, S.band_of(S.body_share(c)), side, d, exc))
                parity["closed checked"] += 1
                parity["closed differ"] += broken(exc["closed"][side], d) != old[look][1]
                parity["taken out first but not traded through"] += old[look][0] == "TAKEN_OUT" and not broken(exc["traded"][side], d)
    for v in base.values():
        v.sort()
    cells = {}
    for kind, slot, look, band, side, d, exc in obs:
        for m in MEASURES:
            pool = base[(kind, slot, look, m, side)]
            p = (len(pool) - bisect_right(pool, d)) / len(pool)
            far, mir = broken(exc[m][side], d), broken(exc[m][OTHER[side]], d)
            for row in (band, "STRONG") if band in STRONG else (band,):
                x = cells.setdefault((kind, look, m, row), {"n": 0, "far": 0, "mirror": 0, "far_only": 0, "mirror_only": 0, "E": 0.0, "V": 0.0})
                x["n"] += 1
                x["far"] += far
                x["mirror"] += mir
                x["far_only"] += far and not mir
                x["mirror_only"] += mir and not far
                x["E"] += p
                x["V"] += p * (1 - p)
    return cells, parity


def z_a(x: dict):
    m = x["far_only"] + x["mirror_only"]
    return None if m == 0 else (x["far_only"] - x["mirror_only"]) / math.sqrt(m)


def z_b(x: dict):
    return None if x["V"] <= 0 else (x["far"] - x["E"]) / math.sqrt(x["V"])


def can_tell(x: dict, comp: str) -> bool:
    if comp == "A":
        return x["far_only"] + x["mirror_only"] >= MIN_DISCORDANT
    return x["V"] > 0 and (0 - x["E"]) / math.sqrt(x["V"]) <= -Z


def label(xs: list, comp: str) -> str:
    """xs: the same cell on each index. Both indices are needed for a label."""
    if len(xs) < 2 or any(x is None for x in xs):
        return "NEEDS BOTH INDICES"
    zs = [z_a(x) if comp == "A" else z_b(x) for x in xs]
    if all(z is not None and z <= -Z for z in zs):
        return "HOLDS BETTER"
    if all(z is not None and z >= Z for z in zs):
        return "HOLDS WORSE"
    if not all(can_tell(x, comp) for x in xs):
        return "CANNOT TELL"
    return "NOT SHOWN"


def decision(results: dict) -> tuple:
    """Section 7: comparison B, HOLDS BETTER in a 75-minute or first-45 primary cell, the other measure the same sign."""
    hits = []
    for kind, look in PRIMARY:
        if kind not in DECIDING:
            continue
        for m in MEASURES:
            other = MEASURES[1 - MEASURES.index(m)]
            xs = [r["cells"].get((kind, look, m, "STRONG")) for r in results.values()]
            ys = [r["cells"].get((kind, look, other, "STRONG")) for r in results.values()]
            if label(xs, "B") == "HOLDS BETTER" and all(y is not None and y["far"] < y["E"] for y in ys):
                hits.append(f"{kind} {look} {m}")
    return ("CONTINUES" if hits else "STOPS"), hits


# ------------------------------------------------------------------ load and report
def load(symbol: str, read=None) -> dict:
    """The same sessions and candles as run_spot1.build."""
    import replay_situations as RS
    import run_x1_put_wall as X1
    read = read or RS.psql_json
    end_excl = date.fromisoformat(X1.WINDOW_END[symbol])
    RS.refuse_reserved(symbol, end_excl - timedelta(days=1))
    rows = [r for r in S.read_rows(symbol, S.READ_FROM, end_excl, read) if r[0].date() < end_excl]
    good, dropped, _ = S.sessions_of(rows)
    for d in good:
        RS.refuse_reserved(symbol, d)
        assert d < end_excl
    bad, _ = S.contaminated(symbol, sorted(good), read, RS.ts)
    for d in bad:
        dropped[d] = "contamination"
        del good[d]
    stream, span, days = S.stream_of(good)
    by_kind, _ = S.candles_of(stream, span, days, dropped, end_excl)
    cells, parity = study(by_kind, stream, span, days)
    return {"symbol": symbol, "days": days, "cells": cells, "parity": parity, "end_excl": end_excl}


def fz(z) -> str:
    return "    -" if z is None else f"{z:+5.1f}"


def report(res: dict) -> list:
    L, cells, days = [], res["cells"], res["days"]
    L.append(f"\n===== {res['symbol']} =====")
    L.append(f"sessions used {len(days)}" + (f", {days[0]} to {days[-1]}" if days else "") + f"; window ends before {res['end_excl']}")
    L.append("A = far end against its mirror (same distance, other side). B = far end against any level at that distance and side.")
    for kind in KINDS:
        for look in LOOKS[kind]:
            for m in MEASURES:
                L.append(f"\n--- {res['symbol']} | {S.KIND_NAME[kind]} | {look} | {m} through ---")
                L.append(f"{'body':<7}{'n':>5} {'far':>5} {'mirror':>7} {'far only':>9} {'mir only':>9} {'zA':>6} | {'O':>5} {'E':>7} {'O/E':>6} {'zB':>6}")
                for row in ROWS:
                    x = cells.get((kind, look, m, row))
                    if not x or not x["n"]:
                        L.append(f"{row:<7}{0:>5}")
                        continue
                    ratio = f"{x['far'] / x['E']:.2f}" if x["E"] > 0 else "-"
                    L.append(f"{row:<7}{x['n']:>5} {x['far']:>5} {x['mirror']:>7} {x['far_only']:>9} {x['mirror_only']:>9} {fz(z_a(x)):>6} | "
                             f"{x['far']:>5} {x['E']:>7.1f} {ratio:>6} {fz(z_b(x)):>6}")
    return L


def checks(res: dict, spot1_sessions) -> list:
    p, cells = res["parity"], res["cells"]
    out = [("closed-through agrees with SPOT-1's own function on every candle", p["closed checked"] > 0 and p["closed differ"] == 0),
           ("no candle is taken out first without being traded through", p["taken out first but not traded through"] == 0),
           ("far = far only + both, mirror = mirror only + both, in every cell", all(x["far"] - x["far_only"] == x["mirror"] - x["mirror_only"] for x in cells.values())),
           ("STRONG is the sum of its three bands", all(
               (cells.get((k, lk, m, "STRONG")) or {"n": 0})["n"] == sum((cells.get((k, lk, m, b)) or {"n": 0})["n"] for b in STRONG)
               for k in KINDS for lk in LOOKS[k] for m in MEASURES)),
           ("no session on or after the window end", all(d < res["end_excl"] for d in res["days"]))]
    if spot1_sessions is not None:
        out.append((f"the same sessions as SPOT-1 ({spot1_sessions})", len(res["days"]) == spot1_sessions))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", default="ALL", choices=("NIFTY", "SENSEX", "ALL"))
    args = ap.parse_args()
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_SPOT1b_chance_comparison_v0.1_FOR_FREEZE_2026-12-20.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}")
    if got != DEFINITION_SHA256:
        return 1
    ok, results = True, {}
    for sym in (("NIFTY", "SENSEX") if args.symbol == "ALL" else (args.symbol,)):
        res = results[sym] = load(sym)
        print("\n".join(report(res)))
        prev = os.path.join(ENGINE, "runtime", "s1", f"SPOT1-{sym}.json")
        s1 = json.load(open(prev, encoding="utf-8"))["sessions"] if os.path.exists(prev) else None
        for name, good in checks(res, s1):
            ok &= good
            print(f"check: {name}: {'YES' if good else 'NO'}")
        body = json.dumps({"version": VERSION, "symbol": sym, "sessions": len(res["days"]), "parity": res["parity"],
                           "cells": [dict(zip(("kind", "look", "measure", "row"), k), **v) for k, v in sorted(res["cells"].items())]}, indent=1, sort_keys=True)
        path = os.path.join(ENGINE, "runtime", "s1", f"SPOT1B-{sym}.json")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
        print(f"written runtime/s1/SPOT1B-{sym}.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    print("\n===== LABELS: strong candles (body 75 % and over), primary cells =====")
    print(f"{'cell':<44}{'A (mirror)':<22}{'B (any level)':<22}" + "".join(f"{s + ' zA/zB O/E':>24}" for s in results))
    for kind, look in PRIMARY:
        for m in MEASURES:
            xs = [r["cells"].get((kind, look, m, "STRONG")) for r in results.values()]
            tail = "".join(f"{(fz(z_a(x)) + '/' + fz(z_b(x)) + ' ' + (format(x['far'] / x['E'], '.2f') if x['E'] > 0 else '-')) if x else '-':>24}" for x in xs)
            print(f"{kind + ' | ' + look + ' | ' + m:<44}{label(xs, 'A'):<22}{label(xs, 'B'):<22}{tail}")
    if len(results) == 2:
        verdict, hits = decision(results)
        print(f"\nSECTION 7: the candle line {verdict}" + (f" (on: {'; '.join(hits)})" if hits else ""))
    print(f"checks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
