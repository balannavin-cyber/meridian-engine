<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/S110_close_inputs_HANDOVER_2026-12-21.md -->

# S110 close inputs: hand-over for the documentation close

Engine lane (hub). Written Mon 21 Dec 2026, 10:19 IST (read from the clock), on the operator's instruction of 10:17 IST: the session has run long; put everything needed into one file so that the close can be done by protocol in this session or the next.

**This file is not the close.** S110 is open until the operator says it closes. It is the input for the close as laid down in `docs/operational/MERDIAN_Documentation_Protocol_v5.1.md` (Rule 3, engine close), the `doc-close` skill (register order) and `docs/operational/MERDIAN_PK_Protocol_v1.md` (P6, P4, P7).

**How far this file can be trusted.** S110 began Mon 7 Dec 2026. The engine's working context was compacted several times. Sections 2 to 4 are exact for 20 and 21 Dec (written from the work itself). For 7 to 19 Dec they are from the running summary and are marked "from summary": the closing session must check them against the register addenda and git before filing anything. Section 12 lists what was not verified.

---

## 1. One-paragraph state

S110 turned from stops and entry rules to position management (PM-1) and, on 20 and 21 Dec, to the operator's idea of reading the index's own candles. The candle alone adds nothing beyond distance (SPOT-1, SPOT-1b). Read together with open positions it does: in PM-1 stage 2 the day's first 45 minutes going against a position marks the worse holds in both indices, and the count of both-index leads (6 of 279) is above every one of 200 shuffles' 95th percentile (3). Turned into an entry rule (OPEN-1: at 10:00 sell only the side the 09:15 to 10:00 candle favoured) it made +62,678 on the thirteen weeks where both sides lost 20,857, beat 98 to 99.5 % of random side choices on each index, and does not rest on one or two weeks (OPEN-1R). All of that is in-sample. **OPEN-1X, the same rule on Apr 2025 to Mar 2026 with a verdict fixed in advance, was running on the box when this was written; its result is not in this file.**

## 2. Git, box and running jobs (exact, 21 Dec)

| Item | State |
|---|---|
| `meridian-engine` `main` | `a7cec49`, merge of PR #98 (OPEN-1X v1.1). Today's merges: #92 `752d34e` (stage 1 frozen clock), part 2b and part 2b v1.1 (two PRs, numbers not pasted to the engine), #95 `86198ad` (stage 2), #96 `03630d1` (OPEN-1), #97 `ef654e0` (OPEN-1X), #98 `a7cec49`. 20 Dec: #84 to #91. |
| Not yet in git | this file, and register addendum 94 onward if written after it. Everything else of 20 and 21 Dec under `docs/research/s110/` was delivered in the patches and merged |
| Box, running | `run_open1x.py` v1.1, started 09:18 IST under `nice -n 19` and `ulimit -v 700000`, log `runtime/s1/open1x.log`. NIFTY built (384 positions at 192 entries) by 10:12; SENSEX under way. By operator's ruling it ran in market hours (addendum 92) |
| Box, evidence files (`runtime/s1/`, not in git) | `PM1-S1A/S1B/S1C-<SYM>.json` (hashes in addendum 80), `PM1-S2-table.txt` (`8ddd6989…`), `OPEN1-entries.json` (`3aa041fe…`), `OPEN1X-entries.json` (when the run ends), logs |
| Market-hours read, measured | 09:17 baseline against 09:36 with the job running: SENSEX capture on its 5-minute schedule, slowest write 7 s both times, read round trip 2.9 s and 2.8 s, load average 0.35. First data point for the S108-J re-ruling |

## 3. Experiments of S110 and where each stands

