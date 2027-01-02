#!/usr/bin/env python3
"""FX-69 method A (engine 2 Jan 2027 10:16 IST): replay_breadth_from_ticks.py, read-only. Offline: tick files are
written to a temp dir, Kite and the database are fakes; no network, no credential, no price printed.

What each cell would catch (CLAUDE.md rule 0). Every cell is red on bddd77d, where the program does not exist.
  A1  the streaming replay equals an independent brute-force reading of the live rule (newest non-empty EQ
      last_price in [t - 10 min, t]) at 40 instants over a synthetic day with out-of-order ticks across symbols
  A2  rule 0a: a tick 1 second after t, with an extreme price, changes nothing at t, and no tick after t is in
      the replay's state. (A stream that reads past t is caught by A1 and A7 across many instants; at one instant
      the file reader's own bound already stops it)
  A3  the window's edges: a tick exactly 10 minutes before t counts; one a millisecond older does not
  A4  EQ rows only (option and index rows ignored); an empty last_price is skipped and the older price kept
  A5  the key: an empty tradingsymbol falls back to symbol
  A6  coverage = matched / stocks with a tick in the window (an unmatched stock is in the denominator)
  A7  end to end: stored rows made by the brute-force rule pass P2-P5 (RESULT PASS); --control-bump 0.5 on a
      near-zero day gives CONTROL VALID
  A8  gaps: a hole between files is listed, and a freeze-log gap=1 line on the day is listed (not one on
      another day)
  A9  nothing printed carries a price
  A10 read-only: no table written; --apply refused by argparse
  A11 market hours: refused on a trading day at 11:00 IST, before any read
  A12 the state keeps the newer tick when an older-stamped one comes after it in the stream (tested on the state
      directly; files not sorted by ts are caught by A1 and A7)
  A13 diag: of two ticks-only stocks, the one whose volume never changes is counted as without a trade and the one
      whose volume changes is not; a stock with candles and no tick at all is counted as candles-only with no tick
      today
Run: python3 tests/test_fx69_tick_replay.py   (exit 0 PASS, 1 FAIL)
"""
import contextlib
import csv
import gzip
import importlib.util
import io
import random
import sys
import tempfile
import types
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
SRC = REPO / "replay_breadth_from_ticks.py"
IST = timezone(timedelta(hours=5, minutes=30))
DAY = date(2027, 1, 1)
COLS = ["id", "ts", "exchange", "symbol", "instrument_type", "instrument_token", "tradingsymbol", "expiry_date",
        "strike", "last_price", "open_interest", "volume"]


def load():
    if not SRC.exists():
        raise AssertionError("replay_breadth_from_ticks.py does not exist")
    spec = importlib.util.spec_from_file_location("rbt", SRC)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def at(hh, mm, ss=0.0):
    return datetime.combine(DAY, time(hh, mm), IST) + timedelta(seconds=ss)


def pg(dt):
    """psql's CSV form of a timestamptz: 'YYYY-MM-DD HH:MM:SS.ffff+00', fraction trimmed."""
    s = dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S.%f").rstrip("0").rstrip(".")
    return s + "+00"


def write_files(d, ticks, windows):
    """ticks: dicts with ts (aware), sym, price, type, vol, ts_sym (tradingsymbol, default sym). windows: [(HHMM, HHMM)]."""
    day_dir = Path(d) / DAY.isoformat()
    day_dir.mkdir(parents=True, exist_ok=True)
    for a, b in windows:
        lo = datetime.combine(DAY, time(int(a[:2]), int(a[2:])), IST)
        hi = datetime.combine(DAY, time(int(b[:2]), int(b[2:])), IST)
        rows = [t for t in ticks if lo <= t["ts"] < hi]
        with gzip.open(day_dir / f"ticks_{a}_{b}.csv.gz", "wt", encoding="utf-8", newline="") as fh:
            w = csv.writer(fh)
            w.writerow(COLS)
            for i, t in enumerate(rows):
                w.writerow([i, pg(t["ts"]), "NSE", t["sym"], t.get("type", "EQ"), i, t.get("ts_sym", t["sym"]), "",
                            "", "" if t["price"] is None else t["price"], "", t.get("vol", "")])


def windows_for(h0, h1):
    out, t = [], datetime.combine(DAY, time(h0, 0))
    end = datetime.combine(DAY, time(h1, 0))
    while t < end:
        n = t + timedelta(minutes=5)
        out.append((t.strftime("%H%M"), n.strftime("%H%M")))
        t = n
    return out


