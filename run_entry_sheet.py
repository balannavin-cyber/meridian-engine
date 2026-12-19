#!/usr/bin/env python3
"""ENTRY-1: what MERIDIAN knew at each entry. An evidence sheet with NO outcome in it.

S110_ENTRY_SHEET. Registered in register addendum 39 (18 Dec 2026) before its first run. Consultant's ruling of
18 Dec, adopted by the operator at 18:31 IST: the entry decision is the object of research. Used weeks.

  read    reads the database once (not in market hours). For every entry of the stored positions (index, expiry
          week, sessions left), the READ-1 readings formed at 09:50 on the entry day from rows stored by then,
          the price facts, and breadth. Stores them. No position result is read.
          v2 (19 Dec): the futures reading in all four cases of price and open interest with its raw changes and
          contract; spot since the day's open; VIX change in per cent; the first breadth reading of the morning.
          v2 writes new files; the v1 sheets hashed in register addendum 40 are not touched.
  sheet   reads the stored files only. Writes one row an entry: the readings, the price and volatility facts, and
          what each side's spread offered at the entry (credit, width, distance of the sold strike). Prints the
          coverage of every reading and the sheet's sha256.

RULE 0a. An entry fills at the 10:00 checkpoint. A reading is in the sheet only if its last input was stored at
or before the entry time; otherwise it is LATE. The premium facts are the entry checkpoint's own quotes. The
sheet holds no exit, no result and no later price: tests/test_entry_sheet.py asserts its columns.

A day with a registered data defect is LEFT OUT (its readings are not used). A reading with no source for that
date is MISSING. Breadth is read by its timestamp only (its storage time is not recorded), and is marked so.

Usage:
  python3 run_entry_sheet.py --stage read  --symbol NIFTY
  python3 run_entry_sheet.py --stage sheet --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_s1 as R  # noqa: E402
from merdian_compute.situations.premium import D, usable_quote  # noqa: E402

VERSION = "ENTRY-SHEET-v2"
READ_GRID = time(9, 50)                  # READ-1's base run: the first at or after 09:50, within 10 minutes
BREADTH_FROM, BREADTH_UNTIL = time(9, 20), time(9, 55)
READINGS = ("H1", "H4", "H5", "H6", "H7", "H9", "H10", "H11", "B_PREV", "B_RET5")
READING_NAMES = {"H1": "net gamma sign (V2)", "H4": "put OI with IV", "H5": "futures build (prior day)", "H6": "basis change",
                 "H7": "put wall state", "H9": "inside wall corridor", "H10": "implied against realised", "H11": "VIX change",
                 "B_PREV": "against previous close", "B_RET5": "five-session return"}
NO_STATE = ("MISSING", "UNKNOWN", "LATE", "LEFT OUT")
SHEET = ("symbol", "week", "entry_day", "entry_ts", "sessions_left", "read_ts", "known_by") + READINGS + (
    "gamma_r", "ret_5d_pct", "ret_1d_pct", "gap_pct", "since_open_pct", "range_pos_10d", "realised_vol_5d", "expected_move_pct",
    "vix", "vix_prev_close", "vix_chg_pct", "fut_state", "fut_px_chg_pct", "fut_oi_chg_pct", "fut_contract", "fut_reading_day",
    "breadth_ts", "breadth_score", "breadth_regime", "advances", "declines", "breadth_first_score", "breadth_prev_score",
    "put_credit", "put_width", "put_credit_pct_width", "put_dist_pct", "put_dist_in_moves",
    "call_credit", "call_width", "call_credit_pct_width", "call_dist_pct", "call_dist_in_moves", "wall_put", "wall_put_dist_pct")
FORBIDDEN = ("rupees", "exit", "pnl", "result", "outcome", "stopped", "won", "carried")


# ------------------------------------------------------------------ pure helpers
def price_facts(spot_now: float, past_paths: list) -> dict:
    """past_paths: completed sessions before the entry day, oldest first, each [(ts, price)]. Nothing of the entry day."""
    closes = [p[-1][1] for p in past_paths]
    last10 = [x for p in past_paths[-10:] for _, x in p]
    hi, lo = (max(last10), min(last10)) if last10 else (None, None)
    return {"ret_5d_pct": (closes[-1] / closes[-6] - 1) * 100 if len(closes) >= 6 else None,
            "ret_1d_pct": (closes[-1] / closes[-2] - 1) * 100 if len(closes) >= 2 else None,
            "gap_pct": (spot_now / closes[-1] - 1) * 100 if closes else None,
            "range_pos_10d": (spot_now - lo) / (hi - lo) if last10 and len(past_paths) >= 10 and hi > lo else None}


FUT_STATES = ("LONG_BUILD", "SHORT_BUILD", "LONG_UNWIND", "SHORT_COVER")


def futures_quadrant(px_now, px_prev, oi_now, oi_prev) -> dict:
    """The four conventional cases of price and open interest, same contract, last completed session against the one
    before. No size threshold: the raw changes are kept beside the state. A conventional reading of price with OI,
    not evidence of who traded."""
    if None in (px_now, px_prev, oi_now, oi_prev) or not float(px_prev) or not float(oi_prev):
        return {"fut_state": "UNKNOWN", "fut_px_chg_pct": None, "fut_oi_chg_pct": None}
    dp, do = (float(px_now) / float(px_prev) - 1) * 100, (float(oi_now) / float(oi_prev) - 1) * 100
    state = ("FLAT" if dp == 0 or do == 0 else "LONG_BUILD" if dp > 0 and do > 0 else "SHORT_BUILD" if dp < 0 and do > 0
             else "LONG_UNWIND" if dp < 0 else "SHORT_COVER")
    return {"fut_state": state, "fut_px_chg_pct": dp, "fut_oi_chg_pct": do}


def entries_of(positions: list) -> list:
    """Distinct entries: (week, sessions left) with the entry time, oldest first."""
    seen = {}
    for p in positions:
        seen.setdefault((p["week"], int(p["cohort"])), p["entry_ts"])
    return sorted(({"week": w, "left": c, "entry_ts": t} for (w, c), t in seen.items()), key=lambda e: e["entry_ts"])


def premium_facts(p: dict) -> dict:
    """What one spread offered at its entry checkpoint: the first stored row's own quotes."""
    ts, has, sb, sa, lb, la, spot = p["path"][0]
    if ts != p["entry_ts"] or not has or not usable_quote(sb, sa)[0] or not usable_quote(lb, la)[0] or spot is None:
        return {}
    credit, width, s = D(sb) - D(la), D(p["width"]), D(spot)
    sign = 1 if p["side"] == "PUT" else -1
    return {"credit": credit, "width": width, "credit_pct_width": float(credit / width * 100),
            "dist_pct": float(sign * (s - D(p["short"])) / s * 100), "dist_pts": float(sign * (s - D(p["short"])))}


