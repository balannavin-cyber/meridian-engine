"""public.futures_oi_1m schema as data (plan section 7.1). dbwrite.py and runner.py both read these
constants so the column list and types have exactly one source. The approved, engine-owned DDL is
sql/2026-11-30_futoi_futures_oi_1m.sql (commit 1a91342) -- this module is hand-written to agree with
it, never generated from it and never the other way around. It holds only the table name, the
column list/types/nullability and the PK constraint name (what dbwrite.py needs to render INSERT ...
ON CONFLICT text and what runner.py needs for the CSV header); it does NOT hold and is not a source
for the CHECK constraints, COMMENTs, RLS policies, grants, the role, or the data_contracts rows --
those live only in the approved SQL file. Every column name/type/nullability here must stay in sync
with that file; see docs/research/futoi/stage1/g2_frozen_file_changes.md ("ddl.py") for the
item-by-item comparison."""
from __future__ import annotations

TABLE = "public.futures_oi_1m"

COLUMNS = (
    "symbol", "expiry_date", "ts", "expiry_rank", "security_id", "lot_size",
    "ltp", "oi", "volume", "last_trade_time_raw", "captured_at", "source",
)

COLUMN_TYPES = {
    "symbol": "text",
    "expiry_date": "date",
    "ts": "timestamptz",
    "expiry_rank": "smallint",
    "security_id": "bigint",
    "lot_size": "integer",
    "ltp": "numeric",
    "oi": "bigint",
    "volume": "bigint",
    "last_trade_time_raw": "text",
    "captured_at": "timestamptz",
    "source": "text",
}

# Columns that are NOT NULL in the table DDL (section 7.1). ltp/oi/volume/last_trade_time_raw are the
# only nullable columns (plan section 6.3, F6: absent key -> NULL, never 0).
NOT_NULL = {
    "symbol", "expiry_date", "ts", "expiry_rank", "security_id", "lot_size", "captured_at", "source",
}

CONFLICT_CONSTRAINT = "futures_oi_1m_pk"
CONFLICT_KEY_COLUMNS = ("symbol", "expiry_date", "ts")
