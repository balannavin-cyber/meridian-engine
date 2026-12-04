<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/TRACKER.md -->
# Expiry-day lane: the one tracker

**Owner:** expiry lane (MR-EXP). **Updated:** Fri 2026-12-04 06:50 IST, MR-EXP1. The single place that says what we set out to do, what is done, and what is next. Mandate: `expiry_lane_mandate_2026-12-01.md`. Rulings: `rulings_mr_exp1.md`.

## What we set out to do (1 Dec 2026)

Make expiry day a computed day. It is skipped or blanked in the history and on the Board on the strength of one July test of one quantity, which compared two reconstructions on different clocks (E0 F8). Default: compute. A skip stays only where this lane shows, with evidence, that nothing recovers the quantity.

## Lane status

Open. STREAMS row on `main` `0d6b64b`, approved by the operator 09:12 (R1-6). Reads as `merdian_ro`; no grant asked. Q1 and Q2 are frozen (17:42). First box session: the extraction, in a new worktree `~/meridian-exp` (branch `expiry/q1q2`), prompt `cc_prompt_expiry_q1q2_extract.md`; not yet run.

## Stages

| Stage | What | State |
|---|---|---|
| **E0** | Inventory of every object that skips or mis-clocks expiry day | **Done** (`expiry_inventory_record_2026-12-01.md`; sections 5 to 7 are same-day corrections and additions) |
| **M1** | How wrong is the one-day sigma on expiry day | **Done.** Pre-registered verdict: no verdict (an unquantified coverage rule; the lane's fault). Measured: 1.74–2.42 times the priced move on every expiry day and band; control 1.06–1.08 (`expiry_m1_result_record_2026-12-01.md`) |
| **M2** | Do the corridor's walls change on expiry day under a to-the-stop sigma | **Done, 11:55.** Verdict MIXED on both indices; control passed. A wall differs on 7.6 % of NIFTY runs and 31.8 % of SENSEX runs; SENSEX at 20 % or more on 15 of 22 days (`expiry_m2_result_record_2026-12-01.md`). Pre-registered consequence: a label on the corridor on expiry day |
| **E1 / Q1** | Own-solved gamma and gross pin on expiry day | **FROZEN 17:42** (`expiry_q1_prereg_FROZEN_2026-12-01.md`, sha256 `37131790…`; design = draft v3 `ed0a3d85…`). Gate (b3) ends 2026-11-30. Next: extraction (script `q1q2/extract.py`, now `7c666b04…` after amendment 1 of 2 on 2 Dec: holiday days timed out; 140 of 260 day-pulls on disk), then the run script, then one look |
| **E2 / Q2** | The vendor's expiry clock | **FROZEN 17:42** (`expiry_q2_prereg_FROZEN_2026-12-01.md`, sha256 `82ede5e7…`; design = draft v3 `42bbcad4…`). Forward days start with SENSEX Thu 3 Dec. Same extraction |
| **E1b / Q1-F** | Gate (b2): the same Q1 checks on Fyers chain bars, June to August 2026, plus P2 against own captures on the overlap days | **FROZEN 06:04, 2 Dec; extracted 08:22** (`7daf1bf`; 3,014,264 Fyers rows, 46,815 spot bars, 127 of 129 day-pulls with rows; grant undone 08:33) (`expiry_q1f_prereg_FROZEN_2026-12-02.md`; design = draft v2 `ca2e4ba4…`). NIFTY 13, SENSEX 12 expiry days. Next: extraction script, then the select grant, then extraction |
| **Q1 / Q2 / Q1-F results** | The one look, 2 Dec 19:27–20:35 IST (`a2d1bce`) | **Done.** `expiry_q1q2q1f_result_record_2026-12-02.md`. Q1: SENSEX snapshots NOT COMPUTABLE A–C (on the pin-agreement line A1, which fails more on control days); NIFTY b1 C consistency only, rest no verdict; combining: no band. Q1-F: both indices consistency only A–C. Q2: not a fixed clock (within-day IQR line); day medians about 21:00 IST. P3 no verdict anywhere (controls never pass) |
| **Diagnostic on seen days** | Why A1 misses; P3's noise against its signal (approved 3 Dec 04:22, R1-20) | **Done 3 Dec ~05:35** (`0a177b9`; `expiry_diag_record_2026-12-03.md`). 1,676 of 1,679 A1 misses are a strike absent from one arm, the leg having no usable last trade while a quote exists; A1c is 1.00 in all 24 cells of bands A to C. The external check's noise is the same on mid and last trade and scales with the index level; realised over predicted curvature at 15 minutes is within about 25 % from 12:00 on expiry days, about 1.5 in NIFTY's morning, and 1.6–2.4 on control days. Six changes proposed for Q1-R v2; **changes 1 to 5 approved with qualifications (R1-23)** |
| **Final diagnostic on seen days** | Volatility response on quiet against big steps, up against down, an out-of-fold test of whether it explains the external check's residual, and the spread table (R1-23; stop rule: none after this) | **Done 3 Dec 06:29** (`629d960`; `expiry_voldiag_record_2026-12-03.md`). Volatility at the forward rises about 1 to 3 % on big down moves against quiet steps; on up moves the level does not rise and the skew slide does the work. With the slide and an out-of-fold response the external ratio reads 0.85 to 1.28 in all twelve A-to-C cells (fixed volatility: up to 1.95); the scatter is only partly explained. Quote filter set: spread at most 4 ticks or 5 % of mid. **No further exploratory run (stop rule).** Next: Q1-R v2 |
| **Q1-R** | Replacement checks on days not yet read (expiry days from 2026-12-01): A1 on the common strikes, P3 redesigned, band D's day rule, a verdict that separates "fails on expiry day" from "fails on this source on all days" | **FROZEN 3 Dec 06:58** (`expiry_q1r_prereg_FROZEN_2026-12-03.md`; design = draft v3 `7484fb96…`; R1-25). v3 added two decision-rule corrections: the last-trade comparison decides neither conclusion; missing evidence is INADEQUATE. Mid behind a quote filter; two conclusions (expiry-specific, absolute); external check at 15 minutes with three predictions, the slide carrying the band, response coefficients frozen from the seen days; v1's untried external parts dropped; window to 2027-01-29, floor 8 days (R1-21 to R1-24). **Run script ready 3 Dec 07:47** (`371ea43`): `q1q2/run_qr.py` (`18546904…`) and `q1q2/test_run_qr.py` (`011c7598…`), 59 checks, all pass on synthetic files (`test_run_qr_output_2026-12-03.txt`, `6b82138b…`); every outcome of both conclusions and of the last-trade comparison is reached. One reading written into the script, disclosed: where no day has enough runs with a last-trade value, the last-trade comparison reads UNAVAILABLE (it decides nothing either way). Before the extraction in early February: D10 (given to the script as `--bse-stop`; without it SENSEX days from 2026-12-07 are held and counted) and the contamination read (exclusions go in by `--exclude`) |
| **Q2-R** | The vendor's clock from 2026-12-07, per day with its uncertainty. Gates nothing | **DRAFT v1, parked (R1-24): not frozen, Q2 not reopened.** The frozen Q2's own forward days (from January 2027) stand |
| **E3** | Keep or compute, per object; hand-off H1 | **Superseded 3 Dec by the release package and H1 (row below); the draft register stays as the record of v0.** Draft v0, 3 Dec (`expiry_e3_register_DRAFT_2026-12-03.md`; R1-25): all 26 inventory objects, what each needs (none, relative, absolute, a clock, a sticky-volatility assumption), the evidence in hand, what is still needed, the interim treatment and the lane's direction. Rulings on 1, 5, 6, 7–9, 10, 11, 12, 15, 21, 22 come after Q1-R's look in February. The frozen Q1-R does not test the own sigma to the stop (register section 4); no new study is proposed for it: the corridor items go to their rulings on the seen-day evidence, labelled descriptive. **Standing priority (operator, 07:13): close the lane; no addition to the research apparatus** |
| **Engineering validation and release** | Ruling R1-26 (3 Dec 08:10): February is not a release dependency; validate on data held; one item-level package | **Done 3 Dec.** Arithmetic check `3caaa05` (six lines, run 3 passes; two failed runs kept). Validation run on the box 09:27-10:26, `937aa12` (8,501 runs, 124 day-files): before the final 30 minutes a pin on every run, unchanged under bid-ask redraws, unmoved by either price gate, the same strike as the vendor-gamma pin on 99-100 % of expiry-day runs (98-100 % on ordinary days); in the final stretch 52-65 % in three of four cells and a gate changes the pin on 3-50 % of runs. Package `expiry_e3_release_package_2026-12-03.md` (`fe54b24`). **Hand-off H1, draft v2, in four stages** (`expiry_H1_handoff_DRAFT_2026-12-03.md`, `25b29a1`): A `LATE_EXPIRY` on the existing pin and the corridor label; B corridor on the at-the-money straddle's move to the stop; C history backfill; D live own solve and dependents. Authorises builds and tests only. **3 Dec 14:17 "Adopt" (R1-27, R1-28). Engine reviewed v2 the same afternoon (`claude/engine_to_expiry_LATEST.md`): all four stages accepted with changes; the lane accepted every change (`to_engine_H1_reply_2026-12-03.md`). 4 Dec 06:44 "yes to all 5" (R1-29; `rulings_mr_exp1_addendum_2026-12-04.md`): two statuses `LATE_EXPIRY` and `POST_STOP` on all four pin reads; the engine drafts `expiry_contract_stop`; exact-formula gate for the corridor; D10 closed at 15:30 on SEBI's circular; the branch merges to `main` at the lane's close. H1 is FINAL v3: `expiry_H1_handoff_FINAL_2026-12-04.md`.** The pin evidence is on the gross Pin tile only. **What the lane still owes: a re-measure of M2 only if the engine's read of the live `v_gex_strike_walls` differs from the repo file. Otherwise the lane is ready to close on the operator's word; Q1-R (one command, about 21 Jan 2027) is his to keep or drop at close** |
| **E4** | History solve for the 105 skipped sessions | Not started. Needs E3; gate (a) can block it, cannot confirm it |
| **E5** | Hand-off H2 (apply packet) | Not started |

## Decisions

| # | What | State |
|---|---|---|
| D1 | Step 12 waits for H1? | Closed: not held (STREAMS X14) |
| D2 | Coverage reads for Q1 | Done (two index reads; the single heavy statement was not run) |
| D3 | Fyers chain in Q1 | **Ruled: out** |
| D4 | Thresholds | **Ruled: values kept, definitions written out** (Q1 section 4) |
| D5 | Freeze Q1 and Q2 | **Done 17:42:** the operator's word "Freeze", taken as both (R1-16) |
| D6 | `v_gex2_strike_rank` on expiry day | **Ruled:** copy as it is, with a status column; corridor measured by M2 |
| D7 | Freeze M1 | Overtaken (run without the word; text then in PK treated as frozen) |
| D8 | Q2 confirmatory days | **Ruled: unexamined days only** |
| D9 | Freeze and run M2 | Done (run 11:55; the run was the freeze) |
| D11 | The corridor on expiry day | **Ruled 12:24 (R1-15): label now, both indices,** wherever the walls are shown or stored (intake item 4). A corridor on the own-solve sigma goes into H1 after Q1, SENSEX first; no Board formula changes before that |
| D12 | How the lane's files reach the box branch `expiry/q1q2` | **Ruled 08:35 (2 Dec): A**, push from this chat. GitHub linked 08:39; first push `1d8caef` 17:40 |
| D13 | `breeze_backfill_*` rows (04-16 both indices, SENSEX 06-03) in gate (b1) and Q2 | **Ruled 05:34: excluded.** The writer (git `bc1cb85`) stores minute closes, OI and volume only: no spot, IV or greeks, so the rows could not enter either study anyway. SENSEX expiry 04-16 leaves the sample |
| D10 | BSE stop time from 2026-12-07 | **Closed 4 Dec (R1-29): 15:30,** on SEBI's circular of 15 Oct 2026, which applies to all exchanges. BSE's own notice not read; the engine's reference row says so |

## Corrections the lane owes or has made (1 Dec)

- The Board does not read `dist_sigma` (Board `d7642c2`). The lane's 10:22 briefing said it shows halved distances: wrong. Sigma reaches the Board through the corridor's wall selection (M2).
- Expiring index contracts traded to **15:40** from 2026-08-03 to 2026-12-04 (ADR-022), and stop at 15:30 again from 2026-12-07. v1 of Q1, Q2 and M1 hard-coded 15:30. Q1 and Q2 v2 use the contract's stop time. M1's verdict does not depend on it; its after-the-fact offsets are measured from 15:30 and say so.
- Q1 v1's negative control NC1 could not have worked (rehearsal); re-specified in v2.
- Q1 v2's external check P3 took an assumed time decay as true (raised by the operator's second outside review, confirmed on synthetic days: with gamma right it read 0.98–1.14 as the variance clock was varied). v3 measures the decay. v3 also says what P3 cannot see: a gamma error under about 25 %.
- The 05:30 reason for D13 ("IV of unknown origin") was written without reading the writer or the System Map, which already said the rows carry no spot and no greeks. Corrected 05:45.
- Q2 v2's rule would have named a hypothesis for a clock exactly midway between two (rehearsal T8b). v3 adds the twice-as-close line and the calls-and-puts line.
- The lane's 12:21 reply quoted figures from a scratch run (two-step P3: halved 2.07–2.37, doubled 0.57–0.65, 25 % case 1.15–1.23). The rehearsed figures, on the lane's own synthetic days and with step size judged on realised moves, are 1.90–2.03, 0.56–0.62 and 1.19–1.28 (Q1 v3 section 7). The conclusion is the same.

