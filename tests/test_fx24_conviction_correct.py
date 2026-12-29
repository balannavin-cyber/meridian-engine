#!/usr/bin/env python3
"""FX-24: offline test of scripts/fx24_conviction_correct.py (fake client, fake calendar; no network, no database).

Design: claude/fix/FX24_design_2026-12-28.md, accepted by the engine 29 Dec with three changes, each a cell here:
the minute-level time test (C3), the BEFORE / DONE / PARTIAL states with --resume (C1, C7, C8), and the
rollback file written and read back before the first update, never overwritten (C2, C9, C10).

What each cell would catch (CLAUDE.md rule 0):
  C1  BEFORE day (79 rows at t=3 from 09:15, 9 at t=4 at 08:30-09:10, all stamped :05 s): --check reports
      9 / 79 / 0 and BEFORE, exit 0, and writes nothing
  C2  --apply on that day: the rollback file exists (mode 600 on POSIX, 9 entries) before the first update; 9 updates,
      each payload exactly {"conviction"}, each filtered on symbol, expiry_date, ts AND the old conviction;
      the new values equal conviction_for(r, 3) bit for bit; read-back DONE
  C3  the time test is by IST minute: 09:10:05 is minute 09:10 and the 09:10:05 row is a TARGET
  C4  a 10th TARGET at 09:20 -> refused, nothing written
  C5  an OTHER row in a target minute (a value a hair off the t=4 value) -> refused, nothing written
  C6  calendar with 25 Dec open (t_now 4), or no 25 Dec row in trading_calendar -> refused
  C7  a stop at the 4th update: exit 1 after 3 writes; the table is then PARTIAL; --apply refuses without
      --resume; --apply --resume finishes to DONE and leaves the rollback file byte-identical
  C8  DONE: --apply writes nothing, exit 0
  C9  the rollback file cannot be written -> refused, nothing written
  C10 BEFORE with a rollback file already there (a stop before the first update): refused without --resume;
      with --resume it finishes and the file is unchanged
  C11 --rollback restores the old values bit for bit (read-back BEFORE); a second --rollback changes nothing
  C12 the 24 Dec bound: every read carries ts < 2026-12-24 00:00 IST, and two planted 24 Dec rows (one at
      00:00:00 exactly) are never returned to the script
  C13 refuses Mon-Fri 08:30-15:55 IST
  C14 nothing printed carries a conviction or ratio figure
  C15 PostgREST trims trailing zeros, so ts and created_at arrive with fractions of 1, 2, 4 or 5 digits.
      Under a parser that, like Python 3.10's fromisoformat, takes only 0, 3 or 6 digits, check and apply
      still reach BEFORE and DONE; every string handed to the parser has 0, 3 or 6 fraction digits (so the
      cell fails on any Python if the normaliser is missing); and the ts sent back in each update's filter
      is the raw string as read
Mutants, each must fail at least one cell: tolerance compare; extra payload key; old-value filter dropped;
t_old = t_now; minute test by full time; lt -> lte on the 24 Dec bound; the fraction normaliser removed.
Run: python3 tests/test_fx24_conviction_correct.py   (exit 0 PASS, 1 FAIL)
"""
from __future__ import annotations

import importlib.util
import os
import random
import re
import stat
import sys
import tempfile
import types
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "scripts" / "fx24_conviction_correct.py"
IST = ZoneInfo("Asia/Kolkata")
sys.path.insert(0, str(REPO))
from merdian_compute.cycle import _norm_frac, conviction_for  # noqa: E402


def load(src_text: str):
    mod = types.ModuleType("fx24_under_test")
    mod.__file__ = str(SRC)
    exec(compile(src_text, str(SRC), "exec"), mod.__dict__)
    return mod


def _p(v):
    # The fake database's own parser. It pads the fraction like the script does, or on the box's
    # Python 3.10 the fake itself raises on a trimmed stamp (engine review, 29 Dec).
    return datetime.fromisoformat(_norm_frac(str(v).replace("Z", "+00:00")))


