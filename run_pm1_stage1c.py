#!/usr/bin/env python3
"""PM-1 stage 1, part 2b: the fresh spread and the premium test, the walls' open interest and volatility, skew, and
gamma concentration, at every observation. COVERAGE ONLY. EXPLORATORY.

The frozen definition is docs/research/s110/meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md (frozen and its
read authorised by the operator 2026-12-20 07:43 IST; "Go ahead" for this part 19:57 IST).

What this part builds:
  section 4 D   a freshly quoted 0.30-delta put spread and call spread at each moment (the baseline's own picking
                code), the premium test of the frozen entry rules against the baseline's earlier entries with the same
                number of sessions left, and so the rules' final answer: PUT, CALL or NO TRADE with its reason.
                Per observation: that answer against the open position (SAME SIDE, OTHER SIDE, NO TRADE).
  section 4 B   open interest and implied volatility at the put wall and at the call wall; the top strike's share of
                gross gamma (V2); the front expiry's share of gross gamma over front plus next.
  section 4 C   skew on the threatened side (the sold strike's implied volatility less the at-the-money one, both by
                the engine's own solve), now and against the entry, the session's first run and 30 minutes earlier;
                open interest and implied volatility at the position-side wall strike against the entry.

NO OUTCOME IS READ, PRINTED OR STORED.

The rule for time (register addendum 75): option quotes are stored within a minute of their stamp. The quote run of a
moment is the first run stamped in [T, T + 5 min), if all its rows were stored by T + 5 min; otherwise the run of
T - 5, T - 10 or T - 15 min on the same test; otherwise LATE or MISSING. A reference run (entry, session's first,
30 minutes earlier) counts only if it too was stored by T + 5 min. The gamma figures (concentration, expiry share)
are those of the run part 2a found known at the moment. "Entry" is the position's entry run, as in part 1.

  python3 -u run_pm1_stage1c.py
"""
from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import date, datetime, time, timedelta

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import run_entry_apply as AP  # noqa: E402
import run_pm1_stage0 as PM  # noqa: E402
import run_pm1_stage1a as A1  # noqa: E402
import run_pm1_stage1b as B1  # noqa: E402
from merdian_compute.situations import campaign as C  # noqa: E402
from merdian_compute.situations import carry as K  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations.premium import D, usable_quote  # noqa: E402

VERSION = "PM1-STAGE1C-v1.1 (definition v0.5; part 2b; credit at the sheet's four decimals)"
DEFINITION_SHA256 = A1.DEFINITION_SHA256
FIVE = A1.FIVE
FIRST = "FIRST"                                                  # the session's first run from 09:15
TYP = {"PUT": "PE", "CALL": "CE"}
VIEWS = ("entry", "session", "m30")


def as_sheet(x):
    """A credit as the entry sheet stores it: four decimals (run_entry_sheet writes floats as %.4f). The frozen premium
    test works on the sheet's numbers, so a fresh credit is put on the same footing before it is compared with them."""
    return None if x is None else float(f"{x:.4f}")


# ------------------------------------------------------------------ one run
def quote(rows: dict, typ: str, pick) -> dict:
    """Credit over width of one spread from one run: the short's bid less the long's ask, as the baseline's entry."""
    if pick is None:
        return {"status": "NO_PICK"}
    s, lg = rows.get((pick["short"], typ)), rows.get((pick["long"], typ))
    if s is None or lg is None or not usable_quote(s.get("bid"), s.get("ask"))[0] or not usable_quote(lg.get("bid"), lg.get("ask"))[0]:
        return {"status": "NO_QUOTE", "short": float(pick["short"]), "long": float(pick["long"])}
    credit, width = D(s["bid"]) - D(lg["ask"]), abs(pick["short"] - pick["long"])
    return {"status": "OK", "short": float(pick["short"]), "long": float(pick["long"]), "credit_pct_width": float(credit / width * 100)}


def fresh_spreads(rows: dict, spot, F, T) -> dict:
    """{'put': ..., 'call': ...}: the 0.30-delta spreads the baseline would open on this run (run_pa1_premium, run_s1)."""
    import run_x1_put_wall as X1
    puts = sorted(k for k, typ in rows if typ == "PE")
    k = L.select_by_delta(L.put_deltas(rows, F, T, spot), K.TARGET_DELTA) if F is not None else None
    pp = H.pick_put_spread(puts, spot, k, X1.WIDTH, strict=False) if k is not None else None
    return {"put": quote(rows, "PE", pp), "call": quote(rows, "CE", C.pick_call_spread(rows, spot, F, T, K.TARGET_DELTA, K.WIDTH))}