- **Found 3 Dec by reading the code (source review):** (1) the frozen Q1 could never give band D a day verdict: a day counts in a band with 6 or more runs, and band D has five 5-minute slots (`days_counted` is 0 in band D on all four snapshot gates). A fifth mis-specified line, the lane's error; recorded, not changed in Q1; Q1-R uses 4 of 5. (2) A1's two arms both weight by total OI, but each holds only the strikes where its own leg has a gamma, and A1 runs over the whole 5 % band while R1 runs over units only. Whether that explains the recorded misses is for the diagnostic. (3) P3 tests whether prices curve as the gamma at an unchanged w says; it cannot tell a wrong solve from implied volatility moving with the forward.
- **3 Dec:** the lane's 04:11 summary said "nothing is approved … the skip stays for now" and the 04:21 evaluation listed December expiry days from a calendar reckoning. Both stand; the second is now written into Q1-R section 3 with the 2027 holiday list marked as not read.

- **3 Dec, clock times:** times the lane wrote into its own files between about 04:40 and 06:57 on 3 Dec ("written", "updated", "corrected" stamps in the drafts, records, prompts and the note to the engine) were estimates and run up to about 30 minutes ahead of the clock. Ruling times are taken from message stamps and are right. The frozen Q1-R's times were read from the clock. From here the lane reads the clock before writing a time.

