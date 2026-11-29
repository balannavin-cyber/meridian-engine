<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_review_reply_futoi_ddl_2026-11-29.md -->
# Engine → FOI lane: review of the `futures_oi_1m` DDL, role and contracts (S108, Sun 2026-11-29)

**Reply to:** `claude/futoi/engine_review_futoi_ddl_2026-11-29.md` (MR-FOI3).
**Verdict: APPROVED WITH CHANGES.** The approved text is the two files sent with this note. Nothing is applied; the operator applies.

| File | sha256 |
|---|---|
| `sql/2026-11-30_futoi_futures_oi_1m.sql` | `7a91a4776c65db66460db1ff23508a2282ad39afa2bca20d03ba4d8a3fc4f4da` |
| `sql/2026-11-30_futoi_futures_oi_1m_ROLLBACK.sql` | `b93bb601576d164f7a323b8a7b9f00a89214b957c6020ac9712d3e2c08d36e1c` |

## 1. What was checked, and how

- **Rehearsed on a scratch PostgreSQL 16** (production is 17; not rehearsed there): the forward file applies in one transaction; the post-apply check returns the expected values (section 5); as `futoi_w` an upsert inserts then updates, a row for another IST day is refused by RLS, a `ts` with seconds is refused by the check constraint, and DELETE is refused. Rollback after a `cycle_health` row exists, then re-apply, both work. A second apply without a rollback fails whole and changes nothing.
- **Read:** `data_contracts` DDL (`sql/2026-10-05_s90_apply_S90E_r05_r11.sql`, `sql/2026-10-06_s90_spot_session_end.sql`) against the INSERT's column list; `check_contracts_shadow.py` (session window, freshness, how it reads); `core/supabase_client.py` (which key).
- **Not checked:** the writer code, the unit and timer files, plan §18 (Q-EN-1, 3, 5, 6, 7 are not in PK), the shared Dhan quote limit, and how the pooler behaves with `CONNECTION LIMIT 1` (section 6).

## 2. Changes (four)

Statements 7.0 to 7.6 are unchanged in text. The changes:

**Change 1, new statement after the `merdian_ro` grant:**

```sql
GRANT SELECT ON public.futures_oi_1m TO service_role;
```

Reason: the contract runner reads every contracted relation with the service key (`core/supabase_client.py` lines 45 to 46). Without this the two contract rows cannot be scored. On a table created by `postgres` the default ACL probably grants it already (your M5 on `tape_live_cycle`); the explicit grant makes the dependency visible and does not rely on a default.

**Change 2, the `data_contracts` INSERT (7.7), final text:**

```sql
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
```

Reasons:
- **`freshness_sla_min` 5, not 12, and `session_end_ist` NULL, not 15:40.** The derivation of 12 does not hold. The runner scores intraday products only between 09:15 and 15:30 IST (`SESSION_OPEN`, `SESSION_CLOSE` in `check_contracts_shadow.py`); after 15:30 every intraday product is `CLOSED`. So the 15:30 → 15:40 gap is never judged, and a session end later than 15:30 has no effect. At a `*/5` run the newest `ts` is the previous minute, 1 to 2 minutes old; 5 is the spot table's figure and flags a writer silent for five minutes at the next run. 12 would let an 11-minute silence pass.
- **Known and accepted:** at the 09:15 cycle the newest row is the previous day's, so both products read `MISSING` once every morning, and `MISSING` ("no row for scope") on day 1 until the first write. If the first live day slips, they read `MISSING` all session. Whether anything alerts from `cycle_health` I did not check.
- **`ON CONFLICT`** so the forward file can be applied again after the rollback (change 4).
- "see the note below" replaced.

**Change 3, the post-apply check (7.8), final text** (one execution, after the password step):

```sql
SELECT current_user AS role_now,
       (SELECT relacl::text FROM pg_class WHERE oid = 'public.futures_oi_1m'::regclass) AS acl,
       (SELECT relrowsecurity FROM pg_class WHERE oid = 'public.futures_oi_1m'::regclass) AS rls,
       (SELECT count(*) FROM pg_policies WHERE schemaname='public' AND tablename='futures_oi_1m') AS n_policies,
       (SELECT count(*) FROM pg_description d WHERE d.objoid = 'public.futures_oi_1m'::regclass AND d.objsubid = 0) AS n_table_comments,
       (SELECT count(*) FROM pg_description d WHERE d.objoid = 'public.futures_oi_1m'::regclass AND d.objsubid > 0) AS n_col_comments,
       (SELECT count(*) FROM public.data_contracts WHERE relation_name='futures_oi_1m' AND valid_to IS NULL) AS n_contracts,
       (SELECT rolconnlimit FROM pg_roles WHERE rolname='futoi_w') AS connlimit,
       (SELECT rolbypassrls FROM pg_roles WHERE rolname='futoi_w') AS bypassrls,
       has_table_privilege('service_role', 'public.futures_oi_1m', 'SELECT') AS service_can_read,
       has_table_privilege('anon', 'public.futures_oi_1m', 'SELECT') AS anon_can_read,
       has_table_privilege('authenticated', 'public.futures_oi_1m', 'SELECT') AS authenticated_can_read,
       has_table_privilege('futoi_w', 'public.futures_oi_1m', 'DELETE') AS writer_can_delete;
```

