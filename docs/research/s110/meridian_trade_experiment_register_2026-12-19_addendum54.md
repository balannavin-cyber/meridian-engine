<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum54.md -->

# MERIDIAN TRADE experiment register, addendum 54: SX-DIAG result

Engine lane, Sat 19 Dec 2026, written 13:54 IST. **EXPLORATORY: used weeks, 13 weeks an index.** Recorded as it came, including where the engine was wrong. No rule changes; no exit was simulated.

## 1. Procedure, and a check that failed for the wrong reason

Run on the box about 13:52 IST on `a39549d` (PR #81); box test 8 of 8 cells, 10 of 10 planted defects. **The run ended "checks: NO" and exit 1.**

Cause: the engine's own check was mis-written. Every position reconciled to the rupee (largest error 0.000000) and NIFTY's total equalled the record. For SENSEX the check compared the rounded total (-48,492) with the **sum of two recorded figures that were each rounded** (-46,670 and -1,823 = -48,493). The join of addendum 45 compared side by side and passed; -48,492 is also the total addendum 45 printed. The data did not fail; the check did, by one rupee of rounding. It is corrected to compare side by side, with a test that would catch the mistake (`SX-DIAG-v1.1`), and **the run is to be repeated for exit 0. The figures below are from the first run and are expected to be identical; if the repeat differs in any figure, this addendum is withdrawn.**

## 2. Labels (frozen lines)

| Line | NIFTY | SENSEX | Label |
|---|---|---|---|
| 1 Direction: standing leans that the index followed | 46.2 % (13) | 66.7 % (12) | **differs (rests on one week)**: four single weeks, two in each index, each turn it to "no clear difference". SENSEX is the *higher* |
| 2 Share of losing rupees at one session left | 24.8 % | 30.5 % | no clear difference |
| 3 Actual less break-even win rate | +5.4 | -8.6 | **differs** (known before the freeze) |
| 4 Friction as a share of credit | 4.90 % | 4.91 % | no clear difference |
| 5 Mean cost at the stop, x credit | 2.15 | 2.33 | no clear difference |
| 5 Stops that later offered a profitable exit | 57.6 % | 50.0 % | no clear difference (one week turns it to "differs") |
| 5 Stops at a session's first checkpoint | 24.2 % | 22.7 % | no clear difference |
| 6 Bought leg's cover, ratio of sums | 32.5 % | 26.1 % | no clear difference |
| 7 Entries that could be read | 46 | 39 | **differs** (known before the freeze) |

No candidate was "insufficient evidence".

## 3. Where the SENSEX loss sits

| SENSEX, by sessions left | Puts | Calls |
|---|---|---|
| 4 | -330 (8; stops 38 %) | +3,077 (8; 38 %) |
| 3 | +3,339 (12; 42 %) | +828 (12; 42 %) |
| 2 | **-29,343** (13; **69 %**) | -3,611 (13; 46 %) |
| 1 | **-20,336** (13; **62 %**) | -2,118 (13; 38 %) |

Put spreads entered with two or one sessions left lost 49,679; the index's whole loss is 48,492. NIFTY's same cells made +4,839 and +3,341 (stops 38 % and 31 %). SENSEX puts: win rate 41.3 % against a break-even of 57.8 %; SENSEX calls: 58.7 % against 59.3 %. The loss is spread over the weeks: 10 of 13 SENSEX weeks lost, and the worst three carry 33 % of losing rupees (NIFTY 36 %). Stops on expiry day: 13 of 44 on SENSEX, 3 of 33 on NIFTY.

## 4. What does not tell SENSEX from NIFTY

- **Costs.** Reconciliation, rupees: NIFTY sold leg +68,656, bought leg -30,027, allowance -1,196, charges -9,799 = +27,635. SENSEX -19,620, -18,600, -368, -9,904 = -48,492. Crossing the quotes: 1,474 and 2,008. All friction 4.9 % of credit in both. Brokerage is three quarters of charges (7,360 each).
- **Premium and distance.** Credit over width 17.2 % and 18.3 %; distance 0.73 % and 0.78 % of spot, 0.52 and 0.53 expected moves; the index reached the sold strike on 43.5 % and 42.4 % of positions.
- **Overshoot and night gaps.** As in section 2. First-checkpoint stops: 8 (booked -29,735) and 10 (-49,848); only 1 of 8 and 1 of 10 were in profit before the night.
- **The bought leg.** Cover 32.5 % and 26.1 % (median position 28.6 % and 19.0 %); it cost 30.6 % and 33.9 % of the sold leg's premium. On SENSEX it lost on 7 of the 45 positions whose sold leg lost.
- **Defect days.** The 12 SENSEX positions entered on defect days made +3,506; without them SENSEX is -51,999.

## 5. The stop, in rupees

| Stopped positions | Stopped | Not stopped | Stopping better by | Later offered a profitable exit | Not stopped ended in profit |
|---|---|---|---|---|---|
| NIFTY, 33 | -108,724 | -137,662 | **+28,938** | 19 | 13 |
| SENSEX, 44 | -161,417 | -211,312 | **+49,895** | 22 | 15 |

More than half of stopped positions later touched a profitable exit, and holding was still far worse in total. Worst value after a stop: mean -8,631 and -7,360; single worst -14,036 and -14,303.

## 6. What positions showed before they ended (share of the credit, booked)

| Group | n | Best, mean / median | Minutes to best | Best to exit | Given back, mean | Had shown 25 % / 50 % / 75 % / 90 % |
|---|---|---|---|---|---|---|
| NIFTY winners | 57 | 90.7 / 93.5 | 985 | 25 | 104 | 57 / 57 / 53 / 42 |
| NIFTY stopped | 33 | 15.0 / 12.2 | 45 | 185 | 3,730 | 9 / 4 / 0 / 0 |
| SENSEX winners | 46 | 93.4 / 94.5 | 1,068 | 5 | 47 | 46 / 46 / 46 / 40 |
| SENSEX stopped | 44 | 28.9 / 26.6 | 132 | 245 | 4,438 | **23 / 10 / 1 / 0** |
| SENSEX stopped at a first checkpoint | 10 | 36.2 / 39.9 | 132 | 245 | 5,896 | 7 / 2 / 0 / 0 |

Over half of SENSEX's stopped positions had shown a quarter of the credit, about two session hours in, and then had about four session hours before the stop. NIFTY's stopped positions mostly went wrong within the first hour. These are best values seen in hindsight at 5-minute checkpoints; no exit rule is implied or tested.

## 7. Direction and the read

- Each family alone, share of its votes the index followed (NIFTY / SENSEX): price 59.1 % / 69.2 % (44, 39 votes); **participation 45.2 % / 37.0 %** (31, 27); **positioning 33.3 % / 30.0 %** (9, 10). Breadth and futures votes were followed less than half the time in both indices.
- OBS-E4, SENSEX, the read's side against the opposite side of the same ten entries: failed 6 and 6; mean loss when it lost 2,885 against 4,291; credit over width 16.3 % against 17.0 %; distance 0.71 % against 0.55 %. Against calls at each entry: failed 6 against 5. The read's side failed as often and lost less; the credit was slightly thinner and the strike further away. "Defensive, underpaid" is not supported; "fails as often" is.

## 8. Against the eight frozen expectations

| # | Expectation | Result |
|---|---|---|
| 1 | Line 4 differs: SENSEX friction half again NIFTY's | **Not held.** Equal |
| 2 | Overshoot higher by 0.25; 20 to 35 % of stops at a first checkpoint; fewer than half later offered a profitable exit | **Not held** on overshoot (0.18) and on recovery (57.6 %, 50.0 %); held on first checkpoints |
| 3 | Bought leg covers under 40 % in both; no clear difference | **Held** |
| 4 | SENSEX's lean hit rate below NIFTY's by under 15 points | **Not held.** SENSEX was higher by 20, resting on single weeks |
| 5 | Stop rate rises as sessions left fall, both; SENSEX's one-session share not 20 points above | **Held in part**: true of SENSEX, not of NIFTY; the share held |
| 6 | SENSEX stopped: a quarter or more had shown 25 %; fewer than a quarter 50 % | **Held** (52 %; 22.7 %), but the engine's gloss "most were never meaningfully in profit" is wrong: the median stopped position had shown 26.6 % |
| 7 | Worst three weeks carry 40 to 60 % of losing rupees; a label rests on one week | **Not held** on concentration (33 %); held on the label |
| 8 | The read's SENSEX side failed as often and lost less; not a thinner credit | **Held** |

The engine's overall expectation, that costs and overshoot would differ, was wrong on both.

## 9. Candidates to carry forward (no causal ranking)

| Candidate | Direct rupee size | Stable across weeks | Evidence |
|---|---|---|---|
| SENSEX put spreads entered with two or one sessions left (lines 2 and 3 together) | -49,679 on 26 positions | spread over 10 losing weeks of 13; not labelled by a frozen line as such | sufficient; **found by reading the table, after the fact** |
| What stopped positions showed first (addition A) | given back: about 4,438 a stopped SENSEX position | not tested by week | sufficient as description; hindsight |
| Expiry-day stops on SENSEX (13 of 44 against 3 of 33) | not sized | not tested | observation only |
| Breadth and futures votes followed under half the time | none | not tested | 27 to 31 and 9 to 10 votes; thin for futures |

Not carried forward as a difference between the indices: costs, quote width, overshoot, night gaps, the bought leg, premium for distance, defect days.