## For the engine, at this lane's close (intake; not sent now)

1. D6 as ruled: `v_gex2_strike_rank` copies `dist_sigma` like-for-like and adds a status column for dte 0 (for example `sigma_status = 'UNVALIDATED_EXPIRY'`). None of the seven step 12 templates skips expiry day (E0 section 6).
2. Engine docs that say "15:30" for the expiry instant of an R2-period contract (the repriced views' T, comments on "post-expiry 15:40 cycle").
3. S62's "real vendor Greeks" sentence in `.claude/rules/sql-views.md:20` is wrong (E0 F3); the rule's scope goes to H1.
4. **D11 as ruled:** on dte 0, for both indices, a label wherever the corridor's walls appear, wording to the effect of "window sized for a full day; walls may sit wider than the priced move". Places found (Board `d7642c2`): the corridor tile and the call-wall and put-wall rows (`src/components/board/LadderPanel.tsx`, fed by `src/lib/board.ts` from `v_gex_strike_walls`); the Read sentence (`src/lib/read.ts:18`); Home (`src/pages/Home.tsx:121`). Evidence: M2 (a wall differs on 123 of 1,628 NIFTY runs, 7.6 %, and 508 of 1,595 SENSEX runs, 31.8 %). **Not affected:** `/tape` and tape scoring, whose walls are maximum-OI strikes with no sigma window (`merdian_compute/tape/chain_events.py:94-95`; `TapeFlowBook.tsx` reads `tape_live_wall` / `tape_chain_runs`).
5. `write_gex_cycle_history_local.py:178` copies `v_gex_strike_walls.call_wall, put_wall` into `gex_cycle_history` per run. On dte 0 those are the wide-window walls. Whether that table is live was not checked by this lane; if it is, its dte 0 rows want the same status mark.
6. **Expiry-day session facts as engine reference data** (second outside review; the lane agrees): per exchange and date range, the expiring contract's last trading time, the settlement method and its window, the segment close, the session regime. Today they live in ADR-022 prose and in this lane's `stop_minute()`. Three regimes so far: to 2026-07-31; 2026-08-03 → 12-04; from 2026-12-07.
7. **A fourth tree on the box.** The lane's Claude Code session runs in a new worktree `~/meridian-exp` (branch `expiry/q1q2`, cut from `~/meridian-cc`'s repository as `~/meridian-foi` was). STREAMS X9 names the PIN and FOI trees only; it should name this one. Extract data lives in `~/expiry_data/`, outside every tree.
9. **Cross-lane (FOI → Expiry):** a select grant and policy for `merdian_ro` on `fyers_chain_bars_3m`, for Q1-F's extraction, then undone (the X6 pattern). Needs a STREAMS row.
8. **The chain writer stores rows on an exchange holiday:** `option_chain_snapshots` has 83 stamps on 2026-10-02 (Gandhi Jayanti, a trading holiday) (extraction record, finding 2).

