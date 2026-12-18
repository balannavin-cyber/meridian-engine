#!/usr/bin/env python3
"""S2b discovery, stage 2: what MERIDIAN read at each close, and what the other overnight actions would have done.

S110_S2B_STAGE2. Registered in register addendum 36 (18 Dec 2026) before its first run. DISCOVERY: it describes;
it tests no rule and sets no threshold. Used weeks; one position gives several nights.

Two stages, as S1:
  read   reads the database once (not in market hours). Stores, for the same positions as run_s1.py:
           * the quotes of the NEARER strike: the second listed strike beyond the sold strike, away from spot
           * at each session's close (last checkpoint at or before 15:25 with usable quotes on both legs): the
             chain's at-the-money implied volatility then, at the session's first run and at the previous close;
             the own delta of the sold leg, the bought leg and the nearer strike
           * the READ-1 readings (run_read1_stage0.observe) formed at 15:15 from rows stored by then
         It computes no result.
  eval   reads the stored files only. No database.

Decision time is the close checkpoint, at or before 15:25. A reading whose last input was stored after 15:25 is
shown as LATE and not used (rule 0a). The next open, the next session and every outcome are later facts.

The four actions at the close, measured from that close at executable quotes (sell at the bid, buy at the ask, one
tick of slippage on each leg traded at the close; exchange charges not included, the same for every action):
  CLOSE  the whole spread closed: zero by definition
  HOLD   nothing done
  ROLL   the bought leg sold, the nearer strike bought in its place
  ADD    the nearer strike bought, the bought leg kept
Each is valued at the next session's first usable checkpoint and at that session's end (last checkpoint at or
before 15:25; on expiry day the first at or after 13:30), as what the position could be closed for then.

Usage:
  python3 run_s2b_stage2.py --stage read --symbol NIFTY
  python3 run_s2b_stage2.py --stage eval --symbol NIFTY
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_s1 as R  # noqa: E402
import run_s2b_cases as S1C  # noqa: E402
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402
from merdian_compute.situations.premium import D, usable_quote  # noqa: E402

VERSION = "S2B-STAGE2-v1"
CLOSE_UNTIL = S1C.CLOSE_UNTIL
READ_GRID = time(15, 15)                 # READ-1's base run is the first at or after this, within 10 minutes
NEARER_STEPS = 2                         # the operator's "two strikes" beyond the sold strike
NEAR_PCT = 0.5                           # stage 1's band "within 0.5 % of the sold strike, or past it"; a sort, not a threshold
EXPIRY_END = (13, 30)
READINGS = ("H1", "H4", "H5", "H6", "H7", "H9", "H10", "H11", "B_PREV")
READING_NAMES = {"H1": "net gamma sign (V2)", "H4": "put OI with IV", "H5": "futures build (prior day)", "H6": "basis change",
                 "H7": "put wall state", "H9": "inside wall corridor", "H10": "implied against realised", "H11": "VIX change",
                 "B_PREV": "against previous close"}
STOPPED = ("STOP AT NEXT OPEN", "STOP NEXT SESSION", "STOP LATER")


# ------------------------------------------------------------------ stage "read": per-position extras (pure)
def nearer_strike(rows: dict, short, long_, opt_type: str):
    """The NEARER_STEPS-th listed strike beyond the sold strike, away from spot; None unless it lies inside the spread."""
    ks = sorted(k for (k, typ) in rows if typ == opt_type)
    beyond = [k for k in reversed(ks) if k < short] if opt_type == "PE" else [k for k in ks if k > short]
    if len(beyond) < NEARER_STEPS:
        return None
    k = beyond[NEARER_STEPS - 1]
    return k if (long_ < k < short if opt_type == "PE" else short < k < long_) else None


def close_cycle(legs: list, day_cycles: list, entry_ts):
    ok = [c for c in day_cycles if c["cycle_ts"] > entry_ts and (c["cycle_ts"].hour, c["cycle_ts"].minute) <= CLOSE_UNTIL
          and H.leg_quotes(legs, c.get("run")) is not None]
    return ok[-1] if ok else None


def extra_of(legs: list, entry_run: dict, entry_ts, days: list, data: dict, mkt) -> dict:
    """What stage 2 adds to one stored position. `data` is {day: [cycle]} of its week; `mkt` gives vol and delta."""
    short = next(leg for leg in legs if leg["side"] == "SHORT")
    long_ = next(leg for leg in legs if leg["side"] == "LONG")
    k2 = nearer_strike(entry_run["rows"], D(short["strike"]), D(long_["strike"]), short["opt_type"])
    leg2 = None if k2 is None else dict(short, strike=k2, side="LONG")
    path2, marks = [], {}
    for d in days:
        for c in data[d]:
            if c["cycle_ts"] < entry_ts or leg2 is None:
                continue
            row = (c["run"]["rows"].get((k2, short["opt_type"])) or {}) if c.get("run") else {}
            path2.append([c["cycle_ts"].isoformat(), row.get("bid"), row.get("ask")])
    prev_close_iv = None
    for d in sorted(data):
        runs = [c["run"] for c in data[d] if c.get("run") is not None]
        last = [c["run"] for c in data[d] if c.get("run") is not None and (c["cycle_ts"].hour, c["cycle_ts"].minute) <= CLOSE_UNTIL]
        if d in days and d != days[-1]:
            c0 = close_cycle(legs, data[d], entry_ts)
            if c0 is not None:
                run = c0["run"]
                marks[d.isoformat()] = {"close_ts": c0["cycle_ts"].isoformat(), "iv": mkt.atm_iv(run), "iv_open": mkt.atm_iv(runs[0]) if runs else None,
                                        "iv_prev_close": prev_close_iv, "d_short": mkt.leg_delta(run, short), "d_long": mkt.leg_delta(run, long_),
                                        "d_near": None if leg2 is None else mkt.leg_delta(run, leg2)}
        prev_close_iv = mkt.atm_iv(last[-1]) if last else None
    return {"near": k2, "path2": path2, "marks": marks}


def build(symbol: str) -> dict:
    import replay_situations as RS
    import run_co1_overlay as CO
    import run_pa1_premium as PA
    import run_read1_stage0 as RD
    import run_x1_put_wall as X1
    import run_x4_x3 as X4
    small = {}

    def read(sql):
        if sql not in small:
            small[sql] = RS.psql_json(sql)
        return small[sql]
    cycles, _closed = X4.cycles_of(symbol, read)
    extras, day_week = [], {}
    for expiry, days in cycles:                                   # the same walk as run_s1.build_paths, in the same order
        for d in days:
            day_week[d] = expiry
        stop = PA.stop_ts(symbol, expiry, read)
        data = CO.week_data(symbol, days, expiry, RS.psql_json)
        mkt = CO.Market(expiry, stop)
        for left in PA.SESSIONS_LEFT:
            e = PA.run_entry(symbol, expiry, days, left, stop, read)
            if e["status"] != "OK":
                continue
            held = [d for d in days if d >= e["day"]]
            entry_cyc = next((c for c in data[e["day"]] if c["cycle_ts"] == e["cycle_ts"] and c["run"] is not None), None)

            def add(method, side, legs, pick):
                x = extra_of(legs, entry_cyc["run"], e["cycle_ts"], held, data, mkt) if entry_cyc is not None else {"near": None, "path2": [], "marks": {}}
                extras.append(dict(x, week=expiry, method=method, side=side, cohort=left, short=pick["short"], long=pick["long"], entry_ts=e["cycle_ts"]))
            for method in ("DELTA-0.30", "WALL"):
                x = e["methods"].get(method, {})
                if x.get("short") is None or x.get("status") != "OK":
                    continue
                pick = {"short": x["short"], "long": x["long"], "width": x["width"]}
                add(method, "PUT", H.spread_legs(expiry, pick), pick)
            if entry_cyc is not None:
                F, T = mkt.ft(entry_cyc["run"])
                cp = C.pick_call_spread(entry_cyc["run"]["rows"], entry_cyc["run"]["spot"], F, T, K.TARGET_DELTA, K.WIDTH)
                if cp is not None:
                    add("DELTA-0.30", "CALL", C.call_legs(expiry, cp), cp)
        del data

    # READ-1 readings at the close of every session of those weeks, from rows stored by then
    all_days = sorted(day_week)
    lo, hi = all_days[0], all_days[-1] + timedelta(days=1)
    for d in (lo, hi - timedelta(days=1)):
        RS.refuse_reserved(symbol, d)
    data = RD.Data(symbol, lo, hi, RS.psql_json, "stored")          # not the caching reader: these results are large
    bad = data.bad_days()
    sessions = sorted(d for d in {k[0] for k in data.runs} if d.isoformat() not in data.closed)
    for a, b in RD.chunks(lo, hi, 7):
        ids = [r["run_id"] for d in all_days if a <= d < b for r in [RD.pick_run(data.runs.get((d, day_week[d]), []), X1.ist(d, READ_GRID))] if r]
        data.load_v2(ids, a, b)
    obs = {}
    for d in all_days:
        e = day_week[d]
        if d in bad:
            obs[d.isoformat()] = {"left_out": bad[d]}
            continue
        earlier = [x for x in sessions if x < d]
        prev = earlier[-1] if earlier else None
        chain = d >= RD.CHAIN_FROM
        if chain:
            need = [RD.pick_run(data.runs.get((d, e), []), X1.ist(d, READ_GRID))]
            if prev and prev >= RD.CHAIN_FROM:
                pr = data.runs.get((prev, e), [])
                need += [RD.pick_run(pr, X1.ist(prev, READ_GRID)), RD.last_run(pr, prev)]
            data.load_chain(e, need, prev if prev and prev >= RD.CHAIN_FROM else d, d + timedelta(days=1))
        o = RD.observe(data, d, prev, READ_GRID, e, chain)
        obs[d.isoformat()] = {k: o.get(k) for k in ("states", "decision_ts", "run_ts", "r", "em", "rv", "week")}
        data.chain = {}
    return {"version": VERSION, "symbol": symbol, "extras": extras, "obs": obs}


# ------------------------------------------------------------------ stage "eval" (file only)
def same_position(p: dict, x: dict) -> bool:
    return (p["week"] == x["week"] and p["method"] == x["method"] and p["side"] == x["side"] and int(p["cohort"]) == int(x["cohort"])
            and D(p["short"]) == D(x["short"]) and D(p["long"]) == D(x["long"]) and str(p["entry_ts"]) == str(x["entry_ts"]))


def near_quote(x: dict) -> dict:
    return {datetime.fromisoformat(ts): (b, a) for ts, b, a in x["path2"]}


def action_values(q0, q2_0, qt, q2_t, legs, lot: int, slip) -> dict:
    """Rupees from the close to a later checkpoint for HOLD, ROLL and ADD, against CLOSE = 0. Executable quotes."""
    sa0, lb0 = S1C.quote(legs, q0, "SHORT", "ask"), S1C.quote(legs, q0, "LONG", "bid")
    sat, lbt = S1C.quote(legs, qt, "SHORT", "ask"), S1C.quote(legs, qt, "LONG", "bid")
    out = {"HOLD": ((sa0 - sat) + (lbt - lb0)) * lot, "ROLL": None, "ADD": None}
    if q2_0 is not None and q2_t is not None:
        a2_0, b2_t, s = q2_0[1], q2_t[0], D(slip)
        out["ROLL"] = ((sa0 - sat) + (b2_t - a2_0) - 2 * s) * lot
        out["ADD"] = ((sa0 - sat) + (lbt - lb0) + (b2_t - a2_0) - s) * lot
    return out


def usable(pair):
    if pair is None or not usable_quote(pair[0], pair[1])[0]:
        return None
    return (D(pair[0]), D(pair[1]))


def enrich(night: dict, p: dict, x: dict, obs: dict) -> dict:
    """Adds stage 2's facts to one stage-1 night. Facts at the close first; later facts are named as such."""
    legs = R.legs_of(p)
    cyc = sorted(ST.cycles_from(legs, p["path"]), key=lambda c: c["cycle_ts"])
    d, lot = night["day"], int(p["lot"])
    sign = 1 if p["side"] == "PUT" else -1
    short_k = D(p["short"])
    by_day = {}
    for c in cyc:
        by_day.setdefault(c["cycle_ts"].date(), []).append(c)
    days = sorted(by_day)
    entry = datetime.fromisoformat(p["entry_ts"]) if isinstance(p["entry_ts"], str) else p["entry_ts"]
    # --- at the close
    m = x["marks"].get(d.isoformat()) or {}
    out = dict(night)
    out["mark_ok"] = bool(m) and datetime.fromisoformat(m["close_ts"]) == night["close_ts"]
    iv, ivo, ivp = m.get("iv"), m.get("iv_open"), m.get("iv_prev_close")
    out.update({"iv": iv, "iv_day": None if iv is None or ivo is None else iv - ivo, "iv_night": None if iv is None or ivp is None else iv - ivp,
                "hedge": None if not m.get("d_short") or m.get("d_long") is None else m["d_long"] / m["d_short"],
                "hedge_near": None if not m.get("d_short") or m.get("d_near") is None else m["d_near"] / m["d_short"]})
    spots = [(c["cycle_ts"], D(c["run"]["spot"])) for c in by_day[d] if c["run"] and c["run"]["spot"] is not None and c["cycle_ts"] <= night["close_ts"]]
    two_h = [s for t, s in spots if t <= night["close_ts"] - timedelta(hours=2)]
    out["move_2h"] = None if not two_h else float(-sign * (spots[-1][1] / two_h[-1] - 1) * 100)
    near_before = 0
    for e in [e for e in days if entry.date() <= e < d]:
        c0 = close_cycle(legs, by_day[e], entry)
        if c0 is not None and float(sign * (D(c0["run"]["spot"]) - short_k) / D(c0["run"]["spot"]) * 100) < NEAR_PCT:
            near_before += 1
    out["near_before"] = near_before
    o = obs.get(d.isoformat()) or {}
    late = o.get("decision_ts") is not None and datetime.fromisoformat(o["decision_ts"]) > night["close_ts"].replace(hour=CLOSE_UNTIL[0], minute=CLOSE_UNTIL[1])
    out["read_late"] = late
    for r in READINGS:
        out[r] = "LEFT OUT" if "left_out" in o else "LATE" if late else (o.get("states") or {}).get(r, "MISSING")
    out["gamma_r"] = None if late else o.get("r")
    # --- later facts: the actions, valued at the next open and at the next session's end
    nd = days[days.index(d) + 1]
    q2 = near_quote(x)
    q0 = H.leg_quotes(legs, next(c for c in by_day[d] if c["cycle_ts"] == night["close_ts"])["run"])
    q2_0 = usable(q2.get(night["close_ts"]))
    nxt = [(c, H.leg_quotes(legs, c["run"])) for c in by_day[nd]]
    nxt = [(c, q) for c, q in nxt if q is not None]
    xd = date.fromisoformat(p["expiry_day"]) if isinstance(p["expiry_day"], str) else p["expiry_day"]
    if nd == xd:
        end = next(((c, q) for c, q in nxt if (c["cycle_ts"].hour, c["cycle_ts"].minute) >= EXPIRY_END), None)
    else:
        end = ([(c, q) for c, q in nxt if (c["cycle_ts"].hour, c["cycle_ts"].minute) <= CLOSE_UNTIL] or [None])[-1]
    out["near_cost"] = None if q2_0 is None else (q2_0[1] + R.SLIP) * lot
    out["roll_cost"] = None if q2_0 is None else (q2_0[1] - S1C.quote(legs, q0, "LONG", "bid") + 2 * R.SLIP) * lot
    for name, cq in (("open", nxt[0] if nxt else None), ("end", end)):
        v = {"HOLD": None, "ROLL": None, "ADD": None} if cq is None else action_values(q0, q2_0, cq[1], usable(q2.get(cq[0]["cycle_ts"])), legs, lot, R.SLIP)
        for a, val in v.items():
            out[f"{a.lower()}_{name}"] = val
    out["before_expiry"] = nd == xd
    return out


