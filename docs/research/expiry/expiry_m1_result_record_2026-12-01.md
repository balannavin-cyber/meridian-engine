<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_m1_result_record_2026-12-01.md -->
# Result record: M1, the one-day σ on expiry day (MR-EXP1, Tue 2026-12-01)

**Pre-registration:** `expiry_m1_sigma_clock_prereg_DRAFT_2026-12-01.md`, the text in project knowledge at the time of the run (version `2f066a94be88fb7295e29bf61b94a672b07067d6ecdc04c7410f017edf9f1361`). **The operator ran M1 without the words "freeze M1"**; that text is treated as the frozen one, unchanged since. SQL `m1/m1a.sql` and `m1/m1b.sql` (hashes in the pre-registration), run once each in the SQL editor in market hours after the plan check (light: one scan of `gamma_metrics`, one index probe per run). Outputs pasted about 09:50 IST: `m1/m1_outputs_2026-12-01.md`. Read by `m1/m1_read.py` (sha256 `16a093d0a96c406f7f9f62fc16711f48cfdf5c092c5bd1aded8ebec1b2652ccd`). No amendment.

## Result in one line

**Pre-registered verdict: NO VERDICT on both indices, by the coverage rule as written.** The measured figures are unambiguous and are recorded below as description. D6 is the operator's ruling.

## What came back

| | NIFTY | SENSEX |
|---|---|---|
| Expiry days returned | 23 (2026-06-16 → 11-23) | 23 (2026-06-11 → 11-26; 06-11 is one stray run) |
| Every week from the first day present? | yes (holiday weeks on the Monday: 10-19, 11-09, 11-23) | yes |
| Control days (dte 1, 15:00–15:24) | 20 | 23 |
| Control R inside 0.80–1.25 | **20 of 20** (min 1.060, median 1.075, max 1.080) | **23 of 23** (1.071 / 1.076 / 1.079) |
| Runs with no ATM IV | 0 | 0 |

**R by band on expiry days** (R = the view's σ over the σ priced by the ATM straddle; median of the day medians; days with R ≥ 1.25 over days with a value; runs):

| Band (IST) | NIFTY R (min–max) | ≥ 1.25 | Runs | SENSEX R (min–max) | ≥ 1.25 | Runs |
|---|---|---|---|---|---|---|
| A 09:20–11:59 | 1.806 (1.766–1.831) | 23/23 | 714 | 1.813 (1.743–1.836) | 23/23 | 700 |
| B 12:00–13:59 | 2.040 (2.002–2.078) | 23/23 | 542 | 2.056 (2.006–2.081) | 22/22 | 528 |
| C 14:00–14:59 | 2.252 (2.089–2.291) | 23/23 | 268 | 2.270 (2.238–2.290) | 22/22 | 264 |
| D 15:00–15:24 | 2.358 (1.854–2.408) | 23/23 | 104 | 2.394 (2.088–2.418) | 22/22 | 103 |

On every expiry day and in every band, the view's σ is 1.74 to 2.42 times the move the market prices to the close; `dist_sigma` is understated by the same factor. The control holds within 8 % of 1 on every day.

## Why the verdict is "no verdict"

§5's reading rule: "an index with far fewer expiry days than weeks in the window is reported as a coverage gap … and the verdict for that index is then no verdict." The window opened 2026-03-08 (38 weeks); `gamma_metrics` returned expiry-day rows only from 2026-06-11. 23 days against 38 weeks meets "far fewer" on a plain reading. The rule gave a reason ("it would mean `expiry_date` is not the front expiry") that the data do not bear out: every week from June onward is present. But the rule set no number, and choosing a reading after seeing the result is what a pre-registration exists to prevent. So the pre-registered verdict is no verdict; §4 then says "copy like-for-like with the flag, and record why". The why is this section. The defect is the draft's (an unquantified rule), not the data's.

Side fact for E0 F2: `gamma_metrics` holds no expiry-day row with `expiry_date` set and a straddle before 2026-06-11, which agrees with the Data Inventory's first row of 2026-06-10 rather than §D.12.5's Apr 2025 start (for these columns at least).

## Descriptive reading, not pre-registered (feeds Q2; no verdict)

If the vendor's ATM IV prices the straddle on its own clock, straddle ≈ 0.798 · S · σ_v · √T_v, and R = √((1/252) / T_v). Solving each band's median R for T_v and subtracting the time left to 15:30 at the band's middle:

| | A | B | C | D | dte-1 control |
|---|---|---|---|---|---|
| NIFTY implied offset after 15:30 (min) | 347 | 349 | 349 | 355 | 347 |
| SENSEX | 342 | 341 | 342 | 344 | 341 |

A single fixed offset of about 341–355 minutes after 15:30 IST reproduces every band on both indices and the dte-1 control. The mandate's exploratory §4 found 335–348 on three other days. This is a post-hoc reading of an ATM-level aggregate: it is evidence for Q2's hypothesis H3, not a test of it. **Consequence for Q2:** its ATM-level version has now been seen on the 2026-06-11 → 11-26 expiry days, so Q2's confirmatory sample should move to days M1 did not touch (the snapshot era, 2026-03-16 → 2026-06-03, and forward days from 2026-12-02); amendment proposed in the Q2 draft.

**Consequence for any fix.** A remaining-time σ built from the vendor IV (σ_v · √T to 15:30) would err the other way: in band C by √(62.5/411) ≈ 0.39, so 2.6 times too small. The σ that matches the priced move needs no clock: straddle_atm / 0.798.

## Added 1 Dec ~11:05 IST (no figure above is changed)

- **The offsets above are measured from 15:30.** Contracts expiring from 2026-08-03 to 2026-12-04 stopped at 15:40 (ADR-022). Cut by that date, a further after-the-fact look at the same output: to 31 July against from 1 August, SENSEX 332–340 against 342–343 minutes, NIFTY 341–359 against 347–348 (7 and 15–16 days). One reading: the vendor takes the stop time as a UTC time (21:00 IST, then 21:10). Q2 v2 tests that on days this study did not touch.
- **The Board does not read `dist_sigma`** (Board `d7642c2`). What this study measured is the view's sigma; on the Board it acts through the corridor's wall selection (M2), not through a displayed distance.
- **The straddle reference is slightly high late in the day** (nearest strike, not the forward): the Q1 rehearsal puts it at +0.2 % to +5.7 % from band A to D, so the ratios above are understated by that much.

## What it does not settle

Days before 2026-06-11; whether the straddle move is the right distance for a Board reader; any dte other than 0 and the dte-1 control; the vendor's clock as a tested result (Q2).
