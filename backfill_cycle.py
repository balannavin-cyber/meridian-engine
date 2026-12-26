#!/usr/bin/env python3
"""backfill_cycle.py -- standing backfill for one trading day's cycle products (S110, operator approval
2026-12-07 18:48 IST). Runbook: docs/runbooks/runbook_backfill_cycle.md.

STAGE 3 (this file, first build): gex_cycle_history rows that are MISSING for runs whose gamma_metrics row
exists. The production writer (write_gex_cycle_history_local.py) reads six views that only ever hold the
NEWEST run (v_gex_strike_rank, v_gex_concentration, v_gex_max_pain, v_gex_pin_maxpain, v_gex_strike_walls,
v_gex_repriced_flip; v_gex_pin_maxpain also reads v_gex_strike_pin_zone). Run after the fact it would write
rows with empty walls, rank and pin -- wrong rows that look real. So this tool:

  1. reads each view's LIVE text from the database (pg_get_viewdef) at every run -- never a stored copy;
  2. replaces only its "newest run" block with one named run (and, in v_gex_max_pain, now() with the moment
     the row would have been written); every other line of the view is used as it is;
  3. runs the UNCHANGED writer's build_row with those run-scoped reads (read-only, as merdian_ro via
     bin/roq.sh);
  4. --prove: rebuilds every row that ALREADY exists for that day and symbol and compares it with the stored
     row, column by column. Prints counts only (safe on a Q1-R reserved day). Any mismatch: NOT PROVEN;
  5. --apply: proves first, then writes only the missing rows, marked writer_version '<live>+backfill_cycle'.

If a view's newest-run block cannot be found exactly once, the tool refuses: the view changed, and the
scoping must be re-checked rather than guessed.

Usage (from ~/meridian-engine, outside market hours, under ulimit -v):
  python3 backfill_cycle.py history --day 2026-12-07 --symbol SENSEX --check
  python3 backfill_cycle.py history --day 2026-12-07 --symbol SENSEX --prove
  python3 backfill_cycle.py history --day 2026-12-07 --symbol SENSEX --apply
"""
from __future__ import annotations

import argparse
import json
import os
import re
import statistics
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from typing import Any, Optional

ENGINE = os.path.dirname(os.path.abspath(__file__))
TOOL = "backfill_cycle"
IST_OFFSET = timedelta(hours=5, minutes=30)

GEX_VIEWS = ("v_gex_strike_rank", "v_gex_concentration", "v_gex_max_pain", "v_gex_strike_walls",
             "v_gex_strike_pin_zone", "v_gex_pin_maxpain")
ALL_VIEWS = GEX_VIEWS + ("v_gex_repriced_flip",)
# snapshot_age_min is round(minutes, 1) of now() - ts: a rebuild cannot know the exact second the original
# read ran, only the row's created_at (a second or two later). One rounding step either way is allowed.
AGE_TOL = 0.11


# ------------------------------------------------------------------ scoping (pure functions; tested offline)
def _replace_block(text: str, start: str, end: str, new_block: str, name: str) -> str:
    """Replace text[start .. end) with new_block; start and end must each occur exactly once."""
    for anchor in (start, end):
        n = text.count(anchor)
        if n != 1:
            raise RuntimeError(f"{name}: anchor {anchor!r} found {n} times (expected 1); view changed, refusing")
    i, j = text.index(start), text.index(end)
    if j < i:
        raise RuntimeError(f"{name}: anchors out of order; refusing")
    return text[:i] + new_block + text[j:]


