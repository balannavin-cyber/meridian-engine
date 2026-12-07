"""The minute grid and the block-to-row mapping (plan sections 6.1, 6.3; G2f: SEBI circular dated
2026-10-15, para 4.2.4, in force 2026-12-07 -- index derivatives trade to 15:45 IST on all days; on
an index's own expiry day its contracts stop at 15:30 IST, while every other contract (a different
expiry, or a different index) keeps trading to 15:45)."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from functools import lru_cache

GRID_SECOND = 30
_IST_OFFSET = timedelta(hours=5, minutes=30)
SOURCE = "dhan:/v2/marketfeed/quote"

# Belief (SEBI circular 2026-10-15 para 4.2.4, in force 2026-12-07): the union session, every
# index derivative, every day -- close at 15:45, one post-close capture point at 15:55.
SESSION_END = "15:45"
POST_CLOSE_POINT = "15:55"
# Belief (same circular, same paragraph): on the IST trading day an index's OWN contracts expire,
# THOSE contracts (only) stop trading at 15:30, with their own post-close capture point at 15:40 --
# a different index, or a later-dated contract of the SAME index, is unaffected and keeps the
# SESSION_END/POST_CLOSE_POINT schedule above.
EXPIRY_SESSION_END = "15:30"
EXPIRY_POST_CLOSE_POINT = "15:40"


def _to_utc_iso(naive_ist_dt):
    utc_dt = (naive_ist_dt - _IST_OFFSET).replace(tzinfo=timezone.utc)
    return utc_dt.isoformat()


def _hhmm(base, hhmm):
    hh, mm = hhmm.split(":")
    return base.replace(hour=int(hh), minute=int(mm))


@lru_cache(maxsize=8)
def _compute_grid_cached(day_iso):
    base = datetime.strptime(day_iso, "%Y-%m-%d")
    start = base.replace(hour=9, minute=15)
    end = _hhmm(base, SESSION_END)
    points = []
    cur = start
    while cur <= end:
        points.append((cur.strftime("%H:%M"), _to_utc_iso(cur)))
        cur += timedelta(minutes=1)
    extra = _hhmm(base, POST_CLOSE_POINT)
    points.append((extra.strftime("%H:%M"), _to_utc_iso(extra)))
    return tuple(points)


def compute_grid(day_iso):
    """[(grid_point "HH:MM", ts_utc_iso), ...] -- the UNION grid, 392 entries (09:15..15:45
    inclusive, plus 15:55), identical every day and for every contract: a pure function of day_iso
    alone. Which of these points a given CONTRACT is actually scheduled at is a separate question
    -- see is_scheduled()."""
    return list(_compute_grid_cached(day_iso))


def is_scheduled(grid_point, expiring_today):
    """True if a contract is captured at this grid point (SEBI circular 2026-10-15 para 4.2.4): a
    contract expiring on the IST trading day this grid belongs to stops at EXPIRY_SESSION_END
    (15:30) plus its own post-close point (15:40, EXPIRY_POST_CLOSE_POINT); every other contract
    runs the full union session to SESSION_END (15:45) plus POST_CLOSE_POINT (15:55). Grid points
    are "HH:MM" strings, zero-padded, so lexical order equals time-of-day order."""
    if expiring_today:
        return grid_point <= EXPIRY_SESSION_END or grid_point == EXPIRY_POST_CLOSE_POINT
    return grid_point <= SESSION_END or grid_point == POST_CLOSE_POINT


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
