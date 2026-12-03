<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_q1r_prereg_FROZEN_2026-12-03.md -->
# Pre-registration FROZEN (v3): Q1-R, own-solved gamma and the gross pin on expiry day, on days not yet read

**Lane:** expiry (MR-EXP1). **v3 written:** Thu 2026-12-03 about 06:57 IST, after the operator's rulings R1-21 to R1-24, the two diagnostics on the seen days, and an outside review of v2 (06:56). **FROZEN Thu 2026-12-03 06:58 IST by the operator's words "Freeze Q1-R" (ruling R1-25).** The frozen design is draft v3, file sha256 `7484fb96978e97bc6a35de1e5da3c61c139afbf4c2e25eab49172829f096ed3e`. This file differs from it only in: this stamp, the file name in line 1, the title, the state words, and the time v3 was written (the draft said 07:25, a stamp written ahead of the clock; the clock read 06:58 at the freeze). **No day from 2026-12-01 on has been read.** Nothing else may change; an amendment is a new dated section at the end, at most two, of these kinds only: a column-name fix, a type conversion, a split of a statement.

**Relation to Q1.** Q1, Q1-F and Q2 stay exactly as recorded. Q1-R is a new study with its own days. Every day read before today (all to 2026-11-30) is development data: it shaped this design and confirms nothing.

**Changed from v2 (two corrections to the decision rules; no check, parameter or sample changed).** (1) P2-R no longer decides either conclusion: a disagreement between last trades and mids is a **price-field discrepancy**, reported in full, and cannot mark the mid-based calculation "not consistent". The seen days showed the last-trade field is the defective one (F2); letting it judge the primary price would repeat the first study's mistake. P2-R's availability and day rules are written out. (2) A favourable expiry-specific outcome needs every deciding comparison to be **available** on both expiry and control days; a comparison with no value is labelled unavailable and the outcome is INADEQUATE. Section 8 adds what the script's test must show.

**Changed from v1 (in v2).** Mid is the primary price, behind a quote filter (R1-23, R1-24). Two conclusions are reported apart: expiry-specific and absolute (R1-23). The external check is the one already run on real seen data, at 15 minutes, with three predictions; the skew-slide prediction carries the pass band (R1-24). v1's untried parts of the external check (alternate-step decay, the bias-based eligibility, the dose statistic) are **dropped**: they were never run on real data, and the stop rule allows no further exploratory run. The window is to 2027-01-29 (R1-21).

## 1. Questions

Per index and per time band, each band on its own:

- **Conclusion 1, expiry-specific.** Is own-solved gamma, and the pin built on it, demonstrably less reliable on expiry day than on the control days?
- **Conclusion 2, absolute.** How far do the checks support the calculation on expiry day in its own right? This is evidence for a later ruling on each figure's use; **no outcome of this study certifies the gamma.**

## 2. What the design rests on (measured on the seen days; records named)

| # | Finding | Record |
|---|---|---|
| F1 | Call and put gamma at one strike agree to 0.2–0.9 % near the money on every source | result record, 2 Dec |
| F2 | 1,676 of 1,679 pin-arm misses were a strike absent from one arm because its leg had no usable last trade while a quote existed; on common strikes the arms agreed on every run in bands A to C | `expiry_diag_record_2026-12-03.md` |
| F3 | The frozen Q1 could never count a day in band D (5 slots against a 6-run rule) | the same |
| F4 | The external check's noise is the same on mids and last trades and scales with the index level; at 5 minutes the signal is no larger than the noise, at 15 minutes 1.5 to 2.7 times it | the same |
| F5 | Under fixed volatility the realised-over-predicted ratio reads up to 1.95 in the morning and on control days. With the first run's own smile (the slide) it reads 0.76 to 1.51; with a fitted volatility response as well, 0.85 to 1.28. The slide lowers the error in 11 of 12 cells; the response raises it in 8 of 12 | `expiry_voldiag_record_2026-12-03.md` |
| F6 | The next price equals the Black-76 value at the next forward and the next solved w exactly, so the external check tests a description of price response and cannot isolate the gamma | source review, v1 finding S5 |
| F7 | Near-the-money legs: 95 % have a spread under 2.6 % of the mid; missing bids and crossed quotes are at most 96 and 55 a cell | `expiry_voldiag_record_2026-12-03.md` |

