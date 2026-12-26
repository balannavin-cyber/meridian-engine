<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_SC1_structure_migration_v1_FOR_FREEZE_2026-12-12.md -->
# MERIDIAN TRADE: SC-1 Structure Migration v1

Written Sat 2026-12-12 12:51 IST (read from the clock) by the engine lane. Tags: S0, T1.

**Status: CONSOLIDATED TEXT FOR FREEZE. Not frozen.** It becomes frozen only by the operator's word, recorded in the engine's rulings file with this document's id, after the two gates in section 8 are shown. It is self-contained: it replaces, for SC-1, the candidate of 08:25 IST and the amended clauses of 12:44 IST, and takes in the consultant's three reviews of 12 Dec. After a freeze it changes only by a separate, dated amendment on the operator's word.

**A freeze of this file approves the design only.** No build, deployment, strategy test, backtest or trade.

## 1. What it reports

That the gross-pin strike, or a Board wall strike, is a different strike from the one at the last valid cycle, with the measured facts and a computed cause. It reports the change. It does not say the change is meaningful, and it does not say who traded.

## 2. Entities and versioned inputs

| Entity | Definition | Source | Version label |
|---|---|---|---|
| `GROSS_PIN` | Strikes within 5 % of spot (spot above 0) are ranked on gamma × (call OI + put OI) × spot² / 1e7. Gamma per strike is the mean of the vendor's call and put gamma when both are above 0, the one that is above 0 otherwise, none when neither is. Only strikes with a positive product are ranked. Ties: nearer to spot, then the lower strike. Share = a strike's product over the sum for the ranked strikes of the same run and expiry | Reconstructed from `gex_strike_snapshots` for a named run id. Never read from the latest-run view for a past run | `v_gex_strike_rank_gross` revision 3. It uses no net gamma, so it has no V1 or V2 variant |
| `CALL_WALL`, `PUT_WALL` (the Board wall) | The largest call OI and the largest put OI strike inside the window: the sigma band on an ordinary day, the expiry-day window of ADR-034 when its switch is on | `v_gex_strike_walls`, kept per cycle in `gex_cycle_history` with the window kind and its status | The window kind and status stored in every record |

**Not used:** the "pin leader" stored in `gex_cycle_history`. It is the leader of the netted ranking on the V1 net, a different quantity.

## 3. Cycles and comparison

1. **Valid cycle:** a cycle of the same session whose run is present, with the session gate open, spot above 0, and an expiry status that is not `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`.
2. **Comparison cycle:** the last valid cycle before T in the same session.
3. **Consecutive** (the comparison cycle is the 5-minute grid point before T): compare normally.
4. **After a gap** (one or more grid points between them have no valid cycle): compare with the comparison cycle and store the gap: the number of grid points, the first and the last, and for each why it was not valid. A different strike is recorded as **`CHANGE_OBSERVED_AFTER_GAP`**. The Readout says the strike was X at the comparison cycle and Y at T. It never says, or implies, at which point in the gap the change happened. The cause is `CAUSE_UNDETERMINED` unless the stored facts of the two cycles alone establish it.
5. **No comparison cycle** (the first valid cycle of the session): a **`BASELINE`** record of the entity's strike and facts. No migration is declared.
6. **Abstention** applies to the current cycle only: when T is not a valid cycle, an abstention record with its reason is written. A missing earlier cycle is handled by rule 4.

## 4. Facts stored at emission

- the entity; the previous and the current strike; spot at both cycles;
- pin: the runner-up strike; the leader's and the runner-up's shares, unrounded, and the lead in percentage points, at both cycles; for both strikes at both cycles, call OI, put OI, each leg's vendor gamma and which legs were usable; the count of in-band strikes that hold OI and have no vendor gamma, at both cycles;
- wall: the OI at the old and the new strike at both cycles; the window bounds, kind and status at both cycles;
- the expiry run status of both runs; both run ids, their run times and their write times; any gap (rule 3.4).

