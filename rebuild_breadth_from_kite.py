#!/usr/bin/env python3
"""FX-69 (FIX1; engine rulings 1 Jan 2027 13:27 IST and 2 Jan 2027 05:13 IST): rebuild a day's market breadth from
Kite one-minute candles with the live rule -- PHASE 1, READ-ONLY. There is no --apply: this program writes nothing
to any table. It computes, compares with the rows stored that day, and prints counts and differences only.

Why: on Fri 1 Jan 2027 the Kite login came at 11:24 IST, refresh_equity_intraday_last.py had failed at 09:05, and
breadth from 11:25 to 13:30 was measured against the closes loaded on 31 Dec (contamination row
BREADTH-PREVCLOSE-STALE-2027-01-01). Before any row is replaced, the rebuild must be proved against rows that were
captured properly (design FX69_FX70_design_2027-01-02.md, section 3; engine ruling 2 Jan 05:13 IST):
  PART 1  --date 2027-01-01 --from 13:35 --to 15:25 --closes copy
          The previous closes come from equity_intraday_last_copy_20270102, only tickers whose ts falls on the day
          (1,316). The live rows used the same closes, so this tests the candle rule alone.
  PART 2  --date 2026-12-30 --from 09:20 --to 15:25 --closes kite-daily
          The previous closes are Kite's daily closes of the trading day before (29 Dec). This tests the whole road.
  P1      --p1 --date 2027-01-01 : Kite's daily close of the day before --date against the copy, on the copy's
          tickers loaded on --date. Mismatches are listed by ticker, never with a price. The line is 0.

THE LIVE RULE copied (ingest_breadth_from_ticks.py, main 282dd0d):
  last price   the newest price in the 10 minutes before the instant. Here: the close of the newest one-minute
               candle that STARTS at or after t - 10 min and ENDS at or before t (start + 1 min <= t). A candle that
               ends after t is never read (CLAUDE.md rule 0a; test R2 asserts it). The live rule also saw ticks inside
               the current minute, so the rebuild can be up to one minute behind; the proof measures what that costs.
  class        chg = (last - prev) / prev * 100; advance if chg > 0.05, decline if chg < -0.05, else unchanged;
               up 4 % if chg >= 4.0, down 4 % if chg <= -4.0
  score        round((adv - dec) / (adv + dec + unch) * 100, 1); regime BULLISH >= 20, BEARISH <= -20, else NEUTRAL
  coverage     matched / (stocks with a candle in the window) * 100
  universe     breadth_universe_members, active, NSE (as refresh_equity_intraday_last.py reads it)

PASS LINES, fixed before any comparison (design 3, accepted 2 Jan 05:13 IST):
  P2 |score diff| <= 2.0 on >= 95 % of rows and <= 5.0 on every row (a row the rebuild cannot compute fails)
  P3 regime equal on every row whose stored score is more than 2.0 from +-20
  P4 |up 4 % diff| <= 3 and |down 4 % diff| <= 3 on every row
  P5 |coverage diff| <= 2.0 points on every row
  CONTROL  --control-bump 0.5 raises every previous close by 0.5 %; it MUST fail P2, or the proof is void.

OUTPUT: counts, differences, verdicts, tickers. Never a price, a close, an index level or a rupee figure. The proof
runs on reserved index-days (Q1-R): the engine enters each run in the access record first.

Kite: first one profile() call, which checks the login (engine review 2 Jan 2027 07:10 IST): refused -> one line
naming the refusal's type only (never the token or Kite's reply text) and exit 2, before any other read. A token
refusal later in the run stops it at once, with no retry, also exit 2. A progress line every PROGRESS_EVERY stocks
(counts only). Then one instruments("NSE") call, then one historical_data call per member (and, with kite-daily or --p1, one more
per member for the daily close), paced at PACE_S between calls. Run after 15:55 IST or at a weekend, with a valid
token, under `ulimit -v 700000`. Kite gives candle times in IST; an aware datetime is converted to IST, a naive one is
read as the IST clock.
"""
from __future__ import annotations

import argparse
import bisect
import os
import sys
import time as _time
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
REPO = Path(__file__).resolve().parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from core.ts_parse import parse_pg_ts  # noqa: E402 -- every stored time; 3.10 refuses 1, 2, 4 and 5-digit fractions

