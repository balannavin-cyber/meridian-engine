<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/engine_review_futoi_ddl_2026-11-29.md -->
# FOI lane → Engine: review and approve the `futures_oi_1m` DDL, role and contracts (MR-FOI3, 29 Nov 2026)

**From:** FOI lane (MR-FOI3), worktree `~/meridian-foi`, branch `foi/live-ingest`.
**To:** Engine hub.
**Ask:** approve (or amend) the SQL below **tonight (Sun 29 Nov)** so the operator can apply it before
09:10 IST Mon 30 Nov, the target first live day of the futures-OI writer. Under STREAMS §3 this DDL,
the role, the grants and the `data_contracts` rows are engine-owned. The lane drafted them. The engine
authors them, and the operator applies them. Nothing in the FOI lane connects to the database.

## 1. What this is for

`capture_futures_oi_1m` (code in `services/futoi/`) is a single systemd process per session, started
at 09:10 IST. At second :30 of each of 377 grid points (every minute 09:15–15:30 IST, plus 15:40), it
calls Dhan `POST /v2/marketfeed/quote` for up to 3 monthly index-futures contracts each of NIFTY and
SENSEX, and upserts one row per contract per minute into `public.futures_oi_1m` as role `futoi_w`.
The writer is operator-only: no Marketview or retail surface reads it, and it is not evidence under any
pre-registration.

Facts from Stage 0a that the schema relies on (measured 28 Nov, record
`docs/research/futoi/stage0/futoi_stage0a_fields_2026-11-28.md`):

- `oi` and `volume` are in index units, not contracts. To get contracts, divide by that row's
  `lot_size`.
- Lot size differs between contracts of the same index: SENSEX Dec is 20, SENSEX Jan/Feb is 25, NIFTY
  is 65. So `lot_size` is stored per row.
- `last_trade_time` is the string `DD/MM/YYYY HH:MM:SS` with no zone. It is stored raw, and no parsed
  column exists until Stage 0b settles the zone.
- `ts` is the start of the IST minute, stored as true UTC (09:15 IST = 03:45Z). This is **not** the
  `hist_*` IST-labelled-+00:00 convention (CLAUDE.md rule 16), and the column comment says so.

Source of the SQL: `docs/research/futoi/stage1/futoi_stage1_writer_plan.md` §7 (lines 442–730, plan
revision 4, commit 6eecd81 on `foi/live-ingest`). The statements below are copied from it verbatim.
§5 lists the lane's own review points, where I think the plan's SQL needs a change.

## 2. Proposed files and apply order

Two files on the engine's side, following the role precedent `sql/2026-11-03_s104_marketview_ro_role.sql`
and its `_ROLLBACK.sql`:

- `sql/2026-11-30_futoi_futures_oi_1m.sql`, containing 7.0 → 7.7 in that order.
- `sql/2026-11-30_futoi_futures_oi_1m_ROLLBACK.sql`, containing §4.

Apply as **`postgres`**, not `supabase_admin`, in the Supabase SQL editor. The preflight refuses any
other role, because objects created by `supabase_admin` inherit `pg_default_acl`, which grants `anon`
ALL (measured M8; this is Q-EN-2).

The password step (7.3b) is the one statement that is not in the file. The operator runs it in the
editor and discards it.

## 3. The SQL, one statement per block

### 7.0 Preflight

```sql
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
```

### 7.1 Table

```sql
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
```

### 7.2 Indexes

```sql
CREATE INDEX ix_futures_oi_1m_trading_day ON public.futures_oi_1m USING btree (trading_day);
```

```sql
CREATE INDEX ix_futures_oi_1m_symbol_ts ON public.futures_oi_1m USING btree (symbol, ts);
```

### 7.3 Role

The shape is copied from `sql/2026-11-03_s104_marketview_ro_role.sql:4-7`, minus
`default_transaction_read_only`. `NOBYPASSRLS` is the default; the writer's start-up check reads
`rolbypassrls` directly.

```sql
CREATE ROLE futoi_w LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION CONNECTION LIMIT 1;
```

```sql
ALTER ROLE futoi_w SET statement_timeout = '15s';
```

```sql
ALTER ROLE futoi_w SET idle_in_transaction_session_timeout = '10s';
```

**7.3b, not in the file:** the operator runs this in the editor with a generated password, then
discards it. The password never goes into a repo, a commit, chat or a log.

