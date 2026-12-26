# CC prompt: tape live, timestamp-width fix at the writer boundary + rebuild-cost options (analysis only), Sat 2026-11-07

Paste into the Claude Code session opened in `C:\wt-tape-live` (PowerShell, Windows, Python 3.12, branch `tape/live-l0`, head `0a1c681`). Model routing: plan on Opus, write the plan to a file, **STOP**; the operator switches `/model` to Sonnet himself, then you build. **Do not `/clear` between plan and build.**

**Why this exists (measured, 2026-11-07).** On the production box (Python 3.10.12) the recorded-day replay of 2026-11-06 exited 2 on the first real chain export with `ValueError: Invalid isoformat string: '2026-11-06T03:10:06.43966+00:00'`. Postgres drops trailing zeros from `timestamptz` text, so a value can carry 1 to 5 fractional digits. Python 3.10 `datetime.fromisoformat` accepts only 0, 3 or 6 digits; 3.11 and later accept all. `merdian_compute/tape/chain_events.py` `parse_ts` calls `fromisoformat` and is reached through `services/tape_live/wall_source.py` `runs_from_snapshot_csv` -> `chain_events.build_runs`. The 42-step suite passed 42/42 on the box because no fixture has such a width. On this machine (3.12) the defect does not reproduce, so **a guard that only runs the parser cannot fail here**: the guard must assert a property of the strings that does not depend on the interpreter (Rule 0: the check must be able to fail). In the real export, 675 of 11,789 NIFTY values and 934 of 16,261 SENSEX values had a non-6-digit fraction (these are counts from the box, not from this machine).