def scope_gex_view(name: str, text: str, symbol: str, run_id: str, now_iso: Optional[str]) -> str:
    """The view's SQL with its newest-run block replaced by ONE run (and now() by now_iso in max pain)."""
    _check_literal(symbol); _check_literal(run_id)
    text = _body(text)
    block = ("latest_run AS (\n         SELECT DISTINCT g.symbol, g.run_id, g.ts\n"
             "           FROM gex_strike_snapshots g\n"
             f"          WHERE g.symbol = '{symbol}' AND g.run_id::text = '{run_id}'\n")
    out = _replace_block(text, "latest_run AS (", "        ), scoped AS (", block, name)
    if name == "v_gex_max_pain":
        if now_iso is None:
            raise RuntimeError("v_gex_max_pain needs now_iso")
        _check_literal(now_iso)
        n = out.count("now()")
        if n != 2:
            raise RuntimeError(f"v_gex_max_pain: now() found {n} times (expected 2); view changed, refusing")
        out = out.replace("now()", f"'{now_iso}'::timestamptz")
    elif "now()" in out:
        raise RuntimeError(f"{name}: unexpected now(); view changed, refusing")
    return out


def scope_pin_maxpain(text: str, mp_sql: str, pz_sql: str, w_sql: str) -> str:
    """v_gex_pin_maxpain with its newest-run block scoped AND its three view reads replaced by scoped SQL."""
    out = text
    for ref, sub in (("FROM v_gex_max_pain mp", f"FROM ({mp_sql}) mp"),
                     ("JOIN v_gex_strike_pin_zone pz", f"JOIN ({pz_sql}) pz"),
                     ("JOIN v_gex_strike_walls w", f"JOIN ({w_sql}) w")):
        n = out.count(ref)
        if n != 1:
            raise RuntimeError(f"v_gex_pin_maxpain: {ref!r} found {n} times (expected 1); refusing")
        out = out.replace(ref, sub)
    return out


def scope_repriced_flip(text: str, symbol: str, chain_ts: str) -> str:
    _check_literal(symbol); _check_literal(chain_ts)
    text = _body(text)
    block = (f"latest AS (\n         SELECT '{symbol}'::text AS symbol, '{chain_ts}'::timestamptz AS latest_ts\n")
    out = _replace_block(text, "latest AS (", "        ), front AS (", block, "v_gex_repriced_flip")
    if "now()" in out:
        raise RuntimeError("v_gex_repriced_flip: unexpected now(); refusing")
    return out


def _body(text: str) -> str:
    """pg_get_viewdef ends with ';' -- not allowed inside a subquery."""
    t = text.rstrip()
    return t[:-1].rstrip() if t.endswith(";") else t


def _check_literal(s: str) -> None:
    if not re.fullmatch(r"[A-Za-z0-9:+\-. T]+", s or ""):
        raise RuntimeError(f"refusing literal {s!r}")


# ------------------------------------------------------------------ database
def psql_json(sql: str) -> list[dict[str, Any]]:
    """Run one SELECT through bin/roq.sh (merdian_ro, read-only) and return its rows as JSON objects.
    Numbers come back as JSON numbers, as from PostgREST; timestamps are compared as instants."""
    # jsonb_agg prints the whole result on ONE line (json_agg breaks lines between rows)
    script = "\\a\n\\t on\n" + f"SELECT coalesce(jsonb_agg(t), '[]'::jsonb) FROM (\n{sql}\n) t;\n"
    p = subprocess.run([os.path.join(ENGINE, "bin", "roq.sh")], input=script, capture_output=True,
                       text=True, cwd=ENGINE, timeout=300)
    out = p.stdout.strip()
    if p.returncode != 0 or not out:
        raise RuntimeError(f"roq.sh rc={p.returncode}: {(p.stderr or '')[-400:]}")
    lines = [l for l in out.splitlines() if l.strip()]
    if len(lines) != 1:
        raise RuntimeError(f"roq.sh returned {len(lines)} non-empty lines, expected 1")
    return json.loads(lines[0])


