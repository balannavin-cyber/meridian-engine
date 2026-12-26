# Paper trades — SENSEX 08-Oct-2026 weekly expiry (Marketview-only)

Sensibull **draft portfolio** (paper), "My Strategy". Basis: decisions taken **purely from what Navin saw on Marketview** — no other tool. Running log, one section per day, 5 → 8 Oct.
Lot = 20 (5 lots = qty 100). **Capital basis: ₹11.5L notional, the peak capital deployed this week** (the minimum a 5-lot short strangle needed on Day 1). Overnight with hedges, deployed capital was under ₹3L. 2% of the basis = **₹23,000** max loss per setup.

---

## Day 1 — Mon 05-Oct (3DTE)

### Entry (by 10:38)
| Leg | Side | Lots | Avg | LTP 10:38 | P&L 10:38 |
|---|---|---|---|---|---|
| 08-Oct 71900 PE | Sell | 5 | 270.10 | 313.90 | −4,380 |
| 08-Oct 73100 CE | Sell | 5 | 256.50 | 177.80 | +7,870 |

Short strangle, credit 526.60 × 100 = **₹52,660**. Spot ~72,238. P&L at 10:38 **+3,490**. Naked both sides at this point (undefined risk).
Strikes vs spot: 71900 = −0.47 %, 73100 = +1.19 %. Priced move on Marketview (ATM straddle 943.35) = ±1.30 % → ~71,280 / ~73,155; call sat at the edge of the priced move, put well inside it.

### Marketview SENSEX reads on record today (from S90 live check, not from Navin's screen)
| Time | Read |
|---|---|
| 10:20 run | Corridor degenerate 72,500–72,500 (put wall above spot); next cycle **72,000–72,500** |
| ~10:38 | Net γ **−1.1L Cr (short γ)**; max pain 72,500 |
| 15:08 | Net γ **+41,871 Cr (long γ)**; L3 flip **72,194**; max pain 72,400 |
| 15:39 | Net γ **+86,005 Cr (long γ)** |

⚠ **MV-1:** the Home FLOWS line (dealer BUY/SELL per ±1 %) was **direction-inverted until the 15:39 fix**. Any entry/adjustment read off that line before 15:39 used the wrong direction. Header FLIP %-from-spot (MV-2) and Context MAX PAIN distance (MV-3) also had wrong signs all session.

### Adjustments during the day (exact times not on screen)
- **73100 CE bought back** — booked **+11,305** (exit ≈ 143.45).
- **72000 CE** — opened and closed intraday, booked **+1,455** (side/prices not visible; Orderbook tab not captured).
- **71500 PE bought**, 5 lots @ **208.20** — hedge on the short put.

### Close position (15:45) — SENSEX 72,382.47 (+0.66 %)
| Leg | Qty | Avg | LTP | Unbooked | Booked |
|---|---|---|---|---|---|
| B 71500 PE | +100 | 208.20 | 170.85 | −3,735 | 0 |
| S 71900 PE | −100 | 270.10 | 273.65 | −355 | 0 |
| 72000 CE | 0 | — | 647.75 | 0 | +1,455 |
| 73100 CE | 0 | — | 148.00 | 0 | +11,305 |
| **Total** | | | | **−4,090** | **+12,760** |

**Day P&L +8,670.** Carrying a **71900/71500 bull put spread**, net credit 61.90.

| Metric | Value |
|---|---|
| Max profit (≥71,900 at expiry) | +18,950 |
| Max loss (≤71,500) | −21,050 (1.83% of ₹11.5L, inside the 2% cap of ₹23,000) |
| Breakeven (incl. booked) | 71,710 (−0.9 %) |
| Greeks | Δ +10.22 · Γ −0.0054 · Vega −394 · θ +830/day |

### Day-1 notes
- Shape of the day: sold both sides off the 72,000–72,500 corridor → spot rallied → harvested ~44 % of the call premium → rolled risk to the put side only, then capped it with a wing. Net result: undefined-risk strangle turned into a defined-risk, mildly bullish spread overnight.
- Hedge bought after entry, not at entry — consistent with the "sell gamma early, buy wings late" pattern in the Ashwin analysis.
- The short 71900 PE gained only ~3.5 pts of decay vs entry despite spot +0.66 %; the put's value held up (IV/skew), so the put side has done no work yet.
- Regime flipped short γ (morning) → long γ (afternoon) on Marketview; spot closed ~190 pts above the L3 flip (72,194).
- Overnight: defined risk, 1.83% worst case. Gap-down below 71,500 = full loss.

