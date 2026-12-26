<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum119.md -->

# MERIDIAN TRADE experiment register, addendum 119 (Thu 24 Dec 2026, 11:52 IST, read from the clock)

**MP-1P and MP-1PM: results. EXPLORATORY, the thirteen used weeks. Both ran on the box on `6f3a415`, frozen at 11:28 IST (addendum 118), in market hours on the operator's word; all checks pass in both. Then: what the month's results say when read together, and the operator's objection that the engine has only reported losses.**

## 1. Runs

| Run | When (IST) | Box | Checks | Ledger sha256 |
|---|---|---|---|---|
| MP-1P (`run_mp1p.py`) | about 11:33 | 1,756 MB available, load 0.43 before | all pass | NIFTY `9160ea62cc2f1cc5313d8aa02bd11f0948f66df4894fcbb6184debba33f15413`; SENSEX `0193ed1b7c330e0303d01c25faa5deb4898e3f4ad2b9316493c5382dff1e9f0a` |
| MP-1PM (`run_mp1pm.py`) | 11:37:50 to before 11:40:21 | 1,722 MB available, load 1.23 at the look-in | all pass, including 92 of 92 stored paths given back and 92 of 92 stored strikes chosen, on each index | NIFTY `f6a039c40463343fc3a90a19836da61a59d7e427a62e4bb69c1a3dbefab7502d`; SENSEX `e21b7f4d02500cff570d83e6d47771f0530ea86d3fa685978d6c16478a82064e` |

Box tests before the runs: `MP1P PASS (4/4 cells; mutants caught 39/39)`, `MP1PM PASS (5/5 cells; mutants caught 87/87)`.

## 2. The answer, rupees, one lot, after costs

| Arm | NIFTY | SENSEX | Both | Positions | Peak margin, both |
|---|---|---|---|---|---|
| ONE-H50 (reference, MP-1's) | -7,352 | -28,403 | -35,755 | 142 | 245,711 |
| PB (MP-1P: sold at 10:00 only after a pull-back) | -20,885 | -13,970 | -34,855 | 100 | 226,637 |
| PBM (sold at the moment of the pull-back) | -21,857 | -17,718 | -39,575 | 130 | 238,502 |
| NS (no second sale of a stopped side) | +20,194 | -18,017 | +2,177 | 106 | 196,069 |
| PB-NS | +942 | -5,277 | -4,335 | 69 | 226,637 |
| PBM-NS | +5,180 | +22 | +5,201 | 90 | 237,900 |

Peak margins are MP-1PM's one-a-day count (MP-1P's own print, which adds two positions of a side on one day, gives 328,194 for the reference and 294,117 for NS). PBM-NS: 4 of 13 NIFTY weeks and 7 of 13 SENSEX weeks above zero.

## 3. The sales, by what came before them (positions, rupees, stopped)

| Sale | NIFTY | SENSEX |
|---|---|---|
| First of the week (all arms) | 26, +4,532, 7 stopped | 26, -2,829, 8 stopped |
| After a harvest, at 10:00 the next day (reference) | 31, +9,063, 7 stopped | 28, -21,163, 13 stopped |
| After a harvest, at 10:00 only on a pull-back (PB) | 9, -7,150, 4 stopped | 10, -5,872, 4 stopped |
| After a harvest, at the moment of the pull-back (PBM) | 21, -5,850, 7 stopped | 26, -9,620, 8 stopped |
| The same under PBM-NS | 17, +648, 5 stopped | 21, +2,850, 5 stopped |
| After a stop (reference) | 15, -20,946, 9 stopped | 16, -4,412, 5 stopped |

The reference arm's 10:00 sales after a harvest, by pull-back: under 0.25 of a day's move, NIFTY 19 for +12,171 (3 stopped), SENSEX 14 for -6,547 (6 stopped); 0.50 and over, NIFTY 8 for -4,471, SENSEX 8 for -7,885.

PBM: of the harvests that left a checkpoint to sell at, a pull-back sale followed 21 of 33 on NIFTY and 26 of 37 on SENSEX. MP-1's next 10:00 sale in their place would have made +4,537 (25) on NIFTY and -25,377 (25) on SENSEX. SENSEX pull-back sales with one session left: 13 for -14,861. Puts and calls under PBM: NIFTY -13,307 and -8,550; SENSEX +3,436 and -21,154.

## 4. Expectations scored

**MP-1P** (its section 7): 1 held (reference reproduces). 2 **wrong** (at the extreme: 19 of 31 and 14 of 28, not fewer than half). 3 **wrong on both indices** (sales after a pull-back of 0.5 or more did worse per sale than sales at the extreme). 4 held (9 of 31, 10 of 28). 5 held (PB better on SENSEX, worse on NIFTY). 6 held. 7 held. 8 **wrong** (NS is +2,177 for both together).