class Res:
    def __init__(self, data):
        self.data = data


class Q:
    def __init__(self, db, table):
        self.db, self.table, self.f, self.kind, self.payload, self.rng = db, table, [], "select", None, None

    def select(self, cols):
        self.kind = "select"; return self

    def update(self, payload):
        self.kind, self.payload = "update", payload; return self

    def eq(self, c, v): self.f.append(("eq", c, v)); return self
    def gte(self, c, v): self.f.append(("gte", c, v)); return self
    def lt(self, c, v): self.f.append(("lt", c, v)); return self
    def lte(self, c, v): self.f.append(("lte", c, v)); return self
    def order(self, c): return self
    def range(self, a, b): self.rng = (a, b); return self

    def _match(self, row):
        for op, c, v in self.f:
            x = row.get(c)
            if c == "ts":
                x, v2 = _p(x), _p(v)
                if op == "eq" and x != v2: return False
                if op == "gte" and not x >= v2: return False
                if op == "lt" and not x < v2: return False
                if op == "lte" and not x <= v2: return False
            elif c == "conviction":
                if op == "eq" and (x is None or float(x) != float(v)): return False
            elif op == "eq" and str(x) != str(v):
                return False
        return True

    def execute(self):
        rows = self.db.tables[self.table]
        if self.kind == "select":
            self.db.selects.append((self.table, list(self.f)))
            out = sorted([dict(r) for r in rows if self._match(r)], key=lambda r: r.get("ts", ""))
            if self.rng:
                out = out[self.rng[0]: self.rng[1] + 1]
            self.db.returned.extend(out)
            return Res(out)
        self.db.updates.append((dict(self.payload), list(self.f), self.db.rb_path.exists()))
        if self.db.fail_at is not None and len(self.db.updates) == self.db.fail_at:
            return Res([])
        hit = [r for r in rows if self._match(r)]
        for r in hit:
            r.update(self.payload)
        return Res([dict(r) for r in hit])


class DB:
    def __init__(self, rows, cal, rb_path, fail_at=None):
        self.tables = {"gex_cycle_history": rows, "trading_calendar": cal}
        self.selects, self.returned, self.updates, self.rb_path, self.fail_at = [], [], [], rb_path, fail_at

    def table(self, name):
        return Q(self, name)


TARGET_MIN = ["08:30", "08:35", "08:40", "08:45", "08:50", "08:55", "09:00", "09:05", "09:10"]


def day(seed=7, sec=5):
    rnd = random.Random(seed)
    rows = []
    t = datetime(2026, 12, 23, 8, 30, sec, tzinfo=IST)
    for _ in range(88):
        r = round(rnd.uniform(0.05, 0.95), 6)
        tgt = t.strftime("%H:%M") in TARGET_MIN
        rows.append({"symbol": "NIFTY", "expiry_date": "2026-12-29",
                     "ts": t.astimezone(timezone.utc).isoformat(), "runnerup_share_ratio": r,
                     "conviction": conviction_for(r, 4 if tgt else 3, True)[0],
                     "created_at": (t + timedelta(seconds=59)).astimezone(timezone.utc).isoformat()})
        t += timedelta(minutes=5)
    for ts in (datetime(2026, 12, 24, 0, 0, 0, tzinfo=IST), datetime(2026, 12, 24, 9, 15, 5, tzinfo=IST)):
        rows.append({"symbol": "NIFTY", "expiry_date": "2026-12-29", "ts": ts.astimezone(timezone.utc).isoformat(),
                     "runnerup_share_ratio": 0.5, "conviction": 0.4242, "created_at": ts.isoformat(),
                     "planted": True})
    return rows


CAL = [{"trade_date": "2026-12-25", "is_open": False, "open_time": None}]


def is_open_ok(d):
    return d not in ("2026-12-25", "2026-12-26", "2026-12-27")


def is_open_25(d):
    return d not in ("2026-12-26", "2026-12-27")


