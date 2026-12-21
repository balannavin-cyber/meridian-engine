#!/usr/bin/env python3
"""OPEN-1G: does the sign of net gamma tell when the open's direction carries? The verdict is fixed in advance.

The definition is docs/research/s110/meridian_trade_OPEN1G_gamma_sign_v0.1_FOR_FREEZE_2026-12-21.md.

Nothing is traded again. The entries and their results are the two registered files, read unchanged:
  runtime/s1/OPEN1X-entries.json   the year (1 Apr 2025 to 30 Mar 2026)
  runtime/s1/OPEN1-entries.json    the thirteen weeks (Aug to Nov 2026)
Only a gamma state is added to each entry:
  year            hist_gamma_metrics (layout read by probe, register addendum 96): one bar a minute and index, its
                  label the Indian clock at second 59 written as +00:00. The state is the SIGN of net_gex on the last
                  bar that had closed by 09:55 (labels 09:15 to 09:54). Only the sign leaves the database.
  thirteen weeks  the stored entry sheet's H1 (net gamma sign, V2, formed at 09:50): POS or NEG.
An entry with no state (no bar, a zero, UNKNOWN, LATE, MISSING, LEFT OUT) is left out and counted.

For a set of entries: the gap an entry = (rupees of the candle's side less rupees of the other side) / entries.
D = the gap an entry under NEG less the gap an entry under POS. The hypothesis says D is above zero.

  python3 -u run_open1g.py
"""
from __future__ import annotations

import csv
import hashlib
import json
import math
import os
import random
import sys
from collections import Counter
from datetime import date

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)

VERSION = "OPEN1G-v1 (definition v0.1)"
DEFINITION_SHA256 = "f8a56dad51a5dedfb5f4a015a25cda54af5338f8289a575a7a6b39882b2a8c75"
REGISTERED = {"OPEN1X-entries.json": "6e1d3344a3a579633971db1c4fa0ecca28cbb10b9fdec8e6dc4c914e0663b8f7",
              "OPEN1-entries.json": "3aa041fe1b15ee2fca30eebedaae475dc2f08ee0a91b39bfa6669b4a7a23a020"}
FROM, UNTIL = date(2025, 4, 1), date(2026, 3, 31)                # UNTIL is exclusive
HALF_2 = date(2025, 10, 1)                                        # the second half of the year starts here
LABEL_FROM, LABEL_BEFORE = "09:15:00", "09:55:00"                # labels 09:15:59 to 09:54:59: bars closed by 09:55
SIDE_OF = {"GREEN": "put", "RED": "call"}
OTHER = {"put": "call", "call": "put"}
STATES = ("NEG", "POS")
MIN_STATE = 15                                                    # fewer entries than this in either state: "too few"
SHUFFLES, SEED, LINE = 2000, 20261221, 95
PERIODS = ("YEAR", "13W")
CELLS = [(p, s) for p in PERIODS for s in ("NIFTY", "SENSEX")]


# ------------------------------------------------------------------ the measure
def contribution(e: dict):
    """Rupees of the candle's side less rupees of the other side at one entry; None when the candle has no colour or
    the entry holds no position. A side that was not opened counts as nothing."""
    side = SIDE_OF.get(e["colour"])
    if side is None or (e[side] is None and e[OTHER[side]] is None):
        return None
    mine = e[side]["rupees"] if e[side] is not None else 0.0
    other = e[OTHER[side]]["rupees"] if e[OTHER[side]] is not None else 0.0
    return float(mine) - float(other)


def gap_per_entry(xs: list):
    return sum(xs) / len(xs) if xs else None


def d_of(rows: list) -> dict:
    """rows: [(state, contribution)]. D = the gap an entry under NEG less the gap an entry under POS."""
    by = {s: [c for st, c in rows if st == s] for s in STATES}
    g = {s: gap_per_entry(by[s]) for s in STATES}
    few = any(len(by[s]) < MIN_STATE for s in STATES)
    return {"n": {s: len(by[s]) for s in STATES}, "gap": g, "few": few,
            "D": None if g["NEG"] is None or g["POS"] is None else g["NEG"] - g["POS"]}