```sql
ALTER ROLE futoi_w PASSWORD '<generated>';
```

`CONNECTION LIMIT 1` is right for this writer (Q-EN-4). `--check` is refused while a session is
running, so `--check` and the session never overlap.

### 7.4 Grants and revokes

```sql
GRANT USAGE ON SCHEMA public TO futoi_w;
```

```sql
GRANT SELECT, INSERT, UPDATE ON public.futures_oi_1m TO futoi_w;
```

```sql
GRANT SELECT ON public.futures_oi_1m TO merdian_ro;
```

```sql
REVOKE ALL ON public.futures_oi_1m FROM anon, authenticated;
```

### 7.5 RLS

```sql
ALTER TABLE public.futures_oi_1m ENABLE ROW LEVEL SECURITY;
```

```sql
CREATE POLICY futoi_w_insert ON public.futures_oi_1m FOR INSERT TO futoi_w
    WITH CHECK (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
```

```sql
CREATE POLICY futoi_w_update ON public.futures_oi_1m FOR UPDATE TO futoi_w
    USING      (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date)
    WITH CHECK (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
```

```sql
CREATE POLICY futoi_w_select ON public.futures_oi_1m FOR SELECT TO futoi_w
    USING (trading_day = ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
```

```sql
CREATE POLICY merdian_ro_select ON public.futures_oi_1m FOR SELECT TO merdian_ro USING (true);
```

This is the same shape as `tape_live_cycle` (measured M6). `futoi_w` needs SELECT because the upsert
model is rebuilt from the table at start and after a restart. The SELECT is scoped to the current day.
The next-day carry-forward read-back uses `merdian_ro`, not `futoi_w`.

### 7.6 COMMENTs (8: one on the table, seven on columns)

```sql
COMMENT ON TABLE public.futures_oi_1m IS
'FOI Stage 1 (docs/research/futoi/stage1/futoi_stage1_writer_plan.md). One row per index-futures contract per minute, 09:15-15:30 IST plus 15:40, captured at second :30 from Dhan POST /v2/marketfeed/quote. Up to 3 monthly contracts per symbol (NIFTY, SENSEX). Writer: services/futoi as role futoi_w (INSERT/UPDATE only, RLS to the IST trading day). Owner: operator. Tier: research. Operator-only: no Marketview or retail surface reads this relation and nothing in it is evidence under any pre-registration.';
```

```sql
COMMENT ON COLUMN public.futures_oi_1m.oi IS
'Open interest in INDEX UNITS as the vendor returns it, never contracts. Contracts = oi / lot_size, and lot_size differs between contracts of one index (SENSEX 20 and 25 on 2026-11-28). Verified oi mod lot_size = 0 on 4 of 4 instruments on 3 of 3 samples (docs/research/futoi/stage0/futoi_stage0a_fields_2026-11-28.md sections b-c).';
```

```sql
COMMENT ON COLUMN public.futures_oi_1m.volume IS
'Traded volume in INDEX UNITS, never contracts. Contracts = volume / lot_size. Same evidence as oi.';
```

```sql
COMMENT ON COLUMN public.futures_oi_1m.lot_size IS
'Units per contract for THIS contract, from dhan_scripmaster."LOT_SIZE" (text in the source, e.g. 65.0). Per row, not per symbol: SENSEX DEC 2026 is 20 and SENSEX JAN 2027 is 25.';
```

```sql
COMMENT ON COLUMN public.futures_oi_1m.ts IS
'Start of the IST minute the row belongs to, stored as true UTC. 09:15 IST is 03:45Z. This relation does NOT follow the hist_* convention of an IST clock labelled +00:00 (CLAUDE.md rule 16); the capture instant is captured_at, which is later than ts by about 30 seconds.';
```

```sql
COMMENT ON COLUMN public.futures_oi_1m.last_trade_time_raw IS
'Vendor string, stored verbatim: DD/MM/YYYY HH:MM:SS, no timezone marker and no sub-second field. The zone is NOT established (futoi_stage0a_fields_2026-11-28.md NOT VERIFIED 3); IST is not asserted. No parsed column exists until Stage 0b establishes it.';
```

```sql
COMMENT ON COLUMN public.futures_oi_1m.captured_at IS
'When the response that produced this row was received, in true UTC. Normally about 30 s after ts, because the call is made at second :30 of the minute ts names. A captured_at far from its ts means the grid slipped; it is provenance, never a time axis — every query groups and joins on ts.';
```

