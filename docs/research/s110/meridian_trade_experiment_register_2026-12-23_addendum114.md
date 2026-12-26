<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-23_addendum114.md -->

# MERIDIAN TRADE experiment register, addendum 114: MP-1 result

Engine lane, Wed 23 Dec 2026. Clock read 10:24 IST before writing. Not yet in git. Exploratory, the thirteen used weeks; it authorises no trade.

## 1. The run

| Item | Record |
|---|---|
| Frozen | 09:47 IST 23 Dec (addendum 113) |
| Code | `main` `055d1bf` (PR #108); box test `MP1 PASS (4/4 cells; mutants caught 32/32)` |
| Run | Production box, started 04:53:07 UTC (10:23 IST), in market hours on the operator's exception; finished within 20 seconds |
| Box before and after | Available memory 1,912 MB before, 1,907 MB after; load 0.42 before, 0.28 after |
| Self-checks | All pass on both indices: STACK equals the record by side; 92 of 92 positions equal the recorded arm; never two positions of a side; every held day has a margin figure |
| Ledgers (stay on the box) | `runtime/s1/MP1-NIFTY-ledger.csv`, 422 rows, sha256 `08d4a6db2dccb8c625fe873cf31bb1b137c7c2c501357f36a2aeb6aa91aa0c7b`; `runtime/s1/MP1-SENSEX-ledger.csv`, 415 rows, sha256 `d8b2c8495628736557f4bdee5e6a0f43dda66dad670b6650bb7cd9c5c953cb6a` |

## 2. The answer (rupees, one lot, after costs)

| Arm | NIFTY | SENSEX | Both | Peak margin, both | Rupees per lakh of margin per day, both |
|---|---|---|---|---|---|
| STACK (the old baseline) | 27,635 | -48,492 | -20,857 | 878,331 | -77.7 |
| ONE | -12,039 | -30,906 | -42,945 | 294,824 | -337.4 |
| ONE-H50 | -7,352 | -28,403 | -35,755 | 328,194 | -318.3 |
| ONE-H75 | -7,841 | -43,094 | -50,935 | 364,677 | -409.4 |
| ONE-R | -13,211 | -27,798 | -41,009 | 272,201 | -363.9 |
| ONE-H50-T | -12,565 | -27,849 | -40,414 | 328,194 | -358.8 |
| ONE-R-T | -25,142 | -28,438 | -53,580 | 272,201 | -483.3 |

Every one-at-a-time arm lost money on both indices. Margin fell to about a third of the stacked book's; the result per lakh of margin got worse, not better.

## 3. The nine expectations

| # | Expectation | Result |
|---|---|---|
| 1 | STACK reproduces the record | **Met** (27,635; -48,492) |
| 2 | Peak margin under 2.0 lakh for each one-at-a-time arm on each index; STACK above 5 lakh | **Met** (highest 197,295; STACK 615,662 and 514,750) |
| 3 | ONE makes less than STACK on NIFTY and loses less on SENSEX | **Met** (-12,039 against 27,635; -30,906 against -48,492) |
| 4 | ONE-H50 better than ONE on SENSEX and worse on NIFTY | **Half wrong**: better on SENSEX (-28,403 against -30,906), and also better on NIFTY (-7,352 against -12,039) |
| 5 | SENSEX puts lose in every arm | **Met** |
| 6 | Positions opened after a stop lose in total on SENSEX | **Met** (every arm; -4,412 to -26,997) |
| 7 | Check 2 fires at fewer than one close in ten, and holding on from those closes lost money | **Half wrong**: it fired at 8 of 82 and 6 of 85; holding on gained 7,618 and 11,713 |
| 8 | Below the wall beats 0.30 delta on NIFTY under each management | **Wrong** under all three (32,146 against 34,737; 13,861 against 14,327; 19,005 against 21,771) |
| 9 | The best one-at-a-time arm beats STACK per lakh of margin per day on both indices | **Wrong** on both (-127.4 against 205.7; -476.7 against -361.7) |

## 4. What the tables show (description)

1. **STACK's NIFTY profit was three weeks.** Expiries 22 Sep, 27 Oct and 17 Nov gave 47,434; the other ten weeks gave -19,799. In those three weeks four pairs were open and all earned; one pair a side earned 17,905 in the same weeks. Stacking was size in the weeks that worked, not a better trade.
2. **Selling a side again after it was stopped is where the money went.** Under ONE, the first position of each week and side gave +12,749 on NIFTY and -3,909 on SENSEX (26 each). Positions opened after a stop gave -24,787 on NIFTY (14, of which 10 were stopped again) and -26,997 on SENSEX (13, of which 8 were stopped again).
3. **Refills after a harvest** earned on NIFTY (+9,063 on 31 under ONE-H50) and lost on SENSEX (-21,163 on 28).
4. **The carry checks did not help.** Closes with little premium left for the risk (R under 0.20) were almost never followed by a stop: 0 of 8 on NIFTY, 1 of 14 on SENSEX. The stops came from closes with a lot of premium left (R 0.40 and over): 15 of 61 and 20 of 54. Check 2 closed positions that would have gained on balance. The operator's question, whether a carried position had too little premium for its risk, has the answer: such positions were rare and were not the ones that lost.
5. **Stops are frequent whatever the management.** Under STACK 33 of 92 NIFTY positions and 44 of 92 SENSEX positions were stopped.
6. **Placement.** Below the Board's put wall was no better than 0.30 delta on NIFTY (23 entries). On SENSEX (25 entries) it was better under two managements (3,503 against -1,169; 4,421 against 1,061) and worse under the carry checks.

## 5. Reading

The loss is in the entry, not in the holding. A 0.30-delta spread sold at 10:00 every day with no read of the market is stopped a third to half of the time, and no rule of holding tested here turns that into a profit. Point 2 agrees with READ-2 (a stretched day tends to continue; a down day widens the range): the side that has just been stopped is the side the market is moving against.

Point 2 is a description found after the run on used weeks. It is a candidate rule, not a result.

## 6. Limits

Thirteen used weeks, two indices sharing the same market weeks. Refills use the next day's stored 10:00 strikes. The wall comparison covers entries from 5 Oct only.

## 7. Next (proposed, not registered)

1. A test of entry on weeks not used: one position a side an expiry, no second sale of a side after its stop. The engine first checks which stored weeks outside the thirteen can carry it.
2. The placement one strike beyond the largest open-interest strike (addendum 111), which needs a database read outside market hours.
