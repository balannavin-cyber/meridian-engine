#!/usr/bin/env python3
"""FX-69 Phase 1 (engine rulings 1 Jan 2027 13:27 IST and 2 Jan 2027 05:13 / 06:24 IST): rebuild_breadth_from_kite.py,
read-only. Offline: Kite and the database are fakes; no network, no credential, no price printed.

What each cell would catch (CLAUDE.md rule 0). Every cell is red on 282dd0d, where the program does not exist.
  R1  the class thresholds: 0.05 exactly is unchanged, just above is an advance, -0.05 exactly is unchanged; 4.0
      exactly is up 4 %, -4.0 exactly is down 4 %; the score rounds to one place; the regime turns at +-20
  R2  rule 0a: no candle that ends after the instant is ever read. A spy records every candle the rule uses, over
      every instant of a synthetic day, and each must satisfy start + 1 <= t; and a later candle with an extreme
      close changes nothing
  R3  the window: a stock whose newest candle started more than 10 minutes before t drops out of the universe count
  R4  coverage = matched / stocks with a candle
  R5  judge(): identical rows pass P2-P5; a row the rebuild cannot compute fails P2; a 2.1-point difference on 6 %
      of rows fails P2; a 5.1 on one row fails P2; P3 ignores rows within 2.0 of +-20 and catches one beyond;
      a 4-stock up 4 % difference fails P4; a 2.1-point coverage difference fails P5
  R6  the control: on a synthetic day whose stocks sit near zero change, raising every close by 0.5 % fails P2
  R7  P1: only tickers the copy shows as loaded on the day are judged; a mismatch is listed by ticker, never a price
  R8  nothing printed carries a price: a full run's output holds none of the candle closes or previous closes
  R9  read-only: no table is written, and the program has no --apply (argparse refuses it)
  R10 Kite calls are paced: a sleep of PACE_S between calls
  R11 the end-to-end run on a synthetic day whose stored rows were made by the live rule passes P2-P5 (RESULT PASS)
  R12 market hours: on a trading day between 08:30 and 15:55 IST the program refuses before any read (box rule;
      engine B6: no Kite pull before 15:55); at 16:00, or on a closed day at 11:00, it runs
Engine review of #229, 2 Jan 2027 07:10 IST (R13-R15 red on 0d70ec0):
  R13 the Kite login is checked first: one profile() call before any other read; refused -> one line, exit 2, no
      further Kite call and no table read, and the line holds neither the token nor the reply text
  R14 a token refusal in the middle of a run stops at once: no retry, no further call, exit 2
  R15 a progress line every 200 stocks, counts only
Engine 2 Jan 2027 08:43 IST (R16-R17 red on 677eeb1 under Python 3.10; 3.11+ accepts the forms, so green there
proves nothing). The database drops trailing zeros from a time's fraction of a second, and 3.10's fromisoformat takes
only 0, 3 or 6 digits. The tool now reads every stored time with core.ts_parse.parse_pg_ts:
  R16 stored rows whose times carry fractions of 0-6 digits are all read and judged (the 08:20 Part 1 crash)
  R17 copy rows whose times carry fractions of 0-6 digits are all counted on their day; a row whose time cannot be
      read is skipped and the count of such rows is printed, never dropped in silence
  R18 a stored row whose time cannot be read stops the run with exit 1 and no verdict, never a thinner judged set
Run: python3 tests/test_fx69_breadth_rebuild.py   (exit 0 PASS, 1 FAIL)
"""
import contextlib
import importlib.util
import io
import sys
import types
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SRC = REPO / "rebuild_breadth_from_kite.py"
IST = timezone(timedelta(hours=5, minutes=30))
DAY = date(2027, 1, 1)


def load():
    if not SRC.exists():
        raise AssertionError("rebuild_breadth_from_kite.py does not exist")
    spec = importlib.util.spec_from_file_location("rbk", SRC)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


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


class TokenException(Exception):
    pass