def shuffled(rows_by_index: dict, shuffles: int = SHUFFLES, seed: int = SEED) -> list:
    """The pooled D when the states are shuffled among the entries of the same index."""
    rng, out = random.Random(seed), []
    for _ in range(shuffles):
        pooled = []
        for sym in sorted(rows_by_index):
            states = [st for st, _ in rows_by_index[sym]]
            rng.shuffle(states)
            pooled += list(zip(states, (c for _, c in rows_by_index[sym])))
        out.append(d_of(pooled)["D"])
    return out


def line_of(xs: list, pct: int = LINE):
    """The value at the pct-th percentile (nearest rank)."""
    ys = sorted(x for x in xs if x is not None)
    return ys[max(0, math.ceil(pct / 100.0 * len(ys)) - 1)] if ys else None


def verdict(cells: dict, pooled_d, line) -> str:
    """cells: {(period, index): d_of(...)}. The table of the definition, section 4."""
    up = sum(1 for c in cells.values() if not c["few"] and c["D"] is not None and c["D"] > 0)
    down = sum(1 for c in cells.values() if not c["few"] and c["D"] is not None and c["D"] <= 0)
    if up == len(cells) == 4 and pooled_d is not None and line is not None and pooled_d > line:
        return "SEPARATES"
    if down >= 2:
        return "DOES NOT SEPARATE"
    return "MIXED"


# ------------------------------------------------------------------ the gamma state
def year_sql(symbol: str) -> str:
    return ("select trade_date::text as day, to_char(bar_ts at time zone 'UTC', 'HH24:MI:SS') as label, sign(net_gex)::int as sgn from ("
            "select distinct on (trade_date) trade_date, bar_ts, net_gex from public.hist_gamma_metrics "
            f"where symbol = '{symbol}' and trade_date >= date '{FROM}' and trade_date < date '{UNTIL}' "
            f"and (bar_ts at time zone 'UTC')::time >= time '{LABEL_FROM}' and (bar_ts at time zone 'UTC')::time < time '{LABEL_BEFORE}' "
            "order by trade_date, bar_ts desc) g order by day")


def state_of_sign(sgn) -> str:
    return "NEG" if sgn == -1 else "POS" if sgn == 1 else "NONE"


def year_states(symbol: str, read) -> dict:
    """{day: (state, label)} from one read. A label outside 09:15 to 09:54 is refused."""
    out = {}
    for r in read(year_sql(symbol)):
        if not (LABEL_FROM <= r["label"] < LABEL_BEFORE):
            raise RuntimeError(f"{symbol} {r['day']}: bar labelled {r['label']} is outside {LABEL_FROM} to {LABEL_BEFORE}")
        out[r["day"]] = (state_of_sign(r["sgn"]), r["label"])
    return out


def sheet_states(sheet: list) -> dict:
    """{(week, sessions left): state} from the stored entry sheet's H1."""
    return {(r["week"], int(r["sessions_left"])): (r["H1"] if r["H1"] in STATES else "NONE") for r in sheet}


def label_entries(entries: list, state_for) -> tuple:
    """([(entry, state, contribution)], Counter of what was left out)."""
    rows, out = [], Counter()
    for e in entries:
        c = contribution(e)
        if c is None:
            out["no colour or no position"] += 1
            continue
        st = state_for(e)
        if st not in STATES:
            out["no gamma state"] += 1
            continue
        rows.append((e, st, c))
    return rows, out


# ------------------------------------------------------------------ report
def money(x) -> str:
    return "none" if x is None else f"{x:+,.0f}"


