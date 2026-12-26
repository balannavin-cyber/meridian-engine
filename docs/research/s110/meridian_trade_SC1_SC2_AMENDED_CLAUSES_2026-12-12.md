<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_SC1_SC2_AMENDED_CLAUSES_2026-12-12.md -->
# MERIDIAN TRADE: SC-1 and SC-2, amended clauses and gate results

Written Sat 2026-12-12 12:44 IST (read from the clock) by the engine lane. Tags: S0, T1.

**What this is:** the consultant reviewed the candidate of 08:25 IST (`meridian_trade_SC1_SC2_CANDIDATE_2026-12-12.md`), approved its direction and asked for four corrections, then "only the amended contract clauses and gate results". This file holds those. Each clause below **replaces** the named part of the candidate; everything else in the candidate stands. Not frozen. Nothing is built. No implementation is authorised.

## A. SC-1: comparison across missing cycles (replaces "Trigger" and the missing-run line of "Abstains" in candidate section 2)

1. **Valid cycle:** a cycle of the same session whose run is present, with the session gate open, spot above 0, and an expiry status that is not `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`.
2. **Comparison cycle:** the last valid cycle before T in the same session.
3. **Consecutive** (the comparison cycle is the 5-minute grid point before T): compare normally. A different strike is a migration, with a cause from the cause table.
4. **After a gap** (one or more grid points between them have no valid cycle): compare with the comparison cycle and store the gap: the number of grid points, the first and the last of them, and for each why it was not valid. A different strike is recorded as **`CHANGE_OBSERVED_AFTER_GAP`**. The Readout says the strike was X at the comparison cycle and Y at T. **It never says, or implies, at which point in the gap the change happened.** The cause is `CAUSE_UNDETERMINED` unless the stored facts of the two cycles alone establish it.
5. **No comparison cycle** (first valid cycle of the session): a **`BASELINE`** record of the entity's strike and facts. No migration is declared.
6. **Abstention** applies to the current cycle only: when T itself is not a valid cycle, an abstention record with its reason is written. A missing earlier cycle is handled by rule 4, not by abstaining.

## B. SC-1: episodes and terminal records (replaces "States" in candidate section 2; amends the cause table's first row)

1. **Three entities** (`GROSS_PIN`, `CALL_WALL`, `PUT_WALL`), each with a sequence of **episodes** in a session. Every migration opens a new episode with its own identity, linked to its entity and to the episode before it.
2. **Within an episode:** Detected at the migration cycle; Developing at each later valid cycle in which the entity's strike is unchanged. The count of cycles held is a stored fact; no count is a threshold.
3. **Every episode ends with exactly one terminal record:**

   | Terminal | When |
   |---|---|
   | `SUPERSEDED` | The entity's strike changes to a third strike; the new episode is linked |
   | `REVERTED` | The entity's strike returns to the strike it held before this episode; the new episode is linked |
   | `SUPPRESSED_LATE_EXPIRY` | The run's expiry status becomes `LATE_EXPIRY`. **Written at that cycle for every open episode**, so none is left Developing behind the abstention rule |
   | `CONTRACT_STOPPED` | Expiry status `POST_STOP` reached with an episode still open (for example after a gap that skipped the late period) |
   | `SESSION_ENDED` | The session's last valid cycle has passed |
   | `ENTITY_UNAVAILABLE` | Walls only: the window returns no wall (`UNAVAILABLE`), reported as itself |

4. A `BASELINE` record opens the session's first episode for each entity without declaring a migration.
5. **`RANKING_CHANGED` means only that the order of two eligible strikes in the ranked quantity reversed.** The record stores, for both strikes at both cycles, the inputs of that quantity: call and put OI, the vendor gamma of each leg and which legs were usable, and spot. **Neither the record nor the Readout attributes the reversal to traders changing positions**; a change in OI, in vendor gamma, or in spot can each produce it, and the stored inputs show which moved.

## C. SC-2: attaching the immutable tape label (replaces the `TAPE_LABEL_ATTACHED` row and the paragraph on historical labels in candidate section 3; replaces candidate section 4, second bullet)

1. **The label row is the evidence.** Labels are insert-only and the first label wins. The strike, leg, grid time, label, reason, partial flag and rule version are taken **from the label row itself**. The tape's cycle, event and wall tables are re-sent and can change after the fact; nothing is taken from them as they read later.
2. **Attachment requires all of:** same symbol; the label's leg is the wall's leg (CE for the call wall, PE for the put wall); the label's strike equals the Board wall strike of the record; the label's grid time is the record's cycle; the label is not `NO_READ`; the label has a `written_at`; **and a read made at emission returns the row** (the visibility check of candidate section 5, item 2, which stands: `written_at` is the insert time and a row is visible only at commit).
3. **Mismatch is judged on the label's own strike.** A label for the same leg and grid time whose strike differs from the Board wall strike gives `WALL_DEFINITION_MISMATCH`, with both strikes stored.
4. **No later substitution.** A replay uses the stored label rows and their stored `written_at`. It never recomputes a tape wall or label and attaches the result to an earlier record. If a label arrives after emission, the delayed read is a new record carrying the observation time and the publication time; the first record is untouched.
5. **Labels with no `written_at`** (every label written before 12 Dec 2026 about 12:30 IST, when the column was added): descriptive evidence only. A replay that uses them says in every record that availability is assumed and states the assumed delay. It is never presented as the original as-seen read.
6. **Each record stores both source identities and all clocks:** the chain run id, its run time and its write time; the label's key (symbol, trading day, grid time, wall, rule version), its nominal `as_of`, its `written_at`, and the tape's `live_run_id` and `code_sha`.
7. **Chain-run identity between the tape and the chain is now measured, and is stated only as measured** (section E, gate 3): the tape wall row's `chain_run_ts` equals the per-cycle history's run time cut to whole seconds, with exactly one match, on every point checked. Rule: where exactly one run matches, the record stores that run id as the tape's source run; where none or more than one matches, the record says `TAPE_RUN_UNMATCHED`, the label is not attached, and the grid-based alignment is not offered in its place as identity.

