# SPOT-1 — spot candles: how often a candle is taken out the other way

**Version 0.1, FOR FREEZE. Sun 20 Dec 2026. Engine lane, S110. Tag T2 (research). Counting stage only.**
Raised by the operator 20 Dec 05:49 and 05:57 IST. No code is written and nothing is read until the
operator writes "freeze" and separately authorises the read.

## 1. The question

For the index itself (NIFTY, SENSEX), on three candle sizes: when a candle has closed, how often does
price later go through its **other** end (a green candle's low, a red candle's high)? Does the answer
change with how much of the candle is body? No trade, no option, no Board reading is joined at this stage.

## 2. Data

- Source: `hist_spot_bars_5m`, read-only, on the box, outside market hours. About 41,000 rows on the
  last register entry; the run prints the dates it actually holds before any count.
- `bar_ts` is treated as plain IST (rule 16). Pages of 1,000 rows (rule 15). `data_contamination_ranges`
  is read first; days inside a registered range for this table are dropped and listed (rule 13).
- A session is used only if it has its 09:15 bar, its 15:25 bar and at least 72 of 75 bars. Dropped
  sessions are counted and listed by date.
- Window: from the first session held to **26 Nov 2026 (NIFTY)** and **30 Nov 2026 (SENSEX)**. The code
  refuses any later day. Spot is the index level, so no Q1-R reserved day is read. The read is entered
  in the Q1-R access register before it is run.

## 3. Candles

| Size | Built from | Per period |
|---|---|---|
| 75-minute | 15 five-minute bars | 5 per session: 09:15, 10:30, 11:45, 13:00, 14:15 |
| Daily | all bars of a session | 1 |
| Weekly | all sessions Monday to Friday | 1; a week with fewer than 4 sessions is kept and flagged |
| First 45 minutes (extra) | 09:15 to 10:00, 9 bars | 1; the only intraday candle known at a 10:00 entry |

Open = first bar's open, close = last bar's close, high and low = the extremes. Green if close > open,
red if close < open; equal is dropped and counted.

## 4. Body share — no single number

Body share = |close − open| ÷ (high − low). It is reported in six fixed bands, so the reader sees the
whole curve and no threshold is chosen:

`under 25 %` · `25–50 %` · `50–75 %` · `75–85 %` · `85–95 %` · `95 % and over`

## 5. What is counted after each candle

Looking only at bars **after** the candle's last bar, in five-minute order, which end goes first:

- **TAKEN OUT** — price trades beyond the candle's other end first.
- **CONTINUED** — price trades beyond the candle's own-direction end first.
- **NEITHER** — both ends hold to the end of the look-ahead.
- **SAME BAR** — both ends go in one five-minute bar; counted apart, never assigned.

Also counted, separately: **closed through** — a later candle of the same size closes beyond the other end.

| Candle | Look-ahead |
|---|---|
| 75-minute, first 45 minutes | rest of the same session; and to the end of the next session |
| Daily | next 1, 2, 3 and 5 sessions |
| Weekly | next 1 and 2 weeks |

## 6. Size control

A large candle's other end is further away. Size = the candle's range ÷ the median range of the previous
20 candles of the same kind (for 75-minute candles, the same time slot on the previous 20 sessions).
Three fixed groups, set now: `small` under 0.75, `usual` 0.75 to 1.25, `large` over 1.25. Candles without
20 earlier ones are reported only in the unsplit tables.

## 7. What is reported

Per index, per candle size, per look-ahead: a table by body band and colour of count, TAKEN OUT %,
CONTINUED %, NEITHER %, SAME BAR count, closed-through %, each percentage with its 95 % range. The same
table again inside each size group. For 75-minute candles, also by time slot. A percentage is printed
only on 20 or more candles; below that, the count alone. No label, no verdict, no rule is drawn here.

## 8. Controls

- The test builds bars by hand and asserts that a candle's band uses only its own bars and that its
  outcome uses only later bars; a version that lets one later bar into the candle must fail (rule 0a).
- A TAKEN OUT share of 0 % or 100 % on 20 or more candles is reported as a defect to be explained first.
- One run. Figures are recorded whether or not they suit the trade. Nothing here authorises a trade.

## 9. Expectations, written before the run

1. On all three sizes, TAKEN OUT falls as the body band rises.
2. Inside one size group, the gap between the bands at 75 % and over and the bands under 50 % is less
   than half the gap in the unsplit table: size explains most of it.
3. 75-minute candles at 75 % body and over are taken out within the same session less than one time in three.
4. Daily candles at 75 % body and over are taken out within 5 sessions between 35 % and 50 % of the time.
5. Green and red: no expectation held.
6. Weekly: too few candles in the upper bands to print a percentage.

## 10. Later steps (registered, not defined)

What comes before a high-body candle; wick and close-location properties; engulfing and inside candles;
levels and pools (previous day's and week's high and low, the first candle's ends, equal highs and lows:
reverse or break). Each needs its own text and freeze. Experiments 23, 34, 35 and 39 are not reused.
