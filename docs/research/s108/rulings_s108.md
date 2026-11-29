<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/rulings_s108.md -->
# S108 rulings (engine lane; Thu 2026-11-26 after the S107 close → Sun 2026-11-29)

Single source for the session's rulings. All by the operator, in the engine chat. Times IST. Where a ruling was
given as agreement to a recommendation, the recommendation is stated as the ruling and the operator's words are
quoted.

The pin lane's rulings of 27 Nov 05:17 (step 10 "go with care"; the vendor-greeks study gates step 13, not step 11;
no V2 figure on the Board before the study reports and the operator rules; step 9 is not re-cut) were given in the
pin lane and are recorded in `docs/research/pin_proof/` (PK `claude/pin/to_engine_LATEST.md`, `TRACKER.md`). They
are not repeated here.

## Fri 2026-11-27

| # | Time | Ruling | Operator's words |
|---|---|---|---|
| **S108-A** | 07:28 | **Vendor-greeks pre-registration not frozen; four amendments.** (1) G1 and question (a) use only legs with vendor gamma at or above 2e-4. (2) Verdicts are computed under every spec that passes the gate and stand only if all passing specs agree; otherwise "depends on the convention, no verdict"; G1 reported for all four specs. (3) Stratum S1 (dte 0 after 15:30) is descriptive only. (4) Question (a) is reported and decided separately below and above the forward. Also: state the number of SQL statements and the expected time of each. | "PRE-REGISTRATION: not frozen. Amend these four, then bring it back" |
| **S108-B** | 07:28 | **Step 11 gate.** Approved: the offline builds (hook replay test, fault-injection test, revert rehearsal, D1 scratch rehearsal). Approved: the 26 Nov V2 write in the check 6 run list, with a `gex_strike_v2` fingerprint before and after; the 26 Nov rows are kept if recovery passes. Approved: reads R1, R2, R2b, with R2 per view (name and md5 of the definition). **D1 not on production until rehearsed on scratch** ("I expect an ambiguity error"; the rehearsal found exactly that). **A hook timeout is required before the hook goes live.** Rollback order accepted (unschedule `p3b2` first). | "Write nothing to PK until I say" (stood until 29 Nov 14:03, when the upsize note was asked for) |
| **S108-C** | 18:14 | After the rehearsal: **D1 runs on production; read R4 runs; the hook's time bound is 10 seconds.** | "Agree" (to the engine's "best educated view") |
| **S108-D** | 18:35 | **Three decisions, as recommended.** (1) The time bound and the two tests are committed on a branch, not straight to `main`, and run on the box from a separate clone. (2) **The hook is approved in two stages:** stage one, the patch applied at the weekend with `MERDIAN_GAMMA_V2` unset, so Monday runs the patched script with V2 off; stage two, the flag set on Monday evening, Tuesday the first V2 day, then checks 3 and 4. Turning it off is unsetting the flag. (3) **The vendor-greeks pre-registration v2 is frozen as it stands.** | "all 3 as recco'ed. for 1 give me the link with instructions" |

## Sat 2026-11-28