| ID | What | State | Record (register addendum) |
|---|---|---|---|
| X1, PA-1b, CO-1, CARRY-1, PIN-1, LIFE-1, S1, S2a, S2B, margin view | stops, harvest, carry, lifecycle (7 to 18 Dec) | done (from summary) | addenda to 39 |
| ENTRY-1 | entry rules from Board, futures, breadth, price | frozen 19 Dec; result +5,928 on 21 positions; forward run held to after the Q1-R look (Feb 2027) as ENTRY-1F | 41 to 46 |
| RAND-1 | ENTRY-1 against random picks | done: NIFTY near the 90th place, SENSEX not told apart | 49 to 51 |
| SX-DIAG | why SENSEX loses | done | 52 to 55 |
| PM-1 stage 0 | what holding added after each point | done | 57, 58 |
| SPOT-1, SPOT-1b | candle counts; against chance | done; **the candle-alone line STOPS** | 61 to 67 |
| PM-1 stage 1 | readings at every observation (parts 1, 2a, 2b) | **complete**; six registered files | 68 to 80 |
| PM-1 stage 2 | do readings separate good holds from bad | **done**: 6 both-index leads against shuffles' median 1, 95th 3 | 81, 82 |
| OPEN-1 | first 45 minutes as the entry side | done, in-sample: +62,678 against −20,857 | 83 to 85 |
| OPEN-1R | where that result sits | done: not one or two weeks, sides or months | 87, 88 |
| **OPEN-1X** | the rule on unseen Apr 2025 to Mar 2026 | **running; result to be recorded** | 89 to 93 |
| OPEN-2 | adding the other side later on a read | idea registered, not defined | 86 |
| RE-1 | re-entry protocol | draft of 19 Dec; not frozen | 60 |
| Daily strong candle, strike beyond its origin | operator's point of 21 Dec 10:09 | offered as a test; **not registered** | none yet |
| Q1-R | the expiry lane's frozen look | untouched; one run about 21 Jan 2027, look early Feb | access register to addendum 24 |

**Findings the registers should carry (20 and 21 Dec):**

1. Gamma figures are stored about five minutes after the option quotes of the same run (measured 14 Oct: quotes under 1 min, gamma strikes and metrics 5 min; cycle history two thirds under 2 min, one third 5 to 6 min). The live Board's gamma reading is one run old at any moment. Design or delay: not established (addendum 75).
2. `market_spot_snapshots` ends at 15:14 or 15:15 each day; `hist_spot_bars_5m` stops in early June 2026. Candles in PM-1 were built to 15:15 on the operator's word; backfill and capture to the close are owed (addendum 71).
3. SENSEX's late put losses are not explained by a larger index move (fell more than NIFTY on 12 of 26 intervals, less on 14).
4. The Board's structure readings (gamma sign, wall cover, corridor, flip) earned no both-index lead in stage 2. A sold strike behind its wall was the worse state on NIFTY.
5. The entry sheet stores numbers to four decimals; a parity check must compare at the stored precision (addendum 79).
6. On random data of the same size about 27 of 279 cells earn a one-index lead: a one-index lead alone is close to worthless (addendum 81).

## 4. Inputs for the engine doc-close, in the `doc-close` skill's order

**Step 0, intake (v5.1 Rule 13; PK Protocol P6 step 1).** Lane close inputs and reports written since the S109 close, to be read and applied, with a taken-ID against each row, into `docs/registers/intake/I006.md` (the next number is to be confirmed from the folder):

| Lane | File | Engine has read it? |
|---|---|---|
| margin | `docs/research/margin/MR_MG1_close_inputs.md` (close accepted 18 Dec, `claude/engine_to_margin_close_accept_2026-12-18.md`); TD-MG1-NEW-1 to -6 taken over by the engine | yes |
| FOI | `claude/futoi/futoi_to_ofl_futures_block_2026-12-20.md`; FOI close inputs of the period in `docs/research/futoi/` | block read; close inputs to be read |
| OFL | `claude/ofl/ofl_to_engine_operator_view_report_2026-12-20.md` (changed after the engine read it) | **re-read needed** |
| fix | `claude/fix/FIX1_checking_pass_2026-12-19.md` | **not read** |
| retail, pin, expiry, parity, MALPHA | whatever each closed since 5 Dec | not checked |

**Step 1, ADR and Decision Index.** No ADR was written in S110 as far as the engine's record shows. Candidates the operator may want as decisions rather than register lines: the operator-first release rule and the `/tape` operator view (20 Dec); the ruling of 19 Dec that a sealed or automated research read of a reserved Q1-R day is not permitted; the waiver of addendum 92 (one job; the rule stands).

**Step 2, `tech_debt.md` (IDs `TD-S110-NEW-k`; read the file for the next free k, some were filed earlier in S110).** Proposed rows:

