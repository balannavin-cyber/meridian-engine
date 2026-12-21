#!/usr/bin/env python3
"""READ-2 stage 1, the thirteen weeks: the table of what MERIDIAN knew at every 5-minute moment. EVIDENCE ONLY.

The frozen design is docs/research/s110/meridian_trade_READ2_every_moment_read_v0.1_DESIGN_2026-12-21.md
(operator, 2026-12-21 16:04 IST: "freeze"). This is its stage 1 for 24 Aug 2026 to the day before each index's
first Q1-R reserved day. It builds the table and reports coverage. NO OUTCOME IS READ, FORMED OR STORED: a row at
moment T holds nothing stamped after T and nothing stored after T.

A row is one index at one 5-minute point, 09:20 to 15:10 IST (71 a day). The rule for time (design 3.1): a reading
counts at T when its own stamp is at or before T, it was stored at or before T, and it is at most 15 minutes old.
Rows exist but none stored in time: LATE. None exists: MISSING. The series has not begun: BEFORE.
Index prices and breadth carry no stored-at time and count by their stamp. A one-minute futures bar counts one
minute after its start.

Each parameter is held as its level, its change over 15, 30 and 60 minutes, since the day's first known reading and
since the previous session's 15:10 reading, and (for a level on the strike axis) its distance from the index in
units. The unit is the one-day move implied by the previous session's official VIX close (design 3.2).

Families: the index itself; V2 gamma; the Board's walls, pin and flip (stored from 5 Oct); the largest open
interest strikes within 5 % (from the V2 rows, a different calculation from the Board's walls and never pooled
with them); premium from the chain's at-the-money quotes; VIX; futures (official day-end class, basis, and the
Fyers one-minute bars if the read-only role can see them); breadth. Tape is not read in this build.

  python3 -u run_read2_stage1.py
"""
from __future__ import annotations

import bisect
import hashlib
import json
import os
import sys
from collections import Counter
from datetime import date, datetime, time, timedelta
from statistics import median

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)

VERSION = "READ2-S1-v1 (design v0.1; 24 Aug 2026 to each index's window end)"
DEFINITION = "meridian_trade_READ2_every_moment_read_v0.1_DESIGN_2026-12-21.md"
DEFINITION_SHA256 = "6944eb755d2cadd02a59e79c998fc9981be92b952197804b5cbab408e1302f75"
FROM = date(2026, 8, 24)
BACK_DAYS = 16
GRID_FROM, GRID_TO, STEP = time(9, 20), time(15, 10), timedelta(minutes=5)
SESSION = (time(9, 15), time(15, 30))
MAX_AGE = timedelta(minutes=15)
SPOT_MAX_AGE = timedelta(minutes=2)
BAR_KNOWN_AFTER = timedelta(minutes=1)
DAY_LONG = timedelta(hours=7)
LOOKBACKS = (15, 30, 60)
F45_END, F45_MIN = time(10, 0), 30
ATM_BAND = "0.01"
ID_CHUNK_DAYS = 3
FORBIDDEN = ("rupees", "exit", "pnl", "result", "outcome", "fwd", "later")
QUADRANT = {(1, 1): "LONG_BUILD", (-1, 1): "SHORT_BUILD", (1, -1): "SHORT_COVER", (-1, -1): "LONG_UNWIND"}


