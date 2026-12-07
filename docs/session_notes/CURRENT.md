# CURRENT.md — MERIDIAN Live Session State

> **Living file.** Overwritten at the end of every session to reflect what just happened and what the next session is for.
> Claude reads this immediately after `CLAUDE.md` at session start. It replaces the practice of manually pasting a "session resume block."
> **History.** Every session block before S89 lives in [`docs/registers/CURRENT_history.md`](../registers/CURRENT_history.md) — committed to git, **not** uploaded to project knowledge. Split at the S78 doc-close per **TD-S73-NEW-8**; S78 demoted to history at the S80 doc-close and **S81 at the S83 doc-close**, S82 at the S84 doc-close, **S83 at the S85 doc-close**, **S84 at the S86 doc-close** **S85 at the S87 doc-close** **S86 at the S88 doc-close**, **S87 at the S89 doc-close** and **S88 at the S90 / AM-1 doc-close**, each moved verbatim rather than retyped — the S87 move asserted byte-identical at **19,184 B**, sha256 `52b9364b…` on both sides. **S89 moved at the S91 close**, asserted byte-identical at **8,079 B**, sha256 `e2bec976…` on both sides. **S90 (with the AM-1 post-close block) moved at the S92 close**, asserted byte-identical at **9,482 B**, sha256 `8466bfbb…` on both sides. **S91 / AM-2 moved at the S93 close**, asserted byte-identical at **9,208 B**, sha256 `d5dc4e19…` on both sides. **S92 moved at the S94 close**, asserted byte-identical at **9,049 B**, sha256 `6f45dd8b…` on both sides. **S93 moved at the S95 close**, asserted byte-identical at **8,092 B**, sha256 `c84882be…` on both sides. **S94 moved at the S96 close**, asserted byte-identical at **8,326 B**, sha256 `0537ac73…` on both sides. **S95 moved at the S97 close**, asserted byte-identical at **4,816 B**, sha256 `f63116f5…` on both sides. **S99 (its pointer block, 1,090 B, sha256 `56ab7a26…`) and S100 (7,695 B, sha256 `d11e991b…`) moved at the S101 close (run in S102)**, each asserted byte-identical on both sides. **S100 (its pointer block, 1,738 B, sha256 `e9003302…`) and S101 (5,674 B, sha256 `6a68012f…`) moved at the S102 close (run in S103)**, each asserted byte-identical on both sides. **S101 (its pointer block, 1,116 B, sha256 `7313f892…`) and S102 (7,511 B, sha256 `8c50b1b1…`) moved at the S103 close (run in S104)**, each asserted byte-identical on both sides. **S103 (its pointer block with the S103 rulings, 1968 B, sha256 `771a46c4…`) and S104 (8023 B, sha256 `23ed8d18…`) moved at the S105 close**, each asserted byte-identical on both sides. **S105 (5607 B, sha256 `c0127326…`) moved at the S107 close**, asserted byte-identical on both sides. **S106 (7098 B, sha256 `dcc3961b…`) moved at the S108 close**, asserted byte-identical on both sides. **S107 (7241 B, sha256 `e39dec4e…`) moved at the S109 close**, asserted byte-identical on both sides. This file carries the current session and one predecessor, and nothing else.

---

## Last session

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

## LANES (Doc Protocol v5.1 Rule 7 — pointers only; the hub register is `docs/registers/STREAMS.md`)

| Lane | Series / open session | Latest close inputs |
|---|---|---|
| Engine (hub) | S / **S110** next | `docs/research/s109/S109_close_inputs.md`; intake `docs/registers/intake/I005.md` |
| Order flow (tape) | MR-OFL / **OFL10** in session | `claude/ofl/MR_OFL9_close_inputs.md` (OFL9, 2026-11-24) |
| Retail | MR-S / **S14** in session | `claude/retail/MR_S13_close_inputs.md` (S13, 2026-11-23) |
| Futures OI | MR-FOI / **FOI3** in session | `claude/futoi/MR_FOI2_close_inputs.md` (FOI2, 2026-11-19) |
| Board pin | MR-PIN / **PIN4** in session | `docs/research/pin_proof/MR_PIN3_close_inputs.md` (PIN3, 2026-11-25) |
| Parity (reference) | none — build closed 2026-10-09 (ADR-025) | `docs/research/parity_eval/` |
| Expiry day | MR-EXP / **EXP1** in session (opened 2026-12-01; hand-off H1 FINAL 2026-12-04) | none yet; `claude/expiry/expiry_H1_handoff_FINAL_2026-12-04.md` |