def build(year: dict, weeks: dict, ystate: dict, sstate: dict) -> dict:
    """year, weeks: {index: entries}; ystate: {index: {day: (state, label)}}; sstate: {index: {(week, left): state}}."""
    res = {"rows": {}, "left_out": {}}
    for sym in ("NIFTY", "SENSEX"):
        res["rows"][("YEAR", sym)], res["left_out"][("YEAR", sym)] = label_entries(
            year[sym], lambda e, s=sym: ystate[s].get(e["day"], ("NONE", None))[0])
        res["rows"][("13W", sym)], res["left_out"][("13W", sym)] = label_entries(
            weeks[sym], lambda e, s=sym: sstate[s].get((e["week"], int(e["left"])), "NONE"))
    res["cells"] = {k: d_of([(st, c) for _, st, c in rows]) for k, rows in res["rows"].items()}
    by_index = {sym: [(st, c) for _, st, c in res["rows"][("YEAR", sym)]] for sym in ("NIFTY", "SENSEX")}
    res["pooled"] = d_of(by_index["NIFTY"] + by_index["SENSEX"])
    res["shuffles"] = shuffled(by_index)
    res["line"] = line_of(res["shuffles"])
    res["verdict"] = verdict(res["cells"], res["pooled"]["D"], res["line"])
    return res


def report(res: dict) -> list:
    Lr = ["", "D = the gap an entry under NEGATIVE gamma less the gap an entry under POSITIVE gamma (rupees an entry). The hypothesis: D above zero.", ""]
    Lr.append(f"{'cell':<16} {'NEG entries':>11} {'gap an entry':>13} {'POS entries':>11} {'gap an entry':>13} {'D':>10}  note")
    for k in CELLS:
        c = res["cells"][k]
        Lr.append(f"{k[0] + ' ' + k[1]:<16} {c['n']['NEG']:>11} {money(c['gap']['NEG']):>13} {c['n']['POS']:>11} {money(c['gap']['POS']):>13} {money(c['D']):>10}"
                  f"  {'too few' if c['few'] else 'above zero' if c['D'] is not None and c['D'] > 0 else 'not above zero'}")
    for k in CELLS:
        Lr.append(f"left out, {k[0]} {k[1]}: " + (", ".join(f"{n} {why}" for why, n in sorted(res["left_out"][k].items())) or "none"))
    p, sh = res["pooled"], [x for x in res["shuffles"] if x is not None]
    place = 100.0 * sum(p["D"] > x for x in sh) / len(sh) if sh and p["D"] is not None else None
    Lr += ["", f"the year, both indices pooled: NEG {p['n']['NEG']} entries, gap {money(p['gap']['NEG'])}; POS {p['n']['POS']} entries, gap {money(p['gap']['POS'])}; D {money(p['D'])}",
           f"against {len(res['shuffles']):,} shuffles of the gamma labels within each index: the {LINE}th percentile is {money(res['line'])}; "
           f"D beats {'none' if place is None else f'{place:.1f}'} per cent of them"]
    Lr += ["", "for description only: entries by gamma state and half of the year"]
    for sym in ("NIFTY", "SENSEX"):
        halves = Counter((("Oct 2025 to Mar 2026" if date.fromisoformat(e["day"]) >= HALF_2 else "Apr to Sep 2025"), st) for e, st, _ in res["rows"][("YEAR", sym)])
        for h in ("Apr to Sep 2025", "Oct 2025 to Mar 2026"):
            n = halves[(h, "NEG")] + halves[(h, "POS")]
            gaps = {s: gap_per_entry([c for e, st, c in res["rows"][("YEAR", sym)]
                                      if st == s and ("Oct 2025 to Mar 2026" if date.fromisoformat(e["day"]) >= HALF_2 else "Apr to Sep 2025") == h]) for s in STATES}
            Lr.append(f"  {sym} {h}: NEG {halves[(h, 'NEG')]}, POS {halves[(h, 'POS')]}"
                      + (f" (POS {100.0 * halves[(h, 'POS')] / n:.0f} per cent)" if n else "") + f"; gap an entry NEG {money(gaps['NEG'])}, POS {money(gaps['POS'])}")
    Lr += ["", f"VERDICT (fixed in the definition): {res['verdict']}"]
    return Lr