def brute(ticks, t, prev, m):
    """The live rule, read straight from its definition over every tick (independent of the streaming code)."""
    best = {}
    for k in ticks:
        if k.get("type", "EQ") != "EQ" or k["price"] is None:
            continue
        sym = k.get("ts_sym") or k["sym"]
        if t - timedelta(minutes=10) <= k["ts"] <= t:
            if sym not in best or k["ts"] >= best[sym][0]:
                best[sym] = (k["ts"], k["price"])
    return m.breadth_from_prices({s: p for s, (_, p) in best.items()}, prev)


# ---------------------------------------------------------------------------------------------- fakes
class Q:
    def __init__(self, db, t):
        self.db, self.t, self.f, self.rng, self.op = db, t, [], None, "select"

    def select(self, *a):
        return self

    def eq(self, c, v):
        self.f.append((c, "eq", v))
        return self

    def gte(self, c, v):
        self.f.append((c, "gte", v))
        return self

    def lte(self, c, v):
        self.f.append((c, "lte", v))
        return self

    def order(self, *a, **k):
        return self

    def range(self, a, b):
        self.rng = (a, b)
        return self

    def insert(self, *a, **k):
        self.op = "insert"
        return self

    def upsert(self, *a, **k):
        self.op = "upsert"
        return self

    def update(self, *a, **k):
        self.op = "update"
        return self

    def delete(self, *a, **k):
        self.op = "delete"
        return self

    def execute(self):
        if self.op != "select":
            self.db.writes.append((self.t, self.op))
            return types.SimpleNamespace(data=[])
        rows = list(self.db.rows.get(self.t, []))
        for c, op, v in self.f:
            if op == "gte":
                rows = [r for r in rows if r[c] >= v]
            elif op == "lte":
                rows = [r for r in rows if r[c] <= v]
        a, b = self.rng or (0, len(rows))
        return types.SimpleNamespace(data=rows[a:b + 1])


class DB:
    def __init__(self, rows):
        self.rows, self.writes = rows, []

    def table(self, t):
        return Q(self, t)


class Kite:
    def __init__(self, minute, daily):
        self.minute, self.daily, self.calls = minute, daily, 0

    def profile(self):
        self.calls += 1
        return {"user_id": "AB1234"}

    def instruments(self, ex):
        self.calls += 1
        syms = sorted(set(self.minute) | set(self.daily))
        return [{"tradingsymbol": s, "instrument_token": i, "segment": "NSE", "instrument_type": "EQ"}
                for i, s in enumerate(syms)]

    def historical_data(self, token, start, end, interval):
        self.calls += 1
        sym = sorted(set(self.minute) | set(self.daily))[token]
        if interval == "day":
            return [{"date": datetime.combine(start.date(), time(0, 0), IST), "close": self.daily[sym]}] \
                if sym in self.daily else []
        return [b for b in self.minute.get(sym, [])
                if start.replace(tzinfo=IST) <= b["date"] <= end.replace(tzinfo=IST)]


def syn_ticks(n=40, seed=7):
    """n stocks around 1000 + i, moves within +-0.3 %, ticks at random seconds 10:00-11:00 IST, plus noise rows."""
    rnd = random.Random(seed)
    prev = {f"S{i:03d}": 1000.0 + i for i in range(n)}
    ticks = []
    for s, p in prev.items():
        for _ in range(rnd.randint(5, 60)):
            sec = rnd.uniform(0, 3600)
            ticks.append({"ts": at(10, 0, sec), "sym": s, "price": round(p * (1 + rnd.uniform(-0.003, 0.003)), 2),
                          "vol": rnd.randint(1, 5)})
    ticks += [{"ts": at(10, 30), "sym": "NIFTY25JAN", "price": 99999.0, "type": "OPTIDX"},
              {"ts": at(10, 30), "sym": "NIFTY 50", "price": 88888.0, "type": "SPOT"}]
    return ticks, prev


def stored_for(m, ticks, prev, instants):
    rows = []
    for t in instants:
        r = brute(ticks, t, prev, m)
        rows.append({"ts": t.astimezone(timezone.utc).isoformat(), "advances": r["advances"],
                     "declines": r["declines"], "up_4pct": r["up_4pct"], "down_4pct": r["down_4pct"],
                     "breadth_score": r["breadth_score"], "coverage_pct": round(r["coverage_pct"], 2)})
    return rows