class Kite:
    def __init__(self, minute, daily, refuse_login=False, refuse_after=None):
        self.minute, self.daily, self.calls = minute, daily, 0
        self.refuse_login, self.refuse_after = refuse_login, refuse_after

    def profile(self):
        self.calls += 1
        if self.refuse_login:
            raise TokenException("Incorrect `api_key` or `access_token`. reply-text-XYZ")
        return {"user_id": "AB1234"}

    def instruments(self, ex):
        self.calls += 1
        return [{"tradingsymbol": s, "instrument_token": i, "segment": "NSE", "instrument_type": "EQ"}
                for i, s in enumerate(sorted(set(self.minute) | set(self.daily)))]

    def historical_data(self, token, start, end, interval):
        self.calls += 1
        if self.refuse_after is not None and self.calls > self.refuse_after:
            raise TokenException("Incorrect `api_key` or `access_token`. reply-text-XYZ")
        sym = sorted(set(self.minute) | set(self.daily))[token]
        if interval == "day":
            return [{"date": datetime.combine(start.date(), time(0, 0), IST), "close": self.daily[sym]}] \
                if sym in self.daily else []
        return [b for b in self.minute.get(sym, []) if start.replace(tzinfo=IST) <= b["date"] <= end.replace(tzinfo=IST)]


def bar(hh, mm, close):
    return {"date": datetime(2027, 1, 1, hh, mm, tzinfo=IST), "close": close}


results = []


def cell(name, fn):
    try:
        fn()
        results.append((name, True, ""))
    except Exception as e:  # noqa: BLE001 -- a cell reports any failure as its own
        results.append((name, False, f"{type(e).__name__}: {e}"))


def T(hh, mm, ss=0):
    return hh * 60 + mm + ss / 60.0


# ---------------------------------------------------------------------------------------------- cells
def r1():
    m = load()
    assert m.classify(0.05)[0] == "unch" and m.classify(0.0501)[0] == "adv"
    assert m.classify(-0.05)[0] == "unch" and m.classify(-0.0501)[0] == "dec"
    assert m.classify(4.0) == ("adv", True, False) and m.classify(3.999)[1] is False
    assert m.classify(-4.0) == ("dec", False, True)
    assert m.regime(20) == "BULLISH" and m.regime(19.9) == "NEUTRAL" and m.regime(-20) == "BEARISH"
    c = {"A": ([600], [101.0]), "B": ([600], [99.0]), "C": ([600], [100.0])}
    r = m.breadth_at(c, {"A": 100.0, "B": 100.0, "C": 100.0}, 601.5)
    assert (r["advances"], r["declines"], r["unchanged"], r["breadth_score"]) == (1, 1, 1, 0.0), r
    c2 = {"A": ([600], [101.0]), "B": ([600], [101.0]), "C": ([600], [99.0])}
    assert m.breadth_at(c2, {"A": 100.0, "B": 100.0, "C": 100.0}, 601.5)["breadth_score"] == 33.3


def r2():
    m = load()
    starts = list(range(int(T(9, 15)), int(T(10, 0))))
    c = {"A": (starts, [100.0 + i * 0.01 for i in range(len(starts))]),
         "B": (starts, [100.0] * len(starts))}
    used = []
    for k in range(int(T(9, 16)) * 10, int(T(10, 0)) * 10, 7):       # instants every 0.7 minute
        t = k / 10.0
        m.breadth_at(c, {"A": 100.0, "B": 100.0}, t, seen=lambda s, start, tt: used.append((start, tt)))
    assert used and all(start + 1 <= tt for start, tt in used), [u for u in used if u[0] + 1 > u[1]][:3]
    # a candle that ends after t, with an extreme close, changes nothing
    t = T(9, 40, 30)
    base = m.breadth_at({"A": ([T(9, 39)], [100.2])}, {"A": 100.0}, t)
    later = m.breadth_at({"A": ([T(9, 39), T(9, 40)], [100.2, 150.0])}, {"A": 100.0}, t)
    assert base == later and base["up_4pct"] == 0, (base, later)


def r3():
    m = load()
    c = {"A": ([T(9, 20)], [101.0]), "B": ([T(9, 35)], [101.0])}
    r = m.breadth_at(c, {"A": 100.0, "B": 100.0}, T(9, 40, 30))   # A started 20.5 min before: out
    assert r["with_candle"] == 1 and r["advances"] == 1, r
    assert m.last_price_at([T(9, 30)], [1.0], T(9, 40)) is not None          # exactly 10 minutes: in
    assert m.last_price_at([T(9, 30)], [1.0], T(9, 40, 30)) is None          # 10.5 minutes: out


