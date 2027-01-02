from __future__ import annotations

import json
import sys
from datetime import datetime, time as dtime, timedelta, timezone
from zoneinfo import ZoneInfo
from typing import Any, Dict, List, Optional

from core.supabase_client import SupabaseClient
from gamma_engine_retry_utils import retry_call

# ENH-72 write-contract layer. Pattern mirrored from
# compute_gamma_metrics_local.py and capture_spot_1m.py. Added S41 to
# close the observability gap surfaced by the Health dashboard MVP on
# day 1 -- TD-S41-NEW-4 (writer was producing data but invisible to
# script_execution_log because no ExecutionLog wrapper existed).
from core.execution_log import ExecutionLog
from core.ts_parse import parse_pg_ts  # S99_WCB_NO_INPUT
from core.prev_close_today import today_start_utc  # FX-70 C3

# S99_WCB_NO_INPUT (R2 / TD-S97-NEW-9, -10; rulings S99-H, S99-I). The snapshot is keyed on
# latest_market_breadth_intraday.ts and upserted on (index_symbol, ts). When that ts has not
# moved -- every pre-open first cycle (08:30 IST, ticks purged overnight) and every feed-down
# day -- the upsert landed a zero row (constituent_count 0, every score NULL) on the PREVIOUS
# session's last breadth ts and logged COMPLETED: measured 2026-10-24, 12 rows 10-12 -> 10-22,
# all created at 03:01 UTC the next session. From S98-B's 15:40 closing cycle that ts carries a
# real row, which the next morning would overwrite. So: write nothing unless the breadth ts is
# fresh AND at least one constituent priced; exit 0 with SKIPPED_NO_INPUT (ruling S99-H).
WCB_MAX_BREADTH_AGE_MIN = 10

# S103_WCB_SESSION_OPEN (ruling S103-D, 2026-10-30): the continuous session opens 09:15 IST. The 09:00-09:08 call
# auction prints are not price discovery (S25 settled decision), yet the 09:10 IST cycle built the first row of
# 2026-10-26 from them (first row 09:11). So: no cycle before 09:15 IST writes (SKIPPED_NO_INPUT, exit 0, S99-H
# shape), and the live-tick window never starts before today's 09:15 IST, so the 09:15-09:24 cycles read
# continuous-session ticks only. First row 09:16.
IST = ZoneInfo("Asia/Kolkata")
WCB_SESSION_OPEN_IST = dtime(9, 15)


def session_open_utc(now: datetime) -> datetime:
    """Today's 09:15 IST as an aware UTC datetime (today = the IST date of `now`)."""
    now_ist = now.astimezone(IST)
    return now_ist.replace(hour=WCB_SESSION_OPEN_IST.hour, minute=WCB_SESSION_OPEN_IST.minute,
                           second=0, microsecond=0).astimezone(timezone.utc)


def wcb_window_start(now: datetime) -> datetime:
    """Start of the live-tick window: now - LIVE_TICK_WINDOW_MIN, never before today's 09:15 IST (S103-D)."""
    return max(now - timedelta(minutes=LIVE_TICK_WINDOW_MIN), session_open_utc(now))


def _now_utc() -> datetime:
    return datetime.now(timezone.utc)


def wcb_input_skip_reason(latest_breadth_row: Optional[Dict[str, Any]],
                          intraday_rows: List[Dict[str, Any]],
                          now: datetime) -> Optional[str]:
    """Return why this cycle must not write, or None when it may."""
    if now < session_open_utc(now):  # S103_WCB_SESSION_OPEN
        return f"before the {WCB_SESSION_OPEN_IST.strftime('%H:%M')} IST open ({now.astimezone(IST).strftime('%H:%M')} IST)"
    if not latest_breadth_row or latest_breadth_row.get("ts") is None:
        return "no latest_market_breadth_intraday row"
    bts = parse_pg_ts(latest_breadth_row.get("ts"))
    if bts is None:
        return f"unparseable breadth ts {latest_breadth_row.get('ts')!r}"
    age_s = (now - bts).total_seconds()
    if age_s > WCB_MAX_BREADTH_AGE_MIN * 60:
        return (f"breadth ts {bts.isoformat()} is {age_s / 60:.1f} min old "
                f"(> {WCB_MAX_BREADTH_AGE_MIN} min)")
    if not intraday_rows:
        return f"no live EQ ticks in the last {LIVE_TICK_WINDOW_MIN} min"
    return None