def run_facts(run: dict, stop, strikes, fresh: bool) -> dict:
    """What is kept of one chain run: times, the two fresh spreads, the at-the-money volatility, and volatility and
    open interest at the strikes asked for. strikes: {(strike as float, 'PE' or 'CE')}."""
    rows = run["rows"]
    fwd = L.forward(rows, run["spot"])
    F, T = (fwd["forward"] if fwd else None), L.years_to(run["run_ts"], stop)
    out = {"run_ts": run["run_ts"], "stored": run["stored"], "atm_iv": K.atm_vol(run, F, T), "at": {}}
    if fresh:
        out["fresh"] = fresh_spreads(rows, run["spot"], F, T)
    for k, typ in sorted(strikes):
        row = rows.get((D(str(k)), typ))
        v = (L.own_delta if typ == "PE" else L.own_call_delta)(row, F, D(str(k)), T) if row else None
        oi = row.get("oi") if row else None
        out["at"][f"{k}|{typ}"] = {"iv": v["iv"] if v else None, "oi": float(oi) if oi is not None else None}
    return out


def load_runs(read, symbol: str, week: str, day: date, runs: list) -> dict:
    """{run_id: run} with every strike's bid, ask and open interest, and the latest storing time of its rows."""
    import replay_situations as RS
    import run_read1_stage0 as RD
    runs = [r for r in runs if r is not None]
    if not runs:
        return {}
    ids = ", ".join(sorted({f"'{r['run_id']}'" for r in runs}))
    got = {r["run_id"]: {"run_id": r["run_id"], "run_ts": r["ts"], "expiry": week, "spot": D(r["spot"]), "rows": {}, "stored": None} for r in runs}
    for q in read("select run_id::text as run_id, strike, option_type, bid, ask, oi, created_at from public.option_chain_snapshots "
                  f"where symbol = '{symbol}' and expiry_date = '{week}' and {RD.rng('ts', day, day + timedelta(days=1))} and run_id in ({ids})"):
        g = got[q["run_id"]]
        g["rows"][(D(q["strike"]), "PE" if q["option_type"] == "PE" else "CE")] = {"bid": q["bid"], "ask": q["ask"], "oi": q["oi"]}
        t = RS.ts(q["created_at"])
        g["stored"] = t if g["stored"] is None or t > g["stored"] else g["stored"]
    return {k: v for k, v in got.items() if v["rows"]}


def run_at(day_runs: list, g):
    """The run of a five-minute point (the earliest stamped in it), or the session's first run from 09:15."""
    if g == FIRST:
        ok = [r for r in day_runs if r["ts"].time() >= time(9, 15)]
    else:
        ok = [r for r in day_runs if g <= r["ts"] < g + FIVE]
    return min(ok, key=lambda r: r["ts"]) if ok else None


def quote_run(T: datetime, get) -> tuple:
    """(facts, status, age). get(g) -> facts of the run of point g, or None. The newest of T .. T - 15 min stored by T + 5 min."""
    late = False
    for back in range(A1.STEPS_BACK + 1):
        g = T - back * FIVE
        if g.time() < time(9, 15):
            break
        f = get(g)
        if f is None or f["stored"] is None:
            continue
        if f["stored"] <= T + FIVE:
            return f, "OK", back * 5
        late = True
    return None, ("LATE" if late else "MISSING"), None


# ------------------------------------------------------------------ the entry rules' final answer
def final_answer(candidate, left: int, T: datetime, fresh, sheet: list) -> dict:
    """run_entry_apply.classify from the premium test on. candidate: part 2a's answer at the moment, or None."""
    if candidate is None:
        return None
    if candidate["answer"] == "NO TRADE":
        return {"answer": "NO TRADE", "reason": candidate["reason"], "premium_test": "", "earlier": None}
    side = candidate["answer"].lower()
    q = (fresh or {}).get(side) or {}
    row = {"sessions_left": str(left), f"{side}_credit_pct_width": as_sheet(q.get("credit_pct_width"))}
    earlier = [x for x in sheet if datetime.fromisoformat(x["entry_ts"]) < T]
    test, n = AP.premium_test(row, side, earlier)
    if test == "NO_QUOTE":
        return {"answer": "NO TRADE", "reason": "cannot read", "premium_test": test, "earlier": n}
    if test == "THIN":
        return {"answer": "NO TRADE", "reason": "premium thin", "premium_test": test, "earlier": n}
    return {"answer": candidate["answer"], "reason": "", "premium_test": test, "earlier": n}


