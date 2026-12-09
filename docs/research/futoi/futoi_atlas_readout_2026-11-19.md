# Futures OI atlas: what the exploration found (2026-11-18/19)

**Exploration on the already-read year (NIFTY, 2025-04-01 to 2026-03-30). No verdict. Nothing here is a finding until confirmed once on unseen data.** Source on the box: `docs/research/futoi/atlas/` (`futoi_atlas_2026-11-18.md`, `futoi_atlas_supplement_2026-11-18.md`, `futoi_atlas_d2_2026-11-18.md`, `futoi_atlas_extra_2026-11-18.md`, `atlas_readout_2026-11-19.md`, `atlas_readout2_2026-11-19.md`, `SHA256SUMS`). Read-only; no commit.

## Why the atlas

Stage 1, M1 and M2 tested only the lane's own hedging thesis. The atlas looked instead at what a practitioner reads: build-up classes and transitions (A), basis against its usual level (B), large moves on any day (C), and chain walls read with futures OI (D). Plan accepted by the operator 2026-11-18: explore freely on the read year, then pre-register at most two or three candidates and test each once on 2026-04 onward.

## Method corrections made during the run (recorded so they are not repeated)

- Every effect is a **difference against a complement**, never a raw level: signed returns carry the sample's market drift, ranges and rates are positive by construction (smoke test had 24 % of intervals excluding zero before this fix).
- Class contrasts hold the **price sign fixed** (LB vs SC, SB vs LU); A2 transitions hold the current class fixed.
- FLAT (measured zero) and MISSING (uncomputable) are separate.
- Lot sizes, wall edges (11 call / 13 put sessions at the vendor's strike-listing edge), and 2025-10-21's short session are flagged.
- D2 (OI at the wall strike) was missing from the first run and built afterwards: 79 legs, one query per approach leg.

## Ledger (full run)

3,614 testable cells; 403 intervals exclude zero against 181 expected by chance at 5 %. Cells overlap heavily, so the ratio is not a test.

## Candidate 1: futures OI change and the next session (strongest)

**Rising futures OI during a move, up or down, is followed by a weaker next session than falling OI.** LB vs SC (up-moves) and SB vs LU (down-moves) are both negative; pooled as the sign of dOI alone:

| slice (F = series 1+2+3) | effect, next-session return (bp) | week-block 95 % CI |
|---|---|---|
| day level, all | −46.1 | [−66.7, −25.7] |
| day level, no futures-expiry days | −39.1 | [−62.8, −16.8] |
| day level, Feb–Mar 2026 removed | −36.4 | [−58.1, −15.8] |
| 60-min windows, no-expiry | −30.1 | [−46.4, −14.0] |
| 60-min strong windows, no-expiry | −90.1 | [−134.5, −45.4] |

Robustness seen in-sample: week-block intervals match session intervals (no serial-correlation inflation); negative in 11 of 12 calendar months (June 2025 +10); negative in all three terciles of trailing 20-session realised volatility and of trailing 20-session return (both from data to the prior close only); not explained by same-day move size; present on F1 (front contract) though weaker at day level (−27 bp). March 2026 is the largest month (−161 bp) but not the source. The no-expiry subset rules out the roll jump in the series-1 price.

Caveats: chosen from many cuts, so the size is overstated; the effect is large for public information; it is the opposite of the textbook build-up reading.

## Candidate 2: OI at the put-wall strike (thin)

Intraday approaches (from 09:45:59) to the prior-close put wall: rising OI at that strike in the 30 minutes before the approach went with a break on 57–60 % of approaches, falling OI on 0 %. F1 split: 14 vs 10 approaches, difference +0.57, CI [+0.30, +0.83]. Open approaches (before 09:45:59, about half of all approaches) show no difference. Call walls: too few. Cannot tell writers from buyers.

## Dropped: basis against its usual level (practitioner's 11-16 claim)

Below-norm basis went with a wider next-day range, but only in Oct 2025–Mar 2026; nothing in Apr–Sep 2025; deviation drifts with date (ρ +0.11 to +0.22). With Feb–Mar 2026 removed, or within terciles of trailing realised volatility, it disappears. Read as volatility regime, not information in the basis.

## Not useful

C1 "large move days are followed by wider ranges" is volatility clustering. Walls more than 2 % from spot are almost never reached.

## Regimes (operator question, 2026-11-19)

Regimes read off a chart are hindsight. Any regime used in a test must come from trailing data known on the day (e.g. trailing realised volatility, trailing return, position in trailing range), and candidates are judged with that lagging label so the cost of lag at a range break is inside the result. "Does OI warn of a range break" is a candidate in its own right.

## Next

Pre-register Candidate 1 for one test on unseen data. The validated Fyers futures table (`futoi_fyers_oi_validation_2026-11-18.md`) supports F (all three series) through 2026-08 and F1 through 2026-10.
