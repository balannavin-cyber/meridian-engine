<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_diag_record_2026-12-03.md -->
# Diagnostic on the seen days: record (MR-EXP1, Thu 2026-12-03)

**Descriptive. No recorded verdict changes.** Days: Q1 gates (b1) and (b3) only, all to 2026-11-30; the script refuses later days. Approved 3 Dec 04:22 (R1-20); part 2 run by the operator's leaving the flag in.

**Run:** box, `~/meridian-exp` at `3cae391`, `q1q2/a1_diag.py` `937beb7b…`; box test 30 of 30; started about 05:06 IST, `DIAG DONE`, exit 0. Outputs committed by Claude Code: `expiry/q1q2` `0a177b9`, `docs/research/expiry/q1q2/diag_2026-12-03/`: `diag_a1.json` `83dbd426…`, `diag_p3noise.json` `002d4e71…`, `diag_summary.md` `5c572e83…`, `a1_diag_run.log` `56aea079…`, `a1_diag_test.log` `26d63d8e…`.

## Part 1: why the call-arm pin and the put-arm pin differed (A1)

| Measured | Figure |
|---|---|
| A1 misses, all gates, indices, bands, expiry and control | 1,679 |
| of which: the strike one arm picked is **absent** from the other arm | **1,676** |
| of which: both strikes in both arms | 3 (bands D and E only) |
| State of the missing leg (2,158 legs; a miss can have two) | no usable last trade while a bid and ask exist: **2,132**; priced at intrinsic: 26 |
| A1c (both arms on the common strikes), bands A to C | **1.00 in every one of the 24 cells** (6,725 run-values); holds on every counted day |
| A1c, bands D and E | 1.00 except NIFTY (b1) D 0.95 (43 runs), NIFTY (b3) E 0.95 (21), SENSEX (b3) E 0.91 (22) |
| Share of runs where the rule v1.2 pin (on last trades) has **both** legs, bands A to C | NIFTY expiry 0.86–0.94, control 0.77–0.84; SENSEX expiry 0.60–0.68, control 0.50–0.58 |

**Reading.** The recorded SENSEX "NOT COMPUTABLE" came entirely from one arm lacking a strike, and the strike was lacking because its last trade was missing or outside its own bid and ask. It was not a disagreement between gammas. This is finding S2 of the Q1-R draft, now measured; S3 (strikes outside the unit zone) accounts for 3 misses.

**Two consequences for Q1-R.**
1. **A1c will almost never fail where R1 passes** (the two arms then differ by under 1 % at every common strike). It stays as a check on strikes outside the unit zone; it adds little in bands A to C, and the text must say so.
2. **The informative figure is how often the pin rests on one leg.** On SENSEX that is 32–40 % of runs on expiry days and 42–50 % on control days when the solve uses last trades. A quote exists for almost every such leg, so a solve on the bid–ask mid would put both legs back. Proposal for v2: mid is the primary price; last trade is reported beside it.

**Correction.** The frozen Q1 says the March to June snapshots "cannot be screened" for want of bid and ask. They carry both; the screen ran on gate (b1) too. The 1,478,077 dropped last trades are across both snapshot tables, not `option_chain_snapshots` alone as the note to the engine said.

## Part 2: the external check's noise against its signal

Ticks of 0.05 rupee. "Noise" = spread of the quiet-step residual (what is left of a price change after delta and the measured decay when the forward barely moved). "x" = predicted curvature on big steps.

| Expiry days, gate (b3) | Noise sd, bands A / B / C / D | Median x, A / B / C / D |
|---|---|---|
| NIFTY, 5 min, last trade | 11.3 / 9.5 / 13.5 / 17.1 | — |
| NIFTY, 5 min, mid | 11.6 / 9.3 / 13.2 / 17.2 | 9.1 / 8.7 / 16.9 / 25.0 |
| NIFTY, 15 min, mid | 18.4 / 16.0 / 28.1 / 31.9 | 29.0 / 33.3 / 49.1 / 87.2 |
| SENSEX, 5 min, last trade | 35.6 / 36.0 / 39.3 / 61.1 | — |
| SENSEX, 5 min, mid | 35.7 / 33.3 / 39.2 / 61.5 | 26.4 / 29.9 / 39.3 / 75.6 |
| SENSEX, 15 min, mid | 54.5 / 63.7 / 90.9 / 158.5 | 78.1 / 95.2 / 124.4 / 327.2 |