def against_position(ans, side: str) -> str:
    if ans is None:
        return "NOT APPLIED"
    return "NO TRADE" if ans["answer"] == "NO TRADE" else ("SAME SIDE" if ans["answer"] == side else "OTHER SIDE")


def skew_of(f, sold_key: str):
    """The sold strike's implied volatility less the at-the-money one, in volatility points; None if either is missing."""
    iv = f["at"].get(sold_key, {}).get("iv") if f else None
    return None if f is None or iv is None or f["atm_iv"] is None else (iv - f["atm_iv"]) * 100


def change(now, then) -> str:
    if now is None or then is None:
        return None
    return "UP" if now > then else "DOWN" if now < then else "SAME"


# ------------------------------------------------------------------ build
def build(symbol: str, store: dict, part1: dict, part2a: dict, sheet: list, read=None) -> dict:
    import replay_situations as RS
    import run_read1_stage0 as RD
    import run_x1_put_wall as X1
    read = read or RS.psql_json
    lo, hi = A1.FROM, date.fromisoformat(X1.WINDOW_END[symbol])
    for d in (lo, hi - timedelta(days=1)):
        RS.refuse_reserved(symbol, d)
    rates = {(i, e): v for i, e, v in store["rates"]}
    moms = A1.moments_of(symbol, store["positions"], rates)
    for m in moms:
        RS.refuse_reserved(symbol, m["ts"].date())
        assert lo <= m["ts"].date() < hi
    data = RD.Data(symbol, lo, hi, read, "official")
    bad = data.bad_days()
    sessions = sorted(d for d in {k[0] for k in data.runs} if d.isoformat() not in data.closed)
    board = {(r["moment"]["pos"], r["moment"]["kind"], r["moment"]["ts"]): r["board"] for r in part1["rows"]}
    m2a = {(x["week"], x["ts"]): x for x in part2a["moments"]}

    def walls(m):
        b = board.get((m["pos"], m["kind"], m["ts"].isoformat())) or {}
        return (b.get("pw"), b.get("cw")) if b.get("status") == "OK" else (None, None)
    # ---- the plan: which runs, and which strikes of each
    need = {}

    def want(day, week, g, strikes, fresh=False, primary=True):
        n = need.setdefault((day, week), {}).setdefault(g, {"strikes": set(), "fresh": False, "primary": False})
        n["strikes"] |= {s for s in strikes if s[0] is not None}
        n["fresh"] |= fresh
        n["primary"] |= primary
    for m in moms:
        T, typ, sold = m["ts"], TYP[m["side"]], (m["short"], TYP[m["side"]])
        pw, cw = walls(m)
        side_wall = (pw if m["side"] == "PUT" else cw, typ)
        for back in range(A1.STEPS_BACK + 1):                       # the checkpoint and its step-backs carry the same asks
            want(T.date(), m["week"], T - back * FIVE, [sold, (pw, "PE"), (cw, "CE")], fresh=True, primary=back == 0)
        want(T.date(), m["week"], T - timedelta(minutes=30), [sold])
        want(T.date(), m["week"], FIRST, [sold])
        E = PM.key5(m["entry_ts"])
        want(E.date(), m["week"], E, [sold, side_wall], fresh=True)
    # ---- the read: one day and expiry at a time; only the facts are kept
    facts = {}
    for (day, week), grids in sorted(need.items()):
        if day in bad:
            continue
        day_runs = data.runs.get((day, week), [])
        stop = data.stop(week)
        loaded = load_runs(read, symbol, week, day, [run_at(day_runs, g) for g in grids if grids[g]["primary"]])   # step-backs only if needed

        def get(g, grids=grids, day_runs=day_runs, loaded=loaded, stop=stop, day=day, week=week):
            if (day, week, g) not in facts:
                r = run_at(day_runs, g)
                if r is not None and r["run_id"] not in loaded:
                    loaded.update(load_runs(read, symbol, week, day, [r]))
                run = loaded.get(r["run_id"]) if r else None
                facts[(day, week, g)] = run_facts(run, stop, grids[g]["strikes"], grids[g]["fresh"]) if run else None
            return facts[(day, week, g)]
        for m in moms:
            if m["week"] != week:
                continue
            T, E = m["ts"], PM.key5(m["entry_ts"])
            if T.date() == day:
                key = ("now", week, T)
                if key not in facts:
                    facts[key] = quote_run(T, get)
                if facts[key][0] is not None:                       # references are solved only where the moment is readable
                    get(T - timedelta(minutes=30))
                    get(FIRST)
            if E.date() == day:
                get(E)
    # ---- gamma concentration and the expiry share (V2), on the run part 2a found known
    v2 = {}
    for a, b in RD.chunks(lo, hi, 31):
        for r in read("select ts, expiry_date::text as expiry, gross_band_cr as gross, gross_top_share as top_share from public.gex_run_v2 "
                      f"where symbol = '{symbol}' and {RD.rng('ts', a, b)}"):
            v2.setdefault((PM.key5(RS.ts(r["ts"])), r["expiry"]), r)

    def gamma_of(week, x):
        if not x or x.get("status") != "OK" or not x.get("run_ts"):
            return {"conc_top1_v2": None, "front_share": None}
        g = PM.key5(datetime.fromisoformat(x["run_ts"]))
        front = v2.get((g, week))
        nxt = sorted(e for (t, e) in v2 if t == g and e > week)
        n = v2.get((g, nxt[0])) if nxt else None
        fs = None
        if front and n and front["gross"] is not None and n["gross"] is not None and float(front["gross"]) + float(n["gross"]) > 0:
            fs = float(front["gross"]) / (float(front["gross"]) + float(n["gross"]))
        return {"conc_top1_v2": float(front["top_share"]) if front and front["top_share"] is not None else None, "front_share": fs}
    # ---- assemble
    def left_on(day, week):
        return sum(1 for s in sessions if day < s <= date.fromisoformat(week))
    rows, moments = [], {}
    for m in moms:
        T, week, typ = m["ts"], m["week"], TYP[m["side"]]
        day, E = T.date(), PM.key5(m["entry_ts"])
        x = m2a.get((week, T.isoformat()))
        if (week, T) not in moments:
            if day in bad:
                now, st, age = None, "LEFT OUT", None
            else:
                now, st, age = facts[("now", week, T)]
            pw, cw = walls(m)
            ans = final_answer(x["answer"] if x else None, left_on(day, week), T, now.get("fresh") if now else None, sheet)
            mo = {"week": week, "ts": T, "status": st, "age_min": age, "run_ts": now["run_ts"] if now else None, "stored": now["stored"] if now else None,
                  "sessions_left": left_on(day, week), "fresh": now.get("fresh") if now else None, "answer": ans,
                  "put_wall": (now["at"].get(f"{pw}|PE") if now and pw is not None else None), "call_wall": (now["at"].get(f"{cw}|CE") if now and cw is not None else None),
                  "atm_iv": now["atm_iv"] if now else None}
            mo.update(gamma_of(week, x))
            moments[(week, T)] = mo
        mo = moments[(week, T)]
        now = None if mo["status"] != "OK" else facts[("now", week, T)][0]
        sold_key = f"{m['short']}|{typ}"

        def skew(f):
            return skew_of(f, sold_key)
        ref = {"entry": facts.get((E.date(), week, E)), "session": facts.get((day, week, FIRST)), "m30": facts.get((day, week, T - timedelta(minutes=30)))}
        ref = {k: (f if f is not None and f["stored"] is not None and f["stored"] <= T + FIVE and f["run_ts"] <= T + FIVE else None) for k, f in ref.items()}
        row = {"moment": {"pos": m["pos"], "kind": m["kind"], "ts": T, "week": week, "side": m["side"]}, "status": mo["status"],
               "skew_now": skew(now), "rules_vs_position": against_position(mo["answer"], m["side"])}
        for v in VIEWS:
            s0 = skew(ref[v]) if now else None
            row[f"skew_chg_{v}"] = None if row["skew_now"] is None or s0 is None else row["skew_now"] - s0
        pw, cw = walls(m)
        w = pw if m["side"] == "PUT" else cw
        a = now["at"].get(f"{w}|{typ}") if now and w is not None else None
        e = ref["entry"]["at"].get(f"{w}|{typ}") if now and ref["entry"] and w is not None else None
        row["wall_oi_since_entry"] = change(a["oi"], e["oi"]) if a and e else None
        row["wall_iv_since_entry"] = change(a["iv"], e["iv"]) if a and e else None
        rows.append(row)
    # ---- parity material: the baseline's own entries, re-picked by this code on the entry run
    par = {"n": 0, "strike_diff": 0, "credit_n": 0, "credit_diff": 0, "left_n": 0, "left_diff": 0}
    by_sheet = {(s["week"], str(s["sessions_left"])): s for s in sheet}
    seen = set()
    for m in moms:
        E, side = PM.key5(m["entry_ts"]), m["side"].lower()
        if (m["pos"]) in seen or E.date() in bad:
            continue
        seen.add(m["pos"])
        f = facts.get((E.date(), m["week"], E))
        par["left_n"] += 1
        par["left_diff"] += left_on(E.date(), m["week"]) != m["left"]
        if f is None:
            continue
        q = f["fresh"][side]
        par["n"] += 1
        par["strike_diff"] += not (q.get("short") == m["short"] and q.get("long") == m["long"])
        want_pct = AP.num((by_sheet.get((m["week"], str(m["left"]))) or {}).get(f"{side}_credit_pct_width"))
        if want_pct is not None:
            par["credit_n"] += 1
            par["credit_diff"] += not (as_sheet(q.get("credit_pct_width")) == want_pct)      # equal at the sheet's own precision, no tolerance
    return {"symbol": symbol, "rows": rows, "moments": moments, "observations": len(moms), "hi": hi, "parity": par,
            "kinds": {(m["week"], m["ts"], m["kind"]) for m in moms}, "candidates": {k: (v.get("answer") or {}).get("answer") for k, v in m2a.items()}}


