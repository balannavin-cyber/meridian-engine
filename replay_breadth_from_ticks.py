#!/usr/bin/env python3
"""FX-69 method A (engine 2 Jan 2027 10:16 IST): rebuild a day's market breadth by replaying our own ticks. READ-ONLY.

scripts/freeze_market_ticks.sh saves market_ticks every five minutes to <ticks dir>/<IST day>/ticks_HHMM_HHMM.csv.gz
(psql CSV of `SELECT * FROM market_ticks`, each file one ts window [start, end), kept about 10 days). This program
reads those files and applies the live rule of ingest_breadth_from_ticks.py at the time of each stored
breadth_intraday_history row:
  - the price of a stock is its newest non-empty last_price among EQ ticks with ts in [t - 10 min, t], keyed
    COALESCE(NULLIF(tradingsymbol, ''), symbol), as public.v_market_ticks_eq_latest does at the writer's run;
  - the previous close is matched on the ticker with 'NSE:' / 'BSE:' removed;
  - advance > +0.05 %, decline < -0.05 %, up 4 % >= 4.0, down 4 % <= -4.0; score round((A - D) / total * 100, 1);
    regime +-20; coverage = matched / stocks with a tick in the window.
The live view's window ends at the database's now() when the query ran, a few seconds after the row's ts; the replay
ends at the row's ts unless --lag-s is given. The difference is stated, not hidden.

Modes:
  proof (default) judge the replay against the stored rows of --date with the pass lines of rebuild_breadth_from_kite
                  (P2-P5, unchanged); --control-bump 0.5 raises every previous close and must fail P2.
  diag            method B's diagnosis (judges nothing): at each stored row's time, which stocks the ticks count that
                  the minute-candle rule does not, and the other way round; of the ticks-only stocks, how many had no
                  change of volume in the ten minutes (ticks without a trade). Needs a Kite login.
Output is counts, verdicts, times and gaps: never a price. EQ rows only are read from the files. There is no --apply.
Refused on a trading day between 08:30 and 15:55 IST. Run under `ulimit -v 700000`.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import os
import re
import sys
import time as _time
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Callable, Dict, Iterator, List, Optional, Tuple

REPO = Path(__file__).resolve().parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))
from core.ts_parse import parse_pg_ts  # noqa: E402
import rebuild_breadth_from_kite as RB  # noqa: E402 -- one rule, one set of pass lines

IST = RB.IST
WINDOW_S = RB.WINDOW_MIN * 60
FILE_RE = re.compile(r"^ticks_(\d{4})_(\d{4})\.csv\.gz$")
Tick = Tuple[float, str, float, Optional[float]]       # (epoch seconds, sym, last_price, volume)


# ---------------------------------------------------------------------------------------------- the files
def day_files(ticks_dir: Path, day: date) -> List[Tuple[str, str, Path]]:
    """(start HHMM, end HHMM, path) of the day's files, in time order."""
    d = Path(ticks_dir) / day.isoformat()
    out = []
    for p in sorted(d.glob("ticks_*.csv.gz")) if d.is_dir() else []:
        m = FILE_RE.match(p.name)
        if m:
            out.append((m.group(1), m.group(2), p))
    return sorted(out)


def file_gaps(files: List[Tuple[str, str, Path]]) -> List[str]:
    """'HHMM-HHMM' for every hole between one file's end and the next file's start."""
    return [f"{a[1]}-{b[0]}" for a, b in zip(files, files[1:]) if a[1] != b[0]]


def freeze_log_gaps(log_path: Optional[Path], day: date) -> Optional[List[str]]:
    """Windows the freeze log marks gap=1 on `day` (IST). None when the log cannot be read."""
    if not log_path or not Path(log_path).is_file():
        return None
    out = []
    for line in Path(log_path).read_text(encoding="utf-8", errors="replace").splitlines():
        if "gap=1" not in line:
            continue
        m = re.search(r"window=(\S+)\.\.(\S+)", line)
        if not m:
            continue
        a, b = parse_pg_ts(m.group(1)), parse_pg_ts(m.group(2))
        if a and b and b.astimezone(IST).date() == day:
            out.append(f"{a.astimezone(IST):%H:%M}-{b.astimezone(IST):%H:%M}")
    return out


