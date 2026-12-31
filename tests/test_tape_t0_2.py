#!/usr/bin/env python3
"""Tape T0.2 guards (docs/tape/T0_2_recorder_1545_plan.md section 2): the regular session runs to 15:45 IST and the
recorder stops at 15:55; contracts expiring today and the spot index end at 15:30; the watchdog is armed 09:15-15:45; the
daily report does not count expected silence; install / stage / rehearsal / rollback refuse Mon-Fri 08:30-16:00; the
one-command rollback; run_offline.sh names the T0.1 / T0.2 / gate suites. Offline: no network, no credentials, no
kiteconnect. Reuses the T0 / T0.1 fakes by importing those test files from the tree under test.

  python3 tests/test_tape_t0_2.py [--root DIR] [--repo DIR] [--only GUARD]

--root runs the guards against another copy of the tree (tests/tape_t0_2_mutants.py uses it); --repo is a git checkout
holding commit bedced5 (the rollback guard archives the previous build from it; default --root).
Every expected value is written from the ruling or the scripted inputs (the belief), never taken from a run.
Rule 23 (CLAUDE.md): refuses an unlimited `ulimit -v` where `resource` exists, and Mon-Fri 08:30-16:00 IST (the recorder
now records to 15:55) unless TAPE_RULE23_OVERRIDE_R1=1 (operator ruling R-1, Local machine only).
Last line: "TAPE T0.2 PASS (G/G guards, H host-skipped cells)" or "TAPE T0.2 FAIL ...". Exit 0 / 1.
"""
import argparse
import csv
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import traceback
from datetime import date, datetime, timedelta, timezone

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ap.add_argument("--repo", default=None)
ap.add_argument("--only", default=None)
ARGS = ap.parse_args()
ROOT = os.path.abspath(ARGS.root)
REPO = os.path.abspath(ARGS.repo or ARGS.root)
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "tests", "tape_t1a"))
IST = timezone(timedelta(hours=5, minutes=30))


def rule23():
    try:
        import resource
        if resource.getrlimit(resource.RLIMIT_AS)[0] == resource.RLIM_INFINITY:
            print("REFUSED: rule 23 - run under ( ulimit -v 2000000; ... )")
            return 2
    except ImportError:
        pass
    now = datetime.now(IST)
    if now.weekday() < 5 and 830 <= now.hour * 100 + now.minute < 1600:
        if os.environ.get("TAPE_RULE23_OVERRIDE_R1") == "1":
            print("RULE23 WINDOW LIFTED by operator ruling R-1 (2026-11-03): Local machine, not the retail box")
            return 0
        print("REFUSED: rule 23 - fixture tests blocked 08:30-16:00 IST on weekdays (Local: set TAPE_RULE23_OVERRIDE_R1=1 under ruling R-1)")
        return 2
    return 0


if rule23():
    sys.exit(2)


def _load(name, rel):
    saved = sys.argv
    sys.argv = [os.path.basename(rel), "--root", ROOT]
    try:
        spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.argv = saved


T01 = _load("tape_t0_1_tests", os.path.join("tests", "test_tape_t0_1.py"))
T0 = T01.T0
ist_ns, idx_pkt, full_pkt, tmpdir, FakeS3 = T0.ist_ns, T0.idx_pkt, T0.full_pkt, T0.tmpdir, T0.FakeS3
make_rec, at, beat = T01.make_rec, T01.at, T01.beat

from services.tape_runner import config  # noqa: E402
from services.tape_runner import session  # noqa: E402

NS = 10 ** 9
DN = T01.DN                 # 2026-11-03, an ordinary Tuesday (T0 fake instruments)
DS = T01.DS                 # 2026-11-08, Muhurat (calendar close 15:40)
HOST_SKIPS = []             # cells this host cannot run; printed, never counted as a pass

# ---------------------------------------------------------------------------------------------------- the ruling
# Regular profile (operator ruling): open 09:15, close 15:45, stop = close + 10 = 15:55, start / resolve / options /
# closed_check / giveup unchanged; contracts expiring today and the spot index end at 15:30.
RULED = {"start": "08:50", "resolve": "08:55", "options": "09:00", "closed_check": "09:20", "session_start": "09:15",
         "session_end": "15:45", "stop": "15:55", "resolve_giveup": "09:10", "expiring_end": "15:30"}
TIMING_KEYS = ("start", "resolve", "options", "closed_check", "session_start", "session_end", "stop", "resolve_giveup")


def _mins(hm):
    return int(hm[:2]) * 60 + int(hm[3:5])


def _hm(m):
    return "%02d:%02d" % divmod(m, 60)


# Expiries per case date, written from the ruling (weekly SENSEX Thursday, weekly NIFTY Tuesday, DEC monthlies NIFTY
# 2026-12-29 and SENSEX 2026-12-31). One past expiry each, so "minimum expiry >= today" is exercised.
D = date.fromisoformat
CASES = {
    "2026-12-10": {"NIFTY": {"opt": ["2026-12-08", "2026-12-15", "2026-12-22"], "fut": ["2026-12-29", "2027-01-26"]},
                   "SENSEX": {"opt": ["2026-12-03", "2026-12-10", "2026-12-17"], "fut": ["2026-12-31", "2027-01-28"]}},
    "2026-12-15": {"NIFTY": {"opt": ["2026-12-08", "2026-12-15", "2026-12-22"], "fut": ["2026-12-29", "2027-01-26"]},
                   "SENSEX": {"opt": ["2026-12-10", "2026-12-17", "2026-12-24"], "fut": ["2026-12-31", "2027-01-28"]}},
    "2026-12-29": {"NIFTY": {"opt": ["2026-12-22", "2026-12-29", "2027-01-05"], "fut": ["2026-12-29", "2027-01-26"]},
                   "SENSEX": {"opt": ["2026-12-24", "2026-12-31", "2027-01-07"], "fut": ["2026-12-31", "2027-01-28"]}},
    "2026-12-31": {"NIFTY": {"opt": ["2026-12-29", "2027-01-05", "2027-01-12"], "fut": ["2027-01-26", "2027-02-23"]},
                   "SENSEX": {"opt": ["2026-12-24", "2026-12-31", "2027-01-07"], "fut": ["2026-12-31", "2027-01-28"]}},
}
# The belief: per (date, symbol) the end of the index, the front future, the front options and the symbol (latest).
EXPECTED_END = {
    ("2026-12-10", "SENSEX"): {"IDX": "15:30", "FUT": "15:45", "OPT": "15:30", "symbol": "15:45"},
    ("2026-12-10", "NIFTY"): {"IDX": "15:30", "FUT": "15:45", "OPT": "15:45", "symbol": "15:45"},
    ("2026-12-15", "NIFTY"): {"IDX": "15:30", "FUT": "15:45", "OPT": "15:30", "symbol": "15:45"},
    ("2026-12-15", "SENSEX"): {"IDX": "15:30", "FUT": "15:45", "OPT": "15:45", "symbol": "15:45"},
    ("2026-12-29", "NIFTY"): {"IDX": "15:30", "FUT": "15:30", "OPT": "15:30", "symbol": "15:30"},
    ("2026-12-29", "SENSEX"): {"IDX": "15:30", "FUT": "15:45", "OPT": "15:45", "symbol": "15:45"},
    ("2026-12-31", "SENSEX"): {"IDX": "15:30", "FUT": "15:30", "OPT": "15:30", "symbol": "15:30"},
    ("2026-12-31", "NIFTY"): {"IDX": "15:30", "FUT": "15:45", "OPT": "15:45", "symbol": "15:45"},
}
STRIKES = {"NIFTY": [24000 + 50 * i for i in range(41)], "SENSEX": [78000 + 100 * i for i in range(41)]}
EXCH = {"NIFTY": "NFO", "SENSEX": "BFO"}


