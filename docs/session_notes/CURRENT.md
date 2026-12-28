# CURRENT.md — MERIDIAN Live Session State

> **Living file.** Overwritten at the end of every session to reflect what just happened and what the next session is for.
> Claude reads this immediately after `CLAUDE.md` at session start. It replaces the practice of manually pasting a "session resume block."
> **History.** Every session block before S89 lives in [`docs/registers/CURRENT_history.md`](../registers/CURRENT_history.md) — committed to git, **not** uploaded to project knowledge. Split at the S78 doc-close per **TD-S73-NEW-8**; S78 demoted to history at the S80 doc-close and **S81 at the S83 doc-close**, S82 at the S84 doc-close, **S83 at the S85 doc-close**, **S84 at the S86 doc-close** **S85 at the S87 doc-close** **S86 at the S88 doc-close**, **S87 at the S89 doc-close** and **S88 at the S90 / AM-1 doc-close**, each moved verbatim rather than retyped — the S87 move asserted byte-identical at **19,184 B**, sha256 `52b9364b…` on both sides. **S89 moved at the S91 close**, asserted byte-identical at **8,079 B**, sha256 `e2bec976…` on both sides. **S90 (with the AM-1 post-close block) moved at the S92 close**, asserted byte-identical at **9,482 B**, sha256 `8466bfbb…` on both sides. **S91 / AM-2 moved at the S93 close**, asserted byte-identical at **9,208 B**, sha256 `d5dc4e19…` on both sides. **S92 moved at the S94 close**, asserted byte-identical at **9,049 B**, sha256 `6f45dd8b…` on both sides. **S93 moved at the S95 close**, asserted byte-identical at **8,092 B**, sha256 `c84882be…` on both sides. **S94 moved at the S96 close**, asserted byte-identical at **8,326 B**, sha256 `0537ac73…` on both sides. **S95 moved at the S97 close**, asserted byte-identical at **4,816 B**, sha256 `f63116f5…` on both sides. **S99 (its pointer block, 1,090 B, sha256 `56ab7a26…`) and S100 (7,695 B, sha256 `d11e991b…`) moved at the S101 close (run in S102)**, each asserted byte-identical on both sides. **S100 (its pointer block, 1,738 B, sha256 `e9003302…`) and S101 (5,674 B, sha256 `6a68012f…`) moved at the S102 close (run in S103)**, each asserted byte-identical on both sides. **S101 (its pointer block, 1,116 B, sha256 `7313f892…`) and S102 (7,511 B, sha256 `8c50b1b1…`) moved at the S103 close (run in S104)**, each asserted byte-identical on both sides. **S103 (its pointer block with the S103 rulings, 1968 B, sha256 `771a46c4…`) and S104 (8023 B, sha256 `23ed8d18…`) moved at the S105 close**, each asserted byte-identical on both sides. **S105 (5607 B, sha256 `c0127326…`) moved at the S107 close**, asserted byte-identical on both sides. **S106 (7098 B, sha256 `dcc3961b…`) moved at the S108 close**, asserted byte-identical on both sides. **S107 (7241 B, sha256 `e39dec4e…`) moved at the S109 close**, asserted byte-identical on both sides. This file carries the current session and one predecessor, and nothing else.

---

## Last session

**S110 — Monday 2026-12-07 → documentation cut-off Monday 2026-12-28 10:24 IST** (engine lane, the hub).
**The operator has not said that the session closes.** The documentation was prepared on his instruction of
28 Dec 10:24 IST; work after the cut-off is added before the close branch merges, or closes under S111.
Entry point: **`docs/research/s110/S110_close_inputs.md`**. Rulings: `docs/research/s110/rulings_s110_DIGEST.md`.
Intake **I-006**. This close was built from the hand-over files of 21 and 23 Dec, the addenda in git and the
engine's record of 24 to 28 Dec; the chat of 7 to 19 Dec was not re-read (close inputs §1).