def _hm_to_min(s: str) -> int:
    return int(s[:2]) * 60 + int(s[2:])


def read_ticks(files: List[Tuple[str, str, Path]], t_lo: float, t_hi: float, day: date) -> Iterator[Tick]:
    """EQ ticks with t_lo <= ts <= t_hi, in ts order. Files are cut by ts window, so sorting within each file
    gives the global order. Files wholly outside [t_lo, t_hi] are not opened."""
    midnight = datetime.combine(day, time(0, 0), IST).timestamp()
    for a, b, p in files:
        f_lo, f_hi = midnight + _hm_to_min(a) * 60, midnight + _hm_to_min(b) * 60
        if f_hi < t_lo or f_lo > t_hi:
            continue
        rows: List[Tick] = []
        with gzip.open(p, "rt", encoding="utf-8", newline="") as fh:
            for r in csv.DictReader(fh):
                if r.get("instrument_type") != "EQ":
                    continue
                lp = r.get("last_price")
                sym = (r.get("tradingsymbol") or "").strip() or (r.get("symbol") or "").strip()
                if not lp or not sym:
                    continue
                dt = parse_pg_ts(r.get("ts"))
                if dt is None:
                    continue
                e = dt.timestamp()
                if e < t_lo or e > t_hi:
                    continue
                v = r.get("volume")
                rows.append((e, sym, float(lp), float(v) if v not in (None, "") else None))
        rows.sort(key=lambda x: x[0])
        yield from rows


# ---------------------------------------------------------------------------------------------- the rule
def breadth_from_prices(prices: Dict[str, float], prev: Dict[str, float]) -> Optional[dict]:
    """The live rule on one instant's prices (sym -> newest last_price in the window)."""
    adv = dec = unch = up4 = dn4 = matched = 0
    for sym, last in prices.items():
        p = prev.get(sym)
        if p is None or p <= 0:
            continue
        matched += 1
        cls, up, dn = RB.classify((last - p) / p * 100)
        adv += cls == "adv"
        dec += cls == "dec"
        unch += cls == "unch"
        up4 += up
        dn4 += dn
    total = adv + dec + unch
    if not prices or total == 0:
        return None
    score = round((adv - dec) / total * 100, 1)
    return {"advances": adv, "declines": dec, "unchanged": unch, "up_4pct": up4, "down_4pct": dn4,
            "breadth_score": score, "regime": RB.regime(score), "coverage_pct": matched / len(prices) * 100,
            "with_tick": len(prices), "matched": matched}


class Replay:
    """Streams ticks in ts order; at each instant t (epoch seconds, ascending) gives the window's prices."""

    def __init__(self, ticks: Iterator[Tick], lag_s: float = 0.0):
        self.it, self.lag = iter(ticks), lag_s
        self.latest: Dict[str, Tuple[float, float]] = {}      # sym -> (ts, price)
        self.last_trade: Dict[str, float] = {}               # sym -> ts of the latest tick whose volume changed
        self._vol: Dict[str, Optional[float]] = {}
        self._next: Optional[Tick] = None
        self.read = 0

    def advance_to(self, t: float) -> None:
        """Consume every tick with ts <= t + lag. A tick is never read past that bound (rule 0a)."""
        bound = t + self.lag
        while True:
            if self._next is None:
                self._next = next(self.it, None)
                if self._next is None:
                    return
            e, sym, lp, vol = self._next
            if e > bound:
                return
            self.read += 1
            cur = self.latest.get(sym)
            if cur is None or e >= cur[0]:
                self.latest[sym] = (e, lp)
            if vol is not None and self._vol.get(sym) is not None and vol != self._vol[sym]:
                self.last_trade[sym] = e
            if vol is not None:
                self._vol[sym] = vol
            self._next = None

    def prices(self, t: float) -> Dict[str, float]:
        lo = t - WINDOW_S
        return {s: p for s, (e, p) in self.latest.items() if lo <= e <= t + self.lag}


# ---------------------------------------------------------------------------------------------- runs
def instants_of(stored: List[dict]) -> List[Tuple[float, dict]]:
    out = []
    for st in stored:
        dt = parse_pg_ts(st.get("ts"))
        if dt is None:
            raise ValueError("a stored row's time could not be read")
        out.append((dt.timestamp(), st))
    return sorted(out, key=lambda x: x[0])


