<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_SC2_wall_encounter_v1_FOR_FREEZE_2026-12-12.md -->
# MERIDIAN TRADE: SC-2 Wall Encounter v1

Written Sat 2026-12-12 12:51 IST (read from the clock) by the engine lane. Tags: S0, T1.

**Status: CONSOLIDATED TEXT FOR FREEZE. Not frozen.** It becomes frozen only by the operator's word, recorded in the engine's rulings file with this document's id, after the gate in section 9 is shown. It is self-contained: it replaces, for SC-2, the candidate of 08:25 IST and the amended clauses of 12:44 IST, and takes in the consultant's three reviews of 12 Dec. After a freeze it changes only by a separate, dated amendment on the operator's word.

**A freeze of this file approves the design only.** No build, deployment, strategy test, backtest or trade.

## 1. What it reports, and what it is not

That spot has come within one strike step of a Board wall, what evidence exists there, and where spot went next, as facts. It makes no claim that a wall holds or breaks, and no claim about what follows a tape label.

**It is not a complete chain-and-tape synthesis.** On the days measured (four free days per index, 189 grid points with spot near a Board wall) a usable tape label at the same strike and grid point existed at 112 points (59.3 %); 66 carried a label that could not be read; 11 had a tape wall at another strike. None was HIT or ABSORBED. These are counts of grid points, not of encounters, and the labels' availability at the time is not proven for that period. They describe coverage. They validate nothing.

## 2. Definitions

| Term | Definition | Source |
|---|---|---|
| **Board wall** (the reference) | The largest call OI and the largest put OI strike inside the window: the sigma band on an ordinary day, the expiry-day window of ADR-034 when its switch is on | `v_gex_strike_walls`, kept per cycle in `gex_cycle_history` |
| **Tape wall** (evidence only, never an entity) | The largest call OI and put OI strike over every strike of the front expiry, no band | The tape's own computation; `tape_live_wall` |
| **Tape label** | Per wall and grid point to 15:30: QUIET, THINNING, HIT, ABSORBED or NO_READ, with a reason, a partial flag and a rule version. Insert-only; the first label wins | `tape_live_label` |
| **One strike step** | 50 points for NIFTY, 100 for SENSEX. From the strike grid, not from outcomes | — |
| **Valid cycle** | A cycle of the session whose chain run is present, with the session gate open, spot above 0, an expiry status that is not `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`, and a window that returned walls | — |

The two walls were different strikes on 8 to 23 % of all grid points measured and on 5.8 % of the near-wall points. A mismatch is an ordinary case.

## 3. Episodes and entry

An **episode** belongs to one wall (call or put) at one strike. It has its own identity and is linked to the SC-1 episode of that wall and to any episode it follows.

**Entry** is judged at a valid cycle T at which no episode is open for that wall leg and spot is within one step of the wall strike W(T). With S the spot, and "previous" the last valid cycle:

| Entry kind | When |
|---|---|
| `FIRST_CYCLE_OF_SESSION` | There is no previous valid cycle |
| `SPOT_APPROACHED` | The wall strike is unchanged from the previous cycle |
| `WALL_MOVED_TO_SPOT` | The wall strike changed; the previous spot was already within a step of the new strike; and the current spot is not within a step of the old strike |
| `BOTH_MOVED` | **Every other case in which the wall strike changed.** No movement is named as the cause |

For every entry the record stores each movement separately: previous and current spot; previous and current wall strike; and two flags, "the wall's move alone was enough" (previous spot within a step of the new strike) and "spot's move alone was enough" (current spot within a step of the old strike). The four kinds above are exhaustive.

**`CROSSED_BETWEEN_SAMPLES`** is a record, not an episode: the wall strike is unchanged, and spot was more than a step on one side at the previous cycle and more than a step on the other at T. No encounter is invented and no tape evidence is attached.

Stored at entry as facts: **side at entry** (spot `BELOW`, `ABOVE` or `AT` the wall strike) and **approach direction** (the side spot came from, for `SPOT_APPROACHED` only; `NOT_ESTABLISHED` for every other kind).

## 4. Tape evidence state, one per record

| State | When | The read may say |
|---|---|---|
| `TAPE_LABEL_ATTACHED` | Every condition of section 5 holds | The measured condition of the label, in the words of the tape's frozen rule for that rule version: QUIET, "no concentrated flow and no thinning were observed, and both were measurable"; THINNING, "resting quantity thinned; no concentrated flow"; ABSORBED, "flow concentrated at this strike and the resting quantity did not fall over the window"; HIT, "flow concentrated and the resting quantity fell" |
| `TAPE_NO_READ` | As above, but the label is `NO_READ` | The tape could not be read, with the label's reason. Nothing about flow or depth |
| `WALL_DEFINITION_MISMATCH` | A label exists for the same symbol, expiry, leg and grid point, and its strike differs from the Board wall strike | Both strikes. **Never QUIET.** No statement about flow or depth at the Board wall |
| `TAPE_RUN_UNMATCHED` | The tape's source run cannot be matched to exactly one chain run (section 5, rule 4) | That the tape's source run is not identified. The label is not attached |
| `TAPE_NOT_AVAILABLE_YET` | No label for that key is returned by a read made at emission | Tape evidence not available at emission. If a label arrives later, a **delayed read** is a new record that states the observation time and the publication time separately |
| `TAPE_ABSENT` | No tape wall or label for that grid point; the tape stale or latched; after 15:30, when the tape writes no label | Why the tape is absent |