def to_float(value: Any) -> Optional[float]:
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None


def to_bool(value: Any) -> Optional[bool]:
    if value is None:
        return None
    if isinstance(value, bool):
        return value
    text = str(value).strip().lower()
    if text in {"true", "t", "1", "yes", "y"}:
        return True
    if text in {"false", "f", "0", "no", "n"}:
        return False
    return None


def normalize_index_symbol(value: str) -> str:
    text = str(value).strip().upper()
    if text not in {"NIFTY", "SENSEX"}:
        raise RuntimeError(f"Unsupported index_symbol: {value}")
    return text


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def safe_pct(numerator: float, denominator: float) -> Optional[float]:
    if denominator == 0:
        return None
    return (numerator / denominator) * 100.0


def classify_wcb_regime(score: Optional[float]) -> Optional[str]:
    if score is None:
        return None
    if score >= 60:
        return "BULLISH"
    if score <= 40:
        return "BEARISH"
    return "TRANSITION"


def fetch_active_weights(sb: SupabaseClient, index_symbol: str) -> List[Dict[str, Any]]:
    return retry_call(
        lambda: sb.select(
            table="index_constituent_weights",
            filters={
                "index_symbol": f"eq.{index_symbol}",
                "is_active": "eq.True",
            },
            order="weight_pct.desc",
            limit=500,
        ),
        attempts=3,
        delay_seconds=5.0,
        backoff_multiplier=1.5,
        label=f"select active weights for {index_symbol}",
    )


def fetch_latest_intraday_prices(sb: SupabaseClient, tickers: List[str]) -> List[Dict[str, Any]]:
    if not tickers:
        return []

    in_payload = "(" + ",".join(tickers) + ")"

    return retry_call(
        lambda: sb.select(
            table="equity_intraday_last",
            filters={"ticker": f"in.{in_payload}"},
            limit=5000,
        ),
        attempts=3,
        delay_seconds=5.0,
        backoff_multiplier=1.5,
        label="select equity_intraday_last for WCB basket",
    )


# S90_WCB_LIVE_LTP (ruling S90-G, R01-F9): the move is live LTP (market_ticks, EQ) over the
# PRIOR close. equity_intraday_last is refreshed once a day at 09:05 IST with Kite
# ohlc().close, i.e. it IS the prior close -- it was being used as the live price, which
# froze WCB for whole sessions (S90 MV-9). No ticks in the window => no live price =>
# the constituent drops out (honest), never a stale fallback (ADR-023 D2).
LIVE_TICK_WINDOW_MIN = 10


def _bare(ticker: str) -> str:
    return ticker.split(":", 1)[1] if ":" in ticker else ticker


def fetch_live_ltp_from_ticks(sb: SupabaseClient, tickers: List[str]) -> List[Dict[str, Any]]:
    if not tickers:
        return []
    by_bare = {_bare(t): t for t in tickers}
    since = wcb_window_start(_now_utc()).isoformat()  # S103_WCB_SESSION_OPEN: never before 09:15 IST
    in_payload = "(" + ",".join('"' + b + '"' for b in by_bare) + ")"
    latest: Dict[str, Dict[str, Any]] = {}
    offset, page = 0, 1000
    while True:
        rows = retry_call(
            lambda: sb.select(
                table="market_ticks",
                columns="tradingsymbol,last_price,ts",
                filters={"instrument_type": "eq.EQ", "ts": f"gte.{since}",
                         "tradingsymbol": f"in.{in_payload}"},
                order="ts.desc", limit=page, offset=offset,
            ),
            attempts=3, delay_seconds=5.0, backoff_multiplier=1.5,
            label="select market_ticks EQ for WCB basket",
        )
        for r in rows:
            b = r.get("tradingsymbol")
            if b in by_bare and b not in latest and r.get("last_price") is not None:
                latest[b] = {"ticker": by_bare[b], "last_price": r["last_price"], "ts": r.get("ts")}
        if len(rows) < page or len(latest) == len(by_bare):
            break
        offset += page
    return list(latest.values())


