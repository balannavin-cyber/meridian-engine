"""S110 H9 (H1-B acceptance, A4 writer part): the history writer against a wall-view row with no walls.

The writer has no expiry branch of its own: build_row copies v_gex_strike_walls' five fields into five
gex_cycle_history columns. This test feeds build_row every wall-view shape H1-B can produce and checks that:
  - a row with window_kind UNAVAILABLE (every move_status that returns no walls) is written with both wall
    strikes NULL -- never 0, never the previous cycle's wall -- and its kind and reason kept;
  - MOVE_TO_STOP and FULL_DAY_SIGMA rows carry their walls unchanged;
  - a missing wall-view row (None) writes NULLs and does not raise.
No database: supabase and dotenv are stubbed; every fetch is replaced. Run from the repo root:
  python3 tests/test_history_writer_unavailable_walls.py
"""
import os
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# Stub the client libraries so the module imports without credentials or network.
if "supabase" not in sys.modules:
    sb = types.ModuleType("supabase")
    sb.Client = object
    sb.create_client = lambda url, key: object()
    sys.modules["supabase"] = sb
if "dotenv" not in sys.modules:
    de = types.ModuleType("dotenv")
    de.load_dotenv = lambda *a, **k: None
    de.dotenv_values = lambda *a, **k: {}
    sys.modules["dotenv"] = de
os.environ.setdefault("SUPABASE_URL", "https://stub.invalid")
os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "stub.stub.stub")

MODULE = os.environ.get("WRITER_MODULE", "write_gex_cycle_history_local")
w = __import__(MODULE)

LEG = {"symbol": "SENSEX", "expiry_date": "2026-12-10", "run_id": "00000000-0000-0000-0000-000000000001",
       "ts": "2026-12-10T09:00:00+00:00", "dte": 0, "spot": 1.0, "net_gex": 1.0, "regime": "X", "flip_level": 1.0}

# Every fetch the row needs, replaced with fixed harmless values; walls set per case.
w.fetch_rank_rows = lambda *a: []
w.derive_rank_fields = lambda rows: {k: None for k in (
    "pin_leader_strike", "gamma_at_pin", "runnerup_share_ratio", "top5_share", "top5_share_n_ranks", "conc_hhi")}
w.fetch_concentration = lambda *a: {}
w.fetch_max_pain = lambda *a: {}
w.fetch_pin_maxpain = lambda *a: {}
w.clock_match_repriced_flip = lambda *a: {"repriced_flip_level": None, "repriced_flip_ts": None,
                                          "repriced_flip_source": None}
w.session_gate = lambda *a: ("OPEN", 1)
w.trading_days_to_expiry = lambda *a: 0
w.conviction_for = lambda *a: (None, "stub")
w.held_for_cycles_provisional = lambda *a: None
w.derive_pin_state = lambda *a: (None, "stub")
w.fetch_chain_ts = lambda *a: None
w.fetch_atm_iv = lambda *a: None

NO_WALL_STATUSES = ["NO_FORWARD", "NO_USABLE_QUOTE", "STRIKE_FAR", "NO_DAY_SIGMA", "MOVE_ABOVE_FULL_DAY",
                    "WINDOW_EMPTY", "WINDOW_UNSTABLE", "ANCHOR_UNSTABLE", "LATE_EXPIRY", "POST_STOP", "EVAL_ERROR"]

fails = 0


def check(name, walls, want):
    global fails
    w.fetch_walls = lambda *a, _w=walls: _w
    try:
        row = w.build_row(dict(LEG), True)
    except Exception as e:  # the writer must never raise on a wall shape
        print(f"FAIL  {name}: raised {type(e).__name__}: {e}")
        fails += 1
        return
    got = {k: row[k] for k in want}
    ok = got == want
    print(("PASS  " if ok else "FAIL  ") + f"{name}  {got}")
    fails += 0 if ok else 1


for st in NO_WALL_STATUSES:
    mv = None if st in ("NO_FORWARD", "POST_STOP", "EVAL_ERROR") else 123.45
    check(f"UNAVAILABLE/{st}",
          {"call_wall": None, "put_wall": None, "window_kind": "UNAVAILABLE", "move_status": st,
           "move_to_stop_points": mv},
          {"call_wall_strike": None, "put_wall_strike": None, "wall_window_kind": "UNAVAILABLE",
           "wall_move_status": st, "wall_move_to_stop_points": mv})

check("MOVE_TO_STOP/OK",
      {"call_wall": 85000, "put_wall": 84000, "window_kind": "MOVE_TO_STOP", "move_status": "OK",
       "move_to_stop_points": 210.5},
      {"call_wall_strike": 85000, "put_wall_strike": 84000, "wall_window_kind": "MOVE_TO_STOP",
       "wall_move_status": "OK", "wall_move_to_stop_points": 210.5})
check("FULL_DAY_SIGMA (switch off, not last day)",
      {"call_wall": 85500, "put_wall": 83500, "window_kind": "FULL_DAY_SIGMA", "move_status": None,
       "move_to_stop_points": None},
      {"call_wall_strike": 85500, "put_wall_strike": 83500, "wall_window_kind": "FULL_DAY_SIGMA",
       "wall_move_status": None, "wall_move_to_stop_points": None})
check("no wall-view row",
      None,
      {"call_wall_strike": None, "put_wall_strike": None, "wall_window_kind": None,
       "wall_move_status": None, "wall_move_to_stop_points": None})

# A zero is the failure the consultant named: assert no wall column is ever 0 on the no-wall cases.
print("ALL PASS" if fails == 0 else f"{fails} FAILED")
sys.exit(1 if fails else 0)
