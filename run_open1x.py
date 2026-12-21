#!/usr/bin/env python3
"""OPEN-1X: the OPEN-1 rule on weeks it has never seen (1 Apr 2025 to 30 Mar 2026). The verdict is fixed in advance.

The frozen definition is docs/research/s110/meridian_trade_OPEN1X_unseen_weeks_v0.1_FOR_FREEZE_2026-12-21.md
(operator, 2026-12-21 08:42 IST: "freeze").

The rule: at 10:00 on each entry day sell only the credit spread on the side the 09:15 to 10:00 candle favoured.

How the old data is used (layout read by probe, register addendum 90):
  hist_spot_bars_1m, hist_option_bars_1m: one-minute bars whose label is the Indian clock at second 59, written as
  +00:00. The bar labelled 10:00:59 is the minute from 10:00. The candle is the bars labelled 09:15 to 09:59; the
  entry is priced on the bar labelled 10:00 (or a leg's last trade in the five minutes before it).
  A leg has traded prices only. A bid and an ask are made around the close with a half-spread that is MEASURED from
  the thirteen baseline weeks' real quotes (75th percentile, rounded up to a tick), and never wider than the
  baseline's usable-quote rule allows at that price. From there on the baseline's own code runs unchanged: picking,
  the 2 x stop at 5-minute checkpoints, the 13:30 expiry-day close, one tick a leg, charges (run_pm1_stage0.life).

  python3 -u run_open1x.py
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_open1 as O1  # noqa: E402
import run_pm1_stage0 as PM  # noqa: E402
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations.premium import D, SPREAD_ABS_MAX, SPREAD_REL_MAX  # noqa: E402

VERSION = "OPEN1X-v1.1 (definition v0.1)"
DEFINITION_SHA256 = "436191081834888a20a648bc29715f62f9625c0c28e0e2d050ca7334fc989495"
FROM, UNTIL = date(2025, 4, 1), date(2026, 3, 31)                # UNTIL is exclusive: the last day read is 30 Mar 2026
INSTRUMENT = {"NIFTY": "9992f600-51b3-4009-b487-f878692a0bc5", "SENSEX": "73a1390a-30c9-46d6-9d3f-5f03c3f5ad71"}
LOT = {"NIFTY": 75, "SENSEX": 20}
TICK = Decimal("0.05")
CANDLE_FROM, ENTRY_AT = time(9, 15), time(10, 0)
MIN_BARS = 30
BACK = 5                                                          # a leg that did not trade in the minute: its last close in the five minutes before
DAY_FROM, DAY_TO = time(9, 15), time(15, 25)
EXPIRY_STOP = time(15, 30)
TABLES = {"hist_option_bars_1m", "hist_spot_bars_1m"}
HALF_1, HALF_2 = (date(2025, 4, 1), date(2025, 10, 1)), (date(2025, 10, 1), date(2026, 3, 31))


def ist(d: date, t: time) -> datetime:
    import replay_situations as RS
    return datetime.combine(d, t, RS.IST)


# ------------------------------------------------------------------ the measured allowance
def allowance_from(store: dict) -> Decimal:
    """The 75th percentile of a leg's half-spread at entry and at exit in the stored baseline quotes, up to a tick."""
    rates = {(i, e): v for i, e, v in store["rates"]}
    halves = []
    for p in store["positions"]:
        if p["method"] != "DELTA-0.30":
            continue
        Lf = PM.life(p, rates)
        if Lf is None:
            continue
        ends = {p["entry_ts"], Lf["ts"][-1].isoformat()}
        for ts, has, sb, sa, lb, la, _spot in p["path"]:
            if ts in ends and has:
                halves += [(D(a) - D(b)) / 2 for b, a in ((sb, sa), (lb, la)) if a is not None and b is not None]
    if not halves:
        raise SystemExit("STOP: no stored quotes to measure the crossing allowance from")
    halves.sort()
    q = halves[max(0, math.ceil(0.75 * len(halves)) - 1)]
    return (q / TICK).to_integral_value(rounding="ROUND_CEILING") * TICK


def synth(close, a: Decimal):
    """A bid and an ask around a traded price: half-spread a, but never wider than a usable quote may be at that price."""
    c = D(close)
    if c is None or c <= 0:
        return None
    h = min(a, max(SPREAD_ABS_MAX / 2, SPREAD_REL_MAX * c / 2))
    bid = max(c - h, TICK)
    return {"bid": bid, "ask": max(c + h, bid)}