NOW = datetime(2026, 12, 29, 16, 30, tzinfo=IST)


def run(m, argv, db, rb, is_open=is_open_ok, now=NOW):
    out = []
    rc = m.main(argv, client=db, is_open=is_open, now=now, rollback_path=rb, out=out.append)
    return rc, "\n".join(out)


def states(m, db):
    rows = [r for r in db.tables["gex_cycle_history"] if not r.get("planted")]
    cls = [m.classify(r, 3, 4) for r in rows]
    return m.state_of(rows, cls), cls.count("TARGET"), cls.count("CORRECT"), cls.count("OTHER")


def trimmed(dt: datetime) -> str:
    """As PostgREST sends it: UTC ISO with the fraction's trailing zeros trimmed (none if all zero)."""
    s = dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")
    frac = f"{dt.microsecond:06d}".rstrip("0")
    return s + ("." + frac if frac else "") + "+00:00"


WIDTH_MICROS = [100000, 120000, 123400, 123450]   # trimmed to 1, 2, 4 and 5 digits


def day_trimmed():
    rows = day()
    for i, r in enumerate(rows):
        r["ts"] = trimmed(_p(r["ts"]).replace(microsecond=WIDTH_MICROS[i % 4]))
        r["created_at"] = trimmed(_p(r["created_at"]).replace(microsecond=WIDTH_MICROS[(i + 1) % 4]))
    return rows


_FRACW = re.compile(r"\.(\d+)(?=[+-]\d{2}:?\d{2}$|Z$|$)")


def strict_datetime(seen):
    """A datetime whose fromisoformat behaves like Python 3.10's: a fraction of exactly 3 or 6 digits, or none."""
    class D(datetime):
        @classmethod
        def fromisoformat(cls, s):
            seen.append(s)
            mm = _FRACW.search(s)
            if mm and len(mm.group(1)) not in (3, 6):
                raise ValueError("Invalid isoformat string: %r" % s)
            return datetime.fromisoformat(s)
    return D