WINDOW_MIN = 10
ADV_PCT, BIG_PCT, REGIME_AT = 0.05, 4.0, 20
P2_ROW, P2_SHARE, P2_MAX, P3_BAND, P4_MAX, P5_MAX = 2.0, 0.95, 5.0, 2.0, 3, 2.0
PACE_S = 0.35            # Kite historical data: about 3 requests a second
PAGE = 1000
COPY_TABLE = "equity_intraday_last_copy_20270102"
PROGRESS_EVERY = 200
TOKEN_REFUSALS = {"TokenException"}   # kiteconnect.exceptions: the session or token is not accepted


class TokenRefused(RuntimeError):
    """Kite refused the token. Carries only the exception's type name, never its text."""

Candles = Dict[str, Tuple[List[int], List[float]]]   # sym -> (minute starts since IST midnight, closes), sorted


# ---------------------------------------------------------------------------------------------- the rule
def minute_of(dt: datetime, day: date) -> int:
    """Minutes since 00:00 IST of `day` for a candle start (aware -> IST; naive = IST clock)."""
    d = dt.astimezone(IST) if dt.tzinfo else dt.replace(tzinfo=IST)
    return int((d - datetime.combine(day, time(0, 0), IST)).total_seconds() // 60)


def last_price_at(starts: List[int], closes: List[float], t_min: float) -> Optional[Tuple[int, float]]:
    """Newest candle with start >= t - WINDOW_MIN and start + 1 <= t (t in fractional minutes since IST midnight).
    Returns (start, close) or None. Never a candle that ends after t (rule 0a)."""
    i = bisect.bisect_right(starts, t_min - 1) - 1     # last start with start + 1 <= t
    if i < 0 or starts[i] < t_min - WINDOW_MIN:
        return None
    return starts[i], closes[i]


def classify(chg: float) -> Tuple[str, bool, bool]:
    cls = "adv" if chg > ADV_PCT else "dec" if chg < -ADV_PCT else "unch"
    return cls, chg >= BIG_PCT, chg <= -BIG_PCT


def regime(score: float) -> str:
    return "BULLISH" if score >= REGIME_AT else "BEARISH" if score <= -REGIME_AT else "NEUTRAL"


def breadth_at(candles: Candles, prev: Dict[str, float], t_min: float,
               seen: Optional[Callable[[str, int, float], None]] = None) -> Optional[dict]:
    """The live rule at instant t_min. `seen(sym, start, t)` is told every candle used (the rule-0a spy)."""
    adv = dec = unch = up4 = dn4 = matched = with_candle = 0
    for sym, (starts, closes) in candles.items():
        got = last_price_at(starts, closes, t_min)
        if got is None:
            continue
        with_candle += 1
        start, last = got
        if seen is not None:
            seen(sym, start, t_min)
        p = prev.get(sym)
        if p is None or p <= 0:
            continue
        matched += 1
        cls, up, dn = classify((last - p) / p * 100)
        adv += cls == "adv"
        dec += cls == "dec"
        unch += cls == "unch"
        up4 += up
        dn4 += dn
    total = adv + dec + unch
    if with_candle == 0 or total == 0:
        return None
    score = round((adv - dec) / total * 100, 1)
    return {"advances": adv, "declines": dec, "unchanged": unch, "up_4pct": up4, "down_4pct": dn4,
            "breadth_score": score, "regime": regime(score), "coverage_pct": matched / with_candle * 100,
            "with_candle": with_candle, "matched": matched}


# ---------------------------------------------------------------------------------------------- the proof
def judge(pairs: List[Tuple[dict, Optional[dict]]]) -> dict:
    """pairs: (stored row, rebuilt or None). Returns counts and verdicts for P2-P5. No price in or out."""
    n = len(pairs)
    d_score, p3_bad, p4_bad, p5_bad, missing = [], 0, 0, 0, 0
    for st, rb in pairs:
        if rb is None:
            missing += 1
            continue
        ds = abs(rb["breadth_score"] - float(st["breadth_score"]))
        d_score.append(ds)
        s_score = float(st["breadth_score"])
        if abs(abs(s_score) - REGIME_AT) > P3_BAND and regime(s_score) != rb["regime"]:
            p3_bad += 1
        if abs(rb["up_4pct"] - int(st["up_4pct"])) > P4_MAX or abs(rb["down_4pct"] - int(st["down_4pct"])) > P4_MAX:
            p4_bad += 1
        if st.get("coverage_pct") is not None and abs(rb["coverage_pct"] - float(st["coverage_pct"])) > P5_MAX:
            p5_bad += 1
    within = sum(1 for x in d_score if x <= P2_ROW)
    p2 = n > 0 and missing == 0 and within >= P2_SHARE * n and all(x <= P2_MAX for x in d_score)
    return {"rows": n, "not_computable": missing, "score_within_2": within,
            "score_max_diff": round(max(d_score), 1) if d_score else None,
            "P2": p2, "P3": n > 0 and missing == 0 and p3_bad == 0, "P3_bad": p3_bad,
            "P4": n > 0 and missing == 0 and p4_bad == 0, "P4_bad": p4_bad,
            "P5": n > 0 and missing == 0 and p5_bad == 0, "P5_bad": p5_bad}


def p1_mismatches(kite_close: Dict[str, float], copy_close: Dict[str, float]) -> Tuple[int, List[str]]:
    """Tickers (from the copy) whose Kite daily close differs from the copy by a paisa or more. No price returned."""
    bad = [s for s in sorted(copy_close) if s not in kite_close or round(kite_close[s], 2) != round(copy_close[s], 2)]
    return len(copy_close), bad


# ---------------------------------------------------------------------------------------------- reads
def paged(sb, table: str, columns: str, filters=(), order: Optional[str] = None) -> List[dict]:
    """All rows, 1,000 a page (rule 15). filters: (column, op, value) triples, op an eq/gte/lte method name."""
    out, off = [], 0
    while True:
        q = sb.table(table).select(columns)
        for col, op, val in filters:
            q = getattr(q, op)(col, val)
        if order:
            q = q.order(order)
        rows = q.range(off, off + PAGE - 1).execute().data or []
        out.extend(rows)
        if len(rows) < PAGE:
            return out
        off += PAGE


def universe(sb) -> List[str]:
    rows = paged(sb, "breadth_universe_members", "symbol,exchange", [("is_active", "eq", True), ("active", "eq", True)],
                 order="symbol")
    return sorted({r["symbol"] for r in rows if r.get("exchange") == "NSE" and r.get("symbol")})


def copy_closes(sb, day: date) -> Tuple[Dict[str, float], int]:
    """Closes from the copy whose ts falls on `day` (IST), and the count of rows whose time could not be read.
    The closes are kept in memory only, never printed; the count is printed by the caller, never dropped."""
    out, unreadable = {}, 0
    for r in paged(sb, COPY_TABLE, "ticker,last_price,ts", order="ticker"):
        dt = parse_pg_ts(r.get("ts"))
        if dt is None:
            unreadable += 1
            continue
        if dt.astimezone(IST).date() == day and r.get("last_price"):
            out[str(r["ticker"]).replace("NSE:", "").replace("BSE:", "")] = float(r["last_price"])
    return out, unreadable


def stored_rows(sb, day: date, t_from: time, t_to: time) -> List[dict]:
    lo = datetime.combine(day, t_from, IST).astimezone(timezone.utc).isoformat()
    hi = datetime.combine(day, t_to, IST).astimezone(timezone.utc).isoformat()
    return paged(sb, "breadth_intraday_history", "ts,advances,declines,up_4pct,down_4pct,breadth_score,coverage_pct",
                 [("ts", "gte", lo), ("ts", "lte", hi)], order="ts")


class KiteReader:
    def __init__(self, kite, sleep=_time.sleep, out=print):
        self.kite, self.sleep, self.out, self.calls = kite, sleep, out, 0
        self._tokens = None

    def _call(self, fn, *a, retry=True, **k):
        for attempt in range(4 if retry else 1):
            if self.calls:
                self.sleep(PACE_S if attempt == 0 else 2 ** attempt)
            self.calls += 1
            try:
                return fn(*a, **k)
            except Exception as e:  # noqa: BLE001 -- a token refusal stops the run; anything else is retried
                if type(e).__name__ in TOKEN_REFUSALS:
                    raise TokenRefused(type(e).__name__) from None
                last = e
        raise last

    def check_login(self) -> None:
        """One authenticated call before any other read. Raises TokenRefused on any refusal."""
        try:
            self._call(self.kite.profile, retry=False)
        except TokenRefused:
            raise
        except Exception as e:  # noqa: BLE001 -- any failure of the login check stops the run
            raise TokenRefused(type(e).__name__) from None

    def _progress(self, what: str, i: int, n: int, failed: int) -> None:
        if i % PROGRESS_EVERY == 0:
            self.out(f"progress {what}: {i}/{n} stocks read, {failed} not read")

    def tokens(self) -> Dict[str, int]:
        if self._tokens is None:
            inst = self._call(self.kite.instruments, "NSE")
            self._tokens = {i["tradingsymbol"]: i["instrument_token"] for i in inst
                            if i.get("segment") == "NSE" and i.get("instrument_type") == "EQ"}
        return self._tokens

    def minute_candles(self, syms: List[str], day: date, t_from: time, t_to: time) -> Tuple[Candles, List[str]]:
        tok, out, failed = self.tokens(), {}, []
        start = datetime.combine(day, t_from) - timedelta(minutes=WINDOW_MIN)
        end = datetime.combine(day, t_to)
        for i, s in enumerate(syms, 1):
            self._progress("minute candles", i, len(syms), len(failed))
            if s not in tok:
                failed.append(s)
                continue
            try:
                bars = self._call(self.kite.historical_data, tok[s], start, end, "minute")
            except TokenRefused:
                raise
            except Exception:  # noqa: BLE001
                failed.append(s)
                continue
            pts = sorted((minute_of(b["date"], day), float(b["close"])) for b in bars if b.get("close") is not None)
            if pts:
                out[s] = ([p[0] for p in pts], [p[1] for p in pts])
        return out, failed

    def daily_closes(self, syms: List[str], day: date) -> Tuple[Dict[str, float], List[str]]:
        tok, out, failed = self.tokens(), {}, []
        for i, s in enumerate(syms, 1):
            self._progress("daily closes", i, len(syms), len(failed))
            if s not in tok:
                failed.append(s)
                continue
            try:
                bars = self._call(self.kite.historical_data, tok[s], datetime.combine(day, time(0, 0)),
                                  datetime.combine(day, time(23, 59)), "day")
            except TokenRefused:
                raise
            except Exception:  # noqa: BLE001
                failed.append(s)
                continue
            for b in bars:
                d = b["date"].astimezone(IST).date() if b["date"].tzinfo else b["date"].date()
                if d == day and b.get("close") is not None:
                    out[s] = float(b["close"])
        return out, failed


# ---------------------------------------------------------------------------------------------- main
def parse(argv):
    ap = argparse.ArgumentParser(description="FX-69 breadth rebuild from Kite one-minute candles. READ-ONLY.")
    ap.add_argument("--date", required=True)
    ap.add_argument("--from", dest="t_from", default="09:20")
    ap.add_argument("--to", dest="t_to", default="15:25")
    ap.add_argument("--closes", choices=["copy", "kite-daily"], default="kite-daily")
    ap.add_argument("--control-bump", type=float, default=None,
                    help="raise every previous close by this many percent (the control; must fail P2)")
    ap.add_argument("--p1", action="store_true", help="P1 only: Kite daily close of the day before vs the copy")
    return ap.parse_args(argv)


HOURS_FROM, HOURS_TO = time(8, 30), time(15, 55)


def hours_refusal(now: datetime, is_trading_day) -> Optional[str]:
    """Box rule and engine B6: nothing that reads the database heavily, and no Kite pull, 08:30-15:55 IST on a
    trading day. Returns the reason to refuse, or None."""
    n = now.astimezone(IST)
    t = n.time().replace(second=0, microsecond=0)
    if HOURS_FROM <= t <= HOURS_TO and is_trading_day(n.date().isoformat()):
        return f"{t.strftime('%H:%M')} IST on a trading day ({n.date()}): not between 08:30 and 15:55"
    return None


def hm(s: str) -> time:
    h, m = s.split(":")
    return time(int(h), int(m))


def run(argv, sb, kite, prev_trading_day, sleep=_time.sleep, out=print, now=None, is_trading_day=None) -> int:
    a = parse(argv)
    if is_trading_day is None:
        from core.trading_calendar_gate import is_trading_day
    why = hours_refusal(now or datetime.now(timezone.utc), is_trading_day)
    if why:
        out(f"FX-69 REFUSED: {why}. Nothing read.")
        return 2
    day = date.fromisoformat(a.date)
    kr = KiteReader(kite, sleep=sleep, out=out)
    try:
        kr.check_login()
        return _run_checked(a, day, sb, kr, prev_trading_day, out)
    except TokenRefused as e:
        out(f"FX-69 REFUSED: Kite did not accept the token ({e}); log in to Kite and run again. Nothing more read.")
        return 2


def _run_checked(a, day, sb, kr, prev_trading_day, out) -> int:
    out(f"FX-69 rebuild (READ-ONLY) date={day} range={a.t_from}-{a.t_to} IST closes={a.closes}"
        + (f" control_bump={a.control_bump}%" if a.control_bump is not None else ""))
    if a.p1:
        cp, unreadable = copy_closes(sb, day)
        prev_day, prov = prev_trading_day(day.isoformat())
        kc, failed = kr.daily_closes(sorted(cp), date.fromisoformat(prev_day))
        n, bad = p1_mismatches(kc, cp)
        out(f"P1 previous day {prev_day} ({prov}): copy tickers loaded {day} = {n}; copy rows with an unreadable "
            f"time {unreadable}; Kite daily closes read {len(kc)}; not read {len(failed)}; mismatches {len(bad)}")
        if bad:
            out("P1 mismatch tickers: " + " ".join(bad))
        out(f"P1 {'PASS' if n > 0 and not bad else 'FAIL'}")
        return 0 if n > 0 and not bad else 1
    syms = universe(sb)
    t_from, t_to = hm(a.t_from), hm(a.t_to)
    if a.closes == "copy":
        prev, unreadable = copy_closes(sb, day)
        src = f"copy {COPY_TABLE}, tickers loaded {day}; copy rows with an unreadable time {unreadable}"
    else:
        prev_day, prov = prev_trading_day(day.isoformat())
        prev, pfail = kr.daily_closes(syms, date.fromisoformat(prev_day))
        src = f"Kite daily closes of {prev_day} ({prov}); not read {len(pfail)}"
    if a.control_bump is not None:
        prev = {k: v * (1 + a.control_bump / 100.0) for k, v in prev.items()}
    candles, cfail = kr.minute_candles(syms, day, t_from, t_to)
    stored = stored_rows(sb, day, t_from, t_to)
    out(f"universe {len(syms)}; previous closes {len(prev)} ({src}); minute candles for {len(candles)} "
        f"(not read {len(cfail)}); stored rows {len(stored)}; Kite calls {kr.calls}")
    pairs, unreadable_rows = [], 0
    for st in stored:
        dt = parse_pg_ts(st.get("ts"))
        if dt is None:
            unreadable_rows += 1
            continue
        ts = dt.astimezone(IST)
        t_min = (ts - datetime.combine(day, time(0, 0), IST)).total_seconds() / 60.0
        pairs.append((st, breadth_at(candles, prev, t_min)))
    out(f"stored rows with an unreadable time {unreadable_rows}")
    if unreadable_rows:
        out("FX-69 STOPPED: a stored row's time could not be read, so the rows judged would not be the rows stored. "
            "No verdict.")
        return 1
    v = judge(pairs)
    out(f"rows {v['rows']}; not computable {v['not_computable']}; score within 2.0: {v['score_within_2']}; "
        f"largest score diff {v['score_max_diff']}")
    out(f"P2 {'PASS' if v['P2'] else 'FAIL'} | P3 {'PASS' if v['P3'] else 'FAIL'} (rows off {v['P3_bad']}) | "
        f"P4 {'PASS' if v['P4'] else 'FAIL'} (rows off {v['P4_bad']}) | "
        f"P5 {'PASS' if v['P5'] else 'FAIL'} (rows off {v['P5_bad']})")
    ok = v["P2"] and v["P3"] and v["P4"] and v["P5"]
    if a.control_bump is not None:
        out(f"CONTROL {'VALID (P2 failed as it must)' if not v['P2'] else 'VOID: P2 passed with bumped closes'}")
        return 0 if not v["P2"] else 1
    out(f"RESULT {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv=None) -> int:
    from dotenv import load_dotenv
    load_dotenv(REPO / ".env")
    from kiteconnect import KiteConnect
    from supabase import create_client
    from core.trading_calendar_gate import previous_trading_day
    kite = KiteConnect(api_key=os.environ["ZERODHA_API_KEY"])
    kite.set_access_token(os.environ["ZERODHA_ACCESS_TOKEN"])
    sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])
    return run(sys.argv[1:] if argv is None else argv, sb, kite, previous_trading_day)


if __name__ == "__main__":
    sys.exit(main())