def near(n: dict) -> bool:
    return n["dist_short"] < NEAR_PCT


def cell(rows: list) -> str:
    stopped = sum(1 for x in rows if x["outcome"] in STOPPED)
    won = sum(1 for x in rows if x["outcome"] == "HELD, WON")
    return (f"{len(rows):>6} {len({x['pos'] for x in rows}):>9} {len({x['week'] for x in rows}):>5} | {stopped:>7} {won:>4} {len(rows) - stopped - won:>5}"
            f" | {R.r(sum(x['diff'] for x in rows), 12)}")


def reading_table(rows: list) -> None:
    print("      reading                    state          nights positions weeks | stopped  won  lost | now - carried")

    def line(label, state, sel):
        if sel:
            print(f"      {label:<26} {state:<14} {cell(sel)}")
    for r in READINGS:
        for state, _n in sorted(Counter(x[r] for x in rows).items()):
            line(READING_NAMES[r], state, [x for x in rows if x[r] == state])
    for label, key, cuts in (("IV since the open", "iv_day", (("down", lambda v: v < 0), ("up", lambda v: v >= 0))),
                             ("day's move against", "day_move", (("under 0.25 %", lambda v: v < 0.25), ("0.25-0.50 %", lambda v: 0.25 <= v < 0.5), ("0.50 % and over", lambda v: v >= 0.5))),
                             ("last 2 hours against", "move_2h", (("with it", lambda v: v < 0), ("0-0.25 %", lambda v: 0 <= v < 0.25), ("0.25 % and over", lambda v: v >= 0.25))),
                             ("near at earlier closes", "near_before", (("none", lambda v: v == 0), ("one or more", lambda v: v >= 1))),
                             ("bought leg delta / sold", "hedge", (("under 0.33", lambda v: v < 0.33), ("0.33-0.50", lambda v: 0.33 <= v < 0.5), ("0.50 and over", lambda v: v >= 0.5))),
                             ("sessions left", "left", (("1", lambda v: v == 1), ("2 or more", lambda v: v >= 2)))):
        for state, fn in cuts:
            line(label, state, [x for x in rows if x[key] is not None and fn(x[key])])
        miss = [x for x in rows if x[key] is None]
        line(label, "not measured", miss)