def cells(m) -> list[str]:
    """Each cell runs on its own: a cell that raises is reported as that cell's failure, by name."""
    fails = []
    tmp = Path(tempfile.mkdtemp(prefix="fx24_"))
    real = {}
    cell_fns = []

    # C1 check BEFORE
    def c1():
        rows = day(); db = DB(rows, CAL, tmp / "c1.json")
        rc, out = run(m, ["--check"], db, tmp / "c1.json")
        if not (rc == 0 and "TARGET=9 CORRECT=79 OTHER=0" in out and "state=BEFORE" in out and not db.updates):
            fails.append("C1 check BEFORE: rc=%s updates=%d out=%r" % (rc, len(db.updates), out[-160:]))
    cell_fns.append(('C1', c1))

    # C2 apply from BEFORE
    def c2():
        rows = day(); orig = {r["ts"]: r for r in [dict(x) for x in rows]}; rb = tmp / "c2.json"; db = DB(rows, CAL, rb)
        rc, out = run(m, ["--apply"], db, rb)
        pay_ok = len(db.updates) == 9 and all(set(p) == {"conviction"} for p, _, _ in db.updates)
        filt_ok = all({c for op, c, v in f if op == "eq"} >= {"symbol", "expiry_date", "ts", "conviction"}
                      and any(c == "conviction" and float(v) == float(orig[next(v2 for o2, c2, v2 in f if c2 == "ts")]["conviction"])
                              for op, c, v in f) for _, f, _ in db.updates)
        first_ok = bool(db.updates) and all(ex for _, _, ex in db.updates)
        new_ok = all(r["conviction"] == conviction_for(r["runnerup_share_ratio"], 3, True)[0]
                     for r in rows if not r.get("planted"))
        rb_ok = rb.exists() and (os.name != "posix" or stat.S_IMODE(rb.stat().st_mode) == 0o600) and len(__import__("json").loads(rb.read_text())) == 9
        if not (rc == 0 and pay_ok and filt_ok and first_ok and new_ok and rb_ok and "read-back state=DONE" in out):
            fails.append("C2 apply: rc=%s pay=%s filt=%s first=%s new=%s rb=%s" % (rc, pay_ok, filt_ok, first_ok, new_ok, rb_ok))
        real["after_c2"] = rows
    cell_fns.append(('C2', c2))

    # C3 minute test with :05 seconds
    def c3():
        if not (m.ist_minute("2026-12-23T03:40:05+00:00") == "09:10"
                and m.classify(next(r for r in day() if m.ist_minute(r["ts"]) == "09:10"), 3, 4) == "TARGET"):
            fails.append("C3 minute test: 09:10:05 not minute 09:10 or not TARGET")
    cell_fns.append(('C3', c3))

    # C4 a 10th TARGET at 09:20
    def c4():
        rows = day(); r920 = next(r for r in rows if m.ist_minute(r["ts"]) == "09:20")
        r920["conviction"] = conviction_for(r920["runnerup_share_ratio"], 4, True)[0]
        db = DB(rows, CAL, tmp / "c4.json"); rc, out = run(m, ["--apply"], db, tmp / "c4.json")
        if not (rc == 2 and not db.updates and "REFUSED" in out):
            fails.append("C4 tenth TARGET: rc=%s updates=%d" % (rc, len(db.updates)))
    cell_fns.append(('C4', c4))

    # C5 an OTHER row in a target minute, a hair off the t=4 value
    def c5():
        rows = day(); r900 = next(r for r in rows if m.ist_minute(r["ts"]) == "09:00")
        r900["conviction"] = r900["conviction"] * (1 + 1e-9)
        db = DB(rows, CAL, tmp / "c5.json"); rc, out = run(m, ["--apply"], db, tmp / "c5.json")
        if not (rc == 2 and not db.updates):
            fails.append("C5 OTHER row: rc=%s updates=%d" % (rc, len(db.updates)))
    cell_fns.append(('C5', c5))

    # C6 calendar: 25 Dec open; no 25 Dec row
    def c6():
        db = DB(day(), CAL, tmp / "c6.json"); rc1, _ = run(m, ["--apply"], db, tmp / "c6.json", is_open=is_open_25)
        db2 = DB(day(), [], tmp / "c6b.json"); rc2, _ = run(m, ["--apply"], db2, tmp / "c6b.json")
        if not (rc1 == 2 and rc2 == 2 and not db.updates and not db2.updates):
            fails.append("C6 calendar: rc open25=%s no-row=%s" % (rc1, rc2))
    cell_fns.append(('C6', c6))

    # C7 stop at the 4th update, then PARTIAL, refuse without --resume, finish with --resume
    def c7():
        rows = day(); rb = tmp / "c7.json"; db = DB(rows, CAL, rb, fail_at=4)
        rc1, out1 = run(m, ["--apply"], db, rb)
        st = states(m, db)
        rb_bytes = rb.read_bytes() if rb.exists() else b""
        db.fail_at = None; n_before = len(db.updates)
        rc2, out2 = run(m, ["--apply"], db, rb)
        n_mid = len(db.updates)
        rc3, out3 = run(m, ["--apply", "--resume"], db, rb)
        st3 = states(m, db)
        if not (rc1 == 1 and "3 written" in out1 and st[0] == "PARTIAL" and st[1] == 6
                and rc2 == 2 and n_mid == n_before and "PARTIAL" in out2
                and rc3 == 0 and st3[0] == "DONE" and rb.read_bytes() == rb_bytes and rb_bytes):
            fails.append("C7 partial: rc1=%s st=%s rc2=%s rc3=%s st3=%s same_file=%s"
                         % (rc1, st, rc2, rc3, st3, rb.exists() and rb.read_bytes() == rb_bytes))
    cell_fns.append(('C7', c7))

    # C8 DONE writes nothing
    def c8():
        db = DB(real["after_c2"], CAL, tmp / "c2.json"); rc, out = run(m, ["--apply"], db, tmp / "c2.json")
        if not (rc == 0 and not db.updates and "DONE" in out):
            fails.append("C8 DONE: rc=%s updates=%d" % (rc, len(db.updates)))
    cell_fns.append(('C8', c8))

    # C9 rollback file cannot be written
    def c9():
        blocker = tmp / "afile"; blocker.write_text("x")
        db = DB(day(), CAL, blocker / "rb.json"); rc, out = run(m, ["--apply"], db, blocker / "rb.json")
        if not (rc == 2 and not db.updates):
            fails.append("C9 unwritable rollback file: rc=%s updates=%d" % (rc, len(db.updates)))
    cell_fns.append(('C9', c9))

    # C10 BEFORE with a rollback file already there
    def c10():
        rows = day(); rb = tmp / "c10.json"
        m.write_rollback(rb, [{"symbol": r["symbol"], "expiry_date": r["expiry_date"], "ts": r["ts"],
                               "old": r["conviction"], "new": conviction_for(r["runnerup_share_ratio"], 3, True)[0]}
                              for r in rows if not r.get("planted") and m.ist_minute(r["ts"]) in TARGET_MIN])
        before = rb.read_bytes(); db = DB(rows, CAL, rb)
        rc1, _ = run(m, ["--apply"], db, rb); n1 = len(db.updates)
        rc2, _ = run(m, ["--apply", "--resume"], db, rb)
        if not (rc1 == 2 and n1 == 0 and rc2 == 0 and states(m, db)[0] == "DONE" and rb.read_bytes() == before):
            fails.append("C10 BEFORE with file: rc1=%s n1=%d rc2=%s" % (rc1, n1, rc2))
    cell_fns.append(('C10', c10))

    # C11 rollback restores bit for bit; a second rollback changes nothing
    def c11():
        rows = day(); old = {r["ts"]: r["conviction"] for r in rows}; rb = tmp / "c11.json"; db = DB(rows, CAL, rb)
        run(m, ["--apply"], db, rb); n_apply = len(db.updates)
        rc1, _ = run(m, ["--rollback"], db, rb); n1 = len(db.updates) - n_apply
        restored = all(r["conviction"] == old[r["ts"]] for r in rows)
        rc2, _ = run(m, ["--rollback"], db, rb); n2 = len(db.updates) - n_apply - n1
        if not (rc1 == 0 and n1 == 9 and restored and states(m, db)[0] == "BEFORE" and rc2 == 0 and n2 == 0):
            fails.append("C11 rollback: rc1=%s n1=%d restored=%s rc2=%s n2=%d" % (rc1, n1, restored, rc2, n2))
    cell_fns.append(('C11', c11))

    # C12 the 24 Dec bound
    def c12():
        db = DB(day(), CAL, tmp / "c12.json"); rc, out = run(m, ["--check"], db, tmp / "c12.json")
        hi = datetime(2026, 12, 24, 0, 0, tzinfo=IST)
        reads = [f for t, f in db.selects if t == "gex_cycle_history"]
        bounded = reads and all(any(op == "lt" and c == "ts" and _p(v) == hi for op, c, v in f) for f in reads)
        leaked = [r for r in db.returned if r.get("planted")]
        if not (rc == 0 and bounded and not leaked):
            fails.append("C12 24 Dec bound: rc=%s bounded=%s leaked=%d" % (rc, bounded, len(leaked)))
    cell_fns.append(('C12', c12))

    # C13 market hours
    def c13():
        db = DB(day(), CAL, tmp / "c13.json")
        rc, _ = run(m, ["--check"], db, tmp / "c13.json", now=datetime(2026, 12, 29, 10, 0, tzinfo=IST))
        if not (rc == 2 and not db.selects):
            fails.append("C13 market hours: rc=%s reads=%d" % (rc, len(db.selects)))
    cell_fns.append(('C13', c13))

    # C14 no figure printed
    def c14():
        rows = day(); rb = tmp / "c14.json"; db = DB(rows, CAL, rb)
        _, o1 = run(m, ["--check"], db, rb); _, o2 = run(m, ["--apply"], db, rb)
        figs = re.findall(r"\d+\.\d{3,}", o1 + o2)
        if figs:
            fails.append("C14 figures printed: %s" % figs[:3])
    cell_fns.append(('C14', c14))

    # C15 fractions of 1, 2, 4 and 5 digits, under a 3.10-like parser
    def c15():
        seen = []
        real_dt = m.datetime
        m.datetime = strict_datetime(seen)
        try:
            rows = day_trimmed(); raw_ts = {r["ts"] for r in rows}; rb = tmp / "c15.json"; db = DB(rows, CAL, rb)
            rc1, o1 = run(m, ["--check"], db, rb)
            rc2, o2 = run(m, ["--apply"], db, rb)
        finally:
            m.datetime = real_dt
        bad = [x for x in seen if _FRACW.search(x) and len(_FRACW.search(x).group(1)) not in (3, 6)]
        sent = [next(v for op, c, v in f if c == "ts") for _, f, _ in db.updates]
        widths = {len(_FRACW.search(r).group(1)) for r in raw_ts if _FRACW.search(r)}
        if not (rc1 == 0 and "state=BEFORE" in o1 and rc2 == 0 and "read-back state=DONE" in o2 and not bad
                and len(sent) == 9 and all(x in raw_ts for x in sent) and widths >= {1, 2, 4, 5}):
            fails.append("C15 trimmed fractions: rc=%s/%s bad=%d sent_raw=%s widths=%s"
                         % (rc1, rc2, len(bad), all(x in raw_ts for x in sent), sorted(widths)))
    cell_fns.append(('C15', c15))

    for name, fn in cell_fns:
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            fails.append("%s raised %s: %s" % (name, type(e).__name__, str(e)[:80]))
    return fails


