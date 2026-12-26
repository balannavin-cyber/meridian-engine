<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G3_verdict_2026-12-26.md -->

# Gate G3, gamma, NIFTY, October 2026. Verdict

## 1. Formula half (Sat 26 Dec 2026): PASS

Question: does our stored chain, with the vendor's gamma, give the stored V2 rows when it goes through the engine's rule v1.2 (`merdian_compute/gamma_v2.py`, imported unchanged)? Run by the operator on the production box, read-only, finished by 19:18 IST, with `data1_g3_formula.py` at `e8ba0c3`. Definitions were written before the run and are the head of that script.

| Runs | Judged | Equal | Line 100 % |
|---|---|---|---|
| Ordinary days, before 10:00 | 112 | 112 | **PASS** |
| Ordinary days, from 10:00 | 882 | 882 | **PASS** |
| Expiry days, before 10:00 | 32 | 32 | **PASS** |
| Expiry days, from 10:00 | 244 | 244 | **PASS** |
| **All** | **1,270** | **1,270** | **PASS** |

"Equal" means, for one run: net, net top share, gross in the 5 % band, gross top share and concentration within 1e-6; the two counts the same; the same strikes, each with gamma, net and gross within 1e-6; and the same pin. Nothing differed on any run. No input error, no run without a stored row.

**Control:** the next session's chain at the same clock gives a different gross on 915 of 915 runs.

**What it does and does not prove:**
- It proves that our reading of the chain and the rule give the stored gamma figures exactly. The stored October rows are the backfilled kind (`v2-1.2-gss`): the engine made them from its per-strike table with the same module. The test took the other road, from the raw chain.
- It says nothing about our own gamma. That is the second half, the solve on last trades.
- Front expiry only: no stored V2 row exists for the next one. 18 sessions; 20 October has no stored row and 21 October is left out.

## 2. Own solve (Sat 26 Dec 2026): PASS on three groups of four, FAIL on expiry days from 10:00

**Scope: NIFTY, front expiry, October 2026, Fyers bars, stored spot.** Run by the operator on the production box, read-only, 20:11 to 20:16 IST, with `data1_g3_own.py` at `5ca9752` (sha256 `a9749d93...`). Definitions: plan section 11, confirmed by the engine before the run. 17 sessions judged, 1,199 runs; 5 October is shown, not judged.

| Line | Ordinary, before 10:00 | Expiry, before 10:00 | Ordinary, from 10:00 | Expiry, from 10:00 |
|---|---|---|---|---|
| Runs | 104 | 32 | 819 | 244 |
| Gross in the 5 % band, median difference, at most 5 % | 1.58 | 0.70 | 1.33 | 0.99 |
| Gross within 10 %, at least 90 % of runs | 100 | 100 | 100 | 100 |
| **Pin, tie rule (decides), at least 95 %** | 99.04 | 100 | 99.88 | 100 |
| Pin without near-ties, shown (near-ties) | 100 (14.4 %) | 100 (3.1 %) | 99.86 (15.0 %) | 100 (13.9 %) |
| Top share, median difference, at most 1 point | 0.14 | 0.10 | 0.15 | 0.18 |
| **Net sign, at least 95 %** (right of tested) | 95.24 (60 of 63) | 100 (18 of 18) | 95.35 (410 of 430) | **93.18 (123 of 132)** |
| Blanks | 0 | 0 | 0 | 0 |
| **Verdict** | **PASS** | **PASS** | **PASS** | **FAIL: net sign** |

**Control** (the next session; on the expiry day the one before). It misses the gross line, and every other line, in all four groups:

| | Ordinary, before 10:00 | Expiry, before 10:00 | Ordinary, from 10:00 | Expiry, from 10:00 |
|---|---|---|---|---|
| Gross median / within 10 % | 47.33 / 0.00 | 38.51 / 0.00 | 56.75 / 2.93 | 53.83 / 0.00 |
| Pin, tie rule | 19.79 | 34.38 | 23.33 | 26.64 |
| Top share / net sign | 1.59 / 68.25 | 2.46 / 61.11 | 2.83 / 42.44 | 8.01 / 20.45 |

**What to know beside it:**
- **The failure is recorded and no line is changed.** 9 of 132 signs are wrong; the line needs 126 right.
- **The two ordinary groups pass the same line narrowly**: 95.24 % and 95.35 %. One more wrong sign would fail the first (59 of 63 is 93.65 %); two more the second (408 of 430 is 94.88 %).
- **The amendment of the pin line mattered.** On ordinary days from 10:00 near-ties are 123 of 819 runs, 15.02 %. Under the first line (over 15 % is inconclusive) that group would have been INCONCLUSIVE.
- **`FILLED_HIGH` marks no run**, so the lines without those rows are the same. The median share of filled strikes in the band is 0.0 % on every day. The run does not show filled strikes outside the band, which count in net but not in gross.
- No blank on any run: the three `THIN` rules were not tried by this data. The older year will try them.
- 20 October has no bars and no stored row on either side: most likely not a trading day, not a hole. The front contract expired on the 19th.

**The engine, 26 Dec, ~20:30 IST:** accepted as recorded; no line changes.
- **Accepted as methods now**, NIFTY front, Fyers bars, stored spot: gross gamma in the band, pin (with the `NEAR_TIE` label), top share.
- **Not accepted yet: net gamma and its sign, on any day type**, until the diagnosis is read.
- If the cause is the 5 % floor, the failed line stays failed. A new line is a new gate, written first, on days not yet compared. The NIFTY bars of 2 to 13 November are loaded.
- G1b NIFTY may run. G5: definitions to the engine first. G4 waits for the cause.

