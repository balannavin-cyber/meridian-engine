<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_q1_prereg_FROZEN_2026-12-01.md -->
# Pre-registration FROZEN (v3): Q1, own-solved per-strike gamma and gross pin on expiry day

**Lane:** expiry (MR-EXP1). **v3 written:** Tue 2026-12-01 13:05 IST, after the operator's rulings of 10:46 and 12:24 IST (`rulings_mr_exp1.md`) and the second synthetic rehearsal. **FROZEN Tue 2026-12-01 17:42 IST by the operator's word "Freeze" (ruling R1-16).** The frozen design is draft v3, file sha256 `ed0a3d85efa93744a17b9108e9a6b1e02c157595e72d8d81f381ed6b33f3c0e9`. This file differs from it only in: this stamp, the file name in line 1, the title, the state words, gate (b3)'s end date written in (section 5), and section 13. Nothing else may change; an amendment is a new dated section at the end, of the kinds section 11 permits. No outcome has been read. The two coverage reads (counts only) are recorded in section 8.
**Changed from v2 (ruling R1-15, after the second outside review):** P3 measures the time decay instead of assuming it, and judges the size of a step against the day's own moves (section 6); a run pair is defined (section 6); what P3 can and cannot detect is restated from the new rehearsal (section 7); a stated limit on band D from the settlement window (sections 2 and 12); rehearsal test T9 (section 9). Samples, days, bands, threshold values and floors are unchanged.
**Changed from v1 (in v2):** the contract's stop time replaces a fixed 15:30 (section 2); Fyers data out (ruling D3); the four D4 definitions written out (section 4); units defined in standard deviations, not per cent (section 4); a third primary check, P3, an external one (section 6); the σ-to-the-stop leg (section 6); NC1 re-specified because the rehearsal showed v1's could not work (section 7); every coverage floor is a number.

## 1. Question

On an expiry day, can per-strike gamma and the gross pin be computed from option prices alone (an own solve), and up to what time in the session? Answered per index, per gate, per time band.

## 2. What the design rests on

- **Vendor gamma is not the truth on expiry day** (E0 F12). No primary check uses a vendor greek.
- **An own-solved gamma does not depend on the clock** (E0 F15). The price fixes w = σ√T; gamma and delta are functions of w. Q1 needs no answer to Q2.
- **Call and put at one strike agree by construction when their prices satisfy parity.** P1 therefore measures price consistency, not model accuracy. The external check is P3.
- **The contract's stop time, not 15:30.** An index option expiring on day d stops trading at: 15:30 IST to 2026-07-31; **15:40 IST from 2026-08-03 to 2026-12-04** (ADR-022); 15:30 IST from 2026-12-07 (SEBI circular of 15 Oct 2026; NSE circulars read; BSE's own circular not read). `stop_minute()` in the solver encodes it and refuses BSE dates from 2026-12-07 until confirmed. From 2026-08-03 to 2026-12-04 the index constituents are in the closing auction from 15:15, so the index spot is not a traded level after 15:15; the solve uses the parity forward throughout.

- **The last half hour is a settlement window (a stated limit, not a test).** To 2026-07-31, and again from 2026-12-07, an expiring index contract settles on an average of the constituents' prices over 15:00–15:30; from 2026-08-03 to 2026-12-04 it settled on the closing-auction price, with the constituents in the auction from 15:15. After 15:00, then, part of the settlement value is already fixed, or the index is not a traded level. The own solve prices against the parity forward, so in band D its gamma is **gamma per point of that forward**. Gamma per index point is smaller, by the share of the settlement value still open; this study does not measure that share. Band D's verdict, and the S² scale of the pin in band D, carry this limit. (The settlement rule is taken from the regulator's circular of 15 Oct 2026 as reported and from ADR-022; BSE's own notice is not read, decision D10.)

## 3. The own solve (`q1q2/expiry_solver.py`)