# ------------------------------------------------------------------ bars
def candle_bars(bars: list) -> dict:
    """bars: [(time of day, open, high, low, close)] of one day. Only bars labelled 09:15 to 09:59 are used."""
    xs = [b for b in sorted(bars) if CANDLE_FROM <= b[0] < ENTRY_AT]
    if len(xs) < MIN_BARS or xs[-1][4] == xs[0][1]:
        return {"colour": "NONE", "n": len(xs)}
    return {"colour": "GREEN" if xs[-1][4] > xs[0][1] else "RED", "n": len(xs)}


def price_at(minutes: dict, T: datetime):
    """minutes: {minute as datetime: close} of one leg. The close of minute T, else the latest in the five minutes before it."""
    for k in range(BACK + 1):
        v = minutes.get(T - timedelta(minutes=k))
        if v is not None:
            return v
    return None


def sessions_left(days: list, day: date, expiry: date) -> int:
    return sum(1 for d in days if day < d <= expiry)


def checkpoints(day: date, first: time) -> list:
    out, t = [], ist(day, max(first, DAY_FROM))
    while t.time() <= DAY_TO:
        out.append(t)
        t += timedelta(minutes=5)
    return out


def picks_at(rows: dict, spot, run_ts: datetime, stop: datetime) -> dict:
    """{'PUT': pick or None, 'CALL': pick or None} by the baseline's own picking code on one chain."""
    import run_x1_put_wall as X1
    fwd = L.forward(rows, spot)
    F, T = (fwd["forward"] if fwd else None), L.years_to(run_ts, stop)
    puts = sorted(k for k, typ in rows if typ == "PE")
    k = L.select_by_delta(L.put_deltas(rows, F, T, spot), K.TARGET_DELTA) if F is not None else None
    return {"PUT": H.pick_put_spread(puts, spot, k, X1.WIDTH, strict=False) if k is not None else None,
            "CALL": C.pick_call_spread(rows, spot, F, T, K.TARGET_DELTA, K.WIDTH)}


def path_of(legs_min: dict, short, long_, typ: str, days: list, entry: datetime, a: Decimal) -> list:
    """The baseline's path rows for one spread: [time, 1, short bid, short ask, long bid, long ask, None] at each checkpoint."""
    out = []
    for d in days:
        for T in checkpoints(d, entry.time() if d == entry.date() else DAY_FROM):
            s = synth(price_at(legs_min.get((short, typ), {}), T), a)
            g = synth(price_at(legs_min.get((long_, typ), {}), T), a)
            out.append([T.isoformat(), 1, s and str(s["bid"]), s and str(s["ask"]), g and str(g["bid"]), g and str(g["ask"]), None])
    return out


def typ_of(x) -> str:
    return "CE" if str(x).upper().startswith("C") else "PE"


def label(ts_text: str) -> datetime:
    """'YYYY-MM-DD HH:MI' (the stored Indian clock) -> that minute as an Indian datetime."""
    import replay_situations as RS
    return datetime.strptime(ts_text, "%Y-%m-%d %H:%M").replace(tzinfo=RS.IST)


