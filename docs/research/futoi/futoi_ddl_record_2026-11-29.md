<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_ddl_record_2026-11-29.md -->
# FOI3: `futures_oi_1m` DDL record (29 Nov 2026)

## Status

| Step | State |
|---|---|
| Engine review (S108) | **APPROVED WITH CHANGES**. Request: `claude/futoi/engine_review_futoi_ddl_2026-11-29.md`. Engine reply (engine lane): `docs/research/s108/engine_review_reply_futoi_ddl_2026-11-29.md` |
| Files committed by the lane, byte for byte as sent | commit `1a91342` on `foi/live-ingest`, pushed (`2b56c54..1a91342`) |
| Applied in the SQL editor (operator, Sun 29 Nov, ~15:20 IST) | **done**: one execution, "Success. No rows returned" |
| Password set (operator) | **done**: a real password, not the placeholder. The value is not recorded anywhere |
| Post-apply check | **PASS**: every value equals the engine's §5 table (below) |
| `--check` login as `futoi_w` (G12) | not yet |

## Post-apply check result (operator, 29 Nov)

| Column | Expected | Got |
|---|---|---|
| `role_now` | `postgres` | `postgres` |
| `acl` | `futoi_w=arw`, `merdian_ro=r`, a `service_role=` entry; no `anon`, no `authenticated` | `{postgres=arwdDxtm/postgres,service_role=arwdDxtm/postgres,futoi_w=arw/postgres,merdian_ro=r/postgres}` |
| `rls` | t | true |
| `n_policies` | 4 | 4 |
| `n_table_comments` | 1 | 1 |
| `n_col_comments` | 7 | 7 |
| `n_contracts` | 2 | 2 |
| `connlimit` | 1 | 1 |
| `bypassrls` | f | false |
| `service_can_read` | t | true |
| `anon_can_read` | f | false |
| `authenticated_can_read` | f | false |
| `writer_can_delete` | f | false |

Observation for the engine (not blocking): `service_role` holds **`arwdDxtm`**, i.e. full write,
delete and truncate on the table, not just the SELECT that change 1 granted. That comes from the
default ACL, the same as `tape_live_cycle` (M5). The writer never uses the service key on this table.
Whether to revoke service_role's write privileges is the engine's call, and belongs with Q-EN-2.

## The two files

Hashes were verified three times: in the uploads, after the box transfer, and on the box before the
commit.

| File | sha256 |
|---|---|
| `sql/2026-11-30_futoi_futures_oi_1m.sql` | `7a91a4776c65db66460db1ff23508a2282ad39afa2bca20d03ba4d8a3fc4f4da` |
| `sql/2026-11-30_futoi_futures_oi_1m_ROLLBACK.sql` | `b93bb601576d164f7a323b8a7b9f00a89214b957c6020ac9712d3e2c08d36e1c` |

## Engine changes against plan §7 (rev 4, 6eecd81)

1. Added `GRANT SELECT … TO service_role`. The contract runner reads with the service key.
2. `data_contracts` changes:
   - `freshness_sla_min` is 5, not 12, and `session_end_ist` is NULL. The runner scores intraday
     products only from 09:15 to 15:30 IST, so the 15:30 → 15:40 gap is never judged, and the plan §7.7
     derivation of 12 is withdrawn.
   - `ON CONFLICT (product)` was added so the file can be re-applied.
   - Both products read MISSING at the 09:15 cycle every day. This is accepted.
3. The post-apply check has no `pg_authid` read. It tests access with `has_table_privilege`. The
   password is proved by the `--check` login.
4. The rollback retires the `data_contracts` rows (`valid_to = now()`) instead of deleting them,
   because of the foreign key from `cycle_health`.

The whole forward file runs as **one transaction**, with the password step outside it (rulings on
lane points 1–3).

The plan's §5 file names (`sql/2026-11-28_futoi_*.sql`) are superseded. CC deleted its three
untracked `2026-11-28_` drafts on 29 Nov.

`services/futoi/ddl.py` is kept: it is an in-process constants module (columns, types, the NOT NULL
set, the conflict constraint) that `dbwrite.py` and `runner.py` read. It writes no SQL file. Its
values are being checked against the approved file.

No code change follows from the engine's changes: no guard reads `freshness_sla_min`,
`session_end_ist` or the `sql/` files. CC confirmed this on the box by grep
(`docs/research/futoi/stage1/g2_frozen_file_changes.md`).

## STREAMS §3

Row X13. The text is fixed in the engine reply §8 and goes into `STREAMS.md` at the S108 close. Its
state is now **applied 2026-11-29**.

## Day-1 watch items (engine reply §6)

- **`CONNECTION LIMIT 1` and the pooler:** the pooler may still hold the `--check` connection when the
  session starts. Test this at G12 by starting a session right after `--check`.
- **Dhan quote limit:** the writer's calls may land in the same seconds as the engine's 5-minute cycle.
  Read the engine capture logs for 429 or DH-904 as well as the writer's.
- **Three firsts on one box Monday:** the tape 2b writer, this writer, and the V2 hook after 15:40.
- **Q-EN-7:** no monitor sees this writer, so the operator watches it by hand.
