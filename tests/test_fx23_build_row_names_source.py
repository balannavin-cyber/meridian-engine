#!/usr/bin/env python3
"""FIX1 FX-23 (fix lane, 2026-12-24): a failing source read inside build_row names its relation and the leg.

Incident, 23 Dec 2026, six cycles (14:25-15:35 IST): write_gex_cycle_history_local.py ended DATA_ERROR with
"build_row failed after N attempt(s): {'message': 'value out of range: underflow', 'code': '22003', ...}" and
nothing said which of the eight reads raised it.

What each cell would catch (CLAUDE.md rule 0):
  N1 a read raising inside build_row surfaces as SourceReadError naming that relation, the symbol and the expiry
     (old code: the raw error, no relation)                          -- checked for every one of the 11 reads
  N2 the original error text is kept, so main()'s 57014 retry still matches it
  N3 a successful build_row is unchanged (all reads stubbed to normal values: a row comes back)
Offline: the Supabase client is never called; every read is replaced by a stub.
Run from the repo root: python3 tests/test_fx23_build_row_names_source.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
os.environ.setdefault("SUPABASE_URL", "https://offline.invalid")
os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "offline-dummy-not-a-credential")

import write_gex_cycle_history_local as W  # noqa: E402

fails: list[str] = []
LEG = {"symbol": "SENSEX", "expiry_date": "2026-12-24", "run_id": "00000000-0000-0000-0000-000000000000",
       "ts": "2026-12-23T08:55:05+00:00", "dte": 1, "spot": 1.0, "net_gex": 0.0, "regime": None, "flip_level": None}

NORMAL = {
    "fetch_rank_rows": lambda *a: [],
    "fetch_concentration": lambda *a: {},
    "fetch_max_pain": lambda *a: {},
    "fetch_pin_maxpain": lambda *a: {},
    "fetch_walls": lambda *a: {},
    "clock_match_repriced_flip": lambda *a: {"repriced_flip_level": None, "repriced_flip_ts": None,
                                             "repriced_flip_source": "UNMATCHED_NULL"},
    "session_gate": lambda *a: ("SESSION", 1),
    "held_for_cycles_provisional": lambda *a: 1,
    "trading_days_to_expiry": lambda *a: 1,
    "fetch_chain_ts": lambda *a: None,
    "fetch_atm_iv": lambda *a: None,
}
SOURCE = {
    "fetch_rank_rows": "v_gex_strike_rank",
    "fetch_concentration": "v_gex_concentration",
    "fetch_max_pain": "v_gex_max_pain",
    "fetch_pin_maxpain": "v_gex_pin_maxpain",
    "fetch_walls": "v_gex_strike_walls",
    "clock_match_repriced_flip": "v_gex_repriced_flip",
    "session_gate": "market_spot_snapshots",
    "held_for_cycles_provisional": "gex_cycle_history",
    "trading_days_to_expiry": "trading_calendar",
    "fetch_chain_ts": "option_chain_snapshots",
    "fetch_atm_iv": "volatility_snapshots",
}
ERR = "{'message': 'value out of range: underflow', 'code': '22003', 'hint': None, 'details': None}"


def install(overrides):
    for name, fn in {**NORMAL, **overrides}.items():
        setattr(W, name, fn)


def boom(*a):
    raise RuntimeError(ERR)


# N3 first: with every read normal, build_row must return a row (else the stubs are wrong and N1 means nothing)
install({})
try:
    row = W.build_row(LEG, True)
    if not isinstance(row, dict):
        fails.append("N3 build_row returned no dict")
except Exception as e:  # noqa: BLE001
    fails.append(f"N3 build_row raised with normal stubs: {type(e).__name__}: {e}")

for fn_name, source in SOURCE.items():
    install({fn_name: boom})
    try:
        W.build_row(LEG, True)
        fails.append(f"N1 {fn_name}: no exception")
    except Exception as e:  # noqa: BLE001
        msg = str(e)
        if not (source in msg and "SENSEX" in msg and "2026-12-24" in msg):
            fails.append(f"N1 {fn_name}: message does not name {source}/SENSEX/2026-12-24: {msg[:120]}")
        if "22003" not in msg or "underflow" not in msg:
            fails.append(f"N2 {fn_name}: original error text lost")

install({"fetch_walls": lambda *a: (_ for _ in ()).throw(RuntimeError("canceling statement due to statement timeout 57014"))})
try:
    W.build_row(LEG, True)
except Exception as e:  # noqa: BLE001
    if "57014" not in str(e):
        fails.append("N2 57014 not kept")

for f in fails:
    print("FAIL", f)
print("FX-23 NAMES PASS (11 reads)" if not fails else f"FX-23 NAMES FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