def r4():
    m = load()
    c = {"A": ([600], [101.0]), "B": ([600], [101.0]), "C": ([600], [101.0]), "D": ([600], [101.0])}
    r = m.breadth_at(c, {"A": 100.0, "B": 100.0, "C": 100.0}, 601)          # D has no close
    assert r["matched"] == 3 and r["with_candle"] == 4 and abs(r["coverage_pct"] - 75.0) < 1e-9, r


def row(score, up=0, dn=0, cov=90.0):
    return {"breadth_score": score, "up_4pct": up, "down_4pct": dn, "coverage_pct": cov}


def rb(m, score, up=0, dn=0, cov=90.0):
    return {"breadth_score": score, "up_4pct": up, "down_4pct": dn, "coverage_pct": cov, "regime": m.regime(score)}


def r5():
    m = load()
    same = [(row(5.0), rb(m, 5.0)) for _ in range(100)]
    v = m.judge(same)
    assert v["P2"] and v["P3"] and v["P4"] and v["P5"], v
    assert not m.judge(same[:-1] + [(row(5.0), None)])["P2"]
    six = [(row(5.0), rb(m, 7.1)) for _ in range(6)] + same[:94]
    assert not m.judge(six)["P2"]
    four = [(row(5.0), rb(m, 7.1)) for _ in range(4)] + same[:96]
    assert m.judge(four)["P2"]
    assert not m.judge(same[:-1] + [(row(5.0), rb(m, 10.1))])["P2"]
    near = same[:-1] + [(row(19.0), rb(m, 20.5))]            # stored 1.0 from +20: not judged by P3
    assert m.judge(near)["P3"]
    far = same[:-1] + [(row(17.0), rb(m, 20.0))]             # stored 3.0 from +20, regimes differ: P3 fails
    assert not m.judge(far)["P3"]
    assert not m.judge(same[:-1] + [(row(5.0, up=10), rb(m, 5.0, up=14))])["P4"]
    assert m.judge(same[:-1] + [(row(5.0, up=10), rb(m, 5.0, up=13))])["P4"]
    assert not m.judge(same[:-1] + [(row(5.0, cov=90.0), rb(m, 5.0, cov=92.1))])["P5"]


def syn_day(n=60):
    """n stocks, moves spread in -0.3 .. +0.3 % (near zero, where the 0.05 threshold bites)."""
    minute, prev = {}, {}
    for i in range(n):
        s = f"S{i:03d}"
        prev[s] = 1000.0 + i
        chg = (i - n / 2) / n * 0.6
        minute[s] = [bar(9, mm, round(prev[s] * (1 + (chg + 0.002 * (mm % 3)) / 100), 2)) for mm in range(5, 60)]
    return minute, prev


def stored_from(m, minute, prev, instants):
    cand = {s: ([m.minute_of(b["date"], DAY) for b in bs], [b["close"] for b in bs]) for s, bs in minute.items()}
    rows = []
    for t in instants:
        r = m.breadth_at(cand, prev, t)
        ts = (datetime.combine(DAY, time(0, 0), IST) + timedelta(minutes=t)).astimezone(timezone.utc).isoformat()
        rows.append({"ts": ts, "advances": r["advances"], "declines": r["declines"], "up_4pct": r["up_4pct"],
                     "down_4pct": r["down_4pct"], "breadth_score": r["breadth_score"], "coverage_pct": r["coverage_pct"]})
    return rows


def full_run(argv, minute, prev, stored, copy_rows=None, kite=None):
    m = load()
    db = DB({"breadth_universe_members": [{"symbol": s, "exchange": "NSE"} for s in minute],
             "breadth_intraday_history": stored,
             m.COPY_TABLE: copy_rows or []})
    kite = kite or Kite(minute, prev)
    sleeps, lines = [], []
    kw = {}
    if hasattr(m, "hours_refusal"):       # a fixed evening clock, so the cells never meet the market-hours refusal
        kw = {"now": datetime(2027, 1, 4, 16, 30, tzinfo=IST), "is_trading_day": lambda d: True}
    code = m.run(argv, db, kite, lambda d: ("2026-12-31", "rule-engine"), sleep=sleeps.append, out=lines.append, **kw)
    return code, "\n".join(lines), db, kite, sleeps


INSTANTS = [T(9, 30, 5), T(9, 35, 4), T(9, 40, 6), T(9, 45, 3), T(9, 50, 2)]


