#!/usr/bin/env python3
"""FX-10 (fix lane, FIX1): the standing writer of the official India VIX close into public.india_vix_history.

LIVE from 31 Dec 2026: #201 merged (fddea12); DDL applied 16:49-16:51 IST; 23 days backfilled (read back 17:07 IST);
cron 23 3 * * 1-5 UTC installed about 17:09 IST (engine). Engine rulings of 29 and 30 Dec 2026:
  source  Dhan POST /v2/charts/historical, IDX_I security 21, daily (adopted 30 Dec on the source check: 175 common
          days with Fyers, 0 over 0.05, largest 0.0100). Every row carries source = 'dhan_charts_historical_daily'.
  time    cron 23 03 * * 1-5 UTC = 08:53 IST Mon-Fri (2b: at 08:50 the chain cycle and the CAS-close job already
          call Dhan). Dhan's daily candle is not there the same evening, so each run writes the PREVIOUS trading
          day's close.
  Q1-R    option (a): rows from 27 Nov 2026 on may be stored; no value is ever printed. Dates, counts, statuses only.

Each run reads the last WINDOW_DAYS calendar days of daily candles and INSERTS a row for every trading day in that
window, up to the previous trading day, that the table does not hold. It never changes a row: the insert carries
on_conflict=trade_date with resolution=ignore-duplicates, so it needs the unique index on trade_date (the DDL,
sql/2026-12-30_fx10_india_vix_history_source_APPLIED.sql, applied 31 Dec 2026) and fails loudly without it. created_at is set
by the writer, never left empty.

Refusals and checks:
  * a close outside [VIX_MIN, VIX_MAX] refuses the whole run before any write;
  * a candle dated on a closed day (a weekend or holiday session such as Muhurat) is listed and not written;
  * a candle dated today or later is dropped (toDate is exclusive at Dhan, and today's candle is not final);
  * after the write the window is read back: a trading day still missing prints 'VIX CLOSE MISSING <dates>' and
    exits 1, so the cron line's alert fires;
  * a Dhan refusal prints the HTTP status and Dhan's errorCode (no body, no credential) and exits 1, with the
    ledger reason SUBSCRIPTION_LAPSED (806 / DH-902) or TOKEN_EXPIRED (401) or DATA_ERROR;
  * no reply (a connection error or a timeout) from Dhan or from the table prints where and the error TYPE only,
    exits 1 and closes the ledger with DATA_ERROR;
  * a null close in Dhan's answer is a day missing at Dhan: named, not written.
Dry run unless --apply. Backfill: --from YYYY-MM-DD --to YYYY-MM-DD (each a date the table should hold); refused
Mon-Fri 08:30-15:55 IST, so it never lands between two cycles of one session (ruling 2g). The daily run is refused
Mon-Fri 09:15-15:55 IST.

What changes downstream when rows land (ruling 2g): compute_volatility_metrics_local.py reads this table live in
every cycle (load_vix_history_rows -> compute_vix_percentile and nearest_prior_history_value), so from the first
cycle after a write these EIGHT stored columns (volatility_snapshots, and the copies in the signal path) are computed
against the history as written: vix_percentile, vix_percentile_regime, vix_context_regime (from the percentile);
vix_change_1d, vix_change_3d, vix_change_5d, vix_pct_change_1d and vix_interday_velocity (from the prior 1, 3 and
5-day closes). Rows already stored are not recomputed. (The read itself is bounded and ordered from TD-S71-NEW-3.)

Run (box, from the repo root, under the engine's .env):
  ( ulimit -v 700000; python3 -B capture_india_vix_close.py )                 daily, dry run
  ( ulimit -v 700000; python3 -B capture_india_vix_close.py --apply )         daily, writes
  ( ulimit -v 700000; python3 -B capture_india_vix_close.py --from 2026-11-27 --to 2026-12-29 )  backfill, dry run
Exit: 0 ok, 1 a refusal or a missing day after writing, 2 refused to start.
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from datetime import date, datetime, time as dtime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Optional
from zoneinfo import ZoneInfo

IST = ZoneInfo("Asia/Kolkata")
REPO = Path(__file__).resolve().parent
TABLE = "india_vix_history"
SOURCE = "dhan_charts_historical_daily"
DHAN_URL = "https://api.dhan.co/v2/charts/historical"
WINDOW_DAYS = 15
VIX_MIN, VIX_MAX = 1.0, 150.0
MAX_BACKFILL_DAYS = 60
_LAPSE = re.compile(r"(?<![\d.])806(?![\d.])|DH-902|not subscribed", re.IGNORECASE)


class Refused(Exception):
    def __init__(self, msg: str, reason: str = "DATA_ERROR"):
        super().__init__(msg)
        self.reason = reason


def _now(now: Optional[datetime]) -> datetime:
    return (now or datetime.now(IST)).astimezone(IST)


def refused_by_clock(now: datetime, backfill: bool) -> Optional[str]:
    if now.weekday() >= 5:
        return None
    t = now.time()
    if backfill and dtime(8, 30) <= t < dtime(15, 55):
        return "backfill refused Mon-Fri 08:30-15:55 IST (never between two cycles of one session)"
    if not backfill and dtime(9, 15) <= t < dtime(15, 55):
        return "daily run refused Mon-Fri 09:15-15:55 IST"
    return None


def previous_trading_day(today: date, is_open: Callable[[str], bool]) -> date:
    d = today - timedelta(days=1)
    for _ in range(15):
        if is_open(d.isoformat()):
            return d
        d -= timedelta(days=1)
    raise Refused("no trading day in the 15 days before today")


def _no_reply(where: str, e: BaseException) -> Refused:
    """A connection error or a timeout (requests' errors are OSErrors): the error TYPE only, never its text, which
    can carry the address and request details."""
    return Refused(f"{where}: no reply ({type(e).__name__})")


def fetch_dhan(post: Callable, token: str, cid: str, frm: date, to_excl: date,
               out: Callable[[str], None] = print) -> dict[date, float]:
    try:
        r = post(DHAN_URL, timeout=30, json={"securityId": "21", "exchangeSegment": "IDX_I", "instrument": "INDEX",
                                            "fromDate": frm.isoformat(), "toDate": to_excl.isoformat()},
                 headers={"Accept": "application/json", "Content-Type": "application/json",
                          "access-token": token, "client-id": cid})
    except OSError as e:
        raise _no_reply("Dhan /v2/charts/historical", e)
    if r.status_code != 200:
        code, text = "", ""
        try:
            body = r.json()
            code = str(body.get("errorCode") or body.get("code") or "")
            text = str(body)
        except Exception:  # noqa: BLE001
            pass
        reason = ("SUBSCRIPTION_LAPSED" if _LAPSE.search(code + " " + text)
                  else "TOKEN_EXPIRED" if r.status_code == 401 else "DATA_ERROR")
        raise Refused(f"Dhan refused /v2/charts/historical: HTTP {r.status_code} code={code or '-'}", reason)
    body = r.json()
    closes, nulls = {}, []
    for t, c in zip(body.get("timestamp", []), body.get("close", [])):
        d = datetime.fromtimestamp(t, IST).date()
        if c is None:
            nulls.append(d)          # a null close is a day missing at Dhan: named, never written
        else:
            closes[d] = float(c)
    if nulls:
        out("Dhan null close: " + ", ".join(map(str, sorted(nulls))) + " (not written)")
    return closes


def held_dates(get: Callable, url: str, key: str, frm: date, to: date) -> set[date]:
    try:
        r = get(f"{url}/rest/v1/{TABLE}", timeout=30, headers={"apikey": key, "Authorization": f"Bearer {key}"},
                params=[("select", "trade_date"), ("trade_date", f"gte.{frm}"), ("trade_date", f"lte.{to}"),
                        ("limit", "1000")])
    except OSError as e:
        raise _no_reply(f"{TABLE} read", e)
    if r.status_code != 200:
        raise Refused(f"{TABLE} read HTTP {r.status_code}")
    return {date.fromisoformat(str(x["trade_date"])[:10]) for x in r.json()}


def insert_rows(post: Callable, url: str, key: str, rows: list[dict[str, Any]]) -> int:
    try:
        r = post(f"{url}/rest/v1/{TABLE}?on_conflict=trade_date", timeout=30, json=rows,
                 headers={"apikey": key, "Authorization": f"Bearer {key}", "Content-Type": "application/json",
                          "Prefer": "resolution=ignore-duplicates,return=representation"})
    except OSError as e:
        raise _no_reply(f"{TABLE} insert", e)
    if r.status_code not in (200, 201):
        code = ""
        try:
            code = str(r.json().get("code") or "")
        except Exception:  # noqa: BLE001
            pass
        raise Refused(f"{TABLE} insert HTTP {r.status_code} code={code or '-'}")
    return len(r.json() or [])


def run(args, post, get, is_open, now, env, out, log) -> int:
    n = _now(now)
    today = n.date()
    backfill = bool(args.frm or args.to)
    why = refused_by_clock(n, backfill)
    if why:
        out(f"VIX CLOSE REFUSED: {why}")
        return log.exit_with_reason("OFF_HOURS", exit_code=2, error_message=why)
    if backfill:
        if not (args.frm and args.to):
            raise Refused("--from and --to go together")
        lo, hi = date.fromisoformat(args.frm), date.fromisoformat(args.to)
        if not (lo <= hi < today) or (hi - lo).days > MAX_BACKFILL_DAYS:
            raise Refused(f"backfill range must end before today and span at most {MAX_BACKFILL_DAYS} days")
    else:
        hi = previous_trading_day(today, is_open)
        lo = today - timedelta(days=WINDOW_DAYS)
    want = [lo + timedelta(days=i) for i in range((hi - lo).days + 1)]
    want = [d for d in want if is_open(d.isoformat())]
    dh = fetch_dhan(post, env["DHAN_API_TOKEN"], env["DHAN_CLIENT_ID"], lo, hi + timedelta(days=1), out)
    dh = {d: v for d, v in dh.items() if d < today and lo <= d <= hi}
    closed = sorted(d for d in dh if not is_open(d.isoformat()))
    bad = sorted(d for d, v in dh.items() if not (VIX_MIN <= v <= VIX_MAX))
    if bad:
        raise Refused("close outside [%g, %g] on %s; nothing written" % (VIX_MIN, VIX_MAX, ", ".join(map(str, bad))))
    held = held_dates(get, env["SUPABASE_URL"], env["SUPABASE_SERVICE_ROLE_KEY"], lo, hi)
    todo = [d for d in want if d not in held and d in dh]
    out(f"window {lo}..{hi}: trading days {len(want)}, held {len([d for d in want if d in held])}, "
        f"Dhan candles {len(dh)}, to insert {len(todo)}")
    if closed:
        out("  not written, closed day: " + ", ".join(map(str, closed)))
    if todo:
        out("  to insert: " + ", ".join(map(str, todo)))
    log.expected = {TABLE: len(todo)} if args.apply else {}
    if not args.apply:
        out("DRY RUN: nothing written")
        return log.exit_with_reason("DRY_RUN", notes=f"would insert {len(todo)}")
    if todo:
        stamp = datetime.now(timezone.utc).isoformat()
        rows = [{"trade_date": d.isoformat(), "vix_value": dh[d], "source": SOURCE, "created_at": stamp} for d in todo]
        n_ins = insert_rows(post, env["SUPABASE_URL"], env["SUPABASE_SERVICE_ROLE_KEY"], rows)
        log.record_write(TABLE, n_ins)
        out(f"inserted {n_ins}")
    after = held_dates(get, env["SUPABASE_URL"], env["SUPABASE_SERVICE_ROLE_KEY"], lo, hi)
    missing = [d for d in want if d not in after]
    if missing:
        msg = "VIX CLOSE MISSING " + ", ".join(map(str, missing))
        out(msg)
        return log.exit_with_reason("DATA_ERROR", exit_code=1, error_message=msg)
    out(f"VIX CLOSE OK: every trading day {lo}..{hi} held")
    return log.complete()


def main(argv=None, post=None, get=None, is_open=None, now=None, env=None, out: Callable[[str], None] = print,
         log_factory=None) -> int:
    ap = argparse.ArgumentParser(description="FX-10: write the official India VIX close (dry run unless --apply).")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--from", dest="frm")
    ap.add_argument("--to", dest="to")
    args = ap.parse_args(argv)
    if post is None or get is None:
        import requests
        from dotenv import load_dotenv
        load_dotenv(REPO / ".env")
        post, get = requests.post, requests.get
    if env is None:
        env = {k: os.getenv(k, "").strip().strip('"').strip("'") for k in
               ("SUPABASE_URL", "SUPABASE_SERVICE_ROLE_KEY", "DHAN_API_TOKEN", "DHAN_CLIENT_ID")}
        env["SUPABASE_URL"] = env["SUPABASE_URL"].rstrip("/")
    if is_open is None:
        from core.trading_calendar_gate import is_trading_day as is_open
    if log_factory is None:
        from core.execution_log import ExecutionLog

        def log_factory():
            return ExecutionLog(script_name="capture_india_vix_close.py", dry_run=not args.apply,
                                notes="FX-10 official India VIX close, Dhan daily, previous trading day")
    missing = [k for k, v in env.items() if not v]
    log = log_factory()
    if missing:
        out("VIX CLOSE REFUSED: not set: " + ", ".join(missing))
        return log.exit_with_reason("DEPENDENCY_MISSING", exit_code=2, error_message="not set: " + ", ".join(missing))
    try:
        return run(args, post, get, is_open, now, env, out, log)
    except Refused as e:
        out(f"VIX CLOSE FAILED: {e}")
        return log.exit_with_reason(e.reason, exit_code=1, error_message=str(e)[:300])


if __name__ == "__main__":
    sys.exit(main())