**Project knowledge:** every lane follows `docs/operational/MERDIAN_PK_Protocol_v1.md` — P5 at open, P4 at close, PK delta in its close inputs; the engine runs P6 and records `knowledge_size` here at every close. **At the S109 close: 1,845,625 / 2,000,000 (92.3 %) on 2026-12-05 10:33 IST; above the 90 % hard stop. No lane adds a file until owners prune**; the engine's list of what can go is in `docs/research/s109/S109_close_inputs.md` §4. **After the prune (2026-12-07 10:04 IST): 1,644,793 / 2,000,000 (82.2 %)**, above the 80 % target, below the 85 % prune line.

## Previous session S108

> *The `NEXT SESSION PICKS UP` list inside this block is as written at the S108 close and is superseded by the S109 list above. Its items 1, 2 and 3 are done except the box measurement (stage-one check clean; flag on 2026-12-01 06:11 IST; checks 3 and 4 closed 2026-12-05). Item 5 is done for the two V2 tables (the gross views still have no contract row). Item 7's first live day passed; one HTTP 429 was the engine's own (TD-S109-NEW-5). The E-4 INSERTs of item 8 are done. Items 4, 6 and the rest of 8 are carried in the S109 list, items 8 and 10. This close's merge was `44ac6f6` (PR #9, 2026-11-30).*

