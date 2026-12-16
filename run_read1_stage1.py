#!/usr/bin/env python3
"""READ-1 stage 1: does a reading separate what the market did next? Movement only; no option is priced.

S110_READ1. Frozen text READ-1 v1.1; the list of tests is register addendum 18 (written before the first run).
Reads the stage-0 observation file and the 1-minute spot path (read-only, bin/roq.sh). The spot read stops before the
index's first Q1-R reserved day, so an observation on the last free day has no next-session outcome.

Usage:  python3 run_read1_stage1.py --symbol NIFTY --window explore
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date, time, timedelta

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
import run_read1_stage0 as S0  # noqa: E402
from merdian_compute.situations import readsheet as R  # noqa: E402
from merdian_compute.situations import readtest as T  # noqa: E402

VERSION = "READ1-S1-v1"
BENCH = {k: R.STATES[k] for k in ("B_RET5", "B_PREV", "B_VOL")}
# reading -> outcomes, the first being the primary one. Fixed in register addendum 18 before the first run.
TESTS = {
    "H1": ("size_next", "size_close", "size_30m", "tail_down"), "H2": ("size_next", "size_close", "size_30m", "tail_down"),
    "H4": ("dir_next", "dir_close"), "H6": ("dir_next", "dir_close"), "H7": ("down_next", "down_close", "tail_down"),
    "H9": ("size_next", "size_close"), "H10": ("exp_ratio",), "H11": ("dir_next", "dir_close", "overnight"),
    "H12": ("overnight", "gap_tail"),
    "B_RET5": ("dir_next", "size_next"), "B_PREV": ("dir_next", "size_next"), "B_VOL": ("size_next",),
}
NOT_RUN = {"H3": "set aside in stage 0: one state", "H8": "set aside in stage 0: one state",
           "H5": "not read: futures price with OI on these months lies inside the futures lane's sealed Stage 1 holdout; awaits a ruling"}
CLOSE_OUTCOMES = {"size_close", "dir_close", "down_close", "size_30m"}


def load_paths(symbol: str, lo: date, hi: date, read) -> dict:
    """{day: [(ts, price)]} at one point a minute inside the session, for sessions whose spot moved."""
    pts = []
    for a, b in S0.chunks(lo, hi, 31):
        pts += [(RS.ts(r["ts"]), float(r["spot"])) for r in read(
            f"select ts, spot from public.market_spot_snapshots where symbol = '{symbol}' and {S0.rng('ts', a, b)} and spot is not null")]
    out = {}
    for t, p in sorted(pts):
        if not (S0.SESSION[0] <= t.time() <= S0.SESSION[1]):
            continue
        day = out.setdefault(t.date(), [])
        if not day or day[-1][0].replace(second=0, microsecond=0) != t.replace(second=0, microsecond=0):
            day.append((t, p))
    return {d: v for d, v in out.items() if len({p for _, p in v}) > 1}


def attach(obs: list, paths: dict, closed: set) -> None:
    days = sorted(d for d in paths if d.isoformat() not in closed)
    for o in obs:
        day = date.fromisoformat(o["day"])
        later = [d for d in days if d > day]
        if o.get("decision_ts") is None:
            o["out"] = {}
            continue
        o["out"] = T.outcomes(paths, day, later[0] if later else None, date.fromisoformat(o["week"]), RS.ts(o["decision_ts"]),
                              o.get("unit"), o.get("em"), RS.IST)


def fmt(x, n=3) -> str:
    return "-" if x is None else f"{x:+.{n}f}"


def report(obs: list, meta: dict) -> tuple:
    base = [o for o in obs if not o["expiry_day"]]
    lines = [f"{VERSION} {meta['symbol']} {meta['window']} (stage 0 {meta['version']}, VIX {meta['vix_source']}): {len(base)} observations counted, "
             f"{len({o['week'] for o in base})} index-weeks; outcomes formed: " +
             ", ".join(f"{k} {sum(1 for o in base if o['out'].get(k) is not None)}" for k in ("size_next", "size_close", "overnight", "exp_ratio")),
             "unit: one-day implied move (previous official VIX close). effect > 0 means the hypothesised direction.",
             "not run: " + "; ".join(f"{k} ({v})" for k, v in NOT_RUN.items()), ""]
    results = []
    for reading, outs in TESTS.items():
        a, b = R.STATES[reading]
        bench = {k: v for k, v in BENCH.items() if k != reading}
        for i, oc in enumerate(outs):
            only = (lambda o: o["grid"] == "14:30") if oc in ("overnight", "gap_tail") else None
            c = T.compare(base, reading, oc, (a, b), bench, only)
            c["primary"] = i == 0
            results.append(c)
            lines.append(f"{reading:<6} {oc:<10}{'*' if i == 0 else ' '} | {a} n {c['n_obs'][0]} mean {fmt(c['mean'][0])} | {b} n {c['n_obs'][1]} mean {fmt(c['mean'][1])} | "
                         f"pooled effect {fmt(c['pooled_effect'])} | paired weeks {c['paired_weeks']}: sign {c['weeks_hypothesised_sign']}, need {c['need'] or '-'}, "
                         f"mean weekly {fmt(c['mean_weekly_effect'])} | across weeks {fmt(c['across_weeks'])} ({c['weeks_with'][0]}/{c['weeks_with'][1]}) | {c['verdict']}")
            if i == 0:
                lines.append("         inside benchmarks: " + "; ".join(f"{k} {fmt(v['effect'])} (n {v['n'][0]}/{v['n'][1]})" for k, v in c["benchmark_cells"].items()))
            if oc in CLOSE_OUTCOMES:
                per = []
                for g in sorted({o["grid"] for o in base}):
                    cg = T.compare(base, reading, oc, (a, b), {}, lambda o, g=g: o["grid"] == g)
                    per.append(f"{g} {fmt(cg['pooled_effect'])} (n {cg['n_obs'][0]}/{cg['n_obs'][1]})")
                lines.append("         by grid time: " + "; ".join(per))
        lines.append("")
    return lines, results


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--symbol", default="NIFTY", choices=("NIFTY", "SENSEX"))
    ap.add_argument("--window", default="explore", choices=tuple(S0.WINDOWS))
    ap.add_argument("--dir", default=os.path.join(ENGINE, "runtime", "x1_put_wall"))
    a = ap.parse_args()
    src = os.path.join(a.dir, f"READ1-S0-{a.symbol}-{a.window}-vixofficial.jsonl")
    with open(src, encoding="utf-8") as f:
        rows = [json.loads(x) for x in f]
    meta, obs = rows[0]["meta"], rows[1:]
    if not meta["version"].startswith("READ1-S0-v3"):
        raise SystemExit(f"stage-0 file is {meta['version']}; stage 1 needs v3 (the chain-implied move). Rerun stage 0.")
    lo = date.fromisoformat(meta["from"])
    hi = min(date.fromisoformat(meta["to_exclusive"]) + timedelta(days=8), date.fromisoformat(X1.WINDOW_END[a.symbol]))
    RS.refuse_reserved(a.symbol, hi - timedelta(days=1))
    paths = load_paths(a.symbol, lo, hi, RS.psql_json)
    closed = {r["d"] for r in RS.psql_json(f"select trade_date::text as d from public.trading_calendar where is_open = false and trade_date >= date '{lo}' and trade_date < date '{hi}'")}
    attach(obs, paths, closed)
    lines, results = report(obs, meta)
    out = os.path.join(a.dir, f"READ1-S1-{a.symbol}-{a.window}.json")
    with open(out, "w", encoding="utf-8") as f:
        json.dump(S0.jsonable({"version": VERSION, "stage0": meta, "results": results}), f)
    print("\n".join(lines))
    print(f"file {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
