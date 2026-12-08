"""public.futures_oi_eod schema as data (E4). The table, the role futoi_eod_w, and the two
data_contracts rows were applied directly by the operator (no sql/ file in this build) -- this
module is hand-written to agree with that applied DDL, the same relationship ddl.py has to
sql/2026-11-30_futoi_futures_oi_1m.sql. It holds only the column list/types and the upsert
conflict-key columns; the ON CONFLICT here is the COLUMN-LIST form (E4 item 1: "ON CONFLICT
(trade_date, symbol, expiry_date)"), not a named constraint, so this module never needs to know
the constraint's name.

ttl_trdg_vol_raw is BIGINT in the applied table (E4 hotfix, 2026-12-08 first real run: the
generator cast it ::text, which is what psql 42804'd on -- "_raw" names the loader's OWN
contract, never re-parsing a vendor count through Python, not the column's SQL type). Passed
through as the vendor's own digit string; never re-validated by this loader beyond what a plain
::bigint cast enforces at write time.
"""
from __future__ import annotations

TABLE = "public.futures_oi_eod"

COLUMNS = (
    "trade_date", "symbol", "exchange", "expiry_date", "actual_expiry", "instrument_id",
    "lot_size", "oi_units", "oi_change_units", "close_price", "last_price", "settle_price",
    "underlying_price", "ttl_trdg_vol_raw", "source_file", "source_sha256",
)

COLUMN_TYPES = {
    "trade_date": "date",
    "symbol": "text",
    "exchange": "text",
    "expiry_date": "date",
    "actual_expiry": "date",
    "instrument_id": "bigint",
    "lot_size": "integer",
    "oi_units": "bigint",
    "oi_change_units": "bigint",
    "close_price": "numeric",
    "last_price": "numeric",
    "settle_price": "numeric",
    "underlying_price": "numeric",
    "ttl_trdg_vol_raw": "bigint",
    "source_file": "text",
    "source_sha256": "text",
}

NOT_NULL = {
    "trade_date", "symbol", "exchange", "expiry_date", "instrument_id", "lot_size",
    "oi_units", "source_file", "source_sha256",
}

CONFLICT_KEY_COLUMNS = ("trade_date", "symbol", "expiry_date")
