# SENSEX open-interest integrity audit — addendum 2: the Fyers repair source (15 Dec 2026)

**Written:** 15 Dec 2026, 10:55 IST (engine lane, S110). Adds to the audit record and addendum 1. No reserved day was read.

## Pull and load (operator, Local PC)

- Pull 08:34–08:37 IST with `fyers_pull_repair_1116.py` (a wrapper that sets the window, the look-ahead and the output folder of the unchanged `fyers_pull_chain_1m.py`). SENSEX, days 16–19 Nov, one-minute bars with open interest.

| Expiry | Contracts listed | With data | Rows | OI null | Errors |
|---|---|---|---|---|---|
| 2026-11-19 | 500 | 304 | 377,136 | 0 | 0 |
| 2026-11-26 | 528 | 284 | 288,994 | 0 | 0 |

- Load 08:59 IST with `fyers_load_repair_1116.py` (wrapper of the unchanged `fyers_load_chain_1m.py`, role `fyers_loader`): 666,130 rows; `public.fyers_chain_bars_1m` 33,427,042 → 34,093,172.
- First pull attempt failed with no data written: the look-ahead of 45 days asked the API for a future date. Fixed by a 20-day look-ahead in the wrapper.

## Gate 1 (fixed before the result): FAILED

Rule: on good snapshots, in all 8 day-and-expiry groups, median Dhan ÷ Fyers ratio 1 and at least 95 % of legs with a Fyers bar within 1 % of Dhan.

| Day | 19 Nov expiry within 1 % | 26 Nov expiry within 1 % |
|---|---|---|
| 16 Nov | 83.0 % | 66.7 % |
| 17 Nov | 80.5 % | 69.5 % |
| 18 Nov | 62.0 % (good and stale mixed, see below) | 71.5 % |
| 19 Nov | 79.8 % | 73.0 % |

Median ratio 1.0000 in all eight good groups. On stale snapshots 6–9 % (front) and 18–25 % (back) within 1 %. **The gate stands failed. It was a round number set without deriving how far open interest moves between two readings a minute apart; it is recorded as mis-specified and was not loosened.** The statement also failed to separate stale from good on 18 Nov, front expiry (it classified by timestamp; the replacement classifies by run).

## Gate 2 (stated before it was run; approved by the operator running it): PASSED

Rule: on good snapshots, the error of a Fyers fill (last finished one-minute bar before the snapshot) must be smaller than the error of a carry-forward fill (same leg, previous good Dhan snapshot) in all 8 groups. Error = total absolute difference ÷ total open interest. Otherwise the repair is carry-forward.

| Expiry | Day | Stale runs | Good runs | Legs | Fyers 1 min | Fyers 3 min | Carry forward | Previous day |
|---|---|---|---|---|---|---|---|---|
| 19 Nov | 16 Nov | 22 | 55 | 13,165 | 0.176 % | 1.000 % | 2.652 % | 40.493 % |
| 19 Nov | 17 Nov | 23 | 54 | 12,812 | 0.344 % | 1.482 % | 3.155 % | 40.036 % |
| 19 Nov | 18 Nov | 19 | 58 | 15,123 | 0.320 % | 1.693 % | 3.525 % | 52.183 % |
| 19 Nov | 19 Nov | 17 | 60 | 15,557 | 0.699 % | 2.513 % | 5.059 % | 61.561 % |
| 26 Nov | 16 Nov | 22 | 55 | 10,124 | 0.651 % | 0.918 % | 1.017 % | 16.844 % |
| 26 Nov | 17 Nov | 28 | 49 | 8,717 | 0.473 % | 0.986 % | 1.836 % | 27.147 % |
| 26 Nov | 18 Nov | 15 | 62 | 13,020 | 0.377 % | 0.808 % | 1.165 % | 18.755 % |
| 26 Nov | 19 Nov | 21 | 56 | 11,074 | 0.666 % | 1.443 % | 2.725 % | 29.554 % |

- Stale-run counts equal the morning's count in all 8 groups (22, 23, 19, 17 and 22, 28, 15, 21).
- Fyers at one minute is smaller than carry-forward in 8 of 8. **Fyers is the repair source.**
- The one-minute bar is closer than the three-minute-older bar in 8 of 8, so the two vendors' figures are aligned in time to within about a minute.
- "Previous day" is what a stale snapshot carries: 17 % to 62 % wrong by this measure.

## Limits

- The errors are measured on legs that have a Fyers bar earlier the same day, a three-minute-older bar and a previous good snapshot. Legs with no trade so far that day have no Fyers bar; their open interest cannot have changed, so the stored figure is kept for them.
- Carry-forward was measured one good snapshot back; inside a run of consecutive stale snapshots it would be older and worse.