def full_run(argv, ticks, prev, stored, windows, log_text=None, kite=None, now=None, trading=True):
    m = load()
    d = tempfile.mkdtemp()
    write_files(d, ticks, windows)
    logp = Path(d) / "freeze.log"
    logp.write_text(log_text or "", encoding="utf-8")
    copy_rows = [{"ticker": f"NSE:{s}", "last_price": p, "ts": "2027-01-01T07:53:25.06277+00:00"}
                 for s, p in prev.items()]
    db = DB({"breadth_intraday_history": stored, m.RB.COPY_TABLE: copy_rows})
    lines = []
    code = m.run(["--ticks-dir", d, "--freeze-log", str(logp)] + argv, db, kite,
                 lambda iso: ("2026-12-31", "rule-engine"), sleep=lambda s: None, out=lines.append,
                 now=now or datetime(2027, 1, 2, 16, 30, tzinfo=IST), is_trading_day=lambda d: trading)
    return code, "\n".join(lines), db


results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


def replay_at(m, ticks, instants, prev, windows, lag=0.0):
    d = tempfile.mkdtemp()
    write_files(d, ticks, windows)
    files = m.day_files(Path(d), DAY)
    ts = [t.timestamp() for t in instants]
    rp = m.Replay(m.read_ticks(files, ts[0] - 600, ts[-1] + lag, DAY), lag)
    out = []
    for t in ts:
        rp.advance_to(t)
        out.append(m.breadth_from_prices(rp.prices(t), prev))
    return out, rp


def a1():
    m = load()
    ticks, prev = syn_ticks()
    inst = [at(10, 11, 7.3) + timedelta(seconds=73.1 * k) for k in range(40)]
    got, _ = replay_at(m, ticks, inst, prev, windows_for(10, 11))
    want = [brute(ticks, t, prev, m) for t in inst]
    bad = [i for i, (g, w) in enumerate(zip(got, want)) if g != w]
    assert not bad, f"{len(bad)} instants differ, first {bad[:3]}"


def a2():
    m = load()
    ticks, prev = syn_ticks(10)
    t = at(10, 40, 0)
    spike = ticks + [{"ts": t + timedelta(seconds=1), "sym": "S001", "price": 5000.0}]
    a, _ = replay_at(m, ticks, [t], prev, windows_for(10, 11))
    b, rp = replay_at(m, spike, [t], prev, windows_for(10, 11))
    assert a == b, (a, b)
    assert all(e <= t.timestamp() for e, _ in rp.latest.values()), "a tick after t was read into the state"


def a3():
    m = load()
    prev = {"A": 100.0, "B": 100.0}
    t = at(10, 30)
    ticks = [{"ts": t - timedelta(minutes=10), "sym": "A", "price": 101.0},
             {"ts": t - timedelta(minutes=10, milliseconds=1), "sym": "B", "price": 99.0}]
    (r,), _ = replay_at(m, ticks, [t], prev, windows_for(10, 11))
    assert r["with_tick"] == 1 and r["advances"] == 1 and r["declines"] == 0, r


def a4():
    m = load()
    prev = {"A": 100.0}
    t = at(10, 30)
    ticks = [{"ts": t - timedelta(minutes=3), "sym": "A", "price": 103.0},
             {"ts": t - timedelta(minutes=1), "sym": "A", "price": None},
             {"ts": t - timedelta(minutes=1), "sym": "A", "price": 50.0, "type": "OPTSTK"}]
    (r,), _ = replay_at(m, ticks, [t], prev, windows_for(10, 11))
    assert r["advances"] == 1 and r["with_tick"] == 1, r


def a5():
    m = load()
    prev = {"XYZ": 100.0}
    t = at(10, 30)
    ticks = [{"ts": t - timedelta(minutes=2), "sym": "XYZ", "ts_sym": "", "price": 90.0}]
    (r,), _ = replay_at(m, ticks, [t], prev, windows_for(10, 11))
    assert r["declines"] == 1 and r["down_4pct"] == 1, r


def a6():
    m = load()
    prev = {"A": 100.0}
    t = at(10, 30)
    ticks = [{"ts": t - timedelta(minutes=2), "sym": "A", "price": 100.0},
             {"ts": t - timedelta(minutes=2), "sym": "NEW", "price": 10.0}]
    (r,), _ = replay_at(m, ticks, [t], prev, windows_for(10, 11))
    assert r["with_tick"] == 2 and r["matched"] == 1 and r["coverage_pct"] == 50.0, r


def a7():
    m = load()
    ticks, prev = syn_ticks()
    inst = [at(10, 15) + timedelta(minutes=k) for k in range(40)]
    stored = stored_for(m, ticks, prev, inst)
    code, out, _ = full_run(["--date", "2027-01-01", "--from", "10:15", "--to", "10:55"], ticks, prev, stored,
                            windows_for(10, 11))
    assert code == 0 and "RESULT PASS" in out and "rows 40;" in out, out
    code, out, _ = full_run(["--date", "2027-01-01", "--from", "10:15", "--to", "10:55", "--control-bump", "0.5"],
                            ticks, prev, stored, windows_for(10, 11))
    assert code == 0 and "CONTROL VALID" in out, out