**There is no near-tie label.** The lead in points is reported as a fact. A label such as `NEAR_TIE` is introduced only after a ranking-stability rule is derived from the source data and frozen before any outcome is inspected.

## 5. Cause, per entity, computed from the stored facts and never guessed

| Cause | When |
|---|---|
| `RANKING_CHANGED` | The old and the new strike were both eligible at both cycles and their order in the ranked quantity reversed |
| `ELIGIBILITY_BAND_MOVED` | A strike entered or left the 5 % band (pin) or the window (wall) because spot or the window moved |
| `GAMMA_ELIGIBILITY_CHANGED` | Pin only: a strike gained or lost a usable vendor gamma between the cycles. A data condition |
| `MULTIPLE` | More than one of the above; each is listed |
| `CAUSE_UNDETERMINED` | The kept inputs cannot establish the cause |

- The Readout says "structure migration" only for `RANKING_CHANGED`. For the others it says what changed and names the cause.
- **`RANKING_CHANGED` means only that the order reversed.** A change in OI, in vendor gamma or in spot can each produce it; the stored inputs show which moved. **Neither the record nor the Readout attributes it to traders changing positions.**

## 6. Episodes

1. Each entity has a sequence of **episodes** in a session. An episode has its own identity and is linked to its entity and to the episode before it.
2. **The baseline episode** opens with the `BASELINE` record.
3. **Within an episode:** Detected at its opening cycle (for a migration episode, the migration cycle); Developing at each later valid cycle in which the entity's strike is unchanged. The count of cycles held is a stored fact; no count is a threshold.
4. **Every episode, the baseline episode included, ends with exactly one terminal record:**

   | Terminal | When |
   |---|---|
   | `SUPERSEDED` | The entity's strike changes to any strike other than the one it held before this episode. **This includes the first migration of the session, which terminates the baseline episode** |
   | `REVERTED` | The entity's strike returns to the strike it held immediately before this episode |
   | `SUPPRESSED_LATE_EXPIRY` | The run's expiry status becomes `LATE_EXPIRY`. Written at that cycle for every open episode |
   | `CONTRACT_STOPPED` | Expiry status `POST_STOP` is reached with an episode still open |
   | `SESSION_ENDED` | The session's last valid cycle has passed |
   | `ENTITY_UNAVAILABLE` | Walls only: the window returns no wall (`UNAVAILABLE`), reported as itself |

5. **When an episode ends by a strike change, two records are appended at that cycle:** the old episode's terminal record, then the new episode's Detected record. Each carries an explicit link to the other.

## 7. Optional evidence, the record, and what binds it

- **Optional evidence**, each stated as present, absent or stale: the tape evidence state of SC-2 at the affected wall; the change in total futures OI over the same cycles (SENSEX; withheld for NIFTY near-month, whose live figure differs from the official one).
- **The record, the as-of rule and the eight quality tests** are those of section 5 of the frozen document `claude/meridian_trade_SC3_and_premium_data_contract_v1_FOR_FREEZE_2026-12-12.md` (document id `e44d7316-75a3-4b84-b81b-2a6944479ebb`, frozen by the operator 12 Dec 2026 08:23 IST), read with contract name and version `SC-1 v1`. In addition: a record stores the reconstruction's rule label and the run id it was computed from.

## 8. Gates before the freeze (results are recorded in the rulings file, not here)

1. Full-session parity of the pin reconstruction against `v_gex_pin_gross`, flags only, the same run on both sides, one unreserved session per index: SENSEX Mon 14 Dec, NIFTY Wed 16 Dec 2026. A missing rebuild row is not comparable, never a mismatch. An unequal run is a stop.
2. The gross-pin rule card is seen judged by the checker in a live session.

## 9. Out of scope for version 1

Any use of net gamma; a near-tie or leader-unresolved label; any claim about positioning or about what follows a migration; generated commentary; any indicator, dashboard, recommender, strategy or trade automation; any study on reserved days.
