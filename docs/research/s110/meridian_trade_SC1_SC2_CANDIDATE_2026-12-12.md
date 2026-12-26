<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_SC1_SC2_CANDIDATE_2026-12-12.md -->
# MERIDIAN TRADE: SC-1 Structure Migration v1 and SC-2 Wall Encounter v1 (CANDIDATE)

Written Sat 2026-12-12 08:25 IST (read from the clock) by the engine lane. Tags: S0, T1.

**Status: candidate text for the consultant's review. Not frozen and not ready to freeze:** section 6 lists what must be shown first. Nothing here is built. It is self-contained: it restates what it needs from design v0.2 and v0.3 (11 Dec) and takes in the consultant's decisions of 12 Dec and the measurements in `meridian_trade_s0_reads_result_2026-12-12.md`. The record, the as-of rule and the quality tests are those frozen in section 5 of `meridian_trade_SC3_and_premium_data_contract_v1_FOR_FREEZE_2026-12-12.md` (document id `e44d7316-75a3-4b84-b81b-2a6944479ebb`, frozen 12 Dec 08:23 IST); section 5 here adds only what these two contracts need beyond it.

## 1. Entities and their definitions (versioned inputs)

| Entity | Definition | Source | Version label |
|---|---|---|---|
| `GROSS_PIN` | Strikes within 5 % of spot (spot above 0), ranked on gamma × (call OI + put OI) × spot² / 1e7. Gamma per strike is the mean of the vendor's call and put gamma when both are above 0, the one that is above 0 otherwise, none when neither is. Only strikes with a positive product are ranked. Ties: nearer to spot, then the lower strike. Share = a strike's product over the sum of the ranked strikes of the same run and expiry | Reconstructed from `gex_strike_snapshots` for a named run. The live view `v_gex_pin_gross` gives the same for the latest run only | `v_gex_strike_rank_gross` revision 3. It uses no net gamma, so it has no V1 or V2 variant |
| `CALL_WALL`, `PUT_WALL` (the **Board wall**) | The largest call OI and put OI strikes inside the window: the sigma band on an ordinary day, the expiry-day window of ADR-034 when its switch is on | `v_gex_strike_walls`, kept per cycle in `gex_cycle_history` with the window kind and its status | The window kind and status are stored in every record |
| Tape wall (evidence, not an entity) | The largest call OI and put OI strikes over every strike of the front expiry, no band | `tape_live_wall` | The tape's rule version on the label |

**Not used:** the "pin leader" stored in `gex_cycle_history`. It is the leader of the netted ranking on the V1 net and is a different quantity.

The Board wall and the tape wall were different strikes on 8 to 23 % of grid points on the eight free days measured, and on 5.8 % of the points where spot was near the Board wall.

## 2. SC-1: Structure Migration v1

**What it reports:** that the gross-pin strike, or a Board wall strike, is a different strike from the previous cycle, with the measured facts and a computed cause. It does not say the change is meaningful.

**Three entities, three situations.** `GROSS_PIN`, `CALL_WALL` and `PUT_WALL` each have their own situation identity and history. A change in one does not close or alter another. Records are linked when two entities change on the same cycle, or when one entity's new strike equals another's.

**Trigger.** At cycle T, with the session gate open at T and at the comparison cycle, the entity's strike differs from its strike at the comparison cycle. The comparison cycle is the previous cycle on the 5-minute grid; if that run is absent, the last present run, with the gap in cycles stored.

**Facts stored at emission:**
- the entity; the previous and the current strike; spot at both cycles;
- pin: the runner-up strike; the leader's and the runner-up's shares, unrounded, and the lead in percentage points, at both cycles; which legs supplied the leader's gamma (both, call only, put only); the count of in-band strikes that hold OI and have no vendor gamma, at both cycles;
- wall: the OI at the old and the new strike at both cycles; the window bounds, kind and status at both cycles;
- the expiry run status (ADR-034) of both runs; the run ids, their observation times and write times.

