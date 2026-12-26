<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_inc2_design_v0.3_AMENDMENT_2026-12-11.md -->
# MERIDIAN TRADE increment 2: design v0.3, a focused amendment to v0.2

**Written** Fri 2026-12-11 by the engine lane. **Status: DRAFT for the operator and the consultant. Nothing is built
and nothing here is in force until the operator says so.**

**How to read it:** v0.2 (`meridian_trade_inc2_design_DRAFT_v0.2_2026-12-11.md`) stands except where this file
replaces it. Each amendment names the v0.2 section it changes. Sources: the consultant's ruling on the engine's note
and the consultant's review of v0.2, both of 11 Dec. Sections 1–7 are the amendments. Section 8 is the measurement
plan. Section 9 lists what still cannot be shown from existing data. Section 10 is the proposed freeze order.

## 1. Section 9 of v0.2: the six questions, as the consultant decided them

| Question | Decision at design level | Effect on the text |
|---|---|---|
| Q1 gross pin | Option (a): reconstruct from the kept per-strike snapshots; prove parity with the live view first | Amendment 2 |
| Q2 encounter distance | One strike step, from the strike grid; record crossings missed between samples | Amendment 3 |
| Q3 premium anchors | **Operator-named instruments only in v1.** The automatic anchors at the walls and the pin are deferred | Amendment 4 |
| Q4 Readout text | Fixed, versioned templates; no generated commentary in v1 | None |
| Q5 quality rubric | Approved with four additions | Amendment 6 |
| Q6 tape claims | Observation only | Amendment 3 |

These become rulings only on the operator's word.

## 2. SC-1 Structure Migration (replaces the trigger, cause and state parts of v0.2 section 3)

**2.1 Three entities, three situations.** `GROSS_PIN`, `CALL_WALL` and `PUT_WALL` each have their own situation
identity and their own Detected → Developing → Changed → Resolved history. A change in one does not close or alter
another. Records are linked when two entities change on the same cycle, or when one entity's new strike equals
another's.

**2.2 The gross pin is reconstructed, exactly.** From `gex_strike_snapshots`, for the current and the previous run,
by the expression of `v_gex_strike_rank_gross` revision 3:
- strikes with `abs(strike / spot − 1) ≤ 0.05` and spot above 0;
- gamma per strike: the mean of the call and put vendor gamma when both are above 0; the one that is above 0
  otherwise; none when neither is;
- rank on gamma × (call OI + put OI) × spot² / 1e7;
- the share denominator and the tie-break are taken from the view's definition, not restated here. **The engine has
  read the view's first 110 lines; the ranking and tie-break lines are still to be read and copied word for word.**

**2.3 Parity before history (acceptance gate).** On live runs, the reconstruction's leader strike, runner-up strike
and both shares are compared with `v_gex_pin_gross` for the same run. The comparison returns counts of equal and
unequal runs, never the values. Historical situations are not produced until parity holds on every compared run of
at least one full session per index. An unequal run is a stop, not a tolerance.

**2.4 Cause, per entity, computed from stored facts.**

| Cause | When |
|---|---|
| `RANKING_CHANGED` | Old and new strike were both eligible at both cycles, and their order reversed. This is the only cause that describes a change in the ranked quantity itself |
| `ELIGIBILITY_BAND_MOVED` | A strike entered or left the 5 % band (pin) or the wall window (walls) because spot or the window width moved |
| `GAMMA_ELIGIBILITY_CHANGED` | Pin only: a strike gained or lost a usable vendor gamma between the cycles. A data condition. It is never described as traders changing positions |
| `MULTIPLE` | More than one of the above; each is listed |
| `CAUSE_UNDETERMINED` | The kept inputs cannot establish the cause |

The Readout calls a record "structure migration" only for `RANKING_CHANGED`. For the others it says what changed and
names the cause.

**2.5 Missing cycles.** "Previous cycle" means the previous cycle on the 5-minute grid. If that run is absent, the
comparison is made against the last present run, the gap in cycles is stored, and the cause is at best
`CAUSE_UNDETERMINED` when the gap exceeds one cycle.

## 3. SC-2 Wall Encounter (amends v0.2 sections 2 and 4)

