# MERIDIAN TRADE experiment register — addendum 27 (CARRY-1 result)

Written Thu 17 Dec 2026 08:26 IST by the engine lane from the operator's pasted logs. Run on the box 17 Dec 06:53–08:00 IST, `main` 39dfc8b, cuts fixed beforehand (addendum 25). EXPLORATORY: used weeks, 13 an index, overlapping positions, and the two indices cover the same weeks, so agreement between them is one piece of evidence, not two. Nothing here is a trading rule. Full output: box `runtime/carry1/stage1.log`, `CARRY1-S1-NIFTY.json`, `CARRY1-S1-SENSEX.json`.

## 1. Stage 0, SENSEX (NIFTY is in addendum 26)

13 weeks; 46 put and 46 call positions; 214 CARRY steps at 46 decisions (as stated before the read); usable quotes 214/214 at every mark. Flagged / unflagged / unknown a side, weeks with both: RQ 36 / 71 / 0, 10. MOVE 56 / 51 / 0, 9, **LEVEL SHIFT** (median 0.00256 against a 12-month upper cut of 0.00216). IV-UP 77 / 17 / 13, 6. DELTA put 27 / 80 (10), call 21 / 86 (9). RQ median 1.02344 against 1.22317: no level shift. Solved over expected-move volatility 1.0002.

## 2. Does a reading separate holding periods? (section 8.1; weeks agreeing / weeks usable / needed)

| Reading | NIFTY put | NIFTY call | NIFTY both | SENSEX put | SENSEX call | SENSEX both |
|---|---|---|---|---|---|---|
| RQ | 2/9/8 NOT SHOWN | 6/9/8 NOT SHOWN | 5/9/8 NOT SHOWN | 6/10/9 NOT SHOWN | 5/10/9 NOT SHOWN | 4/10/9 NOT SHOWN |
| MOVE (level shift) | 3/10/9 NOT SHOWN | 6/10/9 NOT SHOWN | 5/10/9 NOT SHOWN | 5/9/8 NOT SHOWN | 7/9/8 NOT SHOWN | 7/9/8 NOT SHOWN |
| IV-UP | 5/8/7 NOT SHOWN | 5/8/7 NOT SHOWN | 3/8/7 NOT SHOWN | INADEQUATE (6) | INADEQUATE (6) | INADEQUATE (6) |
| DELTA | INADEQUATE (6) | INADEQUATE (6) | 5/12/10 NOT SHOWN | 2/10/9 NOT SHOWN | 2/9/8 NOT SHOWN | 7/13/10 NOT SHOWN |

**RQ, the lead from EXPLORE-1, is NOT SHOWN on both indices and all sides.** Share of adverse steps, flagged against unflagged, both sides together: NIFTY 0.17 / 0.12, SENSEX 0.14 / 0.18 (opposite signs). No reading earned SEPARATES on a CARRY step.

## 3. Policies (section 8.3; rupees after costs, 92 one-lot positions an index; total / worst week)

| Policy | NIFTY | SENSEX |
|---|---|---|
| HOLD | −24,714 / −40,899 | −126,408 / −41,279 |
| CLOSE-ON-RQ | −57,320 / −40,899 | −81,727 / −41,279 |
| CLOSE-ON-MOVE | −43,749 / −18,869 | −50,555 / −24,638 |
| CLOSE-ON-IV-UP | −1,369 / −15,823 | +10,733 / −1,598 |
| CLOSE-ON-DELTA | −19,733 / −11,538 | −73,713 / −43,563 |
| CHECKPOINT-MECHANICAL | −51,752 / −18,625 | −20,521 / −23,033 |

By side, CLOSE-ON-MOVE against HOLD: NIFTY calls +22,624 against −2,151, puts −66,373 against −22,563; SENSEX calls +21,228 against −46,947, puts −71,783 against −79,461. All 184 positions reconcile (0 failures).

Reading limit: HOLD lost on both indices and both sides in these weeks, so any rule that holds less loses less. A better policy total is therefore not evidence that its reading knows anything; section 2 is the test of that, and it is NOT SHOWN. IV-UP is on for about four steps in five on SENSEX, so "close on IV-UP" there is close to "do not hold overnight".

## 4. Last hour of expiry day (section 8.4; gross rupees, 14:15 to 15:15)

NIFTY: holding earned in 66 % of 92 cases, mean −42; premium given up by leaving 20,140, losses avoided 23,962. SENSEX: earned in 56 % of 91, mean −169; given up 18,913, avoided 34,258 (calls alone 3,243 against 21,308). Both indices together: leaving at 14:15 was better by 19,167. Weeks in which holding earned: NIFTY 8 of 13, SENSEX 4 of 13. Same direction as EXPLORE-1's last-hour finding on the separate 12-month history. Not established: single weeks are as large as the NIFTY difference.

## 5. Observations for discovery (not results; none was a registered comparison with a word)

- **Direction.** Adverse call steps followed a large two-hour move far more often than a quiet one (NIFTY 0.22 against 0.00, SENSEX 0.23 against 0.06); puts ran the other way (0.12 against 0.22; 0.14 against 0.24). MOVE has no sign, so "the move was against the position" is inferred, not measured.
- **RQ together with premium left.** With RQ flagged and liability-over-width in its top third, holding averaged +0.152 (NIFTY) and +0.091 (SENSEX) of width; with RQ flagged and the middle third, −0.050 and −0.161. Unflagged top third: −0.043 and −0.041. Cells hold 21 to 28 steps.
- **Threatened spreads before expiry day** (DELTA flagged) were not worse over the next step on either index.
- Section 8.5 printed SEPARATES for SENSEX, both sides, DELTA on expiry morning (9 of 11 weeks; −0.215 against −0.006). The frozen text carries no word from 8.5; NIFTY shows the opposite sign (+0.044 against +0.006). Not carried.

## 6. Defect in the design, recorded

The "by sessions remaining" lines and the expiry-morning lines for RQ, MOVE and IV-UP always read INADEQUATE with 0 weeks: a week has one decision at each such point, so it can never hold both kinds. They give step averages only. Not repaired after the read.

## 7. Verdict

CARRY-1 question 1 (does recent realised-over-implied movement mark damaging holding periods?): **NOT SHOWN**. Question 2 (beyond what is priced): no consistent result; one descriptive pattern noted in section 5. Question 3: not on the evidence of the readings (section 3 limit). Question 4: the last hour was not worth its premium in these weeks; direction agrees with EXPLORE-1; not established. No threshold is changed and no re-run is made.