**S108 — Thursday 2026-11-26 ≈ 10:30 IST → Sunday 2026-11-29** (engine lane; documentation prepared on the
operator's request of 29 Nov 21:39 IST).
The session in which gamma V2's rule was settled and its writer was put into the live script with the switch off.
Decision **ADR-033 ACCEPTED with scope** (§10); rulings **S108-A…O** (`docs/research/s108/rulings_s108.md`);
intake **I-004** (no lane closed; four engine-owned items for lanes in session).

**State at close.** Engine `origin/main` is **`b24ff39`** (PR #8, 2026-11-28); the S107 close merged as
**`84fbe14`** (PR #7, 2026-11-26). This close is on branch **`engine/s108-close`** cut from `b24ff39`, for the
operator to merge: 60 new files under `docs/research/s108/`, intake `I004.md`, the patch script with its payload,
and the register edits. **No code changed in this close.** Marketview live = `d7642c2`, unchanged in S108.

**What changed on production in S108.**

1. **The V2 writer hook is in the live gamma script, off** (`compute_gamma_metrics_local.py`, `gamma_v2_writer.py`;
   `cee6654`, `b9ecffa`, PR #8). Deployed to the box 2026-11-28 with `MERDIAN_GAMMA_V2` unset: each run prints
   `gamma_v2_status=DISABLED`. A V2 write is bounded at 10 s. **Mon 30 Nov is the first trading day on the patched
   script.** **ENH-150.**
2. **`gex_run_v2` holds 19,224 runs** to 2026-11-26 (26 Nov written in the gate's check 6 and kept).
3. **The box is t3.medium** (2026-11-28) and its deploy tree is at `b24ff39`; it had been at `0b9aa10`, a week
   behind (TD-S108-NEW-1).
4. **For the futures-OI lane:** table `futures_oi_1m`, role `futoi_w` and two contract rows applied 2026-11-29
   after the engine's review (STREAMS X13). The writer is not yet live.

**What was decided.** ADR-033 accepted: one gamma per strike within 5 % of spot, in session, as a stopgap
(§D.61.2 stands, R9 open). **The guard is unchanged and its question closed; no rule v1.3.** Step 13 stays one
release. The sign of net gamma is not shown as a confident reading near zero. Box work is allowed in market hours
for reads, git and jobs under `ulimit -v`; CPU-heavy jobs stay out until a measured session. The move to Mumbai is
the box only.

**What the two studies found.** Vendor-greeks (frozen 27 Nov, run 29 Nov): the reference gate passed on all four
conventions; **no verdict** on which leg is nearer or on NIFTY far-strike gamma. Guard sensitivity (frozen and run
29 Nov, 19,224 runs, five integrity checks pass): **not material** on either symbol against no guard and two
spot-scaled limits; far-strike gross is 0.71 % / 0.35 % of band gross.

**What was refuted or not met — Assumption Register §D.63 (11 rows).** The deploy tree did not follow `main`
(D.63.1). "The hook catches its exceptions" did not cover a hang; found by reading the caller, fixed before deploy
(D.63.2). The guard removes half of NIFTY's far gross and still does not move a Board figure (D.63.4). Mine: two
percentages written into a record without being computed, corrected within the hour (D.63.7); a database move
answered when the box was asked (D.63.9).

**Filed:** 7 TDs (TD-S108-NEW-1…7) · **AR §D.63** · **ADR-033 §10, status ACCEPTED** (Decision Index annotated;
next-free still `ADR-034+`) · **ENH-150 updated** (next-free ENH-151) · System Map and Topology **§S108** · Data
Inventory **§14** · STREAMS v0.4 (X2, X9, X11, X12 updated; X13 added) · intake **I-004** · tracker **v2.24** ·
reference **v86** · CLAUDE.md **v1.81** (rule 23 annotated by ruling S108-J) · PK Protocol P8 (same ruling).

## NEXT SESSION PICKS UP

1. **Mon 30 Nov, after 15:40 IST: the stage-one check.** In the runner log, every `gamma_v2_status` line of the
   day reads `DISABLED` (about 174: 87 runs per symbol); `gex_run_v2` has no `v2-1.2` row.
2. **Mon 30 Nov, after 16:30 IST (deploy window): stage two**, approved by S108-D. The operator appends
   `MERDIAN_GAMMA_V2=1` to the engine `.env` and reads the value back through `dotenv_values` (never `cat` or
   `grep` the file). First V2 rows: Tue 1 Dec pre-open. Rollback: remove the line.
3. **Tue 1 Dec, after 15:40 IST: checks 3 and 4.** Repeat the per-view fingerprint and compare with
   `docs/research/s108/step11/R2_view_fingerprint_BEFORE_2026-11-27.json`; read the V1 checker rows (R3); run
   `p3b2_sweep` over the day's live rows. Statements are in the gate document. Record the day's `free -m` and CPU
   for the second ruling under S108-J.
4. **Step 12 design, for the operator's approval before anything is built:** the `v_gex2_*` views as one family,
   run and expiry scoping (ADR-021), the near-zero flag (S108-M), expiry day after 15:30 (TD-S108-NEW-4). First
   trace every reader of post-close runs.
5. **`data_contracts` rows** for the V2 tables and the two gross views (TD-S107-NEW-2).
6. **The Mumbai move** (box only): waiting on the operator's four items; then a weekend, by the plan.
7. **Futures-OI lane's first live day:** read the engine's capture logs for 429 or DH-904 beside the writer's
   (shared Dhan quote limit); watch for a refused connection (limit 1 and the pooler).
8. **Carried, untouched in S108:** the `script_execution_log` read (TD-S107-NEW-6); the operator's market-hours look
   at the live Board against `v_gex_pin_gross`; the next Board round (TD-PIN3-NEW-3, TD-S107-NEW-1); the PUBLIC
   grants (TD-S107-NEW-3); the signal builder (TD-PIN2-NEW-10); the E-4 contract INSERTs and the `''` confirmation
   for the order-flow lane (X3); everything in item 8 of the S107 list below.
9. **Project knowledge:** the PK delta is in `docs/research/s108/S108_close_inputs.md`. The engine deletes nothing
   from PK; it lists what can go and the operator deletes.

## OPERATOR RULINGS, S108

**All rulings live in `docs/research/s108/rulings_s108.md`**, the single source.

| # | Topic |
|---|---|
| **S108-A** | Vendor-greeks pre-registration: four amendments before any freeze |
| **S108-B, -C** | Step 11 gate: offline builds; the 26 Nov write kept; D1 only after a scratch rehearsal; a hook timeout required, 10 s |
| **S108-D** | Commit on a branch and test on the box; the hook in two stages; the pre-registration frozen |
| **S108-E, -F** | The operator runs git; the box is upsized; "Mumbai" is the box only |
| **S108-G, -H, -I** | ADR-033 accepted with scope; step 13 one release; no repeat study, a guard study instead |
| **S108-J** | Box work in market hours: reads, git and `ulimit -v` jobs yes; CPU-heavy jobs after a measured session |
| **S108-K, -L** | Guard study frozen; rule v1.2 unchanged, guard closed, no v1.3 |
| **S108-M, -N, -O** | Near-zero caveat; three separate approvals; the definition of done for gamma V2 |

