<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_PIN1_firm_pin_containment_v1.1_FOR_FREEZE_2026-12-16.md -->
# MERIDIAN TRADE: PIN-1, does a firm pin mark a contained expiry? v1.1 (for freeze)

**Written:** Wed 16 Dec 2026, 12:08 IST (engine lane, S110). **Replaces:** v1 of 11:49 IST the same day (kept; superseded).
**Takes in:** the consultant's review of v1 (16 Dec, about 12:05 IST): approved with amendments A, B and C. No threshold changed.
**Status:** not frozen. Nothing runs until the operator freezes it.
**Authorises:** a read-only study of stored files. No trading, no capital, no Board or production change.

## 0. What changed from v1

| # | Change | Where |
|---|---|---|
| A | The firmness window is described as what it is: eight consecutive scheduled observations, which at the 10:00 observation cross the overnight break. It is no longer called "two hours". The session boundary and the overnight gap are recorded | sections 5 and 6 |
| B | Before window B is read as a replication, the pin's calculation conventions in the two windows are set side by side and any material difference is reported. The legacy netted pin is never used | section 3 |
| C | The price-only benchmark's parts are reported separately, and the path (largest excursion, up and down) is a mandatory risk diagnostic beside the terminal move | section 6 |
| D | The benchmark comparison gets its own INADEQUATE word; effect sizes are reported with the p-value; window B is called a replication, not a confirmation; the economic study after a non-nomination is allowed once, registered separately and labelled exploratory | sections 6, 3 and 9 |

## 1. Why this question and not "pin against at-the-money"

The pin behaviour study of 21 Nov 2026 (12 months, 246 NIFTY and 245 SENSEX sessions) found that no pin definition was nearer the settle than the at-the-money strike, in any days-to-expiry bucket or any hour of expiry day. The operator ruled on that basis the same day. That result stands.

That study did not ask whether the *firmness* of the pin says anything about how far the index then moves. That is the question here. It treats the pin as a possible market-state reading: **when** an at-the-money-centred position might be worth taking, not **where** to centre it.

## 2. Question and hypothesis

**Question.** On expiry day, when the textbook pin is firm at the observation time, is the index's later move smaller, measured against the move the options were pricing, than when the pin is not firm?

**Hypothesis H-PIN1.** The move from the observation to 15:15 IST on expiry day, in expected-move units, is smaller for FIRM expiries than for NOT FIRM expiries.

**Engine's expectation, written before any read:** not shown. Reasons: P1 found levels no closer to day extremes than random strikes; the 21 Nov study found the pin does not locate the settle; READ-1 found no dampening from gamma sign. If a difference does appear, the likeliest cause is that a quiet recent market stays quiet, which is why section 6 carries a price-only benchmark.

## 3. Data

**Window A (this freeze).** The run file of the 21 Nov study, on the production box:
`~/meridian-cc/docs/research/pin_proof/lookback_v5/runs.csv`, sha256 `305dc48d561112906352fa3a3e90832a8cc409118fb6c368ebf5b7f698d7cd9f`, 11,760 runs. Confirmed present with that hash on 16 Dec 2026 at 11:47 IST.
- Sessions 2025-04-01 to 2026-03-30. One scheduled run every 15 minutes from 09:30 to 15:15 IST: 24 a session. Front expiry, both indices.
- Columns used: `symbol, day, tname, valid, S, sigma_atm, T_minutes, dte_cal, dte_sess, ATM, T_g, T_g_lead`.
- The file's definitions stand as frozen in `pin_behaviour_study_v5_FROZEN_2026-11-21.md`.
- No database read. No day in the Q1-R window (which begins 27 Nov 2026) is in the file.
- The file holds no opening or closing price. Its first run of a session is 09:30 and its last is 15:15.

**The pin in window A, stated in full (amendment B).**

| Convention | Window A |
|---|---|
| Strike set | front-expiry strikes within 5 % of spot with open interest on at least one leg |
| Gamma per strike | one gamma per strike, from the Black-76 volatility of that strike's out-of-the-money leg against the market forward; the at-the-money volatility where that leg cannot be solved (counted) |
| Open interest | call OI plus put OI (gross) |
| Pin | the strike with the largest gamma times gross OI; ties go to the strike nearer spot, then the lower strike |
| Lead | (top score minus second score) divided by top score |

