# E4: official end-of-day futures OI loader — design and DDL (DRAFT for engine review)

**Date:** 2026-12-08 · **Lane:** FOI · **Status:** DRAFT. Engine review needed for the DDL, the role and the contract row; the operator applies. Build after review, outside 08:30–15:45 IST.

**Why.** Live intraday OI for the NIFTY near month drifts upward during the day and is reset to the official figure overnight. Day-to-day OI must therefore come from the exchanges' official end-of-day files (`claude/futoi/futoi_close_oi_check_record_v2_2026-12-08.md`). The files also cover the 30 Oct – 27 Nov hole, for which no minute data exists from any source.

## 1. Sources

| Exchange | File | Published | Rows used |
|---|---|---|---|
| NSE | `BhavCopy_NSE_FO_0_0_0_<YYYYMMDD>_F_0000.csv.zip` from `nsearchives.nseindia.com/content/fo/` | about 15:30–16:00 IST (to be measured from the box) | `FinInstrmTp = IDF` and `TckrSymb = NIFTY` |
| BSE | `BhavCopy_BSE_FO_0_0_0_<YYYYMMDD>_F_0000.CSV`; download URL to be confirmed by the probe | after 16:45 IST | `FinInstrmTp = IDF` and `TckrSymb = SENSEX` (not SENSEX50) |

The UDiFF columns used are `TradDt, TckrSymb, XpryDt, FininstrmActlXpryDt, FinInstrmId, OpnIntrst, ChngInOpnIntrst, ClsPric, LastPric, SttlmPric, UndrlygPric, TtlTradgVol, NewBrdLotQty`.

**Measured on 30 Nov – 3 Dec:**
- `OpnIntrst` is in **index units**; it divides exactly by `NewBrdLotQty`.
- NSE `TtlTradgVol` appears to be in **contracts**: 58,840 for NIFTY DEC on 30 Nov, against the old-format file's `TRD_NO_CON` of 55,684 on 3 Dec. Not established for BSE, so the volume is stored raw.

## 2. DDL (proposed)

```sql
BEGIN;

CREATE TABLE public.futures_oi_eod (
    trade_date        date          NOT NULL,
    exchange          text          NOT NULL CHECK (exchange IN ('NSE','BSE')),
    symbol            text          NOT NULL CHECK (symbol IN ('NIFTY','SENSEX')),
    expiry_date       date          NOT NULL,
    actual_expiry     date,
    instrument_id     bigint,
    lot_size          integer       NOT NULL CHECK (lot_size > 0),
    oi_units          bigint        NOT NULL CHECK (oi_units >= 0),
    oi_change_units   bigint,
    close_price       numeric(14,4),
    last_price        numeric(14,4),
    settle_price      numeric(14,4),
    underlying_price  numeric(14,4),
    ttl_trdg_vol_raw  bigint,
    source_file       text          NOT NULL,
    source_sha256     text          NOT NULL,
    loaded_at         timestamptz   NOT NULL DEFAULT now(),
    CONSTRAINT futures_oi_eod_pk PRIMARY KEY (trade_date, symbol, expiry_date),
    CONSTRAINT futures_oi_eod_exch_ck CHECK ((symbol = 'NIFTY' AND exchange = 'NSE') OR (symbol = 'SENSEX' AND exchange = 'BSE'))
);

CREATE ROLE futoi_eod_w LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION CONNECTION LIMIT 1;
ALTER ROLE futoi_eod_w SET statement_timeout = '30s';
ALTER ROLE futoi_eod_w SET idle_in_transaction_session_timeout = '10s';

GRANT USAGE ON SCHEMA public TO futoi_eod_w;
GRANT SELECT, INSERT, UPDATE ON public.futures_oi_eod TO futoi_eod_w;
GRANT SELECT ON public.futures_oi_eod TO merdian_ro;
GRANT SELECT ON public.futures_oi_eod TO service_role;
REVOKE ALL ON public.futures_oi_eod FROM anon, authenticated;

ALTER TABLE public.futures_oi_eod ENABLE ROW LEVEL SECURITY;

-- Past days allowed (historical load and corrected files); no future dates.
CREATE POLICY futoi_eod_w_insert ON public.futures_oi_eod FOR INSERT TO futoi_eod_w
    WITH CHECK (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
CREATE POLICY futoi_eod_w_update ON public.futures_oi_eod FOR UPDATE TO futoi_eod_w
    USING (true) WITH CHECK (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
CREATE POLICY futoi_eod_w_select ON public.futures_oi_eod FOR SELECT TO futoi_eod_w USING (true);
CREATE POLICY merdian_ro_select ON public.futures_oi_eod FOR SELECT TO merdian_ro USING (true);

COMMENT ON TABLE public.futures_oi_eod IS
'FOI E4. Official end-of-day OI per index-futures contract, from the exchange UDiFF bhavcopy (NSE for NIFTY, BSE for SENSEX). One row per contract per trading day. Writer: services/futoi eod loader as futoi_eod_w (past days allowed, no future dates). The day-to-day reference for futures OI; live intraday OI (futures_oi_1m) is not interchangeable with it (claude/futoi/futoi_close_oi_check_record_v2_2026-12-08.md). Operator-only.';
COMMENT ON COLUMN public.futures_oi_eod.oi_units IS 'OpnIntrst as published, in index units. Contracts = oi_units / lot_size.';
COMMENT ON COLUMN public.futures_oi_eod.ttl_trdg_vol_raw IS 'TtlTradgVol as published. NSE appears to be contracts; BSE not established. Not for display until established.';
COMMENT ON COLUMN public.futures_oi_eod.source_sha256 IS 'sha256 of the downloaded file (the zip for NSE, the CSV for BSE); a re-load of a corrected file updates the row and this hash.';

COMMIT;
```