def proof(files, stored, prev, day, lag_s, out) -> dict:
    inst = instants_of(stored)
    if not inst:
        return RB.judge([])
    rp = Replay(read_ticks(files, inst[0][0] - WINDOW_S, inst[-1][0] + lag_s, day), lag_s)
    pairs = []
    for t, st in inst:
        rp.advance_to(t)
        pairs.append((st, breadth_from_prices(rp.prices(t), prev)))
    out(f"ticks read {rp.read}; stocks seen {len(rp.latest)}")
    return RB.judge(pairs)


def diag(files, stored, prev, candles, day, lag_s) -> dict:
    """Counts only. For each instant: ticks-only, candles-only and both (stocks matched to a previous close)."""
    inst = instants_of(stored)
    rp = Replay(read_ticks(files, inst[0][0] - 24 * 3600 if inst else 0, inst[-1][0] + lag_s if inst else 0, day),
                lag_s)
    midnight = datetime.combine(day, time(0, 0), IST).timestamp()
    t_only, c_only, both, t_only_no_trade, c_only_no_tick_today, c_only_old_tick = [], [], [], [], [], []
    ever_t_only, ever_c_only = set(), set()
    for t, _st in inst:
        rp.advance_to(t)
        tk = {s for s in rp.prices(t) if prev.get(s, 0) > 0}
        t_min = (t - midnight) / 60.0
        cd = {s for s, (st_, cl) in candles.items() if prev.get(s, 0) > 0 and RB.last_price_at(st_, cl, t_min)}
        a, b = tk - cd, cd - tk
        t_only.append(len(a))
        c_only.append(len(b))
        both.append(len(tk & cd))
        t_only_no_trade.append(sum(1 for s in a if rp.last_trade.get(s, -1) < t - WINDOW_S))
        c_only_no_tick_today.append(sum(1 for s in b if s not in rp.latest))
        c_only_old_tick.append(sum(1 for s in b if s in rp.latest))
        ever_t_only |= a
        ever_c_only |= b

    def mm(x):
        return f"median {sorted(x)[len(x) // 2]} max {max(x)}" if x else "none"
    return {"instants": len(inst), "ticks_only": mm(t_only), "candles_only": mm(c_only), "both": mm(both),
            "ticks_only_without_a_trade_in_10_min": mm(t_only_no_trade),
            "candles_only_no_tick_at_all_today": mm(c_only_no_tick_today),
            "candles_only_tick_older_than_10_min": mm(c_only_old_tick),
            "distinct_ticks_only": len(ever_t_only), "distinct_candles_only": len(ever_c_only)}


def parse(argv):
    ap = argparse.ArgumentParser(description="FX-69 method A: breadth replayed from frozen ticks. Read-only.")
    ap.add_argument("--date", required=True)
    ap.add_argument("--from", dest="t_from", default="09:20")
    ap.add_argument("--to", dest="t_to", default="15:25")
    ap.add_argument("--ticks-dir", required=True)
    ap.add_argument("--freeze-log", default=str(REPO / "logs" / "freeze_market_ticks.log"))
    ap.add_argument("--closes", choices=["copy", "kite-daily"], default="copy")
    ap.add_argument("--control-bump", type=float, default=None)
    ap.add_argument("--lag-s", type=float, default=0.0)
    ap.add_argument("--mode", choices=["proof", "diag"], default="proof")
    return ap.parse_args(argv)


def copy_tickers(sb) -> List[str]:
    rows = RB.paged(sb, RB.COPY_TABLE, "ticker", order="ticker")
    return sorted({str(r["ticker"]).replace("NSE:", "").replace("BSE:", "") for r in rows if r.get("ticker")})


