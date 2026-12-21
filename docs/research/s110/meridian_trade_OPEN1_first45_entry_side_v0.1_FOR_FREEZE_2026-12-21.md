<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_OPEN1_first45_entry_side_v0.1_FOR_FREEZE_2026-12-21.md -->

# OPEN-1: the first 45 minutes as the choice of side at entry. v0.1 FOR FREEZE

Engine lane, Mon 21 Dec 2026, 07:46 IST (read from the clock). Asked for by the operator at 07:45 IST ("lets go"). **Not frozen until the operator writes "freeze". No code written, nothing read.**

**Exploratory, and weaker than usual.** It uses the same thirteen weeks and the same 184 positions on which PM-1 stage 2 found the first-45-minutes reading (register addendum 82). It can show the idea failing; it cannot confirm it. It changes nothing in ENTRY-1, its forward run, the 2 x stop or Q1-R. It authorises no trade.

## 1. Question

The baseline opens a put spread and a call spread at 10:00. The day's first 45 minutes ends at 10:00. Had only the side that candle favoured been opened, what would the thirteen weeks have been, and is that better than choosing the side at random?

## 2. The candle

From the one-minute index snapshots of the entry day: open is the first snapshot at or after 09:15, close the last before 10:00, with the highest and lowest between. GREEN if close is above open, RED if below, NONE if equal or if there are fewer than 30 snapshots in the window. Strong: the body is 75 % or more of the range. It is complete before the 10:00 entry.

## 3. Positions and results

The 184 baseline positions as they stand (0.30 delta, 1 % wide, one lot, 2 x stop, 13:30 expiry-day close), each with its recorded result. Nothing is repriced. Per index, 46 entries with a put spread and a call spread at each.

## 4. The arms

| Arm | At each entry |
|---|---|
| BOTH | both sides (the baseline) |
| OPEN-SIDE | GREEN: the put spread only. RED: the call spread only. NONE: nothing |
| MIRROR | the other side of OPEN-SIDE's choice |
| STRONG | OPEN-SIDE, only where the candle is strong |
| WITH ENTRY-1 | the 21 positions ENTRY-1 took, split by whether the candle favours the side taken (described only: too few to judge) |

## 5. How it is judged (fixed now)

Measures, per index and for both together: rupees; wins; stops; the sum of losing positions; the worst expiry week; rupees per position.

1. **Against its mirror:** OPEN-SIDE less MIRROR in rupees, and in how many of the 13 expiry weeks OPEN-SIDE did better.
2. **Against random sides:** at the entries where OPEN-SIDE holds a position, one side is drawn at random at each, keeping OPEN-SIDE's own number of put spreads and call spreads; 20,000 draws an index, seed 20261221. OPEN-SIDE's **place** is the per cent of draws it strictly beat, on rupees and on the sum of losses.

| Place | Reading |
|---|---|
| 95 or more | above random |
| 80 to under 95 | above most random draws |
| under 80 | not told apart from random |

Positions of one expiry week move together, so the true spread of random outcomes is wider than the draws show. A reading of "above random" here is a reason to carry the rule to unused weeks, and nothing more.

## 6. Database access

One read: `market_spot_snapshots`, 09:15 to 10:00 IST, on the baseline's entry days only (24 Aug to 26 Nov for NIFTY, to 30 Nov for SENSEX). No reserved Q1-R day; the code refuses any. Entered in the Q1-R access register before the run. Printed: counts and rupees. No index level.

## 7. Expectations, written before any figure

1. OPEN-SIDE beats MIRROR in rupees on both indices.
2. OPEN-SIDE's place on rupees is above 50 on both indices and reaches 95 on neither.
3. OPEN-SIDE does better than MIRROR in 7 or more of 13 weeks on SENSEX.
4. STRONG has too few positions (under 15 an index) to say anything.

## 8. Limits

Thirteen used weeks, about 26 index-weeks of independent information. The candle was chosen because of a result on these same positions. The rule opens one spread where the baseline opens two, so it holds half the exposure; rupees per position is shown beside totals for that reason. The side favoured at 10:00 is held for up to four sessions; nothing here says the open's direction lasts that long.
