# MERIDIAN TRADE experiment register — addendum 64 (Sun 20 Dec 2026, 06:40 IST)

**SPOT-1 counting stage: RESULT. One run, 06:15 IST, box on `8478406` (PR #85), code v1.1, exit 0, checks ALL YES.**
Evidence: `runtime/s1/SPOT1-NIFTY.json` sha256 `b0e9cbdbbb223ed5fa03fae29f8308940d06912a3c4c51131b7c8f0c16519069`;
`SPOT1-SENSEX.json` sha256 `aa3301f1881e0395b12a1967c5bd1ed38c40f254d24c05e2d8672e12303b42dd`; log `runtime/s1/spot1.log`.
All figures below are read from the pasted output. EXPLORATORY. Nothing here authorises a trade.

## 1. What the table holds (not what the register said)

| | NIFTY | SENSEX |
|---|---|---|
| Sessions used | 283, 1 Apr 2025 to 4 Jun 2026 | 279, 1 Apr 2025 to 1 Jun 2026 |
| Stored clock | plain IST 246, true UTC 37 | plain IST 246, true UTC 33 |
| Sessions dropped | 7 (six in May–June 2026) | 10 (all May–June 2026) |

`hist_spot_bars_5m` stops in early June 2026 and loses bars through May 2026. **None of the 13 trade weeks
(24 Aug to late Nov 2026) is in this study.** The table's writer has stopped or is failing: an item for the fix lane.

## 2. Which end goes first (the frozen measure), same-session and next-session look-aheads

TAKEN OUT first, by body share (both colours):

| Body | NIFTY 75-min, same session | SENSEX 75-min, same session | NIFTY daily, 1 session | SENSEX daily, 1 session |
|---|---|---|---|---|
| under 25 % | 37 % (296) | 37 % (282) | 34 % (56) | 33 % (58) |
| 25–50 % | 25 % (330) | 26 % (333) | 36 % (77) | 38 % (74) |
| 50–75 % | 15 % (333) | 15 % (314) | 21 % (89) | 19 % (83) |
| 75–85 % | 8 % (103) | 10 % (99) | 16 % (38) | 17 % (35) |
| 85–95 % | 6 % (54) | 4 % (67) | 5 % (20) | 1 of 19 |
| 95 % and over | 0 of 16 | 0 of 18 | 0 of 1 | 0 of 9 |

Daily first-break figures hardly move from 1 to 5 sessions, because almost every candle has one end broken by the
second session. Weekly: no band reaches 20 candles.

## 3. Is the other end ever closed beyond (the "closed through" column)

| Candle, body band | Same session / 1 session | Next session end / 2 | 3 sessions | 5 sessions |
|---|---|---|---|---|
| NIFTY 75-min, 75–85 % | 17 % | 39 % | | |
| NIFTY 75-min, 85–95 % | 7 % | 42 % | | |
| NIFTY 75-min, under 25 % | 31 % | 56 % | | |
| NIFTY daily, 75–85 % | 16 % | 29 % | 42 % | 53 % |
| NIFTY daily, under 25 % | 21 % | 39 % | 54 % | 59 % |
| SENSEX daily, 75–85 % | 14 % | 26 % | 40 % | 53 % |

A full-bodied candle's far end holds on a closing basis for the rest of its session far more often than a thin-bodied
one's, but by five sessions a full-bodied daily candle's far end has been closed beyond about as often as any other's.

## 4. The first 45 minutes (the only intraday candle known at a 10:00 entry)

| Body | NIFTY taken out first, same session | NIFTY closed through, same session | SENSEX taken out first | SENSEX closed through |
|---|---|---|---|---|
| under 25 % | 34 % (59) | 41 % | 45 % (60) | 50 % |
| 25–50 % | 33 % (84) | 31 % | 25 % (73) | 32 % |
| 50–75 % | 13 % (83) | 28 % | 17 % (78) | 32 % |
| 75–85 % | 17 % (24) | 12 % | 1 of 16 | 1 of 16 |
| 85–95 % | 0 % (30) | 17 % | 5 % (41) | 17 % |
| 95 % and over | 0 of 3 | 0 of 3 | 0 of 10 | 0 of 10 |

## 5. Defect check (0 % on 20 or more)

NIFTY first 45 minutes, 85–95 %: 0 of 30 (both look-aheads). SENSEX 75-minute, 95 % and over, to next session end:
0 of 20. Explained as small counts, not as a clean result: the same NIFTY cell's 95 % range runs to 11 %, its
neighbour band reads 17 %, the SENSEX twin reads 5 % and 10 %, and in the NIFTY cell a later 75-minute close did go
beyond the far end in 17 % of sessions. No look-ahead fault is indicated; the cells are not to be quoted as "never".

## 6. Size and other splits

Inside the "usual" size group the fall with body share is still there (NIFTY 75-minute same session: 34 %, 22 %,
13 %, 11 %). Green against red: no steady difference in the 75-minute tables; in the first 45 minutes, thin-bodied red
candles were taken out more than green (NIFTY 52 % of 21 against 24 % of 38; SENSEX 56 % of 25 against 37 % of 35),
on small counts.

## 7. Expectations scored

| # | Expectation | Result |
|---|---|---|
| 1 | TAKEN OUT falls as body share rises, all three sizes | HELD for 75-minute, first-45 and daily; weekly not judged |
| 2 | Size explains most of it | WRONG: the fall is about as large inside one size group |
| 3 | 75-minute, 75 % and over, same session: under one in three | HELD (8 %, 6 %, 0 of 16; SENSEX 10 %, 4 %, 0 of 18) |
| 4 | Daily, 75 % and over, within 5 sessions: 35–50 % | WRONG on the frozen measure (18 %, 1 of 19, 0 of 1; SENSEX 21 %, 1 of 19, 0 of 9). The engine had the "ever closed beyond" sense in mind; that column reads 53 % and 4 of 19 |
| 5 | Green and red: none held | — |
| 6 | Weekly too few | HELD |

## 8. What this does and does not show

- It does not show an edge. Made-up random steps give the same shape for section 2 (addendum 62). No random
  comparison has been run on real bars; until it is, sections 2 to 4 are descriptions.
- It does not cover the trade weeks.
- The frozen measure is "which end first". The operator's question also reads as "is it ever taken out"; only the
  closing-basis column answers that, and a traded-through version was not defined.

## 9. Open for the operator

SPOT-1b (random comparison on shuffled real bars; add "ever traded through"); a source for June to November 2026
(needs a new read and its own word); the stopped table to the fix lane.