# ------------------------------------------------------------------ build
def build(symbol: str, store: dict, a: Decimal, read=None) -> dict:
    import replay_situations as RS
    import run_read1_stage0 as RD
    read = read or RS.psql_json
    iid = INSTRUMENT[symbol]
    rates = {(i, e): v for i, e, v in store["rates"]}
    skipped = Counter()
    bad = set()
    for c in read("select contamination_start as a, contamination_end as b, affected_tables as tables, symbols from public.data_contamination_ranges "
                  f"where contamination_start < timestamptz '{UNTIL} 00:00+05:30' and contamination_end >= timestamptz '{FROM} 00:00+05:30'"):
        if (c["symbols"] is None or symbol in c["symbols"]) and TABLES & set(c["tables"] or []):
            d, end = RD.ist_day(RS.ts(c["a"])), RD.ist_day(RS.ts(c["b"]))
            while d <= end:
                bad.add(d)
                d += timedelta(days=1)
    # /*A*/ the index from 09:15 to the 10:00 bar, every day of the period
    spot = {}
    for x, y in RD.chunks(FROM, UNTIL, 31):
        for r in read("/*A*/ select trade_date::text as d, to_char(bar_ts at time zone 'UTC', 'HH24:MI') as hm, open, high, low, close from public.hist_spot_bars_1m "
                      f"where instrument_id = '{iid}' and trade_date >= date '{x}' and trade_date < date '{y}' "
                      "and to_char(bar_ts at time zone 'UTC', 'HH24:MI') >= '09:15' and to_char(bar_ts at time zone 'UTC', 'HH24:MI') <= '10:00'"):
            spot.setdefault(date.fromisoformat(r["d"]), []).append((time.fromisoformat(r["hm"]), float(r["open"]), float(r["high"]), float(r["low"]), float(r["close"])))
    days = sorted(d for d in spot if FROM <= d < UNTIL)
    entries = []
    for day in days:
        assert FROM <= day < UNTIL
        if day in bad:
            skipped["day in the contamination register"] += 1
            continue
        at10 = next((b[4] for b in spot[day] if b[0] == ENTRY_AT), None)
        if at10 is None:
            skipped["no index bar at 10:00"] += 1
            continue
        E = ist(day, ENTRY_AT)
        lo, hi = (E - timedelta(minutes=BACK)).strftime("%Y-%m-%d %H:%M:59+00"), E.strftime("%Y-%m-%d %H:%M:59+00")
        # /*B*/ every strike of every expiry in the six minutes to the 10:00 bar
        rows = read("/*B*/ select expiry_date::text as e, strike, option_type, close, to_char(bar_ts at time zone 'UTC', 'YYYY-MM-DD HH24:MI') as minute_label from public.hist_option_bars_1m "
                    f"where instrument_id = '{iid}' and trade_date = date '{day}' and bar_ts >= timestamptz '{lo}' and bar_ts <= timestamptz '{hi}'")
        exps = sorted({r["e"] for r in rows if date.fromisoformat(r["e"]) >= day})
        if not exps:
            skipped["no option bars at 10:00"] += 1
            continue
        week = exps[0]
        left = sessions_left(days, day, date.fromisoformat(week))
        if left not in (1, 2, 3, 4):
            skipped[f"sessions left {left}" if left <= 5 else "sessions left over 5"] += 1
            continue
        mins = {}
        for r in rows:
            if r["e"] == week and r["close"] is not None:
                mins.setdefault((D(r["strike"]), typ_of(r["option_type"])), {})[label(r["minute_label"])] = r["close"]
        chain = {}
        for key, m in mins.items():
            q = synth(price_at(m, E), a)
            if q is not None:
                chain[key] = q
        stop = ist(date.fromisoformat(week), EXPIRY_STOP)
        picks = picks_at(chain, D(at10), E, stop)
        e = {"week": week, "left": left, "day": day, "strong": False, "PUT": None, "CALL": None}
        e.update(candle_bars(spot[day]))
        want = [(side, picks[side]) for side in ("PUT", "CALL") if picks[side] is not None]
        for side in ("PUT", "CALL"):
            if picks[side] is None:
                skipped[f"{side}: no strike to pick"] += 1
        if want:
            held = [d for d in days if day <= d <= date.fromisoformat(week)]
            cond = " or ".join(f"(strike = {p[k]} and option_type = '{next(r['option_type'] for r in rows if typ_of(r['option_type']) == O1_TYP[side])}')"
                               for side, p in want for k in ("short", "long"))
            # /*C*/ the four legs, every minute, from the entry day to expiry
            legs_min = {}
            for r in read("/*C*/ select strike, option_type, close, to_char(bar_ts at time zone 'UTC', 'YYYY-MM-DD HH24:MI') as minute_label from public.hist_option_bars_1m "
                          f"where instrument_id = '{iid}' and expiry_date = date '{week}' and trade_date >= date '{day}' and trade_date <= date '{week}' and ({cond})"):
                if r["close"] is not None:
                    legs_min.setdefault((D(r["strike"]), typ_of(r["option_type"])), {})[label(r["minute_label"])] = r["close"]
            for side, p in want:
                pos = {"symbol": symbol, "week": week, "method": "DELTA-0.30", "side": side, "cohort": left, "short": str(p["short"]), "long": str(p["long"]),
                       "width": str(abs(p["short"] - p["long"])), "lot": LOT[symbol], "exchange": RS.EXCHANGE[symbol], "entry_ts": E.isoformat(), "expiry_day": week,
                       "path": path_of(legs_min, p["short"], p["long"], O1_TYP[side], held, E, a)}
                Lf = PM.life(pos, rates)
                if Lf is None:
                    skipped[f"{side}: not opened or not closable"] += 1
                    continue
                assert Lf["entry_ts"] >= E, "a position opened before the candle was complete"
                e[side] = {"week": week, "left": left, "side": side, "rupees": float(Lf["rupees"]), "stopped": bool(Lf["stopped"])}
        entries.append(e)
    return {"symbol": symbol, "entries": entries, "arms": O1.arms_of(entries), "skipped": dict(skipped), "days": len(days),
            "weeks": sorted({e["week"] for e in entries})}