| Step | Rule |
|---|---|
| Run | One timestamp of one index; front-expiry legs only |
| Leg price | Per source: `hist_option_bars_1m.close` (GFDL); `historical_option_chain_snapshots.ltp`; `option_chain_snapshots.ltp`; `option_chain_snapshots` mid = (bid + ask)/2 where bid > 0 and ask ≥ bid |
| Spot S | The snapshot's `spot`; for GFDL, `hist_spot_bars_1m.close` at the same IST minute. Used only for the 5 % pin band and the S² scale |
| Forward F | Median over strikes with \|K/S − 1\| ≤ 0.4 % of K + C − P, same source and run. No such pair: the run is dropped and counted |
| w | Black-76, discount factor 1, bisection on [1e-4, 2.0], 60 steps. A leg priced at or below intrinsic (against F) plus one tick (0.05) has **no w** ("not pinned by price"), counted |
| Leg gamma | φ(d1) / (S·w), d1 = ln(F/K)/w + w/2 |
| Strike gamma, gross, pin | Rule v1.2, imported unchanged from `merdian_compute/gamma_v2.py`. Gross = gamma_strike · (OIc + OIp) · S² / 1e7. Pin = largest gross within 5 % of spot; exact ties by \|K − S\| then K |
| σ to the stop | F · w_atm, in index points; w_atm = w at K = F, linear between the two bracketing strikes. No clock |

## 4. Definitions (ruling D4)

