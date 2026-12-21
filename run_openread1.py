#!/usr/bin/env python3
"""OPEN-READ-1: the Open Read. Four families, each watched from 09:15 to 09:55, read together at 10:00.

The frozen definition is docs/research/s110/meridian_trade_OPENREAD1_open_read_v0.1_FOR_FREEZE_2026-12-21.md
(operator, 2026-12-21 11:28 IST: "freeze").

Entries and results are the registered runtime/s1/OPEN1-entries.json, unchanged. Nothing is traded again.
Every row used has its time from 09:15 to 09:55 and, where the table has a stored-at time, was stored by 10:00.

One size rule for every change over the window: the net change (last less first) counts only if it is larger than
the median absolute change between consecutive rows of that same series in that window; fewer than four rows is
"no read".

Families (each CARRIES, FADES or None):
  gamma      V2 net gamma sign of each run: negative at every run with a sign, or positive first and negative last,
             CARRIES; positive at every run with a sign, FADES.
  structure  pin: the same pin strike first and last, and |price - pin| grew (CARRIES) or shrank (FADES).
             wall ahead (call wall on green, put wall on red): strike moved away (CARRIES) or toward price (FADES);
             or the same strike and its open interest fell (CARRIES) or rose (FADES).
             The family speaks when one part speaks and the other does not say the opposite.
  futures    the sheet's class of the last two completed sessions, with the basis of that contract over the window.
  breadth    advances less declines from the first row at or after 09:20: with the candle CARRIES, against FADES.

Score = families saying CARRIES less families saying FADES. CARRY group: +1 or more; FADE group: -1 or less.
D = the gap an entry in CARRY less the gap an entry in FADE. The claim says D is above zero.

  python3 -u run_openread1.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import os
import random
import statistics
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_open1g as G  # noqa: E402

VERSION = "OPENREAD1-v1 (definition v0.1)"
DEFINITION_SHA256 = "b0c72c44eaa290c877ff3545c65ba195d1ca387dd7678eb87dfcd9b2b4014dfd"
ENTRIES, ENTRIES_SHA256 = "OPEN1-entries.json", "3aa041fe1b15ee2fca30eebedaae475dc2f08ee0a91b39bfa6669b4a7a23a020"
W_FROM, W_TO, KNOWN_BY = time(9, 15), time(9, 55), time(10, 0)
BREADTH_FROM = time(9, 20)
MIN_ROWS = 4
DIRN = {"GREEN": 1, "RED": -1}
FAMILIES = ("gamma", "structure", "futures", "breadth")
BUILT = {"LONG_BUILD": 1, "SHORT_BUILD": -1}                      # positions opened, and which way
CLOSED = {"SHORT_COVER": 1, "LONG_UNWIND": -1}                    # positions closed, and which way price went
MIN_GROUP = 8
SHUFFLES, SEED, LINE = 2000, 20261221, 95
TOD = f"(ts at time zone 'Asia/Kolkata')::time >= time '{W_FROM}' and (ts at time zone 'Asia/Kolkata')::time <= time '{W_TO}'"


# ------------------------------------------------------------------ the size rule
def moved(series: list):
    """+1 rose, -1 fell, 0 no change of size, None no read. series: values in time order."""
    xs = [float(x) for x in series]
    if len(xs) < MIN_ROWS:
        return None
    step = statistics.median(abs(b - a) for a, b in zip(xs, xs[1:]))
    net = xs[-1] - xs[0]
    return 0 if abs(net) <= step else 1 if net > 0 else -1


# ------------------------------------------------------------------ the families
def gamma_vote(signs: list):
    """signs: 'POS' / 'NEG' of each run that has a sign, in time order."""
    s = [x for x in signs if x in ("POS", "NEG")]
    if not s:
        return None
    if all(x == "NEG" for x in s) or (s[0] == "POS" and s[-1] == "NEG"):
        return "CARRIES"
    return "FADES" if all(x == "POS" for x in s) else None


def pin_vote(cycles: list):
    """cycles: [{"pin", "spot"}] in time order."""
    c = [x for x in cycles if x.get("pin") is not None and x.get("spot") is not None]
    if len(c) < MIN_ROWS or float(c[0]["pin"]) != float(c[-1]["pin"]):
        return None
    m = moved([abs(float(x["spot"]) - float(x["pin"])) for x in c])
    return "CARRIES" if m == 1 else "FADES" if m == -1 else None


def wall_ahead(colour: str, cycles: list):
    """(first strike, last strike) of the wall in the candle's path, or None."""
    k = "cw" if colour == "GREEN" else "pw"
    c = [x for x in cycles if x.get(k) is not None]
    return (float(c[0][k]), float(c[-1][k])) if len(c) >= 2 else None