**3.1 Two reads, named differently.**
- **Wall Encounter:** spot within one strike step of a wall **and** a valid tape label for that wall and cycle.
- **Wall Proximity (degraded):** the same position with no valid tape label (tape stale, missing, latched, `NO_READ`,
  after 15:30, or the wall outside the recorder's strikes). It says only where spot is against the wall and why the
  tape is unavailable.

v0.2's "ready as a chain-only read" is withdrawn. The chain-only read is the degraded one and is labelled so.

**3.2 Three cases added.**
- **Crossed between samples:** spot is more than one step on one side of the wall at one cycle and more than one
  step on the other side at the next. Recorded as `CROSSED_BETWEEN_SAMPLES`. No encounter is invented and no tape
  label is assigned to it.
- **The wall moved to spot:** the wall strike changed between the cycles and spot did not come within a step by its
  own move. Recorded with entry kind `WALL_MOVED_TO_SPOT` and linked to the SC-1 record of that wall. The other
  entry kind is `SPOT_APPROACHED`.
- **What was known at the time:** a tape label is used only if its wall strike, option type, cycle and source run
  agree with the chain run of the record, and it was available before the record was emitted (amendment 5).

**3.3 Wording.** The Readout describes the measured conditions of the label: for ABSORBED, "flow concentrated at this
strike and the resting quantity did not fall over the window"; for HIT, "flow concentrated and the resting quantity
fell". It does not say the wall held or broke. The exact condition text is taken from the tape's frozen rule for the
rule version on the label.

**3.4 Resolution.** `CROSSED` and `LEFT` are positions of spot relative to the wall strike, as in v0.2. They are
facts about spot, not verdicts about the wall.

## 4. SC-3 Premium Evolution and the premium data contract (amends v0.2 sections 5 and 6)

**4.1 Anchors: operator-named only.** The automatic anchors are removed from v1.

**4.2 Two anchors, kept apart.**
- **Selection anchor:** when the instrument was named, with symbol, expiry, strike, type, side and lots fixed.
- **Price anchor:** the first usable quote observed at or after selection. If it comes later than selection, both
  times are stored and the Readout says the price anchor is later. A later price is never presented as the price at
  selection.

**4.3 No hindsight in the states.** v0.2's "Resolved when it has had no usable quote for the rest of the session" is
withdrawn. New rule:
- a cycle with no usable quote for any leg puts the situation in `SUSPENDED_NO_QUOTE`; it returns to its earlier
  state at the next cycle with a usable quote for every leg;
- **Resolved** only at the contract's stop, the session's end, or the operator withdrawing the instrument.

**4.4 The movement test under changing quotes.** A change counts when the move in mid since the last emitted record
is larger than the **wider** of the instrument's spread at that record and its spread now. A crossed quote (ask below
bid) or a missing side is "no usable quote" for that cycle. For a spread, the legs' spreads are summed.

**4.5 Two separate properties replace the single grade list.**

| Property | Values |
|---|---|
| Price evidence | `INDICATIVE_QUOTE` (5-minute chain snapshot); `DEPTH_SUPPORTED` (tape depth covers the lots at the quoted levels); `TRADED_PRINT_ONLY` (history with trades and no quotes; never used for entry or close cost) |
| Execution status | `HYPOTHETICAL` (not executed); `RECORDED_FILL` (an actual fill; none exist until a ledger does) |

A fill is a different kind of evidence, not a better quote.

**4.6 Multi-leg records keep, per leg:** contract lot size for that date, quantity, side, the bid and ask used, the
quote's run id and time, depth at the used level where known, costs from the versioned table, and any assumed
shortfall. The record states that usable quotes on all legs of one snapshot do not show that the legs could have
been filled together at those prices.

**4.7 Cohort D is split.**

| Cohort | Meaning | State |
|---|---|---|
| D-Live | Depth in the automatically loaded live tape tables, from 2026-11-30 | Known |
| D-Archive | Raw tick and depth recordings before that (the tape brief dates recording from 2 Nov) | **Not verified.** The tape lane is asked for a per-day manifest: files present, completeness, strikes covered |

If D-Archive holds usable days before 1 Dec, they are unreserved, and the statement in v0.2 that few unreserved
depth days exist before February 2027 would be wrong. No test is planned on it until the manifest exists.

## 5. The record (amends v0.2 section 7): the as-of rule

**Every emitted record contains only evidence that was available when it was emitted, and a replay keeps the same
boundary.**