# ------------------------------------------------------------------ report (coverage only)
def mix(vals) -> str:
    return A1.mix(list(vals))


def report(res: dict) -> list:
    Lr, M, rows, sym = [], res["moments"], res["rows"], res["symbol"]
    Lr.append(f"\n===== {sym} =====")
    Lr.append(f"observations {len(rows)}; distinct moments {len(M)}")
    Lr.append(f"quote run status: {mix(x['status'] for x in M.values())}")
    ok = [x for x in M.values() if x["status"] == "OK"]
    Lr.append(f"age of the quote run in minutes: {mix(x['age_min'] for x in ok)}")
    for side in ("put", "call"):
        Lr.append(f"fresh {side} spread: {mix(x['fresh'][side]['status'] for x in ok)}; credit % of width: "
                  + A1.spread(x["fresh"][side].get("credit_pct_width") for x in ok))
    Lr.append(f"at-the-money volatility solved: {sum(x['atm_iv'] is not None for x in ok)} of {len(ok)}")
    for name, key in (("put wall", "put_wall"), ("call wall", "call_wall")):
        have = [x[key] for x in ok if x[key] is not None]
        Lr.append(f"{name}: moments with a wall strike {len(have)}; open interest read {sum(v['oi'] is not None for v in have)}; "
                  f"volatility solved {sum(v['iv'] is not None for v in have)}")
    Lr.append("top strike's share of gross gamma (V2): " + A1.spread(x["conc_top1_v2"] for x in M.values()))
    Lr.append("front expiry's share of gross gamma, front plus next: " + A1.spread(x["front_share"] for x in M.values()))
    for kind in A1.KINDS:
        ks = [M[(w, t)] for (w, t, k) in res["kinds"] if k == kind]
        rs = [r for r in rows if r["moment"]["kind"] == kind]
        if not rs:
            continue
        Lr.append(f"\n--- {sym} | {kind} | {len(rs)} observations ---")
        Lr.append(f"quote run status: {mix(x['status'] for x in ks)}")
        if kind in B1.ANSWER_KINDS:
            a = [x["answer"] for x in ks if x["answer"] is not None]
            Lr.append(f"entry rules, final ({len(a)} off the expiry day): " + mix((v["answer"] if v["answer"] != "NO TRADE" else "NO TRADE: " + v["reason"]) for v in a))
            Lr.append(f"  premium test where a side was proposed: {mix(v['premium_test'] for v in a if v['premium_test'])}")
            Lr.append(f"  the rules against the open position: {mix(r['rules_vs_position'] for r in rs)}")
        else:
            Lr.append("entry rules: not applied on the expiry day")
        Lr.append(f"  skew, sold strike less at-the-money, vol points: {A1.spread(r['skew_now'] for r in rs)}")
        Lr.append("  skew change formed (entry / session / 30 min): " + " / ".join(str(sum(r[f'skew_chg_{v}'] is not None for r in rs)) for v in VIEWS))
        Lr.append(f"  open interest at the position-side wall since entry: {mix(r['wall_oi_since_entry'] for r in rs)}")
        Lr.append(f"  volatility at the position-side wall since entry: {mix(r['wall_iv_since_entry'] for r in rs)}")
    p = res["parity"]
    Lr.append(f"\nbaseline entries re-picked by this code: {p['n']}; strikes differ on {p['strike_diff']}; credit compared on {p['credit_n']}, differs on {p['credit_diff']}")
    return Lr


