#!/usr/bin/env python3
"""SPOT-1: spot candles and how often each is taken out the other way. Counting stage only. EXPLORATORY.

The frozen definition is docs/research/s110/meridian_trade_SPOT1_candle_counts_v0.1_FOR_FREEZE_2026-12-20.md (frozen
by the operator 2026-12-20 06:00 IST: "freeze"; the read authorised in the same message with the condition "Dont use
reserve days"). This file builds what that text defines and nothing else: no trade, no option, no Board reading.

Entry timestamp expression (rule 0a): a candle is classified from its own five-minute bars only, and its outcome is
read only from bars whose index is at or after the candle's end index (the bar after its last bar).

Reads public.hist_spot_bars_5m and public.data_contamination_ranges, read-only, through bin/roq.sh. Refuses every day
from the first Q1-R reserved day of each index.

  python3 -u run_spot1.py                 # both indices
  python3 -u run_spot1.py --symbol NIFTY
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys
from datetime import date, datetime, time, timedelta
from statistics import median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)

VERSION = "SPOT1-v1.1 (definition v0.1)"
DEFINITION_SHA256 = "32597d9cdcaebd2200d8c38e23627fe15f91497819014a3916dbf1eab62990db"
INSTRUMENT = {"NIFTY": "9992f600-51b3-4009-b487-f878692a0bc5", "SENSEX": "73a1390a-30c9-46d6-9d3f-5f03c3f5ad71"}
READ_FROM = date(2025, 1, 1)
FIRST_BAR, LAST_BAR = time(9, 15), time(15, 25)
UTC_FIRST_BAR, SHIFT = time(3, 45), timedelta(hours=5, minutes=30)
MIN_BARS = 72                                   # of 75
SLOTS = (time(9, 15), time(10, 30), time(11, 45), time(13, 0), time(14, 15))
F45_END = time(10, 0)
BAND_EDGES = (25.0, 50.0, 75.0, 85.0, 95.0)
BANDS = ("<25", "25-50", "50-75", "75-85", "85-95", ">=95")
SIZE_EDGES, SIZES, SIZE_BACK = (0.75, 1.25), ("small", "usual", "large"), 20
MIN_N = 20
LABEL = "label"                                 # never "t": psql_json wraps the query as "... ) t" and jsonb_agg(t) would take the column
MAX_GAP_DAYS = 5                                # a longer hole between two sessions is not looked across
OUTCOMES = ("TAKEN_OUT", "CONTINUED", "NEITHER", "SAME_BAR")
LOOKS = {"75m": ("same session", "to next session end"), "F45": ("same session", "to next session end"),
         "D": ("1 session", "2 sessions", "3 sessions", "5 sessions"), "W": ("1 week", "2 weeks")}
KIND_NAME = {"75m": "75-minute candles", "F45": "first 45 minutes (09:15 to 10:00)", "D": "daily candles", "W": "weekly candles"}


# ------------------------------------------------------------------ bars and sessions
def parse_label(s: str) -> datetime:
    return datetime.strptime(s[:16], "%Y-%m-%d %H:%M")


def sessions_of(rows: list) -> tuple:
    """rows: [(stored label, o, h, l, c)]. -> ({day: [bar]}, {day: reason}, {era: n}). bar = (ts, o, h, l, c), ts plain IST."""
    by_day = {}
    for t, o, h, l, c in rows:
        by_day.setdefault(t.date(), []).append((t, float(o), float(h), float(l), float(c)))
    good, dropped, eras = {}, {}, {"IST": 0, "UTC": 0}
    for d, bars in sorted(by_day.items()):
        bars.sort()
        first = bars[0][0].time()
        if first <= UTC_FIRST_BAR:                               # stored as true UTC: 09:15 IST is 03:45
            bars, era = [(b[0] + SHIFT,) + b[1:] for b in bars], "UTC"
        else:
            era = "IST"
        bars = [b for b in bars if FIRST_BAR <= b[0].time() <= LAST_BAR and b[0].date() == d]
        times = {b[0].time() for b in bars}
        if d.weekday() >= 5 and len(bars) < MIN_BARS:
            dropped[d] = "weekend, short"
        elif FIRST_BAR not in times or LAST_BAR not in times:
            dropped[d] = "no 09:15 or no 15:25 bar"
        elif len(times) < MIN_BARS or len(times) != len(bars):
            dropped[d] = f"{len(times)} distinct bars of 75" if len(times) == len(bars) else "duplicate bars"
        elif any(not (b[2] >= max(b[1], b[4]) and b[3] <= min(b[1], b[4]) and b[3] > 0) for b in bars):
            dropped[d] = "a bar whose high or low does not contain its open and close"
        else:
            good[d] = bars
            eras[era] += 1
    return good, dropped, eras


def stream_of(good: dict) -> tuple:
    """-> (flat bar list, {day: (a, b)}, ordered days)."""
    stream, span = [], {}
    for d in sorted(good):
        span[d] = (len(stream), len(stream) + len(good[d]))
        stream += good[d]
    return stream, span, sorted(good)


# ------------------------------------------------------------------ candles
def candle(stream: list, a: int, b: int, kind: str, day: date, slot=None, flag=None):
    if b <= a:
        return None
    seg = stream[a:b]
    return {"kind": kind, "day": day, "slot": slot, "flag": flag, "a": a, "b": b, "o": seg[0][1], "c": seg[-1][4],
            "h": max(x[2] for x in seg), "l": min(x[3] for x in seg)}


def idx_from(stream: list, a: int, b: int, t: time) -> int:
    """First index in [a, b) whose bar time is at or after t; b if none."""
    return next((i for i in range(a, b) if stream[i][0].time() >= t), b)


def week_key(d: date) -> date:
    return d - timedelta(days=d.weekday())


def candles_of(stream: list, span: dict, days: list, dropped: dict, end_excl: date) -> dict:
    out = {"75m": [], "F45": [], "D": [], "W": []}
    for d in days:
        a, b = span[d]
        cuts = [idx_from(stream, a, b, s) for s in SLOTS] + [b]
        for k in range(5):
            out["75m"].append(candle(stream, cuts[k], cuts[k + 1], "75m", d, slot=k))
        out["F45"].append(candle(stream, a, idx_from(stream, a, b, F45_END), "F45", d))
        out["D"].append(candle(stream, a, b, "D", d))
    weeks = {}
    for d in days:
        weeks.setdefault(week_key(d), []).append(d)
    first_week, bad_weeks = week_key(days[0]) if days else None, {week_key(d) for d in dropped if d.weekday() < 5}
    skipped = {"cut by the window": 0, "holds a dropped session": 0, "first week held": 0}
    for wk, ds in sorted(weeks.items()):
        if wk + timedelta(days=4) >= end_excl:                   # its Friday is not inside the window
            skipped["cut by the window"] += 1
        elif wk in bad_weeks:
            skipped["holds a dropped session"] += 1
        elif wk == first_week and days[0].weekday() != 0:
            skipped["first week held"] += 1
        else:
            out["W"].append(candle(stream, span[ds[0]][0], span[ds[-1]][1], "W", ds[0], flag="short" if len(ds) < 4 else None))
    for k in out:
        out[k] = [c for c in out[k] if c is not None]
    return out, skipped


def body_share(c: dict):
    rng = c["h"] - c["l"]
    return None if rng <= 0 else abs(c["c"] - c["o"]) / rng * 100


def band_of(share: float) -> str:
    return BANDS[sum(1 for e in BAND_EDGES if share >= e)]


def colour_of(c: dict):
    return "G" if c["c"] > c["o"] else "R" if c["c"] < c["o"] else None


def add_sizes(cands: list) -> None:
    """Size = range / median range of the previous 20 candles of the same kind (75-minute: the same slot)."""
    seen = {}
    for c in cands:
        past = seen.setdefault(c["slot"], [])
        if len(past) >= SIZE_BACK:
            m = median(past[-SIZE_BACK:])
            c["size"] = None if m <= 0 else SIZES[sum(1 for e in SIZE_EDGES if (c["h"] - c["l"]) / m >= e)]
        else:
            c["size"] = None
        past.append(c["h"] - c["l"])


# ------------------------------------------------------------------ what follows a candle
def first_break(c: dict, stream: list, a: int, b: int) -> str:
    """Which end of the candle goes first in stream[a:b], in five-minute order. Only bars after the candle are read."""
    assert a >= c["b"], "a look-ahead may not start inside the candle"
    green = c["c"] > c["o"]
    for i in range(a, b):
        up, dn = stream[i][2] > c["h"], stream[i][3] < c["l"]
        if up and dn:
            return "SAME_BAR"
        if up or dn:
            return "CONTINUED" if up == green else "TAKEN_OUT"
    return "NEITHER"


def closed_through(c: dict, closes: list) -> bool:
    green = c["c"] > c["o"]
    return any((x < c["l"]) if green else (x > c["h"]) for x in closes)


def unbroken(days: list, i: int, j: int) -> bool:
    """Sessions i..j are all held and no hole longer than MAX_GAP_DAYS lies between two of them."""
    return 0 <= i and j < len(days) and all((days[k + 1] - days[k]).days <= MAX_GAP_DAYS for k in range(i, j))


def outcomes_of(c: dict, stream: list, span: dict, days: list, pos: dict, by_kind: dict) -> dict:
    """{look-ahead: (outcome, closed through)}; a look-ahead that is not wholly inside held data is left out."""
    res, kind = {}, c["kind"]

    def put(name, a, b, closers):
        if b > a:
            res[name] = (first_break(c, stream, a, b), closed_through(c, [x["c"] for x in closers if c["b"] < x["b"] <= b]))

    i = pos[c["day"]]
    if kind in ("75m", "F45"):
        end_today = span[c["day"]][1]
        same = [x for x in by_kind["75m"] if x["day"] == c["day"] and x["b"] > c["b"]]
        put("same session", c["b"], end_today, same)
        if unbroken(days, i, i + 1):
            nxt = [x for x in by_kind["75m"] if x["day"] == days[i + 1]]
            put("to next session end", c["b"], span[days[i + 1]][1], same + nxt)
    elif kind == "D":
        for n in (1, 2, 3, 5):
            if unbroken(days, i, i + n):
                later = [x for x in by_kind["D"] if c["day"] < x["day"] <= days[i + n]]
                put(f"{n} session" + ("s" if n > 1 else ""), c["b"], span[days[i + n]][1], later)
    else:
        ws = by_kind["W"]
        k = ws.index(c)
        for n in (1, 2):
            if k + n < len(ws) and all(week_key(ws[k + m + 1]["day"]) - week_key(ws[k + m]["day"]) == timedelta(days=7) for m in range(n)):
                put(f"{n} week" + ("s" if n > 1 else ""), c["b"], ws[k + n]["b"], ws[k + 1:k + n + 1])
    return res


# ------------------------------------------------------------------ counting
def wilson(k: int, n: int) -> tuple:
    if n == 0:
        return (0.0, 0.0)
    z, p = 1.959964, k / n
    den = 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / den, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, mid - half) * 100, min(1.0, mid + half) * 100)


def blank() -> dict:
    return {"n": 0, "TAKEN_OUT": 0, "CONTINUED": 0, "NEITHER": 0, "SAME_BAR": 0, "closed": 0}


def tally(by_kind: dict, stream: list, span: dict, days: list) -> tuple:
    """-> (cells, notes). cells[(kind, look, split, group, band, colour)] = counts; split in ('all', 'size', 'slot')."""
    pos = {d: i for i, d in enumerate(days)}
    cells, notes = {}, {k: {"candles": 0, "no range": 0, "open equals close": 0, "no 20 earlier": 0} for k in by_kind}
    for kind, cands in by_kind.items():
        add_sizes(cands)
        for c in cands:
            notes[kind]["candles"] += 1
            share, col = body_share(c), colour_of(c)
            if share is None:
                notes[kind]["no range"] += 1
                continue
            if col is None:
                notes[kind]["open equals close"] += 1
                continue
            if c["size"] is None:
                notes[kind]["no 20 earlier"] += 1
            band = band_of(share)
            for look, (out, closed) in outcomes_of(c, stream, span, days, pos, by_kind).items():
                keys = [("all", "", colour) for colour in (col, "B")]
                if c["size"] is not None:
                    keys.append(("size", c["size"], "B"))
                if kind == "75m":
                    keys.append(("slot", SLOTS[c["slot"]].strftime("%H:%M"), "B"))
                for split, group, colour in keys:
                    x = cells.setdefault((kind, look, split, group, band, colour), blank())
                    x["n"] += 1
                    x[out] += 1
                    x["closed"] += closed
    return cells, notes


# ------------------------------------------------------------------ reading
def read_rows(symbol: str, lo: date, hi: date, read) -> list:
    rows, a = [], lo
    while a < hi:
        b = min(a + timedelta(days=31), hi)
        for r in read(f"select to_char(bar_ts at time zone 'UTC', 'YYYY-MM-DD HH24:MI') as {LABEL}, open as o, high as h, low as l, close as c "
                      f"from public.hist_spot_bars_5m where instrument_id = '{INSTRUMENT[symbol]}' "
                      f"and bar_ts >= timestamptz '{a} 00:00+00' and bar_ts < timestamptz '{b} 00:00+00' order by bar_ts"):
            if None not in (r["o"], r["h"], r["l"], r["c"]):
                rows.append((parse_label(r[LABEL]), r["o"], r["h"], r["l"], r["c"]))
        a = b
    return rows


def contaminated(symbol: str, days: list, read, to_ist) -> dict:
    """{day: id} for days inside a registered range that names this table and applies to this index (rule 13)."""
    rng = read("select contamination_id as id, contamination_start as a, contamination_end as b, affected_tables::text as tables, "
               "symbols::text as symbols from public.data_contamination_ranges")
    out = {}
    for r in rng:
        if "hist_spot_bars_5m" not in (r["tables"] or "") or (r["symbols"] and symbol not in r["symbols"]):
            continue
        a, b = to_ist(r["a"]).date() if r["a"] else date.min, to_ist(r["b"]).date() if r["b"] else date.max    # an open end stays open
        for d in days:
            if a <= d <= b:
                out[d] = r["id"]
    return out, len(rng)


def build(symbol: str, read=None) -> dict:
    import replay_situations as RS
    import run_x1_put_wall as X1
    read = read or RS.psql_json
    end_excl = date.fromisoformat(X1.WINDOW_END[symbol])
    RS.refuse_reserved(symbol, end_excl - timedelta(days=1))
    rows = [r for r in read_rows(symbol, READ_FROM, end_excl, read) if r[0].date() < end_excl]
    good, dropped, eras = sessions_of(rows)
    for d in good:
        RS.refuse_reserved(symbol, d)
        assert d < end_excl
    bad, n_ranges = contaminated(symbol, sorted(good), read, RS.ts)
    for d, cid in bad.items():
        dropped[d] = f"contamination range {cid}"
        del good[d]
    stream, span, days = stream_of(good)
    by_kind, skipped_weeks = candles_of(stream, span, days, dropped, end_excl)
    cells, notes = tally(by_kind, stream, span, days)
    return {"symbol": symbol, "rows": len(rows), "days": days, "dropped": dropped, "eras": eras, "ranges_read": n_ranges, "cells": cells,
            "notes": notes, "skipped_weeks": skipped_weeks, "end_excl": end_excl,
            "holes": [(days[i], days[i + 1]) for i in range(len(days) - 1) if (days[i + 1] - days[i]).days > MAX_GAP_DAYS],
            "by_kind_n": {k: len(v) for k, v in by_kind.items()}}


# ------------------------------------------------------------------ report
def pct(k: int, n: int, rng: bool = False) -> str:
    if n < MIN_N:
        return f"{k}/{n}" if n else "-"
    if not rng:
        return f"{k / n * 100:.0f}%"
    lo, hi = wilson(k, n)
    return f"{k / n * 100:.0f}% [{lo:.0f}-{hi:.0f}]"


def report(res: dict) -> list:
    L, cells, defects = [], res["cells"], []
    days = res["days"]
    L.append(f"\n===== {res['symbol']} =====")
    L.append(f"rows read {res['rows']}; sessions used {len(days)}" + (f", {days[0]} to {days[-1]}" if days else "") + f"; window ends before {res['end_excl']}")
    L.append(f"stored-time form by session: plain IST {res['eras']['IST']}, true UTC {res['eras']['UTC']}; contamination ranges read {res['ranges_read']}")
    L.append(f"sessions dropped {len(res['dropped'])}: " + ("; ".join(f"{d} {why}" for d, why in sorted(res["dropped"].items())) or "none"))
    L.append(f"holes longer than {MAX_GAP_DAYS} days (not looked across) {len(res['holes'])}: " + ("; ".join(f"{a} to {b}" for a, b in res["holes"]) or "none"))
    L.append("weeks left out: " + ", ".join(f"{k} {v}" for k, v in res["skipped_weeks"].items()))
    for kind in LOOKS:
        n = res["notes"][kind]
        L.append(f"{KIND_NAME[kind]}: {n['candles']} built; no range {n['no range']}; open equals close {n['open equals close']}; without 20 earlier {n['no 20 earlier']}")
    for kind, looks in LOOKS.items():
        for look in looks:
            L.append(f"\n--- {res['symbol']} | {KIND_NAME[kind]} | look-ahead: {look} ---")
            L.append(f"{'body':<7}{'n':>5} {'taken out':>14} {'continued':>14} {'neither':>13} {'same':>5} {'closed thru':>12} | {'green n':>7} {'out':>6} | {'red n':>6} {'out':>6}")
            for band in BANDS:
                b, g, r = (cells.get((kind, look, "all", "", band, col), blank()) for col in ("B", "G", "R"))
                L.append(f"{band:<7}{b['n']:>5} {pct(b['TAKEN_OUT'], b['n'], True):>14} {pct(b['CONTINUED'], b['n'], True):>14} {pct(b['NEITHER'], b['n'], True):>13} "
                         f"{b['SAME_BAR']:>5} {pct(b['closed'], b['n']):>12} | {g['n']:>7} {pct(g['TAKEN_OUT'], g['n']):>6} | {r['n']:>6} {pct(r['TAKEN_OUT'], r['n']):>6}")
                if b["n"] >= MIN_N and b["TAKEN_OUT"] in (0, b["n"]):
                    defects.append(f"{kind} {look} {band}: taken out {b['TAKEN_OUT']} of {b['n']}")
            for split, groups, title in (("size", SIZES, "by candle size (taken out, n)"),) + ((("slot", tuple(s.strftime("%H:%M") for s in SLOTS), "by time slot (taken out, n)"),) if kind == "75m" else ()):
                L.append(f"  {title}: " + "  ".join(f"{g:>12}" for g in groups))
                for band in BANDS:
                    xs = [cells.get((kind, look, split, g, band, "B"), blank()) for g in groups]
                    L.append(f"  {band:<7}" + " " * (len(title) - 6) + "  ".join(f"{pct(x['TAKEN_OUT'], x['n']) + ' (' + str(x['n']) + ')':>12}" for x in xs))
    L.append(f"\nDEFECT CHECK (0 % or 100 % taken out on {MIN_N} or more): " + ("; ".join(defects) or "none"))
    return L


def checks(res: dict) -> list:
    out, cells = [], res["cells"]
    out.append(("every count adds up (taken out + continued + neither + same bar = n)", all(x["n"] == sum(x[o] for o in OUTCOMES) for x in cells.values())))
    out.append(("75-minute candles = 5 per session", res["by_kind_n"]["75m"] == 5 * len(res["days"])))
    out.append(("daily candles = sessions; first-45 candles = sessions", res["by_kind_n"]["D"] == len(res["days"]) == res["by_kind_n"]["F45"]))
    out.append(("green + red = both, in every unsplit cell", all(
        cells.get((k, lk, "all", "", b, "B"), blank())["n"] == cells.get((k, lk, "all", "", b, "G"), blank())["n"] + cells.get((k, lk, "all", "", b, "R"), blank())["n"]
        for k, looks in LOOKS.items() for lk in looks for b in BANDS)))
    out.append(("no session on or after the window end", all(d < res["end_excl"] for d in res["days"])))
    out.append(("sessions were found", len(res["days"]) > 0))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", default="ALL", choices=("NIFTY", "SENSEX", "ALL"))
    args = ap.parse_args()
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_SPOT1_candle_counts_v0.1_FOR_FREEZE_2026-12-20.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}; counting only: no label, no verdict, no trade")
    if got != DEFINITION_SHA256:
        return 1
    ok = True
    for sym in (("NIFTY", "SENSEX") if args.symbol == "ALL" else (args.symbol,)):
        res = build(sym)
        lines = report(res)
        print("\n".join(lines))
        for name, good in checks(res):
            ok &= good
            print(f"check: {name}: {'YES' if good else 'NO'}")
        os.makedirs(os.path.join(ENGINE, "runtime", "s1"), exist_ok=True)
        path = os.path.join(ENGINE, "runtime", "s1", f"SPOT1-{sym}.json")
        body = json.dumps({"version": VERSION, "symbol": sym, "sessions": len(res["days"]), "first": str(res["days"][0]) if res["days"] else None,
                           "last": str(res["days"][-1]) if res["days"] else None, "dropped": {str(k): v for k, v in res["dropped"].items()},
                           "cells": [dict(zip(("kind", "look", "split", "group", "band", "colour"), k), **v) for k, v in sorted(res["cells"].items())]},
                          indent=1, sort_keys=True)
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(body)
        print(f"written runtime/s1/SPOT1-{sym}.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
