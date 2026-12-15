from __future__ import annotations

import os
import sys
import time
import uuid
from datetime import datetime, time as dtime, timezone
from typing import Any
from zoneinfo import ZoneInfo

import requests

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

from core.dhan_client import DhanClient
# ENH-71 write-contract layer. ExecutionLog records every invocation to
# script_execution_log with expected vs actual writes, exit_reason, and
# contract_met. Pattern mirrored from capture_spot_1m.py (the V19/V18G
# ENH-71 reference implementation). See docs/MERDIAN_Master_V19.docx
# governance rule `script_execution_log_contract`.
from core.execution_log import ExecutionLog, log_child_run  # S90_CHILD_RUN
from core.supabase_client import SupabaseClient
from core.ts_parse import parse_pg_ts  # S110 T21b
from gamma_engine_retry_utils import retry_call


def is_dhan_429(exc: Exception) -> bool:
    """ENH-99 (S36): retry predicate -- True only for Dhan rate-limit (429).

    Dhan signals 429 via 'status=429' substring in the exception message OR
    error_code '805' in the response body. Any other failure (401 auth, 404
    not_found, network, parse) returns False so retry_call fails fast.
    """
    msg = str(exc)
    return "status=429" in msg or '"805"' in msg


def is_dhan_5xx(exc: Exception) -> bool:
    """S100_CHAIN_5XX (TD-S81-NEW-11): a Dhan server error -- HTTP 500/502/503/504, or Dhan's own
    '"800"' internal-error code -- is transient and worth a short retry, unlike 401 / 404 / parse."""
    msg = str(exc)
    return any(f"status={c}" in msg for c in (500, 502, 503, 504)) or '"800"' in msg


DHAN_5XX_RETRIES = 2   # S100_CHAIN_5XX: per call; 15 s + 22.5 s worst case, inside the runner's 120 s wait


def dhan_retry_predicate(max_5xx: int = DHAN_5XX_RETRIES):
    """S100_CHAIN_5XX: a FRESH predicate per retry_call. 429 / 805 always retry (ENH-99, unchanged); a 5xx
    retries at most `max_5xx` times; everything else fails fast. Measured before S100: a 500 on the W1 call
    failed fast and dropped the cycle for both symbols on 13 of 17 trading days since 2026-10-01."""
    seen = {"5xx": 0}

    def _pred(exc: Exception) -> bool:
        if is_dhan_429(exc):
            return True
        if is_dhan_5xx(exc):
            seen["5xx"] += 1
            return seen["5xx"] <= max_5xx
        return False
    return _pred


SUPABASE_URL = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "").strip()


# S80 / ADR-025: per-symbol expiry capture depth.
# Measured, not assumed -- hist_option_bars_1m, full day 2025-06-02, every
# contract at peak OI. NIFTY W1/W2/M1/M2 = 94.45% of OI at 0/7/21/56 DTE,
# while W3 carries 0.47% against the Dec quarterly 3.4%, so chronological
# slicing takes the worthless expiry and misses the valuable one. SENSEX W1
# alone is 97.25% and W1+W2 is 99.90%; its monthlies are dead (0.089%), so
# depth 2 is its final answer.
#
# Deliberately a constant, NOT merdian_parameters: ingest is the head of the
# pipeline and must not acquire a network read that can fail or silently fall
# back to a default indistinguishable from a successful read (TD-S79-NEW-2
# shape). Rollout is by git pull -- canonical, auditable, one-line commits.
#
# ADR-025 A1 NUMBERING. CORRECTED S81: this table previously called depth 1
# "stage 1", which is off by one against Amendment A1 -- "a stage 0 at depth 1,
# provably inert, precedes W1+W2". TD-S80-NEW-1's Status row carries the same
# error. A1 governs; both were corrected at S81.
#
#   stage 0  {"NIFTY": 1, "SENSEX": 1}  inert, behaviour identical to S79
#   stage 1  {"NIFTY": 2, "SENSEX": 2}  W1+W2, ships on a non-expiry day
#   stage 2  {"NIFTY": 4, "SENSEX": 2}  after a week of ENH-99 retry telemetry
#
# S81-EXPIRY-DEPTH-STAGE1 -- at stage 1 since 2026-09-22, first live cycle the
# 08:30 IST ingest of 2026-09-23. PRECONDITION, landed in 89ad2bb: both
# latest-run selectors resolve the FRONT expiry's run_id, not the newest
# created_at. Without it this constant silently re-points gamma, volatility
# and options flow onto W2 from the first cycle, with no guard tripping.
# ROLLBACK is this one line back to {"NIFTY": 1, "SENSEX": 1}; it takes effect
# on the next cron fire, within 5 minutes, because run_ingest.sh re-execs
# Python each cycle and this constant is read at import.
EXPIRY_DEPTH = {"NIFTY": 2, "SENSEX": 2}