| Proposed | Row | Evidence |
|---|---|---|
| a | A scheduled-job `command` column holds a request-header secret; it printed once on 19 Dec. Never select that column; rotate the secret | from summary; fix lane FX items |
| b | `replay_situations.psql_json` wraps a query as `... from (...) t`: a column aliased `t` returns text. Broke SPOT-1 (20 Dec) and OPEN-1X (21 Dec). Tests now refuse it in `run_open1x`; the reader itself is unchanged | addenda 63, 93 |
| c | `market_spot_snapshots` ends 15:14 to 15:15; nothing for 15:15 to 15:30 | addendum 71 |
| d | `hist_spot_bars_5m` holds nothing after early June 2026 and loses bars in May 2026 | SPOT-1 run, addendum 64 |
| e | Gamma rows stored about 5 minutes after their run's quotes | addendum 75 |
| f | No next-expiry row in `gex_run_v2` at the front expiry's five-minute point: exposure by expiry cannot be formed | addendum 80 |
| g | `trading_calendar.json` has no 25 Dec 2026 entry (already FX-01; hard date Fri 25 Dec) | summary |
| h | `expiry_contract_stop` has no rows for 2025 dates (OPEN-1X uses a fixed 15:30) | addendum 91 |
| i | India VIX writer item carried from earlier in S110 | from summary; check |
| j | TD-MG1-NEW-1 to -6 (margin), now engine-owned | `MR_MG1_close_inputs.md` §5 |

**Step 3, Assumption Register (next `§D` block; S109 used §D.64).** Proposed rows:

1. A time rule is measured before it is chosen. Two wrong explanations and two wasted runs came from reasoning about storage delay instead of counting it (addenda 74, 75).
2. A parity check's tolerance is derived from how the compared number is stored. A round 1e-6 against a four-decimal sheet failed on 34 of 70 SENSEX entries with nothing wrong (addenda 78, 79).
3. A stamp in a record is read from the clock. Stamps were estimated in addenda 62 to 68 (addendum 69).
4. A frozen list must be checked against what the code can produce: the stage 2 text listed EOS-3, -2, -1 and missed EOS-4 (addendum 82).
5. A shuffle reference that shuffles each point type alone does not allow for one position appearing at several point types (addendum 82).
6. A result found among many cells is carried to unseen data before it is believed; the in-sample test of the same idea can only fail it (OPEN-1, OPEN-1X).
7. A win rate above about 70 % is checked for look-ahead before it is reported (rule 0a applied to OPEN-1: 74 %).
8. The old one-minute tables carry the Indian clock at second 59 labelled +00:00 through March 2026; index bars begin before 09:15 (probe of 21 Dec).
9. A heavy read at the lowest priority under a memory cap did not disturb capture on the t3.medium box in one measured hour (addendum 92; section 2).
10. Rule 0, broken again: the engine repeated a defect it had written down as a lesson (the `t` alias).