## 3. Why the sign is wrong: first diagnosis (Sat 26 Dec 2026)

Run by the operator on the box, 20:29 to 20:34 IST, with `data1_g3_sign.py` at `28c79c8`. It judges nothing. Full output: `DATA1_G3_sign_output_2026-12-26.txt`.

**Answer: our gamma and the vendor's differ in shape inside the 5 % band. That moves net by about 4 % of gross on a typical run, and the line's 5 % floor lies inside that difference.**

| | Net, difference in % of gross: median / 95th percentile | From gamma inside the band | From open interest |
|---|---|---|---|
| Ordinary, before 10:00 | 4.38 / 7.25 | 4.37 / 7.24 | 0.00 / 1.05 |
| Ordinary, from 10:00 | 4.20 / 7.05 | 4.22 / 7.04 | 0.00 / 0.17 |
| Expiry, before 10:00 | 2.68 / 5.82 | 2.68 / 5.80 | 0.00 / 0.03 |
| Expiry, from 10:00 | 3.96 / 8.41 | 3.97 / 8.31 | 0.00 / 0.55 |

Gamma outside the band adds at most 0.31 (95th percentile), strikes without a vendor gamma at most 0.09.

| Size of the stored net, % of gross | 5 to 6 | 6 to 8 | 8 to 12 | over 12 | All |
|---|---|---|---|---|---|
| Wrong / tested, all groups | 23 / 95 | 8 / 138 | 1 / 192 | 0 / 218 | 32 / 643 |

- **The engine's (a):** yes, the wrong runs sit just above the cut. Median 5.78 % on wrong runs and 9.06 % on right ones (expiry, from 10:00); 5.78 % and 10.20 % (ordinary, from 10:00). The largest wrong one is 8.71 % (13 October, 14:55).
- **(b):** they come in days, not at random. 10 of the 32 are on 26 October, all with the stored net negative; 7 on 16 October, all with it positive; 5 on 19 October; 3 in 20 minutes on 13 October. No hour stands out.
- **(c):** nothing. Net from filled strikes outside the band is at most 0.02 % of gross.
- With only the open interest changed to ours, no sign is wrong. With only the gamma changed, 31 of the 32 are.
- Gross hides it (median 0.70 to 1.58 %), because ours is higher on some strikes and lower on others.

**Which of the two is right is not shown.** The stored net rests on the vendor's gamma. The engine's note of 18 November found that the vendor works from spot plus about 10 % a year, not from the forward that option prices imply.

## 4. Second diagnosis: the vendor's forward is the cause (Sat 26 Dec 2026)

`data1_g3_forward.py` at `37c29cf`, 20:56 to 21:02 IST, box, read-only. The same prices, legs and runs, solved on spot plus 10 % a year instead of the forward of put-call parity. The 10 % was fixed beforehand from the engine's note of 18 November; nothing is fitted. Full output: `DATA1_G3_forward_output_2026-12-26.txt`.

| | Net, difference from the stored net in % of gross, median / 95th percentile: ours | at 0 % | at 6.5 % | **at 10 %** | Wrong signs: ours / at 10 % |
|---|---|---|---|---|---|
| Ordinary, before 10:00 | 4.38 / 7.25 | 3.42 / 5.48 | 1.21 / 2.53 | **0.47 / 1.56** | 3 / 0 of 63 |
| Ordinary, from 10:00 | 4.20 / 7.05 | 3.59 / 6.08 | 1.24 / 3.44 | **0.43 / 1.34** | 20 / 0 of 430 |
| Expiry, before 10:00 | 2.68 / 5.82 | 1.03 / 4.94 | 0.93 / 4.56 | **0.96 / 4.28** | 0 / 0 of 18 |
| Expiry, from 10:00 | 3.96 / 8.41 | 0.95 / 3.92 | 0.88 / 3.45 | **0.78 / 3.23** | 9 / 0 of 132 |

**On the vendor's forward all 32 wrong signs go, and our net lands on the stored net.** So our prices, open interest and solver reproduce the vendor. On expiry days the rate hardly matters (0.9 points of forward); there the vendor's forward is simply spot, and the parity forward is not.

## 5. Which forward is right: the future says ours (Sat 26 Dec 2026)

From 22 to 27 October the front option and the October future expire on the same day, so the future's price is the forward. `DATA1_G3_futures_referee.sql`, run by the operator in the SQL editor, by 21:26 IST. What each answer would mean was written down before the run. Medians, points above spot, 71 runs a day:

| | 22 Oct | **23 Oct** | **26 Oct** | 27 Oct |
|---|---|---|---|---|
| Our parity forward | 27.2 | **55.9** | **55.4** | 0.8 |
| Vendor, 10 % a year | 31.9 | **25.5** | **7.1** | 0.9 |
| **The future** (10th to 90th percentile) | 27.6 (8.1 to 43.7) | **59.0** (49.6 to 69.5) | **60.9** (46.8 to 74.4) | 3.3 (-3.2 to 14.2) |

On the two days that tell them apart, ours is 3.1 and 5.5 points from the future; the vendor's is 33.5 and 53.8.

**So on these days the stored net is the one that is off, not ours.** Limits: two days that separate the two, one index, one contract, medians. For the other October days the future expires later than the option and cannot judge. The verdict of section 2 stays as it is: the gate measured agreement with the stored net, and one group missed it.
