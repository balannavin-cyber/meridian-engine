-- FOI E4: public.futures_oi_eod, role futoi_eod_w, two data_contracts rows.
-- Engine review 2026-12-08 (S110): approved with changes 1-5; this text carries them.
-- Operator action, Supabase SQL editor, as postgres, ONE execution. Password is NOT here (box step, SCRAM verifier).

BEGIN;

DO $v$ BEGIN
  IF current_user <> 'postgres' THEN
    RAISE EXCEPTION 'futoi eod: apply as postgres, not %', current_user;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'merdian_ro') THEN
    RAISE EXCEPTION 'futoi eod: role merdian_ro does not exist';
  END IF;
END $v$;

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

-- Change 2: attributes in full; VALID UNTIL as for tape_w (12 months).
CREATE ROLE futoi_eod_w LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS
    CONNECTION LIMIT 1 VALID UNTIL '2027-12-08';
ALTER ROLE futoi_eod_w SET statement_timeout = '30s';
ALTER ROLE futoi_eod_w SET idle_in_transaction_session_timeout = '10s';

-- Change 1: revoke by name from all three, before any grant.
REVOKE ALL ON public.futures_oi_eod FROM PUBLIC, anon, authenticated;

GRANT USAGE ON SCHEMA public TO futoi_eod_w;
GRANT SELECT, INSERT, UPDATE ON public.futures_oi_eod TO futoi_eod_w;   -- change 4: no DELETE
GRANT SELECT ON public.futures_oi_eod TO merdian_ro;
GRANT SELECT ON public.futures_oi_eod TO service_role;                    -- the contract runner reads with the service key

ALTER TABLE public.futures_oi_eod ENABLE ROW LEVEL SECURITY;

CREATE POLICY futoi_eod_w_insert ON public.futures_oi_eod FOR INSERT TO futoi_eod_w
    WITH CHECK (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
-- Change 3: USING bounded as well as WITH CHECK.
CREATE POLICY futoi_eod_w_update ON public.futures_oi_eod FOR UPDATE TO futoi_eod_w
    USING      (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date)
    WITH CHECK (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
CREATE POLICY futoi_eod_w_select ON public.futures_oi_eod FOR SELECT TO futoi_eod_w USING (true);
CREATE POLICY merdian_ro_select ON public.futures_oi_eod FOR SELECT TO merdian_ro USING (true);

COMMENT ON TABLE public.futures_oi_eod IS
'FOI E4. Official end-of-day OI per index-futures contract, from the exchange UDiFF bhavcopy (NSE for NIFTY, BSE for SENSEX). One row per contract per trading day. Writer: services/futoi eod loader as futoi_eod_w (past days allowed, no future dates, no DELETE). The day-to-day reference for futures OI; live intraday OI (futures_oi_1m) is not interchangeable with it (claude/futoi/futoi_close_oi_check_record_v2_2026-12-08.md). Operator-only: the board reads it only through its view.';
COMMENT ON COLUMN public.futures_oi_eod.oi_units IS 'OpnIntrst as published, in index units. Contracts = oi_units / lot_size.';
COMMENT ON COLUMN public.futures_oi_eod.ttl_trdg_vol_raw IS 'TtlTradgVol as published. NSE appears to be contracts; BSE not established. Stored, not displayed.';
COMMENT ON COLUMN public.futures_oi_eod.source_sha256 IS 'sha256 of the downloaded file (the zip for NSE, the CSV for BSE). A re-load of a corrected file updates the row and this hash.';

-- Engine 2.1: daily contracts. A missed load shows as MISSING on the morning of D+1; the loader's exit 2 is the same-evening signal.
INSERT INTO public.data_contracts
 (product, relation_name, scope_symbol, scope_col, time_col, grain, cadence_min, freshness_sla_min,
  expected_per_cycle, movement_cols, movement_window_cycles, calendar, tier, writer, owner, access_rls,
  change_reason, session_end_ist)
VALUES
 ('futures_oi_eod:NIFTY', 'futures_oi_eod', 'NIFTY', 'symbol', 'trade_date',
  ARRAY['trade_date','symbol','expiry_date'], 1440, 1440,
  '{"rows": [2, 3]}'::jsonb, '{}'::text[], 1, 'NSE_FO', 3,
  'services/futoi (cli eod, role futoi_eod_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI E4 seed 2026-12-08: official end-of-day OI from the NSE UDiFF bhavcopy, one row per NIFTY futures contract per trading day; 2-3 contracts live; daily, one trading day allowed (engine review 2.1). A missed load on day D shows as MISSING on the morning of D+1, not on the evening of D: the loader''s exit 2 with a ledger row is the same-evening signal.',
  NULL),
 ('futures_oi_eod:SENSEX', 'futures_oi_eod', 'SENSEX', 'symbol', 'trade_date',
  ARRAY['trade_date','symbol','expiry_date'], 1440, 1440,
  '{"rows": [2, 3]}'::jsonb, '{}'::text[], 1, 'BSE_FO', 3,
  'services/futoi (cli eod, role futoi_eod_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI E4 seed 2026-12-08: as futures_oi_eod:NIFTY, from the BSE UDiFF bhavcopy (SENSEX only, not SENSEX50). SENSEX lot size differs between contracts (20 and 25).',
  NULL)
ON CONFLICT (product) DO UPDATE SET
  relation_name = EXCLUDED.relation_name, scope_symbol = EXCLUDED.scope_symbol, scope_col = EXCLUDED.scope_col,
  time_col = EXCLUDED.time_col, grain = EXCLUDED.grain, cadence_min = EXCLUDED.cadence_min,
  freshness_sla_min = EXCLUDED.freshness_sla_min, expected_per_cycle = EXCLUDED.expected_per_cycle,
  movement_cols = EXCLUDED.movement_cols, movement_window_cycles = EXCLUDED.movement_window_cycles,
  calendar = EXCLUDED.calendar, tier = EXCLUDED.tier, writer = EXCLUDED.writer, owner = EXCLUDED.owner,
  access_rls = EXCLUDED.access_rls, session_end_ist = EXCLUDED.session_end_ist,
  valid_from = now(), valid_to = NULL,
  change_reason = EXCLUDED.change_reason || ' | re-applied after a rollback';

COMMIT;