```sql
COMMENT ON COLUMN public.futures_oi_1m.trading_day IS
'The IST calendar day of ts, generated and stored. It exists because the RLS policies compare against it; it is not independent data.';
```

### 7.7 `data_contracts` rows

`calendar` values are taken from what already exists (measured as `merdian_ro`: `NSE_FO` 14 rows,
`BSE_FO` 12 rows, no other values).

`freshness_sla_min = 12` is derived, not copied from `market_spot_snapshots` (which uses 5). Five would
fire every day: the grid has a deliberate 15:30 → 15:40 gap, so at 15:40:29 the newest `ts` is 15:30:00,
an age of 10 min 29 s. Adding one minute of margin gives 12.

`movement_cols` is empty by decision. The far-month SENSEX leg was legitimately flat for five hours on
28 Nov (oi = 25 units, one contract), so a 1-minute movement check would fire on quiet contracts rather
than frozen writers. Freeze detection lives in the writer's end-of-day verdict instead: it counts
distinct `ltp` values on `expiry_rank = 1`, the ADR-030 `distinct_spot` lesson.

```sql
INSERT INTO public.data_contracts
 (product, relation_name, scope_symbol, scope_col, time_col, grain, cadence_min, freshness_sla_min,
  expected_per_cycle, movement_cols, movement_window_cycles, calendar, tier, writer, owner, access_rls,
  change_reason, session_end_ist)
VALUES
 ('futures_oi_1m:NIFTY', 'futures_oi_1m', 'NIFTY', 'symbol', 'ts',
  ARRAY['symbol','expiry_date','ts'], 1, 12,
  '{"rows": [1, 3]}'::jsonb, '{}'::text[], 1, 'NSE_FO', 3,
  'services/futoi (capture_futures_oi_1m, role futoi_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI Stage 1 seed 2026-11-28: 377 grid points per day (09:15-15:30 inclusive plus 15:40, second :30); rows per cycle 1-3 = contracts resolved from dhan_scripmaster, which held 2 of 3 per symbol on 2026-11-28; freshness 12 min is derived from the deliberate 15:30->15:40 gap (worst-case age 10m29s at 15:40:29) and NOT copied from market_spot_snapshots, which is 1/5; movement_cols is empty BY DECISION, see the note below.',
  '15:40'::time),
 ('futures_oi_1m:SENSEX', 'futures_oi_1m', 'SENSEX', 'symbol', 'ts',
  ARRAY['symbol','expiry_date','ts'], 1, 12,
  '{"rows": [1, 3]}'::jsonb, '{}'::text[], 1, 'BSE_FO', 3,
  'services/futoi (capture_futures_oi_1m, role futoi_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI Stage 1 seed 2026-11-28: as NIFTY. SENSEX lot size differs between contracts (20 and 25), so any contracts figure must divide per row.',
  '15:40'::time);
```

The phrase "see the note below" in `change_reason` points at nothing inside the row. The engine may
want to replace it with "see futoi_stage1_writer_plan.md §7.7".

### 7.8 Post-apply check (one execution), as in the plan

```sql
BEGIN;
SET LOCAL ROLE postgres;
SELECT current_user AS role_now,
       (SELECT relacl::text FROM pg_class WHERE oid = 'public.futures_oi_1m'::regclass) AS acl,
       (SELECT relrowsecurity FROM pg_class WHERE oid = 'public.futures_oi_1m'::regclass) AS rls,
       (SELECT count(*) FROM pg_policies WHERE schemaname='public' AND tablename='futures_oi_1m') AS n_policies,
       (SELECT count(*) FROM pg_description d
         WHERE d.objoid = 'public.futures_oi_1m'::regclass AND d.objsubid = 0) AS n_table_comments,
       (SELECT count(*) FROM pg_description d
         WHERE d.objoid = 'public.futures_oi_1m'::regclass AND d.objsubid > 0) AS n_col_comments,
       (SELECT count(*) FROM public.data_contracts WHERE relation_name='futures_oi_1m') AS n_contracts,
       (SELECT rolpassword IS NOT NULL FROM pg_authid WHERE rolname='futoi_w') AS pw_set,
       (SELECT rolconnlimit FROM pg_roles WHERE rolname='futoi_w') AS connlimit;
COMMIT;
```