## 3. Days and source

**Source:** `option_chain_snapshots` (bid, ask, last trade, OI, spot), front-expiry legs, one run per 5-minute slot from 09:15 IST (the first stamp in each slot).

**Confirmatory days:** every expiry day from **2026-12-01 to 2027-01-29** present in the source, the expiry day taken from the data's front expiry. By the calendar that is about 9 an index (NIFTY Tuesdays, SENSEX Thursdays; the 2027 holiday list is not read). **Floor: 8 expiry days an index.** Under the floor, every band of that index is INADEQUATE.

**Controls:** the two sessions before each expiry day with the same front expiry.

**SENSEX and decision D10.** A SENSEX day from 2026-12-07 on enters only if the operator has confirmed BSE's stop time before the extraction. Without it SENSEX has one day and is INADEQUATE.

**Bands (IST):** A 09:20–11:59, B 12:00–13:59, C 14:00–14:59, D 15:00–15:24. Band E (15:25 to five minutes before the stop; exists on 1 and 3 December only) is descriptive.

**Freshness, stated exactly.**
- The lane's extraction ended at 2026-11-30. No option price, gamma or pin of 1, 2 or 3 December has been read by the lane.
- **Seen, disclosed, not excluded:** one SENSEX run of Tue 1 December (09:35 IST, a control day for the 3 December expiry), from the operator's Board screenshot as listed in `claude/engine_to_expiry_LATEST.md`: the vendor-gamma pin and runner-up strikes and their shares. It is one of about 70 runs of one control day.
- The engine's run lists C and D read 1 December for counts, view hashes, checker pass and fail counts and timings only.
- The control days of the 1 December expiry (27 and 30 November) are on the box's disk; no script has loaded them.
- The order-flow lane's live-day records for 1 and 2 December have not been opened by this lane.

**Excluded:** nothing known. A day is excluded only for a reason recorded before its prices are read (a holiday with rows, a source gap, a contamination range). Before the extraction the operator reads `public.data_contamination_ranges` for the window and both symbols (CLAUDE.md rule 13).

## 4. Prices and the solve