def action_table(rows: list) -> None:
    print("      nights                              n  priced | cost: roll    add | at next open: hold     roll      add | at next session's end: hold     roll      add | best at the end: close hold roll add")
    for label, sel in (("night before expiry, then stopped", [x for x in rows if x["before_expiry"] and x["outcome"] in STOPPED]),
                       ("night before expiry, came through", [x for x in rows if x["before_expiry"] and x["outcome"] not in STOPPED]),
                       ("earlier night, then stopped", [x for x in rows if not x["before_expiry"] and x["outcome"] in STOPPED]),
                       ("earlier night, came through", [x for x in rows if not x["before_expiry"] and x["outcome"] not in STOPPED]),
                       ("all", rows)):
        ok = [x for x in sel if all(x[k] is not None for k in ("hold_open", "roll_open", "add_open", "hold_end", "roll_end", "add_end"))]
        if not sel:
            continue
        best = Counter(max((("close", Decimal(0)), ("hold", x["hold_end"]), ("roll", x["roll_end"]), ("add", x["add_end"])), key=lambda kv: kv[1])[0] for x in ok)

        def s(k):
            return R.r(sum(x[k] for x in ok) if ok else None, 8)
        print(f"      {label:<34} {len(sel):>3} {len(ok):>7} | {s('roll_cost'):>10} {s('near_cost')} | {s('hold_open'):>18} {s('roll_open')} {s('add_open')}"
              f" | {s('hold_end'):>27} {s('roll_end')} {s('add_end')} | {best['close']:>22} {best['hold']:>4} {best['roll']:>4} {best['add']:>3}")