def front(day, sym, kind):
    return min(e for e in CASES[day][sym][kind] if D(e) >= D(day))


class DecKite(T0.FakeKite):
    """FakeKite whose instrument dump carries the December expiries of CASES[day]."""

    def __init__(self, day, **kw):
        super().__init__(**kw)
        self.day = day
        self.tok = {}
        dump = {"NFO": [], "BFO": []}
        t = 500000
        for sym, c in CASES[day].items():
            seg = EXCH[sym]
            for exp in c["opt"]:
                for k in STRIKES[sym]:
                    for ot in ("CE", "PE"):
                        t += 1
                        dump[seg].append({"instrument_token": t, "name": sym, "segment": seg + "-OPT", "exchange": seg,
                                          "instrument_type": ot, "strike": float(k), "expiry": D(exp),
                                          "tradingsymbol": "%s%s%d%s" % (sym, exp, k, ot)})
                        self.tok[(sym, exp, k, ot)] = t
            for exp in c["fut"]:
                t += 1
                dump[seg].append({"instrument_token": t, "name": sym, "segment": seg + "-FUT", "exchange": seg,
                                  "instrument_type": "FUT", "strike": 0.0, "expiry": D(exp),
                                  "tradingsymbol": "%s%sFUT" % (sym, exp)})
                self.tok[(sym, "FUT", exp)] = t
        self.dump = dump

    def instruments(self, exch):
        self.calls.append("instruments:" + exch)
        return [dict(r) for r in self.dump[exch]]

    def fut(self, sym):
        return self.tok[(sym, "FUT", front(self.day, sym, "fut"))]

    def opt(self, sym, k, ot):
        return self.tok[(sym, front(self.day, sym, "opt"), k, ot)]


