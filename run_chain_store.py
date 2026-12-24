#!/usr/bin/env python3
"""CHAIN-STORE: the thirteen weeks' option quotes, read once from the database into files, slowly. No result.

Why. Every replay so far can open a position only at 10:00, because the stored baseline paths hold that day's two
strikes and nothing else. With bid and ask stored for the whole band of strikes at every 5-minute checkpoint, a later
test can open a position at any checkpoint, at strikes chosen then, from files alone.

What it reads (read-only, as merdian_ro through bin/roq.sh). For each index and each complete, unreserved weekly cycle
of the thirteen weeks (the same list as the stored paths: run_x4_x3.cycles_of), exactly what the stored paths were built
from: run_co1_overlay.week_data (the front expiry's runs of each day and, for strikes within 5 % of the week's lowest
and highest index, bid and ask of every put and call), the contract stop, the lot and the charge rates. Nothing at or
after run_x1_put_wall.WINDOW_END; every day passes replay_situations.refuse_reserved.

How it stays out of the way in market hours (weekdays 08:30 to 15:55 IST):
  - one query at a time, each bounded to one index, one expiry and one day (the loader's own two queries a day);
  - a query starts only in the quiet part of each 5-minute cycle, from 2 min 20 s to 4 min 20 s after the mark; the
    reader's own 30-second statement limit then ends it before the next mark;
  - before each query the box must have MIN_AVAILABLE_MB of memory available and a 1-minute load at or under MAX_LOAD;
    if not, it waits, and after HOLDS waits it stops;
  - a query slower than SLOW_S makes it sit out the next cycle; SLOW_STOP slow queries in a row stop the run;
  - one week is held in memory, checked, written and freed; the caller sets `ulimit -v`;
  - a week already written is skipped, so a stopped run resumes where it left off.
Outside those hours it does not wait for the quiet part; the other limits still hold.

  python3 run_chain_store.py --probe     the list of weeks and one timed day; nothing is written
  python3 run_chain_store.py             the run (resumes)
  python3 run_chain_store.py --verify    file only: every stored baseline path rebuilt from the store, row for row
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import sys
import time as clock
from datetime import date, datetime, time, timedelta

ENGINE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ENGINE)
import replay_situations as RS  # noqa: E402
import run_co1_overlay as CO  # noqa: E402
import run_pa1_premium as PA  # noqa: E402
import run_s1 as R  # noqa: E402
import run_x1_put_wall as X1  # noqa: E402
import run_x4_x3 as X4  # noqa: E402
from merdian_compute.situations import stops as ST  # noqa: E402
from merdian_compute.situations.premium import D  # noqa: E402

VERSION = "CHAINSTORE-v1"
OUT_DIR = os.path.join(ENGINE, "runtime", "chain_store")
SYMBOLS = ("NIFTY", "SENSEX")
WEEKS = 13                                                       # the stored paths hold thirteen weeks an index
CYCLE_S = 300
QUIET_FROM_S, QUIET_TO_S = 140, 260                              # seconds after each 5-minute mark
MARKET_FROM, MARKET_TO = time(8, 30), time(15, 55)
MIN_AVAILABLE_MB, MAX_LOAD = 800, 2.0
HOLD_S, HOLDS = 30, 10
SLOW_S, SLOW_STOP = 12.0, 3
PAUSE_S = 1.0


class Stop(Exception):
    """The run must end now. Weeks already written are kept."""


def box_reading() -> tuple:
    """(memory available in MB, 1-minute load)."""
    with open("/proc/meminfo", encoding="ascii") as fh:
        kb = next(int(line.split()[1]) for line in fh if line.startswith("MemAvailable:"))
    return kb // 1024, os.getloadavg()[0]


def market_hours(t: datetime) -> bool:
    return t.weekday() < 5 and MARKET_FROM <= t.time() < MARKET_TO


class Gate:
    """Lets one query through at a time, when it may start. The clock, the sleep and the box reading are passed in."""

    def __init__(self, read, now=lambda: datetime.now(RS.IST), sleep=clock.sleep, box=box_reading, wait=True, timer=clock.monotonic):
        self._read, self.now, self.sleep, self.box, self.wait, self.timer = read, now, sleep, box, wait, timer
        self.not_before, self.slow, self.queries, self.seconds, self.longest, self.waited, self.small = None, 0, 0, 0.0, 0.0, 0.0, {}

    def next_start(self, t: datetime) -> datetime:
        """The earliest moment, at or after t, at which a query may start."""
        if self.not_before is not None and t < self.not_before:
            t = self.not_before
        if not self.wait or not market_hours(t):
            return t
        off = (t.minute % 5) * 60 + t.second + t.microsecond / 1e6
        mark = t - timedelta(seconds=off)
        if off < QUIET_FROM_S:
            return mark + timedelta(seconds=QUIET_FROM_S)
        if off <= QUIET_TO_S:
            return t
        return mark + timedelta(seconds=CYCLE_S + QUIET_FROM_S)

    def before(self) -> None:
        held = 0
        while True:
            t = self.now()
            start = self.next_start(t)
            if start > t:
                gap = (start - t).total_seconds()
                self.waited += gap
                self.sleep(gap)
                continue
            mb, load = self.box()
            if mb >= MIN_AVAILABLE_MB and load <= MAX_LOAD:
                return
            held += 1
            if held > HOLDS:
                raise Stop(f"the box stayed short of memory or busy ({mb} MB available, load {load:.2f})")
            self.waited += HOLD_S
            self.sleep(HOLD_S)

    def after(self, seconds: float) -> None:
        self.queries += 1
        self.seconds += seconds
        self.longest = max(self.longest, seconds)
        if seconds <= SLOW_S:
            self.slow = 0
            return
        self.slow += 1
        if self.slow >= SLOW_STOP:
            raise Stop(f"{SLOW_STOP} queries in a row took over {SLOW_S:.0f} s (the last {seconds:.1f} s): the database is busy")
        t = self.now()
        if self.wait and market_hours(t):                        # sit out the next cycle
            off = (t.minute % 5) * 60 + t.second + t.microsecond / 1e6
            self.not_before = t - timedelta(seconds=off) + timedelta(seconds=CYCLE_S + QUIET_TO_S + 1)
        else:
            self.not_before = t + timedelta(seconds=60)

    def read(self, sql: str) -> list:
        self.before()
        t0 = self.timer()
        try:
            rows = self._read(sql)
        except RuntimeError as ex:                               # the reader's own failure, a statement over its 30 s among them
            raise Stop(f"a query failed after {self.timer() - t0:.1f} s ({str(ex)[:160]})")
        self.after(self.timer() - t0)
        self.sleep(PAUSE_S)
        return rows

    def read_small(self, sql: str) -> list:
        """The same, remembered: the reference queries are asked again for every week."""
        if sql not in self.small:
            self.small[sql] = self.read(sql)
        return self.small[sql]


# ------------------------------------------------------------------ one week, to and from a file
def pack(symbol: str, expiry: str, days: list, stop: datetime, lot: int, rates: dict, data: dict) -> dict:
    cycles = {}
    for d in days:
        out = []
        for c in data[d]:
            run = c["run"]
            out.append([c["cycle_ts"].isoformat(), None if run is None else [
                run["run_id"], run["run_ts"].isoformat(), run["spot"],
                [[str(k), typ, q.get("bid"), q.get("ask")] for (k, typ), q in sorted(run["rows"].items())]]])
        cycles[d.isoformat()] = out
    return {"version": VERSION, "symbol": symbol, "expiry": expiry, "days": [d.isoformat() for d in days], "stop": stop.isoformat(),
            "lot": lot, "rates": [[k[0], k[1], v] for k, v in sorted(rates.items())], "cycles": cycles}


def unpack(rec: dict) -> tuple:
    """(meta, data): data is what run_co1_overlay.week_data returned."""
    data = {}
    for day, cycles in rec["cycles"].items():
        out = []
        for ts, run in cycles:
            r = None
            if run is not None:
                run_id, run_ts, spot, rows = run
                r = {"run_id": run_id, "run_ts": datetime.fromisoformat(run_ts), "expiry": rec["expiry"], "spot": spot,
                     "rows": {(D(k), typ): {"bid": b, "ask": a} for k, typ, b, a in rows}}
            out.append({"cycle_ts": datetime.fromisoformat(ts), "run": r})
        data[date.fromisoformat(day)] = out
    meta = {"symbol": rec["symbol"], "expiry": rec["expiry"], "days": [date.fromisoformat(d) for d in rec["days"]],
            "stop": datetime.fromisoformat(rec["stop"]), "lot": rec["lot"], "rates": {(i, e): v for i, e, v in rec["rates"]}}
    return meta, data


def counts(rec: dict) -> dict:
    cyc = [c for day in rec["cycles"].values() for c in day]
    return {"days": len(rec["days"]), "checkpoints": len(cyc), "runs": sum(1 for _, run in cyc if run is not None),
            "quotes": sum(len(run[3]) for _, run in cyc if run is not None)}


def faithful(rec: dict, days: list, stop: datetime, lot: int, rates: dict, data: dict) -> bool:
    """What would be read back from the file equals what the database gave."""
    meta, back = unpack(json.loads(json.dumps(rec)))
    return back == {d: data[d] for d in days} and (meta["days"], meta["stop"], meta["lot"], meta["rates"]) == (days, stop, lot, dict(rates))


def week_path(symbol: str, expiry: str, out_dir: str = None) -> str:
    return os.path.join(out_dir or OUT_DIR, f"{symbol}-{expiry}.json.gz")


def load_week(path: str) -> dict:
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def stored(symbol: str, expiry: str, days: list, out_dir: str = None) -> bool:
    """A whole week of this index and expiry, with these days, is already on file."""
    path = week_path(symbol, expiry, out_dir)
    if not os.path.exists(path):
        return False
    try:
        rec = load_week(path)
    except (OSError, ValueError, EOFError):
        return False
    return (rec.get("version"), rec.get("symbol"), rec.get("expiry"), rec.get("days")) == (VERSION, symbol, expiry, [d.isoformat() for d in days])


def write_week(rec: dict, out_dir: str = None) -> str:
    path = week_path(rec["symbol"], rec["expiry"], out_dir)
    tmp = path + ".tmp"
    with gzip.open(tmp, "wt", encoding="utf-8") as fh:
        json.dump(rec, fh, separators=(",", ":"))
    os.replace(tmp, path)
    return path


def allowed(symbol: str, days: list) -> None:
    """Belt to cycles_of's own refusal: no day at or after the window's end, none reserved."""
    end = date.fromisoformat(X1.WINDOW_END[symbol])
    for d in days:
        if d >= end:
            raise SystemExit(f"REFUSED: {symbol} {d} is at or after the research window's end {end}")
        RS.refuse_reserved(symbol, d)


def fetch_week(symbol: str, expiry: str, days: list, gate: Gate) -> dict:
    allowed(symbol, days)
    stop = PA.stop_ts(symbol, expiry, gate.read_small)
    lot, rates, _ = X1.reference_tables(symbol, expiry, gate.read_small)
    data = CO.week_data(symbol, days, expiry, gate.read)
    rec = pack(symbol, expiry, days, stop, lot, rates, data)
    if not faithful(rec, days, stop, lot, rates, data):
        raise Stop(f"{symbol} {expiry}: the record does not read back as it was read; nothing written for this week")
    return rec


# ------------------------------------------------------------------ the three modes
def weeks_of(symbol: str, gate: Gate) -> list:
    cycles, _ = X4.cycles_of(symbol, gate.read_small)
    for _, days in cycles:
        allowed(symbol, days)
    return cycles


def probe(gate: Gate, symbols=SYMBOLS) -> int:
    total = 0
    for sym in symbols:
        cycles = weeks_of(sym, gate)
        n_days = sum(len(days) for _, days in cycles)
        total += n_days
        print(f"   {sym}: {len(cycles)} weeks ({'as expected' if len(cycles) == WEEKS else f'EXPECTED {WEEKS}'}), {n_days} days, "
              f"{cycles[0][1][0]} to {cycles[-1][1][-1]}" if cycles else f"   {sym}: no weeks listed")
    sym = symbols[0]
    expiry, days = weeks_of(sym, gate)[0]
    q0, s0 = gate.queries, gate.seconds
    data = CO.week_data(sym, days[:1], expiry, gate.read)
    n, secs = gate.queries - q0, gate.seconds - s0
    runs = [c["run"] for c in data[days[0]] if c["run"] is not None]
    per = secs / n if n else 0.0
    a_cycle = max(1.0, (QUIET_TO_S - QUIET_FROM_S) / (per + PAUSE_S))                # queries that fit one quiet part
    print(f"   one day timed ({sym} {days[0]}): {n} queries, {secs:.1f} s, longest {gate.longest:.1f} s; {len(runs)} runs, {sum(len(r['rows']) for r in runs)} quotes")
    print(f"   the run: about {2 * total} queries, about {per * 2 * total / 60:.0f} minutes of query time; in market hours about "
          f"{2 * total / a_cycle * CYCLE_S / 3600:.1f} hours by the clock")
    ok = gate.longest <= SLOW_S
    print(f"   {'PROBE OK: no query over ' + format(SLOW_S, '.0f') + ' s' if ok else 'PROBE SLOW: do not start the run in market hours'}")
    return 0 if ok else 2


def run(gate: Gate, symbols=SYMBOLS, out_dir: str = None, log=print) -> int:
    out_dir = out_dir or OUT_DIR
    os.makedirs(out_dir, exist_ok=True)
    done, listed = 0, 0
    try:
        for sym in symbols:
            cycles = weeks_of(sym, gate)
            listed += len(cycles)
            log(f"   {sym}: {len(cycles)} weeks listed ({'as expected' if len(cycles) == WEEKS else f'EXPECTED {WEEKS}'})")
            for expiry, days in cycles:
                if stored(sym, expiry, days, out_dir):
                    done += 1
                    log(f"   {sym} {expiry}: already on file")
                    continue
                q0, s0 = gate.queries, gate.seconds
                rec = fetch_week(sym, expiry, days, gate)
                path = write_week(rec, out_dir)
                done += 1
                c = counts(rec)
                log(f"   {sym} {expiry}: {c['days']} days, {c['checkpoints']} checkpoints, {c['runs']} runs, {c['quotes']} quotes; "
                    f"{gate.queries - q0} queries, {gate.seconds - s0:.1f} s; written {os.path.getsize(path) // 1024} KB; "
                    f"{gate.now().strftime('%H:%M:%S')}")
                del rec
    except Stop as ex:
        log(f"   STOPPED: {ex}. {done} weeks are on file; the same command resumes.")
        return 3
    index = write_index(out_dir)
    whole = done == listed == WEEKS * len(symbols)
    log(f"   {done} of {listed} weeks on file; {gate.queries} queries, {gate.seconds:.0f} s of query time, longest {gate.longest:.1f} s, waited {gate.waited / 60:.0f} min")
    log(f"   index written ({len(index)} files). {'COMPLETE' if whole else 'NOT COMPLETE: ' + str(WEEKS * len(symbols)) + ' weeks expected'}")
    return 0 if whole else 1


def write_index(out_dir: str = None) -> list:
    out_dir = out_dir or OUT_DIR
    rows = []
    for name in sorted(os.listdir(out_dir)):
        if name.endswith(".json.gz"):
            path = os.path.join(out_dir, name)
            rec = load_week(path)
            rows.append(dict(counts(rec), file=name, symbol=rec["symbol"], expiry=rec["expiry"], first_day=rec["days"][0], last_day=rec["days"][-1],
                             sha256=hashlib.sha256(open(path, "rb").read()).hexdigest()))
    with open(os.path.join(out_dir, "INDEX.json"), "w", encoding="utf-8") as fh:
        json.dump(rows, fh, indent=1)
    return rows


def verify(symbols=SYMBOLS, out_dir: str = None, paths_dir: str = None, log=print) -> int:
    """File only. Every stored baseline position's path, rebuilt from the store, against the stored path."""
    out_dir, paths_dir, ok_all = out_dir or OUT_DIR, paths_dir or R.OUT_DIR, True
    for sym in symbols:
        with open(os.path.join(paths_dir, f"S1-paths-{sym}.json"), encoding="utf-8") as fh:
            store = json.load(fh)
        weeks, on_file, same, missing = sorted({p["week"] for p in store["positions"]}), 0, 0, 0
        for wk in weeks:                                         # one week in memory at a time
            mine = [p for p in store["positions"] if p["week"] == wk]
            path = week_path(sym, wk, out_dir)
            if not os.path.exists(path):
                missing += len(mine)
                continue
            on_file += 1
            meta, data = unpack(load_week(path))
            for p in mine:
                entry = datetime.fromisoformat(p["entry_ts"])
                cyc = [c for d in meta["days"] if d >= entry.date() for c in data[d]]
                rebuilt = json.loads(json.dumps(R.jsonable(ST.path_of(R.legs_of(p), cyc, entry))))
                same += rebuilt == p["path"] and meta["lot"] == p["lot"]
            del meta, data
        n = len(store["positions"])
        ok = same == n and len(weeks) == store["weeks"]
        ok_all &= ok
        log(f"   {sym}: {same} of {n} stored positions' paths equal the store, row for row ({missing} in weeks not on file); "
            f"weeks {on_file} of {store['weeks']}: {'YES' if ok else 'NO'}")
    log(f"   {'VERIFIED: the store holds what the stored paths were built from' if ok_all else 'NOT VERIFIED'}")
    return 0 if ok_all else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--no-wait", action="store_true", help="do not wait for the quiet part of the cycle (outside market hours this is already so)")
    a = ap.parse_args()
    if a.verify:
        print(f"{VERSION} verify. File only.")
        return verify()
    gate = Gate(RS.psql_json, wait=not a.no_wait)
    t = gate.now()
    mb, load = gate.box()
    print(f"{VERSION} {'probe' if a.probe else 'run'}. {t.strftime('%a %d %b %Y %H:%M:%S')} IST; market hours: {'YES' if market_hours(t) else 'NO'}; "
          f"waits for the quiet part of each cycle: {'YES' if gate.wait and market_hours(t) else 'NO'}; box: {mb} MB available, load {load:.2f}. Read-only. No result is computed.")
    try:
        return probe(gate) if a.probe else run(gate)
    except Stop as ex:
        print(f"   STOPPED: {ex}.")
        return 3


if __name__ == "__main__":
    sys.exit(main())
