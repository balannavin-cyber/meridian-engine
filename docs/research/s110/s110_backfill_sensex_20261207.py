#!/usr/bin/env python3
"""S110 backfill (engine; operator approval 2026-12-07 17:08 IST). NOT a production file.

Re-runs the UNCHANGED production gamma and volatility code for the five SENSEX front-expiry chain runs of
2026-12-07 whose spot was stored as 0 (15:05, 15:15, 15:20, 15:25, 15:30 IST), after their spot was filled
from hist_spot_bars_1m (contamination row SENSEX-CHAIN-SPOT-ZERO-2026-12-07). One substitution only: India VIX
is not fetched live (that would stamp this evening's value on a 15:05 row); it is taken AS OF the run, from the
NIFTY volatility_snapshots row of the same cycle (India VIX is market-wide; same Dhan source as live).
Prints run times, return codes and counts only: no VIX, no NIFTY value (Q1-R: NIFTY 7 Dec is a control day).
The production scripts' own stdout goes to ~/s110/backfill_<runid>.log.

  --check   every lookup, writes nothing
  --apply   gamma then volatility per run, oldest first; stops at the first non-zero return code
Run from ~/meridian-engine, under ulimit -v, outside market hours, before 05:30 IST on 2026-12-08
(the volatility script derives dte from today's date).
"""
from __future__ import annotations

import contextlib
import re
import os
import sys
import types
from datetime import datetime, timedelta

ENGINE = "/home/ssm-user/meridian-engine"
sys.path.insert(0, ENGINE)
os.chdir(ENGINE)
from dotenv import load_dotenv  # noqa: E402
load_dotenv(os.path.join(ENGINE, ".env"))
import requests  # noqa: E402

URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()
H = {"apikey": KEY, "Authorization": f"Bearer {KEY}"}
RUNS = [  # SENSEX, expiry 2026-12-10, from option_chain_snapshots (read 2026-12-07 16:34 IST)
    ("15:05", "063fbcba-e27f-4262-808d-6642cf33356a"),
    ("15:15", "a61bb597-4857-4190-8633-e33096cc2bb2"),
    ("15:20", "67bc7739-c15d-4144-a94c-f6e2705575f7"),
    ("15:25", "3a420985-d2ac-495f-9a67-5e2611f6f8bd"),
    ("15:30", "5b0b9217-fe25-4f25-88fe-70f8afc5962a"),
]


def get(table, params):
    r = requests.get(f"{URL}/rest/v1/{table}", headers=H, params=params, timeout=30)
    if r.status_code >= 400:
        raise RuntimeError(f"{table}: HTTP {r.status_code} {r.text[:300]}")
    return r.json()


def lookups(run_id):
    legs = get("option_chain_snapshots", {"run_id": f"eq.{run_id}", "select": "ts,spot,symbol,expiry_date"})
    ts = {x["ts"] for x in legs}
    if len(legs) != 520 or len(ts) != 1 or {x["symbol"] for x in legs} != {"SENSEX"}:
        raise RuntimeError(f"{run_id}: expected 520 SENSEX legs at one ts, got {len(legs)} legs / {len(ts)} ts")
    bad = sum(1 for x in legs if not (x["spot"] and float(x["spot"]) > 0))
    t = next(iter(ts)).replace("Z", "+00:00")
    m = re.match(r"^(.*T\d\d:\d\d:\d\d)(?:\.(\d+))?(.*)$", t)
    run_ts = datetime.fromisoformat(m.group(1) + "." + (m.group(2) or "0").ljust(6, "0")[:6] + m.group(3))
    lo, hi = (run_ts - timedelta(seconds=120)).isoformat(), (run_ts + timedelta(seconds=120)).isoformat()
    nv = get("volatility_snapshots", [("symbol", "eq.NIFTY"), ("ts", f"gte.{lo}"), ("ts", f"lte.{hi}"),
                                      ("select", "ts,india_vix,vix_change,vix_regime,stale_vix:raw->>stale_vix")])
    have_g = get("gamma_metrics", [("symbol", "eq.SENSEX"), ("ts", f"gte.{lo}"), ("ts", f"lte.{hi}"), ("select", "ts")])
    have_v = get("volatility_snapshots", {"source_run_id": f"eq.{run_id}", "select": "source_run_id"})
    return run_ts, bad, nv, len(have_g), len(have_v)


def main() -> int:
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode not in ("--check", "--apply") or not URL or not KEY:
        print("usage: --check | --apply (and SUPABASE_URL / key must be set)")
        return 2
    plan = []
    for label, rid in RUNS:
        run_ts, bad, nv, n_g, n_v = lookups(rid)
        ok_vix = (len(nv) == 1 and nv[0].get("india_vix") is not None and str(nv[0].get("stale_vix")).lower() != "true")
        print(f"{label} run={rid[:8]} spot_nonpositive_legs={bad} nifty_vix_rows={len(nv)} vix_ok={ok_vix} "
              f"existing_gamma={n_g} existing_vol={n_v}")
        plan.append((label, rid, nv[0] if ok_vix else None, bad, n_g, n_v))
    ready = all(p[2] is not None and p[3] == 0 and p[4] == 0 and p[5] == 0 for p in plan)
    print("READY" if ready else "NOT READY: nothing will be written")
    if mode == "--check" or not ready:
        return 0 if ready else 1

    import compute_gamma_metrics_local as g
    for label, rid, vrow, *_ in plan:
        vix = float(vrow["india_vix"])
        payload = {"india_vix": vix, "vix_change": vrow.get("vix_change"), "vix_regime": vrow.get("vix_regime"),
                   "raw_vix_row": {"source": "S110 backfill: NIFTY volatility_snapshots of the same cycle",
                                   "as_of_ts": vrow.get("ts")}}
        g.fetch_india_vix = lambda v=vix: v
        fake = types.ModuleType("fetch_india_vix_dhan")
        fake.fetch_india_vix_dhan = lambda p=payload: dict(p)
        sys.modules["fetch_india_vix_dhan"] = fake
        sys.modules.pop("compute_volatility_metrics_local", None)
        import compute_volatility_metrics_local as v
        logf = os.path.expanduser(f"~/s110/backfill_{rid[:8]}.log")
        with open(logf, "w") as fh, contextlib.redirect_stdout(fh), contextlib.redirect_stderr(fh):
            sys.argv = ["compute_gamma_metrics_local.py", rid, "SENSEX"]
            rc_g = g.main()
            rc_v = None
            if rc_g == 0:
                sys.argv = ["compute_volatility_metrics_local.py", rid]
                rc_v = v.main()
        print(f"{label} run={rid[:8]} gamma_rc={rc_g} vol_rc={rc_v} log={logf}")
        if rc_g != 0 or rc_v != 0:
            print("STOPPED at the first failure; later runs not attempted")
            return 1
    print("DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
