# CC prompt — T1-db: `tape_*` sidecar tables, contracts, loader (Local), Tue 2026-11-03

**Operator preface (PowerShell, `C:\GammaEnginePython`), run only after CC A has pushed `tape/t1b` to `tape-staging`.** B builds on A's column definitions, so the worktree is re-cut from A's branch:

```powershell
git fetch -q tape-staging
git worktree remove ..\wt-tape-b
git branch -D tape/t1-db
git worktree add ..\wt-tape-b -b tape/t1-db tape-staging/tape/t1b
Copy-Item .env ..\wt-tape-b\.env
cd C:\wt-tape-b; git log --oneline -1; claude
```
PASS: the `git log` line is A's head sha. Then paste everything below the rule.

---

You are building phase **T1-db** of the MERIDIAN tape layer: the Supabase **sidecar tables** for the tape, their **ADR-031 contracts and access**, and an **offline loader** that puts a processed day into them. Upstream: T1a (`services/tape_offline/process_day.py` → `tape_minute.csv`, `daily_report`) and T1b (`cycle_day.py` → `tape_strike_cycle.csv`, `tape_events.csv`; `chain_events_day.py` → `chain_events.csv`, `chain_runs.csv`), both on this branch. Model routing: plan on Opus, then `/model` Sonnet to build. **Do not `/clear` between plan and build.**

**Scope line (binding).** Worktree `C:\wt-tape-b`, branch `tape/t1-db` (cut from `tape/t1b`). Remotes: `origin` = engine (**never push there**), `tape-staging` (push **only** `tape/*`). No force push. Never commit `.env` or `.claude/settings.json`. **You never connect to the database**: no `.env` reads, no Supabase calls from your shell. You write the migration SQL, the post-apply check, and the loader; **the operator applies and runs them**. Tests use fakes. No S3, Dhan, network, production or retail box; nothing imported by `services/tape_runner/` or shipped by `install.sh` (guard).

