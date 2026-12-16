<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_CARRY1_hold_or_close_v1.1_FOR_FREEZE_2026-12-16.md -->
# MERIDIAN TRADE: CARRY-1, is the premium left worth the risk of holding? v1.1 (for freeze)

**Written:** Wed 16 Dec 2026, 15:06 IST (engine lane, S110). **Replaces:** v1 of 13:28 IST the same day (kept; superseded).
**Takes in:** the consultant's independent review of v1 (16 Dec): approved subject to five corrections (A to E) and three accounting points. No threshold changed.
**Status:** not frozen. Nothing runs until the operator freezes it.
**Authorises:** a read-only replay on stored history. No trading, no capital, no Board or production change.
**Mode:** evaluation of one idea found in discovery (EXPLORE-1, clue A), on weeks already used. Every result is **exploratory**; section 10 says what a later confirmation needs.

## 0. What changed from v1

| # | Change | Where |
|---|---|---|
| A | PUT, CALL and pooled results are each reported and each given its own result word. Positions are separate one-lot research positions, not a two-sided portfolio held together; overlapping entries are identified | sections 4, 8 |
| B | The step from 14:15 to 14:15 is split into three parts: to the session's closing observation, the overnight gap to the first executable quote, and the next session to 14:15 | section 5 |
| C | RQ uses the same eight 15-minute changes in both histories and a volatility solved the same way; an outcomes-blind comparability check is run and reported before stage 1 | section 7 |
| D | The result of holding is examined against what the option market is charging: the closing liability, the stress loss beyond it, and the premium left against the contractual maximum. Stress loss is defined; a zero or negative one makes the ratio undefined | section 6, 8.2 |
| E | Too few weeks gives the word INADEQUATE and no longer stops the outcomes being read. Effect sizes and the distribution are the main outputs | sections 8, 9 |
| F | Gross quote liability and execution costs are kept apart in the ledger; the full campaign is reconciled including entry to first decision and the final exit; the mechanical comparator is labelled checkpoint-only; losses are also shown in rupees and risk-normalised | sections 5, 8 |

## 1. The question, in the consultant's order of priority

At a fixed decision point, with a spread open, close now or hold to the next checkpoint?

1. Does recent realised movement against implied movement distinguish the damaging holding periods that follow?
2. Does it add information beyond what the option market is already charging: the current volatility and the premium left against the risk? **This is the essential question.** If the reading predicts movement that the premium already pays for, it has no trading value.
3. Does closing on it improve the whole campaign, counting the profitable holding it gives up?
4. Is the last hour of expiry day worth its remaining premium, allowing for its tail?

**The decision turns on the position now, not on what it first collected.**

## 2. What EXPLORE-1's measure was, and its limits

- The realised sum includes every 15-minute change from the observation to 15:15 on expiry day, the 15:15 to 09:30 change among them.
- Implied variance was taken over the same calendar minutes at a constant rate. Two limits follow and are not waved away: the path stops at 15:15 while the option's horizon runs on to expiry; and a constant rate ignores the intraday pattern that EXPLORE-1 itself showed (busier open and close).
- A ratio below 1 says realised variance was under that benchmark. It does not say a seller earned.
- This is manageable here because CARRY-1's outcome is the change in an option position's executable closing liability, not the ratio. RQ is a candidate predictor; it has to be computed consistently, not be a pricing model.

## 3. Data, window and reuse

- **Quotes:** `option_chain_snapshots`, front expiry, 5-minute cycles, executable bid and ask. Window: sessions from 24 Aug 2026 to the day before each index's first Q1-R reserved day (NIFTY to 26 Nov 2026, SENSEX to 30 Nov 2026). No reserved index-day is read.
- **Spot:** `market_spot_snapshots`.
- **Both indices.** The readings need spot and at-the-money quotes only, not open interest, so the SENSEX open-interest contamination ranges do not exclude sessions; they are flagged in the output.
- **Reused, unchanged:** the week loader and cost rates of the CO-1 replay, Black-76 pricing, forward, implied volatility, own delta and expected move (`ladder.py`), spread construction and the usable-quote rule (`campaign.py`, `premium.py`), slippage 0.05 as in CO-1.
- **New code, small:** the decision-step ledger; gamma, vega and theta by re-pricing with the existing functions; the stress re-pricing. No new architecture and no new strategy family.

## 4. Positions (the same for every comparison)

For each index and each weekly expiry in the window, entered at 10:00 with 4, 3, 2 and 1 sessions remaining after the entry session (the frozen E1 entries):
- a **put credit spread**: short strike nearest 0.30 own delta, long strike 1 % of spot lower;
- a **call credit spread**: short strike nearest 0.30 own delta, long strike 1 % of spot higher.

One lot each. **These are separate research positions.** Up to eight are alive in one week; they are not a simultaneously held portfolio, and no result is presented as one. Every table says how many positions and steps overlap in time within a week.

**Baseline HOLD:** every position is held from entry to the planned exit with no harvest and no stop, so every position is alive at every decision point.