**Window B (replication, not run under this freeze).** MERIDIAN's own stored chain history, 25 May to 26 Nov 2026, NIFTY first, with the gross pin rebuilt on the same 15-minute grid. Before it is read:
- an addendum sets window B's conventions beside the table above, line by line (strike set, gamma per strike, OI treatment, ranking, lead);
- any material difference is reported in that addendum, and window B is then described as a replication only to the extent the conventions match;
- the legacy netted pin (`gex_cycle_history.pin_leader_strike`, the Board's "Net peak") is never substituted;
- no threshold in this text changes, and the QUIET cut-off is the number fixed on window A.

**Evidence status, stated now.** Window A's history was described before (measures M1 to M9), including pin-to-settle distance. Containment by firmness was not computed. A pass on window A is a **nomination**. Window B is a **later-period replication**: its days have been used in other research (the pin lane's definition work, READ-1), so it is not wholly untouched, and it is never called independent confirmation.

**Limits.** The option history behind the file has not been audited for stale open interest. The file has no net gamma, so gamma sign and the dominance ratio R cannot enter window A. Sampling is every 15 minutes, so an excursion between two runs is not seen.

## 4. Unit, observation times, and what is frozen at the observation

- **Unit of evidence:** one expiry of one index. The indices are never pooled.
- **Expiry date of a run:** `day` plus `dte_cal` calendar days. Expiry day is the session with `dte_sess = 0`.
- **Observation times:**

| Id | When | Role |
|---|---|---|
| **P** | expiry day, 10:00 IST | **primary** |
| S1 | the session before expiry, 10:00 IST | secondary |
| S2 | the session before expiry, 15:15 IST | secondary |

- **Frozen at the observation:** spot `S`, the at-the-money strike `ATM`, the pin `T_g`, its lead, `sigma_atm`, and the expected move `E = S × sigma_atm × sqrt(T_minutes / 525600)`.
- Nothing after the observation time is used to form any state.

## 5. States (formed only from runs at or before the observation)

- **The observation sequence:** the eight consecutive **scheduled** runs ending at the observation, counted on the 24-a-session grid and running back into the previous session in the file where needed. In-session, eight runs span 105 minutes from first to last.
  - At **P** it is 14:15 to 15:15 of the session before expiry (five runs) and 09:30 to 10:00 of expiry day (three runs). It crosses the overnight break. It is **cross-session persistence**, not two continuous hours.
  - At S1 it crosses the break between two sessions before expiry and one session before. At S2 it lies inside one session (13:30 to 15:15).
