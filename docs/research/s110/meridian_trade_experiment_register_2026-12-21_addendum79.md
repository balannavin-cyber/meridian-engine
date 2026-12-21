# MERIDIAN TRADE experiment register — addendum 79 (Mon 21 Dec 2026, 06:40 IST, read from the clock)

**PM-1 stage 1, part 2b: the SENSEX parity failure explained. The check was mis-specified by the engine. It stands
failed for v1; a replacement is registered here before the rerun.**

## 1. What was measured (two diagnostics, counts only)

1. Database against the baseline's stored quotes (Q1-R access addendum 23): on all 92 SENSEX entries there is one
   chain run in the entry's five-minute point, it has a V2 row, no leg is repeated, and the stored short bid and long
   ask equal the database's. The raw SENSEX quotes are sound.
2. Entry sheet against the paths file (files only): NIFTY equal on 92 of 92 positions. SENSEX: differs on 44 of 92
   (25 calls, 19 puts), each by a ratio between 0.9 and 1.1.

## 2. The cause

`run_entry_sheet.py` writes every number to the sheet with four decimals. The part 2b check compared the fresh
credit, unrounded, with the sheet's rounded figure, at a tolerance the engine had set as a round 1e-6 without reading
how the sheet stores the number. A NIFTY credit over width is a multiple of 0.02 and survives four decimals exactly;
a SENSEX one is a multiple of 0.00625 and does not, about half the time. That is the 34 of 70.

No SENSEX quote, strike or credit is wrong. The check's threshold was not derived from the quantity's scale. Recorded
as a mis-specified gate; it is not loosened and its v1 result stays "failed".

## 3. The replacement, registered before any rerun (`run_pm1_stage1c.py` v1.1)

- **Parity:** the fresh credit, written to four decimals as the sheet writes it, must **equal** the sheet's figure.
  No tolerance. It fails on any difference of one unit in the fourth decimal (tested: a planted 0.0001 fails it).
- **Premium test:** the fresh credit is put to the sheet's four decimals before it is compared with the sheet's
  medians, because the frozen rules work on the sheet's numbers. This can change an answer only on a near-tie.
- Test: 4 cells, 23 planted faults.

## 4. Expectation before the rerun

SENSEX parity passes on 70 of 70 and NIFTY on 78 of 78. If either does not, the run stops there and nothing is
registered. NIFTY's v1 evidence (addendum 78) is superseded by the rerun's.

## 5. Does this touch ENTRY-1?

No. ENTRY-1's premium test compared sheet figures with sheet figures, all rounded alike.