O1_TYP = {"PUT": "PE", "CALL": "CE"}


# ------------------------------------------------------------------ the verdict
def verdict(gap: dict, place_each: dict, place_both) -> str:
    """gap: {symbol: OPEN-SIDE less MIRROR}; place_each: {symbol: place on rupees}; place_both: the place for both together."""
    if any(g is None for g in gap.values()) or place_both is None or any(p is None for p in place_each.values()):
        return "NO VERDICT: an arm is empty"
    if all(g > 0 for g in gap.values()) and all(p >= 80 for p in place_each.values()) and place_both >= 95:
        return "CARRIES"
    if all(g <= 0 for g in gap.values()) or place_both < 80:
        return "DOES NOT CARRY"
    return "MIXED"


def pc(x) -> str:
    return "none" if x is None else f"{x:.1f}"


def report(res: dict, rnd: dict) -> tuple:
    Lr, gap, place_each = [], {}, {}
    for sym, r in res.items():
        a = r["arms"]
        Lr.append(f"\n===== {sym} =====")
        Lr.append(f"days read {r['days']}; entries {len(r['entries'])} in {len(r['weeks'])} expiry weeks; candle: "
                  + ", ".join(f"{k} {n}" for k, n in sorted(Counter(e["colour"] for e in r["entries"]).items())))
        Lr.append("left out: " + ("; ".join(f"{k} {n}" for k, n in sorted(r["skipped"].items())) or "none"))
        for name in ("BOTH", "OPEN-SIDE", "MIRROR"):
            Lr.append(O1.row(name, O1.measures(a[name])))
        mo, mm = O1.measures(a["OPEN-SIDE"]), O1.measures(a["MIRROR"])
        gap[sym] = mo["rupees"] - mm["rupees"] if mo["n"] and mm["n"] else None
        pr, pl = O1.place(mo["rupees"], [x[0] for x in rnd[sym]]), O1.place(mo["losses"], [x[1] for x in rnd[sym]])
        place_each[sym] = pr
        Lr.append(f"  OPEN-SIDE less MIRROR: {mo['rupees'] - mm['rupees']:+,.0f} rupees; OPEN-SIDE did better in {O1.weeks_better(a['OPEN-SIDE'], a['MIRROR'], r['weeks'])} "
                  f"of {len(r['weeks'])} weeks, MIRROR in {O1.weeks_better(a['MIRROR'], a['OPEN-SIDE'], r['weeks'])}; gap an entry {(mo['rupees'] - mm['rupees']) / max(1, mo['n']):+,.0f}")
        Lr.append(f"  against {len(rnd[sym]):,} random side choices: rupees place {pc(pr)} ({O1.reading(pr)}); sum of losses place {pc(pl)} ({O1.reading(pl)})")
        for title, key in (("half of the period", lambda e: "Apr-Sep 2025" if e["day"] < HALF_1[1] else "Oct 2025-Mar 2026"), ("side sold", lambda e: O1.SIDE_OF.get(e["colour"])),
                           ("sessions left", lambda e: e["left"])):
            parts = []
            for k in sorted({key(e) for e in r["entries"] if O1.SIDE_OF.get(e["colour"])}, key=str):
                g = O1.arms_of([e for e in r["entries"] if O1.SIDE_OF.get(e["colour"]) and key(e) == k])
                parts.append(f"{k}: {sum(p['rupees'] for p in g['OPEN-SIDE']) - sum(p['rupees'] for p in g['MIRROR']):+,.0f} ({len(g['OPEN-SIDE'])})")
            Lr.append(f"  gap by {title} (described only): " + "; ".join(parts))
    syms = list(res)
    mo = O1.measures([p for s in syms for p in res[s]["arms"]["OPEN-SIDE"]])
    mm = O1.measures([p for s in syms for p in res[s]["arms"]["MIRROR"]])
    pair = [tuple(sum(rnd[s][i][j] for s in syms) for j in (0, 1)) for i in range(min(len(rnd[s]) for s in syms))]
    pb = O1.place(mo["rupees"], [x[0] for x in pair])
    Lr.append("\n===== BOTH INDICES =====")
    for name in ("BOTH", "OPEN-SIDE", "MIRROR"):
        Lr.append(O1.row(name, O1.measures([p for s in syms for p in res[s]["arms"][name]])))
    Lr.append(f"  OPEN-SIDE less MIRROR: {mo['rupees'] - mm['rupees']:+,.0f} rupees; place among random side choices: rupees {pc(pb)}, "
              f"sum of losses {pc(O1.place(mo['losses'], [x[1] for x in pair]))}")
    v = verdict(gap, place_each, pb)
    Lr.append(f"\nVERDICT (frozen text, section 6): {v}")
    return Lr, v