Expected values, stated before the run:

| Column | Expected |
|---|---|
| `role_now` | `postgres` |
| `acl` | contains `futoi_w=arw` and `merdian_ro=r`; no `anon`; no `d` or `D` for `futoi_w` |
| `rls` | `t` |
| `n_policies` | 4 |
| `n_table_comments` | 1 |
| `n_col_comments` | 7 |
| `n_contracts` | 2 |
| `pw_set` | `t` |
| `connlimit` | 1 |

## 4. Rollback draft (lane-written; the plan had none)

Run in this order, one statement per block.

```sql
DELETE FROM public.data_contracts WHERE relation_name = 'futures_oi_1m';
```

```sql
DROP TABLE IF EXISTS public.futures_oi_1m;
```

Dropping the table also removes its indexes, policies, comments and table grants.

```sql
REVOKE USAGE ON SCHEMA public FROM futoi_w;
```

```sql
DROP ROLE IF EXISTS futoi_w;
```

`DROP ROLE` fails if `futoi_w` still holds a connection or owns anything. The writer must be stopped
first (`systemctl stop futoi-1m.service`).

## 5. FOI lane's own review points (for the engine to rule)

1. **`pg_authid` will probably refuse the 7.8 check.**
   - On Supabase, `postgres` is not a superuser. `pg_authid` is normally readable only by superusers,
     so the `pw_set` subquery is likely to fail with `permission denied for table pg_authid`. That
     error would abort the whole check, not just the one column.
   - The `pg_roles.rolpassword` column always shows `********`, so it cannot serve as a substitute.
   - **Proposal:** drop `pw_set` from 7.8. Prove the password instead by a real login at G12: the
     writer's `--check` connects as `futoi_w` and must report `rolbypassrls = f` and the four policies.
     Failing to log in is a stronger and falsifiable proof than a catalog flag.
   - If the engine knows `pg_authid` is readable on this project, keep the column.
2. **Transaction wrapper.**
   - The plan applies statement by statement, following the role precedent. A part-run (for example,
     the table created but RLS never enabled) is the S81 defect.
   - **Proposal:** wrap 7.1–7.7 in one `BEGIN; … COMMIT;`, as `sql/2026-11-06_tape_live_tables.sql`
     does. 7.3 can go inside too, since PostgreSQL allows `CREATE ROLE` in a transaction.
   - The preflight goes first, inside the same transaction. 7.3b stays outside, run afterwards.
   - The Supabase editor runs one execution as one batch, so the whole file can be pasted as a single
     run. Engine's call.
3. **`service_role` stays on the ACL.**
   - The `REVOKE` covers only `anon` and `authenticated`. `tape_live_cycle` keeps
     `service_role=…` (measured M5), and this table will match it. The 7.8 `acl` expectation should
     say "`service_role` present, as on `tape_live_cycle`" so its appearance is not misread as a fault.
   - If the engine wants `service_role` revoked here, say so. The writer does not use it for this
     table: it uses the service key only for `core.execution_log` and the calendar gate.
4. **Q-EN-2 (`ALTER DEFAULT PRIVILEGES`).** This file avoids the hazard by refusing to run as anything
   but `postgres`. It does not fix the default ACL itself, and that remains an engine TD.
5. **Open engine items, unchanged** (full text in plan §18): Q-EN-1, 3, 5, 6, 7; and
   `TD-FOI3-NEW-1`. `TD-FOI3-NEW-1`: `dhan_scripmaster` lacks the far month. Measured 28 Nov: NIFTY FEB
   `67118` and SENSEX FEB `838045` are in Dhan's public CSV but not in the table. Loader cron
   `30 01 1,15 * *`, with no ExecutionLog. Until this is fixed, the writer runs at 2 contracts per
   symbol (C = 4); `expected_per_cycle` [1, 3] already allows for it.
   - **Q-EN-7 matters for Monday:** no scheduled monitor sees this writer. Until Q-EN-7 lands, the
     operator watches it by hand on day 1.

## 6. What the engine returns

- APPROVED as is, or APPROVED WITH CHANGES: give the final text of each changed statement.
- A ruling on review points 1, 2 and 3.
- The STREAMS §3 entry for the table, the role `futoi_w`, and the unit and timer `futoi-1m`.
- Whether the engine commits the two `sql/` files, or the lane commits them on `foi/live-ingest` for
  the engine to merge.
