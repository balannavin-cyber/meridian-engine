<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_m2_result_record_2026-12-01.md -->
# Result record: M2, the corridor's walls on expiry day (MR-EXP1, Tue 2026-12-01)

**Pre-registration:** `expiry_m2_corridor_prereg_DRAFT_2026-12-01.md` as it stood in project knowledge when M2-A was run (version `85b164e84e35f1038e95b60ab98b4c7a43acd1a66dec081566d94ed43f0084c4`); running M2-A was the operator's freeze. SQL `m2/m2a.sql`, `m2/m2b.sql` (hashes in the pre-registration), each run once in the SQL editor at about 11:55 IST after the plan check. No amendment. Read by `m2/m2_read.py` (sha256 `172bf47a31314269e3cf4cfa5f0d6d1fedc2ef62ea5cc0887040bef5be59ad74`); raw outputs `m2/m2_outputs_2026-12-01.md` (git at the close).

## Result in one line

**MIXED on both indices** by the frozen lines: the walls shown change on expiry day under a to-the-stop sigma, but not on 80 % of days at 20 % of runs, and not rarely enough to call immaterial. SENSEX is close to material; NIFTY is mostly unaffected.

## The lines

| | NIFTY | SENSEX |
|---|---|---|
| Control (dte 1, 15:00–15:24): a wall differs on at most 10 % of runs | **passes:** 5 of 98 (5.1 %) | **passes:** 5 of 115 (4.3 %) |
| Floor: at least 8 expiry days with at least 40 runs | 23 days | 22 days (2026-06-11 has one run) |
| Days where a wall differs on at least 20 % of runs (MATERIAL needs 80 % of days) | 2 of 23 (9 %) | 15 of 22 (68 %) |
| Days where a wall differs on under 5 % of runs (NOT MATERIAL needs 80 % of days) | 14 of 23 (61 %) | 2 of 22 (9 %) |
| **Verdict** | **MIXED** | **MIXED** |

The pre-registration did not say whether a day under 40 runs counts in the 80 %. Counting SENSEX 06-11 gives 15 of 23 and 3 of 23: the verdict is the same either way.

## Figures (a wall differs / runs)

| | NIFTY | SENSEX |
|---|---|---|
| All expiry-day runs | 123 of 1,628 (7.6 %) | 508 of 1,595 (31.8 %) |
| Put wall differs; call wall differs | 40; 85 | 317; 271 |
| Median day | 3 % | 33 % (27 % counting 06-11) |
| Largest days | 11-23 37/73; 10-27 25/73; 06-30 12/72 | 08-06 69/72; 11-26 42/73; 10-22 40/72; 10-29 38/73 |
| Band A 09:20–11:59 | 62 of 714 (8.7 %) | 192 of 700 (27.4 %) |
| Band B 12:00–13:59 | 22 of 542 (4.1 %) | 181 of 528 (34.3 %) |
| Band C 14:00–14:59 | 16 of 268 (6.0 %) | 94 of 264 (35.6 %) |
| Band D 15:00–15:24 | 23 of 104 (22.1 %) | 41 of 103 (39.8 %) |
| To-the-stop window with no wall (undefined) | 0 runs | 0 runs |
| Strikes inside the window, view against to-the-stop (median, band A → D) | 14 → 10 against 7 → 4 | 23 → 15 against 13 → 6 |

Per day (date, a wall differs / runs). NIFTY: 06-16 0/40; 06-23 7/72; 06-30 12/72; 07-07 8/71; 07-14 5/72; 07-21 2/73; 07-28 0/68; 08-04 2/73; 08-11 0/73; 08-18 0/73; 08-25 1/73; 09-01 5/73; 09-08 0/73; 09-15 6/73; 09-22 0/65; 10-06 0/73; 10-13 3/73; 10-19 2/73; 10-27 25/73; 11-03 1/73; 11-09 4/73; 11-17 3/73; 11-23 37/73. SENSEX: 06-11 0/1; 06-18 6/72; 06-25 29/72; 07-02 20/73; 07-09 36/70; 07-16 36/71; 07-23 16/71; 07-30 5/73; 08-06 69/72; 08-13 4/73; 08-20 0/73; 09-03 8/73; 09-10 1/73; 09-17 24/73; 09-24 5/73; 10-08 16/73; 10-15 31/72; 10-22 40/72; 10-29 38/73; 11-05 33/73; 11-12 15/73; 11-19 34/73; 11-26 42/73.

## What it means

- The view's window on expiry day holds about twice the strikes a to-the-stop window does, as M1 implied. On SENSEX that changes at least one wall on about a third of runs; on NIFTY on about one run in thirteen, concentrated on a few days and in the last band.
- A to-the-stop corridor was definable on every run (no undefined wall), so a narrower window is workable to 15:24.
- Per the pre-registration, MIXED → **a label on the Board's corridor on expiry day**. The operator rules.
- The reference sigma (nearest-strike straddle ÷ 0.798) runs up to 6 % high late in the day (Q1 rehearsal), so these counts are slightly low.

## What it does not settle

Which wall is the better one to show; whether walls or the corridor predict anything; the right band; days before 2026-06-11. The sigma a recomputed corridor should use (F·w_atm from the own solve) is tested in Q1.
