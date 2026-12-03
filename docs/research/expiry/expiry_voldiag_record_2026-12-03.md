<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_voldiag_record_2026-12-03.md -->
# Final diagnostic on the seen days: volatility response and spreads (MR-EXP1, Thu 2026-12-03)

**Exploratory. No recorded verdict changes. The last exploratory run (stop rule, R1-23).** Gate (b3) only: own snapshots, 2026-08-26 to 2026-11-30, 12 expiry days and their control days per index; mid prices; 15-minute steps. The script refuses later days.

**Run:** box, `~/meridian-exp` at `2952c70`, `q1q2/vol_diag.py` `e99fbd16…`; box test 26 of 26; 06:24 to about 06:29 IST, `VOLDIAG DONE`, exit 0. Outputs committed by Claude Code: `expiry/q1q2` `629d960`, `docs/research/expiry/q1q2/voldiag_2026-12-03/`: `vol_diag.json` `89122bad…`, `vol_diag_summary.md` `fb5c0e93…` (every row), `vol_diag_run.log` `fbcdaa79…`, `vol_diag_test.log` `91b128ba…`.

Figures are log changes of the solved w over a step, beyond an even-clock decay: +0.010 is about +1 %. Bands A to C; band D is too thin and too unstable to read here (10 to 19 steps a cell, intervals spanning −1.5 to +0.3).

## Outputs 1 and 2: does volatility behave differently on big steps, and by direction?

Change at the forward on big steps **minus** the same on quiet steps (the quiet-step figure is the elapsed-time effect):

| | Down moves, band A / B / C | Up moves, band A / B / C |
|---|---|---|
| NIFTY, expiry | +0.030 / +0.011 / −0.021 | +0.009 / −0.019 / +0.026 |
| NIFTY, control | +0.009 / +0.011 / −0.004 | −0.003 / −0.004 / +0.006 |
| SENSEX, expiry | +0.017 / +0.027 / −0.042 | −0.007 / +0.011 / −0.022 |
| SENSEX, control | +0.009 / +0.015 / +0.003 | −0.001 / +0.002 / −0.003 |

The slide along the first run's own smile, at a fixed strike (median over unit legs):

| | Quiet | Up | Down |
|---|---|---|---|
| Control days, both indices, bands A to C | 0.000 | +0.004 to +0.009 | −0.006 to −0.002 |
| Expiry days, both indices, bands A to C | +0.000 to +0.002 | +0.011 to +0.016 | +0.004 to +0.012 |

1. **On down moves the level at the forward rises against quiet steps**, in bands A and B on both indices, on expiry and control days: by about 1 % on control days and 1 to 3 % on expiry days. On the control days the intervals of the down-move figure sit above the quiet-step figure (NIFTY A: +0.0112 [+0.0052, +0.0196] against +0.0025 [+0.0001, +0.0038]; SENSEX A: +0.0087 [+0.0052, +0.0166] against 0.0000 [−0.0025, +0.0023]). On expiry days the intervals are wider and overlap in places.
2. **On up moves the level at the forward does not rise** (control days: −0.004 to +0.006, intervals spanning zero).
3. **The skew does the work on up moves.** A fixed strike slides to a higher point of the smile: +0.4 to +0.9 % on control days. On expiry days the smile rises on both sides, so the slide is positive in both directions (+0.4 to +1.6 %).
4. **Band C on expiry days is dominated by the clock, not the move.** Even quiet steps show +7 % per 15 minutes beyond an even-clock decay on both indices (NIFTY +0.071 [+0.036, +0.105], SENSEX +0.067 [+0.030, +0.092]): variance is not spent evenly over the last hours. The measured decay already absorbs this; the big-minus-quiet differences in band C are not distinguishable from zero.

So the direction of the explanation is confirmed, with an asymmetry: a level rise on down moves, a skew slide on up moves. The sizes are small in volatility terms, a fraction of a per cent to 3 %.

## Output 3: does it explain the external check's gap?

Ratio of realised to predicted price change after delta and measured decay, [day-clustered 95 % interval]. "Response" is fitted on the other half of the days. Median absolute error in ticks: no gamma / fixed / + slide / + response.