1. **Mid prices do not reduce the noise.** It is the same on last trades and on mids, to within a tick or two.
2. **The noise is about three times larger on SENSEX than on NIFTY in ticks**, the ratio of the two index levels. Together with (1) this says the residual is mostly not quote or staleness noise. A cause that fits, **not measured**: implied volatility at the strike changing between runs.
3. **At 5 minutes the signal is no larger than the noise; at 15 minutes it is 1.5 to 2.7 times the noise.**

Ratio of realised to predicted curvature, legs with x at least twice the noise, mid prices, [day-clustered 95 % interval], legs / days:

| Gate (b3), expiry days | Band A | Band B | Band C | Band D |
|---|---|---|---|---|
| NIFTY, 5 min | 1.44 [1.24, 1.66] 640/10 | 1.13 [0.75, 1.52] 223/7 | 1.19 [0.99, 1.48] 185/10 | 0.39 [−0.04, 0.75] 97/11 |
| NIFTY, 15 min | **1.56 [1.42, 1.72] 1,174/12** | 1.14 [0.97, 1.26] 606/10 | 1.14 [0.96, 1.27] 277/8 | 0.88 [0.75, 0.94] 136/10 |
| SENSEX, 5 min | 1.43 [1.07, 1.59] 1,126/10 | 1.32 [1.19, 1.73] 446/9 | 0.97 [0.51, 1.18] 298/8 | 0.48 [−0.16, 0.92] 152/6 |
| SENSEX, 15 min | 1.18 [1.02, 1.32] 2,072/11 | 1.24 [1.05, 1.39] 873/10 | 0.94 [0.58, 1.05] 271/9 | 0.84 [0.53, 0.91] 210/10 |

**Control days (one and two sessions before expiry), 15 min, mid:** NIFTY A 1.58 [1.39, 1.90] 2,776/19, B 2.43 [1.66, 3.25] 1,489/14; SENSEX A 1.66 [1.34, 2.15] 3,146/20, B 1.57 [1.31, 1.84] 2,799/16. Gate (b1), last trades, 15 min, expiry: NIFTY A 1.31, B 1.30, C 1.06; SENSEX A 1.33, B 1.22, C 1.14.

**Repricing error with the gamma term over without it** (same legs): 0.23–0.55 on expiry days in every band at 10 and 15 minutes (gate b3, mid); 0.51–0.82 on control days. Including gamma reduces the error everywhere.

**Reading.**
- From 12:00 on, on expiry days, prices curve as the solved gamma says to within about 25 % (15-minute steps): NIFTY B, C, D and SENSEX A, B inside the pass lines; SENSEX C and D a little low with wide intervals.
- In NIFTY's morning band the realised curvature is about 1.5 times the model's, with a tight interval, on both snapshot gates. **The control days read the same or higher (1.6 to 2.4).** So this is not an expiry-day effect.
- A cause that fits both facts, **not measured**: implied volatility rises on big moves and falls on quiet ones. The two-step statistic measures decay on quiet steps and scores big steps, so it would count that volatility change as curvature. The synthetic rehearsal had no such response and could not show it. Where gamma is large against vega (expiry afternoon) the effect is small; in the morning and on earlier days it is not.
- **The step rule written in the Q1-R draft selects 5 minutes** (every band A to C on both indices has 30 eligible legs on 4 days at 5, 10 and 15). The figures above say 15 is the better instrument. Changing the rule is a choice made after seeing development data; it is allowed before a freeze and is disclosed here.

## What this changes in Q1-R (for v2; the operator's to accept)

1. Primary price: mid. Last trade reported beside it.
2. A1c kept, with its limit stated; the one-leg share reported per band.
3. P3-R's verdict needs the same "all days" row as P1-R: a ratio outside the pass band on expiry days **and** on control days is "curvature differs from the model on all days", not a shown failure of expiry day. v1 lacked this and would have recorded NIFTY band A against expiry day.
4. P3-R's step: 15 minutes, stated as chosen on development data.
5. The question the mandate asks is whether expiry day is worse than other days. The lane proposes that Q1-R's deciding comparison be expiry against control on every check, with the absolute lines reported.
6. One more read of the seen days would test the cause in the reading above: the change in solved w at a fixed strike on quiet against big steps, and the ratio split by up and down moves. It decides whether P3-R can be corrected or must be read as "curvature including the volatility response".

## For the engine (through the standing note)

The observed price response exceeds the fixed-volatility gamma-based curvature estimate in morning and control-day observations (ratios of about 1.2 to 2.4 at 15-minute steps). This discrepancy is not unique to expiry day. The contribution of volatility-surface changes and other model effects is unquantified, and it bears on R9. This does **not** show that the gamma itself is too low. (Wording corrected 3 Dec 06:05 after an outside review: the first version said model gamma "understates realised price curvature by roughly half", which went further than the evidence.)