| Item | Rule |
|---|---|
| **Usable quote** | bid > 0, ask ≥ bid, and spread ≤ 4 ticks **or** spread ≤ 5 % of the mid. A research eligibility rule; not proposed as a production pricing standard |
| **Primary price** | the mid of a usable quote. A leg without one has no primary price |
| **Second price** | the last trade, kept only where bid − tick ≤ last trade ≤ ask + tick (Q1's screen). Used for P2-R and reported beside the primary |
| **Solve** | `q1q2/expiry_solver.py`, sha256 `620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08`, unchanged: Black-76 on the parity forward, w by bisection, leg gamma, rule v1.2 strike gamma and gross pin, the unit, the near-tie rule |
| **Limit** | a snapshot row carries one timestamp; whether a quote is of that instant cannot be checked |

**Reported on the filter, per index, band and kind of day (no line):** legs admitted by the 5 % arm, by the 4-tick arm only, and refused; the share of the band's gross exposure (gamma × OI × S²) resting on legs admitted by the 4-tick arm only; for each run's pin strike, which arm admitted each leg and its spread over mid.

## 5. Checks

### P1-R, leg agreement (primary price)

- **R1:** median |ln(g_call / g_put)| over the run's units; a run with fewer than 3 units has none. Line: median over runs ≤ 0.10.
- **A1c:** the call-arm pin equals the put-arm pin, both over the **common strikes** (within 5 % of spot, with OI, both legs with a gamma). Runs that are near-ties in either arm are left out and counted. Line: ≥ 90 % of the rest. **Its limit, from F2:** where R1 passes, A1c is nearly implied; it adds a check on strikes outside the unit zone and little else.
- **Needs a value** on at least half the band's runs, each.
- **Holds on a day:** the day's median R1 ≤ 0.10 and its A1c rate ≥ 90 %. A day counts in bands A to C with 6 or more runs, in band D with 4 or more of its 5.
- **Reported, no line:** the share of runs whose rule v1.2 pin rests on both legs, on the call only, on the put only (**paired-strike coverage**); A1 as Q1 defined it; A1u (common strikes that are units); **pin stability**: the share of runs whose pin on the primary price equals the pin on the second price, and the share whose pin strike is unchanged from the run before.
- **Code of record for the classes:** `q1q2/a1_diag.py` `classify()` (sha256 `937beb7b483d9acce2736203de024aa01ebed8b9fa410cd81bc0cd8b0cb8abf4`).

### P2-R, price-field agreement (a reported diagnostic; decides neither conclusion)

Second price against primary. One feed, so a test of the price field, not of an independent source.

| Item | Rule |
|---|---|
| Per run | R2 = median \|ln(g_A / g_B)\| over unit legs solved under both prices; no R2 with fewer than 3 such legs. A2 = the pin under each price is the same strike; no A2 when either pin is missing or either is a near-tie |
| Available in a band | at least half the band's runs have an R2. Otherwise **UNAVAILABLE** |
| Lines | median R2 over runs ≤ 0.10; A2 on ≥ 90 % of the runs that have one |
| Per day | the day's median R2 and its A2 rate; a day counts with 6 or more runs having an R2 (band D: 4). The day **agrees** when its median R2 ≤ 0.10 and its A2 rate ≥ 90 % |
| Result | **AGREES:** both lines met and ≥ 80 % of counted days agree. **PRICE-FIELD DISCREPANCY:** available and not AGREES. **UNAVAILABLE** |
| Reported | for expiry and control days: the result, median R2, the A2 rate, runs with a value over runs, days agreeing over days counted, and whether expiry is worse than controls by the margins of section 6 |

A PRICE-FIELD DISCREPANCY says the last-trade field and the quote disagree. It is information for anything that still reads last trades. It is not a finding against the mid-based gamma.

### NC1 and NC2 (negative controls, as Q1)

- **NC1:** the call at run t with the put from the run 15 minutes earlier must raise the band's median R1 by at least 0.03 on expiry days, in each of bands B, C and D. If not, P1-R says nothing in that band.
- **NC2:** how often the own pin equals the OI-only pin. At ≥ 95 % in a band, pin agreement says nothing about gamma there, and the record says so.

### P3-R, price response (external), bands A to C

**What it is, fixed now (F6):** a test of whether a stated model describes how prices moved over 15 minutes after delta and measured decay. **It is not a certificate of the gamma under any outcome.**

| Item | Rule |
|---|---|
| Step | Two runs of the primary price 14 to 16 minutes apart. Chosen on exploratory data (F4), frozen here |
| Quantities | y, x, d and the leg sets as `q1q2/vol_diag.py` `pair()` (sha256 `e99fbd16b571643a8066bf93fa58d573b15b8d44e4c075b812bf8913ff138ccc`), which reproduces `expiry_solver.p3()` |
| Size of a step | signed move ÷ the day's realised step sd (median \|F′ − F\| ÷ 0.6745 over the day's pairs; a day with fewer than 12 pairs is not used). Quiet: under 0.5. Big: 1 or more, up or down |
| Decay | k = Σ(y − x) ÷ Σd on quiet steps, legs with ≥ 2 ticks of assumed decay; the day and band's median when it has 3 quiet steps, else the band's over the arm; else the step is not scored (`decay_k()`) |
| Scored legs | on big steps, predicted curvature x ≥ 2 ticks and a slide that can be computed |
| Realised | c = y − k·d |
| **Prediction 1, fixed volatility** | x |
| **Prediction 2, slide (carries the pass band)** | x + [B76(F′, K, w′·e^slide) − B76(F′, K, w′)], slide = ln(w₀(K·F/F′) ÷ w₀(K)) on the first run's own smile, linear between strikes. Nothing fitted |
| **Prediction 3, slide and response** | as 2 with slide + D, D from the table below. **Fixed from the seen days; nothing is fitted on the fresh days** |
| Statistic | median of c ÷ prediction over scored legs (predictions under 2 ticks give no ratio), pooled over days; day-clustered bootstrap 95 % interval, 2,000 resamples, seed 20261203 |
| Error | median \|c − prediction\| in ticks, for each prediction and for no gamma (\|c\|), over the same legs. Always shown beside the ratios |
| Floor | 30 scored legs on 4 or more days in the band |