## What is next, in order

**First real run stopped 18:27 (2 Dec), before any result was written** (results folder empty): P3 compared two runs on one strike grid, and real runs list different strikes (141 vs 134). Fixed in `run_q.py` (`0a511160…`, commit `55ee172`); the test now drops strikes at random and reproduces the error on the old script. Not an amendment: the run script, not the design, changed; no outcome had been read.

**Run script ready (2 Dec ~17:40 IST).** `q1q2/run_q.py` (`5d8b4af8…`) computes every frozen check of Q1, Q2 (R1) and Q1-F from the extracted files; no database read. End-to-end test on synthetic files in the extracts' formats, `q1q2/test_run_q.py` (`0de464aa…`): 48 checks, all pass (`test_run_q_output_2026-12-02.txt`, `488da420…`). Pushed from this chat to `expiry/q1q2` as `1d8caef` (D12 option A works). Two consequences of the frozen design, found by the test before any data, disclosed not changed: (1) NC1 cannot rise on prices that are already stale, so a real staleness failure reads NO VERDICT, not NOT COMPUTABLE (conservative); (2) Q2's spot-forward spec S split calls from puts on SENSEX with the clock planted exactly at +330, so Q2 can end "depends on the forward convention" on real data even if the clock is fixed. Also: Q2's NC3 (a constant 30-minute shift) cannot fail the band line; recorded as mis-specified.