def run(argv, sb, kite, prev_trading_day, sleep=_time.sleep, out=print, now=None, is_trading_day=None) -> int:
    a = parse(argv)
    if is_trading_day is None:
        from core.trading_calendar_gate import is_trading_day
    why = RB.hours_refusal(now or datetime.now(timezone.utc), is_trading_day)
    if why:
        out(f"FX-69 REFUSED: {why}. Nothing read.")
        return 2
    day = date.fromisoformat(a.date)
    files = day_files(Path(a.ticks_dir), day)
    out(f"FX-69 method A (READ-ONLY) mode={a.mode} date={day} range={a.t_from}-{a.t_to} IST closes={a.closes} "
        f"lag_s={a.lag_s}" + (f" control_bump={a.control_bump}%" if a.control_bump is not None else ""))
    fl = freeze_log_gaps(Path(a.freeze_log) if a.freeze_log else None, day)
    out(f"files {len(files)}" + (f" {files[0][0]}-{files[-1][1]} IST" if files else "")
        + f"; holes between files {len(file_gaps(files))} {' '.join(file_gaps(files))}".rstrip()
        + ("; freeze log not read" if fl is None else f"; freeze log gap=1 windows {len(fl)} {' '.join(fl)}".rstrip()))
    if not files:
        out("FX-69 STOPPED: no tick files for the day. No verdict.")
        return 1
    need_kite = a.closes == "kite-daily" or a.mode == "diag"
    kr = RB.KiteReader(kite, sleep=sleep, out=out) if need_kite else None
    try:
        if kr:
            kr.check_login()
        if a.closes == "copy":
            prev, unreadable = RB.copy_closes(sb, day)
            out(f"previous closes from the copy, loaded {day}: {len(prev)}; copy rows with an unreadable time "
                f"{unreadable}")
        else:
            prev_day, prov = prev_trading_day(day.isoformat())
            prev, failed = kr.daily_closes(copy_tickers(sb), date.fromisoformat(prev_day))
            out(f"previous closes: Kite daily closes of {prev_day} ({prov}): {len(prev)}; not read {len(failed)}")
        if a.control_bump is not None:
            prev = {k: v * (1 + a.control_bump / 100.0) for k, v in prev.items()}
        t_from, t_to = RB.hm(a.t_from), RB.hm(a.t_to)
        stored = RB.stored_rows(sb, day, t_from, t_to)
        out(f"stored rows {len(stored)}")
        if a.mode == "diag":
            syms = sorted(prev)
            candles, cfail = kr.minute_candles(syms, day, t_from, t_to)
            out(f"minute candles for {len(candles)} (not read {len(cfail)})")
            for k, v in diag(files, stored, prev, candles, day, a.lag_s).items():
                out(f"diag {k}: {v}")
            out("DIAG DONE (judges nothing)")
            return 0
        v = proof(files, stored, prev, day, a.lag_s, out)
    except RB.TokenRefused as e:
        out(f"FX-69 REFUSED: Kite did not accept the token ({e}); log in to Kite and run again. Nothing more read.")
        return 2
    except ValueError as e:
        out(f"FX-69 STOPPED: {e}. No verdict.")
        return 1
    out(f"rows {v['rows']}; not computable {v['not_computable']}; score within 2.0: {v['score_within_2']}; "
        f"largest score diff {v['score_max_diff']}")
    out(f"P2 {'PASS' if v['P2'] else 'FAIL'} | P3 {'PASS' if v['P3'] else 'FAIL'} (rows off {v['P3_bad']}) | "
        f"P4 {'PASS' if v['P4'] else 'FAIL'} (rows off {v['P4_bad']}) | "
        f"P5 {'PASS' if v['P5'] else 'FAIL'} (rows off {v['P5_bad']})")
    ok = v["P2"] and v["P3"] and v["P4"] and v["P5"]
    if a.control_bump is not None:
        out("CONTROL VALID (P2 failed as it must)" if not v["P2"] else "CONTROL VOID (P2 passed: the proof cannot fail)")
        return 0 if not v["P2"] else 1
    out(f"RESULT {'PASS' if ok else 'FAIL'}")
    return 0 if ok else 1


def main(argv=None) -> int:
    from dotenv import load_dotenv
    load_dotenv(REPO / ".env")
    from supabase import create_client
    from core.trading_calendar_gate import previous_trading_day
    sb = create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_SERVICE_ROLE_KEY"])
    args = sys.argv[1:] if argv is None else argv
    kite = None
    a = parse(args)
    if a.closes == "kite-daily" or a.mode == "diag":
        from kiteconnect import KiteConnect
        kite = KiteConnect(api_key=os.environ["ZERODHA_API_KEY"])
        kite.set_access_token(os.environ["ZERODHA_ACCESS_TOKEN"])
    return run(args, sb, kite, previous_trading_day)


if __name__ == "__main__":
    sys.exit(main())
