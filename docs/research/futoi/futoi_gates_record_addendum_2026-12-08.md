# FUTOI gates record, addendum: 2 Dec – 8 Dec 2026

Continues `claude/futoi/futoi_gates_record_2026-11-30.md` (last updated 2 Dec 16:53). Lane FOI3. Branch `foi/live-ingest`.

## Daily verdicts (old grid, 377 points)

| Day | Verdict | Rows | Peak RSS | Notes |
|---|---|---|---|---|
| 30 Nov | FAIL `row_count_mismatch` (correct) | n/a | n/a | exit 2 at 09:06 (scrip-master read, hotfix 1); latch 11:02–12:53 (connect, hotfix 2) |
| 1 Dec | pass | 2,262 | ~33.5 MB | February contracts first in the scrip master (C 4 → 6) |
| 2 Dec | pass | 2,262 | ~33.5 MB | |
| 3 Dec | pass | 2,262 | 33,472 kB | first day started by the timer |
| 4 Dec | pass | 2,262 | 33,604 kB | |
| 7 Dec | pass | 2,256 | 33,472 kB | 15:30 had no rows for any contract. **Corrected 28 Dec 2026:** Dhan did **not answer** at 15:30. `counters.json` for 7 Dec shows 15:30 attempted with its no-response bit set (G = 377, one instance), so the minute was left out of the expected rows and the day passed. The earlier reading here, "b = 6 (Dhan answered OK with no quote blocks)", was **inferred** from the verdict arithmetic and never checked; it was wrong. The check read only the per-minute bits, which all contracts share, not the day's `b` count, which mixes in NIFTY (a reserved day). Also the first day of the 15:45 close: 15:41–15:45 not captured. |

## Operations

- **Timer** `futoi-1m.timer` enabled 2 Dec 16:54, `OnCalendar=Mon..Fri 09:10 Asia/Kolkata`. First fire 3 Dec 09:10:01 IST (`TriggeredBy: futoi-1m.timer`). The NEXT column reads `n/a` while the service is active; it re-arms after the run ends (checked 4 Dec 06:26).
- **3 Dec Dhan token incident.** The 08:20 IST auto-refresh did not run (`.env` last written 06:37 IST). The profile check returned 401. The timer was stopped. The engine lane minted a token at 08:41 IST (valid to 04/12 08:41). The check returned 200 and the timer was restarted. The day ran clean. The timer and writer only read the `.env` (`ProtectHome=read-only`) and cannot have caused the refresh failure; the refresh job is the engine lane's. 4 Dec and 7–8 Dec refreshes ran at 08:20.
- **Token check command corrected 4 Dec.** The first version called a non-existent `creds.load()`. The working check uses `creds.read_dhan_credential(creds.DEFAULT_ENGINE_ENV_PATH)` and prints only the HTTP status and `tokenValidity`.

## G2f: session hours (SEBI circular of 15 Oct 2026, para 4.2.4, in force 7 Dec 2026)

**Trigger.** Index derivatives trade until 15:45 IST on all days; on expiry days the expiring index contracts stop at 15:30. Before that, F&O traded until 15:40 from 3 Aug 2026. The writer's grid (09:15–15:30 plus 15:40) was built for a 15:30 close. Raised by the operator 8 Dec 02:56; build ordered at once.

**Design.** One union grid every day: 09:15–15:45 plus 15:55 (392 points). A contract expiring today is scheduled 09:15–15:30 plus 15:40 (377); the others all 392. Each request carries only the contracts scheduled at that point. Expected rows are summed per point from `n_sched`, which is persisted in `counters.json` at session start. Counters files without it (earlier days) are read as C at every point. G and the bitmap hex width are derived from the grid. A new heartbeat field, `rows_expected_so_far`, is added. The first version of the prompt (03:00) lacked the expiry-day rule and was replaced at 03:40 after the operator required the circular to be read.

**Prompt.** `claude/futoi/cc_prompt_futoi_g2f_grid_1545_v2.md`. A frozen-file change request was approved by the operator, limited to G, the hex width and the grid shape.

**Commits.** `13d5e70` (code, tests, mutants, logs), `5ad2de1` (red-first log only). Both pushed.

**Gates.**
- Old suite 17/17 and selftest 22/22. Live file 24/24.
- Anchors: 176 / 39 / 0 bad.
- Mutants 175/175 caught x1 (+7 new: GRID-END-1530, G-LITERAL, HEX-WIDTH-LITERAL, EXPIRY-SCHEDULE-IGNORED, EXPIRY-NO-POSTCLOSE, EXPIRY-WRONG-DAY, NSCHED-RECOMPUTED; three grid mutants re-targeted). 1 deferred (DISTINCT-LTP-FROM-TALLY, unchanged). Controls 39/39.
- `deploy/` and the unit template have no 15:40 or run-time-limit reference, so neither the unit nor the timer changed.

**Red-first.** CC first wrote a narrative "red-first" log by hand after the commit; it was rejected. The real run (the new live test file against a `git archive` of 7b17c79) gives FUTOI LIVE GUARDS FAIL 21/24. The three failures are exactly the G2f guards: `live-clock` (377, want 392), `live-restart-catchup` (265 calls, want 280 = 392 − 112) and `live-grid-schedule` (AttributeError `_n_sched_list`). Log: `docs/research/futoi/stage1/g2f_redfirst_live.log`.

**Not verified in review.** The report did not list the frozen file's changed lines, and the "recomputed by hand" comments beside the changed expected values were not seen (the edits were seds). To be checked before the lane close: `git show 13d5e70 -- tests/test_futoi_1m.py tests/futoi/fixtures.json`.

**Deploy.** 8 Dec 05:32 IST, before the market-hours window. `git archive 5ad2de1` to `~/futoi-1m-code`, `.code_sha` 5ad2de1, previous tree kept as `~/futoi-1m-code.prev`. Post-deploy check: `392 392 15:44 15:45 15:55`; the timer still fires at 09:10 IST. Rollback: `rm -rf ~/futoi-1m-code && mv ~/futoi-1m-code.prev ~/futoi-1m-code`.

**Expected from 8 Dec.** 2,352 rows on a normal day; 2,337 on 29 Dec (NIFTY DEC expires) and 31 Dec (SENSEX DEC). The verdict lands at about 15:56.

## Open

- ~~The 7 Dec b = 6 confirmation (`counters.json`).~~ Closed 28 Dec 2026: 15:30 was a no-response minute, not an empty answer (see the 7 Dec row).
- ~~Whether 15:30 recurs as an empty response (watch under the new grid).~~ Closed 28 Dec 2026: the premise was wrong. One unanswered minute a day was seen on 7, 14, 15, 18, 21 and 23 Dec (six of the ten days checked), never two in a row. From 28 Dec the verdict heartbeat lists them (`no_response_ist`).
- The relay to the engine: `claude/futoi/futoi_to_engine_2026-12-08.md`.
- The lane-close items in the main record are unchanged.