A record in any state other than `TAPE_LABEL_ATTACHED` is named **Wall Proximity** in the Readout. Only the first is a **Wall Encounter**.

## 5. Attaching a label: the immutable observation

1. **The label row is the evidence.** Its strike, leg, grid time, label, reason, partial flag and rule version are taken from the label row itself. The tape's cycle, event and wall rows are re-sent and can change; tape events at the newest grid point are provisional and can later vanish. Nothing is taken from those as they read at a later time.
2. **Attachment requires all of:**
   - same symbol;
   - **same expiry.** The label row carries no expiry column. Its expiry is the tape's front expiry for that grid point, held in the key of the tape wall row of the same symbol, trading day and grid point. Exactly one such row must exist and its expiry must equal the record's expiry. The value is read at emission and stored;
   - the label's leg is the wall's leg (CE for the call wall, PE for the put wall);
   - the label's strike equals the Board wall strike of the record;
   - the label's grid time is the record's cycle;
   - the label carries a `written_at`;
   - a read made at emission returns the row. `written_at` is the database clock at insert, and a row is visible only when its transaction commits, so `written_at` alone is never taken as proof of availability.
3. **Stored at emission, and never re-derived:** the label's key (symbol, trading day, grid time, wall, rule version), its nominal `as_of`, its `written_at`, the tape's `live_run_id` and `code_sha`; the expiry read under rule 2; the matched chain run id under rule 4; the chain run's run time and write time. A later change to a tape wall row cannot alter an emitted record.
4. **The tape's source run.** The tape wall row names its source run by `chain_run_ts`, the run time cut to whole seconds. The match rule is: the chain runs of that symbol and expiry whose run time, truncated to the second, equals `chain_run_ts`. Exactly one match: its run id is stored as the tape's source run. None or more than one: `TAPE_RUN_UNMATCHED`. Measured 12 Dec 2026 on eight free index-days: 595 of 595 tape wall points matched exactly one run. That establishes the rule on that sample; it is not assumed beyond it.
5. **No later substitution.** A replay uses the stored label rows and their stored `written_at`. It never recomputes a tape wall or label and attaches the result to an earlier record.
6. **Labels with no `written_at`** (every label written before the column was added on 12 Dec 2026): descriptive evidence only. A replay that uses them says in every record that availability is assumed and states the assumed delay. It is never presented as the original as-seen read.

## 6. States, departure and precedence

**Departure is always a fact:** `DEPARTED_ABOVE` or `DEPARTED_BELOW`, when spot is more than one step from the episode's own wall strike on that side. **`CROSSED`** (departed on the side opposite to the approach) and **`LEFT`** (departed on the side it came from) are added only where an approach direction was established. With approach `NOT_ESTABLISHED` the record carries the departure side and the side at entry, and neither label. All of these are positions of spot, not verdicts about the wall.

**At each cycle of an open episode, the first of these that is true applies.** Everything else true at that cycle is stored as facts in the same record. **An episode is always judged against its own wall strike.**

1. **T is not a valid cycle:** an abstention record. If the cause is `LATE_EXPIRY`, the episode ends with terminal `SUPPRESSED_LATE_EXPIRY`; if the contract stopped or the session ended, `CONTRACT_STOPPED` or `SESSION_ENDED`; if the window returned no wall, `WALL_UNAVAILABLE`.
2. **The Board wall strike changed:** the episode ends with terminal `WALL_MOVED`, storing spot's position against the old strike. Departure from the old episode is not assessed against the new strike. **Then, separately,** entry is judged for the new wall strike under section 3; a new linked episode opens only if spot is within a step of the new strike.
3. **Spot is more than one step from the wall strike:** terminal `DEPARTED_ABOVE` or `DEPARTED_BELOW`, with `CROSSED` or `LEFT` where allowed. Never merely Changed.
4. **Spot is on the other side of the wall strike from the previous cycle and still within a step:** Changed, `PASSED_STRIKE`.
5. **The tape evidence state or the label changed:** Changed, with the old and the new.
6. **Otherwise:** Developing.

Every episode ends with exactly one terminal record. The first record of an episode is Detected.

## 7. Abstention and optional evidence

- When T is not a valid cycle and no episode is open, an abstention record with its reason is written; no entry is judged.
- **Optional evidence**, stated as present, absent or stale: the futures OI change with the price change over the encounter, under its conventional name, marked as a convention and not as the identity of who traded (SENSEX; withheld for NIFTY near-month).
- Any frequency statement about labels at walls names its unit, its days and its denominator.

## 8. The record, the as-of rule and the quality tests

Those of section 5 of the frozen document `claude/meridian_trade_SC3_and_premium_data_contract_v1_FOR_FREEZE_2026-12-12.md` (document id `e44d7316-75a3-4b84-b81b-2a6944479ebb`, frozen by the operator 12 Dec 2026 08:23 IST), read with contract name and version `SC-2 v1`, together with section 5 above.

## 9. Gate before the freeze, and what is left to acceptance testing

- **Gate (recorded in the rulings file, not here):** newly written tape labels are seen to carry `written_at`, on a live day. The column was added on 12 Dec 2026; the first rows are due Mon 14 Dec.
- **Implementation acceptance test, not a freeze gate:** the read-at-emission visibility check of section 5, rule 2. It cannot be exercised until an engine exists.

## 10. Out of scope for version 1

A separate, independently evolving tape-wall situation; any claim that a wall held or broke, or about what follows a label; tape labels after 15:30; generated commentary; any indicator, dashboard, recommender, strategy or trade automation; any study on reserved days.