**State at the cut-off.** Engine `origin/main` is **`3eaa9cb`** (PR #175, 2026-12-28). **155 merges** in the
session, PR #19 to PR #175. This close is on branch **`engine/s110-close`** cut from `3eaa9cb`. **No code is in
the close.** The box's deploy tree was at `608a53e` when last read (28 Dec 08:21 IST). Marketview's live commit
was not re-read at this close; the `/tape` operator view went live as `eb18dd7` on 20 Dec.

**What the session was.**

1. **MERIDIAN TRADE research: 126 register addenda** (index
   `docs/research/s110/S110_experiment_register_DIGEST.md`). Stops and harvest, entry rules, position management
   (PM-1), the index's candles (SPOT-1: the candle-alone line stops), the first 45 minutes as an entry side
   (OPEN-1 in-sample; **OPEN-1X on the unseen year: MIXED**), gamma sign and the Open Read (both MIXED), READ-2,
   MP-1 and the pull-back tests, ET-1, and **DIM-1**: of 66 readings MERIDIAN held at the sale, **one leads**,
   the index's place in its ten-session range (P9); nothing from gamma, open interest, the Board, volatility,
   futures or breadth passed (addendum 125). **DIM-1R** (P9 on four lines) is on `main`, **not frozen, not run**.
2. **ADR-034 ACCEPTED** (10 Dec): the expiry status and the expiry-day wall window; switches ruled for NIFTY
   15 Dec and SENSEX 17 Dec.
3. **Three lanes opened.** Margin (MG1: exchange margin from NSE Clearing's file, matched to a broker; dormant
   from 18 Dec). Fix (19 Dec; scope ruled 26 Dec: it fixes across lanes). Data (24 Dec: rebuild history from
   1 Apr 2025; nine gates ruled on; the first built month, NIFTY June 2025, is due after the cut-off).
4. **Futures open interest is live on `main`** (ENH-153) and the **`/tape` operator view** is live for the
   operator (ENH-154).
5. **PK Protocol v1.2** adopted 26 Dec (git first; one digest per growing record; one pointer per lane; a
   standing deletion approval). `knowledge_size` **1,301,728 / 2,000,000 (65.1 %)**, 132 documents, read
   28 Dec 10:26 IST (it was 82.2 % on 7 Dec).
6. **Q1-R held.** No reserved index-day was read for research; 38 access entries.

**What was found about the system.** The vendor's gamma is solved on spot plus about 10 % a year, so the stored
V2 net is tilted by 2.7 to 4.4 % of gross and its sign is not reliable under about 8 % of gross (data lane
TD-DATA1-NEW-13, -14; ENH-158 proposed). Fyers fills quiet minutes with a copy of the last bar. Gamma rows are
stored about five minutes after their quotes (TD-S110-NEW-5). The index is not captured from 15:15 to 15:30
(TD-S110-NEW-3).

**One outage on the last day.** Mon 28 Dec: the Dhan data-API subscription had lapsed; chain capture failed with
`401` from 08:30 to 09:10 IST; the operator renewed it and the 09:15 cycle was caught. The engine first called
the alerts routine and was wrong (AR D.65.21; TD-S110-NEW-10).

**Filed:** 13 TDs (TD-S110-NEW-1…13) and seven lane rows (TD-MG1-NEW-1…6, TD-FOI3-NEW-1); TD-S109-NEW-14 closed ·
**AR §D.65** (24 rows) · **ENH-153…158** minted (next free ENH-159) · **ADR-034** indexed (next free `ADR-035+`)
· System Map **§S110** · Data Inventory **§16** · STREAMS **v0.9** · intake **I-006** · reference **v88** ·
CLAUDE.md **v1.83** (no rule changed; three lines proposed) · three digests. **Not done at this pass:** the
tracker row; the Deployment Topology; the Experiment Compendium lines (the digest stands in for them); the
intake of OFL10 and retail S14. **Done later on 28 Dec:** tracker v2.26, Topology §S110, the Compendium table and
OFL10 (`docs/registers/intake/I007.md`; TD-S110-NEW-14); retail S14 taken from the
lane's own note. Rulings since: `docs/research/s111/rulings_s111.md`.

## NEXT SESSION PICKS UP

1. **DIM-1R:** the box test after 15:40 IST (hashes begin `642d557e` and `ebe5ef0b`; `DIM1R PASS (4/4 cells;
   mutants caught 24/24)`), then the operator's "freeze", then the run command, then the result against the six
   expectations in the definition.
2. **Data lane, after 15:40 on 28 Dec:** the operator applies `DATA1_step5_table_PROPOSED.sql` (sha256 begins
   `8d5c071c`); the lane builds NIFTY June 2025 twice and sends A1, A2, A4, B, C, D; then gate W1. Nobody uses
   the rows before the engine accepts the month.
3. **Fix lane:** the afternoon FX-12 window after 15:42 (access addendum 37); the FX-65 material, then the
   engine's ruling; FX-22 (SENSEX 27 and 30 Nov V2 backfill: dry-run output owed); the two new items of
   TD-S110-NEW-10.
4. **Order flow:** FX-01 box gate and install after 16:10, before Tue 26 Jan 2027; then the FX-38 pull request.
5. **Futures:** the first live verdict with unanswered minutes named by time; the docstring's "17".
6. **Margin readings** before the open on Tue 29 Dec (NIFTY) and Thu 31 Dec (SENSEX): TD-MG1-NEW-1. Chat and
   project knowledge get broker-minus-computed differences only.
7. **Owed by the engine:** DIM-2 (banded gamma sign, net on our own forward, per-strike readings; a deal that
   keeps runs of days together); the P9 test on the older year, which needs a sale-maker on the older vendor's
   bars; the proposal for ENH-158 as an ADR.
8. **With the operator:** the rulings listed in the rulings digest, part 3; the Dhan subscription's new expiry
   date; whether the three proposed lines enter `CLAUDE.md` (close inputs §8).
9. **After the merge:** the project-knowledge step from merged `main` (close inputs §7).
10. **About 21 Jan 2027, early Feb:** the Q1-R run and look (the expiry lane's); then ENTRY-1F.

## OPERATOR RULINGS, S110

**The rulings of 10 to 16 Dec are in fifteen dated files; those of 17 to 28 Dec are in
`docs/research/s110/rulings_s110_DIGEST.md` part 2 (30 rows), which also indexes the fifteen.** No lettered
table is repeated here.

## LANES (Doc Protocol v5.1 Rule 7 — pointers only; the hub register is `docs/registers/STREAMS.md`)

| Lane | Series / open session | Latest close inputs |
|---|---|---|
| Engine (hub) | S / **S110** open (documentation cut-off 2026-12-28) | `docs/research/s110/S110_close_inputs.md`; intake `docs/registers/intake/I006.md` |
| Order flow (tape) | MR-OFL / **OFL11** in session | `claude/ofl/MR_OFL10_close_inputs.md` (OFL10, 2026-12-09; taken 2026-12-28, I-007) |
| Retail | MR-S / **S15** in session | S14's close is in `retail-platform`; taken 2026-12-28, I-007 |
| Futures OI | MR-FOI / **FOI5** in session | `docs/research/futoi/MR_FOI4_close_inputs.md` (FOI4, 2026-12-09) |
| Board pin | MR-PIN / **PIN4** in session | `docs/research/pin_proof/MR_PIN3_close_inputs.md` (PIN3, 2026-11-25) |
| Parity (reference) | none — build closed 2026-10-09 (ADR-025) | `docs/research/parity_eval/` |
| Expiry day | MR-EXP / **EXP1** in session; owns Q1-R (run about 21 Jan 2027, look early Feb) | none yet; `claude/expiry/expiry_H1_handoff_FINAL_2026-12-04.md` |
| Margin | MR-MG / **dormant** from 2026-12-18 | `docs/research/margin/MR_MG1_close_inputs.md` (MG1, 2026-12-18) |
| Fix | MR-FIX / **FIX1** in session (opened 2026-12-19) | none yet; register `docs/research/fix/fix_lane_register_v0.2_2026-12-23.md` |
| Data | MR-DATA / **DATA1** in session (opened 2026-12-24) | none yet; plan `docs/research/data/DATA_plan_v0.1_2026-12-24.md`, register `docs/research/data/DATA_register.md` |

**Project knowledge:** every lane follows `docs/operational/MERDIAN_PK_Protocol_v1.md` (v1.2 from 2026-12-26): git first, one pointer per lane (`claude/<lane>/PK_INDEX_<lane>.md`), one digest per growing record. `knowledge_size` 1,301,728 / 2,000,000 (65.1 %) on 2026-12-28 10:26 IST.

## Previous session S109

> *The `NEXT SESSION PICKS UP` list inside this block is as written at the S109 close and is superseded by the S110 list above.*

**S109 — Monday 2026-11-30 ≈ 05:00 IST → Saturday 2026-12-05 10:26 IST** (engine lane; operator-called close).
The session in which gamma V2 began writing live beside V1, and in which the expiry lane's hand-off was built: an
expiry status on every pin read, live; and an expiry-day wall window on the priced move to the stop, applied and
switched off. Rulings **S109-A…M** (`docs/research/s109/rulings_s109.md`); intake **I-005** (no lane closed).
**This close was built from the commits, the session's notes and files, and a partial re-read of the chat**
(`docs/research/s109/S109_close_inputs.md` §1).

**State at close.** Engine `origin/main` is **`c5ec3c7`** (PR #17, 2026-12-05). Merges in the session: the S108
close **`44ac6f6`** (PR #9), `0d6b64b` (#10), `3722841` (#11), `30b6b71` (#12), `6e6d266` (#13), `dbe0396` (#14, a
revert), `f32463b` (#15, its restore), `a5ad99d` (#16), `c5ec3c7` (#17). This close is on branch
**`engine/s109-close`** cut from `c5ec3c7`, merged as PR #18 (`3291737`) on 2026-12-05. **No code is in the close.** The box's deploy
tree is at `c5ec3c7`. Marketview live = **`8062101`** (bundle `index-Ddc_JnGt.js`, 2026-12-05 09:59 IST).

**What is live that was not before.**

1. **Gamma V2 writes every cycle** (flag on Tue 1 Dec 06:11 IST; **ENH-150**). V2 runs equal V1 runs on 1, 2 and
   3 Dec. Gate checks 3 and 4 are closed (5 Dec): 84 views fingerprinted, 80 unchanged and the 4 changed are the
   pin views changed on purpose; V1 checker flat; `p3b2` V0–V4 OK on 174 runs; gamma step p50 6.6 / 6.9 s. **Owed:**
   the box measurement in a live session.
2. **Expiry status (ENH-151, hand-off H1-A).** `expiry_contract_stop` (6 rows), `expiry_run_status`, and
   `expiry_status` as the last column of `v_gex_pin_gross`, `v_gex_pin_maxpain`, `v_gex_strike_pin_zone`,
   `v_pin_board`. The Board hides the diagnostic pins on `LATE_EXPIRY` and `POST_STOP`. **Not yet seen on a real
   expiry day**: the first is NIFTY, Tue 8 Dec.
3. **India VIX from Dhan** (security id 21), after the exchange website refused the fetch on 4 Dec.
4. **The crontab and the spot guard for the timings in force from Mon 7 Dec**: the guard is keyed by date; the
   settled-close capture is on hold; the morning reconciliation reports without correcting; a spot run at 15:30 IST.
5. **Twelve `data_contracts` rows**: eight for `tape_live_*` (the contract runner now judges an intraday product on
   any time column), four for the V2 tables.

**What is built, applied and switched off.** The expiry-day wall window (**ENH-152**, hand-off H1-B): on a
contract's last day the walls are taken inside 1.5 × the move priced to the stop, and are withheld with a reason
when that figure cannot be trusted. `expiry_window_eval` and `v_expiry_move_to_stop` are new; `v_gex_strike_walls`
and `v_gex_strike_rank` are extended; `gex_cycle_history` has three provenance columns and its writer stores them;
the Board can label the window and every reason. **No `wall.move_to_stop.enabled.*` row exists, so nothing reads the
new window.** The spec was frozen by the operator before any replay; the replay (28 expiry days to 30 Nov) matched an
independent calculation on 2,315 runs and showed no difference with the switch off on 4,247 runs; it also showed the
figure breaking down at the 15:30 and 15:35 slots, which led to two dated amendments on the consultant's ruling.
**The SENSEX switch (target Thu 10 Dec) is the operator's alone, on a final acceptance package.**

**Two outages.** Thu 3 Dec: the 08:20 Dhan mint failed on its TOTP; three pre-open cycles lost. Fri 4 Dec: the
volatility step timed out on every cycle from 08:30 IST until a hotfix at 09:02.

**What was refuted or not met — Assumption Register §D.64 (17 rows).** `REVOKE … FROM PUBLIC` did not keep a new
function from `anon` and `authenticated` (D.64.5; closed the same sitting). The priced-move figure was stable and
wrong at the old closing-session slots, and the stability rules did not catch it (D.64.6, D.64.7). Mine: two Q1-R
sample days read before checking the frozen rule (D.64.11, disclosed in the access record); a crontab hold
installed a day early and restored (D.64.9); a date pair written from memory into a note to the consultant
(D.64.15).

**Filed:** 14 TDs (TD-S109-NEW-1…14) · **AR §D.64** · **ENH-151, ENH-152** minted, ENH-150 updated (next free
ENH-153) · no ADR (ADR-034 and an ADR-022 amendment owed; next free `ADR-034+`) · System Map and Topology **§S109**
· Data Inventory **§15** · STREAMS v0.5 (X3, X14 updated; X15 added) · intake **I-005** · tracker **v2.25** ·
reference **v87** · CLAUDE.md **v1.82** (no rule changed; one proposed).

## NEXT SESSION PICKS UP

1. **`engine/s109-close` is merged: PR #18, `3291737`.** The prune is done: PK was 92.3 % at the close and is
   **1,644,793 / 2,000,000 (82.2 %) on 2026-12-07 10:04 IST** (engine's own read; prune list in `docs/research/s109/S109_close_inputs.md` §4).
   The Tier A/B refresh from merged main follows the follow-up merge.
2. **Mon 7 Dec, 10:00–15:00 IST: the box measurement** (`free -m; uptime; ps -eo pid,comm,rss,pcpu --sort=-rss |
   head -8`), for the second ruling under S108-J.
3. **Mon 7 Dec, after the first cycles: the history writer's write path.** A count of the day's **SENSEX**
   `gex_cycle_history` rows by `wall_window_kind` (expect `FULL_DAY_SIGMA`, walls present). **NIFTY rows of 7 Dec are
   not read**: it is a Q1-R control day for the 8 Dec expiry.
4. **Mon 7 Dec: the V2 day count** for 23 Nov to 1 Dec in `gex_run_v2` (27 Nov and 30 Nov expected missing,
   TD-S109-NEW-8); then the backfill of the missing days outside market hours.
5. **Mon 7 Dec, the new timings:** after 15:35 IST, spot bars 15:15–15:29 present; after 16:20, one read of the
   vendor's 15:25–15:45 bars; the 08:50 reconciliation log for 4 Dec; then the settled-close writer rebuild as an
   ADR-022 amendment, and the decision on a 15:45 cycle (TD-S109-NEW-7). In session: the `tape_live` `cycle_health`
   read, then tighten the contract ceilings (X3).
6. **Tue 8 Dec, from 15:00 IST: the first real expiry status** (NIFTY): the Board hides the diagnostic pins in the
   last 30 minutes and after the stop. For H1-B that day: **execution health only** (no error, a row per symbol,
   the duration). No figure, status or wall of that day is read.
7. **Before Thu 10 Dec: the H1-B acceptance package** for the operator: pass, fail or unverified per gate; the
   rollback demonstration on production; null-wall handling on Board and Home; the writer against an `UNAVAILABLE`
   row (unverified today); the own-solve comparison and the tape cross-check as diagnostics, with their true
   coverage; ADR-034. The operator inserts `wall.move_to_stop.enabled.SENSEX` = 1 only on his explicit approval.
8. **Step 12 design** (the `v_gex2_*` views as one family): on the operator's word only.
9. **Lines to relay** to the order-flow, pin, expiry and futures-OI lanes: `docs/registers/intake/I005.md` §3.
10. **Carried, untouched in S109:** the PUBLIC grants (TD-S107-NEW-3); the signal builder (TD-PIN2-NEW-10); the next
    Board round (TD-PIN3-NEW-3, now with TD-S109-NEW-11); the `script_execution_log` read by host and sha
    (TD-S107-NEW-6); the Mumbai move (waiting on the operator's four items); the 22 PK-only engine files; everything
    in item 8 of the S107 list.

## OPERATOR RULINGS, S109

**All rulings live in `docs/research/s109/rulings_s109.md`**, the single source.

| # | Topic |
|---|---|
| **S109-A** | The expiry-day lane is opened; step 12 is not held for it |
| **S109-B** | Stage two of the V2 hook, by act, under S108-D |
| **S109-C** | The 7 Dec timings: spot guard by date; settled-close capture on hold |
| **S109-D, -E** | The volatility hotfix in market run-up, as an exception; India VIX from Dhan; no hand calls to Dhan quotes in market hours |
| **S109-F** | Hand-off H1: "yes to all 5" (the expiry lane's R1-29) |
| **S109-G** | "Fix the monitor": the contract runner, then eight intraday rows for the tape |
| **S109-H** | "Let's complete these"; the session's two streams named |
| **S109-I, -J** | The consultant's first two H1-B rulings adopted; Board access the operator only; the build spec frozen 06:32 IST on 5 Dec |
| **S109-K, -L** | The amendment taken to the consultant; his replay ruling adopted (guard, no window in the last 30 minutes, 1.5 unchanged, 8 Dec not inspected) |
| **S109-M** | Close called |