def live_view_defs() -> dict[str, str]:
    names = ",".join(f"'{v}'" for v in ALL_VIEWS)
    rows = psql_json("SELECT c.relname AS name, pg_get_viewdef(c.oid, true) AS def FROM pg_class c "
                     "JOIN pg_namespace n ON n.oid = c.relnamespace "
                     f"WHERE n.nspname = 'public' AND c.relname IN ({names})")
    defs = {r["name"]: r["def"] for r in rows}
    missing = set(ALL_VIEWS) - set(defs)
    if missing:
        raise RuntimeError(f"views not found: {sorted(missing)}")
    return defs


# ------------------------------------------------------------------ run-scoped reads for the writer
class Scoped:
    def __init__(self, defs: dict[str, str]):
        self.defs = defs
        self.ctx: dict[str, Any] = {}

    def set_run(self, symbol: str, run_id: str, chain_ts: Optional[str], now_iso: str) -> None:
        self.ctx = {"symbol": symbol, "run_id": run_id, "chain_ts": chain_ts, "now": now_iso}

    def _sql(self, view: str) -> str:
        c = self.ctx
        if view == "v_gex_pin_maxpain":
            sub = {v: scope_gex_view(v, self.defs[v], c["symbol"], c["run_id"], c["now"])
                   for v in ("v_gex_max_pain", "v_gex_strike_pin_zone", "v_gex_strike_walls")}
            base = scope_gex_view(view, self.defs[view], c["symbol"], c["run_id"], c["now"])
            return scope_pin_maxpain(base, sub["v_gex_max_pain"], sub["v_gex_strike_pin_zone"],
                                     sub["v_gex_strike_walls"])
        return scope_gex_view(view, self.defs[view], c["symbol"], c["run_id"], c["now"])

    def rows(self, view: str, cols: str, run_id: str, symbol: str, expiry_date: str,
             order: Optional[str] = None) -> list[dict[str, Any]]:
        if run_id != self.ctx.get("run_id") or symbol != self.ctx.get("symbol"):
            raise RuntimeError(f"scoped read for {symbol}/{run_id} outside the set run {self.ctx}")
        _check_literal(str(expiry_date))
        sql = (f"SELECT {cols} FROM (\n{self._sql(view)}\n) v WHERE v.run_id::text = '{run_id}' "
               f"AND v.symbol = '{symbol}' AND v.expiry_date = '{expiry_date}'::date"
               + (f" ORDER BY {order}" if order else ""))
        return psql_json(sql)

    def repriced_flip(self, symbol: str) -> Optional[dict[str, Any]]:
        c = self.ctx
        if symbol != c.get("symbol"):
            raise RuntimeError("repriced flip read for a symbol outside the set run")
        if not c.get("chain_ts"):
            return None
        sql = (f"SELECT ts, spot, front_expiry, flip, status FROM (\n"
               f"{scope_repriced_flip(self.defs['v_gex_repriced_flip'], symbol, c['chain_ts'])}\n) v "
               f"WHERE v.symbol = '{symbol}' ORDER BY v.ts DESC LIMIT 1")
        r = psql_json(sql)
        return r[0] if r else None


class _SpotAsOf:
    """The writer's Supabase client, except that every read of market_spot_snapshots also requires
    created_at <= the row's read time (sc.ctx["now"]: an existing row's own created_at; for a missing row its ts
    plus the day's median write lag). FIX1 (26 Dec, engine ruling): a spot row inserted after the cycle was written
    (the 08:50 IST CAS-close reconciler stamps the previous session's 15:29 bar) must not count toward that
    cycle's session_gate_ticks, so the rebuild sees the count the writer saw. Every other table passes through."""

    TABLE = "market_spot_snapshots"

    def __init__(self, client, asof):
        self._c, self._asof = client, asof

    def table(self, name: str):
        t = self._c.table(name)
        if name != self.TABLE:
            return t
        asof = self._asof()
        if not asof:
            raise RuntimeError("point-in-time spot read without a read time; refusing")

        class _T:
            def select(_self, *a, **k):
                return t.select(*a, **k).lte("created_at", asof)
        return _T()

    def __getattr__(self, name):
        return getattr(self._c, name)


