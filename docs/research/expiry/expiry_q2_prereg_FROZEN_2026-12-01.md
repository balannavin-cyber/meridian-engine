<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_q2_prereg_FROZEN_2026-12-01.md -->
# Pre-registration FROZEN (v3): Q2, the vendor's expiry clock

**Lane:** expiry (MR-EXP1). **v3 written:** Tue 2026-12-01 13:05 IST, after the operator's rulings of 10:46 and 12:24 IST (`rulings_mr_exp1.md`). **FROZEN Tue 2026-12-01 17:42 IST by the operator's word "Freeze" (ruling R1-16).** The frozen design is draft v3, file sha256 `42bbcad4d19bf4d631682bedd26ac8b45ff6e4acd9a6e060b2e3fb902e7457a4`. This file differs from it only in: this stamp, the file name in line 1, the title, the state words, the freeze instant written in (section 3), and section 9. Nothing else may change; an amendment is a new dated section at the end, of the kinds section 8 permits. No outcome read for the confirmatory sample.
**Changed from v2 (ruling R1-15, after the second outside review):** two more conditions before a hypothesis "stands" (section 5); what each period can and cannot separate, with dates (section 4); what the answer is worth in size (section 5); the decision rule rehearsed, including a clock that wobbles from day to day (section 6). Sample, hypotheses and the other lines are unchanged.
**Changed from v1 (in v2):** hypotheses are clock times per period, because the contract's stop time changed twice (section 2); one new hypothesis, the stop time read as UTC (section 4); the confirmatory sample is days nobody has examined (ruling D8; section 3); a rule for telling two hypotheses ten minutes apart (section 5).

## 1. Questions

- **Q2a.** On expiry day, at what clock time does the vendor's IV imply the contract expires, and is that a fixed time?
- **Q2b.** Which tiles and stored columns show a vendor IV, theta or vega on expiry day, and what each should show given Q2a.

Wording, fixed now: the result is an **effective expiry-time discrepancy** inferred through a pricing model. It is not a statement about the vendor's code.

## 2. Periods (the contract's stop time on its expiry day)

| Period | Days | Expiring index contracts stop | Segment close |
|---|---|---|---|
| R1 | to 2026-07-31 | 15:30 IST | 15:30 |
| R2 | 2026-08-03 → 2026-12-04 | 15:40 IST (ADR-022) | 15:40 |
| R3 | from 2026-12-07 | 15:30 IST (SEBI circular of 15 Oct 2026; NSE circulars read) | 15:45 |

BSE's own circular for R3 is not read: no SENSEX day from 2026-12-07 enters until the operator confirms it. Each period is analysed on its own.

## 3. Days and runs

**Already seen, descriptive only:** M1 read the at-the-money relation between vendor IV and the straddle on the expiry days 2026-06-11 → 11-26 (about 341–355 minutes after 15:30; by period, to 31 July against from 1 August: SENSEX 332–340 against 342–343, NIFTY 341–359 against 347–348). The mandate's three golden days gave 335–348. None of these is confirmation.

**Confirmatory sample (ruling D8):**
- **R1:** every expiry day in `historical_option_chain_snapshots`, 2026-03-16 → 2026-06-03, both indices. The records show no examination of vendor IV on these days: M1's data begin 06-11; the coverage reads counted rows; FOI1 compared prices on 06-02 and 06-03, not IV.
- **Forward:** expiry days **after the freeze of this text (Tue 2026-12-01 17:42 IST; the first is SENSEX Thu 2026-12-03)**, in `option_chain_snapshots`, reported per period once an index has 5. The NIFTY expiry session of 2026-12-01 ended before the freeze: descriptive only.
- `option_chain_snapshots` expiry days from 2026-08-26 to the freeze: descriptive only.

**Controls:** dte 1 and dte 2 days of the same weeks (reported: is the implied time the same at every dte).
**Runs:** one per five minutes; bands A 09:20–11:59, B 12:00–13:59, C 14:00–14:59 IST. Later runs are descriptive.

## 4. Method and hypotheses