**Step 4, Enhancement Register.** Candidates: capture the index to the 15:30 close and backfill 15:15 to 15:30 (operator, 20 Dec 17:42: "Remember we need to backfill this"); a standing backfill tool (operator's earlier call); the `/tape` operator view (live as `eb18dd7`, bundle `index-D32kmIPM.js`, promoted 20 Dec 10:48); futures views `v_futoi_board_minute` and `v_futoi_board_day` granted to `tape_ro`.

**Step 5, `CURRENT.md`.** Roll S109's block to `CURRENT_history.md` byte for byte. S110's block: section 1 of this file; the lane lines (margin dormant 18 Dec; fix lane opened 19 Dec; OFL and FOI built the operator view 20 Dec); `knowledge_size` and the PK audit (step 10).

**Step 6, `session_log.md`.** One line: 7 to 21 Dec 2026 · closing sha · MERIDIAN TRADE research (stops, entries, position management, the first-45-minutes rule) and hub work · result as section 1 with the OPEN-1X verdict.

**Step 7, `merdian_reference.json`, key `_s110_addendum`.** New engine files of 20 and 21 Dec: `run_spot1.py`, `run_spot1b.py`, `run_pm1_stage1a.py`, `run_pm1_stage1b.py`, `run_pm1_stage1c.py`, `run_pm1_stage2.py`, `run_open1.py`, `run_open1x.py`, each with `tests/test_<name>.py`. Earlier in S110 (list from `git log --since=2026-12-06 --diff-filter=A --name-only`): `backfill_cycle.py`, `bin/env_set_hidden.py`, `deploy/cron/morning_readiness.cron`, the Kite callback files under `deploy/nginx/` and `deploy/systemd/`, `futoi-eod` service and timer, `run_s1.py`, `run_s2a.py`, `run_s2b*.py`, `run_entry_sheet.py`, `run_entry_apply.py`, `run_entry_join.py`, `run_pm1_stage0.py`, `run_margin_view.py` and others. Tables read by research and not written: `hist_option_bars_1m`, `hist_spot_bars_1m`, `instruments`.

**Step 8, `CLAUDE.md` footer.** v1.82 to v1.83. No rule changed in S110 unless the operator rules on: (i) the `t` alias as an anti-pattern line; (ii) S108-J after the measured hour; (iii) "a stamp is read from the clock" as part of rule 0.

**Step 9, commit and push.** By explicit path; three-way sha check.

**Step 10, project knowledge (PK Protocol P6, P4, P7).**

- PK held 440 documents when this was written. `knowledge_size` was **not measured** today; measure with `project_info` first. On 18 Dec it was 1,727,120 of 2,000,000 (86.4 %), already above the 85 % prune line, and about 100 engine documents have been added since. **The prune comes before anything else is uploaded.**
- Engine documents added to `claude/` root on 20 and 21 Dec, all with a git copy under `docs/research/s110/`: register addenda 61 to 93; Q1-R access addenda 17 to 24; the frozen texts SPOT-1, SPOT-1b, PM-1 stage 1 v0.5, PM-1 stage 2 v0.5 (draft) and v0.6, OPEN-1, OPEN-1X; the three hub notes of 20 Dec; this file.
- Tier C to keep after the close: this file (or the close inputs that replace it), the S111 session prompt, the latest frozen texts still in use (OPEN-1X, PM-1 stage 2 v0.6, RE-1 draft, ENTRY-1 v0.3), the newest register addendum that indexes the rest, the Q1-R access register's latest addendum.
- **Deletion from PK is done only on the operator's explicit approval, file list in hand** (his rule of 16 Dec). Never to be deleted: `CLAUDE_history.md`, `agentic_layer_roadmap_S90.md`, `claude/pin/MR_PIN4_session_prompt.md`, `claude/pin/TRACKER.md`, `claude/tape_preregistration_v0.4.md`.
- Owed from earlier in S110 (from summary): export of PK-only S110 documents to git (register addenda 21 to 37 of the earlier days and others); the System Map correction; the PK copy of `STREAMS.md`.

**After the registers: `STREAMS.md`** (v0.8 now). Fix lane: opened 19 Dec 13:20, first report in PK. Margin: dormant 18 Dec. OFL and FOI: the operator view. Dependencies to enter in §3: the fix lane owes the spot backfill and capture to the close (not yet passed to it); OFL owes confirmation that SENSEX 21 Dec was added to `FREE_DAYS` and promoted; the hub owes weekly free-day confirmations.

## 5. Q1-R (do not lose any of this)

- Frozen pre-registration: one extraction, one run about 21 Jan 2027, one look early Feb 2027. No interim read.
- Reserved so far: NIFTY 27, 30 Nov, 1, 4, 7, 8, 11, 14, 15, 18, 21, 22 Dec; SENSEX 1, 2, 3, 8, 9, 10, 15, 16, 17, 22, 23, 24 Dec. Free: NIFTY 2, 3, 9, 10, 16 Dec; SENSEX 27, 30 Nov, 4, 7, 11, 14, 18, 21 Dec. NIFTY 17 Dec not checked. Expected next: NIFTY 24, 28, 29 Dec; SENSEX 29, 30, 31 Dec (not confirmed).
- Reads of a reserved index-day return counts, times, statuses and expiry dates only, and are entered in the access register **before** they run (latest: addendum 24). Research code windows end at NIFTY 26 Nov and SENSEX 30 Nov.
- Ruled 19 Dec: no sealed or automated research read of a reserved day. Operator, 20 Dec: "Dont use reserve days".
- Rulings still owed by the operator: SENSEX 16 and 17 Dec in the sample; the cut-back of the margin Stage 3 record; December margin readings as differences only.

## 6. Operator rulings and words of 20 and 21 Dec (verbatim where short)

"freeze" SPOT-1 06:00, SPOT-1b 06:40 (20 Dec); "Freeze. Go ahead" PM-1 stage 1 v0.5 and its read 07:43; "Do this" the operator view today 08:32; "yes. Remember we need to backfill this" candles to 15:15, 17:42; "yes" the same-run clock 18:28 (withdrawn by the engine, addendum 75; the operator ran the correcting patch); "Go ahead. Keep" part 2b and the candle question 19:57. 21 Dec: "yes" pair (i) on the previous day's level 07:11; "freeze" stage 2 07:14; "lets go" OPEN-1 07:45; "freeze" OPEN-1 07:49; "go" OPEN-1X design 08:41; "freeze" OPEN-1X 08:42; "You say risk is low then waive iit" 09:01. His observations: 07:33 and 07:41 (how the baseline was opened; the 72 % study), 08:25 (the second side later, OPEN-2), 10:09 (a strong candle's retrace takes time; sell from the other side).

