#!/usr/bin/env python3
"""READ-1 stage 0: what MERIDIAN knew at each grid observation. COUNTS ONLY -- no outcome is read here.

S110_READ1. Frozen text: claude/meridian_trade_READ1_information_value_study_v1.1_FOR_FREEZE_2026-12-15.md.
Read-only (bin/roq.sh as merdian_ro). Windows stop before the first Q1-R reserved day of the index.

Per trading session and grid time (10:00, 11:30, 13:00, 14:30 IST) the state of each reading H1..H12 and of the
three benchmarks is formed from rows stored by then, with the time the last input arrived (the decision time).
Output: one row per hypothesis (states, weeks with each, with both, thin; the comparison stage 1 can make) and a
file of the observations. Nothing after the observation is read: no later spot, no later quote.

Build readings (recorded in the register before the first run):
  * the run index is gex_run_v2; the base run of an observation is the earliest front-expiry run at or after the grid
    time, within 10 minutes. Chain rows are joined by run_id.
  * an input stored more than 15 minutes after the grid time was not known at the time: the reading is UNKNOWN.
    V2 is a backfill, so its stored-at time is that of its input rows in gex_strike_snapshots (v1.4 A1.3).
  * official end-of-day futures OI of the last completed session is taken as known the next morning.
  * a wall older than 10 minutes at the base run is no wall.
  * v2 (ruling S110-16-1, 2026-12-16): the official VIX closes stop on 2026-03-11 in india_vix_history and
    india_vix_daily is empty. --vix stored (the default) takes the previous close to be the LAST VIX STORED IN THE
    PREVIOUS SESSION (gamma_metrics.vix, runs stamped before 15:35). --vix official reads india_vix_history. Either way the
    close must belong to the last completed session, or there is no unit. The two are compared wherever both exist.

Usage:  python3 run_read1_stage0.py --symbol NIFTY --window explore|heldback
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402
import run_pa1_premium as PA  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations import protect as P  # noqa: E402
from merdian_compute.situations import readsheet as R  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "READ1-S0-v3"
GRID = (time(10, 0), time(11, 30), time(13, 0), time(14, 30))
WINDOWS = {"explore": ("2026-08-24", None), "heldback": ("2026-05-25", "2026-08-22")}   # [from, to); None = WINDOW_END
SESSION = (time(9, 15), time(15, 30))
CHAIN_FROM = date(2026, 8, 24)
WALL_MAX_AGE = timedelta(minutes=10)
VIX_LAST_BEFORE = time(15, 35)             # the run stamped just after 15:30 carries the closing value; later runs do not count
OUR_TABLES = {"option_chain_snapshots", "gex_strike_snapshots", "gex_strike_v2", "gex_run_v2", "gamma_metrics",
              "gex_cycle_history", "market_spot_snapshots", "futures_oi_eod", "index_futures_snapshots"}
HELD_BACK = {"H1": "potentially usable (reconstructed V2)", "H2": "potentially usable (reconstructed V2)",
             "H3": "potentially usable (reconstructed V2)", "H12": "potentially usable (reconstructed V2)",
             "H4": "not available before 24 Aug", "H10": "not available before 24 Aug", "H8": "not available before 24 Aug",
             "H5": "not available before 1 Sep", "H6": "to be read from the spans below",
             "H7": "only after the wall reconstruction; P1 walls test overlaps: previously explored",
             "H9": "only after the wall reconstruction", "H11": "potentially usable, subject to source checks",
             "B_RET5": "usable", "B_PREV": "usable", "B_VOL": "usable"}


def ist_day(t: datetime) -> date:
    return t.astimezone(RS.IST).date()


def chunks(lo: date, hi: date, days: int) -> list:
    out, a = [], lo
    while a < hi:
        b = min(a + timedelta(days=days), hi)
        out.append((a, b))
        a = b
    return out


def rng(col: str, a: date, b: date) -> str:
    return f"{col} >= timestamptz '{a} 00:00+05:30' and {col} < timestamptz '{b} 00:00+05:30'"


def pick_run(runs: list, grid_ts: datetime):
    """The earliest run at or after the grid time, within R.RUN_WITHIN. runs: [{'ts', ...}] of one day and expiry."""
    ok = [r for r in runs if grid_ts <= r["ts"] <= grid_ts + R.RUN_WITHIN]
    return min(ok, key=lambda r: r["ts"]) if ok else None


def last_run(runs: list, day: date):
    ok = [r for r in runs if r["ts"] <= X1.ist(day, SESSION[1])]
    return max(ok, key=lambda r: r["ts"]) if ok else None


def sessions_of(points: list) -> dict:
    """{day: [(ts, price)]} on the 5-minute grid inside the session, first point of each grid minute, oldest first."""
    out = {}
    for t, p in sorted(points):
        t = t.astimezone(RS.IST)
        if not (SESSION[0] <= t.time() <= SESSION[1]) or t.minute % 5:
            continue
        day = out.setdefault(t.date(), [])
        if not day or day[-1][0].replace(second=0, microsecond=0) != t.replace(second=0, microsecond=0):
            day.append((t, p))
    return out


def at_or_before(rows: list, t: datetime, key="ts"):
    ok = [r for r in rows if r[key] <= t]
    return max(ok, key=lambda r: r[key]) if ok else None


class Data:
    """Everything stage 0 reads, loaded once per window. `read` is replay_situations.psql_json or a test fake."""

    def __init__(self, symbol: str, lo: date, hi: date, read, vix: str = "stored"):
        self.symbol, self.lo, self.hi, self.read, self.vix_source = symbol, lo, hi, read, vix
        s = f"symbol = '{symbol}'"
        back = lo - timedelta(days=16)
        self.closed = {r["d"] for r in read("select trade_date::text as d from public.trading_calendar where is_open = false "
                                            f"and trade_date >= date '{back}' and trade_date < date '{hi}'")}
        self.contam = read("select contamination_id as id, contamination_start as a, contamination_end as b, affected_tables as tables, "
                           f"symbols from public.data_contamination_ranges where contamination_start < timestamptz '{hi} 00:00+05:30' "
                           f"and contamination_end >= timestamptz '{back} 00:00+05:30'")
        self.runs = {}                                           # {(day, expiry): [run]}
        for a, b in chunks(back, hi, 31):
            for r in read(f"select run_id::text as run_id, ts, expiry_date::text as expiry, spot from public.gex_run_v2 where {s} and {rng('ts', a, b)}"):
                t = RS.ts(r["ts"])
                if SESSION[0] <= t.time() <= time(15, 45):
                    self.runs.setdefault((t.date(), r["expiry"]), []).append({"run_id": r["run_id"], "ts": t, "expiry": r["expiry"], "spot": r["spot"]})
        pts = []
        for a, b in chunks(back, hi, 31):
            pts += [(RS.ts(r["ts"]), float(r["spot"])) for r in read(
                f"select ts, spot from public.market_spot_snapshots where {s} and {rng('ts', a, b)} and spot is not null "
                "and extract(minute from ts)::int % 5 = 0")]
        self.spot = sessions_of(pts)
        self.vix_official = {date.fromisoformat(r["d"]): float(r["v"]) for r in read(
            f"select trade_date::text as d, vix_value as v from public.india_vix_history where trade_date >= date '{back}' and trade_date < date '{hi}' and vix_value is not null")}
        self.vix_run, last = {}, {}
        for a, b in chunks(back, hi, 31):
            for r in read(f"select run_id::text as run_id, ts, vix, created_at from public.gamma_metrics where {s} and {rng('ts', a, b)} and vix is not null and run_id is not null"):
                t = RS.ts(r["ts"])
                self.vix_run[r["run_id"]] = (float(r["vix"]), RS.ts(r["created_at"]))
                if SESSION[0] <= t.time() < VIX_LAST_BEFORE and (t.date() not in last or t > last[t.date()][0]):
                    last[t.date()] = (t, float(r["vix"]))
        self.vix_stored = {d: v for d, (_, v) in last.items()}
        self.vix_close = self.vix_official if vix == "official" else self.vix_stored
        self.walls = {}
        for r in read("select ts, created_at, expiry_date::text as expiry, put_wall_strike as pw, call_wall_strike as cw from public.gex_cycle_history "
                      f"where {s} and session_gate_state = 'OPEN' and {rng('ts', lo, hi)}"):
            t = RS.ts(r["ts"])
            self.walls.setdefault((t.date(), r["expiry"]), []).append({"ts": t, "stored": RS.ts(r["created_at"]), "pw": r["pw"], "cw": r["cw"]})
        self.fut = {}
        for r in read(f"select trade_date::text as d, expiry_date::text as e, close_price as px, oi_units as oi from public.futures_oi_eod where {s} and trade_date < date '{hi}'"):
            self.fut.setdefault(date.fromisoformat(r["d"]), {})[r["e"]] = r
        self.basis = {}
        for a, b in chunks(back, hi, 31):
            for r in read(f"select ts, created_at, expiry_date::text as e, basis_pct as b from public.index_futures_snapshots where {s} and {rng('ts', a, b)} "
                          "and basis_pct is not null and expiry_date is not null and extract(minute from ts)::int % 5 = 0"):
                t = RS.ts(r["ts"])
                if SESSION[0] <= t.time() <= SESSION[1]:
                    self.basis.setdefault((t.date(), r["e"]), []).append({"ts": t, "stored": RS.ts(r["created_at"]), "b": float(r["b"])})
        self.v2, self.chain, self.stops = {}, {}, {}

    def bad_days(self) -> dict:
        """{day: [contamination ids]} for ranges that name this index (or every index) and one of our tables."""
        out = {}
        for c in self.contam:
            if c["symbols"] is not None and self.symbol not in c["symbols"]:
                continue
            if not OUR_TABLES & set(c["tables"] or []):
                continue
            a, b = ist_day(RS.ts(c["a"])), ist_day(RS.ts(c["b"]))
            d = a
            while d <= b:
                out.setdefault(d, []).append(c["id"])
                d += timedelta(days=1)
        return out

    def days(self) -> list:
        """Sessions in the window: a day with runs in session, not closed, and a spot path that moved."""
        out = []
        for d in sorted({k[0] for k in self.runs}):
            if not (self.lo <= d < self.hi) or d.isoformat() in self.closed:
                continue
            path = self.spot.get(d, [])
            if len({p for _, p in path}) > 1:
                out.append(d)
        return out

    def front(self, day: date):
        es = sorted(e for (d, e) in self.runs if d == day and date.fromisoformat(e) >= day)
        return es[0] if es else None

    def load_v2(self, run_ids: list, a: date, b: date) -> None:
        if not run_ids:
            return
        ids = ", ".join(f"'{x}'" for x in run_ids)
        s = f"symbol = '{self.symbol}'"
        for r in self.read(
                "select v.run_id, v.net, v.absnet, g.stored from "
                f"(select run_id::text as run_id, sum(net_cr) as net, sum(abs(net_cr)) as absnet from public.gex_strike_v2 where {s} and {rng('ts', a, b)} and in_band and run_id in ({ids}) group by 1) v "
                f"left join (select run_id::text as run_id, max(created_at) as stored from public.gex_strike_snapshots where {s} and {rng('ts', a, b)} and run_id in ({ids}) group by 1) g using (run_id)"):
            self.v2[r["run_id"]] = {"net": r["net"], "absnet": r["absnet"], "stored": RS.ts(r["stored"]) if r["stored"] else None}

    def load_chain(self, expiry: str, runs: list, a: date, b: date) -> None:
        """Chain rows of the given runs (every put; calls within 1 % of spot), each as bid, ask, oi."""
        runs = [r for r in runs if r is not None and r["run_id"] not in self.chain]
        if not runs:
            return
        ids = ", ".join(f"'{r['run_id']}'" for r in runs)
        got = {r["run_id"]: {"run_id": r["run_id"], "run_ts": r["ts"], "expiry": expiry, "spot": r["spot"], "rows": {}, "stored": None} for r in runs}
        for q in self.read("select run_id::text as run_id, strike, option_type, bid, ask, oi, created_at from public.option_chain_snapshots "
                           f"where symbol = '{self.symbol}' and expiry_date = '{expiry}' and {rng('ts', a, b)} and run_id in ({ids}) "
                           "and (option_type = 'PE' or abs(strike - spot) <= spot * 0.01)"):
            g = got[q["run_id"]]
            g["rows"][(D(q["strike"]), "PE" if q["option_type"] == "PE" else "CE")] = {"bid": q["bid"], "ask": q["ask"], "oi": q["oi"]}
            t = RS.ts(q["created_at"])
            g["stored"] = t if g["stored"] is None or t > g["stored"] else g["stored"]
        self.chain.update(got)

    def stop(self, expiry: str):
        if expiry not in self.stops:
            self.stops[expiry] = PA.stop_ts(self.symbol, expiry, self.read)
        return self.stops[expiry]


def observe(data: Data, day: date, prev: date, grid: time, expiry: str, with_chain: bool) -> dict:
    """One observation. Uses only: the base run, rows at or before it, and completed sessions before `day`."""
    g = X1.ist(day, grid)
    run = pick_run(data.runs.get((day, expiry), []), g)
    o = {"symbol": data.symbol, "day": day.isoformat(), "grid": grid.strftime("%H:%M"), "week": expiry,
         "expiry_day": day.isoformat() == expiry, "run_id": None, "run_ts": None, "states": {}, "decision_ts": None, "r": None, "rv": None,
         "em": None}                                    # v3: the chain-implied move to expiry at the base run, for H10's matched horizon
    names = (["H1", "H2", "H5", "H6", "H7", "H9", "H11"] + (["H4", "H8", "H10"] if with_chain else [])
             + (["H12"] if grid == GRID[-1] else []))
    if run is None:
        o["states"] = {n: "MISSING" for n in names + ["B_RET5", "B_PREV", "B_VOL"]}
        return o
    st, stored, spot = o["states"], [], float(run["spot"])
    o.update({"run_id": run["run_id"], "run_ts": run["ts"].isoformat()})
    past = [d for d in sorted(data.spot) if d < day and d.isoformat() not in data.closed and len(data.spot[d]) > 1]
    closes = [data.spot[d][-1][1] for d in past]
    vix_prev = data.vix_close.get(past[-1]) if past else None        # the close of the LAST COMPLETED session, or none
    u = R.unit(spot, vix_prev)
    pull = R.is_pullback(spot, closes[-1] if closes else None, u)

    v = data.v2.get(run["run_id"])
    if v is None:
        st["H1"] = "MISSING"
    elif not R.known(v["stored"], g):
        st["H1"] = R.UNKNOWN
    else:
        st["H1"] = R.gamma_sign(v["net"], v["absnet"])
        o["r"] = R.gamma_r(v["net"], v["absnet"]) if st["H1"] == "POS" else None
        stored.append(v["stored"])
    st["H2"] = st["H1"] if st["H1"] == "MISSING" else R.UNKNOWN          # set after the cut is known
    if pull:
        st["H3"] = st["H1"]
    if grid == GRID[-1]:
        st["H12"] = st["H1"]

    rv = R.realised_vol([[p for _, p in data.spot[d]] for d in past[-5:]]) if len(past) >= 5 else None
    o["rv"] = rv
    cur = data.chain.get(run["run_id"]) if with_chain else None
    have = cur is not None and cur["rows"] and R.known(cur["stored"], g)
    prev_runs = data.runs.get((prev, expiry), []) if prev else []
    p_last = data.chain.get((last_run(prev_runs, prev) or {}).get("run_id")) if prev else None
    p_same = data.chain.get((pick_run(prev_runs, X1.ist(prev, grid)) or {}).get("run_id")) if prev else None
    if with_chain:
        if cur is None or not cur["rows"]:
            st["H4"] = st["H8"] = st["H10"] = "MISSING"
        elif not have:
            st["H4"] = st["H8"] = st["H10"] = R.UNKNOWN
        else:
            stored.append(cur["stored"])
            _, f = P.w4(cur, p_last if p_last and p_last["rows"] else None, data.stop(expiry))
            st["H4"] = R.put_oi_iv(f["oi_now"], f["oi_prev"], f["iv_now"], f["iv_prev"])
            fw = L.forward(cur["rows"], cur["spot"])
            F = fw["forward"] if fw else None
            em = L.expected_move(cur["rows"], F)
            o["em"] = float(em) if em is not None else None
            iv = R.implied_vol(em, F, L.years_to(cur["run_ts"], data.stop(expiry)))
            st["H10"] = R.iv_against_rv(iv, rv)

    done = sorted(d for d in data.fut if d < day)
    st["H5"] = R.UNKNOWN
    if len(done) >= 2:
        t1, t0 = done[-1], done[-2]
        es = sorted(e for e in data.fut[t1] if date.fromisoformat(e) >= t1)
        if es and es[0] in data.fut[t0]:
            a, b = data.fut[t1][es[0]], data.fut[t0][es[0]]
            st["H5"] = R.futures_build(a["px"], b["px"], a["oi"], b["oi"])
    elif not data.fut:
        st["H5"] = "MISSING"

    es = sorted(e for (d, e) in data.basis if d == day and date.fromisoformat(e) >= day)
    st["H6"] = "MISSING" if not es else R.UNKNOWN
    if es:
        e = es[0]
        now = at_or_before(data.basis[(day, e)], run["ts"])
        was = at_or_before(data.basis.get((prev, e), []), X1.ist(prev, SESSION[1])) if prev else None
        if now is not None and run["ts"] - now["ts"] <= WALL_MAX_AGE and R.known(now["stored"], g) and was is not None:
            dte_now, dte_was = (date.fromisoformat(e) - day).days, (date.fromisoformat(e) - prev).days
            st["H6"] = R.basis_change(R.annualised_basis(now["b"], dte_now), R.annualised_basis(was["b"], dte_was))
            stored.append(now["stored"])

    ws = [w for w in data.walls.get((day, expiry), []) if w["ts"] <= run["ts"] and R.known(w["stored"], g)]
    if not data.walls.get((day, expiry)):
        st["H7"] = st["H9"] = "MISSING"
        if with_chain and st.get("H8") not in ("MISSING",):
            st["H8"] = "MISSING"
    else:
        w = max(ws, key=lambda w: w["ts"]) if ws else None
        fresh = w is not None and run["ts"] - w["ts"] <= WALL_MAX_AGE
        pw = w["pw"] if fresh else None
        pts = {}
        for x in sorted(ws, key=lambda x: x["ts"]):
            pts.setdefault(RS.grid_point(x["ts"]), x["pw"])
        st["H7"] = R.wall_state(spot, pw, R.stable_wall(list(pts.items()), RS.grid_point(w["ts"])) if fresh else None)
        st["H9"] = R.corridor(spot, pw, w["cw"] if fresh else None)
        if fresh:
            stored.append(w["stored"])
        if with_chain and st.get("H8") != "MISSING":
            st["H8"] = R.wall_oi(P._oi(cur, pw), P._oi(p_same, pw)) if have and pw is not None and p_same is not None else R.UNKNOWN

    vr = data.vix_run.get(run["run_id"])
    if vr is None:
        st["H11"] = "MISSING"
    elif not R.known(vr[1], g):
        st["H11"] = R.UNKNOWN
    else:
        st["H11"] = R.vix_change(vr[0], vix_prev)
        stored.append(vr[1])

    st["B_RET5"] = R.up_down(closes[-1], closes[-6]) if len(closes) >= 6 else R.UNKNOWN
    st["B_PREV"] = R.up_down(spot, closes[-1] if closes else None)
    st["B_VOL"] = R.UNKNOWN                                           # set after the cut is known
    dt = R.decision_time(stored + [run["ts"]])
    o.update({"decision_ts": dt.isoformat(), "lag_s": (dt - g).total_seconds(), "pullback": pull, "unit": u, "spot": spot})
    return o


def finish(obs: list) -> dict:
    """The two retrospective cuts (medians over the window, expiry days left out), applied to every observation."""
    base = [o for o in obs if not o["expiry_day"]]
    cut_r = R.median([o["r"] for o in base if o["r"] is not None])
    cut_v = R.median([o["rv"] for o in base if o["rv"] is not None])
    for o in obs:
        st = o["states"]
        if st.get("H1") == "POS" and o["r"] is not None and cut_r is not None:
            st["H2"] = "UPPER" if o["r"] >= cut_r else "LOWER"
        if "B_VOL" in st and st["B_VOL"] != "MISSING":
            st["B_VOL"] = R.high_low(o["rv"], cut_v)
    return {"r_cut": cut_r, "rv_cut": cut_v}


def vix_parity(official: dict, stored: dict) -> dict:
    """The stored last VIX of a session against the official close of the same day, where both exist. Per cent of the official."""
    d = sorted(abs(stored[k] - official[k]) / official[k] * 100 for k in official if k in stored and official[k] > 0)
    return {"days_both": len(d), "median_pct": R.median(d), "p90_pct": d[int(len(d) * 0.9)] if d else None, "max_pct": d[-1] if d else None}


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, Decimal):
        return str(x)
    return x.isoformat() if hasattr(x, "isoformat") else x


def build(symbol: str, window: str, read, span=None, vix: str = "stored") -> tuple:
    lo = date.fromisoformat(WINDOWS[window][0])
    hi = date.fromisoformat(WINDOWS[window][1] or X1.WINDOW_END[symbol])
    if span is not None:                                   # tests only: a shorter window
        lo, hi = span
    for d in (lo, hi - timedelta(days=1)):
        RS.refuse_reserved(symbol, d)
    data = Data(symbol, lo, hi, read, vix)
    bad, days = data.bad_days(), data.days()
    use = [d for d in days if d not in bad]
    obs = []
    for a, b in chunks(lo, hi, 7):
        week = [d for d in use if a <= d < b]
        ids = [r["run_id"] for d in week for g in GRID for r in [pick_run(data.runs.get((d, data.front(d)), []), X1.ist(d, g))] if r]
        data.load_v2(ids, a, b)
    all_days = sorted(d for d in {k[0] for k in data.runs} if d.isoformat() not in data.closed)
    for d in use:
        e = data.front(d)
        if e is None:
            continue
        earlier = [x for x in all_days if x < d]
        prev = earlier[-1] if earlier else None
        chain = d >= CHAIN_FROM
        if chain:
            need = [pick_run(data.runs.get((d, e), []), X1.ist(d, g)) for g in GRID]
            if prev and prev >= CHAIN_FROM:
                pr = data.runs.get((prev, e), [])
                need += [pick_run(pr, X1.ist(prev, g)) for g in GRID] + [last_run(pr, prev)]
            data.load_chain(e, need, prev if prev and prev >= CHAIN_FROM else d, d + timedelta(days=1))
        for g in GRID:
            obs.append(observe(data, d, prev, g, e, chain))
        keep = {r["run_id"] for g in GRID for r in [pick_run(data.runs.get((d, x), []), X1.ist(d, g)) for x in {k[1] for k in data.runs if k[0] == d}] if r}
        keep |= {r["run_id"] for x in {k[1] for k in data.runs if k[0] == d} for r in [last_run(data.runs.get((d, x), []), d)] if r}
        data.chain = {k: v for k, v in data.chain.items() if k in keep}
    cuts = finish(obs)
    meta = {"version": VERSION, "symbol": symbol, "window": window, "from": lo, "to_exclusive": hi, "sessions": len(days),
            "sessions_used": len(use), "left_out_contaminated": {d.isoformat(): v for d, v in sorted(bad.items()) if d in days}, **cuts,
            "vix_source": vix, "vix_parity": vix_parity(data.vix_official, data.vix_stored),
            "spans": {"vix_close": [min(data.vix_close), max(data.vix_close)] if data.vix_close else None,
                      "vix_official": [min(data.vix_official), max(data.vix_official)] if data.vix_official else None,
                      "vix_stored": [min(data.vix_stored), max(data.vix_stored)] if data.vix_stored else None,
                      "walls": [min(k[0] for k in data.walls), max(k[0] for k in data.walls)] if data.walls else None,
                      "futures_eod": [min(data.fut), max(data.fut)] if data.fut else None,
                      "basis": [min(k[0] for k in data.basis), max(k[0] for k in data.basis)] if data.basis else None,
                      "spot": [min(data.spot), max(data.spot)] if data.spot else None}}
    return obs, meta


def report(obs: list, meta: dict) -> list:
    base = [o for o in obs if not o["expiry_day"]]
    out = [f"{VERSION} {meta['symbol']} {meta['window']}: {meta['from']} to {meta['to_exclusive']} (exclusive); sessions {meta['sessions']}, used {meta['sessions_used']}; "
           f"observations {len(obs)} ({len(obs) - len(base)} on expiry day, reported apart and not counted below); index-weeks {len({o['week'] for o in base})}",
           f"left out as contaminated: {meta['left_out_contaminated'] or 'none'}",
           f"retrospective cuts (medians over this window): R {meta['r_cut']}, 5-session realised volatility {meta['rv_cut']}",
           f"previous VIX close taken from: {meta['vix_source']}; stored against official where both exist: {meta['vix_parity']}",
           "spans: " + "; ".join(f"{k} {v[0]}..{v[1]}" if v else f"{k} NONE" for k, v in jsonable(meta["spans"]).items()),
           "", "reading | states | observations: first / second / UNKNOWN / MISSING | weeks with first / second / both / thin | stage-1 comparison | held-back standing"]
    for name in R.STATES:
        t = R.tally(base, name)
        a, b = t["states"]
        out.append(f"{name:<7}| {a}/{b:<8} | {t['n'][a]:>4} / {t['n'][b]:>4} / {t['n'][R.UNKNOWN]:>4} / {t['n']['MISSING']:>4} | "
                   f"{t['weeks_with'][a]:>2} / {t['weeks_with'][b]:>2} / {t['weeks_both']:>2} / {t['weeks_neither_or_thin']:>2} | {t['comparison']:<16} | {HELD_BACK[name]}")
    lags = sorted(o["lag_s"] for o in base if o.get("lag_s") is not None)
    if lags:
        out += ["", f"decision time after the grid time, seconds: median {R.median(lags):.0f}, 90th {lags[int(len(lags) * 0.9)]:.0f}, max {lags[-1]:.0f} (n {len(lags)})"]
    out.append("pullback observations: " + str(dict(Counter(str(o.get("pullback")) for o in base))))
    out.append("by grid time, H1: " + "; ".join(f"{g} {dict(Counter(o['states'].get('H1') for o in base if o['grid'] == g))}" for g in sorted({o["grid"] for o in base})))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", default="NIFTY", choices=("NIFTY", "SENSEX"))
    ap.add_argument("--window", default="explore", choices=tuple(WINDOWS))
    ap.add_argument("--vix", default="stored", choices=("stored", "official"))
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    obs, meta = build(a.symbol, a.window, RS.psql_json, vix=a.vix)
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"READ1-S0-{a.symbol}-{a.window}-vix{a.vix}.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(jsonable({"meta": meta})) + "\n")
        for o in obs:
            f.write(json.dumps(jsonable(o)) + "\n")
    print("\n".join(report(obs, meta)))
    print(f"file {path}")
    try:
        import resource
        print(f"peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB")
    except ImportError:
        pass
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