def evidence(res: dict) -> str:
    def j(x):
        if isinstance(x, (datetime, date)):
            return x.isoformat()
        raise TypeError(type(x))
    moms = [v for _, v in sorted(res["moments"].items(), key=lambda kv: (kv[0][1], kv[0][0]))]
    return json.dumps({"version": VERSION, "symbol": res["symbol"], "moments": moms, "rows": res["rows"]}, default=j, indent=1, sort_keys=True)


def checks(res: dict, expect_obs: int) -> list:
    M, p = res["moments"], res["parity"]

    def narrowed(k, x):
        cand, fin = res["candidates"].get((k[0], k[1].isoformat())), (x["answer"] or {}).get("answer")
        return fin == cand or (cand in ("PUT", "CALL") and fin == "NO TRADE")
    return [("every stage 0 observation has a row", len(res["rows"]) == expect_obs and expect_obs > 0),
            ("no moment on or after the window end", all(t.date() < res["hi"] for _, t in M)),
            ("every quote run was stored by the checkpoint's end and is at most three runs old", all(
                x["status"] != "OK" or (x["age_min"] in (0, 5, 10, 15) and x["stored"] <= x["ts"] + FIVE
                                        and 0 <= (x["run_ts"] - (x["ts"] - timedelta(minutes=x["age_min"]))).total_seconds() < 300) for x in M.values())),
            ("the premium test only ever turns a proposed side into NO TRADE", all(narrowed(k, x) for k, x in M.items())),
            ("no answer on the expiry day", all(x["answer"] is None for (w, t), x in M.items() if t.date().isoformat() == w)),
            (f"sessions left by the calendar equals the baseline's on every entry ({p['left_n']})", p["left_n"] > 0 and p["left_diff"] == 0),
            (f"this code picks the baseline's own strikes on its entry runs ({p['n']})", p["n"] > 0 and p["strike_diff"] == 0),
            (f"and quotes the baseline's own credit, to the sheet's four decimals ({p['credit_n']})", p["credit_n"] > 0 and p["credit_diff"] == 0)]