def r6():
    m = load()
    minute, prev = syn_day()
    stored = stored_from(m, minute, prev, INSTANTS)
    code, out, *_ = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55", "--control-bump", "0.5"],
                             minute, prev, stored)
    assert "CONTROL VALID" in out and code == 0, out


def r7():
    m = load()
    minute, prev = syn_day(10)
    loaded = "2027-01-01T07:53:25+00:00"
    old = "2026-12-31T03:35:07+00:00"
    copy_rows = [{"ticker": f"NSE:{s}", "last_price": prev[s], "ts": loaded} for s in list(prev)[:8]] + \
                [{"ticker": f"NSE:{s}", "last_price": 1.0, "ts": old} for s in list(prev)[8:]]
    bad_prev = dict(prev, S001=prev["S001"] + 0.01)
    code, out, *_ = full_run(["--date", "2027-01-01", "--p1"], minute, bad_prev, [], copy_rows)
    assert "copy tickers loaded 2027-01-01 = 8" in out and "mismatches 1" in out and "S001" in out, out
    forms = {f(v) for v in (bad_prev["S001"], prev["S001"]) for f in (repr, str, lambda x: f"{x:.2f}", lambda x: f"{x:g}")}
    assert code == 1 and not [x for x in forms if x in out], (out, forms)


def r8():
    m = load()
    minute, prev = syn_day(20)
    stored = stored_from(m, minute, prev, INSTANTS)
    code, out, *_ = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55"], minute, prev, stored)
    prices = {f"{b['close']}" for bs in minute.values() for b in bs} | {f"{v}" for v in prev.values()}
    leaked = [p for p in prices if p in out]
    assert leaked == [], leaked[:5]


def r9():
    m = load()
    minute, prev = syn_day(20)
    stored = stored_from(m, minute, prev, INSTANTS)
    code, out, db, *_ = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55"], minute, prev, stored)
    assert db.writes == [], db.writes
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            m.parse(["--date", "2027-01-01", "--apply"])
    except SystemExit:
        return
    raise AssertionError("--apply accepted")


def r10():
    m = load()
    minute, prev = syn_day(20)
    stored = stored_from(m, minute, prev, INSTANTS)
    code, out, db, kite, sleeps = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55"],
                                           minute, prev, stored)
    assert kite.calls > 1 and len(sleeps) == kite.calls - 1 and all(s == m.PACE_S for s in sleeps), (kite.calls, sleeps[:3])


def r11():
    m = load()
    minute, prev = syn_day()
    stored = stored_from(m, minute, prev, INSTANTS)
    code, out, *_ = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55"], minute, prev, stored)
    assert code == 0 and "RESULT PASS" in out and "rows 5;" in out, out


def r12():
    m = load()
    if not hasattr(m, "hours_refusal"):
        raise AssertionError("no hours_refusal")
    t = lambda hh, mm: datetime(2027, 1, 4, hh, mm, tzinfo=IST)
    assert m.hours_refusal(t(11, 0), lambda d: True) is not None
    assert m.hours_refusal(t(8, 30), lambda d: True) is not None
    assert m.hours_refusal(t(15, 55), lambda d: True) is not None
    assert m.hours_refusal(t(16, 0), lambda d: True) is None
    assert m.hours_refusal(t(11, 0), lambda d: False) is None
    minute, prev = syn_day(10)
    mm = load()
    db = DB({"breadth_universe_members": [{"symbol": x, "exchange": "NSE"} for x in minute]})
    kite = Kite(minute, prev)
    lines = []
    code = mm.run(["--date", "2027-01-01"], db, kite, lambda d: ("2026-12-31", "rule-engine"),
                  sleep=lambda s: None, out=lines.append, now=t(11, 0), is_trading_day=lambda d: True)
    assert code == 2 and kite.calls == 0, (code, kite.calls, lines)


class CountingDB(DB):
    def __init__(self, rows):
        super().__init__(rows)
        self.reads = 0

    def table(self, t):
        self.reads += 1
        return Q(self, t)


