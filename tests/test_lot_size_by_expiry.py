"""Lot size by contract expiry, not by symbol (FX-67, S2; engine 31 Dec 2026 08:18 IST).

The defect: merdian_utils.LOT_SIZES = {'NIFTY': 65, 'SENSEX': 20}, read by symbol alone, with
NIFTY's 65 as the fallback for anything else. BSE moved SENSEX to 25 units for contracts
expiring after 31 Dec 2026 (the operator read 25 in Dhan's order window for the 7 Jan 2027
contract; the exchange margin fits 25 to the rupee). With 20, the lot cost of every SENSEX
contract from 7 Jan comes out a fifth too low, and the ENH-06 check and the Kelly lots let
too many lots pass.

What each test fails on, against the code before this change:
  L1  SENSEX 31 Dec gives 20 and 7 Jan gives 25, side by side. Fails: no lot_size_for.
  L2  estimate_lot_cost on the same inputs is 25/20 times higher for 7 Jan. Fails: the old
      function takes no expiry, and returns the same figure for both.
  L3  NIFTY gives 65 either side of the year end. Fails: no lot_size_for.
  L4  An unknown symbol raises UnknownLotSize naming it. Fails: the old code returns 65.
  L5  No expiry raises; L6 an expiry before the schedule raises. Fails: no lot_size_for.
  L7  An ISO date string and an ISO timestamp string are both read. Fails: no lot_size_for.
  L8  compute_kelly_lots gives fewer SENSEX lots for 7 Jan than for 31 Dec on the same
      inputs. Fails: the old function ignores the expiry.
  L9  No per-symbol table is left in merdian_utils, and every live and replay caller passes
      the expiry by name and reads no LOT_SIZES. Fails: LOT_SIZES exists and the callers
      pass no expiry.
"""
import ast
import importlib
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

CALLERS = [
    "build_trade_signal_local.py",
    "detect_ict_patterns_runner.py",
    "replay/replay_build_trade_signal.py",
    "replay/replay_detect_ict_patterns_runner.py",
]
SIZED = {"estimate_lot_cost", "compute_kelly_lots"}

# Same inputs on both dates, so only the lot size can differ.
SPOT, IV, DTE = 85000.0, 14.0, 3


def mu():
    return importlib.import_module("merdian_utils")


def fn(name):
    f = getattr(mu(), name, None)
    if f is None:
        raise AssertionError(f"merdian_utils has no {name}")
    return f


def unknown():
    e = getattr(mu(), "UnknownLotSize", None)
    if e is None:
        raise AssertionError("merdian_utils has no UnknownLotSize")
    return e


class LotSizeByExpiry(unittest.TestCase):

    def test_L1_sensex_year_end_side_by_side(self):
        f = fn("lot_size_for")
        self.assertEqual((f("SENSEX", date(2026, 12, 31)), f("SENSEX", date(2027, 1, 7))), (20, 25))

    def test_L2_lot_cost_follows_expiry(self):
        f = mu().estimate_lot_cost
        try:
            dec = f("SENSEX", SPOT, IV, DTE, expiry=date(2026, 12, 31))
            jan = f("SENSEX", SPOT, IV, DTE, expiry=date(2027, 1, 7))
        except TypeError as e:
            self.fail(f"estimate_lot_cost takes no expiry: {e}")
        self.assertAlmostEqual(jan / dec, 25 / 20, places=9)

    def test_L3_nifty_65_both_sides(self):
        f = fn("lot_size_for")
        self.assertEqual((f("NIFTY", date(2026, 12, 29)), f("NIFTY", date(2027, 1, 6))), (65, 65))

    def test_L4_unknown_symbol_says_so(self):
        f, U = fn("lot_size_for"), unknown()
        with self.assertRaises(U) as cm:
            f("BANKNIFTY", date(2027, 1, 7))
        self.assertIn("BANKNIFTY", str(cm.exception))
        # the old fallback must not come back through estimate_lot_cost either
        with self.assertRaises(U):
            mu().estimate_lot_cost("BANKNIFTY", SPOT, IV, DTE, expiry=date(2027, 1, 7))

    def test_L5_no_expiry_says_so(self):
        f, U = fn("lot_size_for"), unknown()
        with self.assertRaises(U):
            f("SENSEX", None)
        with self.assertRaises(U):
            mu().compute_kelly_lots(1_000_000, "TIER1", "SENSEX", SPOT, IV, DTE)

    def test_L6_before_schedule_says_so(self):
        f, U = fn("lot_size_for"), unknown()
        with self.assertRaises(U) as cm:
            f("NIFTY", date(2025, 12, 30))
        self.assertIn("2025-12-30", str(cm.exception))

    def test_L7_string_forms(self):
        f = fn("lot_size_for")
        self.assertEqual(f("SENSEX", "2027-01-07"), 25)
        self.assertEqual(f("SENSEX", "2026-12-31T00:00:00+00:00"), 20)

    def test_L8_kelly_lots_fewer_for_25(self):
        k = mu().compute_kelly_lots
        try:
            dec = k(1_000_000, "TIER1", "SENSEX", SPOT, IV, DTE, expiry=date(2026, 12, 31))
            jan = k(1_000_000, "TIER1", "SENSEX", SPOT, IV, DTE, expiry=date(2027, 1, 7))
        except TypeError as e:
            self.fail(f"compute_kelly_lots takes no expiry: {e}")
        self.assertLess(jan, dec)

    def test_L9_no_symbol_table_and_callers_pass_expiry(self):
        self.assertFalse(hasattr(mu(), "LOT_SIZES"), "merdian_utils still exports LOT_SIZES")
        bad = []
        for rel in CALLERS:
            tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Name) and node.id == "LOT_SIZES":
                    bad.append(f"{rel}:{node.lineno} reads LOT_SIZES")
                if isinstance(node, ast.alias) and node.name == "LOT_SIZES":
                    bad.append(f"{rel} imports LOT_SIZES")
                if isinstance(node, ast.Call):
                    name = getattr(node.func, "id", getattr(node.func, "attr", None))
                    if name in SIZED and "expiry" not in {k.arg for k in node.keywords}:
                        bad.append(f"{rel}:{node.lineno} calls {name} without expiry=")
        self.assertEqual(bad, [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
