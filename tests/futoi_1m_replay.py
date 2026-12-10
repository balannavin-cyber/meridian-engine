#!/usr/bin/env python3
"""FOI Stage 1 gate G6 -- the replay (plan section 15, G6). A whole simulated day of 377 grid
points, clock sim, db-write against the fake table, each grid point driven by the recorded Stage 0a
quote response (docs/research/futoi/stage0/sample_response_fields.json). The fixture's 4 contracts
(NIFTY 58875/54749, SENSEX 1145756/1172959) are exactly X4's shape (2 per symbol, SENSEX lots
20/25), so the writer's own DEFAULT_SCRIPMASTER_ROWS resolver needs no override.

Reports rows in the CSV, rows in the fake table, and rows_expected_final: all three must be equal,
and rows_expected_final must equal the stated 377 x 4 = 1508 computed from the grid, not assumed.
Run under ( ulimit -v 700000; /usr/bin/time -v python3 tests/futoi_1m_replay.py ).
"""
import csv
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from tests.test_futoi_1m import FakeDhanTransport, FakeWriteSink  # noqa: E402
from services.futoi import runner  # noqa: E402


def main():
    fixture_path = os.path.join(ROOT, "docs", "research", "futoi", "stage0",
                                 "sample_response_fields.json")
    with open(fixture_path, encoding="utf-8") as fh:
        body_obj = json.load(fh)
    body_text = json.dumps(body_obj)

    G = runner.G_GRID_POINTS
    responses = [{"http_status": 200, "body": body_text}] * G
    dhan = FakeDhanTransport(responses)
    sink = FakeWriteSink()
    out = tempfile.mkdtemp(prefix="futoi_replay_")

    # heartbeat.json's "reason" key is only ever set by persist() (the per-grid-point write, which
    # never knows the final verdict) or by _finalize_verdict's OWN read-failure branch -- a normal
    # failing verdict returns its reason through exit_with_reason(..., error_message=reason)
    # instead, so capture it from a ledger_factory rather than re-reading the heartbeat file.
    captured_reasons = []

    def ledger_factory(expected_writes=None):
        import types
        def _exit_with_reason(reason, exit_code=0, error_message=None, **kw):
            captured_reasons.append(error_message)
            return exit_code
        return types.SimpleNamespace(
            record_write=lambda *a, **kw: None, set_symbol=lambda *a, **kw: None,
            set_run_id=lambda *a, **kw: None, complete=lambda *a, **kw: 0,
            exit_with_reason=_exit_with_reason,
        )

    rc = runner.run_day("2026-11-28", dhan=dhan, sink_factory=lambda: sink, out=out,
                         clock="sim", db_write=True, ledger_factory=ledger_factory)

    csv_path = os.path.join(out, "2026-11-28", "futoi_rows.csv")
    with open(csv_path, newline="", encoding="utf-8") as fh:
        csv_rows = list(csv.DictReader(fh))
    table_rows = sink.table.count()

    counters_path = os.path.join(out, "2026-11-28", "counters.json")
    with open(counters_path, encoding="utf-8") as fh:
        counters = json.load(fh)
    rows_expected_final = runner.rows_expected_final(counters)

    expected_computed = G * counters.get("C", 0)

    print("run_day rc = %r" % rc)
    print("G (grid points) = %d" % G)
    print("C (contracts resolved) = %d" % counters.get("C", 0))
    print("expected (G x C, computed) = %d" % expected_computed)
    print("rows in CSV = %d" % len(csv_rows))
    print("rows in fake table = %d" % table_rows)
    print("rows_expected_final (runner formula) = %d" % rows_expected_final)

    hb_reason = captured_reasons[-1] if captured_reasons else None

    # Pass rule, stated BEFORE this run: counts_ok AND rc == 4 AND heartbeat reason == "ltp_frozen"
    # -- the one EXPECTED verdict for a static source sent 377 times (every rank-1 leg's
    # distinct_ltp is exactly 1, failing clause 6/MIN_DISTINCT_LTP). Any other rc or reason is a
    # FAIL, including rc == 0: a day that passed despite a frozen source would itself be a defect.
    counts_ok = (len(csv_rows) == table_rows == rows_expected_final == expected_computed)
    verdict_ok = (rc == 4 and hb_reason == "ltp_frozen")
    print("heartbeat reason = %r" % hb_reason)
    print("counts_ok = %r, rc == 4 = %r, reason == 'ltp_frozen' = %r" % (
        counts_ok, rc == 4, hb_reason == "ltp_frozen"))
    passed = counts_ok and verdict_ok
    print("REPLAY %s" % ("PASS" if passed else "FAIL"))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
