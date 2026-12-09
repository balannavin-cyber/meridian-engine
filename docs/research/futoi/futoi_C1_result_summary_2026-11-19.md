# C1 result: NOT CONFIRMED (2026-11-19)

Source of record on the box: `docs/research/futoi/c1/futoi_C1_result_2026-11-19.md` (commit `ba505cf` holds the pre-registration and the hashed exports; result files uncommitted at time of writing; `c1/SHA256SUMS` 9 entries, 0 failures). Pre-registration: `futoi_C1_oi_sign_prereg_2026-11-19.md` v3 (project draft at `claude/futoi/futoi_C1_oi_sign_prereg_DRAFT_2026-11-19.md`).

## Claim tested

On a session where total NIFTY futures OI (series 1+2+3) rises close to close, the next session's return is lower than on a session where it falls. Atlas candidate 1; design period (2025-04..2026-03) estimate −39.1 bp (no-expiry, week-block CI [−62.8, −16.8]).

## Result (test period 2026-04-02..2026-08-24, Fyers futures, one look)

| quantity | value |
|---|---|
| sessions used | 90 (45 dF>0, 45 dF<0); 10 excluded (expiry and session after 9, d+1 missing 1) |
| E | **−7.2 bp** (−17.7 NIFTY points) |
| week-block bootstrap 5th / 95th percentile | −36.0 / +27.5 bp (22 weeks, 10,000 resamples) |
| verdict | **NOT CONFIRMED (underpowered against −20 bp)** |
| E ÷ design mean absolute daily return (65.4 bp) | −0.11 |

## Reading

- Same sign as in-sample, but about a fifth of the size, and the interval comfortably includes zero.
- The in-sample size (−39 bp) lies below the test's 5th percentile (−36 bp): the large effect found in the atlas did not reproduce. Most likely selection inflation from the many atlas cuts.
- Near-contract read (F1, through 2026-10-27, no verdict): **+7.9 bp**, opposite sign, [−18.0, +40.7].
- Regime read uninformative: against design-period cut points, the test period sits almost entirely in the high-volatility tercile (T3 77 of 81 sessions, T1 none). Apr–Aug 2026 was a higher-volatility regime than the design year.

## Recorded exposures and limits

- Before hashing, 11 raw test sessions (2026-04-01..04-20) were seen in chat; nothing computed or changed.
- K4's planted half is an arithmetic identity (cannot fail for a data reason); its output printed the observed E before `--score`. Nothing changed after; K4 not modified.
- Design-period tercile cuts: atlas values used; independent recomputation differs slightly (one session present in one extraction, absent in the other).
- 2026-04..2026-08 (F) and to 2026-10 (F1) of the futures holdout are now spent for this claim.

## Status for the lane

C1: **closed on this test** (not confirmed). Reopens only on a substantially longer unseen sample, e.g. a year of live-captured futures OI, under its own pre-registration. Remaining candidates from the atlas: intraday put-wall OI (D2, ~24 approaches, watch item); "does OI warn of a range break" (unexplored).
