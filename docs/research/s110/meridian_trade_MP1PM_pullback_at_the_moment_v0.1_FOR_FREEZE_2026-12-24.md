<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_MP1PM_pullback_at_the_moment_v0.1_FOR_FREEZE_2026-12-24.md -->

# MP-1PM: the managed position again, with the next sale made at the moment of a pull-back. v0.1 FOR FREEZE

Engine lane, Thu 24 Dec 2026, written 10:30 IST (clock read). It follows the operator's word of 09:48 IST on MP-1P's one limit (a pull-back could be judged only once a day, at 10:00): "so lets get it, check resources and safely get tthem". The quotes were then copied to files (CHAIN-STORE, access addendum 32). **Not frozen until the operator writes "freeze". Built and tested; not run.**

**Exploratory.** The thirteen used weeks and the same 184 stored positions as MP-1. It reads files only: the stored quote paths (`runtime/s1/S1-paths-<INDEX>.json`), the chain store (`runtime/chain_store/<INDEX>-<EXPIRY>.json.gz`: bid and ask of every strike within 5 % of each week's range, at every 5-minute checkpoint) and the margin lane's margin by day. No database, no reserved day: the chain store holds nothing at or after the window's end. It authorises no trade and changes no existing rule or result.

## 1. Why

MP-1 sold a side again at 10:00 on the day after it was emptied, wherever the index stood. Operator, 24 Dec 09:21 IST: "We probably are rollng when the market top (at that point in time) and holding on for dear life, we should be ading on a pull back shouldnt we?" MP-1P (register addendum 116) puts that to the stored positions, but it can only ask the question once a day, at 10:00, at that day's stored strikes. Most pull-backs happen at other times.

With the chain store a sale can be made at any 5-minute checkpoint, at strikes chosen at that checkpoint. This run makes the sale at the moment the pull-back shows, and changes nothing else. Operator, 09:32 IST: "re-run the experiment with just this. Dont add more complication."

## 2. Question

If a winning side is sold again at the moment the index has pulled back, in strikes chosen then, what do the same thirteen weeks give?

## 3. The arms

Every arm is MP-1's ONE-H50 in all else: one lot, one position a side at a time, the first sale of each week on each side as stored (10:00), a position closed when its price to close is at or under half its credit, the 2 x stop, the 13:30 close on expiry day, the same costs.

| Arm | Rule |
|---|---|
| ONE-H50 | MP-1's arm, unchanged. The reference: it must reproduce MP-1's own figures |
| PBM | A side emptied by a **harvest** is sold again at the first checkpoint that shows a pull-back (section 4), in strikes chosen at that checkpoint |
| NS | A side that was **stopped** is not sold again on that expiry |
| PBM-NS | Both |

PBM is the one change asked for. NS stands beside it for the reason given in MP-1P: MP-1's largest loss came from the sale after a stop, and a pull-back rule cannot speak to that case. In PBM alone, the sale after a stop is made as in MP-1: the next day's stored 10:00 position.

## 4. The pull-back sale

After a harvest, the side is watched at every stored checkpoint that is **later than the harvest's own checkpoint**, **from 10:00 to 15:00**, on the sessions **before expiry day**.

| Term | Definition |
|---|---|
| The spread | The stored positions' own rule, applied to that checkpoint's quotes alone: the short strike nearest 0.30 delta (puts below the index, calls above the forward), the long leg about 1 % of the index further out. It needs a usable quote on both legs and a credit above zero |
| The move's best point | Puts: the highest stored index point from the entry of the last position held on that side up to this checkpoint. Calls: the lowest |
| Pulled back by | Puts: the best point less the index now. Calls: the index now less the best point. As a share of the index now |
| A day's move | As in MP-1: the short leg's own implied volatility at this checkpoint, times the square root of 1/252 |
| **Pull-back** | Pulled back by, divided by a day's move |

- **The rule:** the sale is made at the first watched checkpoint where the pull-back is **0.5 or more**. The figure, the hours and the 0.30 delta are fixed here, before any result.
- The sale is priced at that checkpoint's quotes, with the same slippage and costs as every stored position, and managed as every position in the arm.
- Where no spread can be chosen at a checkpoint, or the day's move cannot be formed, no sale is made there; the next checkpoint is judged afresh.
- If no pull-back comes by 15:00 on the last session before expiry day, the side stays empty for that week.
- When the pull-back sale is itself harvested, the side is watched again, from that sale's own entry. When it is stopped, PBM makes MP-1's next stored 10:00 sale and PBM-NS makes none.
- A pull-back sale that cannot be closed from the stored quotes is not counted as held; it is reported, and the side takes no further sale that week.

**For a call side** the same words run the other way: a call side is harvested after the index has fallen, and it is sold again when the index has risen from its lowest point by half a day's move.

**Margin.** A stored position has its own exchange margin by day (margin lane). A pull-back sale has none on file, so it is given the margin of the stored 10:00 position of the same side and expiry entered that day, or the latest one before it: the same kind of spread at nearby strikes. This is an approximation and is named in the ledger. A side that held one position after another within a day is counted once that day, at the larger figure. MP-1 added the two; under its rules that was rare, here it is common, so all four arms use the one-a-day count and the reference's margin figures can differ a little from MP-1's. Its rupees cannot.

## 5. What is reported

Per index, and for both together:

1. **The answer:** for each arm, rupees after costs; positions, wins, and how each ended; the worst expiry week and the largest fall from a peak; peak margin, mean margin on days in the market; rupees for each lakh of margin for one day.
2. Puts and calls apart.
3. By expiry week.
4. The sales by what came before them on that side: first of the week, after a harvest, after a stop.
5. The sales after a harvest. (a) The reference arm's, by how far the index had pulled back at its 10:00 entry, as in MP-1P. (b) For each pull-back arm: how many harvests left a checkpoint to sell at; how many were followed by a pull-back sale and how many by none; the checkpoints watched, and those where no spread or no day's move could be formed; the pull-back sales made on the day of the harvest and on a later day; and by sessions left.
6. The sales each rule did not make: MP-1's next 10:00 sale after each harvest (what PBM put its own sale, or none, in place of), and the first sale not made after each stop, each with its own result under the same management.

## 6. Checks the run makes on itself

- The reference arm is MP-1's ONE-H50 position for position, and its totals equal the record (NIFTY puts -9,617, calls 2,265, 72 positions; SENSEX puts -14,142, calls -14,262, 70 positions).
- The chain store gives back every stored position's quote path, row for row, and all thirteen weeks of each index are on file.
- **The spread rule applied to the chain store chooses the stored strikes at every stored position's own entry** (92 of 92 an index). This is what makes a pull-back sale the same kind of position as a stored one.
- No arm ever holds two positions of a side. No sale follows a stop under NS. Every sale after a harvest under PBM was made at a watched checkpoint with the pull-back at or beyond the line; no other sale was made at the moment.
- 92 positions an index. Every session a position was held has a margin figure.

If any fails, the run says its tables are not to be used.

## 7. Expectations, written before any figure

1. The reference arm reproduces MP-1: NIFTY -7,352, SENSEX -28,403.
2. Of the harvests that leave a checkpoint to sell at, more than two thirds are followed by a pull-back sale, on each index. Half a day's move back from the best point is a common thing.
3. PBM makes more sales after a harvest than the reference did (31 on NIFTY, 28 on SENSEX), on each index: it can sell again the same day, and more than once.
4. More than half of the pull-back sales are made on the day of the harvest before them.
5. **The engine's:** PBM beats the reference on at most one of the two indices. A sale timed on price alone has shown no edge in this programme, and PBM pays costs on more sales. **The operator's reading** is that the entry was at fault and the pull-back mends it: PBM above the reference on both. Both are written here so the result can be set against each.
6. For both indices together, PBM is still below zero.
7. NS is better than the reference on both indices (MP-1's tables already show this; it is not new evidence). PBM-NS is the best of the four on at most one index.

## 8. Limits

Thirteen used weeks; the two indices share market weeks. The rule was written by people who have read MP-1's tables on these same weeks. The line (0.5), the hours (10:00 to 15:00) and the delta (0.30) are single values, not searched. A sale is priced at the quotes of the checkpoint that showed the pull-back, as every entry in this programme is priced at its decision checkpoint; a live order would be filled a little later. The index is seen every five minutes, so a pull-back that came and went between two checkpoints is not seen. The pull-back sales' margin is borrowed, not computed. The pull-back sales will number a few dozen an index, and the groups in section 5 will be small. A better arm here is a reason to test the rule on weeks not used, with positioning added as the operator has asked (spot first, then what the chain, the tape and futures show at the pull-back), and nothing more.