### Missing for Day 1 (to fill)
- Entry and adjustment timestamps.
- 72000 CE: side, entry/exit prices.
- What on Marketview triggered each action (pin / wall / flip / flow line).

---

## Day 2 — Tue 06-Oct (2DTE)

SENSEX close **73,067.81 (+0.95 %, +685)**. Marketview's last γ run was 15:20 at spot **72,943.9**, so ~**+124 pts printed in the 15:20–15:30 closing window**, after the last gamma read.

### Trade book, EOD (from Sensibull, read 07-Oct 07:44, so LTP = 06-Oct close)
| Leg | Qty | Avg | Exit / LTP | Booked | Unbooked | Note |
|---|---|---|---|---|---|---|
| 71900 PE (short, Day 1) | 0 | 270.10 | exit ≈ **167.85** | +10,225 | — | bought back early |
| 71500 PE (long wing, Day 1) | 0 | 208.20 | exit ≈ **34.45** | **−17,375** | — | held hours after its short was closed |
| 72200 PE | 0 | — | — | +10,075 | — | sold under the rising floor, covered (+100.75/unit) |
| 72400 PE | 0 | — | — | +2,615 | — | same, rolled up (+26.15/unit) |
| S 73000 CE | −100 | 191.00 | 329.30 | — | **−13,830** | sold early in the day; not cut |
| S 73000 PE | −100 | 377.90 | 330.00 | — | +4,790 | added late → 73000 straddle |
| B 72600 PE | +100 | 210.80 | 175.15 | — | −3,565 | wing, 15:12 |
| B 73300 CE | +100 | 174.10 | 195.10 | — | +2,100 | wing, 15:12 |
| Day-1 closed legs | | | | +12,760 | | |
| **Total** | | | | **+18,300** | **−10,505** | **+7,795** |

**Day-2 P&L −875** (total moved +8,670 → +7,795). Booked today +5,540.

### Overnight book: 72600 / 73000 / 73300 iron fly (unbalanced wings)
| Metric | Value |
|---|---|
| Open-leg credit | 184.00 (191 + 377.90 − 210.80 − 174.10) |
| Max profit (pin 73,000) | **+36,700** total |
| Worst case (≤72,600) | **−3,300** total (−0.29% of ₹11.5L) |
| Any close ≥73,300 | **+6,700** total |
| Lower breakeven | 72,633; no upper breakeven |

Risk is now small and lop-sided **to the downside**: everything below ~72,900 gives back the day's booked gains.

### Marketview SENSEX at the close (15:20 run, read 07-Oct 07:52)
| Read | Value |
|---|---|
| Regime | **net γ −3.26L Cr, −0.14 of gross → short gamma**, "amplifying pocket" |
| Flip | +0.10 % above 72,944 → **≈73,017**, i.e. on the fly's centre |
| Corridor | put wall **72,500** (also the largest-γ strike) – call wall **74,000** |
| Pin | **72,500**, 8.4 % of gross, lead 2.3 pts; pin score **29/100**, so not settled |
| Max pain | 72,800 (Home) / 72,900 (Structure) |
| Straddle | ±673 (≈0.92 %); front IV 14.5, back 12.4; VIX 13.54 |
| Flows (post MV-1 fix) | −1 %: SELL 3,261 Cr · +1 %: BUY 3,261 Cr, so dealers trade with the move |
| Navin's intraday read | **put floor rising from ~72,100 to 72,500 through the day** |

### The close ladder (15:20 run, Board → Gamma, signed net γ per strike, Cr)
| Zone | Strikes |
|---|---|
| **Dampening (+γ), above flip 73,015** | 73,000 **+71k** · 73,100 +43k · 73,200 +67k · 73,300 +63k · 73,500 **+1.3L** · 73,600 +1.1L · 73,800 +77k · 74,000 call wall +1.1L |
| **Amplifying (−γ), below flip** | 72,900 −18k · 72,800 **−1.1L** · 72,700 −83k · 72,600 **−1.5L** · 72,500 put wall/γ-conc **−2.0L** · 72,400 −89k · 72,300 −90k · 72,000 −1.2L · 71,500 −74k |