def reading(state: dict, name: str, decision_ts, entry_ts) -> str:
    if "left_out" in state:
        return "LEFT OUT"
    if decision_ts is None:
        return "MISSING"
    if datetime.fromisoformat(decision_ts) > datetime.fromisoformat(entry_ts):
        return "LATE"
    return (state.get("states") or {}).get(name, "MISSING")


def row_of(symbol: str, e: dict, obs: dict, positions: list) -> dict:
    o = obs.get(f"{e['week']}|{e['left']}") or {}
    late = o.get("decision_ts") is None or datetime.fromisoformat(o["decision_ts"]) > datetime.fromisoformat(e["entry_ts"])
    usable = "left_out" not in o and not late
    row = {"symbol": symbol, "week": e["week"], "entry_day": e["entry_ts"][:10], "entry_ts": e["entry_ts"], "sessions_left": e["left"],
           "read_ts": o.get("run_ts"), "known_by": o.get("decision_ts")}
    for r in READINGS:
        row[r] = reading(o, r, o.get("decision_ts"), e["entry_ts"])
    done = ("ret_5d_pct", "ret_1d_pct", "realised_vol_5d", "vix_prev_close", "fut_px_chg_pct", "fut_oi_chg_pct", "fut_contract", "fut_reading_day")
    for k in ("gamma_r", "ret_5d_pct", "ret_1d_pct", "gap_pct", "since_open_pct", "range_pos_10d", "realised_vol_5d", "expected_move_pct", "vix",
              "vix_prev_close", "vix_chg_pct", "fut_px_chg_pct", "fut_oi_chg_pct", "fut_contract", "fut_reading_day"):
        row[k] = o.get(k) if usable or k in done and "left_out" not in o else None       # completed-session facts do not depend on the morning read
    row["fut_state"] = "LEFT OUT" if "left_out" in o else o.get("fut_state", "MISSING")
    b = o.get("breadth") or {}
    for k, src in (("breadth_ts", "ts"), ("breadth_score", "score"), ("breadth_regime", "regime"), ("advances", "adv"), ("declines", "dec"),
                   ("breadth_first_score", "first_score"), ("breadth_prev_score", "prev_score")):
        row[k] = b.get(src)
    em_pts = o.get("em") if usable else None
    mine = [p for p in positions if p["week"] == e["week"] and int(p["cohort"]) == e["left"]]
    for side, key in (("PUT", "put"), ("CALL", "call")):
        f = next((premium_facts(p) for p in mine if p["method"] == "DELTA-0.30" and p["side"] == side), {})
        row.update({f"{key}_credit": f.get("credit"), f"{key}_width": f.get("width"), f"{key}_credit_pct_width": f.get("credit_pct_width"),
                    f"{key}_dist_pct": f.get("dist_pct"),
                    f"{key}_dist_in_moves": f["dist_pts"] / em_pts if f and em_pts else None})
    w = next((premium_facts(p) for p in mine if p["method"] == "WALL"), None)
    row.update({"wall_put": "none" if w is None else "yes", "wall_put_dist_pct": (w or {}).get("dist_pct")})
    return row