## 5. Decision points, the ledger and the incremental result

| Decision | When | Step ends |
|---|---|---|
| **CARRY (primary)** | 14:15 on each session before expiry day, from the entry session on | 14:15 the next session |
| EXPIRY-MORNING | 10:00 on expiry day | 14:15 the same day |
| LAST-HOUR | 14:15 on expiry day | 15:15 the same day |

**The ledger keeps two things apart at every mark.**
- **Gross liability** `L(t)`: the short leg's ask minus the long leg's bid, at the first chain cycle at or after the stated time (within 10 minutes). Quotes only.
- **Execution cost** `K(t)`: slippage and charges for closing at that mark, from the existing rates.

**Incremental result of holding a step.** Gross: `dL = L(t) - L(t_next)`. All-in, for the choice "close now or close at the next checkpoint": `dP = [L(t) + K(t)] - [L(t_next) + K(t_next)]`. Positive: holding earned.

**The CARRY step in three parts (amendment B).** Each on the same gross liability:
1. **Rest of session:** 14:15 to the session's closing observation (the last cycle with usable quotes at or after 15:15).
2. **Overnight gap:** that closing observation to the first cycle with usable quotes at or after 09:20 the next session. The quoted spread at that open is recorded, since opening quotes are wide.
3. **Next session:** that opening observation to 14:15.

The three sum to `dL`. The 14:15-to-14:15 step is a carry decision; only part 2 is overnight risk.

**Reconciling the whole campaign.** The CARRY steps chain end to end, but they are not the whole campaign. The ledger also holds the segment from entry (10:00) to the first decision, and the final segment to the exit. A position's full result is: entry credit, less entry costs, less the gross liability at exit, less exit costs. The sum of all gross segments must equal entry credit minus exit liability, and costs are counted once at entry and once at exit, never per step. A test fails if they are not.

**Adverse step (a diagnostic, threshold-free):** `dL < -L(t)`: the step lost more than all it could still have earned. Losses are also reported in rupees, as a share of the spread's width, and as a share of the most the position could still lose, `W - L(t)`.

A leg with no usable quote at either end makes that part UNKNOWN: counted, never filled in.

## 6. What the market is charging, recorded at each decision (data stored by then only)

- **Remaining reward:** `L(t)`; the entry credit; the share already decayed; `K(t)`.
- **Priced risk:** sessions remaining; at-the-money volatility; the chain's expected move to expiry; own delta of the short strike; the spread's net gamma, vega and one-session theta.
- **Stress loss** `SL(t)`: the spread re-priced with the existing Black-76 functions, each leg at its own volatility, under spot moved 2.5 % against the position together with volatility up 20 % (relative). `SL` is the **positive additional** mark-to-market loss beyond `L(t)`. Also recorded: spot 1 % and 2.5 % alone, volatility alone.
- **Reward-to-stress ratio** `L(t) / SL(t)`. Where `SL` is zero or negative the ratio is **undefined**, counted, and never treated as favourable.
- **Premium left against the contractual maximum:** `L(t) / W` and `W - L(t)`.

No hold-or-close threshold is derived from outcomes.

## 7. The discriminators (each formed at the decision time)

| Id | Reading | Flag |
|---|---|---|
| **RQ (clue A)** | realised variance of spot over the eight 15-minute changes ending at the decision, divided by the variance the at-the-money volatility implies for those two hours | at or above the upper-third cut |
| MOVE (price control) | absolute spot move over the same two hours, as a share of spot | at or above the upper-third cut |
| IV-UP (volatility control) | at-the-money volatility at the decision against the same time the session before | higher |
| DELTA (position control) | own delta of the short strike | 0.40 or more |

**Made the same way in both histories (amendment C).**
- **Sampling:** nine spot readings at the quarter-hours (12:15, 12:30, … 14:15 for CARRY), giving eight changes. The 5-minute history is read at those marks only; it is never used as 24 five-minute changes.
- **Volatility:** solved by Black-76 from the at-the-money straddle at the strike nearest spot, as the earlier file's was, on mid quotes here and on closing prices there. The chain's expected-move figure is printed beside it.
- **Time and annualisation:** calendar time to the contract's stop, 365-day year, 525,600 minutes, in both.
- **Cuts:** the upper-third cuts of RQ and MOVE are fixed numbers read from the 12-month run file (April 2025 to March 2026), per index, over all sessions before expiry day at 14:15, and separately at 10:00 on expiry day. They are not re-fitted on the CARRY-1 weeks under any result.

**Comparability check, outcomes-blind, before stage 1.** Reported per index: how often RQ cannot be formed and why; the median and thirds of RQ in the CARRY-1 weeks beside the 12-month values; the ratio of the solved volatility to the expected-move volatility. If the CARRY-1 median of RQ lies outside the 12-month middle third, the output carries the flag **LEVEL SHIFT** on every RQ table. The cuts stay as they are.

Every table is also shown by sessions remaining.

## 8. Comparisons

