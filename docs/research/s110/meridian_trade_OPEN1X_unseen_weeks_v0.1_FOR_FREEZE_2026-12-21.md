<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_OPEN1X_unseen_weeks_v0.1_FOR_FREEZE_2026-12-21.md -->

# OPEN-1X: the OPEN-1 rule on weeks it has never seen. v0.1 FOR FREEZE

Engine lane, Mon 21 Dec 2026, 08:42 IST (read from the clock). Asked for by the operator at 08:41 IST ("go"). **Not frozen until the operator writes "freeze". No code written; none of the old data has been read for this.**

This is the first test in the programme on data that no earlier result has touched. The rule, the costs and the judgement are fixed here, before the read. It changes nothing in ENTRY-1, the 2 x stop or Q1-R, and it authorises no trade.

## 1. The rule under test (from OPEN-1, unchanged)

At 10:00 on each entry day, sell only the credit spread on the side the 09:15 to 10:00 candle of the index favoured: green, the put spread; red, the call spread; neither, nothing.

## 2. Data

`hist_option_bars_1m` (one-minute traded prices and open interest by strike) and `hist_spot_bars_1m`, both indices, **1 Apr 2025 to 30 Mar 2026**. Both tables carry the Indian clock in this period and are paired with no shift. The period ends before April 2026, where the clock convention changes, and five months before the thirteen weeks of OPEN-1. Days in `data_contamination_ranges` for these tables are left out and counted.

## 3. Positions

As the baseline, rebuilt on this data:

- Expiry weeks from the data's own front expiry dates. Entries on the days with 4, 3, 2 and 1 sessions left.
- Entry at the bar of 10:00. Sold strike nearest 0.30 delta by the engine's own solve, bought strike 1 % of the index further, by the baseline's picking code. One lot.
- Exits: the 2 x stop, tested at each 5-minute checkpoint; otherwise 13:30 on expiry day.
- Both sides are built at every entry, so that OPEN-SIDE, MIRROR and BOTH come from one set.

## 4. Prices and costs (the weak point, fixed now)

The old data has traded prices, not bid and ask. So:

- A leg is priced at the close of its one-minute bar; if it did not trade in that minute, at its last close in the preceding five minutes; otherwise the checkpoint is "no price" and no stop is tested there.
- **Crossing allowance.** Every leg, each way, pays an allowance for the half-spread it would have crossed. The allowance is **measured, not chosen**: from the stored quotes of the thirteen baseline weeks, per index, the 75th percentile of the half-spread of a leg at entry and at exit, rounded up to a tick, plus the one tick a leg the baseline already charges. The code computes it from the stored paths and prints it before it reads any old data.
- Charges by the baseline's rate table. Lot size fixed for the whole period for reporting: NIFTY 75, SENSEX 20.
- A position whose entry has no price on either leg is not opened. A position with no price at its exit takes the next priced checkpoint that day; if there is none it is "not closable", left out and counted.

## 5. The candle

From `hist_spot_bars_1m`: the bars from 09:15 up to the bar ending at 10:00. Open of the first, close of the last, highest and lowest between. Green, red, or none (equal, or fewer than 30 bars). Nothing at or after the 10:00 entry bar is used.

## 6. The judgement (fixed now)

Per index and for both: rupees, wins, stops, sum of losses, worst week, per position, for BOTH, OPEN-SIDE and MIRROR. OPEN-SIDE less MIRROR; weeks each did better. OPEN-SIDE's place among 20,000 random side choices keeping its number of put spreads (seed 20261221), on rupees and on the sum of losses.

| Verdict | When |
|---|---|
| **CARRIES** | OPEN-SIDE beats MIRROR in rupees on **both** indices, its place on rupees is 80 or more on **each**, and 95 or more for both together |
| **DOES NOT CARRY** | OPEN-SIDE does not beat MIRROR on either index, or its place for both together is under 80 |
| **MIXED** | anything else; said plainly, with which index and which line |

Also shown, for description only: the two halves of the period (Apr to Sep 2025, Oct 2025 to Mar 2026), puts and calls, and sessions left.

The verdict is on the rule as written. No variant is tried after the result. A second run is allowed only for a defect in the code, recorded as such.

## 7. Database access

Read-only, production box, under `ulimit -v 700000`, **after 15:55 IST** (a replay of old data). About 400 entries; two bounded reads an entry. No Q1-R day lies in the period. Printed: counts and rupees. No index level or option price.

## 8. Expectations, written before any read

1. OPEN-SIDE beats MIRROR on both indices.
2. The gap per entry is smaller than on the thirteen weeks (there about 1,600 rupees an entry an index): between a quarter and three quarters of it.
3. The verdict is MIXED or CARRIES; the engine puts CARRIES at about one chance in three.
4. With the crossing allowance, BOTH (the blind baseline) loses money on each index over the period.

## 9. Limits

Traded prices with a measured allowance are not quotes; a thin strike's last trade can be far from where it could be dealt, and that error falls on stops most of all. The data has gaps of several days a month, so some weeks are short. Lot sizes and exchange rules changed inside the period; one lot size is used throughout. Expiry weekdays changed in 2025; the data's own expiry dates are followed. A different market from the autumn of 2026: if the rule fails here it may be the rule or the period, and the result cannot say which.
