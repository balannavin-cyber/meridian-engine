# RUNBOOK: Change the trading calendar (add, remove or correct a holiday or a special session)

| Field | Value |
|---|---|
| **Operation** | Change a date in `trading_calendar.json` and carry it to the database table and to the tape repository |
| **Frequency** | Once a year for the new list, and on any exchange circular |
| **Environment** | Git first; then the production box; Supabase; `meridian-tape-staging` |
| **Prerequisites** | The exchange's own circular, read, not recalled (CLAUDE.md Rule 18) |
| **Expected duration** | 10 minutes, and one look the next morning |
| **Who can do this** | A lane writes the patch; the engine reviews; the operator merges and runs |
| **Last verified** | Not yet run end to end. Written 2026-12-28 from the code at `5d36c3e` |

## What reads what

- `trading_calendar.json` is the source. `trading_calendar.py` applies it in this order: **weekend, then holiday, then special session, then normal day.**
- `seed_trading_calendar.py` runs at 08:00 IST, Monday to Friday, and writes the next 14 days to the table `trading_calendar`.
- The holiday gates read the table. The tape recorder's gate (FX-01, once installed) reads its own copy of the json.

## Steps

### 1. Change the json, by a reviewed patch

Never change only the table. A day closed by hand in the table is opened again by the next 08:00 run if the json still reads it as open.

### 2. Merge, then update the box before 08:00 IST

On the production box: `git pull --ff-only` in the deploy tree.

### 3. Let the 08:00 run apply it, then read it back

- The seeder's line in `cron.log` names each day it closed: `<date>: an open row was closed (<name>)`, then `open rows closed for closed days: <n>`.
- Read the row in Supabase: the date, `is_open`, `is_special_session`, `holiday_name`.
- For a change that must hold before the next 08:00 run (a holiday tomorrow), ask the engine for the one-row statement. Do the json as well.

### 4. Copy the json to `meridian-tape-staging`

The recorder's calendar is a separate copy. Until this is done, the recorder does not know the change.

### 5. A special session needs its flag

From `5d36c3e` the seeder closes any open row on a day the json reads as closed, **unless `is_special_session` is true.** A special session entered by hand must have `is_special_session = true`, or the next 08:00 run closes it.

## Traps

- **A special session on a holiday or a weekend reads closed**, because rules 1 and 2 come before rule 3. Adding it to `special_sessions` is not enough. Friday 29 October 2027 is in the json as a holiday, so Muhurat 2027 meets this.
- The seeder looks 14 days ahead. A date further away has no row yet; that is normal.
- A failed close step makes the seeder exit 1 before it writes the open days (follow-up owed by the fix lane, 28 Dec 2026). Nothing alerts on that exit.

## Related

CLAUDE.md Rule 18; ADR-020 Amendment A; fix register FX-01, FX-04, FX-05; `docs/research/s111/rulings_s111.md`.