**Cause, per entity, computed from the stored facts and never guessed:**

| Cause | When |
|---|---|
| `RANKING_CHANGED` | The old and the new strike were both eligible at both cycles and their order reversed. The only cause that describes a change in the ranked quantity itself |
| `ELIGIBILITY_BAND_MOVED` | A strike entered or left the 5 % band (pin) or the window (wall) because spot or the window moved |
| `GAMMA_ELIGIBILITY_CHANGED` | Pin only: a strike gained or lost a usable vendor gamma between the cycles. A data condition; never described as traders changing positions |
| `MULTIPLE` | More than one of the above; each is listed |
| `CAUSE_UNDETERMINED` | The kept inputs cannot establish the cause, or the gap to the comparison cycle exceeds one cycle |

The Readout says "structure migration" only for `RANKING_CHANGED`. For the others it says what changed and names the cause. **There is no near-tie label** (framework principle 7): the lead in points is reported as a fact.

**States.** Detected: the change cycle. Developing: each later cycle in which the new strike is still the entity's strike; the count of cycles held is stored as a fact and no count is a threshold. Changed: the strike changes again; a return to the previous strike is recorded as `REVERTED`. Resolved: the session ends, or the contract stops on expiry day.

**Abstains** (an abstention record with its reason, not a read) when: the session gate is not open; the run's expiry status is `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`; a run of either cycle is missing; spot is 0 or missing; a required feed's status is not OK; the window returned no walls (`UNAVAILABLE` is reported as itself, for the wall entities only).

**Optional evidence**, each stated as present, absent or stale: the tape evidence state of section 3 at the affected wall; the change in total futures OI over the same cycles (SENSEX; withheld for NIFTY near-month, whose live figure differs from the official one).

## 3. SC-2: Wall Encounter v1

**What it reports:** that spot has come within one strike step of a Board wall, what evidence exists there, and where spot went next, as facts. It makes no claim that a wall holds or breaks. **It is not a complete chain-and-tape synthesis:** on the measured days a usable, matching tape label existed at 59.3 % of near-wall grid points (112 of 189), and its availability at the time is not yet proven.

**The reference is the Board wall.** One strike step is 50 points for NIFTY and 100 for SENSEX, from the strike grid, not from outcomes.

**Entry kinds.** `SPOT_APPROACHED`: spot came within a step by its own move. `WALL_MOVED_TO_SPOT`: the wall strike changed and spot would not have been within a step of the old one; linked to the SC-1 record of that wall. `FIRST_CYCLE_OF_SESSION`: already within a step at the first open cycle. `CROSSED_BETWEEN_SAMPLES`: spot was more than a step on one side at one cycle and more than a step on the other side at the next; no encounter is invented and no tape evidence is attached.

**Tape evidence state, one per record:**

| State | When | The read may say |
|---|---|---|
| `TAPE_LABEL_ATTACHED` | The tape wall of that leg is the same strike as the Board wall; a label exists for the same symbol, expiry, leg, strike and grid point; the label is not `NO_READ`; **and its `written_at` is at or before the record's emission time** | The measured condition of the label, in the words of the tape's frozen rule for that rule version: QUIET, "no concentrated flow and no thinning were observed, and both were measurable"; THINNING, "resting quantity thinned; no concentrated flow"; ABSORBED, "flow concentrated at this strike and the resting quantity did not fall over the window"; HIT, "flow concentrated and the resting quantity fell" |
| `TAPE_NO_READ` | As above, but the label is `NO_READ` | The tape could not be read, with the label's reason. Nothing about flow or depth |
| `WALL_DEFINITION_MISMATCH` | The tape wall of that leg is a different strike | Both strikes are stated. **Never QUIET.** No flow or depth statement is made about the Board wall from a label computed at another strike |
| `TAPE_NOT_AVAILABLE_YET` | A matching label exists or may exist, but no `written_at` at or before emission | Tape evidence not available at emission. If the label arrives later, a **delayed read** may be emitted as a new record that states the observation time and the publication time separately; the first record is untouched |
| `TAPE_ABSENT` | No tape wall or label row; tape stale or latched; after 15:30, when the tape writes no label | Why the tape is absent |

