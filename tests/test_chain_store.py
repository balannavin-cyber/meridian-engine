#!/usr/bin/env python3
"""CHAIN-STORE (run_chain_store.py): the gate, the week file, and the three modes, against a fake database. No network.

Rule 0 -- what each cell would catch:
  G  the gate: a query started outside the quiet part of a cycle in market hours, or made to wait outside them; the
     box's memory or load not looked at, or a short box never stopping the run; a slow query sitting out nothing, the
     count of slow queries not kept or never stopping the run; a failed query not a stop; no pause; small queries re-asked
  P  the week file: a checkpoint, a quote or a field lost or changed on the way to the file and back; the read-back
     check passing anything, or a record that fails it written; a day past the window's end or a reserved day read;
     a different week taken as already stored
  R  the modes: a stored week fetched again; a stopped or an incomplete run reported as complete; the probe reading
     more than a day or never saying slow; the verification passing a path that differs or a week that is missing
"""
from __future__ import annotations

import contextlib
import gzip
import hashlib
import io
import json
import os
import sys
import tempfile
import types
from datetime import date, datetime, time, timedelta
from decimal import Decimal as Dec
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests"))
import replay_situations as RS  # noqa: E402
import run_chain_store as S  # noqa: E402
import run_co1_overlay as CO  # noqa: E402
import run_s1 as R1  # noqa: E402
import run_x4_x3 as X4  # noqa: E402
import test_pa1b_protect as W  # noqa: E402  (the fake database of the PA-1b tests)
from merdian_compute.situations import stops as ST  # noqa: E402

SRC = (REPO / "run_chain_store.py").read_text(encoding="utf-8")
IST = RS.IST
THU, SAT = date(2026, 12, 24), date(2026, 12, 26)


def at(d, hh, mm, ss=0):
    return datetime(d.year, d.month, d.day, hh, mm, ss, tzinfo=IST)


class Clock:
    """A clock that moves only when slept on or when a query takes time."""

    def __init__(self, t):
        self.t, self.mono, self.sleeps = t, 0.0, []

    def now(self):
        return self.t

    def timer(self):
        return self.mono

    def pass_(self, s):
        self.t += timedelta(seconds=s)
        self.mono += s

    def sleep(self, s):
        self.sleeps.append(s)
        if len(self.sleeps) > 400:
            raise AssertionError("slept too often: the gate does not end")
        self.pass_(s)


def gate_of(M, clk, reader=None, box=lambda: (2000, 0.2), wait=True):
    return M.Gate(reader or (lambda sql: [sql]), now=clk.now, sleep=clk.sleep, box=box, wait=wait, timer=clk.timer)


def fake_db(clk, cost=0.5, slow_rows=None, fail_at=None):
    world, n = W.world(), {"chain": 0, "rows": 0}

    def read(sql):
        if "option_chain_snapshots" in sql:
            n["chain"] += 1
            if "strike >=" in sql:
                n["rows"] += 1
            if fail_at is not None and n["chain"] == fail_at:
                raise RuntimeError("roq.sh rc=3, 0 line(s): ERROR:  canceling statement due to statement timeout")
        clk.pass_(slow_rows if (slow_rows and "strike >=" in sql) else cost)
        return world(sql)
    read.n = n
    return read