The board splits cleanly at the flip: everything above 73,015 dampens and everything below amplifies.

### MERIDIAN replay (07-Oct, from the box: `scratch/s91_1006/replay_1006.csv`, 73 cycles, mids = (bid+ask)/2)

**What the system showed, in order**
| IST | Spot | Put wall | Call wall | Net γ | Pin | Flip | Your action |
|---|---|---|---|---|---|---|---|
| 09:15–09:20 | 72,514 → 72,470 | 72,000 | 74,000 | **+** | **73,000** | n/a | **Sold 73000 CE @191** (mid 194 / 185) |
| **09:30** | ~72,55x | **72,000 → 72,500** (the only step of the day; held to the close) | | + | 73,000 | n/a | — (CE mid 201.10) |
| 09:35–09:45 | 72,554 → 72,548 | 72,500 | | **turns − at 09:40** | 73,000 | 72,629 | **Bought back 71900 PE @167.85**; 71500 PE wing left on |
| 11:10 | | 72,500 | | − | | | CE mid first ≥ 1.5× (288.35) |
| **12:45** | 72,956 | 72,500 | | − | **72,500** | n/a (history gap) | **Sold 73000 PE @377.90** → naked short straddle |
| 15:10–15:15 | 72,902 → 72,944 | 72,500 | 73,000/74,000 | − | 72,500 | 73,019–73,080 | Bought 72600 PE @210.80, 73300 CE @174.10; **sold 71500 PE @34.45** |

72200 PE and 72400 PE fill times are not established (only their net per-unit gains are known).

**Corrections to the earlier read (above, written before the data):**
- The put wall did **not** climb 72,100 → 72,500 through the day. It made **one jump, 72,000 → 72,500 at 09:30**, and sat there.
- The 73000 CE was sold **in the first 5 minutes**, at the then-pin (73,000) with net γ still positive. The sale itself was defensible on the board; the timing (before 09:45) was not. The error was **not cutting when the wall jumped at 09:30 and γ went negative at 09:40**.
- The 73000 PE went on at **12:45, not late**. From 12:45 to 15:10 the book was a **naked short 73000 straddle in negative gamma**, with the pin already at 72,500. That is the largest unhedged risk of the week so far.
- The wing (71500 PE) was orphaned for **~5.5 hours** (09:35–09:45 → 15:10).

### Did vs should have done (rupees at the 15:20 marks, qty 100; Day-2 legs only)
| | What you did | What the board said | Should have | Difference |
|---|---|---|---|---|
| 71900/71500 spread | Short closed 09:35–09:45, wing sold 15:10 | Wall just stepped to 72,500 under spot | Close both legs in the same order | **+₹5,950 to +₹6,520** |
| 73000 CE | Sold 09:15–09:20, held | Pin 73,000, γ +; then wall 72,500 at 09:30, γ − at 09:40 | Don't sell before 09:45. If on, cut at 09:30 (mid 201.10, cost ₹1,010) | Cut at 09:30: **+₹12,820**. At the 1.5× stop (11:10): +₹4,095 |
| 73000 PE | Sold 12:45 to make a straddle | γ −, pin 72,500, no flip read | Don't add short gamma to repair a loser; if a straddle at all, centre it on the 72,500 pin | No CE and no PE: **+₹9,040** |
| 72200 / 72400 PE | Sold under the 72,500 wall, covered | Wall 72,500 held all day | ✓ right trade | +₹12,690 |
| Wings 15:10 | Bought 72600 PE / 73300 CE | Before the auction | ✓ | Capped worst case at −₹3,300 |