# Seconds between sequential option-chain calls. core/dhan_client.py has NO
# proactive spacing -- all 429 handling is reactive, via retry_call and
# is_dhan_429. TD-080 is S1-recurring (S22/S28/S29), so space the calls
# rather than provoke a 429 and lean on the retry.
EXPIRY_CALL_SPACING_S = 3.0


def select_expiries(future_expiries: list[str], depth: int) -> list[str]:
    """W1..W2 then the last expiry of each successive calendar month.

    depth 1 -> [W1]; 2 -> [W1, W2]; 3 -> [W1, W2, M1]; 4 -> [W1, W2, M1, M2].
    `future_expiries` must be sorted ascending. A monthly is the last expiry
    falling within a calendar month. Returns a deduplicated ascending list,
    shorter than `depth` when the vendor offers fewer. ADR-025.
    """
    if depth <= 0 or not future_expiries:
        return []
    picked: list[str] = list(future_expiries[: min(depth, 2)])
    if depth > 2:
        last_of_month: dict[str, str] = {}
        for e in future_expiries:
            last_of_month[e[:7]] = e
        for key in sorted(last_of_month):
            if len(picked) >= depth:
                break
            if last_of_month[key] not in picked:
                picked.append(last_of_month[key])
    return sorted(dict.fromkeys(picked))


UNDERLYING_MAP = {
    "NIFTY": {
        "UnderlyingScrip": 13,
        "UnderlyingSeg": "IDX_I",
        "strike_step": 50,
    },
    "SENSEX": {
        "UnderlyingScrip": 51,
        "UnderlyingSeg": "IDX_I",
        "strike_step": 100,
    },
}