# ------------------------------------------------------------------ stage "read"
def read_breadth(read, lo: date, hi: date, ist) -> dict:
    """{day: {"am": row, "close": row}} from market_breadth_intraday, by timestamp. {"error": text} if it cannot be read."""
    import run_read1_stage0 as RD
    try:
        rows = read("select ts, advances as adv, declines as dec, breadth_score as score, breadth_regime as regime from public.market_breadth_intraday "
                    f"where {RD.rng('ts', lo - timedelta(days=7), hi)} and universe_id = (select universe_id from public.active_breadth_universe limit 1)")
    except BaseException as ex:                                      # a refusal must be visible in the sheet, never a silent blank
        return {"error": f"{type(ex).__name__}: {str(ex)[:120]}"}
    out = {}
    for r in rows:
        t = ist(r["ts"])
        d = out.setdefault(t.date(), {"am": None, "first": None, "close": None})
        x = dict(r, ts=t)
        if BREADTH_FROM <= t.time() <= BREADTH_UNTIL and (d["first"] is None or t < d["first"]["ts"]):
            d["first"] = x
        if BREADTH_FROM <= t.time() <= BREADTH_UNTIL and (d["am"] is None or t > d["am"]["ts"]):
            d["am"] = x
        if t.time() <= time(15, 30) and (d["close"] is None or t > d["close"]["ts"]):
            d["close"] = x
    return {"days": out, "rows": len(rows)}