**Frozen response D (log change of w at the forward, big steps minus quiet steps), from `voldiag_2026-12-03/vol_diag.json` (`89122bad…`), with the steps behind each:**

| | Band A: up / down | Band B: up / down | Band C: up / down |
|---|---|---|---|
| NIFTY expiry | +0.0086 (54) / +0.0300 (69) | −0.0193 (26) / +0.0110 (43) | +0.0256 (26) / −0.0211 (17) |
| NIFTY control | −0.0031 (167) / +0.0087 (111) | −0.0037 (92) / +0.0108 (62) | +0.0060 (51) / −0.0039 (43) |
| SENSEX expiry | −0.0071 (86) / +0.0173 (56) | +0.0108 (30) / +0.0268 (45) | −0.0224 (21) / −0.0420 (16) |
| SENSEX control | −0.0010 (134) / +0.0087 (130) | +0.0021 (67) / +0.0151 (102) | −0.0031 (33) / +0.0027 (47) |

Several of these rest on under 30 steps and their signs are not stable (band C on expiry days). They are frozen as measured, not smoothed; that is one reason prediction 3 is reported and does not carry the band.

**P3-R result per band, on prediction 2:**
- **WITHIN 25 %:** the floor is met, the median is in [0.80, 1.25], the interval is inside [0.67, 1.50], and the error under prediction 2 is below the error with no gamma. (Values are Q1's. On the seen expiry days prediction 2 read, for bands A / B / C: NIFTY 1.32 / 0.92 / 0.99, SENSEX 1.03 / 1.11 / 0.76; so this line can pass and can fail.)
- **OUTSIDE 25 %:** the floor is met and the interval lies wholly outside [0.80, 1.25].
- **NO VERDICT:** anything else, including a floor not met.
- **Band D: not assessed** (too few 15-minute steps; F3, F5).
- **Reported beside it, no line:** the same three figures for predictions 1 and 3, labelled "fixed volatility" and "a broader price-response model"; a result on prediction 3 is never described as a pass for the gamma.

## 6. The two conclusions, per index and band

Floors: 8 expiry days in the index; in the band, 30 runs (band D: 16).

**Deciding comparisons.** R1 and A1c in every band; P3-R (prediction 2) in bands A to C. P2-R is not one of them.

**A comparison is available** when both sides have the evidence:
- R1, A1c: on expiry days and on control days alike, at least 8 days in the index, the band's run floor, and a value on at least half the band's runs; and, in bands B to D, NC1 behaves.
- P3-R: the floor of 30 scored legs on 4 or more days is met on expiry days and on control days.

Otherwise the comparison is **unavailable**, and is reported as such with the counts it had.

**"Worse than controls"**, on an available comparison: R1 (and R2, for P2-R's report), the expiry median exceeds the controls' by more than 0.05; A1c (and A2), the expiry rate is below the controls' by more than 5 points; P3-R, the expiry result is OUTSIDE 25 %, its median is further from 1 than the controls' (in log terms), and the two intervals do not overlap.

### Conclusion 1: expiry-specific

| Outcome | Rule |
|---|---|
| **EXPIRY-SPECIFIC DEFECT SHOWN** | On at least one **available** deciding comparison, expiry is worse than controls **and** that check misses its own absolute line on expiry days (R1, A1c: on ≥ 80 % of counted expiry days; P3-R: OUTSIDE 25 %). Decided first: a shown defect stands even if another comparison is unavailable |
| **NO EXPIRY-SPECIFIC DEFECT SHOWN** | **Every** deciding comparison of the band is available, and on none is expiry worse than controls. In band D this rests on R1 and A1c alone and is labelled "consistency checks only" |
| **INADEQUATE** | Any deciding comparison of the band is unavailable and no defect is shown. The record lists which comparisons were available and what they read. Missing evidence is never a favourable outcome |

A check that misses its line on expiry days and equally on control days is not an expiry-specific defect. It appears under conclusion 2. P2-R's result is shown beside both conclusions and enters neither.

### Conclusion 2: absolute

| Outcome | Rule |
|---|---|
| **CONSISTENT; PRICE RESPONSE WITHIN 25 %** | P1-R has a value on at least half the band's runs for R1 and for A1c, passes both lines and holds on ≥ 80 % of counted days; P3-R is WITHIN 25 % |
| **CONSISTENT; PRICE RESPONSE OUTSIDE 25 %** | As above, but P3-R is OUTSIDE 25 %. The record says whether the control days are the same |
| **CONSISTENT; EXTERNAL UNRESOLVED** | P1-R as above; P3-R gives no verdict or is not assessed (band D) |
| **NOT CONSISTENT** | P1-R misses its absolute line on ≥ 80 % of counted days, with NC1 behaving |
| **INADEQUATE** | Anything else |

**What conclusion 2 is for.** It is evidence, with its limits, for the item-by-item rulings of E3, where the standard depends on the figure: the pin needs gammas right relative to one another across strikes; exposure sizes and anything built on sigma need them right in absolute terms. "Within 25 %" is the finest statement this instrument supports. Nothing here approves a production change or a history solve.

No band's outcome depends on another band's.

## 7. One look

After the window closes on 2027-01-29: one extraction, one run of a script hashed before it meets the data, one look in the first days of February. No interim read of any kind. The day line needs 8 of 9 days (7 of 8 if one is missing). With 9 days, by binomial arithmetic, it is met with probability 0.78 when a check truly holds on 9 days in 10, and 0.07 when on 6 in 10.

## 8. Before the extraction (not before the freeze)

| Item | Whose |
|---|---|
| The run script for exactly these rules, hashed and committed, with a test on synthetic files in the extract's format that reaches **every outcome of both conclusions**: favourable and unfavourable paths (a planted gamma disagreement on expiry days only; the same on all days; a planted volatility response), each kind of INADEQUATE (a day count under the floor; an unavailable comparison; NC1 not behaving), and P2-R as AGREES, as PRICE-FIELD DISCREPANCY and as UNAVAILABLE without changing either conclusion. This verifies the frozen text; it is not a market-data experiment | The lane |
| D10 | The operator |
| The contamination read | The operator |

The script may add no check and no parameter. Where this text and the script differ, the text governs and the difference is recorded.

## 9. What the result will not settle

Whether the gamma is numerically right (F6); whether gamma or the pin predicts price; the cause of any gap that remains under prediction 2; the price response in band D; gamma per index point after 15:00 (the settlement window: band D is gamma per point of the parity forward); a pin that rests on one leg only; the vendor's clock; theta, annualised volatility and anything else that needs a clock; whether the quote filter suits production; any source other than `option_chain_snapshots`.

## 10. Execution

Extraction as `merdian_ro` through `bin/roq.sh` to files outside every git tree (`q1q2/extract.py` with the new date range; a range or column change is recorded, not an amendment of design); every box job under `ulimit -v`; CPU-heavy runs outside 08:30–15:40 IST on trading days; one Claude Code session in `~/meridian-exp`; no write to the database. Report: per index and band, both conclusions, every figure with its denominator, controls beside expiry, the three predictions with their errors, the filter and coverage tables, and what is not settled.
