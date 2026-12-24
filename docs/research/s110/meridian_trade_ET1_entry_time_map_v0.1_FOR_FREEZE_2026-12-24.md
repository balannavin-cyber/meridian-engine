<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_ET1_entry_time_map_v0.1_FOR_FREEZE_2026-12-24.md -->

# ET-1: the entry-time map. The same spread sold at every checkpoint of the day. v0.1 FOR FREEZE

Engine lane, Thu 24 Dec 2026, 13:43 IST (clock read). Asked for by the operator at 12:03 IST: "why are we stuck to 10am, why not 9:55 or 10:35 or any other time." **Not frozen until the operator writes "freeze". Built and tested; not run.**

**Exploratory, and a map, not a test of a rule.** The thirteen used weeks. It reads files only: the chain store (`runtime/chain_store/`, access addenda 32 and 33) and the stored quote paths (for one check). No database, no reserved day. It authorises no trade and changes no rule or result.

## 1. Why

Every replay since 13 December has sold at 10:00. That time came from the first experiment's rules and stayed because the stored files held one entry a day. It was never a finding. Two things are not known:

1. **How much of any result is the clock.** A sale made half an hour later has other strikes, another credit and another stop line. Arms have been compared that differ by 10,000 to 20,000 rupees without knowing how far one arm moves when only the clock moves.
2. **Whether the time matters at all, or only what the index has done by then.** At 10:00 the first 45 minutes are known; at 10:30 the first 75 minutes; later, most of the day's range.

## 2. What is done

On every session before expiry day, at **every stored checkpoint from 09:20 to 15:00** (69 a day), on **both sides**, one sale is made: the stored positions' own spread, chosen from that checkpoint's quotes alone (short strike nearest 0.30 delta, long leg about 1 % of the index further out; a usable quote on both legs and a credit above zero). It is priced at that checkpoint's quotes with the usual slippage and costs.

Each sale **stands alone** and is managed as MP-1's ONE-H50 position: closed when its price to close is at or under half its credit, at the 2 x stop, or at 13:30 on expiry day. There is no book here: sales are not chained and are not limited to one a side. About 6,300 sales an index.

Where no spread can be sold at a checkpoint, or a sale cannot be closed from the stored quotes, it is left out and counted.

## 3. What is read

**By the clock.** For each of the 69 start times: sales, rupees, rupees a sale, share stopped, share harvested; and against the 10:00 sale **of the same day and side**: the mean difference and the share that did better.

**The clock's own swing.** The total of each start time is what a book that sold every day at that time would have made. Reported: the place of 10:00 among the 69, the best and the worst start time, and the range holding the middle half.

**By half hour**, with puts and calls apart.

**By what the index had done when the sale was made**, all start times together:

| State | Measured as |
|---|---|
| Moved since the open | The index now against the day's first stored point, in day's moves; above zero is away from the sold strike (up for puts, down for calls). Five bands: under -0.5, -0.5 to -0.25, -0.25 to 0.25, 0.25 to 0.5, 0.5 and over |
| Back from the day's extreme | Puts: below the day's high so far. Calls: above the day's low so far. In day's moves. Four bands: under 0.25, 0.25 to 0.5, 0.5 to 1, 1 and over |
| Back from the week's extreme | The same, from the first stored point of the expiry week |
| First 45 minutes | The 10:00 point against the day's first: WITH the side or AGAINST it. Sales from 10:00 only |
| First 75 minutes | The 10:30 point against the day's first. Sales from 10:30 only |
| Previous close | The index now against the previous stored session's last point: WITH or AGAINST |
| Sessions left | 4, 3, 2, 1 |

A day's move is MP-1's: the sold leg's own implied volatility at the checkpoint, times the square root of 1/252.

**The unit is the day.** Sales at neighbouring checkpoints of one day are nearly the same trade. Every group shows, beside its sales, the number of days it draws on and on how many of them its sales made money in total.

## 4. Checks the run makes on itself

- All thirteen weeks of each index are on file.
- **The map's sale at each stored position's own entry checkpoint is that stored position, to the rupee** (same strikes, same close, same result under the same management).
- Every sale lies in the hours and before expiry day. Every checkpoint and side is either a sale or counted as left out. None is sold twice.

If any fails, the run says its tables are not to be used.

## 5. Expectations, written before any figure

1. The check at the stored entries holds on both indices.
2. **The clock alone moves the total a great deal.** On each index the 69 start times span more than 20,000 rupees from worst to best, and the nine start times from 09:55 to 10:35 span more than 5,000.
3. 10:00 is nothing special: on at least one index its place lies in the middle half (18 to 52 of 69).
4. Sales made from 13:00 are stopped less often than sales made before 10:30, on both indices.
5. Sales made after the index has moved **away** from the sold strike since the open (0.25 day's moves or more) are stopped less often than sales made after it has moved **toward** it (0.25 or more), on both indices.
6. Sales made within 0.25 of the **week's** extreme are stopped no more often than sales made 0.5 or more back from it, on both indices. (MP-1P found this at 10:00.)
7. WITH does better a sale than AGAINST on both indices, for the first 45 minutes and for the previous close.
8. **What the index has done matters more than the time.** On both indices, the gap in rupees a sale between the two groups of expectation 5 is larger than the gap between the best and the worst half-hour.

Expectations 5 to 7 restate, across all start times, things first seen at 10:00 on these same weeks. If they hold only at 10:00 they were accidents of the clock; that is what this map can show.

## 6. Limits

Thirteen weeks, 46 selling days an index; the two indices share market days, so their agreement is weaker evidence than two separate samples. The states are read from the index alone: the store holds quotes, not open interest, tape or futures, so no positioning reading enters here. The sales stand alone; no margin is computed and the totals are not a book's result. The weeks are used ones, and expectations 5 to 7 were formed on them. The index is seen every five minutes. Nothing here can show that a rule would have made money; it shows where to look and what not to trust.

## 7. What follows

If the clock's swing is as large as expected, every later rule is scored across all start times and not at one. If the states separate on both indices where the clock does not, the entry becomes a state (direction not against the side, the first candle closed) and the clock is dropped. The same map can be repeated on the year 1 Apr 2025 to 30 Mar 2026 once its paths are stored.
