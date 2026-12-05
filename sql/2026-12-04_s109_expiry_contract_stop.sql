-- pk: lane=engine; git=meridian-engine:sql/2026-12-04_s109_expiry_contract_stop.sql
-- S109 (engine), DRAFT for the operator's review. Hand-off H1-A, ruling R1-29 item 2 (expiry lane, 2026-12-04).
-- Reference data: when an EXPIRING index derivative contract stops trading on its expiry day,
-- when NON-expiring index contracts close, and what the expiry settlement price is based on.
-- NOT the market close: trading_calendar.close is a different fact and stays where it is.
-- Apply as postgres in the SQL editor, ONE STATEMENT PER RUN, in the order below, on scratch first.
-- Rollback: sql/2026-12-04_s109_expiry_contract_stop_ROLLBACK.sql (one DROP TABLE; nothing reads the table yet).

-- 1. Preflight (refuses the wrong role; a table created by supabase_admin comes up with anon privileges, TD-S108-NEW-5)
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN
    RAISE EXCEPTION 'expiry_contract_stop: apply as postgres, not %', current_user;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'merdian_ro') THEN
    RAISE EXCEPTION 'expiry_contract_stop: role merdian_ro does not exist';
  END IF;
  IF to_regclass('public.expiry_contract_stop') IS NOT NULL THEN
    RAISE EXCEPTION 'expiry_contract_stop: table already exists; nothing to do';
  END IF;
END $v$;

-- 2. Table
CREATE TABLE public.expiry_contract_stop (
    exchange               text    NOT NULL,
    valid_from             date    NOT NULL,
    valid_to               date,
    stop_time_ist          time    NOT NULL,
    nonexpiring_close_ist  time    NOT NULL,
    settlement_basis       text    NOT NULL,
    source                 text    NOT NULL,
    exchange_notice_read   boolean NOT NULL DEFAULT false,
    note                   text,
    created_at             timestamptz NOT NULL DEFAULT now(),
    CONSTRAINT expiry_contract_stop_pk PRIMARY KEY (exchange, valid_from),
    CONSTRAINT expiry_contract_stop_exchange_ck CHECK (exchange IN ('NSE', 'BSE')),
    CONSTRAINT expiry_contract_stop_range_ck CHECK (valid_to IS NULL OR valid_to >= valid_from),
    CONSTRAINT expiry_contract_stop_order_ck CHECK (nonexpiring_close_ist >= stop_time_ist),
    CONSTRAINT expiry_contract_stop_basis_ck CHECK (settlement_basis IN
        ('UNDERLYING_VWAP_LAST_30MIN', 'CAS_CLOSING_PRICE', 'CONSTITUENT_VWAP_1500_1530'))
);

-- 3. Access (rule 26: unreachable by default; stated here, checked in step 8)
ALTER TABLE public.expiry_contract_stop ENABLE ROW LEVEL SECURITY;

-- 4.
REVOKE ALL ON public.expiry_contract_stop FROM PUBLIC, anon, authenticated;

-- 5.
GRANT SELECT ON public.expiry_contract_stop TO merdian_ro, service_role;

-- 6.
CREATE POLICY merdian_ro_select ON public.expiry_contract_stop FOR SELECT TO merdian_ro USING (true);

-- 7. Comments (live statements, never commentary)
COMMENT ON TABLE public.expiry_contract_stop IS
  'Reference data (S109, hand-off H1-A, expiry lane ruling R1-29). One row per exchange per regime. stop_time_ist = the time an EXPIRING index derivative contract stops trading on its expiry day. nonexpiring_close_ist = the close of non-expiring index contracts. settlement_basis = what the expiry settlement price is computed from. valid_from / valid_to are inclusive trading dates; valid_to NULL = current regime. NOT the market close (trading_calendar.close). A date before the earliest valid_from has NO row: readers must treat that as unknown, never as a default. exchange_notice_read = false means the row rests on the regulator''s circular or engine records and the exchange''s own notice has not been read. Owner: operator. Writer: this file only (no scheduled writer). Access: merdian_ro and service_role read; no anon, no authenticated, no marketview_ro.';

-- 8. Seed (six rows). Sources: SEBI circular HO/47/11/11(3)2025-MRD-POD2/I/23843/2026 of 2026-10-15 (to all
--    recognised exchanges; effective 2026-12-07); SEBI circular of 2026-01-16 (CAS; live 2026-08-03; ADR-022).
INSERT INTO public.expiry_contract_stop
 (exchange, valid_from, valid_to, stop_time_ist, nonexpiring_close_ist, settlement_basis, source, exchange_notice_read, note)