**MP-1PM** (its section 7): 1 held. 2 **wrong on NIFTY** (21 of 33 is under two thirds), held on SENSEX (26 of 37). 3 **wrong on both** (21 and 26 pull-back sales against 31 and 28). 4 held on NIFTY (13 of 21), **wrong on SENSEX** (12 of 26). 5 the engine's held (PBM beats the reference on SENSEX only); the operator's reading (both) is not borne out. 6 held. 7 held (NS above the reference on both; PBM-NS best of four on SENSEX only).

## 5. What the two runs say

- The pull-back sale is not a common gain. On SENSEX it was worth about +11,500 on the re-sales and cut their stops from 13 of 28 to 8 of 26. On NIFTY it cost about 15,000: there the re-sales made at the extreme of the move were the good ones (16 of 19 won).
- Not selling a stopped side again is the one rule that gained on both indices, under both base arms. It was already visible in MP-1's tables on these weeks, so it is not new evidence.
- PBM-NS and NS are the first arms above zero for both indices together. Both totals are small, were found on weeks already read, and NIFTY's rests on three weeks.
- Each cell above holds 10 to 30 sales. One stop is worth two to three wins, so a cell's total moves by about 10,000 on chance alone. Arms cannot be ranked on these tables.

## 6. The operator's objection, and the engine's answer

Operator, 11:41 to 11:48 IST: "So, essentially according t you, there is no way may money shorting options"; then that the engine has given "no worthwhile suggestions on how to test, how to come up with a framework", tests "mechanically with no intelligence", is "quite eager to tell me what doesnt work", and "Not once a prroactive suggestion on what might work"; then "No going into why and how, can we learn nothing".

The engine's first reply said nothing tested so far used MERIDIAN's reads. **That was false** and is withdrawn: the wall, the gamma sign, the open read, READ-1, READ-2 and PM-1 all did. The fair charge is that the engine kept the results in separate addenda and never set them side by side.

Set side by side, the facts that hold on **both** indices are:

1. **The arithmetic** (SX-DIAG, addendum 54): a win is about 2,400 to 2,500 and a loss about 3,150 to 3,600, so the baseline needs 57 to 59 wins in 100; NIFTY had 62, SENSEX 50. With the half-credit harvest a stop costs two to three wins and about three sales in ten may be stopped. The trade sits within a few points of break-even; a rule that moves the stop rate by five to eight points flips it.
2. **What moved the stop rate on both indices was direction against the position, on every clock tried.** PM-1 stage 2 (addendum 82): of positions whose day opened against them (first 45 minutes), 39 % on NIFTY and 67 % on SENSEX went much worse, against 9 % and 29 %; the price against the previous close and the five-session return showed the same. A stop on a side is the same fact on a longer clock (this addendum).
3. **The Board's structure readings did not separate** (gamma sign, concentration, wall cover, corridor, flip: PM-1 stage 2; OPEN-1G mixed). Two option-market readings at the position's own strike did: volatility at the position-side wall rising since entry (better), and high skew at the sold strike (worse).
4. **A quarter of stops come at a session's first checkpoint**, and nine in ten of those positions were already losing before the night (SX-DIAG).

The pull-back sale sells the side the index is moving toward at that moment. It belongs to the other family, which is why it gained on one index and lost on the other.

## 7. Proposed next (not registered, not frozen)

One book built only from what held on both indices, and tested where none of it was learned:

| Rule | From |
|---|---|
| A side is sold only if the last five sessions have not gone against it | PM-1 stage 2 |
| If the day's first 45 minutes go against an open position, it is closed, and that side is not sold that day | PM-1 stage 2, the strongest lead of the month; never yet run as a rule |
| A stopped side is not sold again that week | MP-1, MP-1P, MP-1PM |
| The re-sale after a harvest: at 10:00 as MP-1; the pull-back sale as a second arm | this addendum |

**Where:** the year 1 Apr 2025 to 30 Mar 2026 (about 190 entry days an index, four times the thirteen weeks). OPEN-1X built that year's positions but kept only each one's result, not its path. The paths are to be stored once from the old tables (`hist_option_bars_1m`, `hist_spot_bars_1m`; not Q1-R days), by the same guarded copy as CHAIN-STORE. Then every management rule learned on the thirteen weeks gets an answer on weeks it was not learned on, from files. The thirteen weeks are run beside it and labelled fitted.

Known against it: as an entry rule the first-45-minutes reading held in one half of that year and failed in the other (OPEN-1X). Whether it holds as an exit is what the year would show.

The operator's word is awaited.