def wall_vote(colour: str, cycles: list, oi: list):
    w = wall_ahead(colour, cycles)
    if w is None or colour not in DIRN:
        return None
    if w[0] != w[1]:
        return "CARRIES" if (w[1] - w[0]) * DIRN[colour] > 0 else "FADES"
    m = moved(oi)
    return "CARRIES" if m == -1 else "FADES" if m == 1 else None


def join_parts(parts: list):
    got = {p for p in parts if p is not None}
    return "CARRIES" if got == {"CARRIES"} else "FADES" if got == {"FADES"} else None


def futures_vote(colour: str, state: str, basis_move):
    """state: the sheet's class; basis_move: moved() of the basis over the window."""
    if colour not in DIRN or basis_move is None:
        return None
    b = basis_move * DIRN[colour]                                  # +1 with the candle, -1 against, 0 no change
    if state in BUILT:
        with_candle = BUILT[state] == DIRN[colour]
        if with_candle and b >= 0:
            return "CARRIES"
        return "FADES" if (not with_candle and b <= 0) else None
    if state in CLOSED:
        with_candle = CLOSED[state] == DIRN[colour]
        if with_candle and b == 1:
            return "CARRIES"
        return "FADES" if (not with_candle and b == -1) else None
    return None


def breadth_vote(colour: str, net: list):
    m = moved(net)
    if colour not in DIRN or not m:
        return None
    return "CARRIES" if m * DIRN[colour] > 0 else "FADES"


def score_of(votes: dict) -> int:
    return sum(v == "CARRIES" for v in votes.values()) - sum(v == "FADES" for v in votes.values())


def group_of(score: int) -> str:
    return "CARRY" if score >= 1 else "FADE" if score <= -1 else "NO READ"


# ------------------------------------------------------------------ the judgement
def d_of(rows: list) -> dict:
    """rows: [(group, contribution)]."""
    by = {g: [c for gg, c in rows if gg == g] for g in ("CARRY", "FADE", "NO READ")}
    gap = {g: G.gap_per_entry(by[g]) for g in by}
    return {"n": {g: len(by[g]) for g in by}, "gap": gap, "few": len(by["CARRY"]) < MIN_GROUP or len(by["FADE"]) < MIN_GROUP,
            "D": None if gap["CARRY"] is None or gap["FADE"] is None else gap["CARRY"] - gap["FADE"]}


def shuffled(rows_by_index: dict, shuffles: int = SHUFFLES, seed: int = SEED) -> list:
    rng, out = random.Random(seed), []
    for _ in range(shuffles):
        pooled = []
        for sym in sorted(rows_by_index):
            groups = [g for g, _ in rows_by_index[sym]]
            rng.shuffle(groups)
            pooled += list(zip(groups, (c for _, c in rows_by_index[sym])))
        out.append(d_of(pooled)["D"])
    return out


def verdict(cells: dict, pooled_d, line) -> str:
    up = sum(1 for c in cells.values() if not c["few"] and c["D"] is not None and c["D"] > 0)
    down = sum(1 for c in cells.values() if not c["few"] and c["D"] is not None and c["D"] <= 0)
    if up == len(cells) == 2 and pooled_d is not None and line is not None and pooled_d > line:
        return "READS"
    return "DOES NOT READ" if down == len(cells) == 2 else "MIXED"


# ------------------------------------------------------------------ the read
def in_window(t: datetime, first: time = W_FROM) -> bool:
    return first <= t.time() <= W_TO


def known(stored, day: date, IST) -> bool:
    return stored is not None and stored <= datetime.combine(day, KNOWN_BY, IST)