# ── ENH-72 expected-write floors ──────────────────────────────────────────────
# These are FLOORS — minimum row counts below which something is clearly
# broken. They are NOT precise expectations.
#
# Rationale:
#   FULL mode typically returns ~534 (NIFTY) / ~606 (SENSEX) rows per cycle,
#   but natural variation (chain depth, expiry rollover, partial responses)
#   makes a hard 500 threshold produce false contract_met=False rows. We
#   pick 50 as the floor: a chain that returns fewer than 50 rows is
#   broken (Dhan returned almost nothing OR the parser dropped most strikes).
#
#   ATM_ONLY mode uses width_each_side=2 -> 5 strikes × (CE+PE) = 10 rows
#   max in normal conditions. Floor 8 allows for 1 missing CE/PE block in
#   liquid NIFTY/SENSEX chains.
#
#   Trend-based anomaly detection ("FULL was 500 yesterday, 250 today")
#   lives in v_script_execution_health_30m, not here. The contract answers
#   "did the script do its job?", not "is today's count typical?".
EXPECTED_FLOOR = {
    "FULL":     50,
    "ATM_ONLY":  8,
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def to_float(value: Any) -> float | None:
    if value is None:
        return None
    try:
        return float(value)
    except Exception:
        return None


def to_int(value: Any) -> int | None:
    if value is None:
        return None
    try:
        return int(float(value))
    except Exception:
        return None


# S110_SPOT_GUARD (operator approval S110, 2026-12-07 16:40 IST; TD-S110-NEW-1).
# On 2026-12-07 Dhan's option-chain reply carried an underlying price of 0 for SENSEX on five of
# eight calls 15:05-15:30 IST. to_float(0) is 0.0, not None, so the old "last_price, else spot_price"
# took the zero and wrote spot = 0.0 on every leg. Gamma and volatility then failed for SENSEX, and
# v_gex_repriced_flip (which divides by the latest chain spot) raised for BOTH symbols, so NIFTY's
# history row was lost as well. A zero is not a price: NULL is a gap, never a zero (CLAUDE.md).
# Order: chain last_price > 0, else chain spot_price > 0, else the newest 1-minute index bar in
# hist_spot_bars_1m within SPOT_BAR_MAX_AGE_S (or, from 15:30 IST, the same day's 15:29 bar, the last
# traded index minute since 2026-12-07). Otherwise no rows are written and the run exits DATA_ERROR.
# Every run prints which source answered (S70: a source selection logs its source).
SPOT_INSTRUMENT_ID = {
    "NIFTY": "9992f600-51b3-4009-b487-f878692a0bc5",   # same ids as capture_spot_1m_v2.py
    "SENSEX": "73a1390a-30c9-46d6-9d3f-5f03c3f5ad71",
}
# Derivation, written before any run: capture_spot_1m_v2 runs every minute and writes the bar that
# began one minute earlier, a few seconds after the minute. A chain read at hh:mm:05 therefore sees
# a bar about 65 s old, and about 125 s old if one capture was missed. 180 s allows one missed
# capture and refuses two.
SPOT_BAR_MAX_AGE_S = 180
SPOT_CASH_CLOSE_IST = dtime(15, 30)
SPOT_LAST_BAR_IST = dtime(15, 29)
IST = ZoneInfo("Asia/Kolkata")


def positive_or_none(value: float | None) -> float | None:
    return value if (value is not None and value > 0) else None


# S110_OI_GUARD (operator go-ahead 2026-12-15 17:14 IST). On 16-19 Nov 2026 the vendor returned, on scattered SENSEX
# calls, oi equal to previous_oi for nearly the whole book while volume and quotes were live. The ingest stored it
# and every reader of open interest built on it (contamination row SENSEX-CHAIN-OI-PREV-2026-11-16).
# The test: among the legs that have traded today (volume > 0), the share whose oi equals previous_oi.
# Scale, measured 2026-12-15 on the stored vendor replies, 26 Aug-26 Nov 2026, both indices, runs from 09:20 IST
# with at least 20 traded legs: the highest share on any good run was 0.444 (SENSEX 6 Nov; NIFTY 0.308) and all
# 167 stale runs were at 0.8 or above. The limit sits between the two groups.
# Not applied before 09:20 IST: at 09:15 a good reply has not yet moved off the previous close.
OI_STALE_SHARE = 0.70
OI_STALE_MIN_TRADED = 20
OI_STALE_FROM_IST = dtime(9, 20)
OI_STALE_REFETCHES = 2
OI_STALE_REFETCH_WAIT_S = 4.0


def oi_stale_share(rows: list[dict[str, Any]]) -> tuple[float | None, int, int]:
    """(share, traded legs, traded legs with oi = previous_oi). share is None under OI_STALE_MIN_TRADED traded legs."""
    traded = same = 0
    for r in rows:
        raw = r.get("raw") if isinstance(r.get("raw"), dict) else {}
        vol = to_float(raw.get("volume"))
        if vol is None or vol <= 0:
            continue
        traded += 1
        oi, prev = to_float(raw.get("oi")), to_float(raw.get("previous_oi"))
        if oi is not None and prev is not None and oi == prev:
            same += 1
    if traded < OI_STALE_MIN_TRADED:
        return None, traded, same
    return same / traded, traded, same


def oi_guard(rows: list[dict[str, Any]], now_utc: datetime) -> tuple[bool, str]:
    """(stale, what was measured). Never stale when the test cannot be made; the detail says why."""
    if now_utc.astimezone(IST).time() < OI_STALE_FROM_IST:
        return False, "not checked: before 09:20 IST"
    share, traded, same = oi_stale_share(rows)
    if share is None:
        return False, f"not checked: {traded} traded legs (fewer than {OI_STALE_MIN_TRADED})"
    return share >= OI_STALE_SHARE, (f"{same} of {traded} traded legs have oi = previous_oi "
                                     f"(share {share:.3f}, limit {OI_STALE_SHARE})")


def rows_with_fresh_oi(rows, refetch, now, sleep, label: str):
    """(rows, stale, detail). While the reply looks stale it is fetched again, at most OI_STALE_REFETCHES times."""
    stale, detail = oi_guard(rows, now())
    n = 0
    while stale and n < OI_STALE_REFETCHES:
        n += 1
        print(f"S110_OI_GUARD {label}: stale reply ({detail}); refetch {n} of {OI_STALE_REFETCHES}")
        sleep(OI_STALE_REFETCH_WAIT_S)
        rows = refetch()
        stale, detail = oi_guard(rows, now())
    return rows, stale, detail


def fetch_last_spot_bar(symbol: str) -> tuple[datetime, float] | None:
    """Newest hist_spot_bars_1m row for the symbol: (bar_ts as aware UTC, close). None if no row."""
    inst = SPOT_INSTRUMENT_ID.get(symbol.upper())
    if not inst or not SUPABASE_URL or not SUPABASE_KEY:
        return None
    r = requests.get(
        f"{SUPABASE_URL}/rest/v1/hist_spot_bars_1m",
        headers={"apikey": SUPABASE_KEY, "Authorization": f"Bearer {SUPABASE_KEY}"},
        params={"instrument_id": f"eq.{inst}", "select": "bar_ts,close",
                "order": "bar_ts.desc", "limit": "1"},
        timeout=10,
    )
    r.raise_for_status()
    rows = r.json()
    if not rows:
        return None
    # S110 T21b: core.ts_parse handles fraction widths 0-6 on Python 3.10 (bare fromisoformat accepts only 0, 3
    # or 6 digits). An unparseable stamp means no usable bar: return None, so resolve_spot fails closed.
    ts = parse_pg_ts(rows[0]["bar_ts"])
    if ts is None:
        return None
    return ts, rows[0].get("close")


def resolve_spot(data: dict[str, Any], fetch_bar, now_utc: datetime) -> tuple[float | None, str, str]:
    """(spot, source, detail). spot is None when no source gave a positive, fresh price."""
    lp = to_float(data.get("last_price"))
    sp = to_float(data.get("spot_price"))
    if positive_or_none(lp) is not None:
        return lp, "chain.last_price", ""
    if positive_or_none(sp) is not None:
        return sp, "chain.spot_price", f"last_price={lp}"
    head = f"last_price={lp} spot_price={sp}"
    try:
        bar = fetch_bar()
    except Exception as e:
        return None, "none", f"{head} bar_read_error={type(e).__name__}: {str(e)[:120]}"
    if not bar:
        return None, "none", f"{head} bar=none"
    bar_ts, close = bar
    c = positive_or_none(to_float(close))
    age_s = (now_utc - bar_ts).total_seconds()
    now_ist, bar_ist = now_utc.astimezone(IST), bar_ts.astimezone(IST)
    fresh = 0 <= age_s <= SPOT_BAR_MAX_AGE_S
    closing_bar = (now_ist.time() >= SPOT_CASH_CLOSE_IST and bar_ist.date() == now_ist.date()
                   and bar_ist.time().replace(second=0, microsecond=0) == SPOT_LAST_BAR_IST)
    detail = f"{head} bar_ts={bar_ts.isoformat()} bar_age_s={age_s:.0f} bar_close={close}"
    if c is not None and (fresh or closing_bar):
        return c, "hist_spot_bars_1m", detail
    return None, "none", detail


def normalize_mode(mode: str) -> str:
    mode = str(mode or "FULL").strip().upper()
    if mode not in {"FULL", "ATM_ONLY"}:
        raise RuntimeError(f"Unsupported mode: {mode}. Use FULL or ATM_ONLY.")
    return mode


def filter_oc_for_atm_only(
    symbol: str,
    spot: float | None,
    oc: dict[str, Any],
    width_each_side: int = 2,
) -> dict[str, Any]:
    """
    Keep only strikes around ATM.
    width_each_side=2 means:
      ATM-2, ATM-1, ATM, ATM+1, ATM+2
    """
    if spot is None:
        return oc

    strike_keys: list[int] = []
    for strike_key in oc.keys():
        strike_val = to_int(strike_key)
        if strike_val is not None:
            strike_keys.append(strike_val)

    if not strike_keys:
        return oc

    strike_keys = sorted(set(strike_keys))

    atm_strike = min(strike_keys, key=lambda s: abs(s - spot))
    atm_index = strike_keys.index(atm_strike)

    start_index = max(0, atm_index - width_each_side)
    end_index = min(len(strike_keys), atm_index + width_each_side + 1)

    selected_strikes = set(strike_keys[start_index:end_index])

    filtered: dict[str, Any] = {}
    for strike_key, strike_block in oc.items():
        strike_val = to_int(strike_key)
        if strike_val is not None and strike_val in selected_strikes:
            filtered[str(strike_key)] = strike_block

    return filtered


def extract_option_rows(
    symbol: str,
    expiry_date: str,
    snapshot_ts: str,
    run_id: str,
    spot: float | None,
    option_chain_response: dict[str, Any],
    mode: str = "FULL",
) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    data = option_chain_response.get("data")
    if not isinstance(data, dict):
        raise RuntimeError("Option chain response missing dict at key 'data'")

    oc = data.get("oc")
    if not isinstance(oc, dict):
        raise RuntimeError("Option chain response missing dict at key data['oc']")

    mode = normalize_mode(mode)
    if mode == "ATM_ONLY":
        oc = filter_oc_for_atm_only(symbol=symbol, spot=spot, oc=oc, width_each_side=2)

    for strike_key, strike_block in oc.items():
        strike = to_int(strike_key)
        if strike is None:
            continue

        if not isinstance(strike_block, dict):
            continue

        option_key_map = {
            "ce": "CE",
            "pe": "PE",
        }

        for dhan_key, option_type in option_key_map.items():
            option_raw = strike_block.get(dhan_key)
            if not isinstance(option_raw, dict):
                continue

            greeks = option_raw.get("greeks") or {}
            previous_oi = option_raw.get("previous_oi")

            oi = to_int(option_raw.get("oi"))
            oi_change = None
            if oi is not None and previous_oi is not None:
                try:
                    oi_change = int(oi - int(float(previous_oi)))
                except Exception:
                    oi_change = None

            row = {
                "ts": snapshot_ts,
                "symbol": symbol,
                "expiry_date": expiry_date,
                "spot": to_float(spot),
                "strike": strike,
                "option_type": option_type,
                "ltp": to_float(option_raw.get("last_price")),
                "bid": to_float(option_raw.get("top_bid_price")),
                "ask": to_float(option_raw.get("top_ask_price")),
                "oi": oi,
                "oi_change": oi_change,
                "volume": to_int(option_raw.get("volume")),
                "iv": to_float(option_raw.get("implied_volatility")),
                "delta": to_float(greeks.get("delta")),
                "gamma": to_float(greeks.get("gamma")),
                "theta": to_float(greeks.get("theta")),
                "vega": to_float(greeks.get("vega")),
                "raw": option_raw,
                "run_id": run_id,
            }
            rows.append(row)

    return rows


def _is_market_holiday() -> tuple[bool, str]:
    """
    Defense-in-depth holiday check against trading_calendar.

    Returns (is_holiday, today_str_ist).

    The supervisor already calendar-gates the runner, so this is a guard
    against direct manual invocation on a closed day. It MUST fail open:
    if Supabase is unreachable, the script should still run (the runner
    has already done the authoritative gating).
    """
    today_str = str(datetime.now(timezone.utc).astimezone(ZoneInfo("Asia/Kolkata")).date())
    # S90_R08_GATE: delegate to the shared gate (ADR-020). The inline copy below read an
    # ABSENT row as open, which ran the 2026-10-02 frozen ingest. Kept only as a fallback.
    try:
        from core.trading_calendar_gate import is_trading_day
        return (not is_trading_day(today_str), today_str)
    except Exception as e:  # fail-open, as before
        print(f"  [WARN] shared calendar gate unavailable ({e}); inline check", file=sys.stderr)
    if not SUPABASE_URL or not SUPABASE_KEY:
        return (False, today_str)
    try:
        r = requests.get(
            f"{SUPABASE_URL}/rest/v1/trading_calendar",
            headers={
                "apikey": SUPABASE_KEY,
                "Authorization": f"Bearer {SUPABASE_KEY}",
                "Accept": "application/json",
            },
            params={"trade_date": f"eq.{today_str}", "select": "is_open,open_time"},
            timeout=10,
        )
        if r.status_code == 200:
            rows = r.json()
            if rows:
                row = rows[0]
                if (not row.get("is_open", True)) or row.get("open_time") is None:
                    return (True, today_str)
    except Exception as e:
        # Fail open: never block ingest on a calendar-lookup failure.
        print(f"  [WARN] Calendar check failed (proceeding): {e}", file=sys.stderr)
    return (False, today_str)


# S100_SUBSCRIPTION_LAPSED (ruling S100-M): Dhan 806 / DH-902 is a lapsed data plan, not a dead token. Checked
# before the token test because the lapse arrives as HTTP 401 too (2026-10-21 ledger).
import re as _re_s100m
_DHAN_SUBSCRIPTION_RE = _re_s100m.compile(r"(?<![\d.])806(?![\d.])|DH-902|not subscribed", _re_s100m.IGNORECASE)


def is_dhan_subscription_error(msg) -> bool:
    return bool(_DHAN_SUBSCRIPTION_RE.search(str(msg or "")))


def _classify_dhan_error(err: Exception) -> str:
    """
    Map a Dhan-side exception to an ExecutionLog reason.

    401 / 'Unauthorized' / 'token invalid' language -> TOKEN_EXPIRED so
    refresh_dhan_token monitoring fires the right alert. Everything else
    -> DATA_ERROR (generic upstream failure).
    """
    msg = str(err)
    if is_dhan_subscription_error(msg):   # S100_SUBSCRIPTION_LAPSED
        return "SUBSCRIPTION_LAPSED"
    auth_hint = (
        "401" in msg
        or "Unauthorized" in msg
        or "Authentication" in msg
        or ("token" in msg.lower() and "invalid" in msg.lower())
    )
    return "TOKEN_EXPIRED" if auth_hint else "DATA_ERROR"


def ingest_symbol(symbol: str, mode: str, log: ExecutionLog) -> int:
    """
    Run the ingest. Returns exit code (0 on success). All exit paths route
    through `log` so script_execution_log always gets a final row.
    """
    symbol = symbol.upper().strip()
    mode = normalize_mode(mode)

    if symbol not in UNDERLYING_MAP:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"Unsupported symbol: {symbol}. Use NIFTY or SENSEX.",
        )

    underlying = UNDERLYING_MAP[symbol]

    print("=" * 72)
    print("Gamma Engine - Local Python ingest_option_chain")
    print("=" * 72)
    print(f"Symbol: {symbol}")
    print(f"Mode: {mode}")
    print(f"UnderlyingScrip: {underlying['UnderlyingScrip']}")
    print(f"UnderlyingSeg: {underlying['UnderlyingSeg']}")
    print("-" * 72)

    # Construct broker / DB clients. If env vars are missing the constructors
    # tend to raise — classify as DEPENDENCY_MISSING so monitoring distinguishes
    # "the .env is broken" from "the upstream is broken".
    try:
        dhan = DhanClient()
        sb = SupabaseClient()
    except Exception as e:
        return log.exit_with_reason(
            "DEPENDENCY_MISSING",
            exit_code=1,
            error_message=f"Client init failed: {e}",
        )

    # Step 1: expiry list. Token-expiry usually surfaces here first.
    try:
        expiry_resp = retry_call(
            lambda: dhan.get_expiry_list(
                underlying_scrip=underlying["UnderlyingScrip"],
                underlying_seg=underlying["UnderlyingSeg"],
            ),
            attempts=6,
            delay_seconds=15.0,
            backoff_multiplier=1.5,
            retry_predicate=dhan_retry_predicate(),
            label=f"{symbol} get_expiry_list",
        )
    except Exception as e:
        return log.exit_with_reason(
            _classify_dhan_error(e),
            exit_code=1,
            error_message=f"get_expiry_list failed: {e}",
        )

    expiries = expiry_resp.get("data")
    if not isinstance(expiries, list) or not expiries:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"No expiries returned for {symbol}: {str(expiry_resp)[:500]}",
        )

    # Select first FUTURE expiry (today or later), not just first in list.
    # This fixes SENSEX June 4 being expired on June 5+.
    today_ist = datetime.now(ZoneInfo("Asia/Kolkata")).strftime("%Y-%m-%d")
    future_expiries = [str(e) for e in expiries if str(e) >= today_ist]
    
    if not future_expiries:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"No future expiries for {symbol}. Available: {[str(e) for e in expiries[:3]]}",
        )
    
    expiry_date = future_expiries[0]
    print(f"Selected expiry: {expiry_date}")

    # Step 2: option chain.
    try:
        chain_resp = retry_call(
            lambda: dhan.get_option_chain(
                underlying_scrip=underlying["UnderlyingScrip"],
                underlying_seg=underlying["UnderlyingSeg"],
                expiry=expiry_date,
            ),
            attempts=6,
            delay_seconds=15.0,
            backoff_multiplier=1.5,
            retry_predicate=dhan_retry_predicate(),
            label=f"{symbol} get_option_chain",
        )
    except Exception as e:
        return log.exit_with_reason(
            _classify_dhan_error(e),
            exit_code=1,
            error_message=f"get_option_chain failed: {e}",
        )

    data = chain_resp.get("data")
    if not isinstance(data, dict):
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"Option chain response missing data dict: {str(chain_resp)[:500]}",
        )

    # S110_SPOT_GUARD: never a zero or a stale spot; say which source answered.
    spot, spot_source, spot_detail = resolve_spot(
        data, lambda: fetch_last_spot_bar(symbol), datetime.now(timezone.utc))
    print(f"Spot source: {spot_source} spot={spot} {spot_detail}".rstrip())
    if spot is None:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"S110_SPOT_GUARD: no positive spot for {symbol}; nothing written ({spot_detail})",
        )

    snapshot_ts = utc_now_iso()
    run_id = str(uuid.uuid4())
    log.set_run_id(run_id)  # S90_R07_LEDGER: front-expiry run; extra expiries get their own ledger rows (S90_CHILD_RUN)

    # Extract rows. extract_option_rows can raise on malformed 'oc' shape.
    try:
        rows = extract_option_rows(
            symbol=symbol,
            expiry_date=expiry_date,
            snapshot_ts=snapshot_ts,
            run_id=run_id,
            spot=spot,
            option_chain_response=chain_resp,
            mode=mode,
        )
    except Exception as e:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"extract_option_rows failed: {e}",
        )

    if not rows:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"No option rows extracted for {symbol} in mode={mode}",
        )

    # S110_OI_GUARD: a reply whose open interest is the previous day's is fetched again; if it stays stale,
    # nothing is written for this cycle (a gap, never a false book).
    # A refetch is ONE plain call, with no retry ladder: the cycle must still fit the runner's wait, and a
    # refetch that fails leaves a reply already judged stale, so the cycle is refused either way.
    def _refetch_front() -> list[dict[str, Any]]:
        _again = dhan.get_option_chain(
            underlying_scrip=underlying["UnderlyingScrip"],
            underlying_seg=underlying["UnderlyingSeg"],
            expiry=expiry_date,
        )
        return extract_option_rows(symbol=symbol, expiry_date=expiry_date, snapshot_ts=snapshot_ts, run_id=run_id,
                                   spot=spot, option_chain_response=_again, mode=mode)

    try:
        rows, _oi_stale, _oi_detail = rows_with_fresh_oi(
            rows, _refetch_front, lambda: datetime.now(timezone.utc), time.sleep, f"{symbol} {expiry_date}")
    except Exception as e:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"S110_OI_GUARD: refetch failed for {symbol} {expiry_date}; nothing written: {e}",
        )
    print(f"OI guard: {_oi_detail}")
    if _oi_stale or not rows:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=(f"S110_OI_GUARD: stale open interest for {symbol} {expiry_date} after "
                           f"{OI_STALE_REFETCHES} refetches; nothing written ({_oi_detail})"),
        )

    print(f"Extracted rows: {len(rows)}")
    # ── STDOUT API CONTRACT ──────────────────────────────────────────────────
    # Both run_option_snapshot_intraday_runner.py and run_merdian_shadow_runner.py
    # parse the EXACT line "Run ID: <uuid>" to extract run_id for the gamma /
    # volatility steps that follow. See V19 §15 governance rule
    # `stdout_run_id_api_contract`. DO NOT change this prefix without
    # updating BOTH runners' parse logic in the same commit.
    print(f"Run ID: {run_id}")
    print(f"Spot: {spot}")
    print("-" * 72)
    print("Writing rows to Supabase...")

    try:
        inserted = retry_call(
            lambda: sb.insert("option_chain_snapshots", rows),
            attempts=3,
            delay_seconds=5.0,
            backoff_multiplier=1.5,
            label=f"{symbol} insert option_chain_snapshots",
        )
    except Exception as e:
        return log.exit_with_reason(
            "DATA_ERROR",
            exit_code=1,
            error_message=f"Supabase insert failed: {e}",
        )

    # If sb.insert returns a list of inserted rows, prefer that count;
    # otherwise fall back to len(rows) -- the count we ATTEMPTED to write.
    # The original script used 0 in the fallback case which understates writes.
    inserted_count = len(inserted) if isinstance(inserted, list) else len(rows)
    print(f"Inserted rows returned by Supabase: {inserted_count}")

    # ENH-71: record the actual write count. ExecutionLog computes
    # contract_met by comparing this against EXPECTED_FLOOR[mode].
    log.record_write("option_chain_snapshots", inserted_count)

    # S80 / ADR-025 -- extra forward expiries, appended after W1 is committed.
    _depth = EXPIRY_DEPTH.get(symbol.upper(), 1)
    if _depth > 1:
        import time as _time
        _sorted = sorted({str(e) for e in future_expiries})
        if _sorted and _sorted[0] != str(future_expiries[0]):
            print(
                f"WARN: vendor expiry list NOT sorted -- "
                f"raw[0]={future_expiries[0]} sorted[0]={_sorted[0]}"
            )
        _extra = [e for e in select_expiries(_sorted, _depth) if e != expiry_date]
        print(f"S80 extra expiries (depth={_depth}): {_extra}")
        _captured: list[str] = []
        _failed: list[str] = []
        _extra_rows = 0
        for _ed in _extra:
            _time.sleep(EXPIRY_CALL_SPACING_S)
            try:
                _resp = retry_call(
                    lambda ed=_ed: dhan.get_option_chain(
                        underlying_scrip=underlying["UnderlyingScrip"],
                        underlying_seg=underlying["UnderlyingSeg"],
                        expiry=ed,
                    ),
                    attempts=6,
                    delay_seconds=15.0,
                    backoff_multiplier=1.5,
                    retry_predicate=dhan_retry_predicate(),
                    label=f"{symbol} get_option_chain {_ed}",
                )
                _rid = str(uuid.uuid4())
                _rows = extract_option_rows(
                    symbol=symbol,
                    expiry_date=_ed,
                    snapshot_ts=snapshot_ts,
                    run_id=_rid,
                    spot=spot,
                    option_chain_response=_resp,
                    mode=mode,
                )
                if not _rows:
                    print(f"  {_ed}: 0 rows -- skipped")
                    _failed.append(_ed)
                    log_child_run("ingest_option_chain_local.py", symbol, _rid, "option_chain_snapshots", 0,
                                  notes=f"extra expiry {_ed}; parent {log.invocation_id}",
                                  error="0 rows extracted")  # S90_CHILD_RUN
                    continue
                # S110_OI_GUARD: the same test for each extra expiry; a stale leg is skipped, not stored.
                _rows, _x_stale, _x_detail = rows_with_fresh_oi(
                    _rows,
                    lambda ed=_ed, rid=_rid: extract_option_rows(
                        symbol=symbol, expiry_date=ed, snapshot_ts=snapshot_ts, run_id=rid, spot=spot,
                        option_chain_response=dhan.get_option_chain(
                            underlying_scrip=underlying["UnderlyingScrip"],
                            underlying_seg=underlying["UnderlyingSeg"],
                            expiry=ed,
                        ),
                        mode=mode),
                    lambda: datetime.now(timezone.utc), time.sleep, f"{symbol} {_ed}")
                print(f"  {_ed}: OI guard: {_x_detail}")
                if _x_stale or not _rows:
                    print(f"  {_ed}: S110_OI_GUARD stale open interest -- skipped")
                    _failed.append(_ed)
                    log_child_run("ingest_option_chain_local.py", symbol, _rid, "option_chain_snapshots", 0,
                                  notes=f"extra expiry {_ed}; parent {log.invocation_id}",
                                  error=f"S110_OI_GUARD: stale open interest ({_x_detail})")
                    continue
                retry_call(
                    lambda r=_rows: sb.insert("option_chain_snapshots", r),
                    attempts=3,
                    delay_seconds=5.0,
                    backoff_multiplier=1.5,
                    label=f"{symbol} insert extra expiry {_ed}",
                )
                _captured.append(_ed)
                _extra_rows += len(_rows)
                print(f"  {_ed}: run_id={_rid} rows={len(_rows)} OK")
                # S90_CHILD_RUN: the leg's run_id gets its own ledger row (provenance, ADR-031 D3a)
                log_child_run("ingest_option_chain_local.py", symbol, _rid, "option_chain_snapshots", len(_rows),
                              notes=f"extra expiry {_ed}; parent {log.invocation_id}")
            except Exception as _e:
                print(f"  {_ed}: FAILED {type(_e).__name__}: {_e}")
                _failed.append(_ed)
        print(
            f"S80 extra expiries captured={_captured} "
            f"failed={_failed} rows={_extra_rows}"
        )

    print("INGEST OPTION CHAIN COMPLETED")
    return log.complete()


