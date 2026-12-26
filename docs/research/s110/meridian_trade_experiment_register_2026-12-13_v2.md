# MERIDIAN TRADE: experiment register (v2, with CHK-1 and X1c results)

Engine lane. Sun 13 Dec 2026, 20:30 IST. Replaces `claude/meridian_trade_experiment_register_2026-12-13.md` (the operator deletes that file). Every experiment is entered before its first run on market data and its result is recorded whether favourable or not. No threshold is tuned on the outcome of weeks already used. Nothing here authorises live trading or capital.

## Standing rules

- Replay only, read-only, unreserved Q1-R days only.
- Executable sides; decisions on quoted prices, results booked with slippage; figures below are at one tick per leg each way, rupees per lot after charges at the rates read on 12 Dec 2026.
- A decision at a cycle uses only what was stored by that cycle.
- **Weeks now used** (any later experiment on them is an exploratory extension): NIFTY expiries 1, 8, 15, 22, 29 Sep; 6, 13, 19, 27 Oct; 3, 9, 17, 23 Nov 2026. SENSEX expiries 3, 10, 17, 24 Sep; 1, 15, 22, 29 Oct; 5, 12, 19, 26 Nov 2026. No unused weekly cycle remains in the unreserved chain history; new evidence can only come from new weeks.
- Margin snapshots (operator, 13 Dec 2026, one spread-lot, two and four days to expiry): NIFTY Rs 49,359; SENSEX Rs 48,445. Percentages "on margin" below use these for every week and are approximate.

## Register

| ID | Question | Registered | Status |
|---|---|---|---|
| X1 | Wall entry against 1 % control; harvest against hold | 13 Dec 18:43 | Run 13 Dec (`ee122cf`). Result: `claude/meridian_trade_X1_put_wall_result_2026-12-13.md` |
| CHK-1 | Is the ledger right on real rows | 13 Dec 20:05 | **Run 13 Dec 14:25 UTC (`671ef6b`). PASS** |
| X1c | Control entry, hold against harvest, every complete cycle from 24 Aug | 13 Dec 20:05 | **Run 13 Dec 14:25 UTC (`671ef6b`). Result below** |
| X4 | Harvest and redeploy as a weekly campaign | 13 Dec 20:05 (specification) | Awaiting the operator's word; not built |
| X3 | Wall exit added to the price risk exit | 13 Dec 20:05 (specification) | Awaiting the operator's word; not built |
| X2 | Gamma add-on | | Held for four definitions |

## CHK-1 result

All X1 positions recomputed from the chain rows by code that shares nothing with the ledger or the runners: NIFTY 84 positions, SENSEX 72 (seven and six weeks, twelve arms each, including SENSEX expiry 22 Oct). Mismatching fields: 0 of entry time, credit, exit time, exit reason, cost and points. Not covered: the choice of strikes, charges, and anything wrong in the stored quotes themselves.

## X1c result

Thirteen cycles listed per index. SENSEX expiry 8 Oct is void: its first listed day was 2 Oct, a market holiday on which the chain holds repeated closing prints, and no position was opened (a fault in the cycle listing, which takes days from stored runs and not from the trading calendar; the correct entry day was 5 Oct). So 13 NIFTY weeks and 12 SENSEX weeks. On the weeks shared with X1 the control results are identical to X1's, as they must be.

