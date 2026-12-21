# MERIDIAN TRADE experiment register — addendum 91 (Mon 21 Dec 2026, 08:52 IST, read from the clock)

**OPEN-1X: built, not yet run. Nothing of the old prices has been read.**

- Layout probe run by the operator at 08:46 IST (columns; one day's counts and clock labels; no price). It showed: bar labels are the Indian clock at second 59 written as +00:00; the index bars start before 09:15 and run past 15:30; NIFTY had 11 expiries listed on the probe day and SENSEX 9.
- Code: `run_open1x.py` v1; test 4 cells, 21 planted faults.
- **The parity test that matters:** fed the test world's prices through the old-data path, with the allowance that world's quotes imply, the code picks the baseline's own strikes and returns the baseline's own results to the rupee. So any difference on the real data comes from the data and the allowance, not from a second implementation of the trade.

## Choices the frozen text leaves to the build, made before any read

1. A made quote is the close less and plus the allowance, but never wider than the baseline's usable-quote rule allows at that price (0.20, or 5 % of the price), and its bid is at least one tick. A real quote the baseline would have traded on could not be wider.
2. The allowance is the 75th percentile over both legs of every baseline position, at its entry and at its exit, per index, rounded up to a tick. The baseline's own one tick a leg and its charges are then applied by the baseline's code.
3. The option's stop time on expiry day is 15:30 (the stored stop table has no rows this far back).
4. The front expiry of a day is the nearest expiry on or after it among the series that have a bar in the six minutes to 10:00.
5. Entry may slip to the next priced checkpoint up to 10:30, as in the baseline; the strikes are those picked at 10:00.
6. The check "at least 100 positions were built" is a floor against an empty run and nothing more.

The expectations are those of the frozen text, section 8.