## 7. Open, in order of time

| When | What |
|---|---|
| 21 Dec, now | OPEN-1X result: record as addendum 94 with the verdict as frozen; no variant after it |
| 21 Dec, evening | Exact commands for the NIFTY expiry-day margin reading of Tue 22 Dec before the open (TD-MG1-NEW-2): Dhan, sell one NIFTY 22 Dec put about 1 % out, and a basket of that put with a bought 29 Dec put at the same strike; fetch that day's `nsccl.<date>.i1.zip`; `margin_case.py nse NIFTY <date> bod "<legs>" <dhan>` on Local. PK and chat get differences only. **Not yet given** |
| Fri 25 Dec | Exchange holiday; no Kite login that morning; FX-01 calendar entry due before it |
| Tue 29 Dec, Thu 31 Dec | ELM-base readings, NIFTY then SENSEX (TD-MG1-NEW-1) |
| When the operator chooses | OPEN-2; the daily strong-candle test; RE-1 freeze; stage 2's EOS-4 (not examined); the fix lane's report and the spot backfill hand-over; OFL's `FREE_DAYS` confirmation; the futures history strip ruling; the three Q1-R rulings; "freeze" for S1's definition; fill 21 Oct via Fyers; Supabase invoices (FX-02); three old Edge Functions (FX-03) |
| About 21 Jan 2027; early Feb | Q1-R run and look; then ENTRY-1F |

## 8. Standing rules the next session must hold from its first line

The session closes only when the operator says so, and he is not reminded. No mention of sleep or rest; no suggestion to pause or end. Simple English; the plain answer first; a status table when something changes state. Read the documents before asking him to check anything. Commands in one message, box and shell named, box steps beginning `whoami; hostname; date`; a "stop if" line on its own before any push; patches by `git am` from `$HOME\Downloads`, run inside `C:\GammaEnginePython`; merge commits, never squash. No secret in chat or git; never `cat`, `grep` or trace `.env`; never print `psql` command lines or a column that can hold a secret; no placeholder that looks runnable. Every experiment registered before it runs; "freeze" in the operator's own words before a results stage; a failed check is recorded, never loosened; figures, dates and stamps computed or read, never recalled. Never name the reference product. No sub-agents unless asked. The engine writes only in `claude/` root and `claude/intake/`; a changed document goes to a new dated path; nothing is deleted from PK without his approval.

## 9. Inputs for the S111 session prompt

1. Read `CLAUDE.md`, `CURRENT.md`, this file, register addendum 82 (stage 2), 85 (OPEN-1), 88 (OPEN-1R) and the OPEN-1X result.
2. First action: whatever section 7 shows as due on that day.
3. If OPEN-1X reads CARRIES or MIXED: define OPEN-2 and the daily strong-candle test for freeze; decide with the operator whether the rule joins ENTRY-1's forward run. If DOES NOT CARRY: record it and return to RE-1 and the SENSEX close-before-expiry finding (stage 2, E4 at EOS-1).
4. The documentation close of S110, if it was not done in S110, runs from section 4 before any new work is filed.

## 10. Not verified in this file

- Everything of 7 to 19 Dec is from the engine's summary, not re-read: experiment results before addendum 57, the TDs already filed in S110, the PK-only documents owed to git, the lanes' own closes.
- `knowledge_size` and the PK document list were not read today.
- PR numbers of the part 2b patches and of the 20 Dec clock patch were not pasted to the engine.
- Whether OFL promoted the SENSEX 21 Dec free day.
- The fix lane's report and OFL's changed report were not read.