| | Fixed volatility | + slide | + slide + response | Error, ticks |
|---|---|---|---|---|
| NIFTY expiry A | 1.59 [1.36, 1.78] | 1.32 [1.17, 1.47] | 0.88 [0.69, 1.08] | 51.9 / 33.8 / 27.9 / 29.8 |
| NIFTY expiry B | 1.03 [0.84, 1.19] | 0.92 [0.72, 1.06] | 0.92 [0.71, 1.06] | 36.7 / 19.5 / 19.0 / 19.7 |
| NIFTY expiry C | 1.10 [0.90, 1.27] | 0.99 [0.81, 1.13] | 0.99 [0.85, 1.14] | 53.1 / 22.8 / 22.1 / 25.4 |
| SENSEX expiry A | 1.10 [0.96, 1.23] | 1.03 [0.93, 1.12] | 1.05 [0.93, 1.16] | 113.9 / 80.4 / 57.1 / 56.2 |
| SENSEX expiry B | 1.28 [1.05, 1.51] | 1.11 [0.93, 1.27] | 0.85 [0.61, 1.08] | 133.6 / 69.5 / 59.6 / 69.8 |
| SENSEX expiry C | 0.78 [0.48, 1.03] | 0.76 [0.49, 0.96] | 0.85 [0.61, 1.02] | 104.3 / 57.9 / 59.7 / 60.8 |
| NIFTY control A | 1.61 [1.35, 1.99] | 1.28 [1.13, 1.46] | 1.17 [1.00, 1.32] | 32.6 / 28.9 / 22.1 / 22.7 |
| NIFTY control B | 1.95 [1.46, 2.67] | 1.35 [1.04, 1.77] | 1.28 [1.00, 1.72] | 31.2 / 28.5 / 25.5 / 23.3 |
| NIFTY control C | 1.70 [0.68, 2.55] | 1.15 [0.76, 1.60] | 0.89 [0.51, 1.25] | 32.2 / 27.9 / 23.7 / 24.1 |
| SENSEX control A | 1.88 [1.47, 2.43] | 1.34 [1.14, 1.55] | 1.05 [0.87, 1.29] | 111.7 / 91.1 / 84.0 / 81.3 |
| SENSEX control B | 1.62 [1.28, 1.86] | 1.51 [1.25, 1.70] | 1.03 [0.80, 1.21] | 100.6 / 77.4 / 72.4 / 68.2 |
| SENSEX control C | 1.59 [1.05, 2.31] | 1.35 [1.03, 1.69] | 1.10 [0.75, 1.53] | 104.5 / 88.9 / 81.2 / 86.0 |

1. **The bias is explained.** Under fixed volatility the ratio reads 1.59 to 1.95 in NIFTY's morning and on the control days. With the slide and an out-of-fold response it reads **0.85 to 1.28 in all twelve cells**. In the seven cells that start above 1.5, the slide alone removes between a fifth and four fifths of the gap.
2. **The scatter is only partly explained.** Against fixed volatility, the slide lowers the median error in 11 of the 12 cells, by 3 to 29 %, and raises it by 3 % in one (SENSEX expiry C). The fitted response then changes the error little: it is higher than with the slide alone in 8 of the 12 cells and lower in 4. A per-band median response corrects the average, not the individual step.
3. **What this does and does not show.** It shows where the fixed-volatility gap comes from: mostly a volatility surface that moves with the forward, in a known direction. It does **not** certify the gamma: the smile, the response and the prices all come from the same option quotes. It removes the only evidence there was that the solved gamma might be wrong by a large factor.

## Output 4: bid-ask spreads (legs with OI inside 5 % of spot)

| | Unit legs: spread in ticks, p50 / p95 | Unit legs: spread over mid, p50 / p95 | All legs in the band: spread over mid, p75 / p95 |
|---|---|---|---|
| NIFTY expiry, A to D | 2–3 / 9–17 | 0.3–0.4 % / 1.2–2.6 % | 4.9–28.6 % / 13–67 % |
| NIFTY control | 4–5 / 36–50 | 0.3 % / 0.8 % | 1.2–1.3 % / 3.8–4.9 % |
| SENSEX expiry, A to D | 6–9 / 42–97 | 0.3 % / 0.6–1.3 % | 2.8–13.3 % / 10–40 % |
| SENSEX control | 17–18 / 347–408 | 0.3 % / 1.1–1.2 % | 1.3–1.5 % / 11–24 % |

Legs with no bid: 0 to 96 a cell of 5,590 to 99,726. Crossed quotes: 0 to 55 a cell.

**Reading.** Near-the-money legs are tight on every kind of day: 95 % have a spread under 2.6 % of the mid. The wide relative spreads are far out-of-the-money legs worth a few ticks, where a one- or two-tick spread is a large share of the price.

**Quote filter for Q1-R, set here from these figures:** a quote is usable when bid > 0, ask ≥ bid, and the spread is at most 4 ticks **or** at most 5 % of the mid. Derivation: 5 % is about twice the 95th percentile of unit legs (2.6 %), so it passes nearly all the legs the checks rest on; the 4-tick arm keeps cheap legs whose spread is as tight as the tick allows. How many band legs the filter passes is not known from these quantiles and will be reported, not gated. A snapshot row carries one timestamp, so whether a quote is contemporaneous cannot be checked: a stated limit.

## What goes into Q1-R v2 from this run

1. The external check scores three predictions and reports all three: fixed volatility, with the slide, and with the slide and a volatility response. **The response coefficients are fixed now, from these seen days, per index, kind of day, band and direction, and are written into the frozen text.** Nothing is fitted on the fresh days.
2. The quote filter above.
3. The limitation that remains, stated in the text: a pass says the price response is described to within about 25 % once a moving volatility surface is allowed for. It is not a certificate of the gamma. Band D cannot be read at 15 minutes for want of steps.
4. No further exploratory run.
