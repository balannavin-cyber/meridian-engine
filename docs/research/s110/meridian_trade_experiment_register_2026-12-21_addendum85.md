# MERIDIAN TRADE experiment register — addendum 85 (Mon 21 Dec 2026, 08:14 IST, read from the clock)

**OPEN-1: result. EXPLORATORY, IN-SAMPLE: the same thirteen weeks and positions on which the reading was found. It cannot confirm the idea. No trade is authorised.**

Run: `run_open1.py` v1, box on `03630d1` (PR #96), about 08:03 IST; exit 0, all ten checks YES. Evidence `runtime/s1/OPEN1-entries.json`, sha256 `3aa041fe1b15ee2fca30eebedaae475dc2f08ee0a91b39bfa6669b4a7a23a020`.

## 1. The arms (one lot, recorded results, 2 x stop, 13:30 expiry-day close)

| | Positions | Rupees | Won | Stopped | Sum of losses | Worst week | Per position |
|---|---|---|---|---|---|---|---|
| **NIFTY** both sides | 92 | +27,635 | 57 | 33 | −110,314 | −4,320 | +300 |
| NIFTY OPEN-SIDE | 46 (30 puts) | **+51,055** | 34 | 11 | −33,157 | −9,205 | +1,110 |
| NIFTY MIRROR | 46 | −23,420 | 23 | 22 | −77,157 | −14,654 | −509 |
| **SENSEX** both sides | 92 | −48,492 | 46 | 44 | −164,508 | −14,847 | −527 |
| SENSEX OPEN-SIDE | 45 (26 puts) | **+11,623** | 28 | 17 | −58,950 | −5,498 | +258 |
| SENSEX MIRROR | 45 | −59,896 | 17 | 26 | −103,257 | −19,655 | −1,331 |
| **Both** both sides | 184 | −20,857 | 103 | 77 | −274,822 | −14,847 | −113 |
| Both OPEN-SIDE | 91 | **+62,678** | 62 | 28 | −92,107 | −9,205 | +689 |
| Both MIRROR | 91 | −83,315 | 40 | 48 | −180,413 | −19,655 | −916 |

Candles: NIFTY 30 green, 16 red; SENSEX 26 green, 19 red, 1 with too few snapshots (no trade).

## 2. The two judgements fixed in the text

| | NIFTY | SENSEX | Both |
|---|---|---|---|
| OPEN-SIDE less MIRROR, rupees | +74,475 | +71,519 | +145,993 |
| Weeks OPEN-SIDE better / MIRROR better | 8 / 5 | 9 / 4 | |
| Place among 20,000 random sides, rupees | 99.5 | 98.2 | 100.0 |
| Place, sum of losses | 99.6 | 98.3 | 100.0 |
| Reading | above random | above random | above random |

Random rupees, 5th / median / 95th: NIFTY −16,381 / +10,241 / +36,672; SENSEX −57,918 / −27,245 / +3,278. The draws keep OPEN-SIDE's own number of put spreads, so the result is not the mix of puts and calls.

## 3. Against the reading

- **STRONG did worse than the plain rule:** NIFTY 13 positions +6,285 (+483 each); SENSEX 15 positions −3,816. A stronger candle did not give a better side. A simple "momentum carries on" story would have it the other way.
- NIFTY's worst week is worse under OPEN-SIDE (−9,205) than with both sides (−4,320): one side carries the whole of a bad week.
- NIFTY won 34 of 46 (74 %). By rule 0a a win rate above about 70 % is checked as a possible defect: the candle ends before 10:00 (a planted 10:00 snapshot is ignored in the test) and entries are at or after 10:00; no later information is used. It stands as measured, not as trusted.
- The draws treat positions as independent; positions of one expiry week move together, so the places overstate the certainty.

## 4. ENTRY-1's 21 positions by the candle (described only)

NIFTY: candle agrees 7, +10,067, 5 won; opposes 4, +4,586, 3 won. SENSEX: agrees 7, −621, 4 won; opposes 3, −8,104, 0 won.

## 5. Expectations (text, section 7)

| # | Expectation | Result |
|---|---|---|
| 1 | OPEN-SIDE beats MIRROR on both indices | **Held** |
| 2 | Place above 50 on both, 95 on neither | **Wrong:** 99.5 and 98.2 |
| 3 | Better than MIRROR in 7 or more of 13 SENSEX weeks | **Held** (9) |
| 4 | STRONG under 15 positions an index, nothing to say | NIFTY 13, SENSEX 15; it did worse (section 3) |

## 6. What follows

The rule is now fixed in words: at the 10:00 entry, sell only the spread on the side the 09:15 to 10:00 candle favoured. The next step is a test on weeks no result here has touched. `hist_option_bars_1m` holds one-minute option bars with open interest for both indices from 1 Apr 2025 to 7 May 2026 (Data Inventory), wholly before these thirteen weeks. Those are traded prices, not quotes, so the design must state a cost for crossing the spread. To be registered and frozen before any of it is read.