def hms_of(ns):
    return datetime.fromtimestamp(ns // NS, IST).strftime("%H:%M:%S")


def boot_dec(day, root=None, s3=None):
    kite = DecKite(day)
    rec, clock, tk = make_rec(day, "08:50", kite=kite, s3=s3, root=root)
    assert rec.step(clock.now_ns()) is None
    at(clock, day, "08:55")
    assert rec.step(clock.now_ns()) is None
    t = tk[0]
    t.on_connect(t, {})
    at(clock, day, "09:00:01")
    t.on_ticks(t, [idx_pkt("NIFTY", 25000.0, day, "09:00:01"), idx_pkt("SENSEX", 80000.0, day, "09:00:01")])
    assert rec.step(clock.now_ns()) is None
    return rec, clock, t, kite


class Vol:
    def __init__(self):
        self.v = 1000

    def __call__(self):
        self.v += 75
        return self.v


def feed_core(rec, clock, t, day, kite, every_s=30):
    """09:00:30 .. 15:29:30 every `every_s` s: both indices and both futures. Asserts the recorder keeps running."""
    vol = Vol()
    s, e = ist_ns(day, "09:00:30"), ist_ns(day, "15:30:00")
    while s < e:
        clock.set(s)
        h = hms_of(s)
        t.on_ticks(t, [idx_pkt("NIFTY", 25000.0, day, h), idx_pkt("SENSEX", 80000.0, day, h),
                       full_pkt(kite.fut("NIFTY"), 25010.0, vol(), day, h), full_pkt(kite.fut("SENSEX"), 80010.0, vol(), day, h)])
        assert rec.step(s) is None, "recorder stopped inside the core window at %s" % h
        s += every_s * NS
    return vol


def play(rec, clock, t, day, events):
    """events: [(hms, [packets])]; one step per event, in time order. -> {hms: step code}."""
    codes = {}
    for hms, pk in sorted(events, key=lambda x: ist_ns(day, x[0])):
        clock.set(ist_ns(day, hms))
        if pk:
            t.on_ticks(t, pk)
        codes[hms] = rec.step(clock.now_ns())
    return codes


def every(day, a, b, step_s):
    s, e = ist_ns(day, a), ist_ns(day, b)
    out = []
    while s <= e:
        out.append(hms_of(s))
        s += step_s * NS
    return out


# ---- host differences (Windows only; Linux, i.e. the retail box, uses the real upload path unchanged) ----------------
# On a Windows host the uploader's fsync of a .closed segment raises OSError, so nothing reaches the fake S3; the same
# failure occurs on the unchanged bedced5 tree (T0 guards fsync-offlock / gzip-offthread fail identically there). And
# Windows refuses to rename a file another handle holds open, so an "abandoned" recorder object blocks the next one's
# recover(); on Linux a dead process's handles never block a rename. Hence, ON WINDOWS ONLY: the report and segment
# contents are read from the recorder's own spool and the upload itself is HOST-SKIPPED (printed, never counted as a
# pass); crash() closes the abandoned recorder's handles as process death would. On Linux every guard reads S3.
WIN = os.name == "nt"
UPLOAD_SKIP = ("upload of segments / daily report / MANIFEST to S3 not exercised on this Windows host (the uploader's "
               "fsync of a .closed segment raises OSError, identically on bedced5); content read from the spool")


def host_skip(msg):
    if msg not in HOST_SKIPS:
        HOST_SKIPS.append(msg)
        print("    [HOST-SKIP] " + msg)


def report_of(s3, day, rec=None):
    """The daily report: the uploaded S3 object (Linux); on Windows the file _stop wrote to the spool, upload host-skipped."""
    k = "session/%s/daily_report_%s.json" % (day, day)
    if not WIN:
        return json.loads(s3.objects[k]) if k in s3.objects else None
    host_skip(UPLOAD_SKIP)
    if rec is not None:
        p = os.path.join(rec.spool, "session", day, "daily_report_%s.json" % day)
        if os.path.isfile(p):
            return json.load(open(p, encoding="utf-8"))
    return None


def seg_records(s3, rec, sym, day, label):
    """(names, records) of segment seg_<label>: the uploaded objects (Linux); on Windows the spool files, upload host-skipped."""
    if not WIN:
        prefix = "%s/%s/seg_%s" % (sym, day, label)
        return sorted(k for k in s3.objects if k.startswith(prefix)), [r for _k, r in T0.s3_records(s3, prefix)]
    host_skip(UPLOAD_SKIP)
    import gzip
    d = os.path.join(rec.spool, sym, day)
    out, names = [], []
    for n in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        if not n.startswith("seg_%s" % label):
            continue
        names.append(n)
        p = os.path.join(d, n)
        raw = gzip.open(p, "rb").read() if n.endswith(".gz") else open(p, "rb").read()
        out += [json.loads(x) for x in raw.decode("utf-8").splitlines() if x.strip()]
    return names, out


def report_and_manifest_present(s3, rec, day):
    if not WIN:
        return ("session/%s/daily_report_%s.json" % (day, day) in s3.objects
                and "session/%s/MANIFEST.sha256" % day in s3.objects)
    host_skip(UPLOAD_SKIP)
    sess = os.path.join(rec.spool, "session", day)
    return (os.path.isfile(os.path.join(sess, "daily_report_%s.json" % day))
            and os.path.isfile(os.path.join(sess, "MANIFEST.sha256")))


def crash(rec):
    """Process death of an abandoned recorder object. Windows only: close its open segment handles (the OS would), no
    rename, no stop. On Linux an open handle never blocks the next process's rename, so there is nothing to simulate."""
    if not WIN:
        return
    for cur in list(rec.writer._open.values()):
        cur.fh.close()
    rec.writer._open.clear()


def iso(day, hms):
    return "%sT%s+05:30" % (day, hms)


# ==================================================================================================== guards
def g_profile_1545():
    """Fails if the regular close is not 15:45, the stop is not close + 10 (= 15:55), the expiring end is not 15:30,
    the regular day stops matching derive() of its own open / close, or the Muhurat window moves."""
    cells = []
    w = session.window("2026-12-10")
    got = {k: w.get(k) for k in RULED}
    cells.append((got == RULED and w.get("special") is False, "regular window = ruled profile: %s" % got))
    d = session.derive({"date": "2026-12-10", "open": "09:15", "close": "15:45", "label": "parity"})
    diff = {k: (w.get(k), d.get(k)) for k in TIMING_KEYS if w.get(k) != d.get(k)}
    cells.append((not diff, "regular window equals derive(open 09:15, close 15:45) on every timing key; differences: %s" % diff))
    cells.append((_mins(w["stop"]) - _mins(w["session_end"]) == 10, "stop - close = %d min (ruled 10)"
                  % (_mins(w["stop"]) - _mins(w["session_end"]))))
    config.SPECIAL_SESSIONS_PATH = T01.CAL_PATH
    ws = session.window(DS)
    cells.append(((ws["session_start"], ws["session_end"], ws["stop"], ws["closed_check"], ws["special"])
                  == ("14:20", "15:40", "15:50", "14:25", True),
                  "Muhurat unchanged: %s" % [ws["session_start"], ws["session_end"], ws["stop"], ws["closed_check"]]))
    rec, clock, tk = make_rec("2026-12-10", "08:50", kite=DecKite("2026-12-10"))
    line = [m for m in rec.lines if m.startswith("SESSION ")]
    want = ("kind=regular", "open=09:15", "close=15:45", "stop=15:55", "closed_check=09:20", "start=08:50", "expiring_end=15:30")
    cells.append((len(line) == 1 and all(x in line[0].split() for x in want), "SESSION line: %s" % line))
    return cells


def g_stop_1555():
    """Fails if the recorder stops before 15:55, drops a packet received between 15:45 and 15:55, or drains to anything
    but 16:10 (stop 15:55 + DRAIN 15 min)."""
    day = "2026-12-10"
    s3 = FakeS3()
    rec, clock, t, kite = boot_dec(day, s3=s3)
    drains = []
    orig = rec._drain

    def drain(deadline):
        drains.append(deadline)
        return orig(deadline)
    rec._drain = drain
    fut = kite.fut("NIFTY")
    codes = play(rec, clock, t, day, [("15:40:00", []), ("15:45:00", []),
                                      ("15:50:10", [full_pkt(fut, 25010.0, 5000, day, "15:50:10")]), ("15:54:59", [])])
    cells = [(codes == {"15:40:00": None, "15:45:00": None, "15:50:10": None, "15:54:59": None},
              "still recording 15:40 .. 15:54:59: step codes %s" % codes)]
    code = rec.step(at(clock, day, "15:55:00"))
    cells.append((code == 0, "15:55:00 stop, exit code %s" % code))
    segs, recs = seg_records(s3, rec, "NIFTY", day, "1550")
    inside = [r for r in recs if r.get("k") == "pkt" and r.get("instrument_token") == fut]
    cells.append((len(segs) >= 1 and len(inside) == 1, "packet received 15:50:10 is in NIFTY seg_1550: files %s, packets %d"
                  % (segs, len(inside))))
    cells.append((report_and_manifest_present(s3, rec, day),
                  "daily report and MANIFEST at the stop (uploaded on Linux; written to the spool on Windows, upload host-skipped)"))
    want = ist_ns(day, "16:10:00")
    cells.append((bool(drains) and drains[0] == want, "first drain deadline %s (ruled 16:10:00 IST)"
                  % (hms_of(drains[0]) if drains else None)))
    return cells


def g_wd_window_1545():
    """Fails if the watchdog's window does not end at 15:45, or the expected silence of expiring contracts trips it."""
    cells = []
    # (a) a full stall at 15:35:00 is caught 15 s later
    rec, clock, t = T01.boot_normal(DN)
    at(clock, DN, "15:35:00")
    beat(t, clock)
    rec.step(clock.now_ns())
    rec.step(at(clock, DN, "15:35:14"))
    early = rec.stats.watchdog_trips
    rec.step(at(clock, DN, "15:35:15"))
    cells.append((early == 0 and rec.stats.watchdog_trips == 1 and t.drops == [ist_ns(DN, "15:35:15")],
                  "(a) stall from 15:35:00: no trip at 15:35:14 (%d), one trip at 15:35:15 (%d, drops %s)"
                  % (early, rec.stats.watchdog_trips, [hms_of(x) for x in t.drops])))
    # (b) control at the edge: silence from 15:44:40 trips at 15:44:55
    rec, clock, t = T01.boot_normal(DN)
    at(clock, DN, "15:44:40")
    beat(t, clock)
    rec.step(clock.now_ns())
    rec.step(at(clock, DN, "15:44:54"))
    early = rec.stats.watchdog_trips
    rec.step(at(clock, DN, "15:44:55"))
    cells.append((early == 0 and rec.stats.watchdog_trips == 1, "(b) silence from 15:44:40: trips at 15:44:54 = %d, at 15:44:55 = %d"
                  % (early, rec.stats.watchdog_trips)))
    # (c) after the close: silence from 15:44:50 never trips (15:45:05 would be its trip time)
    # Every step must return None (still recording), so the cell cannot pass merely because the recorder had stopped.
    rec, clock, t = T01.boot_normal(DN)
    at(clock, DN, "15:44:50")
    beat(t, clock)
    codes = {"15:44:50": rec.step(clock.now_ns())}
    for hms in ("15:45:00", "15:45:05", "15:50:00", "15:54:59"):
        codes[hms] = rec.step(at(clock, DN, hms))
    cells.append((set(codes.values()) == {None} and rec.stats.watchdog_trips == 0 and not t.drops,
                  "(c) silence from 15:44:50 through 15:54:59, recorder still recording: trips=%d, step codes %s"
                  % (rec.stats.watchdog_trips, codes)))
    # (d) 2026-12-10: SENSEX options, index and future silent from 15:30, NIFTY future every 5 s, 1-byte heartbeats each second
    day = "2026-12-10"
    rec, clock, t, kite = boot_dec(day)
    fut = kite.fut("NIFTY")
    vol = Vol()
    codes = set()
    s, e = ist_ns(day, "15:29:59"), ist_ns(day, "15:45:00")
    while s <= e:
        clock.set(s)
        beat(t, clock)
        if (s // NS) % 5 == 0:
            t.on_ticks(t, [full_pkt(fut, 25010.0, vol(), day, hms_of(s))])
        codes.add(rec.step(s))
        s += NS
    cells.append((codes == {None} and rec.stats.watchdog_trips == 0,
                  "(d) 12-10 15:29:59-15:45:00, SENSEX silent, NIFTY FUT every 5 s, heartbeats: step codes %s, trips=%d"
                  % (sorted(codes, key=str), rec.stats.watchdog_trips)))
    return cells


def g_expected_end():
    """Fails if the expiry rule reads the wrong expiry, compares with anything but equality, ignores the role (index ends
    15:30), applies on a special day, or the recorder does not log the per-symbol ends it resolved."""
    cells = []
    fn = getattr(session, "instrument_end", None)
    cells.append((callable(fn), "session.instrument_end exists"))
    if callable(fn):
        bad = []
        n = 0
        for (day, sym), want in sorted(EXPECTED_END.items()):
            w = session.window(day)
            for role, exp in (("IDX", None), ("FUT", front(day, sym, "fut")), ("OPT", front(day, sym, "opt"))):
                n += 1
                got = fn(role, exp, day, w)
                if got != want[role]:
                    bad.append("%s %s %s exp=%s -> %s (want %s)" % (day, sym, role, exp, got, want[role]))
        cells.append((n == 24 and not bad, "%d instrument cases (8 symbol-dates x IDX/FUT/OPT); wrong: %s" % (n, bad)))
        config.SPECIAL_SESSIONS_PATH = T01.CAL_PATH
        ws = session.window(DS)
        got = [fn("IDX", None, DS, ws), fn("FUT", "2026-11-25", DS, ws), fn("OPT", DS, DS, ws)]
        cells.append((got == ["15:40", "15:40", "15:40"], "Muhurat: every instrument ends at the window close, expiring or not: %s" % got))
    for day in ("2026-12-10", "2026-12-29"):
        rec, clock, tk = make_rec(day, "08:50", kite=DecKite(day))
        rec.step(clock.now_ns())
        rec.step(at(clock, day, "08:55"))
        for sym in ("NIFTY", "SENSEX"):
            e = EXPECTED_END[(day, sym)]
            want = "EXPECTED_END sym=%s idx=%s fut=%s opt=%s symbol=%s" % (sym, e["IDX"], e["FUT"], e["OPT"], e["symbol"])
            cells.append((want in rec.lines, "%s logged: %s" % (day, want)))
    cells += _forced_fault_cells()
    return cells


class FlakyUniverse:
    """Delegates to the resolved Universe, but its .symbols raises on the first `n` reads (the main body of _set_ends,
    then its fallback loop); every later read (options, grow, connect) is the real one."""

    def __init__(self, real, n):
        self._real, self._left = real, n

    @property
    def symbols(self):
        if self._left > 0:
            self._left -= 1
            raise KeyError("forced universe.symbols fault")
        return self._real.symbols

    def __getattr__(self, name):
        return getattr(self._real, name)


def _fault_run(day):
    s3 = FakeS3()
    rec, clock, t, kite = boot_dec(day, s3=s3)
    vol = Vol()
    codes = play(rec, clock, t, day, [(h, [full_pkt(kite.fut("NIFTY"), 25010.0, vol(), day, h)])
                                      for h in ("10:00:00", "15:40:00", "15:50:00", "15:54:59")])
    code = rec.step(at(clock, day, "15:55:00"))
    rep = report_of(s3, day, rec)
    syms = (rep or {}).get("symbols", {})
    return rec, codes, code, rep, {s: (v.get("expected_end"), v.get("expected_end_by_role")) for s, v in syms.items()}


def _forced_fault_cells():
    """A fault in the expiry-rule step must never stop recording.
    A: instrument_end raises -> EXPECTED_END_FAIL <type>; explicit fallback: every symbol ends at session_end (15:45),
       expected_end_by_role {} in the report; recording continues through 15:54:59; report written at 15:55.
    B: universe.symbols raises (main body AND fallback loop) -> EXPECTED_END_FAIL and EXPECTED_END_FALLBACK_FAIL; the
       fallback ends as a logged no-op: ends unset (expected_end None, by_role {}); recording and the report continue."""
    from services.tape_runner import recorder as R
    day = "2026-12-10"
    out = []
    real = getattr(session, "instrument_end", None)

    def boom(*a, **k):
        raise ZeroDivisionError("forced")
    session.instrument_end = boom
    try:
        rec, codes, code, rep, fb = _fault_run(day)
        fail = [m[:40] for m in rec.lines if m.startswith("EXPECTED_END_FAIL ZeroDivisionError")]
        ok = (len(fail) == 1 and set(codes.values()) == {None} and code == 0 and rep is not None
              and fb == {"NIFTY": ("15:45", {}), "SENSEX": ("15:45", {})})
        msg = "%s; step codes %s; stop code %s; report ends %s" % (fail, codes, code, fb)
    except Exception as exc:  # noqa: BLE001 -- a raise out of the recorder is exactly what this cell must catch
        ok, msg = False, "the fault escaped the recorder: %s" % type(exc).__name__
    finally:
        if real is not None:
            session.instrument_end = real
        else:
            del session.instrument_end
    out.append((ok, "fault cell A (instrument_end raises): " + msg))
    real_resolve = R.resolve
    R.resolve = lambda *a, **k: FlakyUniverse(real_resolve(*a, **k), 2)
    try:
        rec, codes, code, rep, fb = _fault_run(day)
        f1 = [m[:30] for m in rec.lines if m.startswith("EXPECTED_END_FAIL KeyError")]
        f2 = [m[:39] for m in rec.lines if m.startswith("EXPECTED_END_FALLBACK_FAIL KeyError")]
        ok = (len(f1) == 1 and len(f2) == 1 and set(codes.values()) == {None} and code == 0 and rep is not None
              and fb == {"NIFTY": (None, {}), "SENSEX": (None, {})})
        msg = "%s %s; step codes %s; stop code %s; report ends %s" % (f1, f2, codes, code, fb)
    except Exception as exc:  # noqa: BLE001
        ok, msg = False, "the fault escaped the recorder: %s" % type(exc).__name__
    finally:
        R.resolve = real_resolve
    out.append((ok, "fault cell B (universe.symbols raises, fallback too): " + msg))
    return out


def _run_g5(day, ext_events, end_hms="15:55:00"):
    s3 = FakeS3()
    rec, clock, t, kite = boot_dec(day, s3=s3)
    feed_core(rec, clock, t, day, kite)
    play(rec, clock, t, day, ext_events(kite))
    code = rec.step(at(clock, day, end_hms))
    return report_of(s3, day, rec), code


def _core_minutes(a="09:15", b="15:30"):
    return set(_hm(m) for m in range(_mins(a), _mins(b)))


def g_report_expected_silence():
    """Fails if expected silence (expiring contracts, the index after 15:30, a symbol whose every instrument expires today)
    is counted as a gap, or if a real gap of a non-expiring future in 15:30-15:45 is not."""
    cells = []
    # ---- 2026-12-29: NIFTY expires entirely (options and DEC future); SENSEX future trades to 15:45 with a planted
    #      silence 15:35:00 -> 15:40:00; seven NIFTY option packets after 15:30.
    day = "2026-12-29"
    sx_times = every(day, "15:30:00", "15:35:00", 5) + every(day, "15:40:00", "15:45:00", 5)
    n_opt_times = ["15:31:00", "15:32:00", "15:33:00", "15:34:00", "15:35:00", "15:36:00", "15:37:00"]

    def ev29(kite):
        vol = Vol()
        out = [(h, [full_pkt(kite.fut("SENSEX"), 80010.0, vol(), day, h)]) for h in sx_times]
        out += [(h, [full_pkt(kite.opt("NIFTY", 25000, "CE"), 120.0, vol(), day, h)]) for h in n_opt_times]
        return out
    rep, code = _run_g5(day, ev29)
    cells.append((rep is not None and code == 0, "12-29 run stopped at 15:55 with a report (code %s)" % code))
    if rep:
        n, s = rep["symbols"]["NIFTY"], rep["symbols"]["SENSEX"]
        cells.append((n.get("feed_gaps_gt60s") == [], "12-29 NIFTY (all expiring) silent after 15:30: gaps>60s %s" % n.get("feed_gaps_gt60s")))
        cells.append((n.get("expected_end") == "15:30" and n.get("minutes_expected") == 375 and n.get("minutes_live") == 375,
                      "12-29 NIFTY expected_end %s, minutes %s/%s (want 15:30, 375/375)"
                      % (n.get("expected_end"), n.get("minutes_live"), n.get("minutes_expected"))))
        cells.append((n.get("after_end_packets") == len(n_opt_times), "control 3: NIFTY packets after their end %s (planted %d)"
                      % (n.get("after_end_packets"), len(n_opt_times))))
        want_gap = [{"from": iso(day, "15:35:00"), "to": iso(day, "15:40:00"), "seconds": 300.0}]
        cells.append((s.get("feed_gaps_gt60s") == want_gap, "control 1: SENSEX FUT silent 15:35:00-15:40:00 -> one 300 s gap: %s"
                      % s.get("feed_gaps_gt60s")))
        live = _core_minutes() | set(h[:5] for h in sx_times if h < "15:45")
        want_live = len(live & _core_minutes("09:15", "15:45"))
        cells.append((s.get("expected_end") == "15:45" and s.get("minutes_expected") == 390 and s.get("minutes_live") == want_live,
                      "12-29 SENSEX expected_end %s, minutes %s/%s (want 15:45, %d/390)"
                      % (s.get("expected_end"), s.get("minutes_live"), s.get("minutes_expected"), want_live)))
        cells.append(((rep.get("session") or {}).get("expiring_end") == "15:30" and (rep.get("session") or {}).get("close") == "15:45",
                      "report session block: %s" % rep.get("session")))
    # ---- 2026-12-10: SENSEX index ticks 15:30-15:40 while the SENSEX future goes silent after 15:31:00; NIFTY future to 15:45.
    day = "2026-12-10"
    idx_times = every(day, "15:30:00", "15:40:00", 5)
    nf_times = every(day, "15:30:00", "15:45:00", 5)

    def ev10(kite):
        vol = Vol()
        out = [(h, [idx_pkt("SENSEX", 80000.0, day, h)]) for h in idx_times]
        out += [(h, [full_pkt(kite.fut("SENSEX"), 80010.0, vol(), day, h)]) for h in ("15:30:00", "15:30:30", "15:31:00")]
        out += [(h, [full_pkt(kite.fut("NIFTY"), 25010.0, vol(), day, h)]) for h in nf_times]
        return out
    rep, code = _run_g5(day, ev10)
    cells.append((rep is not None and code == 0, "12-10 run stopped at 15:55 with a report (code %s)" % code))
    if rep:
        n, s = rep["symbols"]["NIFTY"], rep["symbols"]["SENSEX"]
        want_gap = [{"from": iso(day, "15:31:00"), "to": iso(day, "15:45:00"), "seconds": 840.0, "open_at_end": True}]
        cells.append((s.get("feed_gaps_gt60s") == want_gap,
                      "control 2: index ticks after 15:30 are not liveness; FUT silent from 15:31:00 -> %s" % s.get("feed_gaps_gt60s")))
        cells.append((s.get("after_end_packets") == len(idx_times), "SENSEX index packets after 15:30 counted apart: %s (sent %d)"
                      % (s.get("after_end_packets"), len(idx_times))))
        cells.append((n.get("feed_gaps_gt60s") == [] and n.get("minutes_live") == 390,
                      "12-10 NIFTY future to 15:45: gaps>60s %s, minutes_live %s (want [], 390)"
                      % (n.get("feed_gaps_gt60s"), n.get("minutes_live"))))
    return cells


def g_restart_1545():
    """Fails if a restart inside 15:30-15:55 ends the day, or does not re-establish the per-symbol ends; a restart after
    the stop must still stop at once and write the report."""
    day = "2026-12-10"
    root, s3 = tmpdir(), FakeS3()
    rec1, clock, t, kite = boot_dec(day, root=root, s3=s3)
    code1 = rec1.step(at(clock, day, "15:41:00"))                 # then the process dies (no stop)
    crash(rec1)                                                    # Windows only (see crash())
    cells = [(code1 is None, "first process still recording at 15:41:00 (code %s)" % code1)]
    rec2, clock2, tk2 = make_rec(day, "15:42:00", kite=DecKite(day), s3=s3, root=root)
    c_a = rec2.step(clock2.now_ns())
    c_b = None
    if tk2:
        at(clock2, day, "15:42:05")
        tk2[0].on_connect(tk2[0], {})
        c_b = rec2.step(at(clock2, day, "15:42:06"))
    want = "EXPECTED_END sym=SENSEX idx=15:30 fut=15:45 opt=15:30 symbol=15:45"
    cells.append((c_a is None and c_b is None and rec2.connected, "restart at 15:42 records (codes %s, %s; connected %s)"
                  % (c_a, c_b, rec2.connected)))
    cells.append((want in rec2.lines, "restart re-resolves and logs %s" % want))
    cells.append((len(rec2.stats.restarts) == 1, "restarts after the 15:42 start: %d" % len(rec2.stats.restarts)))
    crash(rec2)                                                    # the second process dies too (no stop); Windows only
    rec3, clock3, _ = make_rec(day, "15:56:00", kite=DecKite(day), s3=s3, root=root)
    c3 = rec3.step(clock3.now_ns())
    rep = report_of(s3, day, rec3)
    cells.append((c3 == 0 and rec3.report_written and rep is not None and len(rep.get("restarts", [])) == 2,
                  "start at 15:56 (after the stop): code %s, report written %s, restarts in report %s"
                  % (c3, rec3.report_written, rep and len(rep.get("restarts", [])))))
    return cells


BOUND_RE = re.compile(r'\[ "\$hhmm" -lt (\d{4}) \]')
BLOCK_RE = re.compile(r'^ist=\$\(TZ=Asia/Kolkata date[^\n]*\n(?:[^\n]*\n)*?[^\n]*\bfi\n', re.M)


def _read(rel):
    p = os.path.join(ROOT, rel)
    return open(p, encoding="utf-8").read() if os.path.isfile(p) else None


def _t_stop():
    m = re.search(r'^T_STOP = "(\d\d):(\d\d)"', _read("services/tape_runner/config.py"), re.M)
    return int(m.group(1)) * 60 + int(m.group(2))


def run_weekday_block(src, fake):
    """Run a shell file's own weekday guard block with `date` replaced. -> 'PROCEED' | 'REFUSED' | '?'."""
    m = BLOCK_RE.search(src or "")
    if not m:
        return "NO_BLOCK"
    script = ('die() { echo "REFUSED: $*"; exit 2; }\ndate() { echo "%s"; }\nset -e\n%s\necho PROCEED\n' % (fake, m.group(0)))
    r = subprocess.run(["bash", "-c", script], capture_output=True, text=True)
    return "PROCEED" if "PROCEED" in r.stdout else ("REFUSED" if "REFUSED" in r.stdout else "?%s" % r.returncode)


def g_guard_bounds():
    """Fails if install.sh, rollback.sh, stage.sh or the rehearsal refuse anything but Mon-Fri 08:30-16:00 IST, i.e. if
    a bound drifts from T_STOP + 5 min or from the ruled 16:00."""
    stop = _t_stop()
    want = int(_hm(stop + 5).replace(":", ""))
    cells = [(want == 1600, "T_STOP + 5 min = %d (ruled 1600)" % want)]
    for rel in ("services/tape_runner/install.sh", "services/tape_runner/rollback.sh", "tests/rehearsal/stage.sh"):
        src = _read(rel)
        m = BOUND_RE.search(src or "")
        b = int(m.group(1)) if m else None
        cells.append((b == want == 1600, "%s weekday bound %s" % (rel, b if src is not None else "FILE ABSENT")))
    reh = _read("tests/rehearsal/run_rehearsal.py") or ""
    m = re.search(r"\(8, 30\) <= \(now_ist\.hour, now_ist\.minute\) < \((\d+), (\d+)\)", reh)
    b = int(m.group(1)) * 100 + int(m.group(2)) if m else None
    cells.append((b == want == 1600 and "08:30-16:00" in reh, "run_rehearsal.py bound %s and message" % b))
    probes = {"1/0829": "PROCEED", "1/0830": "REFUSED", "1/1559": "REFUSED", "1/1600": "PROCEED", "5/1559": "REFUSED",
              "6/1200": "PROCEED", "7/1000": "PROCEED"}
    for rel in ("services/tape_runner/install.sh", "services/tape_runner/rollback.sh"):
        got = {p: run_weekday_block(_read(rel), p) for p in probes}
        cells.append((got == probes, "%s weekday block under a fake date: %s" % (rel, got)))
    return cells


def g_offline_unchanged():
    """HOLD guard (passes before and after the change; its red is mutant X10). Fails if the offline processor starts
    treating 15:30-15:54 as session: rows before 15:30 or the G3 verdict change when 15:40-15:55 data is added, or a
    minute from 15:30 leaves the post_1530 bucket."""
    import gen_day
    from merdian_compute.tape import minute as M
    cells = []
    want_buckets = ("pre_0915", "0915_1000", "1000_1100", "1100_1200", "1200_1300", "1300_1400", "1400_1500",
                    "1500_1530", "post_1530", "unknown")
    cells.append((M.BUCKETS == want_buckets, "BUCKETS unchanged: %s" % (M.BUCKETS,)))
    bk = {h: M.bucket_of(h) for h in ["15:29"] + ["15:%02d" % m for m in range(30, 55)]}
    cells.append((bk["15:29"] == "1500_1530" and all(v == "post_1530" for h, v in bk.items() if h >= "15:30"),
                  "15:29 -> %s; 15:30..15:54 -> %s" % (bk["15:29"], sorted(set(v for h, v in bk.items() if h >= "15:30")))))
    full = tmpdir()
    spec = gen_day.Spec(events=False, t_start="15:09:59", t_end="15:54:59", n_strikes=3)
    gen_day.build_day(full, spec)
    cut = tmpdir()
    shutil.rmtree(cut)
    shutil.copytree(full, cut)
    removed = 0
    for sym in spec.syms:
        d = os.path.join(cut, sym, spec.day)
        for n in os.listdir(d):
            m = re.match(r"seg_(\d{4})", n)
            if m and m.group(1) >= "1540":
                os.remove(os.path.join(d, n))
                removed += 1
    cells.append((removed == 2 * 3, "cut copy drops segments 1540, 1545, 1550 per symbol: %d files (want 6)" % removed))
    outs = {}
    for name, d in (("full", full), ("cut", cut)):
        o = tmpdir()
        r = subprocess.run([sys.executable, "-m", "services.tape_offline.process_day", d, "--day", spec.day, "--out", o],
                           cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=ROOT, PYTHONDONTWRITEBYTECODE="1"))
        outs[name] = (r.returncode, o)
    cells.append((outs["full"][0] == 0 and outs["cut"][0] == 0, "process_day exit codes full %s, cut %s" % (outs["full"][0], outs["cut"][0])))

    def rows_before(o, lim="15:30"):
        rd = list(csv.reader(io.StringIO(open(os.path.join(o, "tape_minute.csv"), encoding="utf-8").read())))
        i = rd[0].index("minute")
        return [rd[0]] + [r for r in rd[1:] if r[i] < lim], [r for r in rd[1:] if r[i] >= lim]
    fb, fa = rows_before(outs["full"][1])
    cb, _ = rows_before(outs["cut"][1])
    cells.append((fb == cb and len(fb) > 1, "tape_minute rows before 15:30 identical: %d rows" % (len(fb) - 1)))
    mins_after = sorted(set(r[8] for r in fa))
    cells.append((mins_after and mins_after[-1] == "15:54" and mins_after[0] == "15:30",
                  "full run keeps the 15:30-15:54 minutes in tape_minute.csv: %s .. %s"
                  % (mins_after[:1], mins_after[-1:])))
    gf = json.load(open(os.path.join(outs["full"][1], "g3_report.json")))
    gc = json.load(open(os.path.join(outs["cut"][1], "g3_report.json")))
    same = all(gf["symbols"][s]["verdict"] == gc["symbols"][s]["verdict"]
               and gf["symbols"][s]["verdict_detail"] == gc["symbols"][s]["verdict_detail"] for s in spec.syms)
    cells.append((same, "G3 verdict and verdict_detail identical: %s" % {s: gf["symbols"][s]["verdict"] for s in spec.syms}))
    return cells


# -------------------------------------------------------------------------------------------- rollback (one command)
REQUIRED = ("services/__init__.py", "services/tape_runner/__init__.py", "services/tape_runner/__main__.py",
            "services/tape_runner/config.py", "services/tape_runner/session.py", "services/tape_runner/recorder.py",
            "services/tape_runner/stats.py", "services/tape_runner/segments.py", "services/tape_runner/uploader.py")
PREV_COMMIT = "bedced5"


def _posix(p):
    return p.replace("\\", "/")


def _symlink_ok():
    d = tmpdir()
    os.mkdir(os.path.join(d, "a"))
    r = subprocess.run(["bash", "-c", 'cd "%s" && ln -sfn a l && [ "$(readlink l)" = a ]' % _posix(d)],
                       capture_output=True, text=True, env=dict(os.environ, MSYS="winsymlinks:nativestrict"))
    return r.returncode == 0


SHIMS = ('id() { if [ "${1:-}" = "-u" ]; then echo 0; else return 0; fi; }\n'
         'date() { echo "$FAKE_DATE"; }\n'
         'sudo() { if [ "${1:-}" = "-u" ]; then shift 2; fi; "$@"; }\n'
         'export -f id date sudo\n')


def run_rollback(app_root, sha, fake_date="2/1700"):
    script = SHIMS + 'bash "%s" %s\n' % (_posix(os.path.join(ROOT, "services", "tape_runner", "rollback.sh")), sha)
    env = dict(os.environ, TAPE_APP_ROOT=_posix(app_root), TAPE_VENV_PY=_posix(sys.executable), FAKE_DATE=fake_date,
               MSYS="winsymlinks:nativestrict", PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, env=env)
    return r.returncode, r.stdout + r.stderr


def session_line(app_dir):
    """The SESSION line the build in app_dir logs (tests/rehearsal/session_line.py, the rehearsal's own printer)."""
    r = subprocess.run([sys.executable, "-I", os.path.join(ROOT, "tests", "rehearsal", "session_line.py"), app_dir],
                       capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else "ERR " + (r.stderr.strip().splitlines() or ["?"])[-1]


def profile_of(app_dir):
    """(close, stop) read off the SESSION line, e.g. "15:30 15:40"."""
    line = session_line(app_dir).split()
    kv = dict(x.split("=", 1) for x in line if "=" in x)
    return "%s %s" % (kv.get("close"), kv.get("stop"))


def g_rollback():
    """Fails if rollback.sh is not one command that refuses Mon-Fri 08:30-16:00, refuses a missing, incomplete or
    malformed target, repoints `current` atomically (current.new + mv -T), reads it back and prints ROLLBACK OK; or if
    the previous build (bedced5) and this build do not carry the old (15:30 / 15:40) and new (15:45 / 15:55) profiles.
    The repoint itself needs symlinks: where this host cannot make them, those cells are HOST-SKIPPED and printed."""
    cells = []
    path = os.path.join(ROOT, "services", "tape_runner", "rollback.sh")
    src = _read("services/tape_runner/rollback.sh")
    cells.append((src is not None, "services/tape_runner/rollback.sh exists"))
    if src is None:
        return cells
    r = subprocess.run(["bash", "-n", _posix(path)], capture_output=True, text=True)
    cells.append((r.returncode == 0, "bash -n rollback.sh: rc %s" % r.returncode))
    cells.append(('ln -sfn "$DEST" "$APP_ROOT/current.new"' in src and 'mv -T "$APP_ROOT/current.new" "$APP_ROOT/current"' in src
                  and "ROLLBACK OK current=" in src and 'readlink "$APP_ROOT/current"' in src,
                  "atomic repoint (ln -sfn to current.new, mv -T), read back with readlink, prints ROLLBACK OK"))
    app = tmpdir()
    short = subprocess.run(["git", "-C", REPO, "rev-parse", "--short=12", PREV_COMMIT], capture_output=True, text=True).stdout.strip()
    tar = subprocess.run(["git", "-C", REPO, "archive", PREV_COMMIT, "services/__init__.py", "services/tape_runner"],
                         capture_output=True)
    cells.append((len(short) == 12 and tar.returncode == 0, "previous build archived from %s (%s)" % (PREV_COMMIT, short)))
    old = os.path.join(app, short)
    with tarfile.open(fileobj=io.BytesIO(tar.stdout)) as tf:
        tf.extractall(old)
    new_sha = "abcdefabcdef"
    new = os.path.join(app, new_sha)
    os.makedirs(os.path.join(new, "services"))
    shutil.copy(os.path.join(ROOT, "services", "__init__.py"), os.path.join(new, "services", "__init__.py"))
    shutil.copytree(os.path.join(ROOT, "services", "tape_runner"), os.path.join(new, "services", "tape_runner"),
                    ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    cells.append((profile_of(old) == "15:30 15:40", "previous build SESSION line (close stop): %s (want 15:30 15:40): %s"
                  % (profile_of(old), session_line(old))))
    cells.append((profile_of(new) == "15:45 15:55" and "expiring_end=15:30" in session_line(new),
                  "this build SESSION line (close stop): %s (want 15:45 15:55, expiring_end=15:30)" % profile_of(new)))
    reh = _read("tests/rehearsal/rollback_rehearsal.sh") or ""
    blk = run_weekday_block(reh, "1/1559")
    # FX-01 (order-flow review, 28 Dec 2026): the rehearsal's previous build is the running f6c3b7e, both builds are
    # archived from install.sh's own path list, and each step checks where `current` points and that build's own
    # close/stop (derived from its config.py). Behaviour is exercised by tests/test_tape_fx01_rehearsal.py (R1-R8).
    cells.append(('PREV="${1:-f6c3b7e}"' in reh and 'VAR="${TAPE_REHEARSAL_VAR:-/var/lib/tape}"' in reh
                  and 'R="$VAR/rehearsal_apps"' in reh
                  and 'TAPE_APP_ROOT="$R" TAPE_VENV_PY="$VENV_PY" bash "$R/$NSHA/services/tape_runner/rollback.sh" "$PSHA"' in reh
                  and 'expect "ROLLED BACK" "$PSHA"' in reh and 'expect "ROLLED FWD " "$NSHA"' in reh
                  and '[ "$got" = "$want" ] || die' in reh and "IMPORT OK" in reh
                  and not any("/var/lib/tape/app" in x for x in reh.splitlines() if not x.lstrip().startswith("#"))
                  and blk == "REFUSED",
                  "rollback_rehearsal.sh: f6c3b7e default, rehearsal prefix only, this build's rollback.sh, current and "
                  "per-build SESSION checks, import check, refuses Mon 15:59 (%s)" % blk))
    inc = os.path.join(app, "0123456789ab")
    shutil.copytree(old, inc)
    os.remove(os.path.join(inc, "services", "tape_runner", "session.py"))
    before = sorted(os.listdir(app))
    refusals = {
        "Mon 15:59": run_rollback(app, short, "1/1559"),
        "missing dir": run_rollback(app, "fedcba987654"),
        "incomplete dir": run_rollback(app, "0123456789ab"),
        "bad sha": run_rollback(app, "../x"),
        "no argument": run_rollback(app, ""),
    }
    ok = {k: (rc != 0 and "ROLLBACK OK" not in out) for k, (rc, out) in refusals.items()}
    cells.append((all(ok.values()) and sorted(os.listdir(app)) == before,
                  "refusals leave the app root untouched: %s" % {k: (v[0], (v[1].strip().splitlines() or [""])[-1][:70])
                                                                for k, v in refusals.items()}))
    if not _symlink_ok():
        HOST_SKIPS.append("rollback repoint + read-back + roll forward (this host cannot create symlinks; proven in the rehearsal)")
        print("    [HOST-SKIP] rollback repoint: symlinks not permitted on this host")
        return cells
    rc, out = run_rollback(app, short)
    cur = os.path.join(app, "current")
    cells.append((rc == 0 and ("ROLLBACK OK current=%s" % short) in out and os.path.realpath(cur) == os.path.realpath(old)
                  and not os.path.lexists(os.path.join(app, "current.new")),
                  "rollback to %s: rc %s, %s" % (short, rc, (out.strip().splitlines() or [""])[-1])))
    cells.append((profile_of(cur) == "15:30 15:40", "via current after rollback: %s" % profile_of(cur)))
    rc, out = run_rollback(app, new_sha)
    cells.append((rc == 0 and ("ROLLBACK OK current=%s" % new_sha) in out and profile_of(cur) == "15:45 15:55",
                  "roll forward to %s: rc %s, profile %s" % (new_sha, rc, profile_of(cur))))
    return cells


# -------------------------------------------------------------------------------------------- run_offline.sh wiring
# The 42 steps as of origin/main bedced5, in order (read from tests/run_offline.sh at plan time; a literal, not a read).
ORIGINAL_STEPS = [
    "tests/test_check_contracts_shadow.py", "tests/replay/test_replay_seeded.py", "tests/replay/replay_contracts.py",
    "tests/test_execution_log_child.py", "tests/test_cas_close_slot_pick.py", "tests/test_cas_recon_autocorrect.py",
    "tests/test_cycle_history_ts_parse.py", "tests/test_marker_ts_parse.py", "tests/test_monitor_orchestrator_gate.py",
    "tests/test_ts_parse_core.py", "tests/test_dex_recompute.py", "tests/test_p3a_invariants.py",
    "tests/test_contract_check_s97.py", "tests/test_runner_cycle_wait.py", "tests/test_wcb_no_input.py",
    "tests/test_monitor_hung_run.py", "tests/test_monitor_window_union.py", "tests/test_preopen_probe.py",
    "tests/test_wsfeed_retry.py", "tests/test_breadth_from_ticks.py", "tests/test_chain_dhan_retry.py",
    "tests/test_breadth_daily_gapfill.py", "tests/test_subscription_lapsed.py", "tests/test_merdian_compute_import_purity.py",
    "tests/test_merdian_compute_contract.py", "tests/test_run_ingest_rc.py", "tests/test_refresh_equity_intraday_last.py",
    "tests/test_futures_spot_same_request.py", "tests/test_marker_close_cas.py", "tests/test_gamma_prior_row.py",
    "tests/test_tape_t0.py", "tests/tape_mutants.py", "tests/test_tape_t1a.py", "tests/tape_t1a_mutants.py",
    "tests/test_tape_t1b.py", "tests/tape_t1b_mutants.py", "tests/test_tape_t1db.py", "tests/tape_t1db_mutants.py",
    "tests/test_tape_scoring.py", "tests/tape_scoring_mutants.py", "tests/test_dhan_drop.py", "tests/test_dhan_login_guard.py",
]
NEW_STEPS = ["tests/test_tape_t0_1.py", "tests/test_tape_t0_2.py", "tests/test_tape_gate.py"]
STEP_RE = re.compile(r'^echo "== (\d+)/(\d+) [^"]*";\s+python3 (?:-I )?(\S+\.py)\b(.*)$', re.M)


def g_run_offline():
    """Fails if tests/run_offline.sh stops naming the T0.1, T0.2 and gate suites right after the T0 pair, loses or
    reorders an existing step, numbers its steps non-contiguously, or a new step's exit code is not checked."""
    src = _read("tests/run_offline.sh") or ""
    steps = STEP_RE.findall(src)
    names = [s[2] for s in steps]
    want = ORIGINAL_STEPS[:32] + NEW_STEPS + ORIGINAL_STEPS[32:]
    n = len(ORIGINAL_STEPS) + len(NEW_STEPS)
    cells = [(n == 45, "expected step count %d + %d = %d" % (len(ORIGINAL_STEPS), len(NEW_STEPS), n))]
    cells.append((names == want, "step order: the 42 originals kept in order, %s inserted after step 32 (got %d steps; first difference %s)"
                  % ([os.path.basename(x) for x in NEW_STEPS], len(names),
                     next(((i + 1, a, b) for i, (a, b) in enumerate(zip(names, want)) if a != b), None))))
    nums = [(int(a), int(b)) for a, b, _, _ in steps]
    cells.append((nums == [(i + 1, n) for i in range(n)], "step numbers 1..%d of %d contiguous: %s" % (n, n, nums[30:36])))
    checked = [s for s in steps if s[2] in NEW_STEPS and '[ "${PIPESTATUS[0]}" -eq 0 ] || rc=1' in s[3]]
    cells.append((len(checked) == 3, "the 3 new steps check their own exit code: %d" % len(checked)))
    cells.append((re.search(r"^# %d steps as of " % n, src, re.M) is not None, "header comment states %d steps" % n))
    cells.append(('echo "OFFLINE $([ $rc -eq 0 ] && echo PASS || echo FAIL)"' in src, "final line still prints OFFLINE PASS / FAIL"))
    return cells


GUARDS = [("profile-1545", g_profile_1545), ("stop-1555", g_stop_1555), ("wd-window-1545", g_wd_window_1545),
          ("expected-end", g_expected_end), ("report-expected-silence", g_report_expected_silence),
          ("restart-1545", g_restart_1545), ("guard-bounds", g_guard_bounds), ("offline-unchanged", g_offline_unchanged),
          ("rollback", g_rollback), ("run-offline", g_run_offline)]


def main():
    results = []
    for name, fn in [(n, f) for n, f in GUARDS if ARGS.only in (None, n)]:
        try:
            cells = fn()
            ok = bool(cells) and all(c[0] for c in cells)
        except Exception:
            cells = [(False, "EXCEPTION " + traceback.format_exc().strip().splitlines()[-1])]
            ok = False
        results.append((name, ok))
        print("%s %s" % ("PASS" if ok else "FAIL", name))
        for c in cells:
            print("    [%s] %s" % ("ok" if c[0] else "XX", c[1]))
    for d in T0.TMP:
        shutil.rmtree(d, ignore_errors=True)
    for h in HOST_SKIPS:
        print("HOST-SKIPPED: " + h)
    g_ok = sum(1 for _, ok in results if ok)
    passed = bool(results) and g_ok == len(results)
    print("TAPE T0.2 %s (%d/%d guards, %d host-skipped cells)" % ("PASS" if passed else "FAIL", g_ok, len(results), len(HOST_SKIPS)))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