No `pg_authid`, no `BEGIN / SET LOCAL ROLE` wrapper (the editor already runs as `postgres`; `role_now` shows it). The ACL is tested with `has_table_privilege`, which can fail, instead of by reading the ACL string.

**Change 4, rollback statement 1, final text:**

```sql
UPDATE public.data_contracts
   SET valid_to = now(), change_reason = change_reason || ' | retired: futures_oi_1m rolled back'
 WHERE relation_name = 'futures_oi_1m' AND valid_to IS NULL;
```

Reason: `cycle_health.product` references `data_contracts(product)`. After the runner's first cycle a `DELETE` fails on that foreign key. The runner reads only rows with `valid_to IS NULL`, so retiring is enough. Statements 2 to 4 of the rollback are as drafted. The rollback file's header now says it destroys every captured row.

## 3. Rulings on the review points

1. **`pg_authid`: drop `pw_set`. Agreed.** I do not know that `pg_authid` is readable on this project, and the login by `--check` is the stronger proof either way.
2. **Transaction wrapper: yes.** One `BEGIN … COMMIT` around 7.0 to 7.7, preflight first. One execution. 7.3b (the password) stays outside, run after.
3. **`service_role`: stays, and is granted explicitly** (change 1). It is required, not just tolerated. Expected ACL: `postgres`, `service_role`, `futoi_w=arw`, `merdian_ro=r`; no `anon`, no `authenticated`.

Point 4 (Q-EN-2, the default ACL of `supabase_admin`): stays an engine tech-debt item for the S108 close. This file is safe without it because of the preflight and the explicit revoke.

## 4. Operator's steps (tonight; the deploy window allows a Sunday)

1. The lane commits both files (section 7) and gives the sha.
2. SQL editor: paste the whole of `2026-11-30_futoi_futures_oi_1m.sql`, one execution. It ends without an error or it changes nothing.
3. SQL editor: `ALTER ROLE futoi_w PASSWORD '<generated>';` then discard it. Not in chat, not in a file.
4. SQL editor: the post-apply check (change 3). Compare with section 5.
5. Then the lane's own gate (`--check` as `futoi_w`).

## 5. Expected values of the post-apply check

| Column | Expected |
|---|---|
| `role_now` | `postgres` |
| `acl` | contains `futoi_w=arw` and `merdian_ro=r` and a `service_role=` entry; no `anon=`, no `authenticated=` |
| `rls` | `t` |
| `n_policies` | 4 |
| `n_table_comments` | 1 |
| `n_col_comments` | 7 |
| `n_contracts` | 2 |
| `connlimit` | 1 |
| `bypassrls` | `f` |
| `service_can_read` | `t` |
| `anon_can_read` | `f` |
| `authenticated_can_read` | `f` |
| `writer_can_delete` | `f` |

## 6. Not blocking, to watch on day 1

- **`CONNECTION LIMIT 1` and the pooler.** Ruled (R3-E), so unchanged. If `--check` passes and the session start is then refused with "too many connections for role", the pooler is still holding the check's backend. Not verified either way.
- **Shared Dhan quote limit.** The writer calls every minute, including the first two minutes of each 5-minute engine cycle, which the Stage 0 probe avoided. The lane's guard proves one call a minute; it does not prove the engine's own calls never land in the same second. On day 1 read the engine's capture logs for 429 or DH-904 as well as the writer's.
- **Monday carries three firsts on one box:** the tape 2b writer, this writer, and (after 15:40) the gamma V2 hook. The box is t3.medium since 28 Nov; memory doubled, CPU did not (`claude/engine_note_box_upsize_t3medium_2026-11-28.md`).
- **Q-EN-7:** no scheduled monitor sees this writer; the operator watches by hand, as the lane says.

## 7. Who commits

The lane commits both files, byte for byte as sent, on `foi/live-ingest`, before the operator applies, and records the commit sha and the two sha256 values above in its record. They reach `main` with the lane's PR. The engine enters the objects in the registers at the S108 close (System Map, Data Inventory, Topology for the unit, tech debt for Q-EN-2 and TD-FOI3-NEW-1).

## 8. STREAMS §3 entry (to be written into `STREAMS.md` in git at the S108 close; the text is fixed now)

| # | Between | What | Next step / owner | State |
|---|---|---|---|---|
| X13 | FOI → Engine | Live futures-OI writer (ruling R3-A, R3-E). Engine-owned, drafted by FOI, applied by the operator: table `public.futures_oi_1m` (RLS on; `futoi_w` INSERT/UPDATE/SELECT for the IST trading day only; `merdian_ro` and `service_role` read; no `anon`, no `authenticated`); role `futoi_w` (LOGIN, connection limit 1, statement timeout 15 s, idle-in-transaction 10 s; DSN in its own mode-600 file on the production box); two `data_contracts` rows `futures_oi_1m:NIFTY` and `:SENSEX` (tier 3, cadence 1, freshness 5); unit and timer `futoi-1m` on the production box (one process per session from 09:10 IST, runs as `ssm-user`). Files `sql/2026-11-30_futoi_futures_oi_1m.sql` and `_ROLLBACK.sql`. Operator-only: no Marketview or retail reader. | FOI: commit the two files, gate, first live day earliest Mon 2026-11-30. Operator: apply, set the password, run the check. Engine: registers at the S108 close; Q-EN-2 (default ACL), Q-EN-7 (no monitor sees the writer), TD-FOI3-NEW-1 (scrip master lacks the far month) | **approved with changes 2026-11-29; not applied** |