def evidence(res: dict) -> str:
    out = {"version": VERSION, "verdict": res["verdict"], "pooled_D": res["pooled"]["D"], "line": res["line"],
           "cells": {f"{k[0]} {k[1]}": res["cells"][k] for k in CELLS},
           "entries": {f"{k[0]} {k[1]}": [{"day": e["day"], "week": e["week"], "left": e["left"], "colour": e["colour"], "state": st, "contribution": c}
                                          for e, st, c in res["rows"][k]] for k in CELLS}}
    return json.dumps(out, indent=1, sort_keys=True)


def checks(res: dict, year: dict, weeks: dict, labels: dict) -> list:
    out = []
    for per, src in (("YEAR", year), ("13W", weeks)):
        for sym in ("NIFTY", "SENSEX"):
            k = (per, sym)
            out.append((f"{per} {sym}: every entry is either used or counted as left out",
                        len(res["rows"][k]) + sum(res["left_out"][k].values()) == len(src[sym]) > 0))
            out.append((f"{per} {sym}: every used entry has a state of NEG or POS and a colour", all(st in STATES and e["colour"] in SIDE_OF for e, st, _ in res["rows"][k])))
    for sym in ("NIFTY", "SENSEX"):
        out.append((f"YEAR {sym}: every gamma bar used is labelled from {LABEL_FROM} and before {LABEL_BEFORE}",
                    len(labels[sym]) > 0 and all(LABEL_FROM <= lab < LABEL_BEFORE for _, lab in labels[sym].values())))
        out.append((f"YEAR {sym}: every entry day is inside 1 Apr 2025 to 30 Mar 2026", all(FROM <= date.fromisoformat(e["day"]) < UNTIL for e in year[sym])))
    out.append((f"{SHUFFLES:,} shuffles", len(res["shuffles"]) == SHUFFLES))
    out.append(("the verdict is one of the three in the definition", res["verdict"] in ("SEPARATES", "DOES NOT SEPARATE", "MIXED")))
    return out


def load_registered(s1: str, name: str) -> dict:
    raw = open(os.path.join(s1, name), "rb").read()
    got = hashlib.sha256(raw).hexdigest()
    if got != REGISTERED[name]:
        raise RuntimeError(f"{name}: sha256 {got} is not the registered {REGISTERED[name]}")
    return json.loads(raw.decode("utf-8"))["indices"]


def main() -> int:
    import replay_situations as RS
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_OPEN1G_gamma_sign_v0.1_FOR_FREEZE_2026-12-21.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}. No position is rebuilt: two registered files and a gamma sign.")
    if got != DEFINITION_SHA256:
        return 1
    s1 = os.path.join(ENGINE, "runtime", "s1")
    year, weeks = load_registered(s1, "OPEN1X-entries.json"), load_registered(s1, "OPEN1-entries.json")
    print("registered entry files: both sha256 match", flush=True)
    ystate, sstate = {}, {}
    for sym in ("NIFTY", "SENSEX"):
        ystate[sym] = year_states(sym, RS.psql_json)
        c = Counter(st for st, _ in ystate[sym].values())
        print(f"{sym}: gamma sign read for {len(ystate[sym])} days of the year (NEG {c['NEG']}, POS {c['POS']}, zero {c['NONE']})", flush=True)
        with open(os.path.join(s1, f"ENTRY-SHEET-v2-{sym}.csv"), newline="", encoding="utf-8") as fh:
            sstate[sym] = sheet_states(list(csv.DictReader(fh)))
    res = build(year, weeks, ystate, sstate)
    print("\n".join(report(res)))
    body = evidence(res)
    with open(os.path.join(s1, "OPEN1G-result.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"\nwritten runtime/s1/OPEN1G-result.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    ok = True
    for name, good in checks(res, year, weeks, ystate):
        ok &= good
        print(f"check: {name}: {'YES' if good else 'NO'}")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
