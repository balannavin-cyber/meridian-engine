#!/usr/bin/env python3
"""Cells and mutants for emit_situations_local.py (S110 build 1, stage 4). No database, no network.

The emitter is driven one run at a time against a fake table that behaves like the real one where it
matters here: rows come back as JSON text and cycle_ts comes back in UTC.

    python3 tests/test_emit_situations.py
"""

from __future__ import annotations

import json
import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import replay_situations as RS  # noqa: E402
import test_replay_situations as F  # noqa: E402

SRC = (REPO / "emit_situations_local.py").read_text(encoding="utf-8")
RUNNER = (REPO / "run_merdian_shadow_runner_aws.py").read_text(encoding="utf-8")
UTC, IST, DAY = timezone.utc, RS.IST, F.DAY
STOP = {"stop_time_ist": "15:30:00", "nonexpiring_close_ist": "15:40:00"}


def load(src=SRC):
    m = types.ModuleType("emit_under_test")
    m.__file__ = str(REPO / "emit_situations_local.py")
    exec(compile(src, m.__file__, "exec"), m.__dict__)
    return m


def world(front=None, **kw):
    """The fake day (runs 09:15..15:25, none at 10:05, two at 10:10), the replay's two instruments in database
    form, and the replay's own rows for them: the thing the emitter must reproduce."""
    rd = F.fake(front=front, **kw)
    b = RS.build("NIFTY", DAY, time(9, 20), read=rd)
    insts = [{"instrument_id": i["instrument_id"], "name": i["name"], "symbol": "NIFTY", "expiry_date": b["front"],
              "legs": [{"strike": float(x["strike"]), "opt_type": x["opt_type"], "side": x["side"], "lots": x["lots"]} for x in i["legs"]],
              "selected_at": i["selected_at"].astimezone(UTC).isoformat(), "withdrawn_at": None} for i in b["instruments"]]
    want = {i["instrument_id"]: [RS.P.to_stored(r) for r in RS.P.run_session(i, DAY, b["cycles"])] for i in b["instruments"]}
    return b, insts, want, rd


def chain_rows_from(rd, expiry):
    """All chain rows of one expiry from the fake reader, shaped like option_chain_snapshots rows."""
    heads = {r["run_id"]: r for r in rd("x group by x") if r["expiry"] == expiry}
    strikes = "24000, 24050, 24250, 24300, 24350"
    out = []
    for q in rd(f"select q where expiry_date = '{expiry}' and strike in ({strikes})"):
        h = heads[q["run_id"]]
        out.append({"run_id": q["run_id"], "ts": h["ts"], "created_at": h["written_at"], "spot": h["spot"], "strike": q["strike"],
                    "option_type": "CE", "bid": q["bid"], "ask": q["ask"], "ltp": q["ltp"], "oi": q["oi"], "iv": q["iv"]})
    return out, sorted({RS.ts(h["ts"]) for h in heads.values()})


class Table:
    """situation_records as the emitter meets it: append-only, JSON text, cycle_ts returned in UTC."""

    def __init__(self):
        self.rows = []

    def insert(self, rows):
        for r in json.loads(json.dumps(rows)):
            assert not any(x["situation_id"] == r["situation_id"] and x["cycle_ts_ist"] == r["cycle_ts"] for x in self.rows), "same cycle twice"
            r["cycle_ts_ist"] = r["cycle_ts"]
            r["cycle_ts"] = datetime.fromisoformat(r["cycle_ts"]).astimezone(UTC).isoformat()
            self.rows.append(r)

    def by_sid(self):
        out = {}
        for r in self.rows:
            out.setdefault(r["situation_id"], []).append({k: v for k, v in r.items() if k != "cycle_ts_ist"})
        return out

    def as_written(self, instrument_id):
        return [{k: (r["cycle_ts_ist"] if k == "cycle_ts" else v) for k, v in r.items() if k not in ("cycle_ts_ist", "source", "code_sha")}
                for r in self.rows if r["instrument_id"] == instrument_id]


def drive(M, insts, chain, run_times, table, stop=STOP, extra_calls=()):
    """Call the emitter once per run time, in order, as the runner would. Returns (expected, written) per call."""
    def reader(expiry, a, b):
        reader.windows.append((a, b))
        return [r for r in chain if a <= RS.ts(r["ts"]) < b]
    reader.windows = []
    log = []
    for t in list(run_times) + list(extra_calls):
        p = M.plan("NIFTY", t, insts, table.by_sid(), stop, reader, "testsha")
        table.insert(p["rows"])
        log.append((t, p["expected"], len(p["rows"])))
    return log, reader