| Week (expiry) | Spot, entry to last run | NIFTY hold | NIFTY harvest | | Week (expiry) | Spot | SENSEX hold | SENSEX harvest |
|---|---|---|---|---|---|---|---|---|
| 1 Sep | -1.28 % | -957 risk | -957 risk | | 3 Sep | -1.45 % | -1,317 risk | -1,317 risk |
| 8 Sep | -0.90 % | +868 | +1,140 | | 10 Sep | -2.34 % | -2,781 risk | -2,781 risk |
| 15 Sep | -1.56 % | -3,050 risk | -3,050 risk | | 17 Sep | +0.04 % | +1,884 | +1,040 |
| 22 Sep | +0.46 % | +2,145 | +1,038 | | 24 Sep | -1.24 % | -1,718 | +904 |
| 29 Sep | -2.83 % | -1,686 risk | -1,686 risk | | 1 Oct | -2.29 % | -2,050 risk | +873 |
| 6 Oct | +0.23 % | -2,171 risk | -2,171 risk | | 8 Oct | | void | void |
| 13 Oct | +0.48 % | -3,603 risk | -3,603 risk | | 15 Oct | +2.82 % | +2,285 | +1,297 |
| 19 Oct | +0.75 % | +2,140 | +1,068 | | 22 Oct | -1.52 % | -6,438 risk | +1,215 |
| 27 Oct | +0.49 % | +2,544 | +1,274 | | 29 Oct | +1.30 % | +2,624 | +1,337 |
| 3 Nov | +5.37 % | +3,567 | +1,723 | | 5 Nov | +6.72 % | +2,903 | +2,058 |
| 9 Nov | +4.74 % | +3,091 | +2,702 | | 12 Nov | +2.62 % | +3,918 | +1,996 |
| 17 Nov | +0.14 % | +3,267 | +1,748 | | 19 Nov | +1.60 % | +3,311 | +1,740 |
| 23 Nov | +0.22 % | +2,548 | +1,320 | | 26 Nov | +1.53 % | +3,399 | +1,683 |

| | NIFTY hold | NIFTY harvest | SENSEX hold | SENSEX harvest |
|---|---|---|---|---|
| Weeks | 13 | 13 | 12 | 12 |
| Total Rs | +8,702 | +547 | +6,021 | +10,045 |
| On one lot's margin, all weeks | +17.6 % | +1.1 % | +12.4 % | +20.7 % |
| Winning weeks | 8 | 8 | 7 | 10 |
| Worst week | -3,603 | -3,603 | -6,438 | -2,781 |
| Risk exits | 5 | 5 | 4 | 2 |
| Six weeks not in X1 (Sep to early Oct, and SENSEX 29 Oct) | -4,851 | -5,687 | -3,358 | +56 |
| Weeks shared with X1 | +13,554 | +6,233 | +9,378 | +9,988 |

Harvest minus hold over all weeks: NIFTY -8,156 (harvest better in 1 week, identical in 5, worse in 7); SENSEX +4,024 (better in 3, identical in 2, worse in 7).

### What X1c adds to X1

1. **The X1 weeks flattered the strategy.** In the six earlier weeks, when the market was falling or flat, the hold arm lost on both indices. Over all weeks the control spread won 8 of 13 (NIFTY) and 7 of 12 (SENSEX), not 6 of 7.
2. **Hold against harvest is not settled.** Hold earned more in most winning weeks on both indices. Harvest avoided three SENSEX losing weeks by closing first, and over all SENSEX weeks it earned more with a smaller worst week; on NIFTY it earned far less, because every NIFTY loss came before the harvest line was reached. The two indices disagree, on 25 index-weeks.
3. **Losses come early.** All nine hold-arm risk exits fell within the first three sessions, and four of them fired at the 09:15 cycle of a session. Opening quotes are the least reliable of the day. Whether those were real losses or opening noise is not known from this run; it can be answered by reading the cost path of those positions, without changing any rule.
4. **Two NIFTY weeks (6 and 13 Oct) hit the risk exit although spot ended the cycle higher than at entry.** The exit stopped positions that the market later moved away from. That is what a stop does; whether twice the credit is a sensible level is a question for a registered variant, not for adjustment after the fact.

### Faults and limits found

- Cycle listing takes days from stored runs; a closed day with stored rows became an entry day (SENSEX 8 Oct). To fix: take days from the trading calendar and require spot to have moved.
- The margin percentages apply one December snapshot to every week.
- 25 index-weeks, one quarter of one year.
