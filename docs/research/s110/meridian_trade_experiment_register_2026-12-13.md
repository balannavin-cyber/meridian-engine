# MERIDIAN TRADE: experiment register

Engine lane. Started Sun 13 Dec 2026, 20:05 IST. Every experiment is entered here before its first run on market data, and its result is recorded here whether favourable or not (consultant's ruling of 13 Dec; operator relayed it at 19:48 IST). No threshold is tuned on the outcome of the thirteen X1 weeks. No live trading or capital deployment is authorised by anything in this file.

## Standing rules for every entry

- Replay only, read-only, unreserved Q1-R days only.
- Prices at executable sides; decisions on quoted prices, results booked with slippage; three slippage levels reported.
- A decision at a cycle uses only what was stored by that cycle.
- Weeks already used: the thirteen X1 index-weeks (NIFTY expiries 13, 19, 27 Oct, 3, 9, 17, 23 Nov; SENSEX 15, 22 Oct, 5, 12, 19, 26 Nov 2026). Any later experiment on these weeks is an exploratory extension, not a confirmation.
- Results are hypothetical: indicative quotes, no depth, nothing between 5-minute points.

## Register

| ID | Question | Rules (changes from X1 only) | Registered | Status | Result |
|---|---|---|---|---|---|
| X1 | Is the put wall a better place to sell a protected put than 1 % below spot; is harvest at half the credit better than hold | Base rules: `claude/meridian_trade_X1_put_wall_harvest_experiment_FOR_FREEZE_2026-12-13.md` with the 14:30 close | 13 Dec 18:43 (operator's rulings) | Run 13 Dec, code `ee122cf` | `claude/meridian_trade_X1_put_wall_result_2026-12-13.md`. No benefit from the wall shown; harvest earned less in 24 of 26 comparisons (13 index-weeks, not 26 independent trials); harvest had already closed before the one adverse gap week. Wall and control were not matched for distance, credit or risk, so the wall comparison is confounded |
| CHK-1 | Is the ledger right on real rows | `verify_x1_positions.py`: every X1 position (all arms, all weeks, including SENSEX expiry 22 Oct, the gap week) recomputed by separate code from the chain rows; compares entry time, credit, exit time, exit reason, cost, points | 13 Dec 20:05 | Built; not yet run | |
| X1c | Does hold-against-harvest for the control entry look the same over every complete weekly cycle from 24 Aug, including weeks that were not rising | X1 control arm unchanged; no wall is read; cycles listed from `gamma_metrics`; a cycle needs the previous expiry day in the data, its first day within five calendar days of it, its own expiry day in the data, and no reserved day | 13 Dec 20:05 | Built; not yet run | |
| X4 | Does harvest followed by redeployment improve the whole weekly campaign against holding | Proposed, awaiting the operator's word: after a HARVEST exit, open one new spread by the same entry rule at the 10:00 grid point of the next session, on the same front expiry, never on expiry day; at most two redeployments a week; one spread-lot open at a time (the risk budget is one spread's maximum loss); no redeployment after a RISK_EXIT; every position managed by the X1 rules. Compared as a campaign with HOLD: net rupees after costs, peak maximum loss carried, sessions in the market against flat, premium collected and paid to close, number of positions, costs, losing redeployments | 13 Dec 20:05 (specification only) | Not built | |
| X3 | Does an exit on the put wall add anything to the price-based risk exit | Proposed, awaiting the operator's word: the X1 risk exit is kept; added: close at the first cycle where the stored put wall of the front expiry, as known by that cycle, is at or below the short strike on two consecutive stored rows. Rows with no wall are ignored, not read as a move. The window-kind columns that separate a ranking change from a window change exist only from 5 Dec 2026, so on the X1 weeks the two cannot be told apart; that limit is stated with the result. Compared with the same positions under the X1 exits alone | 13 Dec 20:05 (specification only) | Not built | |
| X2 | The operator's gamma add-on | Held until the four definitions are ruled (`claude/rulings_s110_2026-12-13.md` section 4) | | Held | |

## Notes carried with the results

- The consultant's refinement on X1: it shows that harvesting once and then staying flat earned less in the weeks tested; it does not show that harvesting is inferior. X4 tests the part that X1 left out.
- A fixed share of the credit is a crude harvest rule. The better comparison, later, is remaining premium against remaining risk, capital tied up and the next use of that capital. No new threshold is introduced before the baseline and X4 exist.
- Margin readings supplied by the operator on 13 Dec 2026 19:43 to 19:45 IST from a broker's strategy builder, one spread-lot each: NIFTY 25000/24750 PE, 15 Dec expiry, margin Rs 49,359, maximum loss Rs 16,159; SENSEX 82200/81400 PE, 17 Dec expiry, margin Rs 48,445, maximum loss Rs 15,307. Snapshots, not constants: two and four days to expiry, at index levels higher than the X1 weeks.