def cells(M) -> dict:
    c = {}
    b, insts, want, rd = world()
    chain, run_times = chain_rows_from(rd, b["front"])
    close_run = datetime.combine(DAY, time(16, 0, 6), IST)          # the post-close run every stored day has
    # E1 parity with the replay: one run at a time, resumed from stored rows each time, gives the replay's rows exactly
    t1 = Table()
    log, reader = drive(M, insts, chain, run_times, t1, extra_calls=[close_run])
    c["E1"] = all(t1.as_written(i) == want[i] for i in want) and all(len(want[i]) == 77 for i in want)
    # E2 the contract is exact at every call, and a repeated run writes nothing
    again = M.plan("NIFTY", run_times[20], insts, t1.by_sid(), STOP, reader, "x")
    again_last = M.plan("NIFTY", close_run, insts, t1.by_sid(), STOP, reader, "x")
    c["E2"] = all(e == w for _, e, w in log) and again["expected"] == 0 and again["rows"] == [] and again_last["expected"] == 0
    # E3 expected counts, reasoned: the 09:15 run is before selection (0); 09:20 writes 2 (one per instrument);
    #    10:10 writes 4 (10:05 had no run and is caught up as run missing); the 16:00 call writes 3 each (15:30, 15:35, 15:40)
    by_t = {t.strftime("%H:%M:%S"): e for t, e, _ in log}
    c["E3"] = (by_t["09:15:06"] == 0 and by_t["09:20:06"] == 2 and by_t["10:10:06"] == 4 and by_t["10:12:06"] == 0
               and by_t["16:00:06"] == 6 and sum(e for _, e, _ in log) == 154)
    # E4 a stretch where the emitter did not run is caught up from the stored runs, not marked run missing
    t4 = Table()
    skipped = [t for t in run_times if not (time(11, 0) <= t.time() < time(11, 30))]
    drive(M, insts, chain, skipped, t4, extra_calls=[close_run])
    c["E4"] = all(t4.as_written(i) == want[i] for i in want)
    # E5 nothing after the current run's grid point is read: every chain window ends at that grid point + 5 min
    c["E5"] = all(bnd <= RS.grid_point(t) + timedelta(minutes=5) for (t, _, _), (_, bnd) in zip([x for x in log if x[1]], reader.windows))
    # E6 a pre-open run writes nothing; a first call after the close writes nothing (no back-fill of an unseen day)
    pre = M.plan("NIFTY", datetime.combine(DAY, time(8, 40, 6), IST), insts, {}, STOP, reader, "x")
    post = M.plan("NIFTY", close_run, insts, {}, STOP, reader, "x")
    eve = [dict(i, selected_at=datetime.combine(DAY - timedelta(days=1), time(14, 0), IST).astimezone(UTC).isoformat()) for i in insts]
    pre_eve = M.plan("NIFTY", datetime.combine(DAY, time(8, 40, 6), IST), eve, {}, STOP, reader, "x")   # named the day before
    c["E6"] = pre["expected"] == 0 and post["expected"] == 0 and pre_eve["expected"] == 0 and pre_eve["rows"] == []
    # E7 expiry day: resolved at the 15:30 stop, by the first call at or after it
    b8, insts8, want8, rd8 = world(front=DAY.isoformat())
    chain8, times8 = chain_rows_from(rd8, b8["front"])
    t8 = Table()
    drive(M, insts8, chain8, times8, t8, extra_calls=[close_run])
    c["E7"] = all(t8.as_written(i) == want8[i] for i in want8) and t8.rows[-1]["kind"] == "RESOLVED" \
        and all(r["cycle_ts_ist"] <= datetime.combine(DAY, time(15, 30), IST).isoformat() for r in t8.rows)
    # E8 withdrawal: the next call writes Resolved (withdrawn) once and nothing after
    wd = [dict(insts[0], withdrawn_at=datetime.combine(DAY, time(10, 22), IST).astimezone(UTC).isoformat())]
    tw = Table()
    drive(M, wd, chain, run_times, tw)
    c["E8"] = tw.rows[-1]["kind"] == "RESOLVED" and tw.rows[-1]["facts"] == {"reason": "WITHDRAWN"} \
        and tw.rows[-1]["cycle_ts_ist"] == datetime.combine(DAY, time(10, 25), IST).isoformat() \
        and sum(r["kind"] == "RESOLVED" for r in tw.rows) == 1
    tw2 = Table()                                     # the emitter misses 10:20..10:35: the catch-up must still stop at 10:25
    log2, _ = drive(M, wd, chain, [t for t in run_times if not (time(10, 20) <= t.time() < time(10, 40))], tw2)
    c["E8"] = c["E8"] and tw2.as_written(wd[0]["instrument_id"]) == tw.as_written(wd[0]["instrument_id"]) and all(e == w for _, e, w in log2)
    # E9 a reserved index-day is refused before the chain reader is called; another symbol's instrument is ignored
    def no_read(*a):
        raise AssertionError("chain read on a reserved day")
    try:
        M.plan("NIFTY", datetime(2026, 12, 14, 10, 0, 6, tzinfo=IST), insts, {}, STOP, no_read, "x")
        c["E9"] = False
    except SystemExit as e:
        c["E9"] = "REFUSED" in str(e)
    other = M.plan("SENSEX", run_times[5], insts, {}, STOP, no_read, "x")
    c["E9"] = c["E9"] and other["expected"] == 0 and other["rows"] == []
    # E10 every row is LIVE, carries the code sha, and the columns are exactly the table's
    cols = {"situation_id", "seq", "instrument_id", "contract", "kind", "cycle_ts", "prev_seq", "reference_seq", "after_gap", "gap",
            "facts", "rule_versions", "readout", "source", "code_sha"}
    first = M.plan("NIFTY", run_times[1], insts, {}, STOP, reader, "abc1234")["rows"]
    c["E10"] = len(first) == 2 and all(set(r) == cols and r["source"] == "LIVE" and r["code_sha"] == "abc1234" for r in first)
    # E11 off by default, wired under the flag, and no update or delete anywhere in the emitter
    low = SRC.lower()
    c["E11"] = (RUNNER.count("SITUATIONS_EMITTER_ENABLED: bool = False\n") == 1 and RUNNER.count("SITUATIONS_EMITTER_ENABLED") == 2
                and RUNNER.count('    if SITUATIONS_EMITTER_ENABLED:\n        for symbol, run_id in run_ids.items():\n            steps.append((\n'
                                 '                ["python3", "emit_situations_local.py", run_id],') == 1
                and ".update(" not in low and ".delete(" not in low and ".upsert(" not in low)
    return c


