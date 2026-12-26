# MERIDIAN TRADE — Experiment register, addendum 19 (16 Dec 2026)

**Written:** 16 Dec 2026, 07:54 IST (engine lane, S110). READ-1 stage 1, NIFTY, explore window: the result. Exploratory; used weeks; movement only; nothing here is a trading rule.

## 1. Run record

Code `f97283e` (PR #59), `READ1-S1-v1` on stage 0 `READ1-S0-v3`, official VIX closes. Production box, 16 Dec 2026 about 02:20 UTC. 196 observations in 15 index-weeks. Outcomes formed: to 10:00 next session 188; to the close 196; overnight 192; to expiry 184. File `runtime/x1_put_wall/READ1-S1-NIFTY-explore.json`; log `/tmp/read1_s1_nifty_explore.log`.

## 2. Result: no reading is nominated

Effect above zero means the hypothesised direction. Unit: one-day implied moves (H10: share of the chain-implied move). Primary outcome only, unless said.

| Reading | First state: n, mean | Second state: n, mean | Pooled effect | Paired weeks: hypothesised sign of n (need) | Inside the six benchmark cells | Verdict by the frozen rule |
|---|---|---|---|---|---|---|
| H1 gamma sign, size to next 10:00 | positive 127, 0.671 | negative 23, 0.412 | −0.260 | 2 of 9 (8) | negative in all six | undecided |
| H2 gamma strength, size to next 10:00 | upper 64, 0.592 | lower 63, 0.752 | +0.161 | 9 of 12 (10) | positive in five, −0.060 in one | undecided, one week short |
| H4 put OI with IV, return to next 10:00 | for 39, −0.016 | against 89, +0.237 | −0.253 | 5 of 10 (9) | mixed | adds nothing |
| H6 basis, return to next 10:00 | rising 88, +0.080 | falling 72, +0.321 | −0.241 | 4 of 11 (9) | negative in all six | undecided |
| H11 VIX change, return to next 10:00 | lower 66, −0.189 | higher 120, +0.296 | −0.485 | 2 of 11 (9) | negative in all six | undecided |
| H10 IV against realised, move to expiry ÷ implied | above 153, 0.776 | below 31, 1.279 | +0.503 | 3 of 6 | positive where formed; no "below" observation in low volatility | descriptive |
| H7 wall, deepest fall to next 10:00 | for 71, 0.366 | against 8, 0.514 | +0.148 | 3 of 4 | mixed | descriptive |
| H9 corridor, size to next 10:00 | inside 84, 0.658 | outside 12, 0.531 | −0.127 | 3 of 5 | mostly negative | descriptive |
| H12 gamma at 14:30, overnight gap | positive 30, 0.447 | negative 9, 0.179 | −0.267 | 0 of 2 | negative in all six | descriptive |

Secondary outcomes: H1 size to close 2 of 9, 30 minutes 4 of 9, falls of 1.5 units 3 of 127 after positive and 0 of 23 after negative. H2 size to close 7 of 12 (effect 0.000), 30 minutes 4 of 12. H4 return to close 3 of 11. H6 return to close 2 of 11. H11 return to close 7 of 12 (adds nothing), overnight 4 of 6. H7 fall to close 4 of 4. H9 size to close 5 of 5.

Benchmarks alone, return to next 10:00: 5-session return up +0.322 against down −0.035 (pooled +0.358; 3 of 6 paired weeks; across weeks +0.268). Against previous close: up +0.255 against down −0.041 (pooled +0.296) but 4 of 12 paired weeks, mean weekly −0.228.

## 3. Against what the engine wrote beforehand (addendum 18, section 5)

| Expectation | Result |
|---|---|
| H1, H2: no nomination | Held. H2 came closer than expected (9 of 12, one short) |
| H11: no nomination | Held |
| H10: direction holds across weeks, will not reach the count | Half held. The pooled figure has the direction; the across-week figure does not (−0.061); it paired in 6 weeks, not the 7 stage 0 counted, because outcomes are missing in the last cycle |
| H4, H6: adds nothing | H4 held. H6 did not: it leaned the other way |

## 4. A fault in the engine's own design, found in this result

The primary horizon ends at 10:00 of the next session. The frozen text (section 5) said this is "a full session-and-night ahead from every grid time". **That was wrong.** From a 10:00 observation it spans about five and a half trading hours and a night; from 14:30 about one hour and a night. Negative gamma sits mostly at the later grid times (2 and 4 observations at 10:00 and 11:30; 10 and 9 at 13:00 and 14:30). So the H1 figure compares long horizons (mostly positive) with short ones (mostly negative), and a smaller move after negative gamma is what the clock alone would give. The same text required the primary outcomes to be shown by grid time beside the pooled figure; the runner shows that only for the session-close outcomes. **The H1, H12 and H9 primary figures are not to be read until the by-grid-time table is produced.** Size to the close by grid time, which is free of this fault, shows H1 near zero at 11:30, 13:00 and 14:30 (+0.027, +0.043, +0.014) and −0.319 at 10:00 on two negative observations.

H2 is less exposed: upper and lower R are spread evenly over the four times (16/20, 17/17, 15/16, 18/13).

## 5. Seen, and not claimable

- **The three direction readings all leaned against the read sheet's direction.** After the states the sheet calls "against selling puts" (put OI up with IV up; basis falling; VIX above its previous close) the return to the next morning was higher, not lower: H4 −0.253, H6 −0.241 (return to close 2 of 11 weeks with the sheet's sign), H11 −0.485 (2 of 11). These are the opposite of the stated hypotheses, found after the fact, on a window that contains a 12 % rise. They are observations. A reversed hypothesis is a new hypothesis and needs its own registration before any other window is read.
- **Price alone:** the 5-session return goes with the next return between weeks; inside a week the previous close goes the other way (4 of 12).
- **H10:** when implied volatility stood above realised, the move to expiry averaged 0.78 of the implied move; when below, 1.28, on 31 observations from a few high-volatility weeks.

## 6. What stands after stage 1, explore window

1. No MERIDIAN reading, as directed in the read sheet, separated the next movement to the nomination bar.
2. Gamma strength (H2) is the nearest: 9 of 12 weeks, effect +0.16 units to the next morning, nothing to the close. One week short; a lead at most.
3. The wall reading leans the right way on 8 adverse observations in 4 weeks; too few to say.
4. The dampening reading of the gamma sign (H1) has now failed to show twice (P1c and here), subject to the correction in section 4.
5. The direction readings do not work as the sheet directs them on this window.

## 7. Owed next

1. The by-grid-time table for every primary outcome (completes the frozen text; no new hypothesis).
2. The operator's and consultant's ruling on: a registered reversed-direction test of H11 on the held-back window, the one window that is independent for it; whether stage 2's three economic tests (volatility compensation, downside tail, overnight carry) proceed now, as the frozen text allows whatever stage 1 shows.
