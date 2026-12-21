<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum107.md -->

# MERIDIAN TRADE experiment register — addendum 107 (Mon 21 Dec 2026, 18:45 IST, read from the clock)

**READ-2 stage 2, the atlas, for the thirteen weeks: built and tested. Not run. Discovery; it gives no verdict.**

Covered by the operator's freeze of 16:04 IST (design text sha256 `6944eb755d2cadd02a59e79c998fc9981be92b952197804b5cbab408e1302f75`); the operator said "Lets go" for this stage after the stage 1 rerun.

## 1. What it does

It takes the two stage 1 tables of addendum 106 (it refuses any other file, by hash), reads the index's one-minute path for the same window, and joins to every row what the index did next. Then for each reading it asks: when this reading was high for that time of day, against when it was low, what was different about what came next.

| Piece | Choice |
|---|---|
| Script | `run_read2_stage2.py`, version `READ2-S2-v1`; test `tests/test_read2_stage2.py` (4 cells, 45 planted faults) |
| Readings | 69, in seven families: price 12, gamma 10, largest open-interest strikes 11, Board 13, premium 9, futures 10, breadth 4 |
| Horizons | next 30 minutes, next 60 minutes, to 15:10 that day, to 15:10 next session, to 13:30 on the expiry day |
| Unit | the previous official VIX close turned into a one-session move (stage 1), scaled by the square root of the session minutes in the horizon |
| Outcomes | how far: largest move either way, up, down; which levels: wall and largest open-interest strike touched or closed beyond, closer to the pin, back through the open or the starting point; which way: signed move, and move in the direction of the last 30 minutes |
| Grading | fifths of the reading among rows at the same time of day on the same index; the outcome is measured against the mean for that time of day. A time of day with under 10 rows is left out |
| D | mean outcome in the top fifth less the bottom fifth |
| Stable | same sign of D in all four quarters (two indices, two halves of the weeks), each fifth holding at least 20 rows from at least 5 days |
| Chance count | 69 readings by 19 primary outcomes named in the code before the run = 1,311 cells. Whole days of outcomes are dealt among the days 200 times, the same deal on both indices, seed 20261221 |
| Per cell | for every stable primary cell, the number of deals that gave that same cell a weakest-quarter D at least as large |

## 2. Build choices and what the dry runs showed

1. **By chance about one cell in eight is stable.** Four quarters agreeing in sign is 2 in 16. So a list of stable cells is not a list of findings. The report leads with the count against the deals and gives each cell its own deal count.
2. **A dry run on random walks, full size (63 days, both indices, random readings): 161 stable cells against a dealt median of 166; 6 cells no deal matched, against a median of 6 for a single deal.** Noise reads as noise. Run time about one minute.
3. **Some cells are geometry, not market.** On the random walk, "distance from the open" against "back through the open" gave D near -0.4 in every quarter. The same holds for any distance-to-level reading against that level being reached. These cells are read only against what a random walk gives; they are not counted as market findings.
4. The deal is an ordinary shuffle. A deal in which no day keeps its own outcomes was tried and dropped: it biased the count.
5. Rows whose next session or expiry lies past the window end get no outcome at that horizon. No reserved day is read (access addendum 27).
6. NIFTY futures open interest drifts up within the day (addendum 106). Grading within the same time of day removes the usual drift; SENSEX is shown beside NIFTY in every cell.

## 3. Limits, stated before the run

- **Thirteen weeks only, 63 sessions an index.** The unit of evidence is the day. The year (Apr 2025 to Mar 2026) is not built yet. The Board family has 34 sessions.
- Tape is not read.
- This is the discovery period. Whatever it shows is a candidate for the read written at stage 3 and scored once on the hold-out (25 May to 21 Aug 2026). Nothing here is tradable evidence.

## 4. Expectations, written before the run

| # | Expectation |
|---|---|
| 1 | The observed count of stable primary cells is above the 95th of the deals |
| 2 | Most cells that no deal matches are "how far" cells: range so far, realised volatility, expected move and VIX against the range to come, positive |
| 3 | Gamma level (`g_rs`) against the range to come: negative on NIFTY, but not stable in all four quarters (OPEN-1G was mixed) |
| 4 | "Which way" cells (signed move, continuation): no more unmatched cells than a single deal gives |
| 5 | Distance-to-wall against wall broken: strongly negative, stable, and geometry (choice 3) |
| 6 | Breadth: no unmatched cell |
| 7 | Futures 30-minute open-interest change against continuation: weak or not stable |
| 8 | Run time under 10 minutes; peak memory under 400 MB |

## 5. What leaves the box

The printed report: D values in units, shares, counts. No index level, strike or price. The atlas file stays in `runtime/read2/`.
