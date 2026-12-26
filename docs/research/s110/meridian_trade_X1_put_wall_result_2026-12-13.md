# Experiment X1, put-wall premium harvesting: first result

Engine lane. Run by the operator on the production box, Sun 13 Dec 2026 13:25 UTC, code `ee122cf` (`X1-v1`). Figures below are computed from the pasted output. Rupees per one lot, after charges, at one tick of slippage per leg each way.

## 1. What ran

One put credit spread per index per weekly cycle, entered at 10:00 on the first day of the cycle, front expiry, about 1 % wide. WALL: short put just below the Board's put wall as stored by entry time. CONTROL: short put 1 % below spot. HOLD: close 14:30 on expiry day. HARVEST: close when the cost to close falls to half the credit. Risk exit in all: cost to close reaches twice the credit.

Cycles traded: NIFTY 7 (expiries 13 Oct to 23 Nov), SENSEX 6 (15 Oct to 26 Nov, without 29 Oct). Skipped by rule: NIFTY 6 Oct and SENSEX 8 Oct (no wall known by entry); SENSEX 29 Oct (spot below the wall). Every position opened and closed at quotes; none was "not closable".

## 2. Totals

| Index | Arm | Cycles | Total Rs | Median Rs | Worst Rs | Winning cycles | Sum of (result / maximum loss) |
|---|---|---|---|---|---|---|---|
| NIFTY | WALL, hold | 7 | 9,381 | 2,143 | -5,038 | 6 | 0.652 |
| NIFTY | WALL, harvest | 7 | 3,179 | 1,373 | -5,038 | 6 | 0.178 |
| NIFTY | CONTROL, hold | 7 | 13,554 | 2,548 | -3,603 | 6 | 1.040 |
| NIFTY | CONTROL, harvest | 7 | 6,233 | 1,320 | -3,603 | 6 | 0.485 |
| SENSEX | WALL, hold | 6 | 12,632 | 2,462 | -2,013 | 5 | 1.125 |
| SENSEX | WALL, harvest | 6 | 8,004 | 1,221 | 424 | 6 | 0.693 |
| SENSEX | CONTROL, hold | 6 | 9,378 | 3,107 | -6,438 | 5 | 0.762 |
| SENSEX | CONTROL, harvest | 6 | 9,988 | 1,712 | 1,215 | 6 | 0.845 |

## 3. The two comparisons

**Wall against control, same weeks.**

| Index | Management | Wall minus control, total Rs | Weeks the wall entry did better |
|---|---|---|---|
| NIFTY | hold | -4,173 | 2 of 7 |
| NIFTY | harvest | -3,054 | 2 of 7 |
| SENSEX | hold | +3,254 | 4 of 6 |
| SENSEX | harvest | -1,985 | 3 of 6 |

No sign that placing the short below the wall beat a plain 1 % distance. The two indices point in opposite directions under hold, and thirteen weeks cannot separate either from chance.

**Harvest against hold, same positions.**

| Index | Entry | Harvest minus hold, total Rs | Weeks harvest did better |
|---|---|---|---|
| NIFTY | wall | -6,201 | 0 of 7 |
| NIFTY | control | -7,321 | 0 of 7 |
| SENSEX | wall | -4,628 | 1 of 6 |
| SENSEX | control | +610 | 1 of 6 |

Harvesting at half the credit earned less in 24 of 26 comparisons. The two where it earned more are the same week (SENSEX expiry 22 Oct), where it had closed before a gap that cost the held positions Rs 2,013 and Rs 6,438. With harvest, SENSEX had no losing week.

## 4. What the result does and does not say

1. **It is mostly a picture of a rising market.** Spot at entry went from about 22,600 to 25,300 on NIFTY and from about 72,300 to 83,100 on SENSEX over these weeks. Selling puts below a rising market wins. Six winners in seven is what out-of-the-money put spreads do in such a period and is not evidence of an edge: each win was 4 % to 47 % of the maximum loss, and the single NIFTY loss took 26 % (control) or 44 % (wall) of it.
2. **The wall arm was really a "how far from spot" arm.** At 10:00 on day one the wall was between 0.06 % and 3.1 % below spot. Where it was nearer than 1 % (six weeks) the wall spread took in more premium and more risk; where it was farther (seven weeks) it took in less. The differences in section 3 follow that distance, not anything specific to the wall. The wall also moved often: 9 to 59 changes inside a week.
3. **Harvest traded return for safety and time.** It closed within one or two sessions in most weeks and then sat flat for the rest of the cycle. X1 does not count what that freed capital could have done; that is the harvest-and-redeploy question.
4. **The risk exit is not a stop against gaps.** In the 22 Oct week the first quotes after two blind days (a holiday and a day with no capture) were already far past the line; the loss on the control was 56 % of the maximum. Defined risk did the capping.
5. **Not yet checked by separate code.** The ledger passed its tests, including the hindsight defect, but no sample of these positions has been recomputed independently, as was done for SC-3.
6. Quotes are indicative; nothing between 5-minute points is seen; charges are at the rates read on 12 Dec 2026.

## 5. Candidate next experiments (same ledger, one change each)

| | Change | Question |
|---|---|---|
| Check | Recompute three positions by separate code | Is the ledger right on real rows |
| X1c | Hold against harvest for the control entry on the weeks from 24 Aug (the chain exists; no wall needed) | Does the harvest finding hold over about twice the weeks, including weeks that were not rising |
| X3 | Exit when the stored put wall moves down to or below the short strike, in place of the price-based risk exit | Is the wall more useful as an exit signal than as an entry level |
| X4 | After a harvest, open a new spread by the same rule the next morning | Does redeploying recover what harvesting gave up |
| X2 | The operator's gamma add-on | Needs four definitions |

Every run on these thirteen weeks is logged here, because each extra variant on the same weeks raises the chance of a result that is luck.