**The unit of evidence is the index expiry-week** (about 13 an index). Steps inside a week are averaged within the week before any count. This sample cannot establish a statistically robust trading rule and the text does not pretend it can. **The main outputs are effect sizes, how they vary across weeks, adverse losses avoided, profitable holding given up, net campaign results and exposure released.** The formal line in 8.1 is kept and is not the purpose.

**8.1 Does the reading separate holding periods? (CARRY steps; per index; for PUT, CALL and pooled, each on its own)**
For each week with both flagged and unflagged steps: mean `dL` of unflagged steps minus mean `dL` of flagged steps, as a share of width.

| Word | Rule |
|---|---|
| **SEPARATES** | 7 or more such weeks; the difference is positive in enough of them to meet the one-sided binomial line at 5 % (7 of 7, 7 of 8, 8 of 9, 9 of 10, 9 of 11, 10 of 12, 10 of 13); **and** adverse steps are a larger share of flagged than of unflagged steps |
| **NOT SHOWN** | 7 or more such weeks and the above not met |
| **INADEQUATE** | fewer than 7 such weeks. The economic tables below are still produced, marked exploratory and underpowered |

Always printed with the word: the mean difference, its spread across weeks, the week-by-week values, and the same split for each of the three parts of the step. The same table is produced for MOVE, IV-UP and DELTA. Three sides, two indices and four discriminators are many looks; the words are read with that in mind.

**8.2 Does RQ add beyond what is priced? (descriptive; no word)**
- `dL` and the adverse share by thirds of the reward-to-stress ratio, crossed with the RQ flag (six cells; steps and weeks counted in each).
- The same crossed with thirds of the at-the-money volatility, and with thirds of `L(t) / W`.
- Among steps MOVE does not flag: the RQ difference of 8.1, week by week.
The thirds are fixed by the reading alone.

**8.3 Does acting on it improve the campaign? (reported; no single word)**
Policies on the identical positions, with the full-campaign reconciliation of section 5: HOLD; CLOSE-ON-RQ, CLOSE-ON-MOVE, CLOSE-ON-IV-UP, CLOSE-ON-DELTA (close at the first flagged CARRY decision, no re-entry); and **CHECKPOINT-MECHANICAL** (harvest at half the entry credit, exit at twice it, **checked only at the decision points**; it is not the five-minute rule of the earlier replays and is not compared with their results). For each, per index and for PUT, CALL and pooled: net result per week, total, mean, worst week, worst single step; adverse steps avoided and their rupees; rupees of positive holding given up; position-days of exposure released.

**8.4 The last hour (fixed counterfactual).** For every position alive at 14:15 on expiry day: exit at 14:15, at 14:30 (the present planned exit) and at 15:15. Premium given up by leaving at 14:15, losses avoided, the worst case, by week and by side.

**8.5 EXPIRY-MORNING steps:** the tables of 8.1 and 8.2, reported, no word.

**What a result may not be called.** SEPARATES on these weeks is an exploratory lead. Nothing here sets a harvest level or an exit rule for use.

## 9. Stages

| Stage | What | Returns |
|---|---|---|
| Cuts | the upper-third cuts of RQ and MOVE from the 12-month file | numbers describing readings; no outcome |
| 0 | counts: weeks, positions, steps, steps with usable quotes at each of the four marks, steps flagged by each discriminator, weeks with both kinds; the comparability check of section 7 | counts and reading statistics; no outcome |
| 1 | everything in section 8, for both indices | results |

Stage 1 runs after stage 0 has been read. It is not withheld for small counts: an index with fewer than 7 two-kind weeks gets INADEQUATE in 8.1 and its economic tables all the same.

## 10. Evidence status and what comes after

- The quote-backed weeks have been used by X1, PA-1, PA-1b, CO-1 and READ-1. CARRY-1's results on them are exploratory.
- The price-movement half of clue A can be repeated on MERIDIAN's own later history (25 May to 26 Nov 2026) as a later-period replication. That is a separate short registration.
- A confirmation in option prices needs weeks not yet seen. The last three sessions of every week to 29 Jan 2027 are Q1-R reserved index-days, so fresh carry decisions into expiry accumulate only after the Q1-R look in February 2027.
- Margin: results are per lot and per unit of width. The margin lane's exchange margin is added when its function passes acceptance.

## 11. Before the run

- Code and tests merged before any outcome is read. Planted defects that must be caught: a reading formed from data after the decision; a liability taken at the wrong side of the quote; a step or a part ending at the wrong time; the three parts not summing to the step; costs counted per step so the campaign does not reconcile; RQ built from 5-minute changes; the two indices pooled; puts and calls pooled where they must be apart; cuts re-fitted on the CARRY-1 weeks; a missing quote filled in; a non-positive stress loss giving a favourable ratio; the week average skipped.
- The contamination table is read for the window and both indices (rule 13); a range that touches spot or quotes removes those sessions, recorded before the run.
- The script adds no check and no parameter. Where this text and the script differ, the text governs.

## 12. For the freeze

The consultant has approved v1 subject to corrections A to E and the accounting points, all taken in here. Operator: the word to freeze.
