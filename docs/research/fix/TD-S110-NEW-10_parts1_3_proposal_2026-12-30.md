<!-- pk: lane=fix; git=meridian-engine:docs/research/fix/TD-S110-NEW-10_parts1_3_proposal_2026-12-30.md -->

# TD-S110-NEW-10 parts 1 and 3: proposal (fix lane FIX1, 30 Dec 2026)

**Status: PROPOSAL. Nothing is built.** Part 2 (the alerts name a Dhan refusal) was merged as #203 (`ba20316`); it closes when tonight's box pull is read back. This note covers the other two parts:
- **Part 3, the pre-open skip.** The engine asked for this first.
- **Part 1, the subscription end date.** It is written with the date as a parameter, so it needs only the value from the operator.

Code was read on `main` `ba20316`.

---

## Part 3: the pre-open skip exits 0, so that a CRITICAL means a fault

### What the code does now

`run_merdian_shadow_runner_aws.py` `main()`:
- It waits up to `CYCLE_WAIT_S` = 120 s for this cycle's chain run (`S98_CYCLE_WAIT`, ruling S98-E).
- If no chain run is found, it ends **exit 1 `SKIPPED_NO_INPUT`**. The error reads "S98_CYCLE_WAIT no chain run at or after <floor> within 120s; newest ts …".
- The runner never asks why the chain is missing.

`monitor_orchestrator_health.py` reads `exit_code` alone; the S102 R49 comment says so. Any exit 1 pages CRITICAL. Rulings S99-H and S100-I set the rule: a skip that is meant to be benign exits 0.

### What the ingest can do in the same cycle

`ingest_option_chain_local.py` has 14 exits. **On a trading day it never skips benignly.**
- Every non-success exit is exit 1: DATA_ERROR, DEPENDENCY_MISSING, or the Dhan classification (SUBSCRIPTION_LAPSED / TOKEN_EXPIRED).
- The only exit 0 apart from SUCCESS is HOLIDAY_GATE, and the runner exits before that on the same calendar.

Cron, from `docs/registers/aws_crontab.txt` lines 5–8 and 13:
- The ingest for each index runs every 5 minutes from 03:00 UTC (08:30 IST).
- The runner runs `*/5 03-09`, in the same minute.

**So, from code, a runner no-input cycle on a trading day is one of three cases:**

| Class | The ingest's ledger rows in the same 5-minute cycle | What it is |
|---|---|---|
| **K1** | at least one ended non-zero, or never finished | the ingest failed (28 Dec: SUBSCRIPTION_LAPSED) |
| **K2** | all ended 0 (SUCCESS) | the ingest wrote, but after the runner's 120 s wait ran out: a late chain |
| **K3** | no ingest row at all | the ingest never started: a schedule or box fault |

None of the three is a "plain pre-open skip" by construction. The only candidate is **K2 before 09:15 IST**: the pre-open chain arriving late, which would be a cycle with nothing wrong.

The TD entry says the pre-open skip "pages CRITICAL by design". The engine's record of 28 Dec (AR §D.65.21) says the operator had never received those alerts. Those two statements disagree, and a measurement settles it. **This proposal does not assume there is a plain pre-open skip.**

### Step 0: one read, sent to the engine first

- **What it returns:** counts, slots and statuses only.
- **Window:** every day from 26 Oct (the first live day of the cycle wait) to 29 Dec. That includes reserved index-days, though the ledger rows are runner-level and carry no index figure.
- **Access record:** the engine enters it first. No `error_message` is selected.

```sql
SELECT slot, k, count(*) AS runner_rows, count(DISTINCT d) AS days, min(d) AS first_day, max(d) AS last_day
FROM (
  SELECT r.invocation_id,
         (r.created_at AT TIME ZONE 'Asia/Kolkata')::date AS d,
         CASE WHEN (r.created_at AT TIME ZONE 'Asia/Kolkata')::time < time '09:15'
              THEN 'a_before_0915' ELSE 'b_0915_on' END AS slot,
         CASE WHEN count(i.invocation_id) = 0 THEN 'K3_no_ingest_row'
              WHEN bool_or(coalesce(i.exit_code, -1) <> 0) THEN 'K1_ingest_failed_or_unfinished'
              ELSE 'K2_ingest_ok' END AS k
  FROM public.script_execution_log r
  LEFT JOIN public.script_execution_log i
    ON i.script_name = 'ingest_option_chain_local.py'
   AND date_bin('5 minutes', i.created_at, timestamptz '2026-01-01 00:00+00')
     = date_bin('5 minutes', r.created_at, timestamptz '2026-01-01 00:00+00')
  WHERE r.script_name = 'run_merdian_shadow_runner_aws.py'
    AND r.exit_reason = 'SKIPPED_NO_INPUT'
    AND r.created_at >= timestamptz '2026-10-26 00:00+05:30'
    AND r.created_at <  timestamptz '2026-12-30 00:00+05:30'
  GROUP BY r.invocation_id, r.created_at
) x
GROUP BY slot, k
ORDER BY slot, k;
```

**The line, stated before the read:**
- **(i) If `a_before_0915 / K2_ingest_ok` is absent or 0 rows:** there is no plain pre-open skip. Every no-input CRITICAL in the window was a real fault.
  - Part 3 is **closed by measurement with no code change**.
  - Since #203, the CRITICAL names a Dhan refusal when one is the cause.
  - The TD's "by design" is recorded as REFUTED.