def install(w, sc: Scoped) -> None:
    """Point the writer's six view reads at the run-scoped SQL, and its spot reads at the row's read time.
    Everything else in the writer is unchanged."""
    if not isinstance(w.SUPABASE, _SpotAsOf):
        w.SUPABASE = _SpotAsOf(w.SUPABASE, lambda: sc.ctx.get("now"))
    _gate = getattr(w, "_fix1_session_gate", None) or w.session_gate
    w._fix1_session_gate = _gate

    def session_gate_asof(symbol, ist_day, ts_iso):
        # the writer caches by (symbol, ts) only; the same ts read at two read times must not share an answer
        w._GATE_CACHE.pop((symbol, ts_iso), None)
        return _gate(symbol, ist_day, ts_iso)
    w.session_gate = session_gate_asof
    w.fetch_rank_rows = lambda run_id, symbol, exp: sc.rows(
        "v_gex_strike_rank", "strike_rank,strike,gex_cr,share_of_abs,cum_share_of_abs,n_ranked,n_strikes",
        run_id, symbol, exp, order="strike_rank")
    one = lambda view, cols: (lambda run_id, symbol, exp: (sc.rows(view, cols, run_id, symbol, exp) or [None])[0])
    w.fetch_concentration = one("v_gex_concentration", "hhi_net,hhi_call,hhi_put")
    w.fetch_max_pain = one("v_gex_max_pain", "max_pain_strike,snapshot_age_min,is_fresh")
    w.fetch_pin_maxpain = one("v_gex_pin_maxpain", "snapshot_age_min,is_fresh")
    w.fetch_walls = one("v_gex_strike_walls", "call_wall,put_wall,window_kind,move_status,move_to_stop_points")
    w.fetch_repriced_flip = sc.repriced_flip


# ------------------------------------------------------------------ comparison
def _num(x):
    if isinstance(x, bool) or x is None:
        return None
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def _ts(x):
    try:
        s = str(x).replace("Z", "+00:00")
        m = re.match(r"^(.*[T ]\d\d:\d\d:\d\d)(?:\.(\d+))?(.*)$", s)
        return datetime.fromisoformat(m.group(1) + "." + (m.group(2) or "0").ljust(6, "0")[:6] + m.group(3))
    except Exception:
        return None


def same(col: str, built, stored) -> bool:
    if built is None or stored is None:
        return built is None and stored is None
    if isinstance(built, bool) or isinstance(stored, bool):
        return built is stored or str(built).lower() == str(stored).lower()
    if col == "snapshot_age_min":
        a, b = _num(built), _num(stored)
        return a is not None and b is not None and abs(a - b) <= AGE_TOL
    a, b = _num(built), _num(stored)
    if a is not None and b is not None:
        return a == b or abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    ta, tb = _ts(built), _ts(stored)
    if ta is not None and tb is not None and ("T" in str(built) or ":" in str(built)):
        return ta == tb
    return str(built) == str(stored)


# ------------------------------------------------------------------ the stage
LOW_TICKS = 1  # the writer's gate: 0 ticks -> PRE_TICK, 1 tick -> one distinct spot -> FROZEN (session_gate)


def low_tick(h: dict[str, Any]) -> bool:
    """True when the writer stamped the row with one spot tick or none (stored session_gate_ticks <= 1). Such a
    row's gate state, and the held-cycle and pin-state columns derived from it, are provisional at write time and
    rewritten by the end-of-day session reconciler, so a rebuild cannot reproduce them as stored."""
    t = h.get("session_gate_ticks")
    if t is None:
        raise ValueError(f"row {h.get('ts')} has no stored session_gate_ticks; cannot decide whether to compare it")
    return int(t) <= LOW_TICKS


