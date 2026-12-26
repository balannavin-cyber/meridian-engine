# H-1 Premium Harvesting Study: design v0.1, for review and freeze

Engine lane, Sat 12 Dec 2026, 20:00 IST. Replay only. No live dependency, no database write, no order. Nothing here is run until the operator freezes this text.

## 1. The questions

| # | Question | Can this study answer it |
|---|---|---|
| A | For a defined-risk short-premium position opened by a fixed rule, how did its closing cost move through the session: best point, worst point, and where it ended? | Yes, at quoted prices |
| B | Would a rule fixed in advance for harvesting have done better than simply holding, on the same positions, after costs? | Yes, historically |
| C | Will such a rule make money in future? | No. Not claimed, not implied |

The first milestone is a reproducible comparison of holding against harvesting that shows the trade-offs. It is not a best-case figure.

## 2. Data and eligible days

- Source: `option_chain_snapshots`, front expiry, 5-minute grid, bid and ask per strike. Read-only, through the same replay reader proven on 12 Dec (prices match the chain on 1,520 of 1,520 cycles; rows stored 6 to 19 seconds after their grid point).
- Window: NIFTY 24 Aug to 26 Nov 2026; SENSEX 24 Aug to 30 Nov 2026.
- Never used: any Q1-R reserved index-day (refused in code before a read); 21 Oct (no capture).
- The exact list of eligible index-days is produced by a count-only read at freeze and written into the frozen text. No figure is quoted from memory here.

## 3. Design days and held-out days

Split by calendar, fixed now, before any study run:

- **Design set:** 24 Aug to 30 Sep, plus the ten index-days already seen on 12 Dec (19, 20, 23, 25, 26 Nov, both indices). Used to build and debug the code and to write the predictions in section 10.
- **Held-out set:** 1 Oct to the end of the window, minus the seen days. Run once, after code, rules and predictions are frozen. Whatever it shows stands. No rule or number is changed after that run and re-reported as the result.

## 4. Positions (phase 1: opened and closed inside one session)

Chosen from the entry run only, by rule. Entry is the first grid point at or after 09:20 where every leg has a usable quote (the frozen usable-quote rule); if none by 09:45 the index-day is skipped and counted.

| Structure | Legs (1 lot each) |
|---|---|
| Call credit spread | Short the call at the lowest listed strike at or above spot x (1 + d); long the call at the lowest listed strike at or above spot x (1 + d + w) |
| Put credit spread | The mirror: short put at the highest listed strike at or below spot x (1 - d); long put at the highest listed strike at or below spot x (1 - d - w) |
| Iron condor | Both spreads together, same d and w |

- Distance d is run at three declared values: 0.5 %, 1.0 %, 1.5 %. Width w is 1.0 %. All three are reported; none is selected as "the" result. Reason for the scale: these are multiples of the index's ordinary daily range, set before measuring, not round numbers fitted to an outcome.
- Call and put sides are always both run (a rule that is only tested on one side hides a direction fault).
- Phase 2, later and separately frozen: positions held across sessions and into expiry, with settlement accounting. Not in this study.

## 5. Prices, costs and units

- **Open:** sell the short leg at its bid, buy the long leg at its ask. **Close:** buy back the short at its ask, sell the long at its bid. The mid is stored for reference and is never reported as a result.
- Three execution assumptions, reported side by side: quoted prices; quoted prices worse by one tick (0.05) on every leg, each way; quoted prices worse by two ticks.
- **Costs:** from the versioned tables (brokerage per order per leg, STT on the sell side, exchange charge, SEBI, stamp on the buy side, GST), by exchange and by date. The NSE investor-protection charge is disputed between two sources and is checked against a contract note before any after-cost figure is shown.
- **Units:** premium points per unit; rupees = points x lot size for that expiry (NIFTY 65; SENSEX 20 for these expiries). Long legs count +, short legs count -. Every figure states which.
- **Risk base:** maximum loss = width between strikes minus the credit received, in the same units. Results are shown as a share of that, so structures of different size can be compared.

