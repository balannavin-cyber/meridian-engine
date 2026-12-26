<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/ (export owed at the engine's close) -->

# MERIDIAN TRADE experiment register, addendum 37: the S2b replay machine; margin beside the result

Engine lane, Fri 18 Dec 2026, written 16:03 IST. EXPLORATORY: used weeks. No trading rule follows.

## 1. S2b replay machine (no rule in it)

| Item | Record |
|---|---|
| Code | PR #73, merge commit `700d1ba`: `merdian_compute/situations/overnight.py`, `run_s2b.py`, `tests/test_s2b.py` |
| Tests | Box, under `ulimit -v 700000`: 9 of 9 cells, 7 of 7 planted defects caught |
| Check on real positions | The rule that never acts differs from S2a on 0 of 115 NIFTY and 0 of 117 SENSEX positions; all six group totals EQUAL |
| Convention | One decision at the 15:25 checkpoint of each session before expiry day (HOLD, CLOSE, ROLL, ADD) from facts known then; one roll or add in a position's life; the 2 x stop and the 13:30 expiry close unchanged; after a roll or add the stop counts what the trade cost; fills at the checkpoint's own quotes plus one tick a leg; charges on every order |
| Decision time against stage 1 | Stage 1 read "the close" at the last usable checkpoint at or before 15:25. The machine decides only at 15:25 itself, and makes no decision that night if a leg has no usable quote there, because "the last usable" cannot be known at the time. |

No rule is registered. A rule is proposed after stage 2, reviewed, frozen by the operator, then added and run.

## 2. Margin beside the result (MARGIN-VIEW)

Code: PR #74, merge commit `37e9c95` (`run_margin_view.py`, `tests/test_margin_view.py`; 4 of 4 cells, 3 of 3 planted defects on the box). Run on the box about 16:00 IST, file only. Checks: no position without a margin history, no day unpriced, day counts match. Margin is the margin lane's Stage 4 history: SPAN + ELM from NSE Clearing's beginning-of-day file, each position priced alone.

| Index, side | Arm | Rupees | Margin-days (₹ lakh x days) | Rupees per lakh-day |
|---|---|---|---|---|
| NIFTY puts | no stop, 14:30 | −22,563 | 84.4 | −267.3 |
| | 2 x stop, 14:30 | +2,863 | 64.2 | +44.6 |
| | 2 x stop, 13:30 | +1,854 | 64.2 | +28.9 |
| NIFTY calls | no stop, 14:30 | −2,151 | 84.5 | −25.4 |
| | 2 x stop, 14:30 | +20,238 | 70.1 | +288.7 |
| | 2 x stop, 13:30 | +25,781 | 70.1 | +367.8 |
| SENSEX puts | no stop, 14:30 | −79,461 | 84.2 | −944.0 |
| | 2 x stop, 14:30 | −48,994 | 67.9 | −722.0 |
| | 2 x stop, 13:30 | −46,670 | 67.9 | −687.7 |
| SENSEX calls | no stop, 14:30 | −46,947 | 84.3 | −557.0 |
| | 2 x stop, 14:30 | −9,129 | 66.2 | −137.9 |
| | 2 x stop, 13:30 | −1,823 | 66.2 | −27.5 |

- Open-day margin for one spread: about ₹45,000 to ₹46,000 on all four sides. Largest single-position margin: about ₹82,000 to ₹84,500 (expiry day).
- The credit is about 6 % of the open-day margin (5.9 % to 6.1 %).
- The 2 x stop frees about a fifth to a quarter of the margin-days (NIFTY puts 84.4 to 64.2).
- Both indices, 2 x stop with the 13:30 close: −20,858 on 268.4 lakh-days, about −78 rupees per lakh-day. NIFTY alone: +27,635 on 134.3 lakh-days, about +206 per lakh-day.
- Whole book held to expiry (the margin lane's L3, one lot of every position): NIFTY mean ₹2.29 lakh, largest ₹5.40 lakh; SENSEX mean ₹2.38 lakh, largest ₹5.58 lakh. Both indices added by date (62 days): mean ₹4.47 lakh, 90th percentile ₹6.98 lakh, largest ₹7.59 lakh (29 Sep). No day above ₹8 lakh.

## 3. Limits

Each position is priced alone for the arms; positions held together need less than the sum. The whole-book series exists only for positions held to expiry. Six expiry days still use the Stage 4 rule for the ELM base and may be rerun (TD-MG1-NEW-1). Thirteen used weeks.
