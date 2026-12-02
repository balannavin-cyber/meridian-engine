<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_q1r_prereg_DRAFT_2026-12-03.md -->
# Pre-registration DRAFT (v1): Q1-R, replacement checks for own-solved gamma and the gross pin on expiry day, on days not yet read

**Lane:** expiry (MR-EXP1). **Written:** Thu 2026-12-03 04:40 IST, on the operator's "go ahead" of 04:22 (ruling R1-20). **State: DRAFT. Not frozen. No fresh day has been read.** Section 9 lists what must be filled in before the freeze.

**Relation to Q1.** Q1, Q1-F and Q2 stay exactly as recorded (`expiry_q1q2q1f_result_record_2026-12-02.md`); nothing here amends them or their verdicts. Q1-R is a new study with its own identifier, its own frozen text and its own days. Every day read by the one look of 2 December (all days to 2026-11-30) is **development data** here: it may shape this design, and it can confirm nothing.

## 1. Question

Unchanged from Q1: on an expiry day, can per-strike gamma and the gross pin be computed from option prices alone, and up to what time in the session? Answered per index and per time band, each band on its own.

## 2. What the source review found (facts read from the code, 3 Dec)

| # | Finding | Where |
|---|---|---|
| S1 | Both arms of A1 weight a strike by its **total** OI (call + put). The arms differ only in the gamma. | `q1q2/expiry_solver.py`, `pin()` and `p1()` (sha256 `620c4756…`) |
| S2 | The two arms do **not** see the same strikes. An arm holds every strike within 5 % of spot at which **its own leg** has a usable gamma. A leg has none when it has no price, when the bid–ask screen dropped its last trade, or when its price is at or under intrinsic plus one tick. | the same; `run_q.py` `load_snap()` |
| S3 | R1 and A1 look at different strikes. R1 uses **units** (both legs solved, within 2 standard deviations of the forward, both prices at least 1 rupee). A1 uses the whole 5 % band, most of which is deep in the money for one leg on expiry day. | `units()`, `p1()` |
| S4 | **Band D could never meet the day line.** A day counts in a band only with 6 or more runs; band D (15:00–15:24) has five 5-minute slots. In the recorded results `days_counted` is 0 in band D on all four snapshot gates. This is a fifth mis-specified line in the frozen Q1 (the lane's error), recorded and not changed there. | `run_q.py` `p1_block()`; `results_q1.json` |
| S5 | **What P3 measures.** The next price equals the Black-76 value at the next forward and the next solved w, exactly. So P3 asks whether, when the forward moves, the price curves as the gamma at the **unchanged** w says (after the measured decay). A ratio away from 1 can come from a wrong solve, from noisy prices, or from the strike's implied volatility moving with the forward. P3 cannot tell these apart. | `p3()` |
| S6 | P3's control days are the hardest days, not the easiest. Gamma is largest on expiry day; one or two days earlier the predicted curvature of a five-minute move is a few ticks. A rule that requires those days to pass first cannot work on prices whose noise is of that size. | Q1 section 6; result record section 4 |

Whether S2 and S3 account for the recorded A1 misses is **not yet measured**. The diagnostic of section 8 measures it on the seen days.

## 3. Days and source

**Source:** `option_chain_snapshots` (last trade, bid, ask, OI), front-expiry legs, one run per 5-minute slot, as Q1 gate (b3).

**Confirmatory days: expiry days from 2026-12-01 on.** By the calendar (Tuesdays for NIFTY, Thursdays for SENSEX; the expiry day is taken from the data's front expiry, as the extraction does, and the 2027 holiday list is not read):

| | Stop 15:40 | Stop 15:30 (from 2026-12-07) |
|---|---|---|
| NIFTY | 1 Dec | 8, 15, 22, 29 Dec; 5, 12, 19 Jan, and the week of 26 Jan |
| SENSEX | 3 Dec | 10, 17, 24, 31 Dec; 7, 14, 21, 28 Jan (**each waits on decision D10**, BSE's own notice of the stop time) |

**Freshness, stated exactly.** The lane's extraction ended at 2026-11-30. No row of 1, 2 or 3 December has been read by this lane, and the order-flow lane's live-day records for 1 and 2 December have not been opened by it. The control days of the 1 December expiry (27 and 30 November) are on the box's disk from the extraction; no script has loaded them (`run_q.py` and `a1_diag.py` load a control day only for an expiry day up to 30 November). The freeze of this text must precede the first read of any of these days.

**Controls:** the two sessions before each expiry day with the same front expiry. Their role is narrower than in Q1 (sections 5 and 6).

**Bands (IST):** A 09:20–11:59, B 12:00–13:59, C 14:00–14:59, D 15:00–15:24, each with its own verdict. Band E (15:25 to five minutes before the stop) exists only on 1 and 3 December and is descriptive.

**Excluded:** nothing known. A day is excluded only for a reason recorded before its prices are read (a holiday with rows, a source gap).

## 4. Kept from Q1 without change

The own solve (Q1 section 3) and `expiry_solver.py` as hashed; the unit; R1 and its 0.10 line; the near-tie rule; the 90 % agreement line; the margins against controls (0.05 and 5 points); "80 % of days"; P2 (last trade against mid); NC1 (a put 15 minutes stale must raise R1 by 0.03 in bands B to D); NC2 (own pin against the OI-only pin); the settlement-window limit on band D (gamma per forward point, not per index point).

## 5. Checks

### P1-R, leg agreement

- **R1:** as Q1.
- **A1c (replaces A1):** the call-arm pin and the put-arm pin, both taken over the **common universe**: strikes within 5 % of spot, with OI, at which **both** legs have a usable gamma. Near-ties as Q1, judged within the common universe.
- **Assessable:** a run where the rule v1.2 pin itself sits on a strike of the common universe. Reported per band: the share of runs assessable, and the share where the rule pin rests on one leg only. A1c needs a value on at least half the band's runs, as Q1.
- **Line: A1c on ≥ 90 % of runs that are not near-ties** (the value is Q1's). Derivation: with the same strikes and the same OI in both arms, the pins can differ only if the two legs' gammas disagree by more than the near-tie margin, about 5 %, between the top two strikes. R1 measured that disagreement at under 1 % on units. So a miss under A1c means a gamma disagreement of at least five times what R1 found, at a strike that carries the pin.
- **Reported beside it, no line:** A1 as Q1 defined it; A1u (the common universe restricted to units).
- **What A1c cannot check, stated:** where the rule pin rests on one leg only, its gamma has no second leg to be compared with. Those runs are counted, not assessed.
- **Day rule:** a day counts in bands A to C with 6 or more runs, and in band D with 4 or more of its 5.

Rule fixed now for the one open choice: the statistic is A1c. If the diagnostic shows that on seen expiry days A1c is under 90 % and more than half its misses have a pin strike outside the unit zone, v2 of this draft uses A1u and says so, before the freeze.

### P2-R, source agreement

As Q1 gate (b3): last trade against mid. One feed, so a test of the price field, not of an independent source.

### P3-R, curvature (external)

**What a pass means, fixed now:** the Black-76 gamma at the solved w describes how prices actually curved over the step, to within about ±25 %. It validates gamma as a description of price curvature. It does not validate the pin as a predictor of price, and (finding S5) it does not say why a ratio is off.

| Item | Rule |
|---|---|
| Prices | Mid, where bid > 0 and ask ≥ bid at both runs. The last-trade arm is reported with no line. Reason: a last trade can be minutes old while the forward has moved; a quote is of the instant (`.claude/rules/data-access.md`: "`ltp` is the last trade, not a price") |
| Step | **[open: 5, 10 or 15 minutes, by the rule in section 9]** |
| Quantities y, x, d; realised step sd; quiet and big steps | As Q1 section 6 |
| Decay | k as Q1, but measured on **alternate** quiet steps of the day and band (first, third, …). The others are held out |
| Noise n and bias b | On the held-out quiet steps, over legs with at least 2 ticks of assumed decay: the residual y − x − k·d. n = 1.4826 × its median absolute deviation; b = its median. Per index and band, pooled over days |
| **Eligible leg** (signal against noise) | On a big step, predicted curvature x ≥ the largest of: 2 ticks, 2·n, 8·\|b\|. Derivation: at x = 2n a single leg's ratio has a noise sd of about 0.5; at x = 8\|b\| a decay bias moves the ratio by at most 0.125, half the narrower side of the pass band |
| Statistic 1, size | Median of (y − k·d) ÷ x over eligible legs, day-clustered bootstrap 95 % interval (2,000 resamples, seed 20261203). **Pass:** median in [0.80, 1.25] and the interval inside [0.67, 1.50]. **Fail:** the interval wholly outside [0.80, 1.25]. (Values are Q1's) |
| Statistic 2, against a model with no gamma | Median \|y − k·d − x\| ÷ median \|y − k·d\| on the same legs, same bootstrap. **Holds** when the interval is wholly below 1. Fails when including the gamma term does not reduce the repricing error |
| Statistic 3, dose | Eligible legs split at their median x. (Median realised curvature, upper half ÷ lower half) ÷ (median predicted, upper ÷ lower) must lie in [0.67, 1.50]. Fails when realised curvature does not grow with the predicted |
| Floor | 30 eligible legs on 4 or more days in the band |

- **PASS:** the floor is met and all three statistics hold.
- **FAIL:** the floor is met and statistic 1 fails.
- **NO VERDICT (signal not observable):** the floor is not met; or anything else. This is a valid outcome and is reported as such: it is not forced into a pass or a fail.
- **Control days do not gate P3-R.** They are reported under the same rules. The positive control is a rehearsal **before the freeze** (section 9): synthetic prices with noise drawn from the seen days' own held-out residuals must pass with the right gamma and must not pass with gamma wrong by a factor of two. If no step length passes that rehearsal, P3-R is declared unavailable in this text before the freeze, and the best outcome Q1-R can reach is "consistent, external accuracy unresolved".

**σ to the stop:** as Q1 (needs P3-R to pass in the band). It needs a clock only when turned into an annualised volatility, which this study does not do.

## 6. Verdict, per index and band

Floors: 4 expiry days and 30 runs in the band (band D: 4 days and 16 runs).

| Verdict | Rule | Treatment (the operator's table of 3 Dec, if adopted) |
|---|---|---|
| **VALIDATED** | P1-R and P2-R pass their absolute lines and hold on ≥ 80 % of days; expiry is not worse than controls beyond the margins; P3-R passes | Eligible for controlled restoration |
| **CONSISTENT, EXTERNAL ACCURACY UNRESOLVED** | As above, but P3-R gives no verdict | Research output; production use needs a separate, limited approval |
| **SHOWN FAILURE ON EXPIRY DAY** | P3-R fails; or P1-R or P2-R fails its absolute line on ≥ 80 % of days, with NC1 behaving, **and** expiry days are worse than the control days beyond the margins | Suppression stays for that index and band |
| **SOURCE FAILS THE CHECK ON ALL DAYS** | P1-R or P2-R fails its absolute line on ≥ 80 % of expiry days and the control days are no better | Not a ground for an expiry-day skip. The figure is unvalidated on this source on every day; that question goes to the engine |
| **INADEQUATE EVIDENCE** | A floor is not met, NC1 does not behave, or anything else | Unavailable or provisional; never described as impossible |

The fourth row is the change that matters most: under Q1's rule a line that failed on every kind of day was recorded against expiry day.

No band's verdict depends on another band's. A later stage may take up a validated band while a later band has none.

## 7. Sample size and the one look

The day line ("holds on ≥ 80 % of days") is coarse on few days. Probability that it is met, by how often a check truly holds on a day:

| Expiry days in the sample | Days needed | True rate 0.95 | 0.90 | 0.70 | 0.60 |
|---|---|---|---|---|---|
| 5 (December only) | 4 | 0.98 | 0.92 | 0.53 | 0.34 |
| 9 (to the end of January) | 8 | 0.93 | 0.78 | 0.20 | 0.07 |

(Binomial arithmetic, computed, days taken as independent.) Five days pass a check that truly holds on only six days in ten about a third of the time. Nine days cut that to 7 % and cost some power.

**[open, the operator's choice]**
- **Option A:** the window closes Thu 2026-12-31; 5 days an index; one look in the first days of January.
- **Option B (the lane's recommendation):** the window closes Fri 2027-01-29; about 9 days an index, floor 8; one look in the first days of February.

Either way: one look, after the window closes, on a run script hashed before it meets the data; no interim read. A SENSEX day from 10 December enters only once D10 is confirmed before the look; without it SENSEX has one day and no verdict.

## 8. Diagnostic on the seen days (approved 3 Dec 04:22; not a result)

`q1q2/a1_diag.py` (sha256 `937beb7b…`, test 30 of 30, on branch `expiry/q1q2`). It reads only the days of Q1 gates (b1) and (b3), refuses any day after 2026-11-30, and changes no verdict.
- **Part 1:** each A1 miss classed as: a pin strike absent from the other arm (with the missing leg's state), or both present and outside the unit zone, or both present and units. A1c and A1u on the same runs.
- **Part 2 (`--p3noise`; an addition to what was approved, the operator's to allow):** for last-trade and mid prices and for steps of 5, 10 and 15 minutes, the quiet-step noise in ticks, the predicted curvature on big steps, and the two-step ratio on all scored legs and on legs with x ≥ 2 noise sds.

## 9. Open before the freeze

| Item | Settled by |
|---|---|
| Whether S2 and S3 explain the A1 misses; A1c against A1u | Diagnostic part 1 |
| P3-R's step length | Diagnostic part 2, by this rule fixed now: the shortest of 5, 10, 15 minutes at which, on seen expiry days, every one of bands A to C on both indices has 30 legs with x ≥ 2 noise sds on 4 or more days |
| P3-R's code, and its rehearsal under the seen days' noise (pass with gamma right; no pass with gamma wrong by two) | The lane, after the diagnostic. Statistics 2 and 3, the alternate-step decay and the eligibility rule are **not yet rehearsed** |
| Window: option A or B | The operator |
| D10, BSE's stop time from 2026-12-07 | The operator, from BSE's notice |
| The run script for Q1-R, tested on synthetic files and hashed | The lane, before the extraction of any fresh day |

## 10. What the result will not settle

Whether gamma or the pin predicts price; gamma per index point after 15:00; the cause of a P3-R ratio away from 1 (finding S5); a gamma error under about 25 %; the gamma at a pin that rests on one leg only; the vendor's clock (Q2-R, which gates nothing here); theta, annualised volatility and anything else that needs a clock; band E after 4 December; any source other than `option_chain_snapshots`.

## 11. Execution (after the freeze)

As Q1 section 11: extraction as `merdian_ro` through `bin/roq.sh` to files outside every git tree (`q1q2/extract.py`, with the new date range; a column or range change is recorded, not an amendment of design); every box job under `ulimit -v`; one Claude Code session in `~/meridian-exp`; no write to the database. Before the extraction the operator reads `public.data_contamination_ranges` for the window and both symbols (CLAUDE.md rule 13); an overlapping range is recorded and the affected days are excluded before any price is read. Report: per index and band, every figure with its denominator, controls beside it, the verdict by section 6, and what is not settled.
