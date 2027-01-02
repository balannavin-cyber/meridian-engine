#!/usr/bin/env python3
"""
refresh_equity_intraday_last.py
================================
Populates equity_intraday_last with fresh previous-session closes from Kite REST.
Runs once per morning pre-market (cron @ 09:05 IST).

Replaces the retired ingest_breadth_intraday_local.py for the reference-price
responsibility. Does NOT compute breadth — that job belongs to 
ingest_breadth_from_ticks.py (which reads from this table).

Contract:
  - Fetches prev_close via Kite REST ohlc() endpoint (single call, all symbols)
  - UPSERTs to equity_intraday_last with fresh ts = now()
  - Writes its script_execution_log row through core.execution_log (S102_TD_S77_NEW_8: was a
    hand-rolled insert with no opening RUNNING row, no status / kind)
  - Fails loudly on partial data or Kite errors

FX-70 C1 (FIX1; engine ruling 2 Jan 2027 05:13 IST): --if-needed. On Fri 1 Jan 2027 the 09:05 run failed (the Kite
login came at 11:24 IST) and nothing ran it again until 13:23 by hand, so breadth used the day before's closes. With
--if-needed the run goes ahead only on a trading day, between 09:10 and 15:25 IST, when script_execution_log holds no
SUCCESS for this script today (IST). Otherwise it exits 0 at once: no Kite call, no ledger row. A ledger read that
fails exits 1, also without a Kite call. Cron runs it every 5 minutes beside the unchanged 09:05 line, so a late login
is followed by fresh closes within about 5 minutes. It goes live with C3 (the breadth writers count only closes
loaded today), never alone.
"""
import os
import sys
from datetime import datetime, time, timezone, timedelta
from pathlib import Path

from dotenv import load_dotenv
from kiteconnect import KiteConnect
from supabase import create_client

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY      = os.environ["ZERODHA_API_KEY"]
ACCESS_TOKEN = os.environ["ZERODHA_ACCESS_TOKEN"]
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_KEY = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
IST          = timezone(timedelta(hours=5, minutes=30))

def log(msg):
    print(f"[{datetime.now(IST).strftime('%H:%M:%S IST')}] {msg}", flush=True)

def _classify_exit_reason(ok: bool, err: str) -> str:
    """S61 / TD-S59-NEW-2: pick a VALID chk_exit_reason_valid enum.
    'FAILURE' is not in the closed set, so failure rows were rejected
    (23514) and never persisted -- masking the S59 5-week freeze.
    Free-text detail stays in error_message; this only picks the bucket."""
    if ok:
        return "SUCCESS"
    e = (err or "").lower()
    if any(s in e for s in ("incorrect api_key", "access_token",
                            "tokenexception", "invalid session")):
        return "TOKEN_EXPIRED"
    return "DATA_ERROR"


SCRIPT_NAME = "refresh_equity_intraday_last.py"
IF_NEEDED_FROM, IF_NEEDED_TO = time(9, 10), time(15, 25)


def if_needed_skip(sb, now_ist: datetime, is_trading_day) -> "int | None":
    """FX-70 C1. None: no SUCCESS today, go on and refresh. An int: exit with it now (no Kite call, no ledger row)."""
    day = now_ist.date().isoformat()
    if not is_trading_day(day):
        log(f"--if-needed: {day} is not a trading day; nothing to do")
        return 0
    t = now_ist.time().replace(second=0, microsecond=0)   # minute-level: cron starts seconds after the minute
    if t < IF_NEEDED_FROM or t > IF_NEEDED_TO:
        log(f"--if-needed: {t.strftime('%H:%M')} IST is outside {IF_NEEDED_FROM.strftime('%H:%M')}-"
            f"{IF_NEEDED_TO.strftime('%H:%M')}; nothing to do")
        return 0
    try:
        r = (sb.table("script_execution_log").select("id")
             .eq("script_name", SCRIPT_NAME).eq("trade_date", day).eq("exit_reason", "SUCCESS")
             .limit(1).execute())
    except Exception as e:  # noqa: BLE001 -- say why, and do not call Kite
        log(f"--if-needed: ledger read failed ({type(e).__name__}); not refreshing")
        return 1
    if r.data:
        log(f"--if-needed: closes already loaded today ({day}); nothing to do")
        return 0
    log(f"--if-needed: no SUCCESS today ({day}); refreshing now")
    return None


# Floor kept from the hand-rolled row (contract_met = ok and rows >= 1000); the old row also stated an
# expected 1300 that the contract never used.
EXPECTED_MIN_ROWS = 1000


