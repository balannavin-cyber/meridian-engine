-- FOI Stage 1: public.futures_oi_1m, role futoi_w, grants, RLS, comments, two data_contracts rows.
-- Drafted by the FOI lane (MR-FOI3, futoi_stage1_writer_plan.md section 7, revision 4, 6eecd81).
-- Engine review 2026-11-29 (S108): APPROVED WITH CHANGES; this file is the approved text.
-- Operator action, Supabase SQL editor, as postgres, ONE execution (one transaction: all of it or none).
-- NOT in this file: ALTER ROLE futoi_w PASSWORD '...'; the operator runs that afterwards and discards it.
-- Rollback: sql/2026-11-30_futoi_futures_oi_1m_ROLLBACK.sql. Post-apply check: at the end of this file, as a comment.

BEGIN;

DO $v$ BEGIN
  IF current_setting('server_version_num')::int < 120000 THEN
    RAISE EXCEPTION 'futoi: GENERATED ... STORED needs PostgreSQL >= 12, server is %', current_setting('server_version');
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'merdian_ro') THEN
    RAISE EXCEPTION 'futoi: role merdian_ro does not exist; create it before this file';
  END IF;
  IF current_user <> 'postgres' THEN
    RAISE EXCEPTION 'futoi: apply as postgres, not %, or the table comes up with anon privileges (pg_default_acl)', current_user;
  END IF;
END $v$;

CREATE TABLE public.futures_oi_1m (
    symbol               text        NOT NULL,
    expiry_date          date        NOT NULL,
    ts                   timestamptz NOT NULL,
    trading_day          date        NOT NULL GENERATED ALWAYS AS (((ts AT TIME ZONE 'Asia/Kolkata'))::date) STORED,
    expiry_rank          smallint    NOT NULL,
    security_id          bigint      NOT NULL,
    lot_size             integer     NOT NULL,
    ltp                  numeric(14,4),
    oi                   bigint,
    volume               bigint,
    last_trade_time_raw  text,
    captured_at          timestamptz NOT NULL,
    source               text        NOT NULL,
    CONSTRAINT futures_oi_1m_pk PRIMARY KEY (symbol, expiry_date, ts),
    CONSTRAINT futures_oi_1m_rank_ck CHECK (expiry_rank BETWEEN 1 AND 3),
    CONSTRAINT futures_oi_1m_lot_ck  CHECK (lot_size > 0),
    CONSTRAINT futures_oi_1m_sec_ck  CHECK (ts = date_trunc('minute', ts))
);

CREATE INDEX ix_futures_oi_1m_trading_day ON public.futures_oi_1m USING btree (trading_day);

CREATE INDEX ix_futures_oi_1m_symbol_ts ON public.futures_oi_1m USING btree (symbol, ts);

CREATE ROLE futoi_w LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION CONNECTION LIMIT 1;

ALTER ROLE futoi_w SET statement_timeout = '15s';

ALTER ROLE futoi_w SET idle_in_transaction_session_timeout = '10s';

GRANT USAGE ON SCHEMA public TO futoi_w;

GRANT SELECT, INSERT, UPDATE ON public.futures_oi_1m TO futoi_w;

GRANT SELECT ON public.futures_oi_1m TO merdian_ro;

-- Engine change 1: explicit. The contract runner (check_contracts_shadow.py) reads every contracted
-- relation with the service key; without SELECT for service_role the two contract rows below cannot be scored.
GRANT SELECT ON public.futures_oi_1m TO service_role;

REVOKE ALL ON public.futures_oi_1m FROM anon, authenticated;

ALTER TABLE public.futures_oi_1m ENABLE ROW LEVEL SECURITY;

CREATE POLICY futoi_w_insert ON public.futures_oi_1m FOR INSERT TO futoi_w
    WITH CHECK (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date);

CREATE POLICY futoi_w_update ON public.futures_oi_1m FOR UPDATE TO futoi_w
    USING      (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date)
    WITH CHECK (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date);

CREATE POLICY futoi_w_select ON public.futures_oi_1m FOR SELECT TO futoi_w
    USING (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date);

CREATE POLICY merdian_ro_select ON public.futures_oi_1m FOR SELECT TO merdian_ro USING (true);

COMMENT ON TABLE public.futures_oi_1m IS
'FOI Stage 1 (docs/research/futoi/stage1/futoi_stage1_writer_plan.md). One row per index-futures contract per minute, 09:15-15:30 IST plus 15:40, captured at second :30 from Dhan POST /v2/marketfeed/quote. Up to 3 monthly contracts per symbol (NIFTY, SENSEX). Writer: services/futoi as role futoi_w (INSERT/UPDATE only, RLS to the IST trading day). Owner: operator. Tier: research. Operator-only: no Marketview or retail surface reads this relation and nothing in it is evidence under any pre-registration.';

COMMENT ON COLUMN public.futures_oi_1m.oi IS
'Open interest in INDEX UNITS as the vendor returns it, never contracts. Contracts = oi / lot_size, and lot_size differs between contracts of one index (SENSEX 20 and 25 on 2026-11-28). Verified oi mod lot_size = 0 on 4 of 4 instruments on 3 of 3 samples (docs/research/futoi/stage0/futoi_stage0a_fields_2026-11-28.md sections b-c).';

COMMENT ON COLUMN public.futures_oi_1m.volume IS
'Traded volume in INDEX UNITS, never contracts. Contracts = volume / lot_size. Same evidence as oi.';