def gather(symbol: str, entries: list, sheet: list, read) -> dict:
    """{entry day: the window's series}. Every day is refused first if it is reserved under Q1-R."""
    import replay_situations as RS
    import run_read1_stage0 as RD
    import run_x1_put_wall as X1
    from merdian_compute.situations import readsheet as R
    days = sorted({date.fromisoformat(e["day"]) for e in entries})
    end = date.fromisoformat(X1.WINDOW_END[symbol])
    for d in days:
        RS.refuse_reserved(symbol, d)
        if d >= end:
            raise SystemExit(f"REFUSED: {symbol} {d} is on or after the window end {end}")
    week = {date.fromisoformat(e["day"]): e["week"] for e in entries}
    colour = {date.fromisoformat(e["day"]): e["colour"] for e in entries}
    fut = {(r["week"], int(r["sessions_left"])): (r.get("fut_state"), r.get("fut_contract") or None) for r in sheet}
    lo, hi, s = days[0], days[-1] + timedelta(days=1), f"symbol = '{symbol}'"
    out = {d: {"cycles": [], "signs": [], "oi": [], "basis": [], "breadth": [], "late": 0} for d in days}
    spot = {d: [] for d in days}
    for a, b in RD.chunks(lo, hi, 31):
        for r in read(f"select ts, spot from public.market_spot_snapshots where {s} and {RD.rng('ts', a, b)} and spot is not null and {TOD}"):
            t = RS.ts(r["ts"])
            if t.date() in spot and in_window(t):
                spot[t.date()].append((t, float(r["spot"])))
        for r in read("select ts, created_at, expiry_date::text as expiry, pin_leader_strike as pin, put_wall_strike as pw, call_wall_strike as cw "
                      f"from public.gex_cycle_history where {s} and session_gate_state = 'OPEN' and {RD.rng('ts', a, b)} and {TOD}"):
            t = RS.ts(r["ts"])
            if t.date() not in out or r["expiry"] != week[t.date()] or not in_window(t):
                continue
            if not known(RS.ts(r["created_at"]), t.date(), RS.IST):
                out[t.date()]["late"] += 1
                continue
            out[t.date()]["cycles"].append({"ts": t, "pin": r["pin"], "pw": r["pw"], "cw": r["cw"]})
        runs = [r for r in read(f"select run_id::text as run_id, ts, expiry_date::text as expiry from public.gex_run_v2 where {s} and {RD.rng('ts', a, b)} and {TOD}")
                if RS.ts(r["ts"]).date() in out and r["expiry"] == week[RS.ts(r["ts"]).date()] and in_window(RS.ts(r["ts"]))]
        if runs:
            ids = ", ".join(f"'{r['run_id']}'" for r in runs)
            v2 = {r["run_id"]: r for r in read(
                "select v.run_id, v.net, v.absnet, g.stored from "
                f"(select run_id::text as run_id, sum(net_cr) as net, sum(abs(net_cr)) as absnet from public.gex_strike_v2 where {s} and {RD.rng('ts', a, b)} and in_band and run_id in ({ids}) group by 1) v "
                f"left join (select run_id::text as run_id, max(created_at) as stored from public.gex_strike_snapshots where {s} and {RD.rng('ts', a, b)} and run_id in ({ids}) group by 1) g using (run_id)")}
            for r in sorted(runs, key=lambda x: RS.ts(x["ts"])):
                d, v = RS.ts(r["ts"]).date(), v2.get(r["run_id"])
                if v is None:
                    continue
                if not known(RS.ts(v["stored"]) if v["stored"] else None, d, RS.IST):
                    out[d]["late"] += 1
                    continue
                out[d]["signs"].append(R.gamma_sign(v["net"], v["absnet"]))
        for r in read(f"select ts, created_at, expiry_date::text as e, basis_pct as b from public.index_futures_snapshots where {s} and {RD.rng('ts', a, b)} "
                      f"and basis_pct is not null and expiry_date is not null and extract(minute from ts)::int % 5 = 0 and {TOD}"):
            t = RS.ts(r["ts"])
            if t.date() not in out or not in_window(t):
                continue
            if not known(RS.ts(r["created_at"]), t.date(), RS.IST):
                out[t.date()]["late"] += 1
                continue
            out[t.date()]["basis"].append((t, r["e"], float(r["b"])))
        for r in read("select ts, advances as adv, declines as dec from public.market_breadth_intraday "
                      f"where {RD.rng('ts', a, b)} and universe_id = (select universe_id from public.active_breadth_universe limit 1) and {TOD}"):
            t = RS.ts(r["ts"])
            if t.date() in out and in_window(t, BREADTH_FROM) and r["adv"] is not None and r["dec"] is not None:
                out[t.date()]["breadth"].append((t, float(r["adv"]) - float(r["dec"])))
    for e in entries:
        d = date.fromisoformat(e["day"])
        o = out[d]
        o["cycles"].sort(key=lambda x: x["ts"])
        pts = sorted(spot[d])
        for c in o["cycles"]:
            before = [v for t, v in pts if t <= c["ts"]]
            c["spot"] = before[-1] if before else None
        state, contract = fut.get((e["week"], int(e["left"])), (None, None))
        series = sorted((t, b) for t, ex, b in o["basis"] if contract is None or ex == contract)
        if contract is None and o["basis"]:
            near = min(ex for _, ex, _ in o["basis"])
            series = sorted((t, b) for t, ex, b in o["basis"] if ex == near)
        o["fut_state"], o["basis"] = state, [b for _, b in series]
        o["breadth"] = [v for _, v in sorted(o["breadth"])]
        w = wall_ahead(colour[d], o["cycles"])
        if w is not None and w[0] == w[1]:
            leg = "option_type <> 'PE'" if colour[d] == "GREEN" else "option_type = 'PE'"
            rows = read("select ts, max(created_at) as stored, max(oi) as oi from public.option_chain_snapshots "
                        f"where {s} and expiry_date = '{e['week']}' and ts >= timestamptz '{d} {W_FROM}+05:30' and ts <= timestamptz '{d} {W_TO}+05:30' "
                        f"and strike = {w[0]} and {leg} and oi is not null group by ts")
            for r in sorted(rows, key=lambda x: RS.ts(x["ts"])):
                if known(RS.ts(r["stored"]), d, RS.IST):
                    o["oi"].append(float(r["oi"]))
                else:
                    o["late"] += 1
    return out