# S103_WCB_PREV_FLOOR (ADR-023 D2 shape): a prior close older than WCB_PREV_CLOSE_MAX_AGE_DAYS is not a prior close
# (LTIM's equity_intraday_last row was dated 2026-03-27 on 2026-10-30 and was being used as "yesterday's close").
# Fails to absent: the constituent drops out (missing_daily), never a stale fallback.
# FX-70 C3 (engine ruling 2 Jan 2027 05:13 IST): the floor is now the start of TODAY (IST), not 5 days back. On
# 1 Jan 2027 the closes loaded on 31 Dec passed the 5-day floor and WCB from 11:25 to 13:23 IST was wrong. A close
# counts only if it was loaded today; with none, 0 constituents are priced and nothing is written (S99_WCB_NO_INPUT).
# WCB_PREV_CLOSE_MAX_AGE_DAYS stays for readers of the old name; it no longer sets the floor.
WCB_PREV_CLOSE_MAX_AGE_DAYS = 5


def fetch_prev_close_map(sb: SupabaseClient, tickers: List[str]) -> Dict[str, float]:
    out: Dict[str, float] = {}
    floor = today_start_utc(_now_utc())   # FX-70 C3: loaded today (IST), was 5 days back
    for r in fetch_latest_intraday_prices(sb, tickers):
        t = str(r.get("ticker") or "").strip().upper()
        v = to_float(r.get("last_price"))
        ts = parse_pg_ts(r.get("ts"))
        if ts is None or ts < floor:  # S103_WCB_PREV_FLOOR
            continue
        if t and v:
            out[t] = v
    return out


# S103_WCB_PAGE (TD-S41-NEW-5 Sub-A, re-measured 2026-10-30): the daily fetch asked for limit=5000 but PostgREST's
# server-side max-rows is 1,000, and the rows came back in primary-key order (ticker, trade_date) -- so the basket was
# truncated to its first ~12-16 tickers alphabetically (NIFTY 13 of 50 priced, 20.5 % of the weight, 2026-10-26 ..
# 10-30; 16 on 09-28 when the history was shorter). Now: the window is bounded to the last WCB_DAILY_LOOKBACK_DAYS,
# ordered ticker, trade_date DESC, and PAGED by offset until a short page, so the row count can no longer decide
# which tickers exist.
WCB_DAILY_LOOKBACK_DAYS = 30
WCB_PAGE = 1000


def fetch_daily_breadth_rows(sb: SupabaseClient, tickers: List[str]) -> List[Dict[str, Any]]:
    if not tickers:
        return []

    in_payload = "(" + ",".join(tickers) + ")"
    since = (_now_utc() - timedelta(days=WCB_DAILY_LOOKBACK_DAYS)).date().isoformat()
    out: List[Dict[str, Any]] = []
    offset = 0
    while True:
        rows = retry_call(
            lambda: sb.select(
                table="breadth_indicators_daily",
                filters={"ticker": f"in.{in_payload}", "trade_date": f"gte.{since}"},
                order="ticker.asc,trade_date.desc", limit=WCB_PAGE, offset=offset,
            ),
            attempts=3,
            delay_seconds=5.0,
            backoff_multiplier=1.5,
            label="select breadth_indicators_daily for WCB basket",
        )
        out.extend(rows)
        if len(rows) < WCB_PAGE:  # S103_WCB_PAGE: a short page ends the walk
            break
        offset += WCB_PAGE
    return out


def fetch_latest_market_breadth_intraday(sb: SupabaseClient) -> Optional[Dict[str, Any]]:
    rows = retry_call(
        lambda: sb.select(
            table="latest_market_breadth_intraday",
            order="ts.desc",
            limit=1,
        ),
        attempts=3,
        delay_seconds=5.0,
        backoff_multiplier=1.5,
        label="select latest_market_breadth_intraday",
    )
    return rows[0] if rows else None


