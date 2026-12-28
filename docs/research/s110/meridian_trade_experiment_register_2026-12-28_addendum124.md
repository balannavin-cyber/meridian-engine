<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-28_addendum124.md -->

# MERIDIAN TRADE experiment register, addendum 124 (Mon 28 Dec 2026, 08:35 IST). DIM-1: two limits recorded before it runs

DIM-1 is registered in addendum 123 and is unchanged: definition v0.1 (sha256 `74528b1b…23255e`), `run_dim1.py` (sha256 `ebe5ef0b…a4f2ae`), its four input files and its eight expectations. **Nothing in it is edited.** This addendum records two things learned after it was built and before it is run, so that neither can be offered as an explanation after the result.

## 1. Five gamma readings rest on a net that is tilted

Readings **G1** (net gamma sign), **G2** (net over gross), **G5** and **G6** (its change since the open and since the previous 15:10) and **G8** (readings in a row with the same sign) are computed from the stored V2 net. The data lane found on 26 and 27 Dec (its G3 verdict, sections 3 to 5; TD-DATA1-NEW-13 and -14):

- the stored net differs from a net solved on the options' own forward by 2.7 to 4.4 % of gross at the median, by day and in one direction, because the vendor prices from spot plus a fixed 10 % a year;
- where the stored net is 5 to 6 % of gross, its sign differed from ours on 23 of 95 runs; above 12 % of gross on none of 218;
- gross, the pin and the top share are hardly touched, so **G3, G4 and G7 are not affected**.

**Reading rule, fixed now:** if G1, G2, G5, G6 or G8 does not lead, that is not evidence that gamma's sign carries no warning. It shows only that the raw stored sign, noisy near zero, does not. If one of them does lead, it stands as a lead like any other. Expectation 5 of the definition ("G1 is not a lead") is scored as written.

## 2. The inputs are as frozen on 21 to 24 Dec

DIM-1 reads four files built before the data lane began. None of the weekend's proven methods is in them: no rebuilt history, no net on our own forward, no banded sign. The stage 1 table was built with the contamination register consulted; that SENSEX 16 to 19 Nov are out of it has not been re-verified here.

## 3. What follows

A banded sign (no sign under about 8 % of gross) and the net on our own forward go into **DIM-2**, registered separately, once the data lane has rebuilt September to November 2026.