def r13():
    m = load()
    minute, prev = syn_day(20)
    kite = Kite(minute, prev, refuse_login=True)
    db = CountingDB({"breadth_universe_members": [{"symbol": x, "exchange": "NSE"} for x in minute]})
    lines = []
    code = m.run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55"], db, kite,
                 lambda d: ("2026-12-31", "rule-engine"), sleep=lambda s: None, out=lines.append,
                 now=datetime(2027, 1, 4, 16, 30, tzinfo=IST), is_trading_day=lambda d: True)
    out = "\n".join(lines)
    assert code == 2 and kite.calls == 1 and db.reads == 0, (code, kite.calls, db.reads, out)
    assert "reply-text-XYZ" not in out and "access_token" not in out and "test-token" not in out, out
    assert sum("REFUSED" in ln for ln in lines) == 1, lines


def r14():
    m = load()
    minute, prev = syn_day(60)
    stored = stored_from(m, minute, prev, INSTANTS)
    kite = Kite(minute, prev, refuse_after=5)          # profile, instruments, then 3 candle calls, then refused
    code, out, db, kite, sleeps = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55",
                                            "--closes", "copy"], minute, prev, stored, kite=kite)
    assert code == 2 and kite.calls == 6, (code, kite.calls, out)


def r15():
    m = load()
    minute, prev = syn_day(450)
    stored = stored_from(m, minute, prev, INSTANTS)
    code, out, *_ = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55", "--closes", "copy"],
                             minute, prev, stored)
    prog = [ln for ln in out.splitlines() if "progress" in ln]
    assert len(prog) == 2 and "200/450" in prog[0] and "400/450" in prog[1], prog


FRACS = ["", ".1", ".12", ".123", ".1234", ".12345", ".123456"]


def with_frac(iso, frac):
    """'2027-01-01T04:00:05+00:00' -> '2027-01-01T04:00:05.1234+00:00': the form the database sends."""
    return iso[:19] + frac + iso[19:]


def r16():
    m = load()
    minute, prev = syn_day()
    instants = [T(9, 30 + 3 * k, 5) for k in range(len(FRACS))]
    stored = stored_from(m, minute, prev, instants)
    for r, f in zip(stored, FRACS):
        r["ts"] = with_frac(r["ts"], f)
    code, out, *_ = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55"], minute, prev, stored)
    assert code == 0 and "RESULT PASS" in out and "rows 7;" in out and "not computable 0" in out, out


def r17():
    m = load()
    minute, prev = syn_day(8)
    names = list(prev)
    copy_rows = [{"ticker": f"NSE:{s}", "last_price": prev[s], "ts": with_frac("2027-01-01T07:53:25+00:00", f)}
                 for s, f in zip(names, FRACS)]
    copy_rows.append({"ticker": f"NSE:{names[7]}", "last_price": prev[names[7]], "ts": "not-a-time"})
    code, out, *_ = full_run(["--date", "2027-01-01", "--p1"], minute, prev, [], copy_rows)
    assert "copy tickers loaded 2027-01-01 = 7" in out and "copy rows with an unreadable time 1" in out \
        and "P1 PASS" in out and code == 0, out


def r18():
    m = load()
    minute, prev = syn_day()
    stored = stored_from(m, minute, prev, INSTANTS)
    ts = stored[2]["ts"]                                 # '2027-01-01T04:10:06+00:00'
    stored[2]["ts"] = ts[:15] + "x" + ts[16:]            # '...T04:1x:06...': no parser reads it, and it still sorts
    #                                                      inside the window, so the read returns it
    code, out, *_ = full_run(["--date", "2027-01-01", "--from", "09:20", "--to", "09:55"], minute, prev, stored)
    assert code == 1 and "stored rows with an unreadable time 1" in out and "No verdict" in out \
        and "RESULT" not in out, out


for n, f in [("R1", r1), ("R2", r2), ("R3", r3), ("R4", r4), ("R5", r5), ("R6", r6), ("R7", r7), ("R8", r8),
             ("R9", r9), ("R10", r10), ("R11", r11), ("R12", r12),
             ("R13", r13), ("R14", r14), ("R15", r15), ("R16", r16), ("R17", r17), ("R18", r18)]:
    cell(n, f)

bad = [r for r in results if not r[1]]
for n, ok, why in results:
    print(f"  {'PASS' if ok else 'FAIL'}  {n}  {why[:170]}")
if bad:
    print(f"FX-69 BREADTH REBUILD FAIL ({len(bad)})")
    sys.exit(1)
print(f"FX-69 BREADTH REBUILD PASS ({len(results)}/{len(results)})")
