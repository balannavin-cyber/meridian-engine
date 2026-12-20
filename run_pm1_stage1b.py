#!/usr/bin/env python3
"""PM-1 stage 1, part 2a: the entry-rule readings at every observation, and the entry rules' answer before the premium test.
COVERAGE ONLY. EXPLORATORY.

The frozen definition is docs/research/s110/meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md (frozen and its
read authorised by the operator 2026-12-20 07:43 IST; "lets go" for this part 17:52 IST).

What this part builds, for every distinct moment of stage 0:
  section 4 A   the ENTRY-1 readings, by the ENTRY-1 code itself (run_read1_stage0.observe), pointed at the moment
  section 4 B   net gamma against gross on the V2 figures, and whether its sign agrees with the earlier stored figure
  section 4 D   the frozen entry rules' answer UP TO the premium test: PUT, CALL or NO TRADE with the reason. A PUT or
                CALL here is a candidate: the premium test (which can only turn it into NO TRADE) needs a freshly
                quoted spread and comes in part 2b, with open interest and implied volatility at the wall and skew.
  the expected move at the moment, so that part 1's distances can be put in expected moves.

NO OUTCOME IS READ, PRINTED OR STORED. Moments are identified by index, week and time only.

The rule for time, v1.2 (the frozen text's own rule; register addendum 75): option quotes are stored within a minute of
their stamp, so the position's value at checkpoint T is known at once, but the gamma figures of the same run are
stored about five minutes later. The reading is therefore the newest one whose every input was stored by T + 5 min:
the ENTRY-1 code is pointed at T, then T - 5, T - 10 and T - 15 minutes, and the first that qualifies is taken, with
its age. None qualifies: LATE if a reading existed, else MISSING.

  python3 -u run_pm1_stage1b.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_entry_apply as AP  # noqa: E402
import run_entry_sheet as ES  # noqa: E402
import run_pm1_stage1a as A1  # noqa: E402

VERSION = "PM1-STAGE1B-v1.2 (definition v0.5; part 2a; the frozen clock, with step back)"
DEFINITION_SHA256 = A1.DEFINITION_SHA256
FIVE = A1.FIVE
BREADTH_MAX_AGE = timedelta(minutes=30)
ANSWER_KINDS = ("P25", "P50", "P75", "EOS", "GB", "Z")           # none on the expiry day; GB and Z are reported apart
FAMILY = ("price_family", "positioning_family", "participation_family")


# ------------------------------------------------------------------ one reading
def breadth_at(rows: list, T: datetime):
    """The latest breadth row of the day from 09:20 that is at or before T + 5 min and no older than 30 minutes; else None."""
    ok = [r for r in rows if r["ts"].date() == T.date() and r["ts"].time() >= ES.BREADTH_FROM and r["ts"] <= T + FIVE]
    if not ok:
        return None
    r = max(ok, key=lambda r: r["ts"])
    return r if T - r["ts"] <= BREADTH_MAX_AGE else None


def read_at(data, d: date, prev, grid: time, expiry: str, chain: bool, breadth: list, bad: dict) -> dict:
    """The record run_entry_sheet.build makes for an entry, made for any checkpoint. Same code path: RD.observe."""
    import run_read1_stage0 as RD
    import run_x1_put_wall as X1
    if d in bad:
        return {"left_out": bad[d]}
    o = RD.observe(data, d, prev, grid, expiry, chain)
    past = [x for x in sorted(data.spot) if x < d and x.isoformat() not in data.closed and len(data.spot[x]) > 1]
    spot = o.get("spot")
    rec = {k: o.get(k) for k in ("states", "decision_ts", "run_ts", "em", "spot", "run_id")}
    rec["gamma_r"], rec["realised_vol_5d"] = o.get("r"), o.get("rv")
    rec["expected_move_pct"] = o["em"] / spot * 100 if o.get("em") and spot else None
    rec.update(ES.price_facts(spot, [data.spot[x] for x in past]) if spot else {})
    vr = data.vix_run.get(o.get("run_id"))
    rec["vix"] = vr[0] if vr else None
    rec["vix_prev_close"] = data.vix_close.get(past[-1]) if past else None
    rec["vix_chg_pct"] = (rec["vix"] / rec["vix_prev_close"] - 1) * 100 if rec["vix"] and rec["vix_prev_close"] else None
    today = [x for t, x in data.spot.get(d, []) if o.get("run_ts") and t <= datetime.fromisoformat(o["run_ts"])]
    rec["since_open_pct"] = (spot / today[0] - 1) * 100 if spot and today else None
    done = sorted(x for x in data.fut if x < d)
    rec.update({"fut_state": "MISSING" if not data.fut else "UNKNOWN", "fut_contract": None, "fut_reading_day": None})
    if len(done) >= 2:
        t1, t0 = done[-1], done[-2]
        es = sorted(x for x in data.fut[t1] if date.fromisoformat(x) >= t1)
        if es and es[0] in data.fut[t0]:
            a, b = data.fut[t1][es[0]], data.fut[t0][es[0]]
            rec.update(ES.futures_quadrant(a["px"], b["px"], a["oi"], b["oi"]))
            rec.update({"fut_contract": es[0], "fut_reading_day": t1.isoformat()})
    br = breadth_at(breadth, X1.ist(d, grid)) if breadth is not None else None
    rec["breadth"] = {"regime": "UNREADABLE"} if breadth is None else {
        "ts": br["ts"].isoformat() if br else None, "score": br["score"] if br else None, "regime": br["regime"] if br else "MISSING"}
    v = data.v2.get(o.get("run_id"))
    rec["v2_net_sign"] = None if not v or v["net"] is None else ("POS" if float(v["net"]) > 0 else "NEG")
    return rec


def sheet_row(symbol: str, week: str, left: int, T: datetime, rec: dict) -> dict:
    """The ENTRY-1 sheet row for a moment. 'Stored by the entry time' becomes 'stored by T + 5 min'. No spread is quoted here."""
    return ES.row_of(symbol, {"week": week, "left": left, "entry_ts": (T + FIVE).isoformat()}, {f"{week}|{left}": rec}, [])


def lean_stage(row: dict) -> dict:
    """run_entry_apply.classify up to, and not including, the premium test. A PUT or CALL is a candidate."""
    votes = [AP.price_family(row), AP.positioning_family(row), AP.participation_family(row)]
    out = dict(zip(FAMILY, votes), lean=AP.lean_of(votes), standing="")
    vs_close, since_open = AP.num(row.get("gap_pct")), AP.num(row.get("since_open_pct"))

    def done(answer, reason):
        return dict(out, answer=answer, reason=reason)
    if row.get("H1") == "LEFT OUT" or not row.get("read_ts") or vs_close is None or since_open is None or row.get("H10") not in ("ABOVE", "BELOW"):
        return done("NO TRADE", "cannot read")
    if row["H10"] == "BELOW":
        return done("NO TRADE", "not paid")
    if out["lean"] == "CONTESTED":
        return done("NO TRADE", "contested")
    if out["lean"] == "NO_LEAN":
        return done("NO TRADE", "no lean")
    out["standing"] = AP.standing(out["lean"], vs_close, since_open)
    if out["standing"] == "OVERTURNED":
        return done("NO TRADE", "contested")
    return done("CALL" if out["lean"] == "DOWN" else "PUT", "premium not yet tested")


def status_of(rec: dict, T: datetime, g: datetime = None) -> str:
    """rec: the reading formed at grid g (T itself, or a step back). OK only if all of it was stored by T + 5 min."""
    g = g or T
    if "left_out" in rec:
        return "LEFT OUT"
    if rec.get("decision_ts") is None or not rec.get("run_ts") or datetime.fromisoformat(rec["run_ts"]) >= g + FIVE:
        return "MISSING"                                          # no run in that five-minute window
    return "LATE" if datetime.fromisoformat(rec["decision_ts"]) > T + FIVE else "OK"


def newest_known(T: datetime, form) -> tuple:
    """(rec, status, age in minutes). form(g) makes the reading at grid g. The first of T, T-5, T-10, T-15 that is OK."""
    seen = set()
    for back in range(A1.STEPS_BACK + 1):
        g = T - back * FIVE
        if g.time() < time(9, 15):
            break
        rec = form(g)
        st = status_of(rec, T, g)
        if st in ("OK", "LEFT OUT"):
            return rec, st, back * 5
        seen.add(st)
    return {}, ("LATE" if "LATE" in seen else "MISSING"), None


# ------------------------------------------------------------------ build
def build(symbol: str, store: dict, part1: dict, read=None) -> dict:
    import replay_situations as RS
    import run_read1_stage0 as RD
    import run_x1_put_wall as X1
    read = read or RS.psql_json
    lo, hi = A1.FROM, date.fromisoformat(X1.WINDOW_END[symbol])
    for d in (lo, hi - timedelta(days=1)):
        RS.refuse_reserved(symbol, d)
    rates = {(i, e): v for i, e, v in store["rates"]}
    moms = A1.moments_of(symbol, store["positions"], rates)
    distinct = sorted({(m["week"], m["ts"]) for m in moms}, key=lambda k: (k[1], k[0]))
    for _, T in distinct:
        RS.refuse_reserved(symbol, T.date())
        assert lo <= T.date() < hi
    data = RD.Data(symbol, lo, hi, read, "official")
    bad = data.bad_days()
    sessions = sorted(d for d in {k[0] for k in data.runs} if d.isoformat() not in data.closed)
    try:
        breadth = [{"ts": RS.ts(r["ts"]).astimezone(RS.IST), "score": r["score"], "regime": r["regime"]} for r in read(
            "select ts, breadth_score as score, breadth_regime as regime from public.market_breadth_intraday "
            f"where {RD.rng('ts', lo, hi)} and universe_id = (select universe_id from public.active_breadth_universe limit 1)")]
    except BaseException:                                          # a refusal must be visible, never a silent blank
        breadth = None
    by_day = {}
    for week, T in distinct:
        by_day.setdefault((T.date(), week), []).append(T)
    for a, b in RD.chunks(lo, hi, 7):
        ids = [r["run_id"] for (d, week), Ts in by_day.items() if a <= d < b for T in Ts for k in range(A1.STEPS_BACK + 1)
               for r in [RD.pick_run(data.runs.get((d, week), []), T - k * FIVE)] if r]
        if ids:
            data.load_v2(ids, a, b)
    left_of = {}
    for m in moms:
        left_of.setdefault((m["week"], m["ts"]), set()).add(m["left"])
    out = {}
    for (d, week), Ts in sorted(by_day.items()):
        earlier = [x for x in sessions if x < d]
        prev = earlier[-1] if earlier else None
        chain = d >= RD.CHAIN_FROM
        pr = data.runs.get((prev, week), []) if prev and prev >= RD.CHAIN_FROM else []
        span = (prev if pr else d, d + timedelta(days=1))

        def runs_at(g):
            return [RD.pick_run(data.runs.get((d, week), []), g)] + ([RD.pick_run(pr, X1.ist(prev, g.time()))] if pr else [])
        if chain and d not in bad:                                 # the checkpoint and one step back up front; further steps only if needed
            need = [r for T in Ts for k in (0, 1) for r in runs_at(T - k * FIVE)] + ([RD.last_run(pr, prev)] if pr else [])
            data.load_chain(week, need, *span)
        for T in Ts:
            def form(g):
                if chain and d not in bad:
                    data.load_chain(week, runs_at(g), *span)
                return read_at(data, d, prev, g.time(), week, chain, breadth, bad)
            rec, st, age = newest_known(T, form)
            row = sheet_row(symbol, week, min(left_of[(week, T)]), T, rec)
            ans = lean_stage(row) if d.isoformat() != week else None
            out[(week, T)] = {"week": week, "ts": T, "status": st, "age_min": age, "expiry_day": d.isoformat() == week,
                              "states": {k: row[k] for k in ES.READINGS}, "fut_state": row["fut_state"], "breadth_regime": row["breadth_regime"],
                              "v2_net_sign": rec.get("v2_net_sign"), "gamma_r": row.get("gamma_r"),
                              "expected_move_pct": row.get("expected_move_pct"), "expected_move_pts": rec.get("em"),
                              "since_open_pct": row.get("since_open_pct"), "gap_pct": row.get("gap_pct"), "vix_chg_pct": row.get("vix_chg_pct"),
                              "known_by": rec.get("decision_ts"), "run_ts": rec.get("run_ts"), "answer": ans}
        data.chain = {}
    v1 = {(r["moment"]["week"], r["moment"]["ts"]): r["board"].get("net_v1_sign") for r in part1["rows"]}
    for (week, T), x in out.items():
        x["v1_net_sign"] = v1.get((week, T.isoformat()))
    return {"symbol": symbol, "moments": out, "kinds": {(m["week"], m["ts"], m["kind"]) for m in moms}, "observations": len(moms),
            "hi": hi, "breadth_ok": breadth is not None, "sessions": len(sessions), "left_out": {str(k): v for k, v in bad.items()}}


# ------------------------------------------------------------------ report (coverage only)
def mix(vals) -> str:
    return A1.mix(list(vals))


def report(res: dict) -> list:
    L, M, sym = [], res["moments"], res["symbol"]
    L.append(f"\n===== {sym} =====")
    L.append(f"observations {res['observations']}; distinct moments {len(M)}; sessions {res['sessions']}; breadth read: {'yes' if res['breadth_ok'] else 'NO'}")
    L.append(f"left out as defect days: {len(res['left_out'])}")
    L.append(f"status: {mix(x['status'] for x in M.values())}")
    ok = [x for x in M.values() if x["status"] == "OK"]
    L.append(f"age of the reading in minutes: {mix(x['age_min'] for x in ok)}")
    for name in ES.READINGS:
        L.append(f"  {ES.READING_NAMES.get(name, name):<28} {mix(x['states'][name] for x in M.values())}")
    L.append(f"  {'futures, four cases':<28} {mix(x['fut_state'] for x in M.values())}")
    L.append(f"  {'breadth regime':<28} {mix(x['breadth_regime'] for x in M.values())}")
    both = [x for x in ok if x["v2_net_sign"] and x["v1_net_sign"]]
    L.append(f"net gamma sign, V2: {mix(x['v2_net_sign'] for x in ok)}")
    L.append(f"V2 against the earlier stored figure, where both exist ({len(both)}): agree {sum(x['v2_net_sign'] == x['v1_net_sign'] for x in both)}, "
             f"disagree {sum(x['v2_net_sign'] != x['v1_net_sign'] for x in both)}")
    L.append(f"expected move % of the index: {A1.spread(x['expected_move_pct'] for x in ok)}")
    for kind in A1.KINDS:
        ks = [M[(w, t)] for (w, t, k) in res["kinds"] if k == kind]
        if not ks:
            continue
        L.append(f"\n--- {sym} | {kind} | {len(ks)} observations ---")
        L.append(f"status: {mix(x['status'] for x in ks)}")
        if kind in ANSWER_KINDS:
            a = [x["answer"] for x in ks if x["answer"] is not None]
            L.append(f"entry rules before the premium test ({len(a)} off the expiry day): "
                     + mix((v["answer"] if v["answer"] != "NO TRADE" else "NO TRADE: " + v["reason"]) for v in a))
            L.append(f"  lean: {mix(v['lean'] for v in a)}")
            L.append("  families (price / positioning / participation): " + " | ".join(mix(v[f] for v in a) for f in FAMILY))
        else:
            L.append("entry rules: not applied on the expiry day")
    return L


def evidence(res: dict) -> str:
    rows = [dict(v, ts=v["ts"].isoformat()) for _, v in sorted(res["moments"].items(), key=lambda kv: (kv[0][1], kv[0][0]))]
    return json.dumps({"version": VERSION, "symbol": res["symbol"], "moments": rows}, indent=1, sort_keys=True, default=str)


def parity(symbol: str, rows: list) -> tuple:
    """lean_stage against run_entry_apply.classify on the stored sheet rows: equal except where the premium test decided."""
    cls = AP.classify(rows)
    by = {(c["week"], str(c["sessions_left"])): c for c in cls}
    bad = n = 0
    for r in rows:
        c, a = by[(r["week"], str(r["sessions_left"]))], lean_stage(r)
        n += 1
        if c["decision"] in ("PUT", "CALL") or c["reason"] in ("premium thin",) or (c["decision"] == "FLAT" and c["premium_test"] == "NO_QUOTE"):
            bad += a["answer"] != (c["premium_side"] or c["decision"])
        else:
            bad += not (a["answer"] == "NO TRADE" and a["reason"] == c["reason"])
    return n, bad


def checks(res: dict, expect_moments: int, par: tuple) -> list:
    M = res["moments"]
    return [("every distinct moment has a reading row", len(M) == expect_moments and expect_moments > 0),
            ("no moment on or after the window end", all(t.date() < res["hi"] for _, t in M)),
            ("every reading was stored by the checkpoint's end and is at most three runs old", all(
                x["status"] != "OK" or (x["age_min"] in (0, 5, 10, 15) and datetime.fromisoformat(x["known_by"]) <= x["ts"] + FIVE
                                        and 0 <= (datetime.fromisoformat(x["run_ts"]) - (x["ts"] - timedelta(minutes=x["age_min"]))).total_seconds() < 300)
                for x in M.values())),
            ("a reading that is not OK carries no state", all(
                x["status"] == "OK" or all(v in ES.NO_STATE for v in x["states"].values()) for x in M.values())),
            ("no answer on the expiry day", all(x["answer"] is None for x in M.values() if x["expiry_day"])),
            (f"the answer rule agrees with the frozen entry rules on the stored sheet ({par[0]} entries)", par[0] > 0 and par[1] == 0)]


def main() -> int:
    import csv
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}; coverage only, no outcome joined")
    if got != DEFINITION_SHA256:
        return 1
    ok = True
    for sym in ("NIFTY", "SENSEX"):
        s1 = os.path.join(ENGINE, "runtime", "s1")
        raw = open(os.path.join(s1, f"PM1-S1A-{sym}.json"), "rb").read()
        p1 = json.loads(raw)
        if p1.get("version") != A1.VERSION:
            print(f"STOP: runtime/s1/PM1-S1A-{sym}.json was written by {p1.get('version')}, not {A1.VERSION}; run part 1 first")
            return 1
        print(f"part 1 file for {sym}: sha256 {hashlib.sha256(raw).hexdigest()}")
        with open(os.path.join(s1, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            store = json.load(fh)
        with open(os.path.join(s1, f"ENTRY-SHEET-v2-{sym}.csv"), newline="", encoding="utf-8") as fh:
            sheet = list(csv.DictReader(fh))
        res = build(sym, store, p1)
        print("\n".join(report(res)))
        rates = {(i, e): v for i, e, v in store["rates"]}
        n = len({(m["week"], m["ts"]) for m in A1.moments_of(sym, store["positions"], rates)})
        for name, good in checks(res, n, parity(sym, sheet)):
            ok &= good
            print(f"check: {name}: {'YES' if good else 'NO'}")
        body = evidence(res)
        with open(os.path.join(s1, f"PM1-S1B-{sym}.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
        print(f"written runtime/s1/PM1-S1B-{sym}.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}")
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