def cells(M=S, only=None):
    res = []

    def cell(name, fn):
        if only is not None and name != only:
            return
        try:
            ok, note = fn()
        except SystemExit as ex:
            ok, note = False, f"exited: {ex}"
        except Exception as ex:  # a mutant may raise
            ok, note = False, f"raised {type(ex).__name__}: {ex}"
        res.append((name, bool(ok), note))

    def g():
        ok = M.market_hours(at(THU, 8, 30)) and M.market_hours(at(THU, 15, 54, 59)) and not M.market_hours(at(THU, 15, 55)) and not M.market_hours(at(THU, 8, 29, 59))
        ok = ok and not M.market_hours(at(SAT, 11, 0)) and M.market_hours(at(THU, 15, 40))
        gt = gate_of(M, Clock(at(THU, 10, 0)))
        ns = gt.next_start
        ok = ok and ns(at(THU, 10, 1)) == at(THU, 10, 2, 20) and ns(at(THU, 10, 0)) == at(THU, 10, 2, 20) and ns(at(THU, 10, 2, 19)) == at(THU, 10, 2, 20)
        ok = ok and ns(at(THU, 10, 2, 20)) == at(THU, 10, 2, 20) and ns(at(THU, 10, 3, 30)) == at(THU, 10, 3, 30) and ns(at(THU, 10, 4, 20)) == at(THU, 10, 4, 20)
        ok = ok and ns(at(THU, 10, 4, 21)) == at(THU, 10, 7, 20) and ns(at(THU, 10, 7, 0)) == at(THU, 10, 7, 20) and ns(at(THU, 15, 54, 30)) == at(THU, 15, 57, 20)
        ok = ok and ns(at(THU, 16, 0, 5)) == at(THU, 16, 0, 5) and ns(at(THU, 8, 0, 5)) == at(THU, 8, 0, 5) and ns(at(SAT, 10, 0, 5)) == at(SAT, 10, 0, 5)
        ok = ok and gate_of(M, Clock(at(THU, 10, 0)), wait=False).next_start(at(THU, 10, 0, 5)) == at(THU, 10, 0, 5)
        gt.not_before = at(THU, 10, 9, 21)
        ok = ok and ns(at(THU, 10, 3, 0)) == at(THU, 10, 12, 20) and ns(at(THU, 10, 13, 0)) == at(THU, 10, 13, 0)
        # before(): waits for the quiet part, then looks at the box
        clk = Clock(at(THU, 10, 0, 10))
        gt = gate_of(M, clk)
        gt.before()
        ok = ok and clk.t == at(THU, 10, 2, 20) and clk.sleeps == [130.0] and gt.waited == 130.0
        seen = []
        clk = Clock(at(THU, 10, 4, 10))                                              # short of memory once: the wait runs past the quiet part
        gt = gate_of(M, clk, box=lambda: (seen.append(1) or (500, 0.1)) if len(seen) < 1 else (900, 0.1))
        gt.before()
        ok = ok and clk.t == at(THU, 10, 7, 20) and clk.sleeps[0] == M.HOLD_S
        for box in (lambda: (799, 0.1), lambda: (5000, 2.01)):                       # never enough: it stops
            clk = Clock(at(SAT, 10, 0))
            try:
                gate_of(M, clk, box=box).before()
                ok = False
            except M.Stop:
                ok = ok and clk.sleeps == [M.HOLD_S] * M.HOLDS
        clk = Clock(at(SAT, 10, 0))
        gate_of(M, clk, box=lambda: (800, 2.0)).before()                             # at the lines: enough
        ok = ok and clk.sleeps == []
        # after(): slow queries
        clk = Clock(at(THU, 10, 3, 30))
        gt = gate_of(M, clk)
        gt.after(12.0)
        ok = ok and gt.slow == 0 and gt.not_before is None and (gt.queries, gt.seconds, gt.longest) == (1, 12.0, 12.0)
        gt.after(12.1)
        ok = ok and gt.slow == 1 and gt.next_start(clk.t) == at(THU, 10, 12, 20)     # the 10:05 cycle's quiet part is sat out
        gt.after(13.0)
        ok = ok and gt.slow == 2
        gt.after(1.0)
        ok = ok and gt.slow == 0
        gt.after(20.0)
        gt.after(20.0)
        try:
            gt.after(20.0)
            ok = False
        except M.Stop:
            ok = ok and gt.slow == 3
        clk = Clock(at(SAT, 10, 0))
        gt = gate_of(M, clk)
        gt.after(30.0)
        ok = ok and gt.not_before == at(SAT, 10, 1)                                  # outside market hours: a minute
        # read(): one query, timed, with a pause; the small ones remembered
        clk = Clock(at(THU, 10, 3, 0))
        asked = []

        def reader(sql):
            asked.append((sql, clk.t))
            clk.pass_(2.5)
            return [sql]
        gt = gate_of(M, clk, reader)
        ok = ok and gt.read("a") == ["a"] and (gt.queries, gt.seconds) == (1, 2.5) and clk.sleeps == [M.PAUSE_S] and clk.t == at(THU, 10, 3, 3) + timedelta(seconds=0.5)
        ok = ok and gt.read_small("b") == ["b"] and gt.read_small("b") == ["b"] and [a for a, _ in asked] == ["a", "b"]
        clk = Clock(at(THU, 10, 4, 25))
        asked.clear()
        gt = gate_of(M, clk, reader)
        gt.read("late")
        ok = ok and asked[0][1] == at(THU, 10, 7, 20)                                # a query never starts in the last 40 s of a cycle

        def failing(sql):
            clk.pass_(30.0)
            raise RuntimeError("roq.sh rc=3: ERROR: canceling statement due to statement timeout")
        try:
            gate_of(M, Clock(at(SAT, 10, 0)), failing).read("x")
            ok = False
        except M.Stop as ex:
            ok = ok and "a query failed" in str(ex)
        ok = ok and (M.QUIET_FROM_S, M.QUIET_TO_S, M.CYCLE_S, M.MIN_AVAILABLE_MB, M.MAX_LOAD, M.SLOW_S, M.SLOW_STOP, M.HOLDS) == (140, 260, 300, 800, 2.0, 12.0, 3, 10)
        return ok, "a query starts only in the quiet part of a cycle in market hours; the box and slow queries hold or stop it"
    cell("G", g)

    def week(clk=None):
        clk = clk or Clock(at(SAT, 10, 0))
        db = fake_db(clk)
        gt = gate_of(M, clk, db)
        cycles, _ = X4.cycles_of("NIFTY", gt.read_small)
        expiry, days = cycles[0]
        return gt, db, expiry, days

    def p():
        gt, db, expiry, days = week()
        rec = M.fetch_week("NIFTY", expiry, days, gt)
        direct = CO.week_data("NIFTY", days, expiry, W.world())
        meta, back = M.unpack(json.loads(json.dumps(rec)))
        c = M.counts(rec)
        ok = back == direct and c["days"] == 5 and c["checkpoints"] == 5 * 78 and c["runs"] == 5 * 75 and c["quotes"] == sum(len(x["run"]["rows"]) for d in days for x in direct[d] if x["run"])
        ok = ok and c["quotes"] > 5000 and any(x["run"] is None for x in back[days[0]]) and all(isinstance(k, Dec) for x in back[days[0]] if x["run"] for k, _ in x["run"]["rows"])
        ok = ok and (meta["symbol"], meta["expiry"], meta["days"], meta["lot"], meta["stop"]) == ("NIFTY", expiry, days, 65, at(days[-1], 15, 30)) and meta["rates"] == {("BROKERAGE_PER_ORDER", "ALL"): "20"}
        ok = ok and db.n["rows"] == 5 and db.n["chain"] == 10                       # two queries a day, as the loader asks
        stop, lot, rates = meta["stop"], meta["lot"], meta["rates"]
        ok = ok and M.faithful(rec, days, stop, lot, rates, direct)
        for spoil in (lambda r: r["cycles"][days[0].isoformat()][10][1][3][0].__setitem__(2, 0.01), lambda r: r["cycles"][days[1].isoformat()].pop(),
                      lambda r: r["cycles"][days[2].isoformat()][5].__setitem__(1, None), lambda r: r.__setitem__("lot", 75), lambda r: r["days"].pop(),
                      lambda r: r["cycles"][days[0].isoformat()][10][1].__setitem__(2, 1.0), lambda r: r["cycles"][days[0].isoformat()][10][1][3][0].__setitem__(3, None)):
            bad = json.loads(json.dumps(rec))
            spoil(bad)
            ok = ok and not M.faithful(bad, days, stop, lot, rates, direct)
        real_pack = M.pack
        try:                                                                         # a record that does not read back is not returned
            M.pack = lambda *a: dict(real_pack(*a), lot=1)
            try:
                M.fetch_week("NIFTY", expiry, days, week()[0])
                ok = False
            except M.Stop:
                pass
        finally:
            M.pack = real_pack
        with tempfile.TemporaryDirectory() as tmp:
            path = M.write_week(rec, tmp)
            ok = ok and path == os.path.join(tmp, f"NIFTY-{expiry}.json.gz") and M.load_week(path) == json.loads(json.dumps(rec)) and not os.path.exists(path + ".tmp")
            ok = ok and M.stored("NIFTY", expiry, days, tmp) and not M.stored("NIFTY", expiry, days[:-1], tmp) and not M.stored("SENSEX", expiry, days, tmp)
            ok = ok and not M.stored("NIFTY", "2026-11-24", days, tmp)
            with gzip.open(path, "wt", encoding="utf-8") as fh:
                json.dump(dict(rec, version="OLD"), fh)
            ok = ok and not M.stored("NIFTY", expiry, days, tmp)
            with open(path, "wb") as fh:
                fh.write(b"not a gzip file")
            ok = ok and not M.stored("NIFTY", expiry, days, tmp)
        # the window and the reserved days
        def refused(sym, d):
            try:
                M.allowed(sym, [d])
                return False
            except SystemExit:
                return True
        ok = ok and not refused("NIFTY", date(2026, 11, 26)) and refused("NIFTY", date(2026, 11, 27)) and refused("NIFTY", date(2026, 12, 2))
        ok = ok and not refused("SENSEX", date(2026, 11, 30)) and refused("SENSEX", date(2026, 12, 1)) and refused("SENSEX", date(2026, 11, 28))
        gt2, db2, _, _ = week()
        asked = db2.n["chain"]
        try:                                                                         # a week with a day that may not be read: refused before any query
            M.fetch_week("NIFTY", "2026-12-01", [date(2026, 11, 26), date(2026, 11, 27)], gt2)
            ok = False
        except SystemExit:
            ok = ok and db2.n["chain"] == asked and gt2.queries <= 2
        real = RS.refuse_reserved
        try:                                                                         # the window's end alone, the reserved-day rule set aside
            RS.refuse_reserved = lambda sym, d: None
            ok = ok and not refused("SENSEX", date(2026, 11, 30)) and refused("SENSEX", date(2026, 12, 1)) and refused("SENSEX", date(2026, 12, 4)) and refused("NIFTY", date(2026, 11, 27))
        finally:
            RS.refuse_reserved = real
        return ok, "a week reads back from its file as the loader gave it; a spoiled record is caught; the window's end and reserved days are refused"
    cell("P", p)

    def r():
        ok = True
        with tempfile.TemporaryDirectory() as tmp:
            clk = Clock(at(SAT, 10, 0))
            db = fake_db(clk)
            lines = []
            code = M.run(gate_of(M, clk, db), ("NIFTY",), tmp, lines.append)
            ok = ok and code == 1 and any("NOT COMPLETE" in x for x in lines) and "1 weeks listed (EXPECTED 13)" in lines[0]     # one week where thirteen are expected
            real = M.WEEKS
            M.WEEKS = 1
            try:
                files = [f for f in os.listdir(tmp) if f.endswith(".json.gz")]
                ok = ok and len(files) == 1 and db.n["chain"] == 10
                lines.clear()
                code = M.run(gate_of(M, clk, db), ("NIFTY",), tmp, lines.append)
                ok = ok and code == 0 and db.n["chain"] == 10 and any("already on file" in x for x in lines) and any("COMPLETE" in x and "NOT" not in x for x in lines)
                idx = json.load(open(os.path.join(tmp, "INDEX.json"), encoding="utf-8"))
                ok = ok and len(idx) == 1 and idx[0]["sha256"] == hashlib.sha256(open(os.path.join(tmp, files[0]), "rb").read()).hexdigest()
                ok = ok and (idx[0]["symbol"], idx[0]["days"], idx[0]["checkpoints"], idx[0]["runs"]) == ("NIFTY", 5, 390, 375) and idx[0]["first_day"] == "2026-11-11"
                # the verification, file only: positions built as the stored paths were
                rec = M.load_week(os.path.join(tmp, files[0]))
                meta, data = M.unpack(rec)
                days, expiry = meta["days"], meta["expiry"]
                ps = []
                for side, short, long_, entry_day in (("PUT", 23900, 23650, days[0]), ("CALL", 24250, 24500, days[0]), ("PUT", 23850, 23600, days[2])):
                    p = {"symbol": "NIFTY", "week": expiry, "method": "DELTA-0.30", "side": side, "cohort": 4, "short": Dec(short), "long": Dec(long_), "width": Dec(250),
                         "lot": 65, "exchange": "NSE", "entry_ts": at(entry_day, 10, 0), "wall_ok": True, "expiry_day": days[-1]}
                    p["path"] = ST.path_of(R1.legs_of(p), [c for d in days if d >= entry_day for c in data[d]], p["entry_ts"])
                    ps.append(p)
                pdir = os.path.join(tmp, "paths")
                os.makedirs(pdir)

                def stored_paths(positions, weeks=1):
                    with open(os.path.join(pdir, "S1-paths-NIFTY.json"), "w", encoding="utf-8") as fh:
                        json.dump(R1.jsonable({"version": "x", "symbol": "NIFTY", "weeks": weeks, "skipped": {}, "rates": [], "positions": positions}), fh)
                    out = []
                    return M.verify(("NIFTY",), tmp, pdir, out.append), out
                code, out = stored_paths(ps)
                ok = ok and code == 0 and "3 of 3 stored positions' paths equal the store" in out[0] and "VERIFIED" in out[-1] and "NOT" not in out[-1]
                ok = ok and len(ps[0]["path"]) == 390 - 9 and ps[0]["path"][0][1] == 1 and ps[0]["path"][0][2] is not None
                bent = [dict(p) for p in ps]
                bent[1]["path"] = [list(row) for row in ps[1]["path"]]
                bent[1]["path"][40][3] = (bent[1]["path"][40][3] or 0) + 0.05
                code, out = stored_paths(bent)
                ok = ok and code == 1 and "2 of 3" in out[0] and "NOT VERIFIED" in out[-1]
                code, out = stored_paths([dict(p, lot=75) for p in ps])
                ok = ok and code == 1 and "0 of 3" in out[0]
                code, out = stored_paths(ps + [dict(ps[0], week="2026-11-24")], weeks=2)                 # a week that is not on file
                ok = ok and code == 1 and "(1 in weeks not on file)" in out[0]
                code, out = stored_paths(ps, weeks=2)                                                    # fewer weeks met than the stored file names
                ok = ok and code == 1
            finally:
                M.WEEKS = real
        with tempfile.TemporaryDirectory() as tmp:                                   # a query fails part-way: nothing half-written, and it says so
            clk = Clock(at(SAT, 10, 0))
            lines = []
            code = M.run(gate_of(M, clk, fake_db(clk, fail_at=5)), ("NIFTY",), tmp, lines.append)
            ok = ok and code == 3 and any("STOPPED" in x and "resumes" in x for x in lines) and not [f for f in os.listdir(tmp) if f.endswith((".gz", ".tmp"))]
        for slow, want, word in ((None, 0, "PROBE OK"), (15.0, 2, "PROBE SLOW")):
            clk = Clock(at(SAT, 10, 0))
            db = fake_db(clk, slow_rows=slow)
            with contextlib.redirect_stdout(io.StringIO()) as out:
                code = M.probe(gate_of(M, clk, db), ("NIFTY",))
            text = out.getvalue()
            ok = ok and code == want and word in text and db.n["chain"] == 2 and "one day timed (NIFTY 2026-11-11): 2 queries" in text and "75 runs" in text and "5 days" in text
        clk = Clock(at(THU, 10, 0, 30))                                              # in market hours every chain query starts in a quiet part
        starts = []
        db = fake_db(clk, cost=10.0)

        def watched(sql):
            starts.append(clk.t)
            return db(sql)
        with tempfile.TemporaryDirectory() as tmp:
            M.run(gate_of(M, clk, watched), ("NIFTY",), tmp, lambda x: None)
        offs = [(t.minute % 5) * 60 + t.second + t.microsecond / 1e6 for t in starts]
        ok = ok and len(starts) >= 12 and all(140 <= o <= 260 for o in offs) and starts[-1] > at(THU, 10, 5)     # more than one cycle was needed
        return ok, "a week on file is not fetched again; a stop and an incomplete store say so; the probe reads one day; the verification compares row for row"
    cell("R", r)
    return res