def main(argv=None, sb=None, kite=None, xlog_factory=None, is_trading_day=None, now=None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    now_ist = (now or datetime.now(timezone.utc)).astimezone(IST)
    if sb is None:
        sb = create_client(SUPABASE_URL, SUPABASE_KEY)
    if "--if-needed" in argv:
        if is_trading_day is None:
            from core.trading_calendar_gate import is_trading_day
        skip = if_needed_skip(sb, now_ist, is_trading_day)
        if skip is not None:
            return skip
    if xlog_factory is None:
        from core.execution_log import ExecutionLog as xlog_factory  # S102_TD_S77_NEW_8
    xlog = xlog_factory(
        script_name=SCRIPT_NAME,
        expected_writes={"equity_intraday_last": EXPECTED_MIN_ROWS},
        notes="prev_close refresh via Kite ohlc()" + (" (--if-needed, FX-70)" if "--if-needed" in argv else ""),
    )
    started_at = datetime.now(timezone.utc)
    if kite is None:
        kite = KiteConnect(api_key=API_KEY)
        kite.set_access_token(ACCESS_TOKEN)

    log("=" * 60)
    log("refresh_equity_intraday_last — prev_close from Kite REST")
    log("=" * 60)

    # Step 1: Load breadth universe symbols
    log("Loading breadth universe from Supabase...")
    members = []
    offset = 0
    while True:
        r = sb.table("breadth_universe_members").select(
            "symbol,exchange"
        ).eq("is_active", True).eq("active", True).range(offset, offset + 999).execute()
        if not r.data:
            break
        members.extend(r.data)
        if len(r.data) < 1000:
            break
        offset += 1000
    nse_symbols = [f"NSE:{m['symbol']}" for m in members if m.get("exchange") == "NSE"]
    log(f"  NSE breadth universe: {len(nse_symbols)} symbols")

    if len(nse_symbols) < 100:
        log("  ERROR: Universe too small, refusing to write")
        return xlog.exit_with_reason("DATA_ERROR", exit_code=1, error_message="universe<100")

    # Step 2: Fetch OHLC from Kite (returns prev day's close in .ohlc.close)
    log(f"Calling Kite ohlc() for {len(nse_symbols)} symbols...")
    try:
        # Kite ohlc() caps at 500 per call; chunk it
        ohlc_data = {}
        chunk_size = 250
        for i in range(0, len(nse_symbols), chunk_size):
            chunk = nse_symbols[i:i + chunk_size]
            result = kite.ohlc(chunk)
            ohlc_data.update(result)
            log(f"  chunk {i // chunk_size + 1}: {len(result)} symbols returned")
    except Exception as e:
        log(f"  ERROR: Kite ohlc() failed: {e}")
        return xlog.exit_with_reason(_classify_exit_reason(False, str(e)), exit_code=1,
                                     error_message=str(e)[:1000])

    # Step 3: Build payload — one row per symbol with prev_close
    now_iso = datetime.now(timezone.utc).isoformat()
    rows = []
    for ticker, data in ohlc_data.items():
        ohlc = data.get("ohlc") or {}
        prev_close = ohlc.get("close")  # close from prior session
        if prev_close is None or prev_close <= 0:
            continue
        rows.append({
            "ticker": ticker,
            "last_price": float(prev_close),
            "ts": now_iso,
        })

    log(f"  Payload built: {len(rows)} rows with prev_close")

    if len(rows) < 1000:
        log(f"  WARNING: Only {len(rows)} rows — below expected 1300")

    # Step 4: UPSERT to equity_intraday_last
    try:
        for i in range(0, len(rows), 500):
            chunk = rows[i:i + 500]
            sb.table("equity_intraday_last").upsert(
                chunk, on_conflict="ticker"
            ).execute()
            log(f"  upserted chunk {i // 500 + 1}: {len(chunk)} rows")
    except Exception as e:
        log(f"  ERROR: upsert failed: {e}")
        return xlog.exit_with_reason("DATA_ERROR", exit_code=1, error_message=str(e)[:1000],
                                     notes=f"payload {len(rows)} rows; upsert failed")

    xlog.record_write("equity_intraday_last", len(rows))
    finished_at = datetime.now(timezone.utc)
    log(f"Done. Wrote {len(rows)} rows in {(finished_at - started_at).total_seconds():.1f}s")
    return xlog.complete(notes=f"{len(rows)} rows; floor {EXPECTED_MIN_ROWS}")

if __name__ == "__main__":
    raise SystemExit(main())