SRC_TEXT = SRC.read_text() if SRC.exists() else ""
if not SRC_TEXT:
    print("FAIL scripts/fx24_conviction_correct.py does not exist")
    print("FX24 FAIL (1)")
    sys.exit(1)

fails = cells(load(SRC_TEXT))
for f in fails:
    print("FAIL", f)

MUTANTS = [
    ("tolerance compare", "if float(c) == conviction_for(r, t_old, True)[0]:",
     "if abs(float(c) - conviction_for(r, t_old, True)[0]) < 1e-3:"),
    ("extra payload key", 'update({"conviction": to})', 'update({"conviction": to, "conviction_reason": None})'),
    ("old-value filter dropped", '.eq("ts", key["ts"])\n           .eq("conviction", frm)', '.eq("ts", key["ts"])'),
    ("t_old = t_now", "return t_now, t_now + 1", "return t_now, t_now"),
    ("minute test by full time", 'strftime("%H:%M")', 'strftime("%H:%M:%S")'),
    ("lt -> lte on the 24 Dec bound", '.lt("ts", HI.isoformat())', '.lte("ts", HI.isoformat())'),
    ("fraction normaliser removed", 'datetime.fromisoformat(_norm_frac(str(s).replace("Z", "+00:00")))',
     'datetime.fromisoformat(str(s).replace("Z", "+00:00"))'),
]
caught = 0
for name, a, b in MUTANTS:
    if SRC_TEXT.count(a) != 1:
        fails.append("mutant %r: anchor not found once" % name); continue
    try:
        mf = cells(load(SRC_TEXT.replace(a, b)))
    except Exception as e:  # noqa: BLE001 -- a crash is a catch
        mf = ["raised %s" % type(e).__name__]
    if mf:
        caught += 1
    else:
        fails.append("mutant %r not caught" % name)
print("mutants caught %d/%d" % (caught, len(MUTANTS)))
print("FX24 ALL PASS (15 cells, %d mutants)" % caught if not fails else "FX24 FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
