<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_MP1P_pullback_v0.1_FOR_FREEZE_2026-12-24.md -->

# MP-1P: the managed position again, with the next sale made on a pull-back. v0.1 FOR FREEZE

Engine lane, Thu 24 Dec 2026, written 09:42 IST (clock read). Asked for by the operator at 09:32 IST: "the first hing I would do is re-run the experiment with just this. Dont add more complication." **Not frozen until the operator writes "freeze". Built and tested; not run.**

**Exploratory.** The thirteen used weeks and the same 184 stored positions as MP-1. It reads files only: the stored quote paths (`runtime/s1/S1-paths-<INDEX>.json`) and the margin lane's margin by day. No database, no reserved day. It authorises no trade and changes no existing rule or result.

## 1. Why

MP-1 (register addendum 114) sold a side again at 10:00 on the day after it was emptied, wherever the index stood. Two things showed in its tables. Selling a side again after it had been **stopped** lost about 25,000 rupees on each index. Selling a side again after a **harvest** earned on NIFTY and lost on SENSEX. Operator, 24 Dec 09:21 IST: "that points to entries at the wrong time not to do with the strike. We probably are rollng when the market top (at that point in time) and holding on for dear life, we should be ading on a pull back shouldnt we?"

No test so far has made an entry by where the index stood in its move. This one does, and changes nothing else.

## 2. Question

If a winning side is sold again only after the index has pulled back, and not at the top of its move, what do the same thirteen weeks give?

## 3. The arms

Every arm is MP-1's ONE-H50 in all else: the stored 0.30-delta positions as they are (strikes, 10:00 entries, one lot, quotes, costs), one position a side at a time, a position closed when its price to close is at or under half its credit, the 2 x stop, the 13:30 close on expiry day.

| Arm | Rule |
|---|---|
| ONE-H50 | MP-1's arm, unchanged. The reference: it must reproduce MP-1's own figures |
| PB | A side emptied by a **harvest** is sold again only on a pull-back (section 4) |
| NS | A side that was **stopped** is not sold again on that expiry |
| PB-NS | Both |

PB is the one change asked for. NS is shown beside it because MP-1's largest loss came from the sale after a stop, and a pull-back rule cannot speak to that case: after a stop the index has moved against the side, which is a fall through the position, not a pull-back in its favour. In PB alone, the sale after a stop is made as in MP-1.

## 4. The pull-back

Judged at a day's 10:00 entry, for a side whose last position was harvested.

| Term | Definition |
|---|---|
| The move's best point | Puts: the highest stored index point from the entry of the last position held on that side up to this entry. Calls: the lowest |
| Pulled back by | Puts: the best point less the index now. Calls: the index now less the best point. As a share of the index now |
| A day's move | As in MP-1: this sale's own sold leg's implied volatility at this entry, times the square root of 1/252 |
| **Pull-back** | Pulled back by, divided by a day's move |

- **The rule:** the sale is made only if the pull-back is **0.5 or more**. The figure is fixed here, before any result.
- A sale that is declined leaves the side empty. The next day's 10:00 sale is judged in the same way, against the same last-held position.
- Where the day's move cannot be formed, the pull-back cannot be judged and the sale is not made.
- The first sale of a week on each side is made as in MP-1.

**What this run can and cannot do.** The stored files hold one entry a day, at 10:00, at that day's strikes. So "on a pull-back" here means "at 10:00, and only if the index has pulled back". A sale at the moment of the pull-back, at strikes chosen then, needs the database and is a separate run.

## 5. What is reported

Per index, and for both together:

1. **The answer:** for each arm, rupees after costs; positions, wins, and how each ended; the worst expiry week and the largest fall from a peak; peak margin, mean margin on days in the market; rupees for each lakh of margin for one day. Margin as in MP-1.
2. Puts and calls apart.
3. By expiry week.
4. The sales by what came before them on that side: first of the week, after a harvest, after a stop.
5. **Where the index stood when a winning side was sold again** (description, on the reference arm's sales after a harvest): the sales by pull-back, under 0.25 ("at the extreme"), 0.25 to 0.50, 0.50 to 1.00, 1.00 and over, and those that could not be judged: how many, rupees, wins, stopped.
6. The sales each rule did not make, with what each made on its own under the same management.

## 6. Checks the run makes on itself

The reference arm is MP-1's ONE-H50 position for position, and its totals equal the record (NIFTY puts -9,617, calls 2,265, 72 positions; SENSEX puts -14,142, calls -14,262, 70 positions: the MP-1 log of 23 Dec). No arm ever holds two positions of a side. No sale follows a stop under NS. Every sale after a harvest under PB stood at or beyond the line. 92 positions an index. Every held day has a margin figure. If any fails, the run says its tables are not to be used.

## 7. Expectations, written before any figure

1. The reference arm reproduces MP-1: NIFTY -7,352, SENSEX -28,403.
2. Of the reference arm's sales after a harvest, fewer than half on each index were made at the extreme (pull-back under 0.25). A day or more has passed since the last sale, and an index is usually some way off its best point of that time.
3. Sales made after a pull-back of 0.5 or more did better per sale than sales made at the extreme, on both indices. This is the operator's reading; the engine holds it as more likely than not, no more.
4. PB makes fewer than two thirds of the reference arm's sales after a harvest, on each index.
5. PB is better than the reference on SENSEX and worse on NIFTY, where the sales after a harvest earned as a whole.
6. NS is better than the reference on both indices; NIFTY's total under NS is above zero; SENSEX's stays below zero.
7. PB-NS is the best of the four on SENSEX, and SENSEX is still below zero in all four.
8. For both indices together, every arm is still below zero.

## 8. Limits

Thirteen used weeks; the two indices share market weeks. Both rules were written by people who have read MP-1's tables on these same weeks, NS most directly: a gain from NS here is what those tables already showed, and is not new evidence. The pull-back is judged once a day, at 10:00, so most of a day's pull-backs are not seen. The sales after a harvest number about thirty an index, and the groups in section 5 will be small. A better arm here is a reason to test the rule on weeks not used, with the sale made at the moment of the pull-back, and nothing more.