def a8():
    ticks, prev = syn_ticks(5)
    w = [x for x in windows_for(10, 11) if x[0] != "1020"]
    log = ("2027-01-01T04:55:01Z window=2027-01-01T04:10:00Z..2027-01-01T04:55:00Z rows=9 bytes=9 gap=1 file=x\n"
           "2026-12-31T04:55:01Z window=2026-12-31T04:10:00Z..2026-12-31T04:55:00Z rows=9 bytes=9 gap=1 file=y\n")
    code, out, _ = full_run(["--date", "2027-01-01", "--from", "10:30", "--to", "10:40"], ticks, prev,
                            stored_for(load(), ticks, prev, [at(10, 30)]), w, log_text=log)
    assert "holes between files 1 1020-1025" in out and "gap=1 windows 1 09:40-10:25" in out, out


def a9():
    m = load()
    ticks, prev = syn_ticks()
    inst = [at(10, 15) + timedelta(minutes=k) for k in range(10)]
    code, out, _ = full_run(["--date", "2027-01-01", "--from", "10:15", "--to", "10:25"], ticks, prev,
                            stored_for(m, ticks, prev, inst), windows_for(10, 11))
    prices = {str(k["price"]) for k in ticks if k["price"] is not None} | {str(v) for v in prev.values()}
    leaked = [p for p in prices if p in out]
    assert leaked == [], leaked[:5]


def a10():
    m = load()
    ticks, prev = syn_ticks()
    inst = [at(10, 15) + timedelta(minutes=k) for k in range(5)]
    code, out, db = full_run(["--date", "2027-01-01", "--from", "10:15", "--to", "10:20"], ticks, prev,
                             stored_for(m, ticks, prev, inst), windows_for(10, 11))
    assert db.writes == [], db.writes
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            m.parse(["--date", "2027-01-01", "--ticks-dir", "x", "--apply"])
    except SystemExit:
        return
    raise AssertionError("--apply accepted")


def a11():
    ticks, prev = syn_ticks(5)
    code, out, db = full_run(["--date", "2027-01-01"], ticks, prev, [], windows_for(10, 11),
                             now=datetime(2027, 1, 4, 11, 0, tzinfo=IST), trading=True)
    assert code == 2 and "REFUSED" in out and "Nothing read" in out and "files" not in out, out


def a12():
    m = load()
    t = at(10, 30).timestamp()
    # Straight to the state, past the file reader's sort: the newer tick comes first, the older second.
    rp = m.Replay(iter([(t - 60, "A", 103.0, None), (t - 240, "A", 97.0, None)]))
    rp.advance_to(t)
    r = m.breadth_from_prices(rp.prices(t), {"A": 100.0})
    assert r["advances"] == 1 and r["declines"] == 0, r


def a13():
    m = load()
    prev = {"T": 100.0, "C": 100.0, "B": 100.0, "V": 100.0}
    t = at(10, 30)
    ticks = [{"ts": t - timedelta(minutes=k), "sym": "T", "price": 100.5, "vol": 7} for k in (25, 15, 5, 1)] + \
            [{"ts": t - timedelta(minutes=k), "sym": "B", "price": 100.5, "vol": 10 + k} for k in (8, 2)] + \
            [{"ts": t - timedelta(minutes=k), "sym": "V", "price": 100.5, "vol": 30 - k} for k in (6, 3)]
    candles = {"C": ([10 * 60 + 25], [100.5]), "B": ([10 * 60 + 27], [100.5])}
    d = tempfile.mkdtemp()
    write_files(d, ticks, windows_for(9, 11))
    stored = [{"ts": t.astimezone(timezone.utc).isoformat()}]
    r = m.diag(m.day_files(Path(d), DAY), stored, prev, candles, DAY, 0.0)
    assert r["ticks_only"].startswith("median 2") and r["ticks_only_without_a_trade_in_10_min"].startswith("median 1") \
        and r["candles_only_no_tick_at_all_today"].startswith("median 1") and r["both"].startswith("median 1"), r


for n, f in [("A1", a1), ("A2", a2), ("A3", a3), ("A4", a4), ("A5", a5), ("A6", a6), ("A7", a7), ("A8", a8),
             ("A9", a9), ("A10", a10), ("A11", a11), ("A12", a12), ("A13", a13)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why[:300]}")
if bad:
    print(f"FX-69 TICK REPLAY FAIL ({len(bad)})")
    sys.exit(1)
print(f"FX-69 TICK REPLAY PASS ({len(results)}/{len(results)})")