def proof_rows(hist: list[dict[str, Any]], stride: int, from_hhmm: Optional[str],
               skip_low_ticks: bool = False) -> list[dict[str, Any]]:
    """The existing rows the proof compares: those at or after from_hhmm (IST, "HH:MM"; None = all), less the
    low-tick rows when skip_low_ticks (decided per row from the stored tick count, never by a clock), then every
    stride-th of them. FIX1 (26 Dec): rows written before a later change to their inputs (the end-of-day session
    reconciler's verdicts; a calendar row corrected during the day) cannot be rebuilt as stored; the rows left out
    are counted in the output."""
    if skip_low_ticks:
        hist = [h for h in hist if not low_tick(h)]
    if from_hhmm is not None:
        if not re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", from_hhmm):
            raise ValueError(f"--proof-from must be HH:MM, got {from_hhmm!r}")
        hh, mm = int(from_hhmm[:2]), int(from_hhmm[3:])
        hist = [h for h in hist
                if ((t := _ts(h["ts"]).astimezone(timezone.utc) + IST_OFFSET).hour, t.minute) >= (hh, mm)]
    return hist[::max(1, stride)]


def _day_bounds(day: date) -> tuple[str, str]:
    lo = datetime(day.year, day.month, day.day, tzinfo=timezone.utc) - IST_OFFSET
    return lo.isoformat(), (lo + timedelta(days=1)).isoformat()


