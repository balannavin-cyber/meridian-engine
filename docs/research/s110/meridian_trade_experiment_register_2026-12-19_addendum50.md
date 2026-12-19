<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum50.md -->

# MERIDIAN TRADE experiment register, addendum 50: old scheduled jobs removed; corrections to addendum 48

Engine lane, Sat 19 Dec 2026, written 12:24 IST.

## 1. Corrections to addendum 48 (its counts were wrong)

`cron.job` held **29** rows, not 30. **23** commands carried the plain-text secret, not 25. **25** jobs were inactive, not 26: the 23, plus job 19 (the old cleanup) and job 38 (a duplicate of job 39).

## 2. Done by the operator (pasted evidence, 12:24 IST)

| Step | Evidence |
|---|---|
| Old Supabase functions | 12:15 screenshot: three deployed, each last updated 10 months ago (`ingest_breadth_intraday`, `ingest_equity_eod`, `ingest_option_chain`). 12:17: `ingest_breadth_intraday` showed 0 invocations since its last deploy. The engine found no call to a function address or to that secret in the repository |
| Inactive jobs removed | `select jobid, cron.unschedule(jobid) ... where active = false`: 25 rows, all removed = true (jobs 9 to 19, 30 to 38, 40 to 44) |
| Check | `cron.job` now holds 4 rows, all active: 39 (no name, 12:05 UTC weekdays), 46 `prune-market-ticks`, 47 `p3b_invariants`, 48 `gross_pin_parity` |

The secret no longer sits in the job table.

## 3. Open

- **The three functions: deletion not yet confirmed by pasted evidence.** At 12:19 the delete dialog for `ingest_breadth_intraday` was open; the engine advised downloading each function's code first, kept on the operator's PC only. Until all three are deleted (or their secret changed), the value shown in the conversation at 12:12 still opens them.
- Job 48 (`gross_pin_parity`) is finished work and still scheduled.
- Tech-debt rows at close: a secret was stored in plain text in scheduled-job commands; the functions' source is not in the repository.