The rollback file drops the policies, the table and the role, in that order.

**For the engine to decide:**
- **The data contract.** This is a daily product keyed by a `date`, not a `timestamptz`. Can the checker contract it? If yes, the proposed values are: product `futures_oi_eod:NIFTY` and `:SENSEX`; expected 3 rows a day, 2 when the scrip master holds 2; freshness by 19:00 IST on trading days.
- **Whether `tape_ro` gets `SELECT` here or only on the board view** (operator ruling (c): the view only).

## 3. Loader

- **Code:** `services/futoi/eod.py` and a `cli eod` subcommand.
  - `cli eod --date YYYY-MM-DD` loads one day.
  - `cli eod --from D1 --to D2` loads a range, paced at one download every 3 s.
- **For each exchange:**
  1. Download with a browser user agent.
  2. Hash the file.
  3. Parse the IDF rows for the one symbol.
  4. Upsert through psql as `futoi_eod_w`. The DSN is in `~/.futoi_eod_w_env` (mode 600). The same URL-decoding applies as in hotfix 1.
- **Refusals (exit 2, with a ledger row):**
  - a missing file on a trading day after the retry window;
  - zero IDF rows for the symbol;
  - a column-set mismatch with the expected UDiFF header;
  - an `OpnIntrst` that is not a multiple of `NewBrdLotQty`.
- **Holidays:** the trading-calendar gate returns no-op on non-trading days.
- **Schedule:** a systemd timer Mon–Fri at **17:15 IST**, with retries every 15 minutes until 20:00. Exit 0 once both exchanges have loaded.
- **Historical load:** one run from **2026-09-01** to the day before go-live. That covers the hole and more than 20 sessions of history before it; the operator can extend it. NSE files are about 6.5 MB each, so roughly 70 trading days is about 450 MB of download, done once outside market hours.
- **Tests:**
  - Fixtures built from the real header, with the 2 Dec values as exact expectations: NIFTY DEC `OpnIntrst` 12,039,365, JAN 1,110,720, FEB 205,465; SENSEX DEC 37,640, JAN 3,675, FEB 100.
  - Guards for every refusal.
  - No network, DB or `.env` access in tests.
  - Mutants in the existing harness.

## 4. Checks after go-live

- **Daily,** our 15:55 live row against the official row: recorded as a gap, not a verdict.
- **The first week:** NSE and BSE publication times measured from the loader's ledger, so the timer time can be tuned.

## 5. Not in E4

- **The board view.** It comes after E4, reads `futures_oi_1m` (intraday) and `futures_oi_eod` (day-to-day), and per operator rulings (a)–(c) of 8 Dec is a SQL view granted to `tape_ro` only.
- **The Fyers minute backfill** (E5). It waits on the live-contract probe.