def evidence(res: dict, a: dict, v: str) -> str:
    out = {"version": VERSION, "verdict": v, "allowance": {k: str(x) for k, x in a.items()},
           "indices": {sym: [{"week": e["week"], "left": e["left"], "day": e["day"].isoformat(), "colour": e["colour"], "bars": e["n"], "put": e["PUT"], "call": e["CALL"]}
                             for e in r["entries"]] for sym, r in res.items()}}
    return json.dumps(out, indent=1, sort_keys=True)


def checks(res: dict, rnd: dict) -> list:
    out = []
    for sym, r in res.items():
        a = r["arms"]
        coloured = [e for e in r["entries"] if e["colour"] in O1.SIDE_OF]
        out += [(f"{sym}: every entry day is inside 1 Apr 2025 to 30 Mar 2026", all(FROM <= e["day"] < UNTIL for e in r["entries"]) and len(r["entries"]) > 0),
                (f"{sym}: every entry has 1 to 4 sessions left", all(e["left"] in (1, 2, 3, 4) for e in r["entries"])),
                (f"{sym}: OPEN-SIDE and MIRROR together are every position at an entry with a colour",
                 len(a["OPEN-SIDE"]) + len(a["MIRROR"]) == sum((e["PUT"] is not None) + (e["CALL"] is not None) for e in coloured) > 0),
                (f"{sym}: every candle has at least {MIN_BARS} bars or is NONE", all(e["n"] >= MIN_BARS or e["colour"] == "NONE" for e in r["entries"])),
                (f"{sym}: at least 100 positions were built", len(a["BOTH"]) >= 100),
                (f"{sym}: {O1.DRAWS:,} random draws", len(rnd[sym]) == O1.DRAWS)]
    return out


def main() -> int:
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_OPEN1X_unseen_weeks_v0.1_FOR_FREEZE_2026-12-21.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}. Unseen weeks: 1 Apr 2025 to 30 Mar 2026. The verdict is fixed in the frozen text.")
    if got != DEFINITION_SHA256:
        return 1
    s1, stores, allow = os.path.join(ENGINE, "runtime", "s1"), {}, {}
    for sym in ("NIFTY", "SENSEX"):
        with open(os.path.join(s1, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            stores[sym] = json.load(fh)
        allow[sym] = allowance_from(stores[sym])
        print(f"crossing allowance measured from the thirteen weeks, {sym}: {allow[sym]} a leg each way (before the one tick and charges)", flush=True)
    res, rnd = {}, {}
    for sym in ("NIFTY", "SENSEX"):
        res[sym] = build(sym, stores[sym], allow[sym])
        rnd[sym] = O1.random_sides(res[sym]["entries"])
        print(f"{sym}: built {len(res[sym]['arms']['BOTH'])} positions at {len(res[sym]['entries'])} entries", flush=True)
    lines, v = report(res, rnd)
    print("\n".join(lines))
    body = evidence(res, allow, v)
    with open(os.path.join(s1, "OPEN1X-entries.json"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(body)
    print(f"\nwritten runtime/s1/OPEN1X-entries.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    ok = True
    for name, good in checks(res, rnd):
        ok &= good
        print(f"check: {name}: {'YES' if good else 'NO'}")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