def stage_history(args) -> int:
    global AGE_TOL
    AGE_TOL = args.age_tolerance
    sys.path.insert(0, ENGINE)
    os.chdir(ENGINE)
    import write_gex_cycle_history_local as w  # the production writer, unchanged
    from core.trading_calendar_gate import previous_trading_day

    day = date.fromisoformat(args.day)
    now_ist = datetime.now(timezone.utc) + IST_OFFSET
    if args.mode != "check" and now_ist.weekday() < 5 and (8, 30) <= (now_ist.hour, now_ist.minute) <= (15, 50):
        print("refused: not in market hours (08:30-15:50 IST on a weekday)")
        return 2
    lo, hi = _day_bounds(day)
    sb = w.SUPABASE

    gm = w._rows(sb.table("gamma_metrics").select("symbol,expiry_date,ts,run_id")
                 .eq("symbol", args.symbol).gte("ts", lo).lt("ts", hi).order("ts").limit(1000).execute())
    hist = w._rows(sb.table(w.TARGET_TABLE).select("*")
                   .eq("symbol", args.symbol).gte("ts", lo).lt("ts", hi).order("ts").limit(1000).execute())
    have = {(h["symbol"], str(h["expiry_date"]), _ts(h["ts"])) for h in hist}
    runs = sorted({g["run_id"] for g in gm})
    missing_legs = [g for g in gm if (g["symbol"], str(g["expiry_date"]), _ts(g["ts"])) not in have]
    missing_runs = sorted({g["run_id"] for g in missing_legs}, key=lambda r: min(_ts(g["ts"]) for g in gm if g["run_id"] == r))
    lags = [(_ts(h["created_at"]) - _ts(h["ts"])).total_seconds() for h in hist if h.get("created_at")]
    lag_s = statistics.median(lags) if lags else None
    print(f"day={day} symbol={args.symbol} gamma_runs={len(runs)} history_rows={len(hist)} "
          f"missing_legs={len(missing_legs)} median_write_lag_s={None if lag_s is None else round(lag_s, 1)}")
    for r in missing_runs:
        t = min(_ts(g["ts"]) for g in gm if g["run_id"] == r)
        print(f"  missing run={r[:8]} ts_ist={(t + IST_OFFSET).strftime('%H:%M:%S')}")

    defs = live_view_defs()
    sc = Scoped(defs)
    # every anchor must resolve before anything else happens
    probe_run = runs[0] if runs else "00000000-0000-0000-0000-000000000000"
    sc.set_run(args.symbol, probe_run, "2000-01-01T00:00:00+00:00", "2000-01-01T00:00:00+00:00")
    for v in GEX_VIEWS:
        sc._sql(v)
    scope_repriced_flip(defs["v_gex_repriced_flip"], args.symbol, "2000-01-01T00:00:00+00:00")
    print(f"scoping: all {len(ALL_VIEWS)} live views resolved")
    install(w, sc)

    # read-only role, privileges and timing: every scoped read once, on the newest existing row (counts only)
    if hist:
        h0 = hist[-1]
        sc.set_run(args.symbol, h0["run_id"], w.fetch_chain_ts(h0["run_id"], args.symbol), str(h0.get("created_at")))
        for v, cols in (("v_gex_strike_rank", "strike_rank"), ("v_gex_concentration", "hhi_net"),
                        ("v_gex_max_pain", "max_pain_strike"), ("v_gex_strike_walls", "call_wall"),
                        ("v_gex_pin_maxpain", "is_fresh")):
            n = len(sc.rows(v, cols, h0["run_id"], args.symbol, str(h0["expiry_date"])))
            print(f"  read {v}: rows={n}")
        print(f"  read v_gex_repriced_flip: rows={0 if sc.repriced_flip(args.symbol) is None else 1}")
    if args.mode == "check":
        print("CHECK OK")
        return 0

    try:
        _, prov = previous_trading_day(day.isoformat())
        calendar_healthy = not str(prov).startswith("fail-open")
    except Exception:
        calendar_healthy = False

    def build(run_id: str, now_iso: str) -> list[dict[str, Any]]:
        legs = [l for l in w.fetch_legs(run_id) if l["symbol"] == args.symbol]
        sc.set_run(args.symbol, run_id, w.fetch_chain_ts(run_id, args.symbol), now_iso)
        return [w.build_row(l, calendar_healthy) for l in legs]

    # ---- proof on every existing row of the day for this symbol
    cols_bad: dict[str, int] = {}
    n_rows = n_bad_rows = 0
    by_key = {(h["symbol"], str(h["expiry_date"]), _ts(h["ts"])): h for h in hist}
    chosen = proof_rows(hist, args.proof_stride, args.proof_from, args.proof_skip_low_ticks)
    if args.proof_skip_low_ticks:
        low = [h for h in hist if low_tick(h)]
        span = ""
        if low:
            t0, t1 = ((_ts(x["ts"]).astimezone(timezone.utc) + IST_OFFSET).strftime("%H:%M") for x in (low[0], low[-1]))
            span = f", {t0} to {t1} IST"
        print(f"proof leaves out {len(low)} existing row(s) the writer stamped with one tick or none "
              f"(stored session_gate_ticks <= {LOW_TICKS}){span}")
    if args.proof_from is not None:
        n_before = len(proof_rows(hist, 1, None)) - len(proof_rows(hist, 1, args.proof_from))
        print(f"proof starts at {args.proof_from} IST: {n_before} existing row(s) before it not compared")
    for h in chosen:
        if not h.get("created_at"):
            raise RuntimeError("gex_cycle_history row without created_at; cannot set the read time")
        built = [b for b in build(h["run_id"], h["created_at"]) if str(b["expiry_date"]) == str(h["expiry_date"])]
        n_rows += 1
        if len(built) != 1:
            n_bad_rows += 1
            cols_bad["<row not rebuilt>"] = cols_bad.get("<row not rebuilt>", 0) + 1
            continue
        stored = by_key[(h["symbol"], str(h["expiry_date"]), _ts(h["ts"]))]
        bad = [c for c, v in built[0].items() if not same(c, v, stored.get(c))]
        if bad:
            n_bad_rows += 1
            # time and column names only (no value): safe to paste on a reserved day
            t_ist = (_ts(h["ts"]).astimezone(timezone.utc) + IST_OFFSET).strftime("%H:%M:%S")
            print(f"  row ts_ist={t_ist} differs: {','.join(sorted(bad))}")
            for c in bad:
                cols_bad[c] = cols_bad.get(c, 0) + 1
    print(f"proof: rows_compared={n_rows} of {len(hist)} rows_with_difference={n_bad_rows} "
          f"(snapshot_age_min tolerance {AGE_TOL}; every other column exact)")
    for c, n in sorted(cols_bad.items()):
        print(f"  differs: {c} on {n} row(s)")
    if n_bad_rows or n_rows == 0:
        print("NOT PROVEN: nothing written")
        return 1
    print("PROVEN")
    if args.mode == "prove":
        return 0

    # ---- apply: only the missing rows, oldest first
    if lag_s is None:
        print("no existing row to take the write lag from; refusing")
        return 1
    to_write = []
    for r in missing_runs:
        t = min(_ts(g["ts"]) for g in gm if g["run_id"] == r)
        for b in build(r, (t + timedelta(seconds=lag_s)).isoformat()):
            if (b["symbol"], str(b["expiry_date"]), _ts(b["ts"])) in have:
                continue
            b["writer_version"] = f"{b['writer_version']}+{TOOL}"
            to_write.append(b)
    if len(to_write) != len(missing_legs):
        print(f"built {len(to_write)} rows for {len(missing_legs)} missing legs; refusing")
        return 1
    # re-read just before writing: a row that appeared meanwhile is never overwritten
    again = w._rows(sb.table(w.TARGET_TABLE).select("symbol,expiry_date,ts")
                    .eq("symbol", args.symbol).gte("ts", lo).lt("ts", hi).limit(1000).execute())
    now_have = {(a["symbol"], str(a["expiry_date"]), _ts(a["ts"])) for a in again}
    if any((b["symbol"], str(b["expiry_date"]), _ts(b["ts"])) in now_have for b in to_write):
        print("a target row appeared since the proof; refusing")
        return 1
    sb.table(w.TARGET_TABLE).upsert(to_write, on_conflict="symbol,expiry_date,ts").execute()  # the writer's own call
    after = w._rows(sb.table(w.TARGET_TABLE).select("ts,writer_version")
                    .eq("symbol", args.symbol).gte("ts", lo).lt("ts", hi).limit(1000).execute())
    n_bf = sum(1 for a in after if str(a.get("writer_version", "")).endswith(f"+{TOOL}"))
    print(f"written={len(to_write)} history_rows_now={len(after)} backfilled_rows_on_day={n_bf}")
    print("DONE")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="stage", required=True)
    h = sub.add_parser("history", help="stage 3: missing gex_cycle_history rows")
    h.add_argument("--day", required=True)
    h.add_argument("--symbol", required=True, choices=["NIFTY", "SENSEX"])
    g = h.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", dest="mode", action="store_const", const="check")
    g.add_argument("--prove", dest="mode", action="store_const", const="prove")
    g.add_argument("--apply", dest="mode", action="store_const", const="apply")
    h.add_argument("--proof-stride", type=int, default=1, help="compare every Nth existing row (default 1: all)")
    h.add_argument("--proof-from", default=None, metavar="HH:MM",
                   help="compare only existing rows at or after this IST time (default: all); the rows before it "
                        "are counted in the output")
    h.add_argument("--proof-skip-low-ticks", action="store_true",
                   help="leave out of the proof every existing row whose stored session_gate_ticks is 0 or 1 (the "
                        "writer's provisional gate, rewritten by the end-of-day reconciler); decided per row, counted "
                        "in the output; refuses a row with no stored tick count")
    h.add_argument("--age-tolerance", type=float, default=AGE_TOL,
                   help="allowed snapshot_age_min difference in the proof (default 0.11; S110 ruling: 0.21, "
                        "because the writer reads its views up to ~12 s before it writes the row)")
    args = ap.parse_args()
    return stage_history(args)


if __name__ == "__main__":
    sys.exit(main())