A read with any state other than `TAPE_LABEL_ATTACHED` is named **Wall Proximity** in the Readout; only the first is a **Wall Encounter**.

**Historical labels with no `written_at`** (every label before the column exists): used as descriptive evidence only, in a replay that says in every record that availability is assumed, with the assumed delay stated. Such a replay is never presented as the original as-seen read.

**Tape events are provisional; labels are not.** The tape re-renders its event rows each cycle, and an event at the newest grid point can later vanish (tape lane's code read, 12 Dec). SC-2 therefore reads the **label** only: labels are insert-only and the first label wins.

**States.** Detected: the first cycle within a step. Developing: each later cycle still within it. Changed: the tape evidence state or label changed; or the Board wall moved (linked to SC-1); or spot went beyond the wall strike. Resolved: `CROSSED` (spot more than a step beyond the wall), `LEFT` (more than a step back), or the session or contract ended. `CROSSED` and `LEFT` are positions of spot; they are not verdicts about the wall.

**Abstains** when the chain run is missing, spot is 0 or missing, the session gate is not open, the expiry status is `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`, or the window returned no walls.

**Optional evidence:** the futures OI change with the price change over the encounter, under its conventional name, marked as a convention and not as the identity of who traded.

**Counts are grid points, not encounters.** Any frequency statement about labels at walls names its unit, its days and its denominator.

## 4. What the measurements support, and what they do not

- 189 near-Board-wall grid points on four free days per index: QUIET 92, THINNING 20 (all SENSEX), HIT 0, ABSORBED 0, `NO_READ` 66, mismatch 11. Descriptive only. Nothing is known about how often HIT or ABSORBED occurs at an encounter, or what follows any label.
- The grid-based match of tape rows to chain cycles is a diagnostic. `tape_live_wall.chain_run_ts` never equalled `gex_cycle_history.chain_ts` (0 of 1,190). **Until the tape lane says which clock `chain_run_ts` is, "same chain run" is not claimed between a label and a record; the record stores both run identifiers and both times.**
- First parity check of the pin reconstruction: equal on the latest SENSEX run of 11 Dec. One run is not the gate.

## 5. Additions to the frozen record and as-of rule, for these two contracts

1. A record stores, for a tape label it uses: the label's key, its nominal grid time (`as_of`), its `written_at`, the tape rule version, and the tape wall strike.
2. **Availability is treated conservatively.** `written_at` is the database clock at insert; a row is not visible to a reader until its transaction commits. A label counts as available only if a read made at emission time returns it. The engine does not infer availability from `written_at` alone, and never from `as_of`.
3. A record stores the reconstruction's rule label and the run id it was computed from; the pin is never read from the latest-run view for a past run.

## 6. Before a freeze

| # | Requirement | State |
|---|---|---|
| 1 | Full-session parity of the pin reconstruction against the live view, one unreserved session per index, flags only, same run on both sides; a missing rebuild row is `NOT_COMPARABLE`, never a mismatch | Log and job applied 12 Dec. SENSEX Mon 14 Dec, NIFTY Wed 16 Dec. An unequal run is a stop |
| 2 | A true write time on new tape labels | Draft DDL with the tape lane; four questions due Sun 13 Dec 18:00 |
| 3 | The tape lane's answer on `chain_run_ts` | Asked 12 Dec |
| 4 | Rule card for the gross pin | Applied 12 Dec 08:25 IST (two cards, two lineage rows). First judged cycle Mon 14 Dec |
| 5 | The consultant's review of this text; the operator's word | — |

SC-1 can freeze on items 1, 4 and 5. SC-2 also needs items 2 and 3. Neither freeze approves a build.