A leg's price fixes w = σ√T on any clock (E0 F15). The vendor reports σ_v. Its implied time is **T_v = (w / σ_v)²** in calendar minutes (365-day year), and its implied expiry instant is the run's time plus T_v, expressed as an IST clock time on the expiry date. No vendor gamma is used. Solver: `q1q2/expiry_solver.py` (`implied_expiry_offset`).

| Step | Rule |
|---|---|
| w | as Q1 section 3 |
| Units | legs with \|K/F − 1\| ≤ 1 %, vendor IV between 1 and 100 vol points, w solved; calls and puts reported separately and pooled |
| Forward specs | **F:** w under the parity forward. **S:** w under spot with a flat 6.5 % rate. A verdict stands only if both give it; otherwise "depends on the forward convention, no verdict" |
| Cross-checks | T from vendor vega, T = (100·vega / (S·φ(d1)))²; from vendor gamma, descriptive only (five-decimal steps; legs disagree on expiry day); theta descriptive |

**Hypotheses for the vendor's expiry instant (IST):**

| | R1 | R2 | R3 |
|---|---|---|---|
| H-stop: the contract's stop time | 15:30 | 15:40 | 15:30 |
| H-2110: a fixed 21:10 (the mandate's "+340") | 21:10 | 21:10 | 21:10 |
| H-utc: the stop time read as UTC (+5 h 30) | **21:00** | 21:10 | 21:00 |
| H-utc-seg: the segment close read as UTC | 21:00 | 21:10 | 21:15 |
| H-midnight | 24:00 | 24:00 | 24:00 |

H-utc was added after M1, from M1's own figures. That is why it is tested only on days M1 did not touch.

**What each period can separate.**
- **R1** (the March to June snapshot days): H-2110 from H-utc, ten minutes apart. H-utc-seg has H-utc's time and is one candidate with it.
- **R2:** nothing among the evening hypotheses; all three sit at 21:10. R2 also has no confirmatory days: its snapshot days to the freeze are descriptive, and after the freeze it has at most one expiry day an index (NIFTY 1 Dec, SENSEX 3 Dec). **R2 gets no verdict.**
- **R3:** all three evening hypotheses, and it is the one period where the stop time moved back while the segment close moved on, so it shows whether the vendor's clock follows the contract. It needs five expiry days an index: by the calendar NIFTY 8, 15, 22, 29 Dec 2026 and 5 Jan 2027; SENSEX 10, 17, 24, 31 Dec 2026 and 7 Jan 2027 (exchange holidays not checked; SENSEX also waits on decision D10). **No R3 verdict before 5 January 2027 (NIFTY) and 7 January 2027 (SENSEX).**

## 5. Decision lines (per index and period; a period needs ≥ 5 expiry days and ≥ 200 units)

Per day: the median implied instant over units in bands A to C, its interquartile range, and the band medians.

- **Fixed clock:** within-day interquartile range ≤ 30 minutes on ≥ 80 % of days; band medians within ±20 minutes of each other on ≥ 80 % of days; day medians spanning ≤ 30 minutes.
- **Which hypothesis:** the one nearest the median of the day medians. It **stands** only if all four hold; otherwise the result is "fixed clock at about hh:mm; X and Y not separated". Hypotheses that share a time in a period are one candidate there. Code: `q2_decide`.
  1. That median is within ±15 minutes of it.
  2. The day-clustered bootstrap 95 % interval of that median (2,000 resamples, seed 20261201) holds no other hypothesis's time for the period.
  3. The median is at least twice as close to it as to the next nearest hypothesis. (Between 21:00 and 21:10: at or before 21:03:20 for the first, at or after 21:06:40 for the second; in between, not separated. Without this line a clock exactly midway would have "stood" for one of them on clean data: rehearsal T8b.)
  4. The day medians of calls alone, and of puts alone, each have the same nearest hypothesis.
- **Fixed, matching none:** fixed clock, nothing within ±15 minutes: the time is reported with its interval.
- **Not a fixed clock:** the fixed-clock lines fail; the shape by band and dte is reported.
- **One clock across greeks:** T from vega within ±30 minutes of T from IV on ≥ 80 % of units.
- **Insufficient:** fewer than 5 expiry days or 200 units: no verdict for that index and period.

**What the answer is worth.** Ten minutes in the vendor's expiry instant changes a vendor IV restated onto the stop-time clock by 1.4 % at 15:00 (√(370/360)) and 0.7 % at 09:20 (√(710/700)). So "H-2110 and H-utc not separated" leaves Q2b's restatement uncertain by under 1.5 %. The finding that carries weight is whether the clock is fixed and sits in the evening rather than at the stop time (a factor of 1.7 to 2.4 on σ, M1). Own-solved gamma needs neither.

## 6. Negative controls

- **NC1, pipeline.** σ_v replaced by an own IV solved on the stop-time clock must return the stop time ± 5 minutes on every day; otherwise nothing is read.
- **NC2, rehearsal (done).** Synthetic days with the vendor IV planted on a known clock (`q1q2/rehearse.py`, test T8; hashes in the Q1 draft, section 9):

| Planted | Recovered (minutes after the stop: median of day medians; day range; within-day IQR) |
|---|---|
| the stop time | −0.005; −0.0 to 0.0; 0.5 |
| +330 | 329.986; 329.9 to 330.0; 1.4 |
| +340 | 340.002; 340.0 to 340.0; 1.4 |
| +510 | 510.035; 510.0 to 510.1; 1.9 |
| a trading-minute clock (not a fixed time) | band medians 1,329 / 688 / 295: fails the fixed-clock lines, as it must |
| NC1 | 0.0 |
| five days at +330, then at +340 | intervals 330.0–330.1 and 340.0–340.0: separable **on clean data**; real vendor IV noise is unknown |

The decision rule itself (test T8b; five days; hypotheses at 0, +330, +340, +510 minutes after the stop):

| Planted | Rule returns |
|---|---|
| calls and puts at +330; at +340 | stands: H-utc; stands: H-2110 |
| both at +333 | stands: H-utc |
| both at +334; both at +335 | not separated (line 3) |
| calls +330, puts +338 | not separated (line 3; pooled median 334.3) |
| calls +326, puts +336 | not separated (line 4: calls nearest H-utc, puts nearest H-2110; pooled median 331.6 would otherwise have stood) |
| both at +330 with a 6-minute day-to-day wobble (one draw) | not separated (median 337.0, interval 324.7–343.8) |
| both at +400 | fixed clock, matching no hypothesis |
| a period where two hypotheses share a time | stands for the pair, named together |

How often the rule names a wrong hypothesis when the true clock is +330 and the day medians wobble (test T8c; 300 trials each; lines 1 to 3 only; 400 resamples a trial for speed):

| Days | Day-to-day sd | Stands, right | Stands, wrong | Not separated |
|---|---|---|---|---|
| 5 | 2 / 4 / 6 / 10 min | 299 / 266 / 222 / 98 | 0 / 0 / 1 / 6 | 1 / 34 / 77 / 196 |
| 8 | 2 / 4 / 6 / 10 min | 300 / 294 / 268 / 197 | 0 / 0 / 1 / 2 | 0 / 6 / 31 / 101 |
| 11 | 2 / 4 / 6 / 10 min | 300 / 295 / 282 / 203 | 0 / 0 / 0 / 7 | 0 / 5 / 18 / 90 |

A wrong name in at most 1 of 300 trials up to a 6-minute wobble, and in 2 to 7 of 300 at 10 minutes. With five days the bootstrap interval of a median can only take the days' own values, so it is coarse; that is why lines 3 and 4 exist. If the day medians span more than 30 minutes the fixed-clock line fails first and no hypothesis is named.

- **NC3, the line can fail on real data.** The implied instant recomputed with each run's minutes-to-stop taken from the run 30 minutes earlier must fail the band-median line.

## 7. Q2b: the list

| Where | Vendor quantity | Expiry day today |
|---|---|---|
| `option_chain_snapshots.iv`, `.vega`, `.theta` (`ingest_option_chain_local.py:309-310`) | IV, vega, theta | stored; no view in `sql/` reads `theta` or `vega` |
| `historical_option_chain_snapshots.iv` | IV | stored |
| `volatility_snapshots.atm_iv_avg` | ATM IV | feeds σ for the corridor's wall selection (`v_gex_strike_walls`, Board B5, C3, F3; measured by M2) and for `dist_sigma`, which the Board does not read (Board `d7642c2`) |
| `v_iv_term_structure` | leg 1 ATM IV, term slope, forward vol | shown with a flag |
| `v_iv_surface` | raw `ce_iv`, `pe_iv` | raw shown; derived withheld |
| `v_gex_repriced_flip`, `v_gex_greeks_l2_*`, `v_dex_repriced_zero`, `v_delta_drift_flow_vs_book` | vendor IV paired with an own T to 15:30 | skipped today; if computed as written they would pair two clocks (E0 F6), and "15:30" is itself wrong in R2 |

The study adds a column, **what it should show**, by one rule fixed now: where Q2a finds a fixed vendor instant other than the stop time, a vendor IV on expiry day is restated on the stop-time clock, σ_stop = w / √T_stop, or replaced by an own IV; vega and theta follow. Where no fixed clock is found, "own solve only". Restate or replace is a ruling for E3.

## 8. Execution and limits

As Q1 section 11: Step 0 column check; extraction as `merdian_ro` through `bin/roq.sh` outside 08:30–15:40 IST under `ulimit -v`; one look; at most two amendments of the permitted kinds. R1 is reported as soon as it is read; forward periods when they reach 5 days.

**Will not settle:** how the vendor computes anything; whether its clock is "wrong" for a trading purpose; conventions beyond specs F and S; anything after 15:00 IST; R2 (no verdict by construction); R3 before January 2027.

## 9. Before the freeze

| Item | State |
|---|---|
| Sample (ruling D8) | As section 3 |
| BSE stop time in R3 | To be confirmed before any SENSEX day from 2026-12-07 |
| The freeze | Done: Tue 2026-12-01 17:42 IST, the operator's word "Freeze", taken as both Q1 and Q2 |

## Amendment 1 (Wed 2026-12-02 05:10 IST; Q1 section 11's kind "a split of a statement"; before any result)

The extraction (`q1q2/extract.py`) stopped twice on the same statement with the 30 s statement timeout: the pull of NIFTY Mon 2026-09-14 from `option_chain_snapshots`, an exchange holiday (Ganesh Chaturthi) with no rows. The operator's plain `EXPLAIN` (2026-12-02 04:59) showed why: the single statement found the day's front expiry by `min(expiry_date)` through `idx_ocs_symbol_expiry_strike_type`, with the day only as a filter, so a day with no rows walks that index to its end. The same statement written over the day's rows only uses `idx_ocs_ts_symbol_expiry` with the day as an index condition.

- **Change:** each snapshot day is now two statements: the front expiry from the day's own rows, then the day's rows for that expiry. For a trading day the rows returned are the same; on a fixture, the new script's 18 files and manifest (with file hashes) were byte-identical to the old script's. A day with no front expiry has a manifest line with 0 rows and no file, as before.
- **Added check:** step 0 now also requires the front-expiry plan, on a holiday, to carry the day's `ts` range in an index condition. Tested on the two plans the operator pasted: the failing plan fails it, the fixed plan passes.
- **Kept:** the 140 day-pulls already on disk (116 from `historical_option_chain_snapshots`, 24 from `option_chain_snapshots`), made by the old statement; the resume skips them.
- **Script:** sha256 `7c666b04014d616069186d5f94ea2263b7121222486fc5fc46e562485b8b8399` (was `d32893069e611db140a22926d10943fa4e6e4733ebc5e3d77adf31b287eb7090`).
- **Lesson for the record:** the plan check of 1 Dec looked only for a sequential scan and so could not fail for this reason; its probe day had data. Amendments used: 1 of 2.
