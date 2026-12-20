# SPOT-1b — does a candle's far end hold better than a plain level at the same distance?

**Version 0.1, FOR FREEZE. Sun 20 Dec 2026. Engine lane, S110. Tag T2 (research).**
Follows SPOT-1 (register addendum 64). Asked for by the operator 20 Dec 06:38 IST ("Go ahead"). No code is written and
nothing is run until the operator writes "freeze". This stage decides whether the candle line continues.

## 1. The question

SPOT-1 showed that a full-bodied candle is rarely taken out the other way soon after. That alone proves nothing: the
far end of a full-bodied candle is simply further from the close. SPOT-1b asks two things, using real bars only (no
made-up series):

- **A. Same distance, other side.** Is the far end broken less often than a level the same distance away on the
  candle's own-direction side?
- **B. Same distance, any moment.** Is the far end broken less often than a level at that distance and on that side
  is broken after any candle of the same kind, whatever its shape?

## 2. Data and scope

Exactly SPOT-1's: `hist_spot_bars_5m`, the same session rules, the same window (ends 26 Nov NIFTY, 30 Nov SENSEX; in
practice the table ends early June 2026), the same candles (75-minute, first 45 minutes, daily). Weekly candles are
left out: too few. No Q1-R reserved day is read; the read is entered in the access register before the run.

## 3. Measures

For a candle with close C and size reference r (median range of the previous 20 candles of the same kind and, for
75-minute candles, the same time slot — as in SPOT-1; candles without it are left out):

- **Far end distance** d = (C − low) ÷ r for a green candle, (high − C) ÷ r for a red one. Side = down for green, up for red.
- **Traded through**: in the look-ahead, some later five-minute bar trades beyond the level. (This is the "ever taken
  out" count SPOT-1 did not have.)
- **Closed through**: some later candle of the same kind closes beyond the level (first-45: later 75-minute candles).
- A level is anything of the form C ± d·r. The far end is one such level; so is its **mirror** (same d, other side).

Look-aheads as SPOT-1: 75-minute and first-45, same session and to the next session's end; daily, 1, 2, 3 and 5
sessions. Only look-aheads wholly inside held sessions count.

## 4. Comparison A — the mirror

Per candle: is the far end broken, is the mirror broken. Reported per body band: both counts, and the candles where
only one of the two broke. z = (far-only − mirror-only) ÷ √(far-only + mirror-only).

## 5. Comparison B — any level at the same distance

For each candle i, the baseline chance p(i) is the share of **all** candles of the same kind and time slot (any body,
candle i included) after which a level at distance d(i), on side(i), measured in that candle's own r, was broken in
the same look-ahead. Reported per body band: observed breaks O, expected breaks E = Σ p(i), O ÷ E, and
z = (O − E) ÷ √Σ p(i)(1 − p(i)).

## 6. Labels (fixed now)

"Strong" = body 75 % and over, the three upper bands together. Twelve primary cells per index: {75-minute same
session, 75-minute next session end, first-45 same session, first-45 next session end, daily 1 session, daily 2
sessions} × {traded through, closed through}. For each comparison, in each primary cell:

- **HOLDS BETTER** — z at or below −2 on both indices.
- **HOLDS WORSE** — z at or above +2 on both indices.
- **NOT SHOWN** — anything else.

Why −2 and no ratio threshold: with about 170 strong 75-minute candles and a 15 % break rate, E is about 26 and one
standard deviation about 4.7, so only a ratio near 0.64 or below can reach −2; at a 40 % rate (next session) about
0.83; for daily candles (about 58) only large effects can show. The detectable size differs by cell, so the label is
set on z and the ratio is reported beside it. Cells too small to reach −2 even at zero breaks are marked CANNOT TELL.

Two cautions written in advance: NIFTY and SENSEX move together, so "both indices" is one sample seen twice, not two
confirmations; and across 24 primary readings about one label would appear by chance alone.

## 7. What decides the line

- HOLDS BETTER under comparison B in at least one 75-minute or first-45 primary cell **and** in the matching cell's
  other measure showing the same sign: the candle line continues to the next steps (bars for June to November; join
  to the 184 stored positions).
- Otherwise: the candle-alone line stops. Only "a level with the chain behind it" stays registered.

## 8. Controls

Rule 0a as SPOT-1: a level's distance uses the candle's own bars and earlier candles only; breaks are read only from
bars after the candle. The test builds bars by hand where the answer is known (a series with no memory must give
NOT SHOWN; a series built so that far ends hold must give HOLDS BETTER), and each has a planted fault.
One run. Recorded whether or not it suits the trade. Nothing here authorises a trade.

## 9. Expectations, written before the run

1. Comparison A: NOT SHOWN in every primary cell.
2. Comparison B, strong candles: O ÷ E between 0.8 and 1.2 in the 75-minute and daily cells; NOT SHOWN.
3. Comparison B, first 45 minutes, strong: O ÷ E below 1 in all four cells, but not reaching the label.
4. Thin-bodied candles (under 25 %): O ÷ E between 0.8 and 1.2.
