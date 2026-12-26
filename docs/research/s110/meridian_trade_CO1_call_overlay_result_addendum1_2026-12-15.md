# MERIDIAN TRADE — CO-1 result, addendum 1: the call exits and the state at the action cycle

**Written:** 15 Dec 2026, 20:12 IST (engine lane, S110). Adds to `claude/meridian_trade_CO1_call_overlay_result_2026-12-15.md`; settles the first item of its section 8 and gives the first look at the third. Exploratory, used weeks. Source: one read of `runtime/x1_put_wall/CO1-NIFTY.jsonl` and `CO1-SENSEX.jsonl` on the box (arm `COST|P2|FLOOR`), output pasted by the operator at 20:12 IST. No reserved day.

## 1. How the call spreads ended (P2, primary trigger)

| Index | Call spreads | Harvested | Rupees | Stopped | Rupees | Net |
|---|---|---|---|---|---|---|
| NIFTY | 37 | 19 | +23,811 | 18 | −70,491 | −46,680 |
| SENSEX | 40 | 19 | +30,433 | 21 | −88,735 | −58,302 |

The nets equal the sum of the two P2 − P0 figures per index in the result note (−24,620 − 22,060; −34,921 − 23,380, one rupee of rounding on SENSEX). No call spread ran to the planned close: every one was either harvested or stopped.

Cost to close as a multiple of the credit, at exit: harvest median 0.49 (NIFTY) and 0.35 (SENSEX); stop median 2.06 and 2.10; stop maximum 3.67 and 5.68.

## 2. The stop works; the large losses are overnight gaps

The median stopped spread closed at 2.06 and 2.10 times its credit, which is where the rule puts it. The outsized ones were all opened in one session and closed at the first cycle of the next:

| Index | Call opened | Call closed | Multiple at exit | Rupees | Counted under |
|---|---|---|---|---|---|
| SENSEX | 4 Nov 11:10 | 5 Nov 09:20 | 5.68 | −12,164 | wall and delta |
| NIFTY | 4 Nov 12:00 | 5 Nov 09:15 | 3.59 | −7,627 | wall and delta |
| NIFTY | 2 Nov 13:20 | 3 Nov 09:15 | 3.67 | −6,257 | wall and delta |

So the run did what the rule says. The market opened above the stop and the first available exit was far past it. This is a real risk of holding a short call spread overnight after a fall, not a fault in the ledger. These three events, each counted under both methods, are 27,768 of the 70,491 lost on NIFTY stops and 24,328 of the 88,735 on SENSEX.

## 3. Why the overlay loses even without the gaps

A harvest gains half a credit. A stop that works costs a little over one credit, plus charges and a tick on each of four legs. Averages: harvest +1,253 (NIFTY) and +1,602 (SENSEX); stop −3,916 and −4,225. At those sizes the overlay needs about three harvests for every stop. It got 19 to 18 and 19 to 21.

## 4. State recorded at the action cycle, by path

| Index | Path | n | V2 negative | Median sessions left | Median fall (expected moves) | Median put cost ÷ credit |
|---|---|---|---|---|---|---|
| NIFTY | A, continued down | 7 | 0 of 6 | 3 | −0.39 | 1.73 |
| NIFTY | B, rebound | 14 | 0 of 14 | 2 | −0.33 | 1.58 |
| NIFTY | C, between | 15 | 2 of 12 | 2 | −0.28 | 1.44 |
| SENSEX | A, continued down | 11 | 0 of 10 | 1 | −0.45 | 1.66 |
| SENSEX | B, rebound | 23 | 2 of 22 | 2 | −0.33 | 1.54 |
| SENSEX | C, between | 9 | 1 of 9 | 1 | −0.38 | 1.64 |

Reading:

- **The V2 gamma sign does not separate the paths.** It was negative at 5 of 73 action cycles in all. The trigger nearly always fired with V2 positive, where a fall is expected to be absorbed, which fits the rebound being the common path. (SENSEX V2 is built on open interest; the 16–19 Nov derived rows are not yet rebuilt.)
- **Sessions left does not separate them.**
- **The fall already made is a weak hint.** Continued falls had fallen further by the action cycle (−0.39 and −0.45 expected moves against −0.33 and −0.33 for rebounds) and the put spread was costlier. The difference is small, on medians of 7 to 23 overlapping cases. It is a description, not a threshold.
- **The volatility comparison is not usable.** The previous-session ATM volatility was present for only 28 of 79 action cycles, a gap in the runner's record. No reading is taken from it.

## 5. Where CO-1 stands

Not supported with the 1.5 × cost trigger on these weeks. The idea is not closed: it helped when the fall continued. Two things would have to be shown first, each as a registered experiment before any run: a reading that tells a continuing fall from a dip, and a way to carry or avoid the overnight gap on the call side. Neither is tuned here.
