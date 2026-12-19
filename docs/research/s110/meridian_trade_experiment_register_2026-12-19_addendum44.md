<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum44.md -->

# MERIDIAN TRADE experiment register, addendum 44: ENTRY-1 classification hashed; result join registered

Engine lane, Sat 19 Dec 2026, written 11:51 IST. **Written before any result is joined.** The join code is delivered after this record.

## 1. The classification (principles v0.3, frozen 10:41 IST)

Run on the box about 11:45 IST, PR #77 (`7a66d6c`). It read the v2 evidence sheets only. The box's test output for this code was not pasted; the sandbox test passed 7 of 7 cells and 10 of 10 planted defects.

| | NIFTY | SENSEX |
|---|---|---|
| Sheet v2 sha256 | `058792d9…f42e73` | `90add45a…5a92e4` |
| **Classification sha256** | `ac4586c45778d17d3c76998913dc8f2d16db82741068434263871e9e4f5a0b0c` | `fea79a87e915f3eae92cbadded6f999a9a070b62af6ed02955db7fba06163277` |
| Call spread | 8 | 8 |
| Put spread | 3 | 2 |
| Flat: cannot read | 0 | 7 |
| Flat: not paid (implied below realised) | 7 | 1 |
| Flat: contested | 14 | 17 |
| Flat: no lean | 12 | 9 |
| Flat: premium thin | 2 | 2 |
| Expiry weeks with a position | 8 of 13 | 6 of 13 |

- Overturned at 09:50: NIFTY 1, SENSEX 4 (counted inside "contested").
- By month (call / put): NIFTY Aug 1/1, Sep 3/0, Oct 4/0, Nov 0/2. SENSEX Aug 1/0, Sep 6/0, Oct 1/0, Nov 0/2.
- Families: positioning spoke on 9 of 46 NIFTY and 10 of 46 SENSEX entries; price on 44 and 39; participation on 31 and 27. In practice a lean was price with breadth.
- Of the positions taken: premium UNTESTED 5 of 11 and 7 of 10; negative gamma 3 and 2; gamma unknown 1 and 1.

Against the expectation of addendum 41 ("fewer than half end with a position"): **held**. 21 of 92 entries are taken, in 14 of 26 index-weeks. The sample of taken positions is small; any result on it is weak evidence.

## 2. The join (registered)

`run_entry_join.py`: refuses any classification file whose sha256 is not the one above. Every position is the baseline's own, managed alike (2 x stop, 13:30 expiry-day close). Policies: MERIDIAN (the decision), BOTH, CALLS, PUTS. Tables: the whole policy with a flat as zero; the entries taken; the entries left flat by reason, with the lean-aligned side where a lean existed; by month, sessions left and expiry week; the taken positions apart (side, premium test, gamma). Measures: rupees, wins, stops, sum of losses, worst expiry week, largest fall from a peak, margin-days and rupees per lakh-day on each position's own margin. Check: PUTS and CALLS over all entries must equal the S2a totals of addendum 33 to the rupee.

## 3. Expectations, written before the join

1. Over all entries MERIDIAN makes more rupees than BOTH on each index, mostly because it holds no put spread in September.
2. On NIFTY, MERIDIAN does not make more rupees than CALLS (calls at every entry made +25,781 on 46 positions; MERIDIAN holds 8). The comparison that can favour it there is rupees per lakh-day.
3. The four NIFTY call spreads taken in October are where a loss is most likely: the index rose from mid-October.
4. The flat entries, on BOTH, lose money in total on SENSEX. If they made money, staying out cost more than it saved.

Whatever the result, favourable or not, it is recorded. No rule, threshold or indicator is changed after it.