def report(symbol: str, store: dict, extra: dict, nights: list) -> dict:
    out = {"ok": True}
    print(f"{VERSION} {symbol}: {len(store['positions'])} positions, {len(nights)} nights.")
    print("DISCOVERY. Used weeks; nights of one position are not independent: positions and expiry weeks are counted beside the nights.")
    print("Readings were formed at 15:15 from rows stored by the close checkpoint. They are states MERIDIAN computed; exposure figures are")
    print("modelled from open interest, not observed trading. Outcomes, the next open and the action values are later facts.")
    print("Rupees, one lot. 'now - carried' is after costs (stage 1). Action values are at executable quotes, charges not included.")

    print("\n1. Checks")
    bad_mark = sum(1 for n in nights if not n["mark_ok"])
    late = sum(1 for n in nights if n["read_late"])
    left_out = sum(1 for n in nights if n["H1"] == "LEFT OUT")
    priced = sum(1 for n in nights if n["roll_end"] is not None)
    print(f"   positions matched to the stored quotes one for one: {'YES' if extra['matched'] else 'NO'}")
    print(f"   nights whose close checkpoint differs between the two files: {bad_mark}")
    print(f"   nights with a reading stored after the close (not used): {late}; on a day with a registered data defect (not used): {left_out}")
    print(f"   nights with the nearer strike priced at the close and afterwards: {priced} of {len(nights)}")
    out["ok"] = extra["matched"] and bad_mark == 0

    for g in R.GROUPS:
        sel = [n for n in nights if (n["method"], n["side"]) == g]
        if not sel:
            continue
        print(f"\n2. {S1C.group_name(g)}: what was read at the close, against what happened")
        for label, rows in ((f"nights with spot within {NEAR_PCT} % of the sold strike, or past it", [n for n in sel if near(n)]), ("all nights", sel)):
            print(f"   --- {label}: {cell(rows).split('|')[0].strip()} (nights, positions, weeks) ---")
            reading_table(rows)
    for g in R.GROUPS:
        sel = [n for n in nights if (n["method"], n["side"]) == g]
        if not sel:
            continue
        print(f"\n3. {S1C.group_name(g)}: the four actions at the close (sums, rupees; CLOSE = 0)")
        for label, rows in ((f"spot within {NEAR_PCT} % of the sold strike, or past it", [n for n in sel if near(n)]), ("all nights", sel)):
            print(f"   --- {label} ---")
            action_table(rows)

    print("\n4. The whole book on its worst nights (0.30-delta puts and calls together; change to the next open, sums)")
    book = {}
    for n in nights:
        if n["method"] == "DELTA-0.30" and all(n[k] is not None for k in ("hold_open", "roll_open", "add_open")):
            b = book.setdefault(n["day"], {"n": 0, "hold": Decimal(0), "roll": Decimal(0), "add": Decimal(0)})
            b["n"] += 1
            for a in ("hold", "roll", "add"):
                b[a] += n[f"{a}_open"]
    print("   night of     positions      hold      roll       add")
    for d, b in sorted(book.items(), key=lambda kv: kv[1]["hold"])[:8]:
        print(f"   {d.isoformat()}  {b['n']:>9} {R.r(b['hold'])} {R.r(b['roll'])} {R.r(b['add'])}")
    return out