**Scope line (binding).** Worktree `C:\wt-tape-live`, branch `tape/live-l0`. `origin` = `meridian-engine`: **never push to it** (the operator pushes branches there himself). `tape-staging` = `balannavin-cyber/meridian-tape-staging`: push **only** `tape/*` branches, no force. Never commit `.env` or `.claude/settings.json`; add files by explicit path. **No network, no S3, no database, no Supabase, no production box, no retail box.** You may read `C:\tape_data\` read-only. You write only under `services/tape_live/`, `tests/`, `docs/tape/`. **Do not modify `merdian_compute/tape/chain_events.py` or any other file under `merdian_compute/` or `services/tape_offline/`, `services/tape_scoring/`, `services/tape_runner/`**: T1b is shared with the pre-registered scoring chain and the engine stream owns it. The fix lives in the writer's own boundary. Standard library only, Windows-safe.

**Pre-registration discipline (v0.4, binding).** No code reads or writes spot outcomes. This task changes no label rule and no threshold.

## 0. Housekeeping (print each PASS line)

1. `git status --porcelain` empty; `git rev-parse --short HEAD` = `0a1c681`; `git remote -v` quoted.
2. Re-read `services/tape_live/wall_source.py`, `writer.py`, `verify_day.py`, `cli.py`, `merdian_compute/tape/chain_events.py` (`parse_ts`, `build_runs`), `core/ts_parse` (the S92 shared PostgREST timestamp parser and `tests/test_ts_parse_core.py`), `tests/test_tape_live.py`, `tests/tape_live_mutants.py`, `tests/run_offline.sh`.

## 1. Plan (Opus): write `docs/tape/L0_ts_width_plan.md` before any code

**A. Inventory.** Grep `services/tape_live/` and everything it imports from `merdian_compute/tape/` for `fromisoformat`, `strptime`, `datetime.` parsing and any other place a timestamp string is turned into a datetime. For each: file and line, **where the string comes from** (a CSV we exported from the database, text from PostgREST or psycopg, a file the writer wrote itself, the raw tape segments), and whether it is safe on Python 3.10 for fractions of 1-6 digits, with the evidence (quote the line, or run it). The replay on the box got past `build_runs` after padding and ran the whole raw side, so the raw-segment parsing is believed safe; say what in the code makes that so rather than restating the belief.

**B. Fix design.** One function in `wall_source.py` that normalises the `ts` field of every snapshot row to a form with a fraction width of 0, 3 or 6 (pad right with zeros to 6; never truncate; offset and `T` preserved), applied to rows **before** they reach `chain_events.build_runs`, for both `runs_from_snapshot_csv` and any live-path reader added later. Pure string operation (regex), no dependence on the interpreter version. Reject a fraction wider than 6 digits with a clear error (never round). State why not `core.ts_parse` or a monkeypatch of `chain_events.parse_ts` (or choose them and justify).

**C. Guards and mutant.** Add to the existing `live-*` guards (the suite stays at 42 steps; the mutant count goes from 22 to 23):

| Guard | PASS | Mutant (caught 5/5, each with a control) |
|---|---|---|
| `live-ts-width` | a fixture CSV with planted fractions of 0, 1, 2, 3, 4, 5 and 6 digits (including the real string `2026-11-06T03:10:06.43966+00:00` and one ending in 0 that Postgres would have dropped, e.g. `.4396+00:00`) gives, **for every row handed to `build_runs`**, a fraction width in {0, 3, 6}, the **same instant** as the unpadded string (compare epoch values computed independently by the generator from integer arithmetic, not by the code under test), and the same runs, walls and wall OI as a hand-computed expectation; a 7-digit fraction raises; a value with no fraction passes through unchanged | M-L-TS-NOT-NORMALISED (the normaliser returns its input), M-L-TS-TRUNCATES (cuts to 3 digits, which changes the instant) |

The guard must be able to fail on Python 3.12: the width assertion is on the strings, not on whether `fromisoformat` raises. In the plan, show the mutant failing on 3.12 before you rely on it. If the box's Python 3.10 is available to you through nothing but the operator, say so; do not pretend to have run 3.10.

**D. Rebuild-cost options, analysis only (no code).** Write `docs/tape/L2_rebuild_options.md`. Measured facts from the production box, recorded-day replay of 2026-11-06 under `nice -n 15`: per-cycle time 4.5-12 s through the morning, 17-19 s after 14:35; **the 14:35 cycle took 235.55 s** because `subscriptions_143300` arrived and the writer rebuilt both symbols (`rebuilds` in `run_manifest.json`: trigger `subscriptions`, at 875, NIFTY and SENSEX); peak writer memory 522 MB (max RSS 534,612 kB); a live cycle is 300 s. For each of the three options (**extend the token map without a rebuild**, **label from the pre-rebuild state and rebuild after the label is written**, **rebuild in the background while the cycle labels from the old state**) give: what the code change is (modules and functions), the expected rebuild-time share of a 300 s cycle with your reasoning, the effect on O-2 (a grid point missed during a rebuild stays absent and is counted `missing`; never back-filled), what could make the label differ from the label the final tables would give (O-1 causes), the guard and mutant it needs, the memory effect, and what you could not determine without market-hours data. Check the claim that only the **subscription change itself** forces a rebuild and list every trigger in `writer.py` that does. End with a recommendation and the measurement that would change it. **Do not build any option.** The operator rules on it.

Write the plan, **STOP**.

## 2. Build (Sonnet), tester-first

Write the guard and the two mutants first; show them failing against the current code (the guard fails because rows reach `build_runs` with 5-digit fractions; the width assertion fails on 3.12); then the fix. Then run the whole `tests/run_offline.sh` equivalent as the repo does on Windows (Python tests directly, R-1 override as before), every mutant ×5 with its control, and the fixture suite that already exists must stay green. Windows: no `ulimit`.

## 3. Evidence to report, then stop

- Housekeeping PASS lines; the inventory table from section 1A; the plan file names.
- The guard failing before the fix (show the output) and passing after; mutant results (caught of planned, per mutant, with controls); the new totals (suite steps 42, mutants 23).
- `git diff --stat` for the fix; confirm in one line that **no file outside `services/tape_live/`, `tests/` and `docs/tape/` changed**.
- The branch pushed to `tape-staging` only; head sha.
- `docs/tape/L2_rebuild_options.md` summary: the recommendation in three sentences and the one measurement that would change it.
- Anything this prompt could not settle, listed, with your proposed default.

Do not build the page, the S3 poller, the Supabase client, the production install, a rebuild option, or anything that runs during market hours.