# ------------------------------------------------------------------ the rule for time
def newest_known(rows: list, T: datetime, max_age: timedelta = MAX_AGE) -> tuple:
    """(row, age in minutes), or (None, 'LATE' | 'MISSING'). rows: [{'ts', 'stored', ...}] in any order."""
    best, seen = None, False
    for r in rows:
        if r["ts"] > T or T - r["ts"] > max_age:
            continue
        seen = True
        if r["stored"] is None or r["stored"] > T:
            continue
        if best is None or r["ts"] > best["ts"]:
            best = r
    if best is None:
        return None, ("LATE" if seen else "MISSING")
    return best, int((T - best["ts"]).total_seconds() // 60)


def spot_at(path, T: datetime, max_age: timedelta = SPOT_MAX_AGE):
    """The last index price stamped at or before T and not more than max_age old. path: (times, values), sorted."""
    if not path:
        return None
    i = bisect.bisect_right(path[0], T) - 1
    if i < 0 or T - path[0][i] > max_age:
        return None
    return path[1][i]


def so_far(path, T: datetime) -> tuple:
    """(open, high, low) of the day's index prices stamped at or before T; (None, None, None) with none."""
    if not path:
        return None, None, None
    n = bisect.bisect_right(path[0], T)
    if n == 0:
        return None, None, None
    seen = path[1][:n]
    return seen[0], max(seen), min(seen)


def f45_of(path, day_open: datetime, f45_end: datetime, T: datetime) -> str:
    """OPEN-1's candle: GREEN, RED or NONE once 10:00 has come; NOT_FORMED before."""
    if T < f45_end:
        return "NOT_FORMED"
    if not path:
        return "NONE"
    a, b = bisect.bisect_left(path[0], day_open), bisect.bisect_left(path[0], f45_end)
    if b - a < F45_MIN:
        return "NONE"
    o, c = path[1][a], path[1][b - 1]
    return "GREEN" if c > o else "RED" if c < o else "NONE"


def grid(day: date, IST) -> list:
    out, t = [], datetime.combine(day, GRID_FROM, IST)
    end = datetime.combine(day, GRID_TO, IST)
    while t <= end:
        out.append(t)
        t += STEP
    return out


def sessions_left(day: date, expiry: date, closed: set) -> int:
    """Trading sessions after `day` up to and including the expiry day. 0 on the expiry day."""
    n, d = 0, day
    while d < expiry:
        d += timedelta(days=1)
        n += d.weekday() < 5 and d not in closed
    return n


# ------------------------------------------------------------------ small arithmetic
def sign(x) -> int:
    return 0 if not x else (1 if x > 0 else -1)


def quadrant(dp, do):
    """Price change with open-interest change: the four conventional cases, FLAT when either did not move."""
    if dp is None or do is None:
        return None
    return QUADRANT.get((sign(dp), sign(do)), "FLAT")


def in_units(x, u):
    return None if x is None or not u else x / u


def delta(now, then, kind: str):
    """abs: now - then. pct: per cent change, the earlier figure above zero."""
    if now is None or then is None:
        return None
    if kind == "pct":
        return (now / then - 1) * 100 if then > 0 else None
    return now - then


def add_changes(day_rows: list, prev_last, key: str, kind: str = "abs", same: str = None) -> None:
    """key_d15, key_d30, key_d60, key_dopen, key_dprev on every row of one day (rows in grid order, 5 minutes apart).
    same: a key that must hold the same value at both ends (open interest at a strike is compared at one strike)."""
    first = None
    for i, r in enumerate(day_rows):
        if first is None and r.get(key) is not None:
            first = r
        refs = {f"d{k}": (day_rows[i - k // 5] if i - k // 5 >= 0 else None) for k in LOOKBACKS}
        refs["dopen"], refs["dprev"] = first, prev_last
        for name, ref in refs.items():
            ok = ref is not None and (same is None or (r.get(same) is not None and r.get(same) == ref.get(same)))
            r[f"{key}_{name}"] = delta(r.get(key), ref.get(key), kind) if ok else None


def add_held(day_rows: list, key: str, out: str) -> None:
    """How many consecutive readings, ending at this row, have held the same value of key (0 when it is unknown)."""
    n, last = 0, None
    for r in day_rows:
        v = r.get(key)
        n = 0 if v is None else (n + 1 if v == last else 1)
        last = v
        r[out] = n


def premium_of(rows: dict, spot, run_ts: datetime, stop_ts: datetime):
    """(expected move in points, at-the-money implied volatility) from one run's quotes near the money, or (None, None)."""
    from merdian_compute.situations import ladder as L
    from merdian_compute.situations import readsheet as R
    fw = L.forward(rows, spot)
    F = fw["forward"] if fw else None
    em = L.expected_move(rows, F)
    if em is None:
        return None, None
    return float(em), R.implied_vol(em, F, L.years_to(run_ts, stop_ts))


# ------------------------------------------------------------------ the read
def patient(read, tries: int = 3, wait: float = 5.0):
    """The same read, tried again after a failure: a dropped connection must not cost the whole run."""
    import time as clock

    def go(sql: str) -> list:
        for k in range(tries):
            try:
                return read(sql)
            except RuntimeError:
                if k == tries - 1:
                    raise
                clock.sleep(wait)
    return go


def id_list(runs: list) -> str:
    return ", ".join(f"'{r['run_id']}'" for r in runs)


def load(symbol: str, lo: date, hi: date, read, say=print) -> dict:
    """Everything stage 1 reads, once. Nothing here forms a reading; no day on or after `hi` is asked for."""
    import replay_situations as RS
    import run_pa1_premium as PA
    import run_read1_stage0 as RD
    import run_s1 as R1
    import run_x1_put_wall as X1
    from merdian_compute.situations.premium import D
    end = date.fromisoformat(X1.WINDOW_END[symbol])
    if hi > end:
        raise SystemExit(f"REFUSED: {symbol} window to {hi} passes the window end {end}")
    d = lo
    while d < hi:                                                  # every weekday of the window, before any query
        if d.weekday() < 5:
            RS.refuse_reserved(symbol, d)
        d += timedelta(days=1)
    s, f = f"symbol = '{symbol}'", (lambda v: None if v is None else float(v))
    back = lo - timedelta(days=BACK_DAYS)
    raw = {"symbol": symbol, "lo": lo, "hi": hi, "IST": RS.IST, "counts": Counter()}
    raw["closed"] = {date.fromisoformat(r["d"]) for r in read(
        "select trade_date::text as d from public.trading_calendar where is_open = false "
        f"and trade_date >= date '{back}' and trade_date < date '{hi + timedelta(days=14)}'")}
    contam = read("select contamination_id as id, contamination_start as a, contamination_end as b, affected_tables as tables, "
                  f"symbols from public.data_contamination_ranges where contamination_start < timestamptz '{hi} 00:00+05:30' "
                  f"and contamination_end >= timestamptz '{back} 00:00+05:30'")
    raw["bad"] = {}
    for c in contam:
        if c["symbols"] is not None and symbol not in c["symbols"]:
            continue
        a, b = RS.ts(c["a"]).date(), RS.ts(c["b"]).date()
        while a <= b:
            raw["bad"].setdefault(a, []).append(c["id"])
            a += timedelta(days=1)
    raw["oi_defect"] = R1.OI_DEFECT.get(symbol, [])

    # the index, one-minute points inside the session
    pts = []
    for a, b in RD.chunks(back, hi, 7):
        pts += [(RS.ts(r["ts"]), float(r["spot"])) for r in read(
            f"select ts, spot from public.market_spot_snapshots where {s} and {RD.rng('ts', a, b)} and spot is not null")]
    pts = sorted((t, v) for t, v in pts if SESSION[0] <= t.time() <= SESSION[1] and t.date() < hi)
    raw["paths"] = {}
    for t, v in pts:
        p = raw["paths"].setdefault(t.date(), ([], []))
        p[0].append(t)
        p[1].append(v)
    raw["paths5"] = RD.sessions_of(pts)
    raw["vix_close"] = {date.fromisoformat(r["d"]): float(r["v"]) for r in read(
        f"select trade_date::text as d, vix_value as v from public.india_vix_history where trade_date >= date '{back}' and trade_date < date '{hi}' and vix_value is not null")}
    say(f"{symbol}: index points {len(pts):,} on {len(raw['paths'])} days; official VIX closes {len(raw['vix_close'])}")

    # V2 gamma runs, their in-band figures, and when their input rows were stored
    runs = {}
    for a, b in RD.chunks(lo, hi, 31):
        for r in read("select run_id::text as run_id, ts, expiry_date::text as expiry, spot, net_cr as run_net, gross_top_share as top, gross_hhi as hhi "
                      f"from public.gex_run_v2 where {s} and {RD.rng('ts', a, b)}"):
            t = RS.ts(r["ts"])
            if SESSION[0] <= t.time() <= SESSION[1]:
                runs.setdefault((t.date(), r["expiry"]), []).append(
                    {"run_id": r["run_id"], "ts": t, "expiry": r["expiry"], "spot": f(r["spot"]), "run_net": f(r["run_net"]), "top": f(r["top"]), "hhi": f(r["hhi"])})
    raw["front"] = {}
    for (d, e) in runs:
        if date.fromisoformat(e) >= d and (d not in raw["front"] or e < raw["front"][d]):
            raw["front"][d] = e
    raw["runs"] = {d: sorted(runs[(d, e)], key=lambda r: r["ts"]) for d, e in raw["front"].items()}
    raw["days"] = [d for d in sorted(raw["runs"]) if lo <= d < hi and d not in raw["closed"] and len(set(raw["paths"].get(d, ([], []))[1])) > 1]
    raw["counts"]["days with V2 runs left out (closed, or no moving index path)"] = sum(1 for d in raw["runs"] if lo <= d < hi) - len(raw["days"])
    for d in raw["days"]:                                          # and every session found, a weekend one included
        RS.refuse_reserved(symbol, d)
    for a, b in RD.chunks(lo, hi, ID_CHUNK_DAYS):
        rs = [r for d in raw["days"] if a <= d < b for r in raw["runs"][d]]
        if not rs:
            continue
        ids = id_list(rs)
        agg = {r["run_id"]: r for r in read(
            "select run_id::text as run_id, sum(net_cr) as net, sum(abs(net_cr)) as absnet, sum(oi_put) as oi_put, sum(oi_call) as oi_call, "
            "(array_agg(strike order by abs(net_cr) desc, strike))[1] as peak, "
            "(array_agg(strike order by oi_put desc, strike))[1] as put_peak, max(oi_put) as put_peak_oi, "
            "(array_agg(strike order by oi_call desc, strike))[1] as call_peak, max(oi_call) as call_peak_oi "
            f"from public.gex_strike_v2 where {s} and {RD.rng('ts', a, b)} and in_band and run_id in ({ids}) group by 1")}
        stored = {r["run_id"]: RS.ts(r["stored"]) for r in read(
            f"select run_id::text as run_id, max(created_at) as stored from public.gex_strike_snapshots where {s} and {RD.rng('ts', a, b)} and run_id in ({ids}) group by 1")
            if r["stored"]}
        for r in rs:
            g = agg.get(r["run_id"])
            r["stored"] = stored.get(r["run_id"])
            if g is None:
                raw["counts"]["V2 runs with no in-band strike rows"] += 1
                r["net"] = None
                continue
            r.update({k: f(g[k]) for k in ("net", "absnet", "oi_put", "oi_call", "peak", "put_peak", "put_peak_oi", "call_peak", "call_peak_oi")})
    say(f"{symbol}: sessions {len(raw['days'])}; V2 runs {sum(len(raw['runs'][d]) for d in raw['days']):,}")

    # the Board's per-cycle history (walls, pin, flip), of the day's front expiry
    raw["board"] = {}
    for a, b in RD.chunks(lo, hi, 14):
        for r in read("select ts, created_at, expiry_date::text as e, flip_level as flip, pin_leader_strike as pin, conc_top1_share as conc, "
                      f"put_wall_strike as pw, call_wall_strike as cw from public.gex_cycle_history where {s} "
                      f"and session_gate_state = 'OPEN' and {RD.rng('ts', a, b)}"):
            t = RS.ts(r["ts"])
            if raw["front"].get(t.date()) == r["e"]:
                raw["board"].setdefault(t.date(), []).append({"ts": t, "stored": RS.ts(r["created_at"]), "flip": f(r["flip"]), "pin": f(r["pin"]),
                                                              "conc": f(r["conc"]), "pw": f(r["pw"]), "cw": f(r["cw"])})
    raw["board_from"] = min(raw["board"], default=None)
    raw["oi_at"] = {}
    for a, b in RD.chunks(lo, hi, ID_CHUNK_DAYS):
        rs = [r for d in raw["days"] if a <= d < b for r in raw["runs"][d]]
        strikes = sorted({w for d in raw["days"] if a <= d < b for x in raw["board"].get(d, []) for w in (x["pw"], x["cw"]) if w is not None})
        if not rs or not strikes:
            continue
        for r in read(f"select run_id::text as run_id, strike, oi_call, oi_put from public.gex_strike_v2 where {s} and {RD.rng('ts', a, b)} "
                      f"and run_id in ({id_list(rs)}) and strike in ({', '.join(str(k) for k in strikes)})"):
            raw["oi_at"][(r["run_id"], float(r["strike"]))] = (f(r["oi_call"]), f(r["oi_put"]))
    say(f"{symbol}: Board rows {sum(len(v) for v in raw['board'].values()):,}, first on {raw['board_from']}; wall open-interest points {len(raw['oi_at']):,}")

    # premium: the chain's quotes within 1 % of the index, by run
    raw["premium"], stops = {}, {}
    for d in raw["days"]:
        e, rs = raw["front"][d], raw["runs"][d]
        if e not in stops:
            stops[e] = PA.stop_ts(symbol, e, read)
        by = {r["run_id"]: {"rows": {}, "stored": None} for r in rs}
        for q in read("select run_id::text as run_id, strike, option_type, bid, ask, created_at from public.option_chain_snapshots "
                      f"where {s} and expiry_date = '{e}' and {RD.rng('ts', d, d + timedelta(days=1))} and run_id in ({id_list(rs)}) "
                      f"and abs(strike - spot) <= spot * {ATM_BAND}"):
            g = by[q["run_id"]]
            g["rows"][(D(q["strike"]), "PE" if q["option_type"] == "PE" else "CE")] = {"bid": q["bid"], "ask": q["ask"]}
            t = RS.ts(q["created_at"])
            g["stored"] = t if g["stored"] is None or t > g["stored"] else g["stored"]
        for r in rs:
            g = by[r["run_id"]]
            if not g["rows"]:
                continue
            em, iv = premium_of(g["rows"], r["spot"], r["ts"], stops[e])
            raw["premium"].setdefault(d, []).append({"ts": r["ts"], "stored": g["stored"], "em": em, "iv": iv})
    say(f"{symbol}: days with chain quotes {len(raw['premium'])}")

    # VIX within the day
    raw["vix"] = {}
    for a, b in RD.chunks(lo, hi, 31):
        for r in read(f"select ts, vix, created_at from public.gamma_metrics where {s} and {RD.rng('ts', a, b)} and vix is not null"):
            t = RS.ts(r["ts"])
            raw["vix"].setdefault(t.date(), []).append({"ts": t, "stored": RS.ts(r["created_at"]), "vix": float(r["vix"])})

    # futures: official day-end figures, basis, and the one-minute bars
    raw["fut"] = {}
    for r in read(f"select trade_date::text as d, expiry_date::text as e, close_price as px, oi_units as oi from public.futures_oi_eod where {s} and trade_date < date '{hi}'"):
        raw["fut"].setdefault(date.fromisoformat(r["d"]), {})[r["e"]] = r
    raw["basis"] = {}
    for a, b in RD.chunks(lo, hi, 31):
        for r in read(f"select ts, created_at, expiry_date::text as e, basis_pct as b from public.index_futures_snapshots where {s} and {RD.rng('ts', a, b)} "
                      "and basis_pct is not null and expiry_date is not null and extract(minute from ts)::int % 5 = 0"):
            t = RS.ts(r["ts"])
            raw["basis"].setdefault((t.date(), r["e"]), []).append({"ts": t, "stored": RS.ts(r["created_at"]), "b": float(r["b"])})
    bars, n = {}, 0
    try:
        for a, b in RD.chunks(lo, hi, 7):
            for r in read(f"select ts, expiry_date::text as e, close as px, oi from public.fyers_futures_bars_1m where underlying = '{symbol}' and {RD.rng('ts', a, b)}"):
                t = RS.ts(r["ts"])
                if r["px"] is not None and r["oi"] is not None and SESSION[0] <= t.time() <= SESSION[1]:
                    bars.setdefault((t.date(), r["e"]), []).append({"ts": t, "stored": t + BAR_KNOWN_AFTER, "px": float(r["px"]), "oi": float(r["oi"])})
                    n += 1
        raw["bars"], raw["bars_note"] = (bars, f"{n:,} bars") if n else (None, "no row returned: not visible to the read-only role, or empty")
    except Exception as ex:                                        # a refusal must be visible, never a silent blank
        raw["bars"], raw["bars_note"] = None, f"the read failed: {type(ex).__name__}"
    say(f"{symbol}: futures one-minute bars: {raw['bars_note']}")

    # breadth
    try:
        raw["breadth"] = {}
        for r in read("select ts, advances as adv, declines as dec, breadth_score as score, breadth_regime as regime from public.market_breadth_intraday "
                      f"where {RD.rng('ts', lo, hi)} and universe_id = (select universe_id from public.active_breadth_universe limit 1)"):
            t = RS.ts(r["ts"])
            if t.time() >= GRID_FROM and r["adv"] is not None and r["dec"] is not None:
                raw["breadth"].setdefault(t.date(), []).append({"ts": t, "stored": t, "net": float(r["adv"]) - float(r["dec"]), "score": f(r["score"]), "regime": r["regime"]})
    except Exception:
        raw["breadth"] = None
    say(f"{symbol}: breadth {'days ' + str(len(raw['breadth'])) if raw['breadth'] is not None else 'COULD NOT BE READ'}")
    return raw


# ------------------------------------------------------------------ one row
def day_context(raw: dict, day: date) -> dict:
    """What is fixed for a whole day, all of it from completed sessions before `day`."""
    from merdian_compute.situations import readsheet as R
    import run_entry_sheet as ES
    IST = raw["IST"]
    past = [d for d in sorted(raw["paths5"]) if d < day and d not in raw["closed"] and len(raw["paths5"][d]) > 1]
    prev = past[-1] if past else None
    done = sorted(d for d in raw["fut"] if d < day)
    fut = {"fut_state": "MISSING" if not raw["fut"] else "UNKNOWN", "fut_px_chg_pct": None, "fut_oi_chg_pct": None}
    if len(done) >= 2:
        t1, t0 = done[-1], done[-2]
        es = sorted(e for e in raw["fut"][t1] if date.fromisoformat(e) >= t1)
        if es and es[0] in raw["fut"][t0]:
            fut = ES.futures_quadrant(raw["fut"][t1][es[0]]["px"], raw["fut"][t0][es[0]]["px"], raw["fut"][t1][es[0]]["oi"], raw["fut"][t0][es[0]]["oi"])
    week = raw["front"][day]
    return {"past": past, "prev": prev, "week": week, "fut": fut,
            "left": sessions_left(day, date.fromisoformat(week), raw["closed"]),
            "vix_prev": raw["vix_close"].get(prev) if prev else None,
            "prev_ref": spot_at(raw["paths"].get(prev), datetime.combine(prev, GRID_TO, IST)) if prev else None,
            "rv": R.realised_vol([[p for _, p in raw["paths5"][d]] for d in past[-5:]]) if len(past) >= 5 else None,
            "past_paths": [raw["paths5"][d] for d in past],
            "day_open": datetime.combine(day, SESSION[0], IST), "f45_end": datetime.combine(day, F45_END, IST),
            "contracts": sorted({e for (d, e) in (raw["bars"] or {}) if d == day and date.fromisoformat(e) >= day}),
            "basis_near": min((e for (d, e) in raw["basis"] if d == day and date.fromisoformat(e) >= day), default=None)}


def moment(raw: dict, day: date, T: datetime, cx: dict) -> dict:
    """One row: what was known at T. Every reading used is stamped at or before T and was stored at or before T."""
    from merdian_compute.situations import readsheet as R
    import run_entry_sheet as ES
    used = []                                                       # the latest of stamp and stored-at of each reading used

    def take(rows, max_age=MAX_AGE):
        r, age = newest_known(rows, T, max_age)
        if r is not None:
            used.append(max(r["ts"], r["stored"]))
        return r, age

    row = {"symbol": raw["symbol"], "day": day.isoformat(), "hm": T.strftime("%H:%M"), "week": cx["week"], "left": cx["left"],
           "expiry_day": day.isoformat() == cx["week"], "defect": raw["bad"].get(day, []),
           "oi_defect": any(a <= day <= b for a, b in raw["oi_defect"]), "tape": "NOT READ IN THIS BUILD"}
    # the index itself
    path = raw["paths"].get(day)
    spot = spot_at(path, T)
    u = R.unit(spot, cx["vix_prev"])
    o, hi, lo = so_far(path, T)
    row.update({"spot": spot, "unit": u, "rv": cx["rv"], "f45": f45_of(path, cx["day_open"], cx["f45_end"], T)})
    if spot is not None:
        used.append(path[0][bisect.bisect_right(path[0], T) - 1])
        row.update(ES.price_facts(spot, cx["past_paths"]))
        row.update({"ret_open_u": in_units(spot - o, u), "ret_prev_u": in_units(delta(spot, cx["prev_ref"], "abs"), u),
                    "gap_u": in_units(delta(o, cx["prev_ref"], "abs"), u), "range_u": in_units(hi - lo, u),
                    "from_high_u": in_units(hi - spot, u), "from_low_u": in_units(spot - lo, u)})
        for k in LOOKBACKS:
            row[f"ret_{k}_u"] = in_units(delta(spot, spot_at(path, T - timedelta(minutes=k)), "abs"), u)

    def dist(level):                                               # the index above the level, in units
        return None if level is None or spot is None else in_units(spot - level, u)

    # V2 gamma and the largest open-interest strikes
    g, age = take([r for r in raw["runs"].get(day, []) if r.get("net") is not None])
    row.update({"g_st": "OK" if g is not None else age, "g_age": age if g is not None else None})
    if g is not None:
        row.update({"g_sign": R.gamma_sign(g["net"], g["absnet"]), "g_rs": g["net"] / g["absnet"] if g["absnet"] else None, "g_top": g["top"], "g_hhi": g["hhi"],
                    "g_peak": g["peak"], "g_peak_dist_u": dist(g["peak"]), "op_put": g["put_peak"], "op_put_oi": g["put_peak_oi"],
                    "op_call": g["call_peak"], "op_call_oi": g["call_peak_oi"], "op_put_dist_u": dist(g["put_peak"]),
                    "op_call_dist_u": None if dist(g["call_peak"]) is None else -dist(g["call_peak"]),
                    "oi_put_band": g["oi_put"], "oi_call_band": g["oi_call"], "pcr_band": g["oi_put"] / g["oi_call"] if g["oi_call"] else None})
    # the Board's walls, pin and flip
    rows = raw["board"].get(day, [])
    if raw["board_from"] is None or day < raw["board_from"]:
        row["b_st"] = "BEFORE"
    else:
        b, age = take(rows)
        row.update({"b_st": "OK" if b is not None else age, "b_age": age if b is not None else None})
        if b is not None:
            pw, cw = b["pw"], b["cw"]
            row.update({"pw": pw, "cw": cw, "pin": b["pin"], "flip": b["flip"], "conc": b["conc"], "pw_dist_u": dist(pw),
                        "cw_dist_u": None if dist(cw) is None else -dist(cw), "pin_dist_u": dist(b["pin"]), "flip_dist_u": dist(b["flip"]),
                        "corr_w_u": in_units(cw - pw, u) if None not in (pw, cw) and cw > pw else None,
                        "corr_pos": (spot - pw) / (cw - pw) if None not in (pw, cw, spot) and cw > pw else None})
            if g is not None:
                row["pw_oi"] = raw["oi_at"].get((g["run_id"], pw), (None, None))[1] if pw is not None else None
                row["cw_oi"] = raw["oi_at"].get((g["run_id"], cw), (None, None))[0] if cw is not None else None
    # premium
    p, age = take(raw["premium"].get(day, []))
    row.update({"p_st": "OK" if p is not None else age, "p_age": age if p is not None else None})
    if p is not None:
        row.update({"em_pts": p["em"], "em_u": in_units(p["em"], u), "atm_iv": p["iv"], "iv_less_rv": delta(p["iv"], cx["rv"], "abs")})
    # VIX
    v, age = take(raw["vix"].get(day, []))
    row["v_st"] = "OK" if v is not None else age
    if v is not None:
        row.update({"vix": v["vix"], "vix_prev_pct": delta(v["vix"], cx["vix_prev"], "pct")})
    # futures: the official class of the last two completed sessions, basis, one-minute bars
    row.update(cx["fut"])
    ba, age = take(raw["basis"].get((day, cx["basis_near"]), [])) if cx["basis_near"] else (None, "MISSING")
    row.update({"ba_st": "OK" if ba is not None else age, "basis": ba["b"] if ba is not None else None})
    if raw["bars"] is None:
        row["fm_st"] = "NOT READABLE"
    elif len(cx["contracts"]) < 2:
        row["fm_st"] = "MISSING"
    else:
        near, _ = take(raw["bars"].get((day, cx["contracts"][0]), []), timedelta(minutes=5))
        legs = [take(raw["bars"].get((day, e), []), DAY_LONG)[0] for e in cx["contracts"][:2]]
        row["fm_st"] = "OK" if near is not None and None not in legs else "MISSING"
        if row["fm_st"] == "OK":
            row.update({"fm_px": near["px"], "fm_oi": sum(x["oi"] for x in legs)})
    # breadth
    if raw["breadth"] is None:
        row["br_st"] = "NOT READABLE"
    else:
        br, age = take(raw["breadth"].get(day, []))
        row["br_st"] = "OK" if br is not None else age
        if br is not None:
            row.update({"br_net": br["net"], "br_score": br["score"], "br_regime": br["regime"]})
    row["known_max"] = max(used).isoformat() if used else None
    return row


CHANGES = (("g_rs", "abs", None), ("g_peak", "abs", None), ("op_put", "abs", None), ("op_call", "abs", None),
           ("op_put_oi", "pct", "op_put"), ("op_call_oi", "pct", "op_call"), ("oi_put_band", "pct", None), ("oi_call_band", "pct", None),
           ("pw", "abs", None), ("cw", "abs", None), ("pin", "abs", None), ("pw_oi", "pct", "pw"), ("cw_oi", "pct", "cw"),
           ("flip_dist_u", "abs", None), ("atm_iv", "abs", None), ("vix", "pct", None), ("basis", "abs", None),
           ("fm_px", "pct", None), ("fm_oi", "pct", None), ("br_net", "abs", None))


def table(raw: dict) -> list:
    """Every session of the window, 71 rows each, with the changes added from the rows themselves."""
    out, prev_last = [], None
    for day in raw["days"]:
        cx = day_context(raw, day)
        rows = [moment(raw, day, T, cx) for T in grid(day, raw["IST"])]
        for key, kind, same in CHANGES:
            add_changes(rows, prev_last, key, kind, same)
        add_held(rows, "pin", "pin_held")
        add_held(rows, "g_sign", "g_sign_held")
        for r in rows:
            for k in LOOKBACKS + ("open",):
                r[f"fm_class_{k}"] = quadrant(r.get(f"fm_px_d{k}"), r.get(f"fm_oi_d{k}"))
        out += rows
        prev_last = rows[-1]
    return out


def build(symbol: str, read=None, span=None, say=print) -> dict:
    import replay_situations as RS
    import run_x1_put_wall as X1
    lo, hi = span or (FROM, date.fromisoformat(X1.WINDOW_END[symbol]))
    raw = load(symbol, lo, hi, read or RS.psql_json, say)
    return {"symbol": symbol, "raw": raw, "rows": table(raw), "lo": lo, "hi": hi}


# ------------------------------------------------------------------ report (coverage only)
def mix(vals) -> str:
    c = Counter("none" if v is None else str(v) for v in vals)
    return ", ".join(f"{k} {n:,}" for k, n in sorted(c.items(), key=lambda kv: (-kv[1], kv[0])))


def spread(vals) -> str:
    xs = sorted(v for v in vals if v is not None)
    return "none" if not xs else f"n {len(xs):,}, median {median(xs):.2f}, 5th to 95th {xs[int(len(xs) * 0.05)]:.2f} to {xs[min(len(xs) - 1, int(len(xs) * 0.95))]:.2f}"


def ok_days(rows: list, key: str) -> str:
    days = sorted({r["day"] for r in rows if r.get(key) == "OK"})
    return f"read on {len(days)} sessions" + (f", {days[0]} to {days[-1]}" if days else "")


def have(rows: list, key: str) -> str:
    n = sum(1 for r in rows if r.get(key) is not None)
    return f"{n:,} of {len(rows):,} ({100 * n / len(rows):.0f} %)" if rows else "no rows"


def report(res: dict) -> list:
    rows, raw, sym = res["rows"], res["raw"], res["symbol"]
    days = sorted({r["day"] for r in rows})
    L = [f"\n===== {sym} =====",
         f"sessions {len(days)}, {days[0] if days else '-'} to {days[-1] if days else '-'}; rows {len(rows):,}; on registered defect days {sum(1 for r in rows if r['defect']):,}; "
         f"on open-interest defect days {sum(1 for r in rows if r['oi_defect']):,}; on an expiry day {sum(1 for r in rows if r['expiry_day']):,}",
         "sessions by sessions left to expiry: " + ", ".join(f"{k} left: {n}" for k, n in sorted(Counter(r["left"] for r in rows if r["hm"] == "09:20").items())),
         "", "THE INDEX", f"  price known: {have(rows, 'spot')}; unit (previous official VIX close): {have(rows, 'unit')}",
         f"  move since the open, units: {spread(r.get('ret_open_u') for r in rows)}",
         f"  range so far, units: {spread(r.get('range_u') for r in rows)}",
         f"  first 45 minutes: {mix(r['f45'] for r in rows if r['hm'] == '10:00')}",
         f"  five-session return formed: {have(rows, 'ret_5d_pct')}; place in the 10-session range: {have(rows, 'range_pos_10d')}; realised volatility: {have(rows, 'rv')}",
         "", "GAMMA (V2)", f"  status: {mix(r['g_st'] for r in rows)}; {ok_days(rows, 'g_st')}", f"  age, minutes: {mix(r.get('g_age') for r in rows if r['g_st'] == 'OK')}",
         f"  sign: {mix(r.get('g_sign') for r in rows if r['g_st'] == 'OK')}",
         f"  net against gross, signed: {spread(r.get('g_rs') for r in rows)}",
         f"  top strike's share of gross: {spread(r.get('g_top') for r in rows)}",
         f"  change of net against gross over 30 minutes formed: {have(rows, 'g_rs_d30')}; since the previous session: {have(rows, 'g_rs_dprev')}",
         "", "LARGEST OPEN-INTEREST STRIKES WITHIN 5 % (from the V2 rows; not the Board's walls)",
         f"  formed: {have(rows, 'op_put')}; put strike below the index, units: {spread(r.get('op_put_dist_u') for r in rows)}; call strike above, units: {spread(r.get('op_call_dist_u') for r in rows)}",
         f"  open interest at the same put strike over 30 minutes, %: {spread(r.get('op_put_oi_d30') for r in rows)}",
         "", "THE BOARD'S WALLS, PIN AND FLIP", f"  first Board row: {raw['board_from']}; status: {mix(r['b_st'] for r in rows)}; {ok_days(rows, 'b_st')}",
         f"  put wall below the index, units: {spread(r.get('pw_dist_u') for r in rows)}; call wall above, units: {spread(r.get('cw_dist_u') for r in rows)}",
         f"  corridor width, units: {spread(r.get('corr_w_u') for r in rows)}; place inside it (0 put wall, 1 call wall): {spread(r.get('corr_pos') for r in rows)}",
         f"  open interest at the put wall formed: {have(rows, 'pw_oi')}; at the call wall: {have(rows, 'cw_oi')}; its 30-minute change formed: {have(rows, 'pw_oi_d30')} and {have(rows, 'cw_oi_d30')}",
         f"  pin held, readings in a row: {spread(r.get('pin_held') for r in rows if r['b_st'] == 'OK')}"]
    both = [r for r in rows if r.get("pw") is not None and r.get("op_put") is not None]
    L += [f"  the Board's put wall is the largest put open-interest strike at {sum(1 for r in both if r['pw'] == r['op_put']):,} of {len(both):,} rows where both exist; "
          f"call side {sum(1 for r in both if r.get('cw') == r.get('op_call')):,}",
          "", "PREMIUM", f"  status: {mix(r['p_st'] for r in rows)}; {ok_days(rows, 'p_st')}", f"  age, minutes: {mix(r.get('p_age') for r in rows if r['p_st'] == 'OK')}", f"  expected move to expiry, units: {spread(r.get('em_u') for r in rows)}",
          f"  implied less realised volatility: {spread(r.get('iv_less_rv') for r in rows)}",
          "", "VIX", f"  status: {mix(r['v_st'] for r in rows)}; {ok_days(rows, 'v_st')}; against the previous close, %: {spread(r.get('vix_prev_pct') for r in rows)}",
          "", "FUTURES", f"  official class of the last two sessions: {mix(r['fut_state'] for r in rows if r['hm'] == '09:20')}",
          f"  basis: {mix(r['ba_st'] for r in rows)}; {ok_days(rows, 'ba_st')}",
          f"  one-minute bars: {raw['bars_note']}; status: {mix(r['fm_st'] for r in rows)}; {ok_days(rows, 'fm_st')}",
          f"  30-minute class: {mix(r.get('fm_class_30') for r in rows if r['fm_st'] == 'OK')}",
          "", "BREADTH", f"  status: {mix(r['br_st'] for r in rows)}; {ok_days(rows, 'br_st')}; regime: {mix(r.get('br_regime') for r in rows if r['br_st'] == 'OK')}",
          "", "TAPE", "  not read in this build"]
    for name, n in sorted(raw["counts"].items()):
        L.append(f"note: {name}: {n:,}")
    return L


def evidence(res: dict) -> str:
    head = {"version": VERSION, "symbol": res["symbol"], "from": res["lo"].isoformat(), "to_exclusive": res["hi"].isoformat(), "rows": len(res["rows"])}
    return "\n".join([json.dumps(head, sort_keys=True)] + [json.dumps(r, sort_keys=True) for r in res["rows"]]) + "\n"


def checks(res: dict) -> list:
    rows, raw = res["rows"], res["raw"]
    per_day = Counter(r["day"] for r in rows)
    T = lambda r: datetime.combine(date.fromisoformat(r["day"]), time.fromisoformat(r["hm"]), raw["IST"])    # noqa: E731
    return [("every session has 71 rows", bool(rows) and set(per_day.values()) == {71}),
            ("no row on or after the window end", all(date.fromisoformat(r["day"]) < res["hi"] for r in rows)),
            ("no reading used is stamped or stored after its moment", all(r["known_max"] is None or datetime.fromisoformat(r["known_max"]) <= T(r) for r in rows)),
            ("no field is named for what followed", not any(w in k for r in rows[:71] for k in r for w in FORBIDDEN)),
            ("a reading that is not OK carries no value", all(
                (r["g_st"] == "OK" or r.get("g_rs") is None) and (r["b_st"] == "OK" or r.get("pw") is None)
                and (r["p_st"] == "OK" or r.get("atm_iv") is None) and (r["br_st"] == "OK" or r.get("br_net") is None) for r in rows))]


def main() -> int:
    import replay_situations as RS
    text = os.path.join(ENGINE, "docs", "research", "s110", DEFINITION)
    got = hashlib.sha256(open(text, "rb").read()).hexdigest()
    print(f"{VERSION}; design sha256 {'matches' if got == DEFINITION_SHA256 else 'DOES NOT MATCH'}; evidence only, no outcome read")
    if got != DEFINITION_SHA256:
        return 1
    out = os.path.join(ENGINE, "runtime", "read2")
    os.makedirs(out, exist_ok=True)
    ok = True
    for sym in ("NIFTY", "SENSEX"):
        res = build(sym, patient(RS.psql_json), say=lambda m: print(m, flush=True))
        print("\n".join(report(res)), flush=True)
        for name, good in checks(res):
            ok &= good
            print(f"check: {name}: {'YES' if good else 'NO'}")
        body = evidence(res)
        with open(os.path.join(out, f"READ2-S1-{sym}.jsonl"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(body)
        print(f"written runtime/read2/READ2-S1-{sym}.jsonl sha256 {hashlib.sha256(body.encode('utf-8')).hexdigest()}", flush=True)
    try:
        import resource
        print(f"peak memory {resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024} MB")
    except ImportError:
        pass
    print(f"\nchecks: {'ALL YES' if ok else 'NOT ALL YES'}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