FIELDS = S1C.FIELDS + ("iv", "iv_day", "iv_night", "hedge", "hedge_near", "move_2h", "near_before", "gamma_r") + READINGS + (
    "before_expiry", "roll_cost", "near_cost", "hold_open", "roll_open", "add_open", "hold_end", "roll_end", "add_end")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=("read", "eval"))
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    a = ap.parse_args()
    os.makedirs(R.OUT_DIR, exist_ok=True)
    s1 = os.path.join(R.OUT_DIR, f"S1-paths-{a.symbol}.json")
    s2 = os.path.join(R.OUT_DIR, f"S2B2-{a.symbol}.json")
    if a.stage == "read":
        store = build(a.symbol)
        with open(s2, "w", encoding="utf-8") as fh:
            json.dump(R.jsonable(store), fh)
        print(f"{VERSION} {a.symbol}: stored {len(store['extras'])} positions and {len(store['obs'])} session closes in {s2}. No result computed.")
        return 0
    for p in (s1, s2):
        if not os.path.exists(p):
            raise SystemExit(f"STOP: {p} not found.")
    with open(s1, encoding="utf-8") as fh:
        store = json.load(fh)
    with open(s2, encoding="utf-8") as fh:
        extra = json.load(fh)
    pos, xs = store["positions"], extra["extras"]
    extra["matched"] = len(pos) == len(xs) and all(same_position(p, x) for p, x in zip(pos, xs))
    rates = {(i, e): v for i, e, v in store["rates"]}
    nights = []
    if extra["matched"]:
        for n, p in enumerate(pos):
            _, ns = S1C.nights_of(n, p, rates)
            nights.extend(enrich(x, p, xs[n], extra["obs"]) for x in ns if x["status"] == "OK")
    out = report(a.symbol, store, extra, nights)
    led = os.path.join(R.OUT_DIR, f"S2B2-{a.symbol}-nights.csv")
    with open(led, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(FIELDS)
        for x in nights:
            w.writerow([x.get(k) for k in FIELDS])
    print(f"\nwritten {led}")
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