Actual Day-2 legs: **−₹4,965** (lifetime P&L of the legs open or traded on 06-Oct; equals the +7,795 total minus Day-1's +12,760 booked). Pairing the spread plus the 09:30 CE cut is roughly **+₹14,000** instead (mid-price estimate, legs treated as independent).

**The one rule from Day 2:** when the wall moves *against* a short, that cycle is the stop. Here it was one print, at 09:30, costing ₹1,010.

### Data gaps on 06-Oct (from the replay)
- `signal_snapshots` is unreadable by `merdian_ro`: RLS is on and the only policy is scoped `TO anon`, so it returns 0 rows silently. ~22k rows exist.
- `gex_cycle_history` (first live day): 64 of 77 cycles. Missing 09:00–09:05, 10:40–10:45, 12:05–12:15, 12:45–12:50, 13:40–13:45 and 14:05–14:10, in consecutive runs, which suggests failed writer runs.
- Repriced flip NULL on 16 cycles; no gamma cycle at 13:55, 15:25 or 15:30. 1-min spot stops at 15:14 (ADR-022), so the closing auction isn't visible.

### Marketview items seen this morning (for the S90/S91 list)
- Structure header: **+1,034.21 (+1.44 %)**, measured against **71,909.7**, the 01-Oct close. It is two sessions stale after the 02-Oct holiday, so TD-S88-NEW-1 reappears on this page.
- Home: **−123.9 (−0.17 %)**, spot from the 15:20 γ run against the 06-Oct close, pre-open.
- Max pain **72,800 (Home) vs 72,900 (Structure)**; Structure MAX Γ shows "—".
- The last γ run is at 15:20, so the board never sees the closing auction (here +124 pts).

### Not established
- **Per-cycle 06-Oct walls, flip, pin and net γ.** Marketview shows only the latest run, and the board has no intraday history view, so the floor's rise (~72,100 → 72,500) is Navin's read, not a pulled series. ADR-030 per-cycle history would answer it.
- **Exact fill times for each leg.** The Sensibull Orderbook tab has them.

## Day 3 — Wed 07-Oct (1DTE) — all positions closed 15:06

**Day P&L +7,310** (total +7,795 → **+15,105**, all booked). SENSEX at the close of the book 72,572.56 (−0.68%). Expiry day (08-Oct) not traded.

### Timeline (IST)
| Time | Board (Marketview) | Action |
|---|---|---|
| 09:15 run | Pin 72,000 (8.2%), corridor 72,000–73,000, net γ −0.21, IV 17.9 (RBI 10:00) | — (opening cycle; least reliable) |
| ~09:30 | Same read | **Closed 73000 PE + 72600 PE as a pair** on Claude's call; held the 73000/73300 bear call spread |
| 09:45 | Board flips: net γ +0.04, **pin 73,000** (9.9%), corridor 72,500–73,000, flip 72,623 at spot | — |
| 10:15 | Pin 73,000 firming (11.3%, lead 4.4), net γ +0.08, IV 16.8 (post-RBI crush) | — |
| ~10:25 | Same | **Re-sold the 73000/72600 put spread @ 200.30** → fly back on: credit 217.20, max +32,045, worst −7,955, BE 72,680 |
| 10:35–10:45 | **Pin contested:** 72,500 (lead 1.7) → 73,000 (lead 0.8); net γ −4.2L → +3.4L | Hold (rule: act only on a 3+ pt lead for two runs) |
| 12:20 | **Put OI wall 72,500 → 72,000**, flip up to 72,949 (spot below), net γ −0.08, pin 72,500 (lead 1.1) | Stop tightened to a 5-min close < 72,700 for the put pair |
| 12:27–15:06 | Not read by Claude | Further trades (72200 PE, 72400 PE, 72800 CE, 73500 CE); everything closed 15:06 |

### Book at close (lifetime booked P&L per strike, qty 100)
| Strike | Booked | Strike | Booked |
|---|---|---|---|
| 72600 PE | **+22,190** | 73000 PE | **−30,585** |
| 72200 PE | **+17,950** | 71500 PE | −17,375 |
| 73100 CE | +11,305 | 73300 CE | −12,485 |
| 71900 PE | +10,225 | | |
| 73000 CE | +8,220 | | |
| 72800 CE | +2,640 | | |
| 72000 CE | +1,455 | | |
| 73500 CE | +875 | | |
| 72400 PE | +690 | | |
| **Total** | | | **+15,105** |

### Day-3 notes
- **The 09:30 put-pair close was Claude's error.** It came from the 09:15 opening cycle. Re-entering at 10:25 cost about ₹4,700 of max profit (36,700 → 32,045) and widened the worst case from −3.3k to −8k.
- **The pin was never settled.** Three leader changes in 30 minutes, with leads of 0.8–4.4 pts, and by 12:20 the put OI wall had moved down to 72,000. Spot was 72,572 at 15:06, below the 72,600 wing.
- **Exiting the fly at 15:06 was an error by Navin's own assessment.** It was a low-risk, defined structure (worst case −7,955, 0.69% of basis) with one session left and the pin contested between 72,500 and 73,000. Closing gave up the expiry outcome to protect a loss that was already capped.
- Trades between 12:27 and 15:06 aren't timestamped here (Orderbook not captured).

## Day 4 — Thu 08-Oct (expiry)
**+5,335** (strategy total moved +15,105 → **+20,440**, all booked, per the Sensibull draft read 09-Oct 15:19). Trades not captured; send the Orderbook to fill this in.

---

## Week result (5–8 Oct, 4 sessions; 02-Oct holiday)

| Day | P&L | Running |
|---|---|---|
| Mon 05-Oct (3DTE) | +8,670 | +8,670 |
| Tue 06-Oct (2DTE) | −875 | +7,795 |
| Wed 07-Oct (1DTE) | +7,310 | **+15,105** |
| Thu 08-Oct (expiry) | +5,335 | **+20,440** |

**Final: +₹20,440 gross = 1.78% on the ₹11.5L basis** (charges on all fills pending the Orderbook; known fills to 07-Oct: ₹694). Through 07-Oct it was +₹15,105 (1.31%). Largest overnight risk: −21,050 (1.83%, Day 1), inside the 2% cap. 12 strikes traded.

### Turnover and charges (convention: charges = 0.15% of total premium turnover, buy + sell)
| | Value |
|---|---|
| Known-price fills (18; 7 strikes) | sold ₹2,27,230 · bought ₹2,35,735 · **turnover ₹4,62,965** |
| Charges on known fills (× 0.0015) | **₹694** |
| Not yet included | 72000 CE, 72200 PE, 72400 PE, 72800 CE, 73500 CE (fills not captured; need the Orderbook) |
| Net P&L to date | +₹15,105 gross − ₹694 = **+₹14,411** (before charges on the five missing strikes) |

### Errors committed (Navin's list, 07-Oct)
1. **Got the direction wrong.**
2. **Took positions too early.** The 73000 CE was sold at 09:15–09:20 on 06-Oct, in the first 5 minutes, before the 09:30 put-wall step and the 09:40 gamma flip.
3. **Held hedges overnight past their purpose.** The 71500 PE wing was held about 5.5 hours after its short was closed (−17,375).
4. **Took the fly off on the morning of 07-Oct** (the put pair, at about 09:30, on Claude's call from the 09:15 opening cycle) and re-entered at 10:25. That cost about ₹4,700 of max profit and widened the worst case.
5. **Exited the fly at 15:06** despite it being a low-risk, defined strategy with a session left.

### Where the P&L came from
- **Puts sold under the put wall:** 72200 PE +17,950, 71900 PE +10,225.
- **The 73100 CE harvested early on Day 1:** +11,305.
- **The 72600 PE:** +22,190, mostly as the long wing in a falling market.
- **Largest losses:**
  - 73000 PE −30,585: the repair leg, sold in negative gamma, then churned.
  - 71500 PE −17,375: the orphaned wing.
  - 73300 CE −12,485: the call wing.

### Working rules so far (one week of data, nothing pre-registered)
1. No new positions on the 09:15 opening cycle; decide on the 09:45+ board.
2. A wing leaves in the same order as the short it protects.
3. When a wall moves against a short, that cycle is the stop.
4. A PIN label under about a 3-point lead means nothing; act on two consecutive runs.
5. Don't sell the other side to repair a loser.
6. **A defined-risk structure is held to its defined risk. Don't exit it on a mark or a single read.**
7. Set stops once at entry; don't redefine them mid-trade.

### Marketview items raised this week
- **PIN card:** show "contested" when the lead is under a threshold. On 07-Oct it flipped three times in 30 minutes.
- **Pin tab:** top-5 strikes with % of leader. The pin layer isn't built; the data already exists in `gex_cycle_history`.
- **`signal_snapshots`:** unreadable by `merdian_ro` (RLS policy `TO anon` only; about 22k rows).
- **`gex_cycle_history`:** 64 of 77 cycles on its first live day; missing in consecutive runs.
- **Closing auction is invisible:** 1-min spot stops at 15:14, last γ run at 15:20.
- **Narrative contradicts the header:** at 12:20 on 07-Oct the text said "dampening pocket" while the header showed short γ with spot below the flip.
- **Other inconsistencies:**
  - The Structure header's previous close is stale (01-Oct close used on 07-Oct).
  - Max pain differs between Home and Structure (72,800 vs 72,900).
