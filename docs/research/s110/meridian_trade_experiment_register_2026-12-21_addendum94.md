# MERIDIAN TRADE experiment register — addendum 94 (Mon 21 Dec 2026, 10:33 IST, read from the clock)

**OPEN-1X: result. Verdict by the frozen table: MIXED.** The first test of the programme on data no earlier result had touched: 1 Apr 2025 to 30 Mar 2026.

Run: `run_open1x.py` v1.1, box on `a7cec49` (PR #98), 09:18 to about 10:30 IST in market hours by the ruling of addendum 92; exit 0, all twelve checks YES. Evidence `runtime/s1/OPEN1X-entries.json`, sha256 `6e1d3344a3a579633971db1c4fa0ecca28cbb10b9fdec8e6dc4c914e0663b8f7`. Crossing allowance measured from the thirteen weeks: NIFTY 0.10, SENSEX 0.30 a leg each way. One lot (NIFTY 75, SENSEX 20), 2 x stop, 13:30 expiry-day close.

## 1. The arms

| | Positions | Rupees | Won | Stopped | Sum of losses | Worst week | Per position |
|---|---|---|---|---|---|---|---|
| **NIFTY** both sides | 384 | −64,092 | 218 | 160 | −637,727 | −46,032 | −167 |
| NIFTY OPEN-SIDE | 192 (100 puts) | **−13,615** | 114 | 74 | −301,085 | −23,708 | −71 |
| NIFTY MIRROR | 192 | −50,477 | 104 | 86 | −336,642 | −25,724 | −263 |
| **SENSEX** both sides | 375 | −54,991 | 209 | 160 | −539,025 | −24,573 | −147 |
| SENSEX OPEN-SIDE | 188 (95 puts) | **−1,199** | 110 | 76 | −250,935 | −12,863 | −6 |
| SENSEX MIRROR | 187 | −53,792 | 99 | 84 | −288,090 | −18,202 | −288 |
| **Both** both sides | 759 | −119,083 | 427 | 320 | −1,176,752 | −46,032 | −157 |
| Both OPEN-SIDE | 380 | **−14,814** | 224 | 150 | −552,020 | −23,708 | −39 |
| Both MIRROR | 379 | −104,269 | 203 | 170 | −624,731 | −25,724 | −275 |

53 expiry weeks an index; 192 and 189 entries; candles 100 green and 92 red (NIFTY), 95 and 94 (SENSEX). Left out: SENSEX two days with no option bars at 10:00 and three positions not opened or not closable.

## 2. The frozen judgement

| | NIFTY | SENSEX | Both |
|---|---|---|---|
| OPEN-SIDE less MIRROR, rupees | +36,862 | +52,593 | +89,456 |
| Weeks OPEN-SIDE better / MIRROR better | 31 / 22 | 33 / 20 | |
| Gap an entry | +192 | +280 | |
| Place among 20,000 random sides, rupees | 72.2 | 78.0 | 82.9 |
| Place, sum of losses | 80.9 | 82.7 | 90.0 |

CARRIES needs both gaps positive (met), 80 or more on rupees for each index (**not met**: 72.2 and 78.0) and 95 or more together (**not met**: 82.9). DOES NOT CARRY needs neither gap positive or under 80 together (not met). **MIXED.**

## 3. What the description shows (not part of the verdict)

- **The two halves disagree.** Gap Apr to Sep 2025: NIFTY +93,995, SENSEX +96,028. Oct 2025 to Mar 2026: NIFTY −57,132, SENSEX −43,435. In the second half the candle's side was the worse side on both indices.
- NIFTY by side sold: calls +115,105, puts −78,243. After a green open the NIFTY put spread did worse than the call spread it left alone. SENSEX: calls +32,367, puts +20,226.
- By sessions left the two indices disagree (NIFTY best at one left and negative at three; SENSEX the reverse).
- **The trade itself lost money in that year.** Both sides blind lost 119,083; the rule's side lost 14,814. The rule removed about seven eighths of the loss and did not make a profit.

## 4. Expectations (frozen text, section 8)

| # | Expectation | Result |
|---|---|---|
| 1 | OPEN-SIDE beats MIRROR on both indices | **Held** |
| 2 | Gap an entry between a quarter and three quarters of the thirteen weeks' (about 1,600) | **Wrong: smaller.** +192 and +280, about an eighth and a sixth |
| 3 | MIXED or CARRIES; CARRIES at one chance in three | **Held** (MIXED) |
| 4 | Both sides blind loses on each index | **Held** |

## 5. What it says

1. The first 45 minutes does pick the better side more often than not on unseen data: both indices, about three weeks in five, ahead of roughly three quarters of random choices on each index and five in six together. That is real and modest. It is not confirmed by the bar set in advance.
2. It is not stable: a strong first half, a reversed second half, then the strong thirteen weeks of autumn 2026. Something that changes with the period decides whether the open's direction carries.
3. On its own it is not a way to make money: with it, the baseline spread about broke even in that year; without it, it lost heavily.
4. The thirteen weeks overstated the effect by a factor of six to eight per entry.

## 6. Limits that bear on the reading

Traded prices with a measured allowance, not quotes; stops are where that matters most (stopped 42 % of positions here against 36 % to 48 % on the thirteen weeks). One lot size for the whole year. This year is now seen: any further cut of it (by regime, by gamma, by month) is no longer a test on unseen data. Still untouched: April to early May 2026 option bars, June to August 2026, and days going forward.

## 7. No variant

By the frozen text no variant of the rule is tried on this year after the result. The engine's question for a later, separately registered test: whether a reading known at 10:00 (the sign of net gamma, which the old data also holds) tells the periods where the open's direction carries from those where it fades.