- **Unit.** A strike in a run with both legs solved, \|ln(K/F)\| ≤ 2 · w_atm, and both leg prices ≥ 1.00 rupee. (v1 used \|K/F − 1\| ≤ 2 %, which late on expiry day is ten standard deviations wide. Rehearsal: under ±1 tick noise v1's rule gave 0.002–0.009, this rule 0.001.)
- **"Agree within 10 %".** e = \|ln(g_call / g_put)\|, a log ratio with no denominator to choose; 0.10 is about 10 % either way. R1 of a run = the median e over its units; a run with fewer than 3 units has no R1.
- **Near-zero and illiquid legs.** Legs with no w, or below 1.00 rupee, are not units. GFDL: a leg is used at minute t only if it has a bar at t (no carry-forward). Snapshots with bid and ask: an `ltp` outside [bid − tick, ask + tick] is stale and dropped, counted. Snapshots without bid and ask cannot be screened; NC1 and P3 are the guard, and this is a stated limit of gate (b1).
- **Near-tie.** A run is a near-tie when the runner-up's gross is ≥ 95 % of the top's, in either arm being compared. Pin-agreement rates are computed over runs that are **not** near-ties; the near-tie count is reported beside them.
- **"5 points".** Two separate margins: R on expiry days may exceed the controls' by at most **0.05 (log-ratio units)**; an agreement rate on expiry days may fall below the controls' by at most **5 percentage points**.
- **"80 % of days".** Each day counts once, whatever its number of runs; only days with ≥ 6 runs in the band count. A check **holds on a day** when that day's median R is at or under the line and that day's agreement rate is ≥ 90 %. **Each index must qualify on its own.**

## 5. Gates, sources and days

| Gate | Days | Prices | What it tests |
|---|---|---|---|
| **(a) vendor era** | NIFTY 2026-03-24, SENSEX 2026-03-25 (expiry); controls NIFTY 03-23, SENSEX 03-24 and 03-23 | GFDL close (full session, both days) and snapshot `ltp` (SENSEX 03-25 full session; NIFTY 03-24 09:15–09:56 only) | The inputs the history solve would use. P1 and P3 on GFDL prices; P2 GFDL against snapshot |
| **(b1) snapshots** | Expiry days 2026-03-31 → 2026-06-03 in `historical_option_chain_snapshots` | `ltp`; OI present (coverage read) | Live-era prices, one source: P1, P3 |
| **(b3) own snapshots** | Expiry days 2026-08-26 → **2026-11-30** (the end date the lane stated to the operator at 13:10 for a freeze of this text; the NIFTY expiry session of 2026-12-01, complete by the time of the freeze, is **not** in the sample), in `option_chain_snapshots` | `ltp` and mid | P1, P3, and P2 (`ltp` against mid: one feed, so a test of the price field, not of an independent source) |

**Not in this study (ruling D3): the Fyers chain, 2026-06-01 → 2026-08-28.** `merdian_ro` cannot read it and it belongs to another lane. A scope limit; it may serve a later replication under its own pre-registration, never an addition to this one.
**Excluded everywhere (seen):** 2026-08-27 both indices, 2026-09-29 NIFTY, 2026-10-01 SENSEX, 2025-11-25 NIFTY.
**Controls:** the dte 1 and dte 2 sessions of the same weeks, same sources, same run times.
**Runs:** one per five minutes at the source's timestamps. **Bands (IST):** A 09:20–11:59, B 12:00–13:59, C 14:00–14:59, D 15:00–15:24. Band E, 15:25 to five minutes before the stop (exists only where the stop is 15:40), is reported with no verdict (Q5).

## 6. Primary checks (no vendor greek)

**P1, leg agreement.** Per run: R1, and A1 = the pin from call-leg gammas equals the pin from put-leg gammas (both with the strike's total OI).
**P2, source agreement** (where two prices exist for the same leg and minute). Per run: R2 = median \|ln(g_A / g_B)\| over the unit legs solved under both; A2 = pin from A equals pin from B.

| | Absolute line | Against the controls |
|---|---|---|
| P1 | median of R1 over runs ≤ 0.10; A1 on ≥ 90 % of runs that are not near-ties | expiry median R1 ≤ controls' + 0.05; expiry A1 rate ≥ controls' − 5 points |
| P2 | median of R2 ≤ 0.10; A2 ≥ 90 % | the same margins |

P1 and P2 need a value on at least half the runs of the band (a run with under 3 units has none); otherwise that check gives no verdict in the band.

**P3, repricing (external).** A **run pair** is two consecutive runs of one source 4 to 6 minutes apart; the gap in minutes is the step. For each unit leg of the first run, from that run's w and the second run's parity forward F′ (τ = minutes from the first run to the contract's stop; for controls, trading minutes, 375 per later session):

| Quantity | Formula | Meaning |
|---|---|---|
| y | next price − price − delta·(F′ − F) | what is left of the price change after delta: time decay plus convexity |
| x | B76(F′, K, w′) − B76(F, K, w′) − delta·(F′ − F), w′ = w·√((τ − step)/τ) | the convexity (gamma's part) the solve predicts for that move |
| d | B76(F, K, w′) − B76(F, K, w) | the decay the solve would assume if variance were spread evenly over the minutes left (negative) |

The prediction is conditional on the move F′ − F. It uses no option price later than the first run.

- **Size of a step.** Judged against the day's own moves, not the solve's w (the thing under test): the day's realised step sd = median \|F′ − F\| over its run pairs ÷ 0.6745. A day with fewer than 12 run pairs is not used.
- **Step 1, the decay is measured.** On **quiet** steps (under 0.5 realised sd), over legs with at least 2 ticks of assumed decay: k = Σ(y − x) ÷ Σd, the realised decay as a multiple of the assumed one. A day and band uses the median k of its own quiet steps when it has 3 or more; otherwise the median over the band's quiet steps on all days of the same arm (same index, gate, expiry or control); otherwise the step is not scored, and counted.
- **Step 2, gamma is scored.** On **big** steps (1 realised sd or more), over legs whose predicted convexity is at least 2 ticks: **ratio = (y − k·d) ÷ x**, realised over predicted convexity. No step serves both.
- **Statistic:** the median ratio pooled over days, with a day-clustered bootstrap 95 % interval (2,000 resamples, seed 20261201). Code: `p3`, `p3_two_step`, `p3_verdict`.
- **Pass:** median in [0.80, 1.25] and the interval inside [0.67, 1.50].
- **Fail:** the interval wholly outside [0.80, 1.25].
- **No verdict:** otherwise; or fewer than 30 legs or 4 days; or **P3 does not pass on the control days** (then the data cannot carry this check, and it says nothing about expiry day).
- **Reported beside it, no line:** v2's statistic, which takes the assumed decay as true, (y − d) ÷ x on steps of one solve-σ or more; the measured k by band; the median repricing error on the scored legs with convexity, \|y − k·d − x\|, against without it, \|y − k·d\| (the comparison with a model that has no gamma); and the repricing skill (1 − median error ÷ median error of "no change"), which the rehearsal shows mostly tests delta.

**σ to the stop.** F·w_atm is **usable** in a band when, at the two strikes bracketing F, the median \|ln(w_call / w_put)\| ≤ 0.05 on ≥ 80 % of days, and P3 passes in that band. Reported beside nearest-strike straddle ÷ 0.798 (M1's reference).

**Verdict per index, gate and band** (floors: ≥ 4 expiry days and ≥ 30 runs):
- **COMPUTABLE:** P1 and (where it exists) P2 pass both lines and hold on ≥ 80 % of days, and P3 passes.
- **COMPUTABLE, consistency only:** as above but P3 gives no verdict. The record says the external check was not available.
- **NOT COMPUTABLE:** P1 or P2 fails its absolute line on ≥ 80 % of days with NC1 behaving, or P3 fails.
- **NO VERDICT:** anything else, including any floor not met. No verdict is not a shown failure and is no ground for keeping a skip.

**Combining.** Live use: computable through band X if gate (b1) or (b3) is COMPUTABLE (either kind) on both indices through X and no gate is NOT COMPUTABLE. History route (Q4): that, and gate (a) not NOT COMPUTABLE. Gate (a) has two expiry sessions, below the floor: it can block, it cannot confirm, and Q4's draft must say so.

## 7. Negative controls

- **NC1, P1 can see inconsistent prices.** The call at run t paired with the put at t − 15 minutes. On expiry days, in each of bands B, C and D, the median R1 must rise by at least 0.03 over the matched R1. If not, P1 gives no verdict in that band. (v1 required > 0.10 in bands C and D. The rehearsal gave 0.046 / 0.079 / 0.067 / 0.132 for A to D against 0.000 matched: the parity forward absorbs part of a uniform lag. v1's NC1 would have voided band C on clean data.)
- **NC2, does the pin carry gamma.** How often the own pin equals the OI-only pin. At ≥ 95 % in a band, pin agreement says nothing about gamma there and the verdict rests on R1, R2 and P3; the record says so.
- **NC3, rehearsal (done; section 9).**

**What the rehearsal showed about sensitivity, stated plainly.** P1 at 0.10 is a materiality line (gamma known to about 10 %), not a fine detector: a five-tick error on the at-the-money call moves that strike's e by 0.004–0.013, and a put series stale by up to an hour stays near or under 0.10–0.13. That is because near-money gamma is insensitive to small price errors, which is the property Q1 is asking about. The controls margin (0.05) is the sharper consistency test.

**What P3 can and cannot detect (rehearsal T9; pooled over bands, 12 days a case).**

| Planted | Two-step ratio | Verdicts |
|---|---|---|
| Gamma right; even variance clock, three uneven ones, ±2 tick noise, dte-1 control | 0.95–1.04 | PASS 6 of 6 |
| Predicted gamma half the true (w × 2); four clocks and the control | 1.90–2.03 | FAIL 5 of 5 |
| Predicted gamma double the true (w × 0.5); four clocks and the control | 0.56–0.62 | FAIL 5 of 5 |
| w × 1.25 (gamma about 20 % low); four clocks | 1.19–1.28 | PASS 2, NO VERDICT 2 |
| w × 0.8 (gamma about 25 % high); four clocks | 0.80–0.89 | PASS 3, NO VERDICT 1 |

- **A P3 pass means gamma is right to within roughly ±25 %, no finer.** It catches a factor of two either way.
- **Why v2's statistic was replaced.** With gamma exactly right it read 1.04 under an even clock and 0.98–1.14 under the uneven ones, because it takes the assumed decay as true; at the money the decay over a step is about as large as the convexity gained on a one-σ move. It read 1.37–1.51 on the w × 1.25 case, above the pass band, but through the decay term, so it could not tell a wrong gamma from a wrong decay assumption. The two-step ratio stayed at 0.95–1.04 across the same clocks.
- **By band.** A right gamma passed in 24 of 24 band-cases. A gamma wrong by a factor of two passed in 0 of 40, failed in 27 and gave no verdict in 13. **In band D it failed in 1 of 10 and gave no verdict in 9** (36 to 374 legs over 12 days): there a pass is informative, and a no-verdict is what a wrong gamma would also give.
- **Against a model with no gamma.** With gamma right, the median repricing error on the scored legs was 0.26–0.29 rupees with convexity against 0.68–0.80 without (control 0.28 against 0.47). With gamma wrong by a factor of two, convexity bought nothing (3.39–4.29 against 3.38–4.33).

## 8. Coverage reads (counts only; not outcome reads)

Run 1 Dec ~09:50–10:00 IST after plan checks (index scans, under 1,000,000 rows). The v1 single statement was not run: its plan scanned all 19 GB of option bars.
- **Snapshots, 2026-03-16 → 03-31:** NIFTY days 03-20, 21, 23, **24 (expiry; 9 minutes, 09:15–09:56)**, 25, 27; SENSEX 03-16, 20, 23, 24, **25 (expiry; 75 minutes, 09:16–15:27)**, 27. `ts` is real UTC. **OI is present** (front-expiry rows with `oi > 0`: NIFTY about 50 %, SENSEX 67–75 %; April to June samples likewise). Vendor IV on 27 % of SENSEX front rows on 03-25 against about 74 % elsewhere.
- **GFDL bars, the five day-index pairs:** 375–376 minutes each, OI and close > 0 on 99.98–100 % of front-expiry rows; timestamps IST labelled as UTC (TD-087).

## 9. Rehearsal on synthetic days (planted answers; `q1q2/rehearse.py`, output `q1q2/rehearsal_output_2026-12-01.txt`)

T1 to T8: six expiry days and six dte-1 days. T9: twelve expiry days for each of four variance clocks (even; the last hour carrying double; the last hour carrying half; U-shaped) and twelve dte-1 days. 50-point strikes, prices rounded to the tick. Figures are medians by band A / B / C / D unless said.

| Test | Planted | Result |
|---|---|---|
| T1 P1, clean | consistent prices | R1 0.000 in every band, expiry and control; A1 183/183, 129/129, 61/61, 28/28. Units per run 13 / 9 / 6 / 3: **band D has R1 on 19 of 30 runs** |
| T1c | ±1 tick noise on every leg | R1 0.001; A1 unchanged |
| T2 | at-the-money call +5 ticks | that strike's e 0.004 / 0.006 / 0.008 / 0.013; run median unmoved |
| T3 (NC1) | put stale by 15 min | R1 0.046 / 0.079 / 0.067 / 0.132 (30, 45, 60 min: 0.04–0.12) |
| T4 (NC2) | OI ×40 at one strike | own pin = OI pin 96/96, 72/72, 34/36, 7/15; ordinary OI 173/192, 82/144, 28/72, 2/30 |
| T5 P2 | two quotes of the same prices; then source B 10 min late | R2 0.000–0.001, A2 all agree; late: R2 0.114 / 0.179 / 0.244 / 0.324 (fails) |
| T6 P3, v2's statistic (now reported with no line) | correct gamma; gamma halved; doubled; w × 1.25; ±2 tick noise | ratio 1.05 / 1.03 / 1.01 / 0.99 (control 0.98–1.11); halved 1.79–2.86; doubled 0.13–0.29; ×1.25 1.27–1.59; noise 0.99–1.06 (control 0.96–1.14) |
| T9 P3, two-step (the statistic) | as section 7's table, under four variance clocks | section 7. Measured decay ÷ assumed, gamma right: even clock 0.95–0.97; uneven clocks 0.48–1.22 by band. Steps scored 262–272 a case; none unscored; 7–24 used the band's decay |
| T7 σ to the stop | known σ | F·w_atm ÷ planted 1.000 / 1.001 / 1.002 / 1.005; nearest-strike straddle ÷ 0.798 reads 1.002 / 1.005 / 1.019 / 1.057 (so M1's ratios are understated by up to 6 % late in the day) |

Limits: the synthetic has no asynchrony between legs, no bid-ask bounce beyond the noise planted, no stale last trades, and a volatility that does not jump within a day (the uneven clocks change how fast variance runs off, not its level). It shows each check can pass and can fail; it does not say what real data will give. The continuity code (section 10) is not rehearsed.

| File | SHA-256 |
|---|---|
| `q1q2/expiry_solver.py` | `620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08` |
| `q1q2/synth.py` | `81b960752774d19fe5a19b0e86c47d29e72a25df889b5e653b9a3fba2c8e64e4` |
| `q1q2/rehearse.py` | `169cb5817ca9420d1f7deea5ca4c785d254322d45e515a409c98ded4240fe0c3` |
| `q1q2/rehearsal_output_2026-12-01.txt` | `32dc8a3fb95856c07ec8145ffb78d81405189bb547d56e0c4ad9de470753ce23` |

The first 103 lines of the output (T1 to T8) are byte-identical to v2's output (`27551ac2…`): the changes added tests and altered none. v2's solver was `840830f8…`.

## 10. Secondary and descriptive (no verdict weight)

- **Continuity:** own gross pin against the vendor-based rule v1.2 pin on the same run (`gex_run_v2` where the run exists, else rule v1.2 on the snapshot's vendor gamma), read beside the OI-only pin's agreement with the vendor pin.
- **`hist_gamma_metrics`, gate (a):** net gex from the GFDL arm, with that writer's spot, rate and clock, against the stored `net_gex` on the same minutes. A reproduction line. It is not a third comparator: same method, same inputs, no per-strike gamma or pin (E0 F3).
- **For Q2 and the pin lane:** own gamma against vendor gamma by band; the vendor's call/put gamma ratio by band. Counts: runs with no forward; legs with no w; stale legs dropped.

## 11. Execution (after the freeze)

- Step 0: column and access check on each source (including whether the March–June snapshots carry bid and ask). A column-name fix is recorded, not an amendment of design.
- Extraction as `merdian_ro` through `bin/roq.sh`, to files on the box, outside 08:30–15:40 IST, each job under `ulimit -v`, one Claude Code session in its own tree; the solve runs on the extract. Gate (a)'s GFDL extract uses `idx_hist_option_chain_snap` (five day-index pairs, 343,872 front-expiry rows). No write to the database.
- One look. At most two amendments before any result, of these kinds only: a column-name fix, a type conversion, a split of a statement.
- Report: per index, gate and band, every figure with its denominator, the controls beside it, NC1 and NC2, the verdict, and what is not settled.

## 12. What the result will not settle

Whether gamma or the pin predicts price; which of the vendor's call or put gamma is right; the vendor's clock (Q2); the minutes after 15:24 (Q5, band E descriptive); **gamma per index point after 15:00** (section 2: band D is gamma per forward point); a gamma error under about 25 % (section 7); net gex on expiry day; anything about June to mid-August 2026 (no source in this study).

## 13. Before the freeze

| Item | State |
|---|---|
| Fyers chain | Out (ruled) |
| Threshold values | Kept (ruled); definitions as section 4 |
| End date of gate (b3) | 2026-11-30 |
| The freeze | Done: Tue 2026-12-01 17:42 IST, the operator's word "Freeze", taken as both Q1 and Q2 |

## Amendment 1 (Wed 2026-12-02 05:10 IST; section 11's kind "a split of a statement"; before any result)

The extraction (`q1q2/extract.py`) stopped twice on the same statement with the 30 s statement timeout: the pull of NIFTY Mon 2026-09-14 from `option_chain_snapshots`, an exchange holiday (Ganesh Chaturthi) with no rows. The operator's plain `EXPLAIN` (2026-12-02 04:59) showed why: the single statement found the day's front expiry by `min(expiry_date)` through `idx_ocs_symbol_expiry_strike_type`, with the day only as a filter, so a day with no rows walks that index to its end. The same statement written over the day's rows only uses `idx_ocs_ts_symbol_expiry` with the day as an index condition.

- **Change:** each snapshot day is now two statements: the front expiry from the day's own rows, then the day's rows for that expiry. For a trading day the rows returned are the same; on a fixture, the new script's 18 files and manifest (with file hashes) were byte-identical to the old script's. A day with no front expiry has a manifest line with 0 rows and no file, as before.
- **Added check:** step 0 now also requires the front-expiry plan, on a holiday, to carry the day's `ts` range in an index condition. Tested on the two plans the operator pasted: the failing plan fails it, the fixed plan passes.
- **Kept:** the 140 day-pulls already on disk (116 from `historical_option_chain_snapshots`, 24 from `option_chain_snapshots`), made by the old statement; the resume skips them.
- **Script:** sha256 `7c666b04014d616069186d5f94ea2263b7121222486fc5fc46e562485b8b8399` (was `d32893069e611db140a22926d10943fa4e6e4733ebc5e3d77adf31b287eb7090`).
- **Lesson for the record:** the plan check of 1 Dec looked only for a sequential scan and so could not fail for this reason; its probe day had data. Amendments used: 1 of 2.