**Closed 08:33, 2 Dec: the Fyers grant is undone.** Granted 06:12 for the Q1-F extraction; policy `ro_select_merdian_exp` dropped and select revoked after the extraction passed. Verify pasted: `can_select` false; policies `loader_rw {fyers_loader}` only.


1. **Done 2 Dec 05:25:** extraction PASS on run 3 (`expiry_extraction_record_2026-12-02.md`): 260 day-pulls, script `e89df90` on branch `expiry/q1q2`. Expiry days per gate and index: (b1) 9 and 9, (b3) 12 and 12; Q2 R1 10 and 10.
2. **Done 05:28:** the `source` read. 04-16 and SENSEX 06-03 are `breeze_backfill_*` (D13); 05-14 is the live writer at a minute cadence (thinned to one run per 5-minute slot).
3. **Lane:** the run script for Q1 and Q2 on the extract's file format: sessions from the exchange holiday list, the cadence rule for finding 1, tested on synthetic files, hashed before it meets the extract.
4. **Operator:** D12 (how the solver and run script reach the box branch), D10 (BSE stop time from 2026-12-07).
4b. **Q1-F:** operator runs the two coverage blocks; lane writes the days in; operator freezes; operator grants select on `fyers_chain_bars_3m` to `merdian_ro` (X6 pattern) for the extraction, undone after.
5. **Then:** one run on the extract, one look; Q1 result and Q2's March to June result; E3 and H1. Q2's period from 7 Dec not before January 2027.

**Next (3 Dec):** (1) operator: run the diagnostic by `cc_prompt_expiry_a1_diag.md`; (2) lane: read its outputs, write P3-R's code and rehearsal, revise Q1-R to v2; (3) operator: choose the window (A or B), confirm D10, say whether the review's five rulings are adopted, then "freeze Q1-R"; (4) lane: the E3 register; (5) extraction and one look after the window closes. No fresh day (1 December on) is read before the freeze.

**3 Dec 05:05, engine's answer** (`claude/engine_to_expiry_LATEST.md`): no own solve, no dte-0 check since 29 Nov, step 12 not designed; no duplication. The lane's reply is section 0 of `to_engine_LATEST.md`: no objection to the engine's run list D on 1 Dec (counts, hashes, timings only). One 1 Dec SENSEX Board run (09:35, a dte-2 control day, vendor-gamma pin) is now seen by the engine and the lane; to be disclosed in Q1-R section 3 at v2. **Rulings 04:57:** window B (R1-21); the review's five rulings adopted (R1-22); D10 still open.

## Seen data (excluded from every confirmatory sample)

NIFTY 2025-11-25; 2026-08-27 both indices; 2026-09-29 NIFTY; 2026-10-01 SENSEX. **From 2 Dec: every day the one look read (all sample days to 2026-11-30) is seen, and is development data for Q1-R and Q2-R.** For Q2 also: the at-the-money IV relation on expiry days 2026-06-11 → 11-26 (M1).

## Who does what

- **Expiry lane:** reads, drafts, solver, studies, this tracker.
- **Engine:** reviews H1 and H2; applies on the operator's approval.
- **Operator:** rulings; runs every SQL statement; freezes each pre-registration.