def build(symbol: str, positions: list) -> dict:
    import replay_situations as RS
    import run_read1_stage0 as RD
    import run_x1_put_wall as X1
    ents = entries_of(positions)
    days = sorted({date.fromisoformat(e["entry_ts"][:10]) for e in ents})
    lo, hi = days[0], days[-1] + timedelta(days=1)
    for d in (lo, hi - timedelta(days=1)):
        RS.refuse_reserved(symbol, d)
    data = RD.Data(symbol, lo, hi, RS.psql_json, "official")
    bad = data.bad_days()
    sessions = sorted(d for d in {k[0] for k in data.runs} if d.isoformat() not in data.closed)
    week_of = {date.fromisoformat(e["entry_ts"][:10]): e["week"] for e in ents}
    for a, b in RD.chunks(lo, hi, 7):
        ids = [r["run_id"] for d in days if a <= d < b for r in [RD.pick_run(data.runs.get((d, week_of[d]), []), X1.ist(d, READ_GRID))] if r]
        data.load_v2(ids, a, b)
    breadth = read_breadth(RS.psql_json, lo, hi, lambda t: RS.ts(t).astimezone(RS.IST))
    obs = {}
    for e in ents:
        d = date.fromisoformat(e["entry_ts"][:10])
        key = f"{e['week']}|{e['left']}"
        if d in bad:
            obs[key] = {"left_out": bad[d]}
            continue
        earlier = [x for x in sessions if x < d]
        prev = earlier[-1] if earlier else None
        chain = d >= RD.CHAIN_FROM
        if chain:
            need = [RD.pick_run(data.runs.get((d, e["week"]), []), X1.ist(d, READ_GRID))]
            if prev and prev >= RD.CHAIN_FROM:
                need.append(RD.last_run(data.runs.get((prev, e["week"]), []), prev))
            data.load_chain(e["week"], need, prev if prev and prev >= RD.CHAIN_FROM else d, d + timedelta(days=1))
        o = RD.observe(data, d, prev, READ_GRID, e["week"], chain)
        past = [x for x in sorted(data.spot) if x < d and x.isoformat() not in data.closed and len(data.spot[x]) > 1]
        spot = o.get("spot")
        rec = {k: o.get(k) for k in ("states", "decision_ts", "run_ts", "em", "spot")}
        rec["gamma_r"] = o.get("r")
        rec["realised_vol_5d"] = o.get("rv")
        rec["expected_move_pct"] = o["em"] / spot * 100 if o.get("em") and spot else None
        rec.update(price_facts(spot, [data.spot[x] for x in past]) if spot else {})
        vr = data.vix_run.get(o.get("run_id"))
        rec["vix"] = vr[0] if vr else None
        rec["vix_prev_close"] = data.vix_close.get(past[-1]) if past else None
        rec["vix_chg_pct"] = (rec["vix"] / rec["vix_prev_close"] - 1) * 100 if rec["vix"] and rec["vix_prev_close"] else None
        today = [x for t, x in data.spot.get(d, []) if o.get("run_ts") and t <= datetime.fromisoformat(o["run_ts"])]
        rec["since_open_pct"] = (spot / today[0] - 1) * 100 if spot and today else None        # the session's first 5-minute point to the read
        done = sorted(x for x in data.fut if x < d)
        rec.update({"fut_state": "MISSING" if not data.fut else "UNKNOWN", "fut_contract": None, "fut_reading_day": None})
        if len(done) >= 2:
            t1, t0 = done[-1], done[-2]
            es = sorted(x for x in data.fut[t1] if date.fromisoformat(x) >= t1)
            if es and es[0] in data.fut[t0]:                              # the same contract on both days, so a roll is not read as liquidation
                a, b = data.fut[t1][es[0]], data.fut[t0][es[0]]
                rec.update(futures_quadrant(a["px"], b["px"], a["oi"], b["oi"]))
                rec.update({"fut_contract": es[0], "fut_reading_day": t1.isoformat()})
        if "error" in breadth:
            rec["breadth"] = {"regime": "UNREADABLE: " + breadth["error"]}
        else:
            am = (breadth["days"].get(d) or {}).get("am")
            pc = (breadth["days"].get(prev) or {}).get("close") if prev else None
            fs = (breadth["days"].get(d) or {}).get("first")
            rec["breadth"] = {"ts": am["ts"].isoformat() if am else None, "score": am["score"] if am else None, "regime": am["regime"] if am else "MISSING",
                              "adv": am["adv"] if am else None, "dec": am["dec"] if am else None, "first_score": fs["score"] if fs else None,
                              "prev_score": pc["score"] if pc else None}
        obs[key] = rec
        data.chain = {}
    return {"version": VERSION, "symbol": symbol, "obs": obs, "breadth_rows": breadth.get("rows"), "breadth_error": breadth.get("error")}


