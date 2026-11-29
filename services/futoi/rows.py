"""The minute grid and the block-to-row mapping (plan sections 6.1, 6.3)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from functools import lru_cache

GRID_SECOND = 30
_IST_OFFSET = timedelta(hours=5, minutes=30)
SOURCE = "dhan:/v2/marketfeed/quote"


def _to_utc_iso(naive_ist_dt):
    utc_dt = (naive_ist_dt - _IST_OFFSET).replace(tzinfo=timezone.utc)
    return utc_dt.isoformat()


@lru_cache(maxsize=8)
def _compute_grid_cached(day_iso):
    base = datetime.strptime(day_iso, "%Y-%m-%d")
    start = base.replace(hour=9, minute=15)
    end = base.replace(hour=15, minute=30)
    points = []
    cur = start
    while cur <= end:
        points.append((cur.strftime("%H:%M"), _to_utc_iso(cur)))
        cur += timedelta(minutes=1)
    extra = base.replace(hour=15, minute=40)
    points.append((extra.strftime("%H:%M"), _to_utc_iso(extra)))
    return tuple(points)


def compute_grid(day_iso):
    """[(grid_point "HH:MM", ts_utc_iso), ...] -- 377 entries, pure function of day_iso alone."""
    return list(_compute_grid_cached(day_iso))


def block_to_row(block, symbol, expiry_date, expiry_rank, security_id, lot_size, day_iso,
                  grid_point, captured_at_utc_iso):
    """Derives `ts` itself (IST minute start -> true UTC) from day_iso+grid_point, independently of
    compute_grid's own derivation elsewhere (plan section 6.3 / TS-IST-AS-UTC)."""
    grid = dict(compute_grid(day_iso))
    ts = grid.get(grid_point)

    def g(key):
        v = block.get(key)
        if v is None or v == "":
            return None
        return v

    return {
        "symbol": symbol,
        "expiry_date": expiry_date,
        "ts": ts,
        "expiry_rank": expiry_rank,
        "security_id": security_id,
        "lot_size": lot_size,
        "ltp": g("last_price"),
        "oi": g("oi"),
        "volume": g("volume"),
        "last_trade_time_raw": g("last_trade_time"),
        "captured_at": captured_at_utc_iso,
        "source": SOURCE,
    }