## D. SC-2: entry, departure and precedence (replaces "Entry kinds", "States" and the last sentence of that paragraph in candidate section 3)

1. **Entry kinds** (stored with the previous and current spot and the previous and current wall strike, so every movement is on the record):

   | Entry kind | When |
   |---|---|
   | `SPOT_APPROACHED` | The wall strike is unchanged and spot came within one step |
   | `WALL_MOVED_TO_SPOT` | The wall strike changed, spot's move alone would not have brought it within a step of the old wall, and spot was already within a step of the new strike's position at the previous cycle |
   | `BOTH_MOVED` | The wall strike changed **and** spot moved, and neither movement alone accounts for the encounter. **Both movements are reported; the encounter is attributed to neither** |
   | `FIRST_CYCLE_OF_SESSION` | Already within a step at the first valid cycle |
   | `CROSSED_BETWEEN_SAMPLES` | More than a step on one side at one cycle and more than a step on the other at the next. No encounter is invented; no tape evidence is attached |

   Wall-change entries link to the SC-1 episode of that wall.
2. **Side at entry** is stored as a fact: spot `BELOW`, `ABOVE` or `AT` the wall strike at the Detected cycle.
3. **Approach direction** is stored only for `SPOT_APPROACHED` (the side spot came from). For every other entry kind it is `NOT_ESTABLISHED`.
4. **Departure, always as facts:** `DEPARTED_ABOVE` or `DEPARTED_BELOW` when spot is more than one step from the wall strike on that side.
5. **`CROSSED` and `LEFT` are added only where an approach direction exists:** `CROSSED` when spot departs on the side opposite to its approach; `LEFT` when it departs on the side it came from. **With approach `NOT_ESTABLISHED` the record carries the departure side and the side at entry, and neither label.** Both are positions of spot, not verdicts about the wall.
6. **Precedence, when more than one thing is true at a cycle** (the highest applies; everything else true at that cycle is stored as facts in the same record):
   1. T is not a valid cycle for this contract: abstention. If the cause is `LATE_EXPIRY`, a terminal `SUPPRESSED_LATE_EXPIRY`; if the session or contract ended, `SESSION_ENDED` or `CONTRACT_STOPPED`.
   2. Spot is more than one step from the wall strike: **terminal** (`DEPARTED_ABOVE` or `DEPARTED_BELOW`, with `CROSSED` or `LEFT` where rule 5 allows). Never merely Changed.
   3. The Board wall strike changed and spot is within a step of the new strike: terminal `WALL_MOVED` for this episode, and a new linked episode opens with entry kind `WALL_MOVED_TO_SPOT` or `BOTH_MOVED`.
   4. Spot passed the wall strike and is still within a step: Changed, `PASSED_STRIKE`.
   5. The tape evidence state or the label changed: Changed, with the old and new state.
   6. Otherwise: Developing.

## E. Gate results at 12:44 IST, 12 Dec 2026

| # | Gate | Result |
|---|---|---|
| 1 | Full-session gross-pin parity, flags only, same run on both sides | **Not yet run.** Table and job applied 08:16 to 08:21 (job 48). SENSEX Mon 14 Dec, NIFTY Wed 16 Dec. First single-run check passed (SENSEX, 11 Dec). An unequal run is a stop |
| 2 | Rule card for the gross pin | **Applied 08:25**, two cards and two lineage rows, read back. **Not yet judged by the checker** (first cycle Mon 14 Dec) |
| 3 | Meaning of `chain_run_ts` | **Resolved and measured.** The tape lane's code read: it is the gamma run's time rendered to whole seconds, fraction cut. Counts-only read on the eight free days (operator, 12:44): NIFTY 300 of 300 and SENSEX 295 of 295 tape wall points equal the per-cycle history's run time truncated to the second; 0 equal it exactly; 0 with more than one match. The history's `chain_ts` truncated matches on the same 595 of 595 |
| 4 | True write time on tape labels | **Applied about 12:30** on `tape_live_label` and `tape_live_wall` (`written_at`, default `clock_timestamp()`), read back. The tape lane's code read: labels are never updated; a wall re-send does not touch the column. **Not yet shown:** a row carrying it (first on Mon 14 Dec), and the visibility check in operation (it does not exist until a build) |
| 5 | Corrections A to D | This file |

**SC-1** can go to the operator for freeze after gates 1 and 2. **SC-2** after gate 4 has been seen on real rows. Neither needs further historical research.

## F. A correction to the engine's own record

At 08:45 IST the engine told the operator and wrote to the tape lane that the first wall-encounter query matched nothing because the history table's chain time is "a different clock by design". **That was wrong.** Gate 3 shows both history clocks agree with the tape's to the second; the first query failed because it compared a whole-second value with a value carrying fractions of a second. Section 4, second bullet, of the candidate is replaced by clause C.7.