def main() -> int:
    import csv
    text = os.path.join(ENGINE, "docs", "research", "s110", "meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md")
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; definition sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}; coverage only, no outcome joined")
    if got != DEFINITION_SHA256:
        return 1
    ok, s1 = True, os.path.join(ENGINE, "runtime", "s1")
    for sym in ("NIFTY", "SENSEX"):
        parts = {}
        for tag, ver in (("S1A", A1.VERSION), ("S1B", B1.VERSION)):
            raw = open(os.path.join(s1, f"PM1-{tag}-{sym}.json"), "rb").read()
            parts[tag] = json.loads(raw)
            if parts[tag].get("version") != ver:
                print(f"STOP: runtime/s1/PM1-{tag}-{sym}.json was written by {parts[tag].get('version')}, not {ver}")
                return 1
            print(f"PM1-{tag}-{sym}.json: sha256 {hashlib.sha256(raw).hexdigest()}")
        with open(os.path.join(s1, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            store = json.load(fh)
        with open(os.path.join(s1, f"ENTRY-SHEET-v2-{sym}.csv"), newline="", encoding="utf-8") as fh:
            sheet = list(csv.DictReader(fh))
        res = build(sym, store, parts["S1A"], parts["S1B"], sheet)
        print("\n".join(report(res)))
        for name, good in checks(res, len(parts["S1A"]["rows"])):
            ok &= good
            print(f"check: {name}: {'YES' if good else 'NO'}")
        body = evidence(res)
        with open(os.path.join(s1, f"PM1-S1C-{sym}.json"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
        print(f"written runtime/s1/PM1-S1C-{sym}.json sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}", flush=True)
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
