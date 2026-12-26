# Paper trades — SENSEX 15-Oct-2026 weekly expiry (Marketview-based)

Sensibull draft portfolio **"Meridian 09/10/26"** (paper). Lot 20, 5 lots = qty 100. Capital basis: peak capital deployed this week (convention from week 1; figure to be recorded). Charges: 0.15% of premium turnover. Week-1 working rules apply (see `claude/paper_trades_SENSEX_08Oct_expiry.md`).

---

## Day 1 — Fri 09-Oct (4DTE)

**Market:** 08-Oct fell from about 72,700 to a 71,330 low. On 09-Oct it opened 71,914 (gap +0.45%, filled) and rallied about +950 to **72,544.66 (+1.33%)**, through the 72,500 call wall. Chart levels: resistance 72,731.93, support 71,775.11.

### Book at 15:19–15:20
| Strike | Status | Qty | Avg | LTP | P&L |
|---|---|---|---|---|---|
| 70900 PE | closed | — | — | 82.20 | **+21,950** |
| 71200 PE | closed | — | — | 111.10 | +6,920 |
| 72900 CE | closed | — | — | 355.05 | −810 |
| 73300 CE | closed | — | — | 200.50 | −645 |
| 73600 CE | closed | — | — | 123.45 | +605 |
| **B 71800 PE** | open | +100 | 213.55 | 208.75 | −480 |
| **S 71900 PE** | open | −100 | 221.60 | 231.05 | −945 |
| **S 73500 CE** | open | −100 | 176.05 | 142.55 | +3,350 |
| **B 73700 CE** | open | +100 | 94.95 | 101.45 | +650 |
| **Total** | | | | | **+30,595** (booked +28,020 · open +2,575) |

### Overnight structure: 71800/71900 bull put spread + 73500/73700 bear call spread
| | |
|---|---|
| Open-leg credit | 89.15 (put spread 8.05 · call spread 81.10) |
| Max profit (71,900–73,500 at expiry) | **+36,935** |
| Worst case (≥73,700) | **+16,935**: the week is locked green |
| Below 71,800 | +26,935 |

### Marketview at 15:15 (front expiry 15-Oct, 4 sessions)
| Read | Value |
|---|---|
| Net γ | **−0.23 of gross (short γ)**, spot in an amplifying pocket |
| Flip | **72,926**, +0.53% above spot |
| Corridor | 72,000–72,500. **Spot is above the 72,500 call wall** (broken today) |
| Pin | 72,000 (= put OI wall), 9.3%, lead 2.8 pts: not settled |
| IV · VIX | 12.7 · 14.42 (VIX −0.86) |
| Priced move | ±970 (±1.34%), so about 71,575–73,515 |
| Futures | 72,828, basis +311 |

### Read
- **Call spread:** the short 73,500 sits at the top of the priced move (73,515), above the flip. Good placement.
- **Put spread:** the short 71,900 sits just under the 72,000 put wall and pin. That matches week 1's edge of selling puts under the wall. At 100 wide with an 8-point credit, it's a token position: worst −1,085.
- **Regime:** short γ with spot below the flip, so moves extend. Today's +950 was one. The 72,500 call wall has already given way.
- **Weekend:** three days to Monday, and the risk is defined both ways. Worst case is still +16,935.

### Stops, set now (rule 7: set once at entry)
- **Call spread:** close when the **call OI wall steps up to 73,500 or higher on two consecutive runs**, or on a **5-min close above 73,300**. Max loss on this leg alone is −11,085.
- **Put spread:** no stop; worst case −1,085.
- **Monday:** no action on the 09:15 cycle (rule 1).

### Open items
- Capital basis for this week (peak deployed).
- Entry and exit times and fills for 70900 PE, 71200 PE, 72900 CE, 73300 CE and 73600 CE (Orderbook).
