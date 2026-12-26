<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-16_addendum23.md -->
# MERIDIAN TRADE experiment register: addendum 23

Engine lane, S110. Written Wed 16 Dec 2026, 13:22 IST. Records EXPLORE-1 (discovery mode, consultant ruling C2).

## EXPLORE-1: expiry price paths against the movement priced

**Status: exploratory.** No pass line, no trading rule, no option P&L. Run once on the production box, 16 Dec 2026 13:21 IST, commit `0c88796` (PR #62), script `docs/research/s110/explore1/explore1_expiry_paths.py`, self-test 8 of 8 on Local and the box. Input: the pin study's 12-month run file (hash matched), April 2025 to March 2026, 53 expiries an index. Log: `~/explore1_20261216_0751.log` (UTC stamp).

**Measure.** VR = realised variance from the observation to 15:15 on expiry day, divided by the variance the at-the-money volatility implied for the same span. Below 1: less movement followed than was priced. M = the largest excursion in implied one-sigma units.

**Rule for calling something a lead, stated before the read:** same sign on both indices, at two or more observation points, with thirds that step in order. On random data this table throws up correlations of 0.4 to 0.6.

## What it showed

**1. The seller's raw material is there, thin and skewed.** From one and two sessions before expiry, about three expiries in four had VR below 1 on both indices.

| Observation | NIFTY VR mean / median / share below 1 | SENSEX VR mean / median / share below 1 |
|---|---|---|
| Two sessions before, 10:00 | 0.83 / 0.67 / 0.74 | 1.00 / 0.64 / 0.74 |
| One session before, 10:00 | 0.86 / 0.70 / 0.77 | 0.82 / 0.76 / 0.78 |
| One session before, 14:15 | 0.89 / 0.66 / 0.77 | 0.80 / 0.61 / 0.78 |
| Expiry day, 10:00 | 0.88 / 0.67 / 0.75 | 0.90 / 0.69 / 0.62 |
| Expiry day, 13:15 | 1.57 / 0.74 / 0.57 | 1.03 / 0.75 / 0.69 |
| Expiry day, 14:15 | 1.93 / 0.77 / 0.62 | 1.20 / 0.75 / 0.60 |

The mean sits well above the median everywhere: a minority of expiries carry most of the movement.

**2. The last hour of expiry day is where the tail lives.** By part of the session (VR mean / median): NIFTY 09:30–11:00 1.16 / 0.92; 11:00–13:15 0.70 / 0.47; 13:15–14:15 0.96 / 0.49; 14:15–15:15 1.93 / 0.77. SENSEX 1.32 / 0.93; 0.77 / 0.62; 0.76 / 0.59; 1.21 / 0.75. From 14:15 a NIFTY excursion of 1.5 or more followed on 25 % of expiries (SENSEX 8 %). Caution: implied variance is spread evenly over the clock here and the market knows the open and close are busier, so the midday figure is not by itself a mispricing.

**3. Lead A, price-only: recent movement against implied carries forward.** The rank correlation of recent VR (the previous eight runs) with the VR that followed was positive in all 12 cells (NIFTY +0.01 to +0.58, SENSEX +0.11 to +0.41). Strongest where a carry decision is made, one session before expiry at 14:15, NIFTY: by thirds of recent VR, following VR mean 0.52 / 0.70 / 1.45 and large-excursion share 0 / 0.05 / 0.35. SENSEX at the same point: 0.82 / 0.52 / 1.07 and 0.12 / 0.12 / 0.18 (not in order). Meets the stated rule on SENSEX; on NIFTY one strong point and five near zero.

**4. Lead B, weaker: late on expiry day, leaving the pin warns.** At 13:15 and 14:15 on expiry day, "spot has been approaching the pin over the last hour" correlated negatively with what followed in all eight cells (−0.14 to −0.39; three at 0.28 or more). And the index ended on the pin's side of its 14:15 level on 0.40 of expiries on both indices (42 of 105 together, about two standard errors below 0.50): no attraction, if anything continuation away. This may be plain momentum; it has not been separated from it.

**5. Graded pin strength still shows nothing.** Nearness to the pin, lead, concentration, time held and distance to the nearest wall gave no consistent sign across the indices, and the count of pin conditions met (0 to 3) showed no ordered step, including in the last two hours. This answers the fault in PIN-1 (a label, an early observation, the end point only): with graded readings, late observations and the path, the answer is the same.

**6. Volatility level:** on NIFTY a higher at-the-money volatility went with lower VR at every observation (−0.06 to −0.23, none large); SENSEX mixed.

## Limits

About 110 correlation cells were read; some will look strong by chance. No option quotes: none of this is spread P&L. The 12-month history is used. Any carry into evaluation is a new frozen text, with the May to November history as a later-period replication and the quote-backed weeks for economics.