def main() -> int:
    if len(sys.argv) < 2:
        # Usage error -- no log row written. ExecutionLog requires a script
        # contract (symbol, mode, expected_writes) and we have no symbol yet.
        # Operators see the usage message immediately on stderr.
        print(
            "Usage: python .\\ingest_option_chain_local.py SYMBOL [FULL|ATM_ONLY]",
            file=sys.stderr,
        )
        return 2

    symbol_arg = sys.argv[1].upper().strip()
    mode_arg = sys.argv[2] if len(sys.argv) >= 3 else "FULL"

    # Normalise mode early so we can pick the right contract floor.
    try:
        mode = normalize_mode(mode_arg)
    except Exception as e:
        print(f"[ERROR] {e}", file=sys.stderr)
        return 2

    # ── ENH-72 write-contract declaration ────────────────────────────────────
    # One invocation = one symbol = one mode. expected_writes is the FLOOR;
    # see EXPECTED_FLOOR comment for the rationale on why this is not the
    # typical row count. notes carries mode/floor for dashboard filtering.
    log = ExecutionLog(
        script_name="ingest_option_chain_local.py",
        expected_writes={"option_chain_snapshots": EXPECTED_FLOOR[mode]},
        symbol=symbol_arg,
        notes=f"mode={mode} floor={EXPECTED_FLOOR[mode]}",
        product_relation="option_chain_snapshots",  # S90_R07_LEDGER
    )

    # Defense-in-depth holiday gate. The supervisor already calendar-gates
    # the runner, but operators may invoke this script directly for tests.
    # On a real holiday this exits cleanly. On a trading day where the
    # calendar is misconfigured, contract_met=False surfaces the bug.
    is_holiday, today_str = _is_market_holiday()
    if is_holiday:
        print(f"[{today_str}] Market holiday — ingest_option_chain exiting cleanly.")
        return log.exit_with_reason(
            "HOLIDAY_GATE",
            notes=f"trading_calendar says closed for {today_str}",
        )

    return ingest_symbol(symbol_arg, mode_arg, log)


if __name__ == "__main__":
    sys.exit(main())