| # | Time | Ruling | Operator's words |
|---|---|---|---|
| **S108-E** | morning | **The operator runs git himself; the engine chat is given no push access.** The engine gives the repository link and exact commands. (Merges to `main` go through a pull request with a merge commit: the repository's rule, met by PR #8.) | "Give me the link to github repo and instructions i'll run it" |
| **S108-F** | day | **The production box is upsized to t3.medium** (the operator's action, done this day; it reverses the "no box resize" of S107-E). **The planned move to Mumbai is the EC2 box only; the database does not move.** The vendor-greeks statements are built and run at once, there being no market on 28 and 29 Nov. | "I DONT MEAN SUPABASE. I mean ONLY STOCHOLM TO MUMBAI"; "Do it now. No markets today and tomorrow" |

## Sun 2026-11-29

| # | Time | Ruling | Operator's words |
|---|---|---|---|
| **S108-G** | 14:03 | **ADR-033 accepted**, with this scope: one gamma per strike (the mean of the two legs) is the V2 method for net exposure **within 5 % of spot, in session, as a stopgap**. Assumption Register §D.61.2 ("not established") stands; R9 (own solve against vendor gamma) stays open. Outside the audited scope and recorded as limits: beyond 5 % of spot, duplicate leg rows, expiry day after 15:30. The guard in rule v1.2 step 3 was provisional pending the study of S108-I; see S108-L. | "I accept all 3 as recco'ed" |
| **S108-H** | 14:03 | **Step 13 stays one release** (net gamma, strike exposure, concentration, Net peak, net river), after the guard ruling. The band figures do not go first. The gross pin is already live and is not part of step 13. | same |
| **S108-I** | 14:03 | **No repeat of the vendor-greeks study.** A narrow guard study goes ahead instead: input check by reading code, then a pre-registration for the operator to freeze. | same |
| **S108-J** | 14:12 | **Box work in market hours**, effective Mon 30 Nov: allowed for reads, git and jobs under `ulimit -v`; CPU-heavy jobs (the full fixture suite, backfills, replays) stay outside 08:30 to 15:40 IST until one live session on t3.medium is measured with the tape writer and the V2 hook both on, then a second ruling; `ulimit -v` stays on every job. The deploy window (S90-J) is unchanged. | "this proposed ruling is fine" |
| **S108-K** | 14:49 | **Guard study pre-registration frozen as drafted:** peak = the largest \|net\| strike; thresholds 2 % / 5 % / 5 % / 10 %, near-zero 0.05, three days removed; two spot-scaled variants. | "freeze" |
| **S108-L** | 16:49 | **Guard: rule v1.2 stands unchanged. The guard question is closed. No v1.3.** Basis: `engine_result_guard_sensitivity_2026-11-29.md` (not material on both symbols against no guard and both spot-scaled limits; five integrity checks pass on 19,224 runs). Confined to the tested data, alternatives and thresholds; not a claim that the vendor's far-strike gamma is correct; re-check if far-strike exposure grows materially. Step 13's source rule is settled for the V2 Board family, with the recorded limits. | "go ahead" (to the ruling text of 16:48 with the engine's additions) |
| **S108-M** | 16:49 | **Near-zero net caveat goes into step 13's presentation rules:** the sign of aggregate net gamma is not shown as a confident reading when net is near zero. Evidence: near-zero on 1,383 of 8,648 NIFTY and 1,516 of 8,596 SENSEX in-session runs. The engine proposes the study's 0.05 cut as a flag in the step 12 views; the cut itself is not yet ruled. | same |
| **S108-N** | 16:49 | **Three approvals stay separate:** live shadow writing (step 11; S108-D), the gamma source rule (S108-G, S108-L), the Board move (step 13; not given). | same |
| **S108-O** | 16:49 | **Definition of done for gamma V2 (ADR-033):** arithmetic verified (done for the backfilled history; live rows by checks 3 and 4); source rule and limits recorded; guard ruled (done); live shadow writer stable (checks 3 and 4); V2 views reconciled (step 12); Board family moved and verified (step 13). Outside it: whether gamma predicts price, dealer positioning, strategy profit, R9. | same |

**Not a ruling, recorded for the trail (29 Nov, about 15:00):** at the operator's request the engine reviewed the
futures-OI lane's DDL (`futures_oi_1m`, role `futoi_w`, two contract rows): approved with four changes
(`engine_review_reply_futoi_ddl_2026-11-29.md`). The lane committed the files (`1a91342` on `foi/live-ingest`); the
operator applied them the same day about 15:20 IST and the post-apply check passed (the lane's record). STREAMS X13.

## Open after 29 Nov (not ruled)

1. **Step 12** (the `v_gex2_*` views): not approved to build.
2. **Expiry day after 15:30 in the V2 views:** exclude or flag. Belongs to the step 12 design.
3. **The near-zero cut** (S108-M): 0.05 proposed, not ruled.
4. **NIFTY IV outside 1 to 100** (TD-S108-NEW-3): recorded, no clamping; impact on IV consumers not measured.
5. **Second ruling on CPU-heavy jobs in market hours** (S108-J), after the measured session.
6. **The Mumbai move:** plan written (`engine_box_move_plan_stockholm_to_mumbai_2026-11-28.md`); not started.
