# pk: lane=engine; git=meridian-engine:fetch_india_vix_dhan.py
"""India VIX from Dhan (S109, 2026-12-04). Replaces the NSE website fetch, which NSE began refusing
(403 at www.nseindia.in) on 2026-12-04.

Instrument: dhan_scripmaster row read 2026-12-04: EXCH_ID NSE, SEGMENT I, SECURITY_ID 21, INDIA VIX, INDEX.
Call: POST /v2/marketfeed/ohlc {"IDX_I": [21]} through core.dhan_client.DhanClient (one call per run).
Returns the same keys fetch_india_vix() returns: india_vix, vix_change, vix_regime, raw_vix_row.
vix_change = last_price - ohlc.close, where ohlc.close is the previous session's close (probed after the
open on 2026-12-04); None when no positive close comes back. Raises on anything else, so the caller's
stored-value fallback takes over.
"""
from typing import Any, Dict

from fetch_india_vix import classify_vix

INDIA_VIX_SECURITY_ID = 21
DHAN_SEGMENT = "IDX_I"


def parse_dhan_vix(resp: Dict[str, Any]) -> Dict[str, Any]:
    if not isinstance(resp, dict) or resp.get("status") != "success":
        raise RuntimeError(f"Dhan VIX: status is not success: {str(resp)[:200]}")
    try:
        row = resp["data"][DHAN_SEGMENT][str(INDIA_VIX_SECURITY_ID)]
        india_vix = float(row["last_price"])
    except (KeyError, TypeError, ValueError) as exc:
        raise RuntimeError(f"Dhan VIX: no last_price for security {INDIA_VIX_SECURITY_ID}: {exc!r}")
    if not (1.0 <= india_vix <= 150.0):
        raise RuntimeError(f"Dhan VIX: last_price {india_vix} outside 1..150")
    vix_change = None
    try:
        prev_close = float((row.get("ohlc") or {}).get("close") or 0)
    except (TypeError, ValueError):
        prev_close = 0.0
    if prev_close > 0:
        vix_change = round(india_vix - prev_close, 4)
    return {
        "india_vix": india_vix,
        "vix_change": vix_change,
        "vix_regime": classify_vix(india_vix),
        "raw_vix_row": {"source": "dhan_marketfeed_ohlc", "security_id": INDIA_VIX_SECURITY_ID, **row},
    }


def fetch_india_vix_dhan() -> Dict[str, Any]:
    from core.dhan_client import DhanClient  # imported at use: the caller has loaded .env by now
    resp = DhanClient()._post("/v2/marketfeed/ohlc", {DHAN_SEGMENT: [INDIA_VIX_SECURITY_ID]})
    return parse_dhan_vix(resp)


if __name__ == "__main__":
    import pathlib
    from dotenv import load_dotenv
    load_dotenv(str(pathlib.Path(__file__).resolve().with_name(".env")))
    out = fetch_india_vix_dhan()
    print("Dhan India VIX fetch OK")
    print({k: out[k] for k in ("india_vix", "vix_change", "vix_regime")})