def votes_of(e: dict, o: dict) -> dict:
    c = e["colour"]
    return {"gamma": gamma_vote(o["signs"]),
            "structure": join_parts([pin_vote(o["cycles"]), wall_vote(c, o["cycles"], o["oi"])]),
            "futures": futures_vote(c, o["fut_state"], moved(o["basis"])),
            "breadth": breadth_vote(c, o["breadth"])}


def build(entries_by_index: dict, series_by_index: dict) -> dict:
    res = {"rows": {}, "left_out": {}}
    for sym, entries in entries_by_index.items():
        rows, out = [], Counter()
        for e in entries:
            c = G.contribution(e)
            if c is None:
                out["no colour or no position"] += 1
                continue
            v = votes_of(e, series_by_index[sym][date.fromisoformat(e["day"])])
            sc = score_of(v)
            rows.append({"entry": e, "votes": v, "score": sc, "group": group_of(sc), "c": c})
        res["rows"][sym], res["left_out"][sym] = rows, out
    res["cells"] = {sym: d_of([(r["group"], r["c"]) for r in rows]) for sym, rows in res["rows"].items()}
    by_index = {sym: [(r["group"], r["c"]) for r in rows] for sym, rows in res["rows"].items()}
    res["pooled"] = d_of([x for sym in sorted(by_index) for x in by_index[sym]])
    res["shuffles"] = shuffled(by_index)
    res["line"] = G.line_of(res["shuffles"])
    res["verdict"] = verdict(res["cells"], res["pooled"]["D"], res["line"])
    return res


# ------------------------------------------------------------------ report
def report(res: dict) -> list:
    m = G.money
    Lr = ["", "D = the gap an entry in the CARRY group less the gap an entry in the FADE group (rupees an entry). The claim: D above zero.", "",
          f"{'index':<8} {'CARRY':>6} {'gap an entry':>13} {'NO READ':>8} {'gap an entry':>13} {'FADE':>6} {'gap an entry':>13} {'D':>10}  note"]
    for sym, c in res["cells"].items():
        Lr.append(f"{sym:<8} {c['n']['CARRY']:>6} {m(c['gap']['CARRY']):>13} {c['n']['NO READ']:>8} {m(c['gap']['NO READ']):>13} {c['n']['FADE']:>6} {m(c['gap']['FADE']):>13} {m(c['D']):>10}"
                  f"  {'too few' if c['few'] else 'above zero' if c['D'] is not None and c['D'] > 0 else 'not above zero'}")
    p, sh = res["pooled"], [x for x in res["shuffles"] if x is not None]
    place = 100.0 * sum(p["D"] > x for x in sh) / len(sh) if sh and p["D"] is not None else None
    Lr += ["", f"both indices pooled: CARRY {p['n']['CARRY']} entries, gap {m(p['gap']['CARRY'])}; FADE {p['n']['FADE']} entries, gap {m(p['gap']['FADE'])}; D {m(p['D'])}",
           f"against {len(res['shuffles']):,} shuffles of the scores within each index ({len(sh):,} gave a D): the {LINE}th percentile is {m(res['line'])}; "
           f"D beats {'none' if place is None else f'{place:.1f}'} per cent of them"]
    for sym, rows in res["rows"].items():
        Lr += ["", f"{sym}, for description only ({len(rows)} entries used; left out: " + (", ".join(f"{n} {w}" for w, n in sorted(res['left_out'][sym].items())) or "none") + ")",
               "  by score: " + "; ".join(f"{sc:+d}: {len(cs)} entries, gap {m(G.gap_per_entry(cs))}" for sc, cs in sorted(
                   {sc: [r["c"] for r in rows if r["score"] == sc] for sc in {r["score"] for r in rows}}.items()))]
        for f in FAMILIES:
            by = {v: [r["c"] for r in rows if r["votes"][f] == v] for v in ("CARRIES", "FADES", None)}
            Lr.append(f"  {f:<10} CARRIES {len(by['CARRIES']):>2} (gap {m(G.gap_per_entry(by['CARRIES']))}); FADES {len(by['FADES']):>2} (gap {m(G.gap_per_entry(by['FADES']))}); "
                      f"silent {len(by[None]):>2} (gap {m(G.gap_per_entry(by[None]))})")
    Lr += ["", f"VERDICT (fixed in the definition): {res['verdict']}"]
    return Lr


