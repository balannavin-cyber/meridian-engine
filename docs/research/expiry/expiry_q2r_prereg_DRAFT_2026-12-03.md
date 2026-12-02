<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_q2r_prereg_DRAFT_2026-12-03.md -->
# Pre-registration DRAFT (v1): Q2-R, the vendor's expiry clock from 2026-12-07, estimated per day with its uncertainty

**Lane:** expiry (MR-EXP1). **Written:** Thu 2026-12-03 04:45 IST, on the operator's "go ahead" of 04:22 (ruling R1-20). **State: DRAFT. Not frozen. No day of the period has been read.**

**Standing.** Q2 stays as recorded ("not a fixed clock", both indices, period R1). Q2-R is a new study. **It gates nothing:** no Q1-R verdict and no restoration of gamma or the pin depends on it (the own solve needs no clock). It is a vendor-data-quality question. Theta, annualised volatility and the display of vendor IV still need a clock; those are separate decisions.

## 1. Question

In period R3 (from 2026-12-07, when the contract's stop time moved back to 15:30 while the segment close moved to 15:45), at what clock time does the vendor's IV imply the contract expires on expiry day, how precisely can that be measured, and did it move with the contract's stop time?

## 2. What changes from Q2, and why

| Q2 line | Q2-R | Reason |
|---|---|---|
| Within-day interquartile range of **units** ≤ 30 minutes | **Removed.** Replaced by line 1 below | It measured the scatter of single options (22–38 minutes on real prices), not whether the clock moves. Set from a rehearsal that read 1.4 minutes. Recorded as mis-specified |
| Every option an observation | **The day is the observation.** Each day gives one estimate with an interval | Units of one run share a forward and a spot; runs of one day share a day |
| Both forward specs must agree | **Spec S (spot, flat 6.5 %) is primary; spec F (parity forward) is reported** | The quantity is the vendor's own w, so the convention nearest the vendor's is the instrument. On the seen days S gave the tighter day (22–38 against 47–182 minutes). This choice was made on seen data and is stated as such |
| NC3 (a 30-minute shift must fail the band line) | **Removed** | It cannot fail by construction (recorded 2 Dec) |

Kept without change: the method (T_v = (w / σ_v)²), units, bands A to C, the hypotheses and their R3 times, NC1 (own IV on the stop clock must return the stop time ± 5 minutes on every day), and the four "which hypothesis" lines of Q2 section 5.

## 3. Days

Expiry days in `option_chain_snapshots` from 2026-12-07: by the calendar NIFTY 8, 15, 22, 29 December and 5 January; SENSEX 10, 17, 24, 31 December and 7 January (**SENSEX waits on decision D10**). Floor: 5 expiry days an index. No look before 5 January 2027 (NIFTY) and 7 January 2027 (SENSEX). These are the forward days Q2 already named; Q2's own lines are reported on them as well, beside Q2-R's.

Not in the sample: 1 December (NIFTY) and 3 December (SENSEX), which belong to period R2, where all the evening hypotheses share one time.

## 4. Estimate and lines (per index)

**Per day:** m = the median implied offset (minutes after the stop) over units in bands A to C; its 95 % interval from resampling whole **runs** of the day with replacement (2,000 resamples, seed 20261203); the three band medians.

1. **Measurable.** The half-width of the day's interval is ≤ 10 minutes on ≥ 80 % of days. Derivation: 10 is half the band tolerance of line 2, so a band difference at the tolerance is twice the measurement error. Expected size, by arithmetic from the seen days and **not** a measurement of this statistic: unit scatter of 22–38 minutes over about 55 to 68 runs gives a half-width near 7 minutes. If this line fails the result is **NOT MEASURABLE TO THE PRECISION NEEDED**, a no-verdict, and never "not a fixed clock".
2. **Fixed within the day.** Band medians within ±20 minutes of each other on ≥ 80 % of days (Q2's line and value; it passed on the seen days).
3. **Fixed across days.** Day medians span ≤ 30 minutes (Q2's line and value).
4. **Which hypothesis.** Q2 section 5's four lines, unchanged (within ±15 minutes; the day-clustered interval holds no other hypothesis's time; at least twice as close as to the next; calls and puts alone agree).

| Outcome | When |
|---|---|
| Fixed clock, hypothesis X stands | Lines 1 to 4 |
| Fixed clock at about hh:mm; X and Y not separated | Lines 1 to 3; line 4 does not single one out. In R3 the evening hypotheses sit at 21:00, 21:10 and 21:15, so this is an expected and acceptable result: the study does not force a choice the data cannot make |
| Not a fixed clock | Line 1 holds and line 2 or 3 fails |
| Not measurable | Line 1 fails |
| Insufficient | Under 5 expiry days |

**The one comparison that carries weight:** the seen days put the vendor's instant near 21:00 with a 15:30 stop and near 21:10 with a 15:40 stop. If R3 reads near 21:00, the vendor's clock follows the contract's stop time; near 21:10, it does not; near 21:15, it follows the segment close.

## 5. Open before the freeze

The run script for these lines, rehearsed on synthetic days (including a clock that wobbles from day to day and a day too noisy to measure) and hashed; D10 for SENSEX.

## 6. Will not settle

How the vendor computes anything; conventions beyond specs S and F; anything after 15:00; whether to restate or replace vendor IV on the Board (a separate decision).