## 6. Management policies (the comparison)

Each policy is applied to the same positions. Each decision at cycle T uses only rows with cycle time at or before T.

| Policy | Rule |
|---|---|
| P1 Hold | Close at the 15:20 grid point |
| P2 Harvest | Close at the first cycle where the gain at closing prices, before costs, is at least h of the credit received; otherwise as P1. h is run at 25 %, 50 %, 75 %; all reported |
| P3 Staged | Two lots: one at entry, one at the 10:20 grid point by the same strike rule on the 10:20 run. P2 at 50 % applied to each lot separately |
| P4 Harvest and redeploy | P2 at 50 %; after a harvest, open one new position by the entry rule at the first grid point at least 30 minutes later, not after 14:00, at most once a day; otherwise stay flat |

Not in v0.1, stated so it is not assumed: stop-loss rules, adjustments, rolling, and any rule that uses MERIDIAN's positioning reads (pin, walls, tape). Those are the next study, after this baseline exists.

## 7. Missing prices

- A cycle where any leg has no usable quote: no action is taken on that cycle, and it is counted.
- If the position cannot be closed at 15:20, it is closed at the next cycle with usable quotes on every leg; if there is none before the session ends, the position is reported as "not closable at quotes" and counted apart. Nothing is filled, carried or interpolated.

## 8. Controls against hindsight

- The simulator is a pure function of rows up to T, with the same prefix test used for SC-3: results for cycles 1 to n are identical whether or not later cycles exist.
- Best and worst excursions are reported as descriptions only. No policy may use them.
- Every rule has a test with a deliberate defect that must be caught, including one that reads a later cycle.
- Any cell showing more than 70 % of positions winning is treated as a defect report first: the chance of it under a fair coin is computed and shown beside it.

## 9. What is reported

- Per index, per structure, per d, per policy, per execution assumption: number of positions; median, quartiles, best and worst outcome as a share of maximum loss, and in rupees per lot after costs; share closed by harvest; time in the position.
- Paired comparison: for each position, policy outcome minus P1 outcome; the median difference with a bootstrap interval.
- Split by days to expiry (0, 1, 2 to 4, 5 or more) and by index. No pooled headline win rate.
- Excursions: how far the closing cost moved in favour and against, and when.
- Counts of skipped days, cycles without action, and positions not closable.

## 10. Predictions (written after the design run, before the held-out run)

To be filled at freeze from the design set only, as ranges, for: share of positions harvested at 50 %; median paired difference P2 minus P1; share of index-days skipped. A held-out result outside a range is reported as a miss; the range is not moved.

## 11. What this study cannot show

- Fills. Quotes are indicative, there is no depth, and a spread quoted as closable is a hypothetical.
- Anything between 5-minute grid points.
- Behaviour outside these three months and this market regime; roughly 13 weekly cycles per index is a small sample.
- Capital efficiency: margin is not modelled.
- Overnight and expiry-settlement outcomes (phase 2).

## 12. Engineering, all offline

| Piece | Note |
|---|---|
| Side-priced open and close value | Pure function beside the SC-3 module; tests and mutants |
| Cost calculation from the tables | Pure function; rates passed in, none hard-coded |
| Policy simulator | Pure; prefix test; one implementation for all policies |
| Batch runner | Read-only through `bin/roq.sh`; refuses reserved days; writes local files only; under `ulimit -v`; outside market hours |
| Independent check | A sample of positions recomputed by separate code, as done for SC-3 |

## 13. Rulings wanted before freeze

1. Distances 0.5 / 1.0 / 1.5 % and width 1.0 %: accept, or name others.
2. Harvest thresholds 25 / 50 / 75 % of credit: accept, or name others.
3. P3 and P4 as defined: accept, change, or drop from v0.1.
4. Flat time 15:20: accept, or name another.
5. No stop-loss in v0.1: accept, or add one fixed rule.
6. The calendar split in section 3.
7. The work slot: this is a third active increment beside build 1's switch-on. The operator overrode the two-increment limit for build 1; the same word is needed here, or one item is parked.