- **HELD:** all eight scheduled runs are present and valid, all carry the same expiry date, and the pin strike is the same on all eight. A scheduled run that is absent or invalid means not HELD; a gap is never skipped over.
- **CLEAR LEAD:** `T_g_lead` at the observation is 0.05 or more (the 21 Nov study's own near-tie line).
- **FIRM = HELD and CLEAR LEAD.** Every other expiry with a valid observation is **NOT FIRM**.
- **Price-only benchmark, QUIET:** the absolute spot move from the first run of the observation sequence to the observation, divided by `E`, is at or below the median of that figure across the index's window-A expiries at that observation time. The median is computed once on window A and is then a fixed number for window B.
- **Recorded for every expiry:** whether the sequence crosses a session boundary, and the two session dates.

## 6. Outcomes and the test

**Primary outcome (smaller is better for the hypothesis):** `D = |S at 15:15 on expiry day − S at the observation| ÷ E`.

**Mandatory risk diagnostics, reported beside the primary outcome, no pass line (amendment C).** Two expiries can end equally near their start by very different paths, and a defined-risk structure can survive one and be stopped in the other. So for FIRM and NOT FIRM, at each observation:
- terminal move `D`;
- the largest `|S_t − S_obs| ÷ E` over the runs from the observation to 15:15;
- the largest upward and the largest downward excursion, each `÷ E`;
- the same in index points, and the `sigma_atm` used.

**Benchmark parts, reported separately:**
- the move across the eight-run observation sequence, `÷ E`;
- the overnight gap, measured as the file allows: spot at 09:30 on expiry day minus spot at 15:15 the session before (it includes the last 15 and first 15 minutes of trading);
- the move from 09:30 to 10:00 on expiry day;
- the starting distance from spot to the pin, `÷ E`.

**Controls, reported:** distance at 15:15 from the frozen pin and from the frozen at-the-money strike, in strike steps; movement toward the pin, `(|S_obs − pin| − |S_1515 − pin|) ÷ E`; everything split by starting distance from the pin (at or under 0.5 `E`, and over).

**Test, per index, at observation P:** one-sided rank-sum test (Mann-Whitney) of `D`, FIRM against NOT FIRM, across expiries. Reported with it: both medians, their difference, and the share of FIRM and NOT FIRM pairs in which the FIRM expiry moved less.

| Result | Rule |
|---|---|
| **NOMINATED** | each group has 10 or more expiries; median `D` is lower for FIRM; one-sided p is 0.05 or less; **and** median `D` is lower for FIRM inside the QUIET expiries and inside the not-QUIET expiries taken separately, each of the four cells holding 5 or more expiries |
| **COUNT MET, BENCHMARK NOT** | the first three hold, all four cells hold 5 or more, and FIRM is not lower inside both. Read as: firmness is not shown to add anything beyond a quiet recent market |
| **COUNT MET, BENCHMARK INADEQUATE** | the first three hold and a cell holds fewer than 5. The benchmark comparison could not be made. It is not a pass |
| **NOT SHOWN** | groups are large enough and the test does not pass |
| **INADEQUATE** | a group has fewer than 10 expiries |

S1 and S2 are reported with the same figures and carry no result word. Three observation times and two indices are six looks; only P decides, per index.

**What a result may be called.** NOMINATED is an exploratory nomination about movement. It is never called an economic edge: a smaller terminal move does not by itself make a short-premium structure profitable.

**Honest size.** About 50 expiries an index, perhaps 20 FIRM. A test of this size passes only on a large difference. NOT SHOWN means not shown; it does not mean there is no effect.

## 7. Stages

| Stage | What | Returns |
|---|---|---|
| 0 | Counts only: expiries with a valid observation at P, S1, S2; the full two-by-two of FIRM or NOT FIRM against QUIET or not; sequences that cross a session boundary; exclusions listed with reasons | counts, no outcome |
| 1 | The outcomes, diagnostics and test of section 6 | the result table |

Stage 1 runs only if stage 0 shows both groups hold 10 or more expiries at P. If not, the result is INADEQUATE and the outcomes are not read.

## 8. Before the run

- A pure script and its tests, merged before the file is read. Tests carry planted defects that must be caught: a state formed from a run after the observation; a missing scheduled run skipped over inside the sequence; an expiry mapped to the wrong date; the two indices pooled; the outcome taken from a different day; the benchmark median taken from the wrong index.
- The operator reads `public.data_contamination_ranges` for `hist_option_bars_1m` and `hist_spot_bars_1m` over the window (rule 13). A range that overlaps removes those expiries, recorded before the run.
- The script adds no check and no parameter. Where this text and the script differ, the text governs.

## 9. What follows each result

- **NOMINATED:** window B on the same rules, then the matched economic study: the same at-the-money-centred, defined-risk structure, entered only when FIRM against entered ungated, with the same entry, exit and whole-book risk accounting, and with the no-trade expiries and the filter's opportunity cost recorded. Quotes exist from 24 Aug 2026 only, on used weeks, so that study is exploratory.
- **Any other result:** FIRM is not called a qualified trading gate. One economic comparison of the same form may still be run, registered separately beforehand and labelled exploratory, because firmness might bear on path, decay speed or tail risk that a terminal move does not capture. It is not a retuned pin rule, and no threshold here is revisited.
- **Either way it does not settle:** whether any structure makes money after costs; anything about gamma sign; anything about days after 30 Mar 2026; anything on a Q1-R reserved day.

## 10. Relation to other registered work

- **Q1-R** (frozen 3 Dec 2026) asks whether own-solved gamma and the pin are reliable on expiry day, on days from 1 Dec 2026. Its section 9 says it will not settle whether the pin predicts price. PIN-1 shares neither its days nor its question. The Q1-R text was re-read on 16 Dec before v1 was written.
- **READ-1** stays under its own frozen rules. PIN-1 changes nothing in it.
- **The 21 Nov ruling on the pin definition** is untouched: PIN-1 uses the textbook pin as ruled.

## 11. For the freeze

The consultant has approved v1 with amendments A to C, all taken in here. Operator: the word to freeze.