def build_price_map(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        ticker = str(row.get("ticker") or "").strip().upper()
        if ticker:
            out[ticker] = row
    return out


RECENCY_FLOOR_TRADING_DAYS = 3  # S67/TD-S66-NEW-2: DMAs older than this many
# settled trading days behind the breadth frontier are treated as stale (dropped
# -> missing_daily) rather than served as current. Matches the Dhan-lag tolerance
# used by check_eod_coverage_freshness.py.


def _weekdays_back(iso_date: str, n: int) -> str:
    """Return the ISO date n weekdays (Mon-Fri) before iso_date. Approximates
    settled trading days; ignores holidays, so it fails LENIENT (floor slightly
    older than a true trading-day floor) -- acceptable for a staleness gate."""
    try:
        d = datetime.strptime(iso_date, "%Y-%m-%d").date()
    except Exception:
        return iso_date
    stepped = 0
    while stepped < n:
        d -= timedelta(days=1)
        if d.weekday() < 5:
            stepped += 1
    return d.isoformat()


def build_daily_map(rows: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    out: Dict[str, Dict[str, Any]] = {}
    for row in rows:
        ticker = str(row.get("ticker") or "").strip().upper()
        if not ticker:
            continue

        existing = out.get(ticker)
        if existing is None:
            out[ticker] = row
            continue

        existing_td = str(existing.get("trade_date") or "")
        new_td = str(row.get("trade_date") or "")
        if new_td >= existing_td:
            out[ticker] = row

    # S67/TD-S66-NEW-2: recency floor. Frontier = newest trade_date across the
    # map; drop tickers whose newest DMA row is older than the floor so the
    # consumer routes them to missing_daily instead of serving a stale DMA.
    trade_dates = [
        str(v.get("trade_date") or "") for v in out.values() if v.get("trade_date")
    ]
    if trade_dates:
        frontier = max(trade_dates)
        floor_date = _weekdays_back(frontier, RECENCY_FLOOR_TRADING_DAYS)
        stale = [
            t for t, v in out.items()
            if str(v.get("trade_date") or "") < floor_date
        ]
        for t in stale:
            del out[t]
        if stale:
            print(
                f"[WCB] recency floor: frontier={frontier} floor={floor_date} "
                f"dropped {len(stale)} stale-DMA tickers -> missing_daily"
            )

    return out


def compute_wcb_snapshot(
    *,
    index_symbol: str,
    weights_rows: List[Dict[str, Any]],
    intraday_rows: List[Dict[str, Any]],
    daily_rows: List[Dict[str, Any]],
    latest_breadth_row: Optional[Dict[str, Any]],
    prev_close_map: Optional[Dict[str, float]] = None,  # S90_WCB_LIVE_LTP
) -> Dict[str, Any]:
    intraday_map = build_price_map(intraday_rows)
    daily_map = build_daily_map(daily_rows)

    active_weight_total = 0.0

    adv_w = 0.0
    dec_w = 0.0
    unchanged_w = 0.0

    up4_w = 0.0
    down4_w = 0.0

    above10_w = 0.0
    above20_w = 0.0
    above40_w = 0.0
    gt10_20_w = 0.0
    gt20_40_w = 0.0

    missing_intraday: List[str] = []
    missing_daily: List[str] = []
    constituent_debug: List[Dict[str, Any]] = []

    for row in weights_rows:
        ticker = str(row.get("ticker") or "").strip().upper()
        company_name = row.get("company_name")
        weight_pct = to_float(row.get("weight_pct"))

        if not ticker or weight_pct is None:
            continue

        intraday = intraday_map.get(ticker)
        daily = daily_map.get(ticker)

        if intraday is None:
            missing_intraday.append(ticker)
            continue

        if daily is None:
            missing_daily.append(ticker)
            continue

        last_price = to_float(intraday.get("last_price"))
        prev_close = (prev_close_map.get(ticker) if prev_close_map is not None
                      else to_float(daily.get("prev_close")))

        dma10 = to_float(daily.get("dma10"))
        dma20 = to_float(daily.get("dma20"))
        dma40 = to_float(daily.get("dma40"))

        above_10 = to_bool(daily.get("above_10"))
        above_20 = to_bool(daily.get("above_20"))
        above_40 = to_bool(daily.get("above_40"))
        dma10_gt_20 = to_bool(daily.get("dma10_gt_20"))
        dma20_gt_40 = to_bool(daily.get("dma20_gt_40"))

        if last_price is None or prev_close is None or prev_close == 0:
            missing_daily.append(ticker)
            continue

        active_weight_total += weight_pct

        pct_change = ((last_price / prev_close) - 1.0) * 100.0

        if pct_change > 0:
            adv_w += weight_pct
        elif pct_change < 0:
            dec_w += weight_pct
        else:
            unchanged_w += weight_pct

        # IMPORTANT: intraday ±4% should be derived from live pct_change,
        # not from historical daily flags.
        if pct_change >= 4.0:
            up4_w += weight_pct
        if pct_change <= -4.0:
            down4_w += weight_pct

        if above_10 is True:
            above10_w += weight_pct
        if above_20 is True:
            above20_w += weight_pct
        if above_40 is True:
            above40_w += weight_pct
        if dma10_gt_20 is True:
            gt10_20_w += weight_pct
        if dma20_gt_40 is True:
            gt20_40_w += weight_pct

        constituent_debug.append(
            {
                "ticker": ticker,
                "company_name": company_name,
                "weight_pct": weight_pct,
                "trade_date": daily.get("trade_date"),
                "last_price": last_price,
                "prev_close": prev_close,
                "pct_change": pct_change,
                "dma10": dma10,
                "dma20": dma20,
                "dma40": dma40,
                "above_10": above_10,
                "above_20": above_20,
                "above_40": above_40,
                "dma10_gt_20": dma10_gt_20,
                "dma20_gt_40": dma20_gt_40,
                "intraday_flag_up4": pct_change >= 4.0,
                "intraday_flag_dn4": pct_change <= -4.0,
            }
        )

    weighted_advances_pct = safe_pct(adv_w, active_weight_total)
    weighted_declines_pct = safe_pct(dec_w, active_weight_total)
    weighted_unchanged_pct = safe_pct(unchanged_w, active_weight_total)

    weighted_up_4pct_pct = safe_pct(up4_w, active_weight_total)
    weighted_down_4pct_pct = safe_pct(down4_w, active_weight_total)

    weighted_pct_above_10dma = safe_pct(above10_w, active_weight_total)
    weighted_pct_above_20dma = safe_pct(above20_w, active_weight_total)
    weighted_pct_above_40dma = safe_pct(above40_w, active_weight_total)
    weighted_pct_10gt20 = safe_pct(gt10_20_w, active_weight_total)
    weighted_pct_20gt40 = safe_pct(gt20_40_w, active_weight_total)

    score_components = [
        weighted_advances_pct,
        weighted_pct_above_10dma,
        weighted_pct_above_20dma,
        weighted_pct_above_40dma,
        weighted_pct_10gt20,
        weighted_pct_20gt40,
    ]
    valid_components = [x for x in score_components if x is not None]
    wcb_score = sum(valid_components) / len(valid_components) if valid_components else None
    wcb_regime = classify_wcb_regime(wcb_score)

    snapshot_ts = (
        latest_breadth_row.get("ts")
        if latest_breadth_row and latest_breadth_row.get("ts") is not None
        else now_utc_iso()
    )

    return {
        "ts": snapshot_ts,
        "index_symbol": index_symbol,
        "constituent_count": len(constituent_debug),
        "active_weight_pct": active_weight_total,
        "weighted_advances_pct": weighted_advances_pct,
        "weighted_declines_pct": weighted_declines_pct,
        "weighted_unchanged_pct": weighted_unchanged_pct,
        "weighted_up_4pct_pct": weighted_up_4pct_pct,
        "weighted_down_4pct_pct": weighted_down_4pct_pct,
        "weighted_pct_above_10dma": weighted_pct_above_10dma,
        "weighted_pct_above_20dma": weighted_pct_above_20dma,
        "weighted_pct_above_40dma": weighted_pct_above_40dma,
        "weighted_pct_10gt20": weighted_pct_10gt20,
        "weighted_pct_20gt40": weighted_pct_20gt40,
        "wcb_score": wcb_score,
        "wcb_regime": wcb_regime,
        "source_table": "latest_market_breadth_intraday",
        "raw": {
            "seeded_weight_rows": len(weights_rows),
            "active_weight_total": active_weight_total,
            "missing_intraday": missing_intraday,
            "missing_daily": missing_daily,
            "latest_market_breadth_intraday": latest_breadth_row,
            "constituents_used": constituent_debug,
        },
    }


def main() -> int:
    # S41 TD-S41-NEW-4: parse CLI args BEFORE opening ExecutionLog row.
    # Canonical pattern from compute_gamma_metrics_local.py -- usage errors
    # are operator/integration bugs, not pipeline failures, and should not
    # pollute script_execution_log with RUNNING rows that never resolve.
    if len(sys.argv) != 2:
        print(
            "Usage: python .\\build_wcb_snapshot_local.py <NIFTY|SENSEX>",
            file=sys.stderr,
        )
        return 2

    try:
        index_symbol = normalize_index_symbol(sys.argv[1])
    except RuntimeError as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2

    print("=" * 72)
    print("MERDIAN - Local Python build_wcb_snapshot")
    print("=" * 72)
    print(f"Index symbol: {index_symbol}")
    print("-" * 72)

    # ENH-72 write-contract declaration. Contract: this invocation writes
    # exactly 1 row to weighted_constituent_breadth_snapshots via UPSERT on
    # (index_symbol, ts). Floor = expected = 1. The `symbol` field carries
    # index_symbol via the pragmatic Choice A convention (NIFTY/SENSEX are
    # valid values; underlying table calls it index_symbol but ENH-72
    # contract layer does not need that distinction).
    log = ExecutionLog(
        script_name="build_wcb_snapshot_local.py",
        expected_writes={"weighted_constituent_breadth_snapshots": 1},
        symbol=index_symbol,
        notes=f"index_symbol={index_symbol}",
    )

    try:
        sb = SupabaseClient()

        weights_rows = fetch_active_weights(sb, index_symbol)
        if not weights_rows:
            return log.exit_with_reason(
                "DATA_ERROR",
                exit_code=1,
                error_message=f"No active constituent weights found for {index_symbol}",
            )

        print(f"Active weight rows fetched: {len(weights_rows)}")

        tickers = [str(row["ticker"]).strip().upper() for row in weights_rows if row.get("ticker")]
        # S90_WCB_LIVE_LTP: live LTP from market_ticks; prior close from equity_intraday_last
        intraday_rows = fetch_live_ltp_from_ticks(sb, tickers)
        prev_close_map = fetch_prev_close_map(sb, tickers)
        print(f"Live LTP tickers (last {LIVE_TICK_WINDOW_MIN} min): {len(intraday_rows)}; "
              f"prior closes: {len(prev_close_map)}")
        daily_rows = fetch_daily_breadth_rows(sb, tickers)
        latest_breadth_row = fetch_latest_market_breadth_intraday(sb)

        print(f"Intraday rows fetched: {len(intraday_rows)}")
        print(f"Daily breadth rows fetched: {len(daily_rows)}")

        skip = wcb_input_skip_reason(latest_breadth_row, intraday_rows, _now_utc())  # S99_WCB_NO_INPUT
        if skip:
            print(f"[WCB] SKIPPED_NO_INPUT: {skip} -- nothing written")
            return log.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0,
                                        error_message=f"WCB {index_symbol}: {skip}")

        snapshot_row = compute_wcb_snapshot(
            index_symbol=index_symbol,
            weights_rows=weights_rows,
            intraday_rows=intraday_rows,
            daily_rows=daily_rows,
            latest_breadth_row=latest_breadth_row,
            prev_close_map=prev_close_map,
        )

        if not snapshot_row.get("constituent_count"):  # S99_WCB_NO_INPUT
            skip = (f"0 constituents priced (missing_intraday={len(snapshot_row['raw']['missing_intraday'])}, "
                    f"missing_daily={len(snapshot_row['raw']['missing_daily'])})")
            print(f"[WCB] SKIPPED_NO_INPUT: {skip} -- nothing written")
            return log.exit_with_reason("SKIPPED_NO_INPUT", exit_code=0,
                                        error_message=f"WCB {index_symbol}: {skip}")

        print("-" * 72)
        print("Computed WCB snapshot:")
        print(json.dumps(snapshot_row, default=str, indent=2))

        print("-" * 72)
        print("Writing WCB snapshot to Supabase...")

        inserted = retry_call(
            lambda: sb.upsert(
                table="weighted_constituent_breadth_snapshots",
                rows=[snapshot_row],
                on_conflict="index_symbol,ts",
            ),
            attempts=3,
            delay_seconds=5.0,
            backoff_multiplier=1.5,
            label=f"upsert weighted_constituent_breadth_snapshots for {index_symbol}",
        )

        inserted_count = len(inserted) if isinstance(inserted, list) else 1
        print(f"Inserted rows returned by Supabase: {inserted_count}")
        print("BUILD WCB SNAPSHOT COMPLETED")

        log.record_write("weighted_constituent_breadth_snapshots", inserted_count)
        return log.complete()

    except Exception as e:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"build_wcb_snapshot failed: {e}",
        )


if __name__ == "__main__":
    sys.exit(main())