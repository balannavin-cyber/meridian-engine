#!/usr/bin/env python3
"""Cells for verify_replay_situations.py: it must pass a true replay file and catch each kind of falsified one.

    python3 tests/test_verify_replay_situations.py
"""

from __future__ import annotations

import copy
import json
import sys
from datetime import time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import replay_situations as RS  # noqa: E402
import test_replay_situations as F  # noqa: E402  (its fake day of runs)
import verify_replay_situations as V  # noqa: E402

UTC = timezone.utc


def make(shape, late_at=None, **kw):
    """A replay file as replay_situations writes it, and a reader that answers the verifier's one query from the same fake day."""
    rd = F.fake(skip=(), dup=("10:10",), **kw)
    b = RS.build("NIFTY", F.DAY, time(9, 20), read=rd)
    inst = b["instruments"][0 if shape == "SINGLE" else 1]
    rows = [json.loads(json.dumps(r, default=str, sort_keys=True)) for r in RS.P.run_session(inst, F.DAY, b["cycles"])]

    cut = next(i for i, r in enumerate(rows) if r["kind"] == "SUSPENDED_NO_QUOTE")     # the fake's runs end 15:25; keep the gap-free part
    rows = rows[:cut]

    def read(sql):
        assert sql.lstrip().lower().startswith("select") and "date_bin" in sql
        out = []
        for c in b["cycles"]:
            if c["run"] is None:
                continue
            for (k, t), q in c["run"]["rows"].items():
                made = c["run"]["run_ts"] + timedelta(seconds=14 if c["cycle_ts"].strftime("%H:%M") != late_at else 400)
                out.append({"strike": float(k), "option_type": t, "grid": c["cycle_ts"].astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S+00:00"),
                            "ts": c["run"]["run_ts"].astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00"),
                            "created_at": made.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%f+00:00"), "bid": q["bid"], "ask": q["ask"]})
        return out
    return rows, read


def cells() -> dict:
    c = {}
    for shape in ("SINGLE", "SPREAD"):
        rows, read = make(shape)
        r = V.verify("NIFTY", F.DAY, rows, read=read)
        # V1 a true file matches on every count; lag = 6.19349 s (run after grid point) + 14 s (stored after run) = 20.2 s
        c[f"V1 {shape}"] = r["all_match"] and r["cycles_stored_at_or_after_the_next_grid_point"] == 0 \
            and r["stored_after_grid_point_s"] == {"min": 20.2, "median": 20.2, "max": 20.2} and r["leg_rows_stored_before_their_own_ts"] == 0
    rows, read = make("SINGLE")            # the fake's single call moves 0.5 a cycle against a 0.1 spread: every cycle is an event
    prows, pread = make("SPREAD")          # the fake's spread legs move together: every cycle after the anchor is quiet
    assert {r["kind"] for r in rows[1:]} <= {"DEVELOPING", "CHANGED"} and {r["kind"] for r in prows[1:]} == {"MARK"}

    def tamper(fn, base=None, rd=None):
        t = copy.deepcopy(base or rows)
        fn(t)
        return V.verify("NIFTY", F.DAY, t, read=rd or read)["mismatches"]
    c["V2 a changed bid is caught"] = tamper(lambda t: t[5]["facts"]["legs"][0].__setitem__("bid", "1.00"))["bid_ask"] == 1
    c["V3 a changed net mid is caught"] = tamper(lambda t: t[5]["facts"].__setitem__("net_mid", "0.00"))["net_mid"] == 1
    c["V4 an event relabelled quiet is caught"] = tamper(lambda t: t[5].__setitem__("kind", "MARK"))["kind"] >= 1
    c["V4b a quiet cycle relabelled an event is caught"] = tamper(lambda t: t[5].__setitem__("kind", "DEVELOPING"), prows, pread)["kind"] >= 1
    c["V4c Changed relabelled Developing is caught"] = tamper(
        lambda t: next(r for r in t if r["kind"] == "CHANGED").__setitem__("kind", "DEVELOPING"))["kind"] == 1
    c["V5 a wrong reference is caught"] = tamper(lambda t: t[-2].__setitem__("reference_seq", 1))["reference"] == 1
    c["V5b a row from another run is caught"] = tamper(lambda t: t[5]["facts"].__setitem__("run_ts", t[4]["facts"]["run_ts"]), prows, pread)["run_ts"] == 2
    # V6 a file with a gap is refused, not half-checked
    g = copy.deepcopy(rows)
    g[5]["kind"] = "SUSPENDED_NO_QUOTE"
    try:
        V.verify("NIFTY", F.DAY, g, read=read)
        c["V6 a gap is refused"] = False
    except SystemExit as e:
        c["V6 a gap is refused"] = "does not cover gaps" in str(e)
    # V7 as-of: a row stored 400 s after its run (past the next grid point) is counted
    rows7, read7 = make("SINGLE", late_at="11:00")
    r7 = V.verify("NIFTY", F.DAY, rows7, read=read7)
    c["V7 a late-stored row is counted"] = r7["cycles_stored_at_or_after_the_next_grid_point"] == 1 and r7["stored_after_grid_point_s"]["max"] == 406.2
    # V8 a reserved day is refused before any read
    def boom(sql):
        raise AssertionError("read on a reserved day")
    try:
        V.verify("NIFTY", F.DAY.replace(month=12, day=14), rows, read=boom)
        c["V8 reserved refused"] = False
    except SystemExit as e:
        c["V8 reserved refused"] = "REFUSED" in str(e)
    # V10 LIVE rows: the same comparison, plus when the row itself was written. Chain rows are stored 20.2 s after the
    #     grid point (V1); a row written 45 s after it is fine, one written 5 s after it predates its own inputs.
    live = copy.deepcopy(rows)
    for i, r in enumerate(live):
        r["written_at"] = (RS.ts(r["cycle_ts"].replace(" ", "T")) + timedelta(seconds=45 if i != 7 else 5)).astimezone(UTC).isoformat()
    r10 = V.verify("NIFTY", F.DAY, live, read=read)
    c["V10 live rows: write time checked"] = (r10["all_match"] and r10["rows_written_before_their_chain_rows"] == 1
                                              and r10["row_written_after_grid_point_s"] == {"min": 5.0, "median": 45.0, "max": 45.0}
                                              and V.verify("NIFTY", F.DAY, rows, read=read)["row_written_after_grid_point_s"] is None)
    asked = []
    V.live_rows("NIFTY", F.DAY, "RP-1", read=lambda q: asked.append(q) or [])
    try:
        V.live_rows("NIFTY", F.DAY, "x' or '1'='1", read=boom)
        c["V11 live read is scoped and safe"] = False
    except SystemExit:
        c["V11 live read is scoped and safe"] = "situation_id = 'RP-1:2026-11-19' and source = 'LIVE'" in asked[0]
    # V9 independence: the verifier does not use the module it checks
    src = (REPO / "verify_replay_situations.py").read_text(encoding="utf-8")
    c["V9 independent of the module"] = "merdian_compute" not in src.split('"""', 2)[2] and "premium" not in src.split('"""', 2)[2]
    return c


def main() -> int:
    res = cells()
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    bad = [k for k, v in res.items() if not v]
    print(f"VERIFY REPLAY {'FAIL ' + str(bad) if bad else 'PASS'} ({len(res) - len(bad)}/{len(res)} cells)")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