MUTANTS = [
    ("the quiet part starts at the mark", "QUIET_FROM_S, QUIET_TO_S = 140, 260", "QUIET_FROM_S, QUIET_TO_S = 0, 260", "G"),
    ("the quiet part runs to the next mark", "QUIET_FROM_S, QUIET_TO_S = 140, 260", "QUIET_FROM_S, QUIET_TO_S = 140, 300", "G"),
    ("a weekend counts as market hours", "    return t.weekday() < 5 and MARKET_FROM <= t.time() < MARKET_TO", "    return MARKET_FROM <= t.time() < MARKET_TO", "G"),
    ("market hours end at 15:30", "MARKET_FROM, MARKET_TO = time(8, 30), time(15, 55)", "MARKET_FROM, MARKET_TO = time(8, 30), time(15, 30)", "G"),
    ("a query late in a cycle starts at once", "        return mark + timedelta(seconds=CYCLE_S + QUIET_FROM_S)", "        return t", "G"),
    ("a query early in a cycle starts at once", "            return mark + timedelta(seconds=QUIET_FROM_S)", "            return t", "G"),
    ("the gate waits even when told not to", "        if not self.wait or not market_hours(t):", "        if not market_hours(t):", "G"),
    ("the gate never waits", "        if not self.wait or not market_hours(t):", "        if True:", "G"),
    ("a sit-out is forgotten", "        if self.not_before is not None and t < self.not_before:", "        if False:", "G"),
    ("the box is not looked at", "            if mb >= MIN_AVAILABLE_MB and load <= MAX_LOAD:", "            if True:", "G"),
    ("the load is not looked at", "            if mb >= MIN_AVAILABLE_MB and load <= MAX_LOAD:", "            if mb >= MIN_AVAILABLE_MB:", "G"),
    ("the memory is not looked at", "            if mb >= MIN_AVAILABLE_MB and load <= MAX_LOAD:", "            if load <= MAX_LOAD:", "G"),
    ("a short box never stops the run", "            if held > HOLDS:", "            if False:", "G"),
    ("slow queries never stop the run", "        if self.slow >= SLOW_STOP:", "        if False:", "G"),
    ("a fast query does not clear the count", "        if seconds <= SLOW_S:\n            self.slow = 0\n            return", "        if seconds <= SLOW_S:\n            return", "G"),
    ("a slow query sits out nothing", "            self.not_before = t - timedelta(seconds=off) + timedelta(seconds=CYCLE_S + QUIET_TO_S + 1)", "            self.not_before = None", "G"),
    ("the slow line is a minute", "SLOW_S, SLOW_STOP = 12.0, 3", "SLOW_S, SLOW_STOP = 60.0, 3", "G"),
    ("no pause between queries", "        self.after(self.timer() - t0)\n        self.sleep(PAUSE_S)", "        self.after(self.timer() - t0)", "G"),
    ("the small queries are asked every time", "        if sql not in self.small:", "        if True:", "G"),
    ("a failed query is not a stop", "        except RuntimeError as ex:                               # the reader's own failure, a statement over its 30 s among them\n            raise Stop(", "        except KeyError as ex:\n            raise Stop(", "G"),
    ("the query is not timed", "        self.after(self.timer() - t0)", "        self.after(0.0)", "G"),
    ("a blank checkpoint is lost on the way back", '            out.append({"cycle_ts": datetime.fromisoformat(ts), "run": r})', '            if r is not None:\n                out.append({"cycle_ts": datetime.fromisoformat(ts), "run": r})', "P"),
    ("the ask is stored as the bid", '[[str(k), typ, q.get("bid"), q.get("ask")] for', '[[str(k), typ, q.get("bid"), q.get("bid")] for', "P"),
    ("the index level is not stored", '                run["run_id"], run["run_ts"].isoformat(), run["spot"],', '                run["run_id"], run["run_ts"].isoformat(), None,', "P"),
    ("the read-back check passes anything", '    return back == {d: data[d] for d in days} and (meta["days"], meta["stop"], meta["lot"], meta["rates"]) == (days, stop, lot, dict(rates))', "    return True", "P"),
    ("the read-back check leaves the lot out", '(meta["days"], meta["stop"], meta["lot"], meta["rates"]) == (days, stop, lot, dict(rates))', '(meta["days"], meta["stop"], meta["rates"]) == (days, stop, dict(rates))', "P"),
    ("a record that does not read back is written", "    if not faithful(rec, days, stop, lot, rates, data):", "    if False:", "P"),
    ("a day past the window's end is read", "        if d >= end:", "        if False:", "P"),
    ("the window's end itself is read", "        if d >= end:", "        if d > end:", "P"),
    ("a reserved day is read", "            raise SystemExit(f\"REFUSED: {symbol} {d} is at or after the research window's end {end}\")\n        RS.refuse_reserved(symbol, d)",
     "            raise SystemExit(f\"REFUSED: {symbol} {d} is at or after the research window's end {end}\")", "P"),
    ("another week is taken as already stored", '    return (rec.get("version"), rec.get("symbol"), rec.get("expiry"), rec.get("days")) == (VERSION, symbol, expiry, [d.isoformat() for d in days])', "    return True", "P"),
    ("the days are not checked before a week is fetched", "    allowed(symbol, days)\n    stop = PA.stop_ts(symbol, expiry, gate.read_small)", "    stop = PA.stop_ts(symbol, expiry, gate.read_small)", "P"),
    ("a stored week is fetched again", "                if stored(sym, expiry, days, out_dir):", "                if False:", "R"),
    ("a stopped run is reported as done", '        log(f"   STOPPED: {ex}. {done} weeks are on file; the same command resumes.")\n        return 3', '        log(f"   STOPPED: {ex}. {done} weeks are on file; the same command resumes.")\n        return 0', "R"),
    ("an incomplete store is reported complete", "    whole = done == listed == WEEKS * len(symbols)", "    whole = True", "R"),
    ("the probe never says slow", "    ok = gate.longest <= SLOW_S", "    ok = True", "R"),
    ("the probe reads the whole week", "    data = CO.week_data(sym, days[:1], expiry, gate.read)", "    data = CO.week_data(sym, days, expiry, gate.read)", "R"),
    ("the verification passes a path that differs", '                same += rebuilt == p["path"] and meta["lot"] == p["lot"]', "                same += 1", "R"),
    ("the verification does not look at the lot", '                same += rebuilt == p["path"] and meta["lot"] == p["lot"]', '                same += rebuilt == p["path"]', "R"),
    ("a week that is not on file is passed over in silence", "                missing += len(mine)\n                continue", "                continue", "R"),
    ("the verification passes a missing week", '        ok = same == n and len(weeks) == store["weeks"]', "        ok = True", "R"),
    ("the verification does not count the weeks", '        ok = same == n and len(weeks) == store["weeks"]', "        ok = same == n", "R"),
    ("the index carries the hash of the name", 'sha256=hashlib.sha256(open(path, "rb").read()).hexdigest()))', "sha256=hashlib.sha256(name.encode()).hexdigest()))", "R"),
    ("the chain queries go round the gate", "    data = CO.week_data(symbol, days, expiry, gate.read)\n    rec = pack(", "    data = CO.week_data(symbol, days, expiry, gate._read)\n    rec = pack(", "R"),
]


def main() -> int:
    base = cells()
    for name, ok, note in base:
        print(f"  {'PASS' if ok else 'FAIL'} {name} {note}")
    caught = 0
    for label, old, new, cell_name in MUTANTS:
        if SRC.count(old) != 1:
            print(f"  BAD MUTANT (anchor count {SRC.count(old)}): {label}")
            continue
        mod = types.ModuleType("mutant")
        mod.__file__ = str(REPO / "run_chain_store.py")
        exec(compile(SRC.replace(old, new), "mutant", "exec"), mod.__dict__)
        hit = any(n == cell_name and not ok for n, ok, _ in cells(mod, cell_name))
        caught += hit
        print(f"  {'caught' if hit else 'MISSED'} mutant: {label} (cell {cell_name})")
    good = all(ok for _, ok, _ in base) and caught == len(MUTANTS)
    print(f"CHAINSTORE {'PASS' if good else 'FAIL'} ({sum(ok for _, ok, _ in base)}/{len(base)} cells; mutants caught {caught}/{len(MUTANTS)})")
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main())
