<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum43.md -->

# MERIDIAN TRADE experiment register, addendum 43: ENTRY-1 evidence sheet v2 written; coverage

Engine lane, Sat 19 Dec 2026, written 11:35 IST. Evidence only. No result joined; no row of the sheet shown in the conversation. The classification has not been run.

## 1. Procedure

| Step | Record |
|---|---|
| Code | PR #76, merge commit `e066b2e`; box test 6 of 6 cells, 6 of 6 planted defects |
| Read and sheet | Box, Sat 19 Dec, started about 10:38 IST. 46 entries stored for each index; no position result read |
| NIFTY sheet v2 | sha256 `058792d98585e0dd7724245694d8533eb2de349c8046499c1f4d473ad9f42e73` |
| SENSEX sheet v2 | sha256 `90add45a28a1f523a707b69ae226b96c849249b53ebbe0a67b97bec56e5a92e4` |
| v1 sheets | Untouched (hashes in addendum 40) |

Readings shared with v1 have the same coverage and the same states as in addendum 40.

## 2. New coverage (entries with a state, of 46)

| Reading | NIFTY | States | SENSEX | States |
|---|---|---|---|---|
| Futures, four cases | 41 | short build 11, long build 1, long unwinding 9, short covering 20 | 36 | short build 7, long build 5, long unwinding 7, short covering 17 |
| Breadth regime | 40 | bearish 17, bullish 14, neutral 9 | 35 | bearish 15, bullish 12, neutral 8 |
| Place in 10-session range | 46 | bottom 22, middle 8, top 16 | 39 | bottom 15, middle 10, top 14 |
| Price since the day's first reading | 46 | | 39 | |

## 3. Against the expectations of addendum 41

1. "The four-case futures reading has a state on at least 35 of 46 NIFTY entries": **held** (41).
2. The second expectation waits for the classification.

## 4. Stated limit found in the coverage (no rule is changed)

Futures OI **fell** on 29 of 41 NIFTY readings and 24 of 36 SENSEX readings. The reading follows the nearest contract only, and a nearest contract loses open interest as positions are rolled to the next month. So part of the "unwinding" and "covering" is probably rolling, not positions being closed. Same-contract comparison stops a roll being read as a jump, but not this slow drain.

The frozen principles already count unwinding and covering only when basis agrees, which limits the effect. The text is frozen and is applied as written. For the forward sheet, the reading should use open interest summed over all listed months. Breadth labels are BULLISH, BEARISH and NEUTRAL, as the principles name them.
