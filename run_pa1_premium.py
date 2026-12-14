#!/usr/bin/env python3
"""run_pa1_premium.py: read PA-1, premium adequacy by entry point and strike method. Read-only. NO OUTCOMES.

Strategy Architecture v1.4 with amendment A1 (frozen by the operator 2026-12-14 07:18 IST), section 7, step PA-1.
Registered before the first run in claude/meridian_trade_experiment_register (2026-12-14).

    ( ulimit -v 700000; python3 run_pa1_premium.py --symbol NIFTY )

Question: how is  credit / maximum loss  of a put credit spread distributed by sessions remaining after the entry
session (4, 3, 2, 1) and by strike method? The operator sets the minimum-credit floor from this, before any P&L run.

For each weekly cycle (run_x4_x3.cycles_of: unreserved, complete, closed days and frozen days removed) and each
entry session, ONE run is read: the earliest run of the first 5-minute grid point from 10:00 to 10:30 that has a
run. From that run alone:
  forward, own delta (merdian_compute.situations.ladder, model BLACK76-FWD-UNDISC-1), expected move;
  DIST-0.5 / DIST-1.0 / DIST-1.5   short = highest listed strike at or below spot x (1 - distance)
  DELTA-0.30 / -0.35 / -0.40       short = listed strike below spot whose absolute own put delta is nearest
  WALL                             short = highest listed strike strictly below the stored put wall (rule A-1 of
                                   run_x1_put_wall: the wall row must be stored by the run), only if spot > wall
  long = listed strike nearest short - 1 % of spot. credit = short bid - long ask. max loss = width - credit.

Rule 0a: no query reads a row later than 10:35 of an entry session (asserted by the tests at the reader). No
position is opened, managed or closed, and no later price is read, so no result exists to tune against.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections import Counter
from datetime import date, time, timedelta
from decimal import Decimal

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
import run_x4_x3 as X4  # noqa: E402
from merdian_compute.situations import harvest as H  # noqa: E402
from merdian_compute.situations import ladder as L  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "PA1-v1"
SESSIONS_LEFT = (4, 3, 2, 1)                       # sessions remaining AFTER the entry session; expiry day (0) is out
DISTANCES = (D("0.005"), D("0.01"), D("0.015"))
DELTAS = (0.30, 0.35, 0.40)
READ_UNTIL = time(10, 35)                          # exclusive upper bound of every chain read on an entry session
BINS = (D("0.05"), D("0.10"), D("0.15"), D("0.20"), D("0.30"))   # fixed before the run; credit / max loss


def entry_day(days: list, left: int):
    """The session with `left` sessions after it in the cycle (the expiry day is days[-1]), or None."""
    return days[-1 - left] if len(days) > left else None


def entry_run(symbol: str, day: date, expiry: str, read):
    """The decision run and its rows, or None. Only rows stamped before READ_UNTIL of `day` are asked for."""
    lo, hi = X1.ist(day, X1.ENTRY_AT).isoformat(), X1.ist(day, READ_UNTIL).isoformat()
    scope = f"symbol = '{symbol}' and expiry_date = '{expiry}' and ts >= '{lo}' and ts < '{hi}'"
    runs = read(f"select run_id::text as run_id, ts, max(spot) as spot from public.option_chain_snapshots where {scope} group by 1, 2")
    by_point = {}
    for r in sorted(runs, key=lambda r: RS.ts(r["ts"])):
        by_point.setdefault(RS.grid_point(RS.ts(r["ts"])), r)
    t = X1.ist(day, X1.ENTRY_AT)
    while t <= X1.ist(day, X1.ENTRY_UNTIL) and t not in by_point:
        t += timedelta(minutes=5)
    r = by_point.get(t)
    if r is None:
        return None
    rows = read("select strike, option_type, bid, ask, iv, delta from public.option_chain_snapshots "
                f"where {scope} and run_id = '{r['run_id']}'")
    return {"run_id": r["run_id"], "run_ts": RS.ts(r["ts"]), "cycle_ts": t, "spot": D(r["spot"]),
            "rows": {(D(x["strike"]), x["option_type"]): x for x in rows}}


def stop_ts(symbol: str, expiry: str, read):
    d = date.fromisoformat(expiry)
    s = read("select stop_time_ist::text as stop from public.expiry_contract_stop "
             f"where exchange = '{RS.EXCHANGE[symbol]}' and valid_from <= '{d}' and (valid_to is null or valid_to >= '{d}')")
    if len(s) != 1:
        raise SystemExit(f"expiry_contract_stop: {len(s)} rows for {d}")
    return X1.ist(d, time.fromisoformat(s[0]["stop"]))


def wall_known(symbol: str, expiry: str, day: date, known_by, read):
    """Rule A-1: the put wall of the latest OPEN row of `day` stored at or before the decision run. Bounded like the chain."""
    rows = read("select ts, created_at, put_wall_strike from public.gex_cycle_history "
                f"where symbol = '{symbol}' and expiry_date = '{expiry}' and session_gate_state = 'OPEN' "
                f"and ts >= '{X1.ist(day, time(9, 0)).isoformat()}' and ts < '{X1.ist(day, READ_UNTIL).isoformat()}'")
    known = [r for r in rows if RS.ts(r["created_at"]) <= known_by]
    if not known:
        return None
    w = max(known, key=lambda r: RS.ts(r["ts"]))["put_wall_strike"]
    return D(w) if w is not None else None


def candidates(run: dict, deltas: dict, wall) -> dict:
    """{method: (pick or None, reason)} from the decision run alone."""
    spot = run["spot"]
    puts = sorted(k for k, typ in run["rows"] if typ == "PE")
    out = {}
    for d in DISTANCES:
        p = H.pick_put_spread(puts, spot, spot * (1 - d), X1.WIDTH, strict=False)
        out[f"DIST-{d * 100:.1f}"] = (p, "OK" if p else "NO_STRIKE")
    for t in DELTAS:
        k = L.select_by_delta(deltas, t)
        p = H.pick_put_spread(puts, spot, k, X1.WIDTH, strict=False) if k is not None else None
        out[f"DELTA-{t:.2f}"] = (p, "OK" if p else ("NO_OWN_DELTA" if k is None else "NO_STRIKE"))
    if wall is None:
        out["WALL"] = (None, "NO_WALL_KNOWN")
    elif not spot > wall:
        out["WALL"] = (None, "SPOT_NOT_ABOVE_WALL")
    else:
        p = H.pick_put_spread(puts, spot, wall, X1.WIDTH, strict=True)
        out["WALL"] = (p, "OK" if p else "NO_STRIKE")
    return out


def run_entry(symbol: str, expiry: str, days: list, left: int, stop, read) -> dict:
    day = entry_day(days, left)
    out = {"symbol": symbol, "expiry": expiry, "sessions_left": left, "day": day, "status": "OK", "methods": {}}
    if day is None:
        out["status"] = "NO_SESSION"
        return out
    run = entry_run(symbol, day, expiry, read)
    if run is None:
        out["status"] = "NO_RUN_AT_ENTRY"
        return out
    fwd = L.forward(run["rows"], run["spot"])
    F = fwd["forward"] if fwd else None
    T = L.years_to(run["run_ts"], stop)
    deltas = L.put_deltas(run["rows"], F, T, run["spot"]) if F is not None else {}
    em = L.expected_move(run["rows"], F)
    wall = wall_known(symbol, expiry, day, run["run_ts"], read)
    out.update({"run_id": run["run_id"], "run_ts": run["run_ts"], "cycle_ts": run["cycle_ts"], "spot": run["spot"],
                "forward": F, "forward_strikes": fwd["strikes"] if fwd else None, "years": T, "expected_move": em,
                "wall": wall, "own_deltas": len(deltas), "model": L.MODEL})
    for name, (pick, why) in candidates(run, deltas, wall).items():
        m = {"status": why}
        if pick is not None:
            a = L.adequacy(pick, run["rows"])
            own = deltas.get(pick["short"])
            vend = run["rows"].get((pick["short"], "PE"), {}).get("delta")
            dist = run["spot"] - pick["short"]
            m = {"status": a["status"], "short": pick["short"], "long": pick["long"], "width": pick["width"],
                 "credit": a["credit"], "max_loss": a["max_loss"], "ratio": a["ratio"],
                 "own_delta": own["delta"] if own else None, "own_iv": own["iv"] if own else None,
                 "vendor_delta": abs(D(vend)) if vend is not None else None,
                 "distance_pct": dist / run["spot"] * 100, "distance_from_wall": (wall - pick["short"]) if wall is not None else None,
                 "distance_em": (dist / em) if em else None}
        out["methods"][name] = m
    return out


def quantiles(xs: list) -> dict:
    xs = sorted(xs)
    n = len(xs)

    def q(p):
        return xs[min(n - 1, int(p * (n - 1) + Decimal("0.5")))] if n else None
    return {"min": xs[0] if n else None, "q1": q(Decimal("0.25")), "median": q(Decimal("0.5")), "q3": q(Decimal("0.75")),
            "max": xs[-1] if n else None}


def summarise(entries: list) -> list:
    """One row per (sessions left, method): statuses, the ratio's five numbers, and counts in the fixed bins."""
    out = []
    for left in SESSIONS_LEFT:
        here = [e for e in entries if e["sessions_left"] == left]
        names = sorted({n for e in here for n in e["methods"]})
        for name in names:
            ms = [e["methods"][name] for e in here if name in e["methods"]]
            ok = [m for m in ms if m.get("ratio") is not None and m["status"] in ("OK", "NON_POSITIVE_CREDIT")]
            ratios = [m["ratio"] for m in ok]
            edges = (None,) + BINS + (None,)
            bins = [sum(1 for r in ratios if (edges[i] is None or r >= edges[i]) and (edges[i + 1] is None or r < edges[i + 1]))
                    for i in range(len(edges) - 1)]
            out.append({"sessions_left": left, "method": name, "entries": len(here), "priced": len(ok),
                        "status": dict(Counter(m["status"] for m in ms)), "ratio": quantiles(ratios), "bins": bins,
                        "median_own_delta": quantiles([D(str(round(m["own_delta"], 4))) for m in ok if m.get("own_delta") is not None])["median"],
                        "median_distance_pct": quantiles([m["distance_pct"] for m in ok])["median"]})
    return out