- **(ii) If it is 1 row or more:** build the branch below for exactly that case, and nothing else.
- **Any K2 row at 09:15 or later is not this branch.** A late chain in session is a fault, and it keeps exit 1. Its count is reported to the engine as a finding.
- **What the read cannot see:** a cycle that failed before it wrote a ledger row. The runner's ledger opens first in `main()`, so a crash before that leaves no row. Such a cycle is not counted here. The monitor's NOT_FIRING alarm covers it.

### Step 1, only if the line gives (ii): the change

In the runner's no-input branch, after the wait, read this cycle's ingest ledger rows. This is one PostgREST call: `script_name=eq.ingest_option_chain_local.py`, `created_at=gte.<cycle floor>`, selecting `exit_code,exit_reason` only.

| Condition | Exit | Reason | Error text |
|---|---|---|---|
| before 09:15 IST, every ingest row this cycle ended 0, at least one row | **0** | `SKIPPED_NO_INPUT` | `pre-open: ingest ok, chain not in within 120s` |
| any ingest row this cycle non-zero or unfinished | 1 | `SKIPPED_NO_INPUT` | as now, plus `ingest failed this cycle: <reasons>` (reason names only) |
| no ingest row this cycle | 1 | `SKIPPED_NO_INPUT` | as now, plus `no ingest row this cycle` |
| 09:15 or later, ingest ok | 1 | `SKIPPED_NO_INPUT` | as now |
| the ledger read fails | 1 | `SKIPPED_NO_INPUT` | as now, plus `ingest ledger unread` |

The last row is deliberate: failing closed here keeps today's alarm, and nothing becomes quieter by accident.

**Tests (written first, red on `main`):**
- **P1:** before 09:15 with the ingest OK → exit 0, and no CRITICAL from `HealthMonitor` fed that row.
- **P2:** 28 Dec shape (ingest SUBSCRIPTION_LAPSED) → exit 1, and the text names the reason.
- **P3:** no ingest row → exit 1.
- **P4:** 09:20 with the ingest OK → exit 1.
- **P5:** the ledger read raises → exit 1.
- **P6 (boundary):** 09:14:59 → exit 0; 09:15:00 → exit 1.

The tests are run on Python 3.10 and 3.13, with mutants on the 09:15 comparison, the "all ended 0" test and the fail-closed branch.

**Deploy:** the runner is in the capture path, so it goes in a box pull between 16:30 and 07:45 only. There is no crontab change. The first live check is the next trading day's 08:30–09:10 ledger rows.

---

## Part 1: the subscription's end date, with a warning a week ahead

### Where it goes

`preopen_probe.py` already runs once each trading day at 09:09 IST (`39 3 * * 1-5` UTC, crontab line 70). It is the access check: it already pages on SUBSCRIPTION and TOKEN failures, through `telegram_utils.send_critical`. The end-date check belongs there, so there is no new job and no new schedule.

### The parameter

One `merdian_parameters` row, `value_type 'text'`, read with `core.parameters.get_parameter_text`. The value is an ISO date. The engine prepares the SQL; the operator runs it when he has the date.

```sql
INSERT INTO public.merdian_parameters
    (key, value_text, value_type, category, description, valid_from, changed_by, change_reason)
VALUES
  ('dhan.data_api.paid_until', '<the date the operator gives, YYYY-MM-DD>', 'text', 'broker_access',
   'Last day the Dhan data-API subscription is paid for (IST). preopen_probe.py warns from 7 days before.',
   now(), 'operator', 'TD-S110-NEW-10 part 1');
```

The value is left out here because only the operator has it. This SQL is a shape for the engine's file, not a statement to run, and it is not sent as runnable until the date is filled in. A renewal is a new row with the old one's `valid_to` set, the table's usual as-of rule (ADR-031).

### Behaviour in the probe (one function, `subscription_notice(today_ist, read)`)

| State | Probe output |
|---|---|
| more than 7 days left | nothing sent; ledger notes `paid_until <date>, <n> days` |
| 7 days or fewer, up to and including the last day | **WARN** once a day: `Dhan data API paid until <date>: <n> days left. Renew before then.` |
| past the date | **CRITICAL** once a day: `Dhan data API paid until <date>: lapsed <n> days ago.` |
| parameter missing or not a date | **WARN** once a day: `Dhan data API end date not set (dhan.data_api.paid_until).` |

- **Absence is not a verdict:** a missing date warns instead of reading as fine.
- The probe's existing broker checks run either way. The notice never changes the probe's exit or its verdict on access.

**For the engine to rule:** whether "not set" warns every trading day until the operator gives the date. As proposed it does, so it would start the day after deploy.

**Tests:** N1–N5, one per row above plus the 7-day boundary, with the date injected and no network. Mutants on the 7-day comparison and the missing-date branch.

**Deploy:** the probe runs at 09:09 and is not in the capture path, so ordinary deploy hours apply. It waits for the engine's GO and for the parameter row.

---

## Ask of the engine
1. **Part 3:** enter the step 0 read in the access register, then the operator runs it. I write step 1 only if the line gives (ii).
2. **Part 1:** GO to build N1–N5 and the probe change now, with the date left as the parameter. Rule on whether "not set" warns daily.