MUTANTS = {
    "M1 no catch-up: only the current grid point is written": (("    start = state[\"last_cycle_ts\"] + STEP if has_rows else cur_grid", "    start = cur_grid"), ["E1", "E4"]),
    "M2 stored times left in UTC (Readout hours shift)": (("        stored = stored_for_state(stored_by_sid.get(sid, []))", "        stored = stored_by_sid.get(sid, [])"), ["E1"]),
    "M3 the latest run of a grid point is used": (("        by_grid.setdefault(RS.grid_point(run[\"run_ts\"]), run)", "        by_grid[RS.grid_point(run[\"run_ts\"])] = run"), ["E1"]),
    "M4 the chain window runs to the end of the day": (("chain_reader(expiry, pts[0], cur_grid + STEP)", "chain_reader(expiry, pts[0], cur_grid + timedelta(hours=8))"), ["E5"]),
    "M5 a pre-open run writes": (("    if state[\"phase\"] == \"RESOLVED\" or cur_grid.time() < time(9, 15):", "    if state[\"phase\"] == \"RESOLVED\":"), ["E6"]),
    "M6 scope does not end at the stop": (("    ends = [x for x in (inst[\"withdrawn_at\"], stop_ts, session_end) if x is not None]",
                                           "    ends = [x for x in (inst[\"withdrawn_at\"], session_end) if x is not None]"), ["E7"]),
    "M7 withdrawal ignored in scope": (("    ends = [x for x in (inst[\"withdrawn_at\"], stop_ts, session_end) if x is not None]",
                                        "    ends = [x for x in (stop_ts, session_end) if x is not None]"), ["E8"]),
    "M8 a reserved day is not refused": (("    RS.refuse_reserved(symbol, day)\n    cur_grid", "    cur_grid"), ["E9"]),
    "M9 another symbol's instrument is written": (("        if inst[\"symbol\"] != symbol or expiry < day.isoformat():", "        if expiry < day.isoformat():"), ["E9"]),
    "M10 rows marked as replay": (("SOURCE = \"LIVE\"", "SOURCE = \"REPLAY\""), ["E10"]),
}


def main() -> int:
    res = cells(load())
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    caught = 0
    for name, ((old, new), named) in MUTANTS.items():
        assert SRC.count(old) == 1, f"{name}: anchor count {SRC.count(old)}"
        try:
            r = cells(load(SRC.replace(old, new)))
            hit = [c for c in named if not r[c]]
        except (Exception, SystemExit) as e:
            hit = [type(e).__name__]
        print(f"{name}: named {named} failing {hit} -> {'caught' if hit else 'NOT CAUGHT'}")
        caught += bool(hit)
    bad = [k for k, v in res.items() if not v]
    if bad or caught != len(MUTANTS):
        print(f"EMIT SITUATIONS FAIL (cells failing {bad}; mutants caught {caught}/{len(MUTANTS)})")
        return 1
    print(f"EMIT SITUATIONS PASS ({len(res)}/{len(res)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