VALUES
 ('NSE', DATE '2025-04-01', DATE '2026-07-31', TIME '15:30', TIME '15:30', 'UNDERLYING_VWAP_LAST_30MIN',
  'pre-CAS regime; engine records (ADR-022 context)', false,
  'valid_from is the start of the engine''s stored history, not the start of the regime. Settlement basis not read from an exchange document by the engine.'),
 ('BSE', DATE '2025-04-01', DATE '2026-07-31', TIME '15:30', TIME '15:30', 'UNDERLYING_VWAP_LAST_30MIN',
  'pre-CAS regime; engine records (ADR-022 context)', false,
  'As NSE.'),
 ('NSE', DATE '2026-08-03', DATE '2026-12-04', TIME '15:40', TIME '15:40', 'CAS_CLOSING_PRICE',
  'SEBI circular of 2026-01-16 (Closing Auction Session), live 2026-08-03; ADR-022 D1', false,
  'Cash index frozen 15:15-15:28 in this regime; derivatives traded to 15:40.'),
 ('BSE', DATE '2026-08-03', DATE '2026-12-04', TIME '15:40', TIME '15:40', 'CAS_CLOSING_PRICE',
  'SEBI circular of 2026-01-16 (Closing Auction Session), live 2026-08-03; ADR-022 D1', false,
  'As NSE.'),
 ('NSE', DATE '2026-12-07', NULL, TIME '15:30', TIME '15:45', 'CONSTITUENT_VWAP_1500_1530',
  'SEBI circular HO/47/11/11(3)2025-MRD-POD2/I/23843/2026 of 2026-10-15', true,
  'NSE circular read by the expiry lane 2026-12-01 (not by the engine). Cash closing auction 15:30-15:40.'),
 ('BSE', DATE '2026-12-07', NULL, TIME '15:30', TIME '15:45', 'CONSTITUENT_VWAP_1500_1530',
  'SEBI circular HO/47/11/11(3)2025-MRD-POD2/I/23843/2026 of 2026-10-15', false,
  'Operator decision D10 (R1-29 item 4): the circular applies to all exchanges. BSE''s own notice NOT read.');

-- 9. Post-apply check, ONE execution. Expected, written before any run:
--    role_now postgres | n_rows 6 | n_open 2 | n_overlaps 0 | n_gaps 0 | rls true | n_policies 1 | n_comments 1
--    ro_can_read true | service_can_read true | anon_can_read false | authenticated_can_read false
--    marketview_can_read false | stop_2026_12_08_nse 15:30:00 | stop_2026_12_03_bse 15:40:00 | stop_2026_07_31_nse 15:30:00
SELECT current_user AS role_now,
       (SELECT count(*) FROM public.expiry_contract_stop) AS n_rows,
       (SELECT count(*) FROM public.expiry_contract_stop WHERE valid_to IS NULL) AS n_open,
       (SELECT count(*) FROM public.expiry_contract_stop a JOIN public.expiry_contract_stop b
          ON a.exchange = b.exchange AND a.valid_from < b.valid_from
         AND COALESCE(a.valid_to, DATE '9999-12-31') >= b.valid_from) AS n_overlaps,
       (SELECT count(*) FROM (SELECT exchange, valid_to,
                 lead(valid_from) OVER (PARTITION BY exchange ORDER BY valid_from) AS next_from
                 FROM public.expiry_contract_stop) g
         WHERE next_from IS NOT NULL AND next_from - valid_to > 4) AS n_gaps,
       (SELECT relrowsecurity FROM pg_class WHERE oid = 'public.expiry_contract_stop'::regclass) AS rls,
       (SELECT count(*) FROM pg_policies WHERE schemaname = 'public' AND tablename = 'expiry_contract_stop') AS n_policies,
       (SELECT count(*) FROM pg_description WHERE objoid = 'public.expiry_contract_stop'::regclass AND objsubid = 0) AS n_comments,
       has_table_privilege('merdian_ro', 'public.expiry_contract_stop', 'select') AS ro_can_read,
       has_table_privilege('service_role', 'public.expiry_contract_stop', 'select') AS service_can_read,
       has_table_privilege('anon', 'public.expiry_contract_stop', 'select') AS anon_can_read,
       has_table_privilege('authenticated', 'public.expiry_contract_stop', 'select') AS authenticated_can_read,
       has_table_privilege('marketview_ro', 'public.expiry_contract_stop', 'select') AS marketview_can_read,
       (SELECT stop_time_ist FROM public.expiry_contract_stop WHERE exchange = 'NSE' AND valid_from <= DATE '2026-12-08'
          AND (valid_to IS NULL OR valid_to >= DATE '2026-12-08')) AS stop_2026_12_08_nse,
       (SELECT stop_time_ist FROM public.expiry_contract_stop WHERE exchange = 'BSE' AND valid_from <= DATE '2026-12-03'
          AND (valid_to IS NULL OR valid_to >= DATE '2026-12-03')) AS stop_2026_12_03_bse,
       (SELECT stop_time_ist FROM public.expiry_contract_stop WHERE exchange = 'NSE' AND valid_from <= DATE '2026-07-31'
          AND (valid_to IS NULL OR valid_to >= DATE '2026-07-31')) AS stop_2026_07_31_nse;