# ------------------------------------------------------------------ stage "sheet"
def coverage(rows: list) -> None:
    print("   reading                      entries with a state | MISSING UNKNOWN LATE LEFT OUT | first entry with a state | states")
    for r in READINGS:
        c = Counter(x[r] for x in rows)
        have = [x for x in rows if x[r] not in NO_STATE]
        states = ", ".join(f"{k} {v}" for k, v in sorted(c.items()) if k not in NO_STATE)
        print(f"   {READING_NAMES[r]:<28} {len(have):>12} of {len(rows):<3} | {c['MISSING']:>7} {c['UNKNOWN']:>7} {c['LATE']:>4} {c['LEFT OUT']:>8}"
              f" | {(have[0]['entry_day'] if have else '-'):>24} | {states}")
    c = Counter(x["fut_state"] for x in rows)
    have = [x for x in rows if x["fut_state"] in FUT_STATES]
    print(f"   {'futures, four cases':<28} {len(have):>12} of {len(rows):<3} | {c['MISSING']:>7} {c['UNKNOWN'] + c['FLAT']:>7} {0:>4} {c['LEFT OUT']:>8}"
          f" | {(have[0]['entry_day'] if have else '-'):>24} | " + ", ".join(f"{k} {c[k]}" for k in FUT_STATES if c[k]))
    b = Counter(str(x["breadth_regime"]) for x in rows if x["breadth_regime"] not in (None, "", "MISSING", "LEFT OUT"))
    print(f"   {'breadth regime':<28} {sum(b.values()):>12} of {len(rows):<3} | {'':30} | {'':>24} | " + ", ".join(f"{k} {v}" for k, v in sorted(b.items())))
    rp = [x["range_pos_10d"] for x in rows if x["range_pos_10d"] not in (None, "")]
    print(f"   {'10-session range, thirds':<28} {len(rp):>12} of {len(rows):<3} | {'':30} | {'':>24} | "
          f"bottom {sum(float(v) < 1 / 3 for v in rp)}, middle {sum(1 / 3 <= float(v) <= 2 / 3 for v in rp)}, top {sum(float(v) > 2 / 3 for v in rp)}")
    for label, key in (("place in 10-session range", "range_pos_10d"), ("spot since today's open", "since_open_pct"),
                       ("breadth (by timestamp)", "breadth_score"), ("VIX at the read", "vix"), ("expected move", "expected_move_pct"),
                       ("put spread quoted", "put_credit"), ("call spread quoted", "call_credit")):
        have = [x for x in rows if x[key] is not None]
        print(f"   {label:<28} {len(have):>12} of {len(rows):<3} | {'':>30} | {(have[0]['entry_day'] if have else '-'):>24} |")
    print(f"   a wall put spread existed at {sum(1 for x in rows if x['wall_put'] == 'yes')} of {len(rows)} entries")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=("read", "sheet"))
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    a = ap.parse_args()
    s1 = os.path.join(R.OUT_DIR, f"S1-paths-{a.symbol}.json")
    ob = os.path.join(R.OUT_DIR, f"ENTRY-OBS-v2-{a.symbol}.json")
    if not os.path.exists(s1):
        raise SystemExit(f"STOP: {s1} not found; run `run_s1.py --stage paths` first.")
    with open(s1, encoding="utf-8") as fh:
        positions = json.load(fh)["positions"]
    if a.stage == "read":
        store = build(a.symbol, positions)
        with open(ob, "w", encoding="utf-8") as fh:
            json.dump(R.jsonable(store), fh)
        print(f"{VERSION} {a.symbol}: stored the readings of {len(store['obs'])} entries in {ob}. No position result was read."
              + (f" Breadth could not be read: {store['breadth_error']}" if store["breadth_error"] else f" Breadth rows read: {store['breadth_rows']}."))
        return 0
    if not os.path.exists(ob):
        raise SystemExit(f"STOP: {ob} not found; run `--stage read` first.")
    with open(ob, encoding="utf-8") as fh:
        store = json.load(fh)
    ents = entries_of(positions)
    rows = [row_of(a.symbol, e, store["obs"], positions) for e in ents]
    assert not [c for c in SHEET if any(w in c for w in FORBIDDEN)], "the sheet must hold no outcome"
    path = os.path.join(R.OUT_DIR, f"ENTRY-SHEET-v2-{a.symbol}.csv")          # v1 sheets are left as they were hashed
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(SHEET)
        for x in rows:
            w.writerow([("" if x[k] is None else (f"{x[k]:.4f}" if isinstance(x[k], float) else x[k])) for k in SHEET])
    with open(path, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    print(f"{VERSION} {a.symbol}: {len(rows)} entries, {rows[0]['entry_day']} to {rows[-1]['entry_day']}. EVIDENCE ONLY: no exit, no result, no later price.")
    print("Readings were formed at 09:50 on the entry day and are shown only if stored by the entry time. Exposure readings are modelled")
    print("from open interest, not observed trading. Breadth is by timestamp only. Tape: none exists for these weeks.")
    print("\n1. Coverage")
    if store.get("breadth_error"):
        print(f"   BREADTH COULD NOT BE READ: {store['breadth_error']}")
    coverage(rows)
    late = sum(1 for x in rows if x["H1"] == "LATE")
    print(f"   entries whose readings were stored after the entry time (not used): {late}; on a defect day (not used): {sum(1 for x in rows if x['H1'] == 'LEFT OUT')}")
    print(f"\nwritten {path}\nsha256 {digest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
