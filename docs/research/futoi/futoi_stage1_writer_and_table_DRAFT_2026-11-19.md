# Live futures OI Stage 1: writer and operator-only table (DRAFT, 2026-11-19)

**Status:** DRAFT, gated on the Stage 0 report (`cc_prompt_futoi_stage0_probe.md`). Not a build authorisation. Items marked **[S0]** are filled from that report. Implements §1 and Stage 1 of `futoi_live_ingest_and_display_design_DRAFT_2026-11-19.md`; nothing here computes or displays.

## 1. Shape

| Item | Draft |
|---|---|
| Process | New script `capture_futures_oi_1m.py`, its own cron line. The existing `capture_index_futures_snapshot_local.py`, `index_futures_snapshots` and every basis consumer are untouched |
| Call | One `POST /v2/marketfeed/quote` a minute carrying all six contracts (NIFTY and SENSEX: near, next, far). One request, so one slot of the shared 1-a-second quote limit |
| Second within the minute | Chosen from the engine's own quote and LTP call times, read from the runner and cron (CC plan, item 1), so the two never share a second. Draft: :30 |
| Session | 09:15 to 15:30 IST each minute, plus one read at 15:40. Gated on `trading_calendar` the way the spot capture is |
| Contracts | Same resolver filter as the existing futures capture, first three expiries on or after today, resolved once per session. Fewer than three for a symbol: write what resolves, log a WARNING, never substitute |
| Row time | `ts` = start of the IST minute the read belongs to, stored as real UTC. `captured_at` = when the response arrived. `last_trade_time` kept if Stage 0 shows it **[S0]** |
| OI unit | Stored exactly as delivered; unit recorded in the table comment **[S0]** |
| On 429 or timeout | That minute is skipped and logged; no retry inside the minute. A gap stays a gap |
| Off switch | `MERDIAN_FUTOI_1M_ENABLED=0` in `.env` makes the script exit 0 before any call; or comment the cron line |
| Heartbeat | One `script_execution_log` row per run in the existing ExecutionLog convention (CC plan confirms the contract) |
| Size | 6 rows a minute × 377 reads = 2,262 rows a session; roughly 0.4 MB a day with the key index, about 100 MB a year. Disk on the box is not involved (rows go to Supabase) |

## 2. Table (draft DDL; the operator applies it)

MR-FOI1 §8 records that the engine stream authors grants. This lane created the `fyers_*` tables itself, so which rule applies here is the operator's call before this is applied.

```sql
create table public.futures_oi_1m (
  ts              timestamptz not null,
  symbol          text        not null check (symbol in ('NIFTY', 'SENSEX')),
  expiry_rank     smallint    not null check (expiry_rank between 1 and 3),
  expiry_date     date        not null,
  security_id     text        not null,
  ltp             numeric,
  oi              bigint,
  volume          bigint,
  last_trade_time timestamptz,
  source          text        not null default 'dhan_quote',
  captured_at     timestamptz not null default now(),
  primary key (symbol, expiry_date, ts)
);
```

```sql
alter table public.futures_oi_1m enable row level security;
```

```sql
create policy merdian_ro_select on public.futures_oi_1m for select to merdian_ro using (true);
```

```sql
grant select on public.futures_oi_1m to merdian_ro;
```

```sql
comment on table public.futures_oi_1m is
  'Live index futures quote, one row per contract per minute. ts = start of the IST minute the read belongs to, stored as real UTC (09:15 IST = 03:45+00). oi and volume exactly as the Dhan quote delivers them. Operator-only: no anon, no retail role. Writer capture_futures_oi_1m.py.';
```

Post-apply check. A `merdian_ro` read without a policy returns 0 rows and no error (TD-S94-NEW-1), so this checks the privilege and the policy count; a row read through `bin/roq.sh` follows once the first row exists:

```sql
select has_table_privilege('anon', 'public.futures_oi_1m', 'select') as anon_can_read,
       has_table_privilege('merdian_ro', 'public.futures_oi_1m', 'select') as ro_can_read,
       (select count(*) from pg_policies where tablename = 'futures_oi_1m') as n_policies;
```

## 3. Deploy and rollback

- **Class:** a new process and a new table, with the live path untouched, is a sidecar by the roadmap's classes. It still shares the Dhan quote limit with live capture, so it deploys in the S90-J capture window (weekdays 16:30 to 07:45 IST, or a weekend), with a dry run first.
- **Order:** table (operator, SQL editor) → code by pushed commit and `git pull --ff-only` in `~/meridian-engine` from the operator's terminal → `--dry-run` once (prints the six rows it would write, writes nothing) → crontab line added by temp-file install with a backup → first live minute checked next session at 09:16 IST.
- **Rollback, written before deploy:** restore the crontab backup (stops all calls); `git revert --no-edit <the one commit>`; the table can stay (nothing reads it) or `drop table public.futures_oi_1m;`.
- **Exit for Stage 1 (design §5):** five sessions captured, rows per contract per session counted against 377, every gap listed.

## 4. CC plan prompt (after 15:40 IST; plan only, no code yet)

Start command (production box, plain SSM shell):

```
cd ~/meridian-cc && git pull --ff-only && claude
```

Prompt to paste (final wording after the Stage 0 report; **[S0]** lines get filled then):

```
PLAN ONLY. Write one file, docs/research/futoi/stage1/futoi_stage1_writer_plan.md, and print it. No other file, no code, no commit, no push, no database write, nothing in ~/meridian-engine. Reads through bin/roq.sh as merdian_ro only. ulimit -v 700000 on any Python.

Read first: docs/research/futoi/stage0/futoi_stage0_probe_2026-11-19.md and sample_response.json.

The plan must answer, each with file and line citations from this tree:
1. Every place the engine calls a Dhan quote or LTP endpoint during the session (script, cron line or runner step, the second within the minute or cycle it fires, how many calls). From that, the second within each minute at which a new once-a-minute quote call cannot coincide with any of them. If the timings are not fixed enough to guarantee that, say so and propose the spacing guard instead.
2. The resolver in capture_index_futures_snapshot_local.py: the exact change needed to return the first three expiries per symbol, as a function in the NEW script (no edit to the existing file).
3. How existing writers load .env, write to Supabase (client, upsert call, on_conflict form), gate on trading_calendar, and record to script_execution_log. The new script copies those patterns; name the file each pattern is taken from.
4. The new script capture_futures_oi_1m.py, as a function list with inputs and outputs: resolve, one quote call for six contracts, row build (ts = IST minute start in UTC; fields [S0]), upsert on (symbol, expiry_date, ts), --dry-run, the MERDIAN_FUTOI_1M_ENABLED off switch, behaviour on 429 / timeout / fewer than three contracts.
5. The cron line in the env-loading form the other lines use, and the crontab install steps (backup, temp file, diff read back).
6. Tests that can fail: a recorded Stage 0 response replayed through the row builder (fields equal the sample); a 429 fixture (no row, no retry, exit code); an expiry-day fixture (rank shifts the next session); a clock fixture (09:14 no call, 09:15 call, 15:30 call, 15:31 no call, 15:40 call).
7. The written rollback.
8. NOT VERIFIED list.
Do not propose anything outside these eight items.
```