def jsonable(x):
    if isinstance(x, dict):
        return {str(k): jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [jsonable(v) for v in x]
    if isinstance(x, Decimal):
        return str(x)
    if hasattr(x, "isoformat"):
        return x.isoformat()
    return x


def pct(x) -> str:
    return "    -" if x is None else f"{x * 100:5.1f}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", required=True, choices=("NIFTY", "SENSEX"))
    ap.add_argument("--out", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    memo = {}

    def read(sql):
        if sql not in memo:
            memo[sql] = RS.psql_json(sql)
        return memo[sql]
    cycles, closed = X4.cycles_of(a.symbol, read)
    entries = []
    for expiry, days in cycles:
        stop = stop_ts(a.symbol, expiry, read)
        for left in SESSIONS_LEFT:
            entries.append(run_entry(a.symbol, expiry, days, left, stop, read))
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, f"PA1-{a.symbol}.jsonl")
    with open(path, "w", encoding="utf-8") as f:
        for e in entries:
            f.write(json.dumps(jsonable({"version": VERSION, **e})) + "\n")
    print(f"{VERSION} {a.symbol}: {len(cycles)} cycles, {len(entries)} entry points; closed days read: {closed}; file {path}")
    print("entry status:", dict(Counter(e["status"] for e in entries)))
    print("credit / maximum loss, in per cent. Bins: <5 | 5-10 | 10-15 | 15-20 | 20-30 | >=30")
    print(f"{'left':>4} {'method':<11} {'priced':>6}   {'min':>5} {'q1':>5} {'med':>5} {'q3':>5} {'max':>5}   bins                 med delta  med dist%  other")
    for s in summarise(entries):
        r = s["ratio"]
        other = {k: v for k, v in s["status"].items() if k != "OK"}
        md = "     -" if s["median_own_delta"] is None else f"{s['median_own_delta']:6.3f}"
        dd = "     -" if s["median_distance_pct"] is None else f"{s['median_distance_pct']:6.2f}"
        print(f"{s['sessions_left']:>4} {s['method']:<11} {s['priced']:>3}/{s['entries']:<2}   {pct(r['min'])} {pct(r['q1'])} {pct(r['median'])} "
              f"{pct(r['q3'])} {pct(r['max'])}   {' '.join(f'{b:>2}' for b in s['bins'])}    {md}     {dd}  {other or ''}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
