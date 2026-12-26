# MERIDIAN TRADE experiment register — addendum 26 (CARRY-1: NIFTY stage 0, the weeks, one reading before stage 1)

Written Thu 17 Dec 2026 07:24 IST by the engine lane from the operator's pasted output. No stage 1 line and no SENSEX stage 0 line had been seen.

## 1. NIFTY stage 0 (counts only; run 17 Dec about 06:53–07:09 IST, `main` 39dfc8b)

- 13 weeks; 46 put and 46 call positions; 6 entries NO_SESSION (short weeks). 212 CARRY steps at 46 decision points. Usable quotes 212/212 at decision, close, open and step end.
- Flagged / unflagged / unknown a side, and weeks holding both: RQ 33 / 73 / 0, 9 weeks. MOVE 51 / 55 / 0, 10 weeks. IV-UP 53 / 40 / 13, 8 weeks. DELTA put 30 / 76, call 25 / 81, 6 weeks a side (pooled 12).
- Comparability: RQ median 1.56339 (thirds 1.01351 / 2.23854) against 12-month 1.24841 (0.87796 / 1.79923): no level shift. MOVE median 0.00199 (0.00112 / 0.00348) against 0.00135 (0.00084 / 0.00198): **LEVEL SHIFT**. Solved over expected-move volatility: median 1.0001 (n 46).
- Consequence fixed now: the MOVE cut is not changed; every MOVE result carries the LEVEL SHIFT label. DELTA by side will read INADEQUATE on NIFTY.

## 2. The weeks (dates only; cycle reader, both indices)

13 weeks and 59 sessions an index. 2 Oct is in no week (contamination range 4: confirmed excluded). 21 Oct is in no week (no data that day: a gap).

- NIFTY expiries and sessions: 09-01 (5), 09-08 (5), 09-15 (4), 09-22 (5), 09-29 (5), 10-06 (4), 10-13 (5), 10-19 (4), 10-27 (4), 11-03 (5), 11-09 (4), 11-17 (5), 11-23 (4). Seven 5-session and six 4-session weeks give 46 positions and 106 steps a side: matches stage 0.
- SENSEX: 09-03 (5), 09-10 (5), 09-17 (4), 09-24 (5), 10-01 (5), 10-08 (4), 10-15 (5), 10-22 (3: 10-16, 10-19, 10-22), 10-29 (5), 11-05 (5), 11-12 (4), 11-19 (5), 11-26 (4). Expected before its stage 0 is read: 46 positions and 107 steps a side, 46 decision points.

## 3. Reading R10, stated before any outcome

"14:15 next session" is the next session in the stored data. In the SENSEX week of 22 Oct the step from 19 Oct 14:15 ends 22 Oct 14:15 and so crosses 21 Oct, a trading day with no stored data. Four steps do this (put and call, for the positions entered with 2 and with 1 session left). They are kept as built, they are real marks at real times, and they are named here so the week-by-week lines of that week are read with it. Their "overnight" part contains a whole unobserved session. No NIFTY step crosses 21 Oct (its week of 27 Oct begins 22 Oct).