COMMENT ON COLUMN public.futures_oi_1m.lot_size IS
'Units per contract for THIS contract, from dhan_scripmaster."LOT_SIZE" (text in the source, e.g. 65.0). Per row, not per symbol: SENSEX DEC 2026 is 20 and SENSEX JAN 2027 is 25.';

COMMENT ON COLUMN public.futures_oi_1m.ts IS
'Start of the IST minute the row belongs to, stored as true UTC. 09:15 IST is 03:45Z. This relation does NOT follow the hist_* convention of an IST clock labelled +00:00 (CLAUDE.md rule 16); the capture instant is captured_at, which is later than ts by about 30 seconds.';

COMMENT ON COLUMN public.futures_oi_1m.last_trade_time_raw IS
'Vendor string, stored verbatim: DD/MM/YYYY HH:MM:SS, no timezone marker and no sub-second field. The zone is NOT established (futoi_stage0a_fields_2026-11-28.md NOT VERIFIED 3); IST is not asserted. No parsed column exists until Stage 0b establishes it.';

COMMENT ON COLUMN public.futures_oi_1m.captured_at IS
'When the response that produced this row was received, in true UTC. Normally about 30 s after ts, because the call is made at second :30 of the minute ts names. A captured_at far from its ts means the grid slipped; it is provenance, never a time axis — every query groups and joins on ts.';

COMMENT ON COLUMN public.futures_oi_1m.trading_day IS
'The IST calendar day of ts, generated and stored. It exists because the RLS policies compare against it; it is not independent data.';

-- Engine change 2: freshness_sla_min 5 (was 12), session_end_ist NULL (was 15:40), change_reason rewritten,
-- and ON CONFLICT so the file can be applied again after the rollback (which retires the rows, it cannot delete them).
-- The runner scores intraday products only 09:15-15:30 IST (SESSION_CLOSE in check_contracts_shadow.py), so the
-- 15:30 -> 15:40 gap is never judged and a 15:40 session end has no effect. At a */5 run the newest ts is 1-2 min old.
INSERT INTO public.data_contracts
 (product, relation_name, scope_symbol, scope_col, time_col, grain, cadence_min, freshness_sla_min,
  expected_per_cycle, movement_cols, movement_window_cycles, calendar, tier, writer, owner, access_rls,
  change_reason, session_end_ist)
VALUES
 ('futures_oi_1m:NIFTY', 'futures_oi_1m', 'NIFTY', 'symbol', 'ts',
  ARRAY['symbol','expiry_date','ts'], 1, 5,
  '{"rows": [1, 3]}'::jsonb, '{}'::text[], 1, 'NSE_FO', 3,
  'services/futoi (capture_futures_oi_1m, role futoi_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI Stage 1 seed 2026-11-30: 377 grid points per day (09:15-15:30 inclusive plus 15:40, second :30); rows per cycle 1-3 = contracts resolved from dhan_scripmaster, which held 2 of 3 per symbol on 2026-11-28; freshness 5 min as market_spot_snapshots (the runner scores 09:15-15:30 IST only, so the 15:40 point is not judged and session_end_ist is NULL); the 09:15 cycle reads MISSING every day because the first row lands at 09:15:30; movement_cols is empty BY DECISION (a quiet far-month contract is legitimately flat for hours; freeze detection is the writer''s end-of-day verdict), see futoi_stage1_writer_plan.md section 7.7.',
  NULL),
 ('futures_oi_1m:SENSEX', 'futures_oi_1m', 'SENSEX', 'symbol', 'ts',
  ARRAY['symbol','expiry_date','ts'], 1, 5,
  '{"rows": [1, 3]}'::jsonb, '{}'::text[], 1, 'BSE_FO', 3,
  'services/futoi (capture_futures_oi_1m, role futoi_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI Stage 1 seed 2026-11-30: as futures_oi_1m:NIFTY. SENSEX lot size differs between contracts (20 and 25), so any contracts figure must divide per row.',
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

-- Post-apply check (run separately, ONE execution, after the password step). Engine change 3: no pg_authid read;
-- the password is proved by the writer's --check logging in as futoi_w.
--
-- SELECT current_user AS role_now,
--        (SELECT relacl::text FROM pg_class WHERE oid = 'public.futures_oi_1m'::regclass) AS acl,
--        (SELECT relrowsecurity FROM pg_class WHERE oid = 'public.futures_oi_1m'::regclass) AS rls,
--        (SELECT count(*) FROM pg_policies WHERE schemaname='public' AND tablename='futures_oi_1m') AS n_policies,
--        (SELECT count(*) FROM pg_description d WHERE d.objoid = 'public.futures_oi_1m'::regclass AND d.objsubid = 0) AS n_table_comments,
--        (SELECT count(*) FROM pg_description d WHERE d.objoid = 'public.futures_oi_1m'::regclass AND d.objsubid > 0) AS n_col_comments,
--        (SELECT count(*) FROM public.data_contracts WHERE relation_name='futures_oi_1m' AND valid_to IS NULL) AS n_contracts,
--        (SELECT rolconnlimit FROM pg_roles WHERE rolname='futoi_w') AS connlimit,
--        (SELECT rolbypassrls FROM pg_roles WHERE rolname='futoi_w') AS bypassrls,
--        has_table_privilege('service_role', 'public.futures_oi_1m', 'SELECT') AS service_can_read,
--        has_table_privilege('anon', 'public.futures_oi_1m', 'SELECT') AS anon_can_read,
--        has_table_privilege('authenticated', 'public.futures_oi_1m', 'SELECT') AS authenticated_can_read,
--        has_table_privilege('futoi_w', 'public.futures_oi_1m', 'DELETE') AS writer_can_delete;