def evidence(res: dict) -> str:
    out = {"version": VERSION, "verdict": res["verdict"], "pooled_D": res["pooled"]["D"], "line": res["line"], "cells": res["cells"],
           "entries": {sym: [{"day": r["entry"]["day"], "week": r["entry"]["week"], "left": r["entry"]["left"], "colour": r["entry"]["colour"],
                              "votes": r["votes"], "score": r["score"], "group": r["group"], "contribution": r["c"]} for r in rows]
                       for sym, rows in res["rows"].items()}}
    return json.dumps(out, indent=1, sort_keys=True)


def checks(res: dict, entries_by_index: dict, series_by_index: dict) -> list:
    import run_x1_put_wall as X1
    out = []
    for sym, entries in entries_by_index.items():
        end = date.fromisoformat(X1.WINDOW_END[sym])
        out += [(f"{sym}: 46 registered entries, every one used or counted as left out", len(entries) == 46 == len(res["rows"][sym]) + sum(res["left_out"][sym].values())),
                (f"{sym}: no entry day on or after the window end", all(date.fromisoformat(e["day"]) < end for e in entries)),
                (f"{sym}: every pin and wall row used is timed 09:15 to 09:55", all(W_FROM <= c["ts"].time() <= W_TO for o in series_by_index[sym].values() for c in o["cycles"])),
                (f"{sym}: every vote is CARRIES, FADES or nothing, and the group follows the score",
                 all(v in ("CARRIES", "FADES", None) for r in res["rows"][sym] for v in r["votes"].values())
                 and all(r["group"] == group_of(r["score"]) and r["score"] == score_of(r["votes"]) for r in res["rows"][sym]))]
    out += [(f"{SHUFFLES:,} shuffles", len(res["shuffles"]) == SHUFFLES),
            ("the verdict is one of the three in the definition", res["verdict"] in ("READS", "DOES NOT READ", "MIXED"))]
    return out


def main() -> int:
    import replay_situations as RS
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_OPENREAD1_open_read_v0.1_FOR_FREEZE_2026-12-21.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}. No position is rebuilt.")
    if got != DEFINITION_SHA256:
        return 1
    s1 = os.path.join(ENGINE, "runtime", "s1")
    raw = open(os.path.join(s1, ENTRIES), "rb").read()
    if hashlib.sha256(raw).hexdigest() != ENTRIES_SHA256:
        print(f"{ENTRIES}: sha256 is not the registered one")
        return 1
    entries = json.loads(raw.decode("utf-8"))["indices"]
    series = {}
    for sym in ("NIFTY", "SENSEX"):
        with open(os.path.join(s1, f"ENTRY-SHEET-v2-{sym}.csv"), newline="", encoding="utf-8") as fh:
            sheet = list(csv.DictReader(fh))
        series[sym] = gather(sym, entries[sym], sheet, RS.psql_json)
        o = series[sym].values()
        print(f"{sym}: {len(series[sym])} entry mornings read; days with pin and wall rows {sum(1 for x in o if x['cycles'])}, with a gamma sign {sum(1 for x in o if x['signs'])}, "
              f"with basis {sum(1 for x in o if x['basis'])}, with breadth {sum(1 for x in o if x['breadth'])}, with wall open interest {sum(1 for x in o if x['oi'])}; "
              f"rows stored after 10:00 and not used {sum(x['late'] for x in o)}", flush=True)
    res = build({sym: entries[sym] for sym in ("NIFTY", "SENSEX")}, series)
    print("\n".join(report(res)))
    body = evidence(res)
    with open(os.path.join(s1, "OPENREAD1-result.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"\nwritten runtime/s1/OPENREAD1-result.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    ok = True
    for name, good in checks(res, {sym: entries[sym] for sym in ("NIFTY", "SENSEX")}, series):
        ok &= good
        print(f"check: {name}: {'YES' if good else 'NO'}")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