- Each input carries two times where they differ: when it was observed, and when it became available to the engine
  (the row's write time).
- The record stores the source run ids, the rule versions and the actual input figures used.
- A recomputed input never replaces what was seen. If a later recalculation of a past day differs, it is written as
  a separately identified **revised replay**, linked to the original; the original is untouched.
- **To verify before the freeze:** which of the source tables carry a usable write time (chain, per-strike gamma,
  tape label, futures OI). Where a table has none, the engine says so and proposes either adding one or treating the
  observation time plus a stated delay as the availability time.

## 6. The quality rubric (amends v0.2 Q5)

The four tests of v0.2, plus:
- **Temporal causality:** no record uses an input whose availability time is after the record's emission time.
- **Source consistency:** every input of one record comes from the same chain run, or the difference is stored.
- **Idempotence:** running the engine twice over the same inputs writes no second record and changes none.
- **Honest missing data:** a missing cycle, a missing leg or an unusable quote appears as itself in the record; it
  is never filled, carried forward or dropped.

## 7. The readiness matrix (replaces the verdict line of v0.2 section 1 and the table of section 2)

v0.2's sentence "no feed fails on its data" is withdrawn. Two verdicts per feed:

| Feed | Operational condition | Permitted use in increment 2 |
|---|---|---|
| Chain | Operating; SENSEX rule cards wrongly report "degraded" | SC-1: conditional on the rule-card fix. SC-3: not until quote coverage is measured |
| Gross pin | Latest-run view operating; historical reconstruction not yet verified | SC-1: conditional on parity (2.3) |
| Per-cycle history | Operating; its pin leader is the netted one | Not used for the pin. Walls and window kind may be read from it |
| Tape | Operating to 15:30; 8 live days; SENSEX strike coverage limit; availability time not yet verified | SC-2: observation only, when a valid label exists |
| Futures OI | Official daily record operating; NIFTY near-month live direction withheld | Qualified context only |
| Breadth | **Stale since 4 Dec** | Unavailable. Not used by the three contracts |

| Contract | Verdict |
|---|---|
| SC-1 | Conditional: parity check, rule-card fix, as-of read |
| SC-2 | Conditional as a full encounter read; available as the degraded proximity read |
| SC-3 | Not ready: awaits coverage passes 1 and 2 |

## 8. Measurement plan (all on unreserved data; counts, shares and statuses only)

| # | Measurement | Purpose | State |
|---|---|---|---|
| M1 | Leg-level usable-quote coverage by distance, hour and days to expiry (v0.2 appendix A) | First pass for SC-3 | Query written; **to be corrected first**, see below |
| M2 | Structure-level coverage: for spreads and flies chosen **by a rule fixed here before any result is seen**, the share of 5-minute marks with every leg usable, and the longest run of marks without | Second pass for SC-3 | Query to be written |
| M3 | Missing chain cycles counted apart from present-but-unusable quotes | Keeps two failure kinds apart | Part of M2 |
| M4 | Coverage by time left to the contract's stop, with the stop taken from the dated session rule | SC-3 near the stop | Part of M2 |
| M5 | Wall encounters by entry kind, label and reason, and the count of `CROSSED_BETWEEN_SAMPLES` | SC-2 | Query to be written |
| M6 | Parity of the reconstruction with the live view | SC-1 gate | To be written |
| M7 | The 4 weekdays absent from the per-cycle history, against the holiday calendar | S0 | Owed |
| M8 | D-Archive manifest | Cohort D | Asked of the tape lane |

**Correction to M1.** The v0.2 query stops at 15:30. In the historical period the session ran later, so the last
part of each day is left out. The query will take each day's session end from the dated rule and report the last
interval as its own bucket. The engine reads the dated session rule from the records before writing the bound; it
does not state the earlier closing time from memory.

**The rule for M2's structures (proposed, fixed before any result):** at the first open cycle of each day, for the
front expiry and the next one, on each index: (i) a call credit spread and a put credit spread, short leg at the
strike nearest spot ± 1 % rounded to the grid, long leg 2 steps further out; (ii) an iron fly centred on the strike
nearest spot, wings 4 steps out. Fixed for the day; never re-centred. These are measurement fixtures, not strategies.

## 9. What cannot yet be shown from existing data

1. That the reconstruction equals the live gross-pin view (M6 not run).
2. That any source table has a write time good enough for the as-of rule (section 5).
3. That the tape label was available before a same-cycle record would be emitted (depends on 2).
4. That a multi-leg structure has a complete usable price path (M2 not run).
5. Depth-supported prices on any unreserved day (depends on M8).
6. How often the gross pin and the stored netted leader differ (not measured; a keep-alive question for the Board).

## 10. Proposed freeze order

The measurement list has grown. So that it stays "a finite evidence gate, not a waiting period":

1. **SC-1 and SC-2 freeze together** once M5, M6 and the as-of read are in. They do not wait for the premium
   measurements.
2. **SC-3 and the premium data contract freeze separately** once M1 and M2 are in.
3. Nothing in this amendment adds a capability beyond v0.2. Step 12, a futures tile, subscriber releases and trade
   automation stay out. The gross-versus-netted question on the Board stays a separate keep-alive item and is not
   folded into the Situation Engine.