**Pre-registration discipline (v0.2, sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`, binding).** The sidecar stores the tape side and the chain side as **separate relations**; no view, function, trigger, generated column or loader step joins them. The scoring SQL (a later phase, hashed before first run) is the only join. Guard: the migration text contains no `JOIN` between a `tape_*` tape relation and a `tape_chain_*` relation, no `lead`/`coverage`/`agreement`/`straddle_atm` references.

## 0. Housekeeping (print each PASS line)

1. `git status --porcelain` empty (or `?? .env`, excluded via `.git/info/exclude`); `git log --oneline -1` is A's head; `git remote -v` quoted.
2. Read before designing, quote in the plan: `claude`-side ADR-031 is not in the repo — its rules are restated below; in the repo read the most recent new-table migration (find the migrations directory and its naming convention), `check_contracts_shadow.py` and the `data_contracts` seed (what cadences, grains and checks the runner supports today), `ExecutionLog` (how writers record `run_id`, `git_sha`, `product`, `status`, `kind` in `script_execution_log`), the existing post-apply access check if one exists (`merdian_ro` reads / `anon` cannot / RLS as declared), and the T1a/T1b output column lists in `merdian_compute/tape/minute.py`, `cycle.py`, `events.py`, `chain_events.py` — the DDL columns must be generated from or asserted against those lists, never retyped.

## 1. Plan (Opus) — `docs/tape/T1_db_plan.md` before any code

### 1.1 Relations (one migration file, idempotent `IF NOT EXISTS`, additive only)
| Table | Grain (PK) | Columns |
|---|---|---|
| `tape_minute` | `(symbol, trading_day, instrument_token, minute_ist)` | every `tape_minute.csv` column + `expiry, strike, leg` from the token map + provenance |
| `tape_strike_cycle` | `(symbol, trading_day, expiry, strike, leg, ts_ist)` | every `tape_strike_cycle.csv` column + provenance |
| `tape_events` | `(symbol, trading_day, expiry, strike, leg, kind, ts_ist, side)` | `tape_events.csv` columns, `detail jsonb` + provenance |
| `tape_chain_events` | `(symbol, trading_day, expiry, kind, ts_ist, strike)` | `chain_events.csv` columns + provenance |
| `tape_chain_runs` | `(symbol, trading_day, expiry, ts_ist)` | `chain_runs.csv` columns + provenance |
| `tape_daily_report` | `(symbol, trading_day)` | completeness_pct, gaps_gt_10s, gaps_gt_60s, packets, segments, uploads_ok/retried/failed, skew_median_s, connects, reconnects, disconnects, watchdog_trips (nullable until T0.1), frame_errors (nullable), g3_verdict, classified_share_early/late, `report jsonb` (the full daily report), `g3 jsonb` + provenance |

Provenance per ADR-031 D3/D3a: every row carries `run_id` (the loader's run, one per `load_day` invocation), `code_sha` (git sha of the loader at run time, read from `git rev-parse`, never typed), `source` (`tape_offline_v1`), `config_version` (nullable, note it as owed), `loaded_at` UTC. Timestamps: `ts_ist`/`minute_ist` as `timestamptz`; `trading_day` as `date` (IST). Numerics: quantities `bigint`, ratios `double precision`, OI `bigint`.

### 1.2 Access (ADR-031 D6) — in the same migration
`ENABLE ROW LEVEL SECURITY` on every table; `CREATE POLICY ... FOR SELECT TO merdian_ro USING (true)`; `REVOKE ALL ON ... FROM anon, authenticated`; a DDL comment on each table naming the writer (`services/tape_offline/load_day.py`), owner (operator), tier (`research`), and the pre-registration hash. **Post-apply check** `services/tape_offline/check_tape_access.sql` (or `.py` using whatever the engine's existing check uses): proves `merdian_ro` can SELECT each table, `anon` and `authenticated` have no privileges, RLS is enabled with exactly one policy per table. Output one line per table ending `ACCESS PASS` / `ACCESS FAIL`.

### 1.3 Contracts (ADR-031 D1)
Insert `data_contracts` rows (and `product_lineage` edges `tape_strike_cycle ← tape_minute`, `tape_events ← tape_strike_cycle`, `tape_chain_events ← tape_chain_runs`) for `tape_minute × {NIFTY, SENSEX}`, `tape_strike_cycle × {NIFTY, SENSEX}`, `tape_daily_report × {NIFTY, SENSEX}`, tier `research`, calendar `NSE_FO` / `BSE_FO`, writer `load_day.py`. Cadence today is **daily, offline, after the close** (live shadow writing comes in a later phase): say in the plan exactly what `check_contracts_shadow.py` supports for a daily product — if it cannot express "one load per trading day by 20:00 IST, rows per minute == subscribed instruments that minute, movement on `buy_qty`", then insert the rows with the fields the runner understands and mark the rest `NOT_COMPUTED` with a comment; do not extend the runner in this phase. Expected values are **computed** from day 1 (`tape_minute.csv` row count ÷ minutes; subscriptions file), never recalled.

### 1.4 Loader `services/tape_offline/load_day.py`
`--day 2026-11-02 --out C:\tape_data\out_<day> --cyc C:\tape_data\cyc_<day> --chain C:\tape_data\chain_<day>\events --session C:\tape_data\<day>\session [--replace]`. Uses the engine's existing Supabase client and `ExecutionLog`; writes **only** `tape_*` tables and `script_execution_log` (guard: AST/text scan of table names). Steps, each printing a line: verify the three `run_manifest.json` files (input sha256s match the files on disk; refuse otherwise); refuse if any `(symbol, trading_day)` rows already exist unless `--replace`, in which case delete that day's rows table by table, inside one transaction if the client allows, and record the superseded `run_id`s in the ledger row; batch upserts of ≤ 1,000 rows; after loading, **read back** `count(*)` per table for the day and compare with the CSV row counts — `LOAD PASS <table> rows=<n> == csv=<n>` per table, `LOAD FAIL` on any mismatch (exit 1); one `script_execution_log` row with `kind=run`, `product=tape_day`, `status=OK|FAIL`, `run_id`. Windows-safe, stdlib + the engine's client only.

## 2. Build (Sonnet) — tester first

Fixtures: synthetic `out_`, `cyc_`, `chain_` directories produced by the T1a/T1b generators (reuse them; do not write new generators) with a corrupted manifest variant and a pre-existing-day variant; a **fake client** that records every call (table, op, rows) and answers count queries from what it received.

| Guard | PASS | Mutant (caught 5/5, with control) |
|---|---|---|
| `db-ddl-columns` | DDL column set per table == the CSV header set from `minute.py`/`cycle.py`/`events.py`/`chain_events.py` + provenance + key columns, exactly | M-T1DB-COLUMN-DROPPED |
| `db-ddl-access` | migration text: RLS enabled, one `merdian_ro` SELECT policy, `REVOKE ... FROM anon, authenticated`, per table | M-T1DB-NO-REVOKE, M-T1DB-RLS-OFF |
| `db-no-join` | migration + loader: no tape↔chain join, no outcome references | M-T1DB-JOIN-VIEW |
| `load-manifest` | corrupted manifest → refuse before any write (fake client saw 0 writes) | M-T1DB-MANIFEST-IGNORED |
| `load-counts` | rows written per table == CSV rows; read-back count check prints PASS; a fake that drops one row → `LOAD FAIL`, exit 1 | M-T1DB-COUNT-SKIPPED |
| `load-replace` | existing day without `--replace` → refuse, 0 writes; with `--replace` → delete then insert, superseded run_id in the ledger row | M-T1DB-SILENT-OVERWRITE |
| `load-provenance` | every written row has `run_id`, `code_sha` (== `git rev-parse HEAD` of the worktree), `source`, `loaded_at`; one ledger row | M-T1DB-NO-LEDGER |
| `load-tables-only` | AST/text scan: loader names only `tape_*` tables and `script_execution_log` | M-T1DB-WRITES-GEX |
| `t1db-isolated` | not imported by the runner, not shipped by `install.sh`; no `.env` read in tests | M-T1DB-RUNNER-IMPORTS |

Add to `tests/run_offline.sh` (step count before → after). Each mutant ×5.

## 3. Evidence to report, then stop

- Housekeeping lines; plan; files and commits; branch `tape/t1-db` pushed to **`tape-staging` only**, head sha.
- Guard table with the 5/5 lines; step counts.
- **Operator commands, in order, PowerShell:** (1) how to apply the migration (the engine's usual path — SQL editor paste or `psql`; say which and answer the SQL editor's RLS prompt to match the DDL); (2) the post-apply access check and its PASS lines; (3) `load_day.py` for 2026-11-02 and for 2026-11-03 with the `LOAD PASS` lines expected; (4) a read-back query for the operator, e.g. rows per table per day, to paste back.
- Anything not verifiable; slips. `/cost` pasted by the operator.

## Rules (binding)

One CC process; worktree only; no `.env` reads; no database connection from you; never push to `origin`; push only `tape/*` to `tape-staging`; no force push; no S3, Dhan, network, production or retail box; no tape↔chain join anywhere; no order placement code, ever.
