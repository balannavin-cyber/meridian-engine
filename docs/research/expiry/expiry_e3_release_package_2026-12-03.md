<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_e3_release_package_2026-12-03.md -->
# E3 release package: expiry-day computation, item by item (MR-EXP1, written Thu 2026-12-03 11:36 IST)

**For the operator's approval. Nothing here is applied; no view, table, rule file or Board file was changed.** Ruling R1-26 (3 Dec, 08:01 and 08:10): February and late December are not release dependencies; the lane validates on data already held and returns one item-level recommendation. Q1-R stays on file as research; 1 and 3 December remain unread.

**What kind of evidence this is.** Engineering validation on days already seen (to 2026-11-30), iterated: the arithmetic check passed on its third run after two errors of the check itself were corrected, both failed runs kept. It is not a prospective statistical confirmation and no recorded research verdict is changed. It does not certify the market's gamma: every comparison is between figures drawn from option prices.

## 1. The evidence

| Tag | What was done | Result | Where |
|---|---|---|---|
| V-math | The solver's price, implied volatility, gamma and delta against a second routine sharing no code; six lines set first | All six pass (run 3). Price to 3e-16; volatility recovered to 1.3e-11 on 666 legs, refused on all 36 legs at or under intrinsic plus a tick; gamma to 4.9e-5 against a numerical second difference; delta to 4.5e-7 | `q1q2/verify_math.py`, three output files, commit `3caaa05` |
| V-inputs | 124 day-files, both indices, March–June and August–November snapshots, mid prices behind the quote filter; 8,501 runs | A solve on every run but one (NIFTY, last band, 1 of 24). Pin produced on 96–100 % of runs in every cell | `q1q2/engval_2026-12-03/`, commit `937aa12` |
| V-noise | Every price redrawn inside its bid-ask, 8 times a run | Pin unchanged on 98–100 % of draws in every cell | same |
| V-gates | Two candidate gates: price floor ₹1; gamma moving over 5 % for one tick | Open to 15:00: the pin changes on 0 runs in every cell; exposure removed 0–5 % (median), at most 13 %. Last stretch before the stop: pin changes on 3/44, 2/23, 1/39, 4/24 (floor) and 13/44, 11/23, 3/39, 9/24 (sensitivity); exposure removed up to 100 % on single runs | same |
| V-vendor | Own-solve pin against the pin from the vendor's stored gammas (rule v1.2: the Board's pin) | Ordinary days: the same on 98–100 % of runs, all 18 cells. Expiry days to 15:00: 99–100 %, all 12 cells. Next band: 87–96 % (August–November). Last stretch: 52 %, 59 %, 65 %, 90 % | same |
| V-sources | Vendor bars and Fyers bars (last trades) against the snapshot mid, time-matched | Median gamma gap 0.8–3.0 % in 17 of 18 cells (one of 8.1 % on 5 runs); pin the same on 94–100 % of paired runs. Days: bars 2 (NIFTY) and 3 (SENSEX); Fyers 4 | same |
| M1, M2 | One-day sigma against the priced move; corridor walls under a sigma to the stop | Sigma 1.74–2.42 times the priced move on every expiry day and band; a wall differs on 7.6 % of NIFTY runs and 31.8 % of SENSEX runs | M1 and M2 result records, 1 Dec |
| E-e | Own sigma to the stop (forward × w at the forward) against the nearest-strike straddle | 1.000–1.023 in bands A to C | result record, 2 Dec, section 2 |
| Diag | Why the 2 Dec look failed; price response | 1,676 of 1,679 pin misses were a strike missing from one side; on common strikes the pins agree on 6,725 of 6,725 run-values. Price response with the skew slide: 0.76–1.32 on expiry days, bands A to C | diagnostic records, 3 Dec |

**"Last stretch before the stop"** is the final 30 minutes on a 15:30 stop (band D, March–June) and the final 15 minutes on a 15:40 stop (band E, August–November). From 2026-12-07 NSE contracts stop at 15:30 again.

## 2. Conventions, reconciled at source level

- **Gamma** is the Black-Scholes spot gamma, pdf(d1) / (S × w), with d1 taken on the parity forward and w = sigma × sqrt(T) solved as one number. No clock enters. It is per index point of spot, the unit the stored vendor gamma has, so `gamma × OI × S² / 1e7` is the same exposure unit the engine stores (the hedge for a 100 % move; the board's `_1pct` views scale it, ADR-032).
- **Delta** in the solver is the forward delta (the price's derivative in the forward). Call delta minus put delta is exactly 1 in that convention; that is what the check tested. A spot delta differs by the factor F/S.
- **Carry and discount.** Carry and dividends are inside the parity forward. The discount factor is taken as 1; with the forward moving in proportion to spot this leaves an error of F/S − 1 in gamma: 0.02 % at a 5-point basis, 0.25 % at 60 points.
- **Not touched:** `flow_cr` and delta-type columns (`OI × S / 1e7`), already true ₹ Cr.

## 3. Three findings that cut across the items

1. **The earlier premise was wrong for the pin.** From the open to 15:00 on expiry day the pin is the same strike under the vendor's gamma and the own solve, is unmoved by quote noise, and is unmoved by either gate. On ordinary days the own solve reproduces the Board's pin.
2. **The last stretch before the stop is different, and a gate does not fix it.** There the pin rests on cheap legs whose gamma moves 5–12 % for one tick. Gating changes the pin on 3–50 % of runs; not gating leaves it on those legs; the vendor-gamma pin and the own-solve pin agree on only 52–65 % of runs in three of four cells. **Recommendation: no silent gate. A status mark on every expiry-day figure in the final 30 minutes before the contract's stop (`LATE_EXPIRY`), shown wherever the figure is shown.**
3. **This validation is strongest on rankings, weaker on sizes.** A pin or a share needs gammas right against one another. An exposure size or a repriced sweep needs the size, and for sweeps a statement of what volatility does when spot moves. The items below are recommended at the level their evidence reaches, no further.

## 4. What every "compute" item needs from the engine first

The Board has no own solve today (engine's note of 3 Dec). Each "compute" below therefore means: the engine persists, per run and strike, the own-solved w and gamma for the dte-0 leg (solver: `q1q2/expiry_solver.py`, `solve_run`; verified by V-math; price = mid of a usable quote, last trade only where no quote exists and then marked). The lane hands over the solver, its tests and the quote filter. **Common acceptance test for that build, on ordinary days before any expiry-day figure is shown:** the own-solve pin equals the stored pin on at least 98 % of runs over 10 trading days (V-vendor measured 98–100 %). **Common rollback:** the build is additive (new columns or a new table, new source stamp); switching off is one flag, and no existing row or view body is altered.

## 5. The twelve items

Numbers are the inventory's. "Consumers" are those found by the lane's reading; the engine confirms them at review.

| # | Object | Recommendation | Acceptance criteria (exact) | Evidence and result | Limits | Safeguards | Consumers | Rollback |
|---|---|---|---|---|---|---|---|---|
| **1** | `backfill_hist_greeks.py`: the 105 skipped expiry sessions | **Compute per-strike gamma** from bar closes by the own solve. **No annualised IV** is written for those days | Per day, before its rows are written: call-put gamma gap R1 (median over two-legged strikes near the money) ≤ 0.10; a forward on ≥ 90 % of minutes. A day that misses is not written and is listed | V-math; V-sources (bars against snapshot mid: gap 0.8–1.7 % in bands A to C, pin the same on all paired runs); Q1 gate (a) | Bars are last trades with no quotes: cheap far legs are unreliable; only 2 (NIFTY) and 3 (SENSEX) vendor-era days were compared. Final 30 minutes marked `LATE_EXPIRY` | New source stamp; existing rows untouched; `SKIPPED_EXPIRY` in the resume log no longer counted as done; run out of market hours | `hist_option_greeks_1m`, and through it item 5 and the expiry-memory seed | Delete by source stamp |
| **5** | `fill_gamma_concentration.py`: concentration null on expiry days | **Compute**, after 1 | Runs only on days item 1 wrote | A share is scale-free: a uniform gamma error cancels. V-sources | As 1 | As 1 | `hist_gamma_metrics.gamma_concentration` | Set back to null by date list |
| **10** | `v_dex_repriced_zero`: S* `SKIPPED_EXPIRY` | **Compute from the own w**, with the status `OWN_SOLVE_EXPIRY` | Section 4's test, and: on 10 ordinary days the S* from the own w is within one strike step of the view's S* on ≥ 90 % of runs | V-math (delta to 4.5e-7; call minus put delta exact). The reason cited for the skip was a gamma finding and never applied to delta | The sweep holds each strike's volatility fixed as spot moves, as it does on ordinary days. `LATE_EXPIRY` in the final 30 minutes | Shadow column first; shown only after the acceptance test | Board dealer-delta tile and its Read sentence | Flag off; view body restored from its `sql/` file by md5 (rule 25) |
| **21** | `v_gex_strike_walls`: corridor on a full-day sigma | **Compute on the own sigma to the stop** (forward × w at the forward) on dte 0; SENSEX first (R1-15) | Own sigma available on ≥ 95 % of runs; where it is not, the present wall with the D11 label. On ordinary days the walls are unchanged (the formula is switched on dte 0 only) | M1, M2, E-e; V-inputs (a solve on all runs but one) | E-e is on seen days. Sigma to the stop is a priced move, not a forecast | D11 label stays until applied; fallback as stated | Corridor tile, call-wall and put-wall rows, Read sentence, Home; `gex_cycle_history.call_wall, put_wall` | Flag off; body restored by md5 |
| **22** | `v_gex_strike_rank`: `dist_sigma` | **Follows 21**, same sigma, with its status column (D6) | As 21 | As 21 | As 21 | As 21 | Step 12 templates (engine) | As 21 |
| **15** | `v_gex_pin_maxpain`: sigma flag on expiry day | **Follows 21**: same sigma, flag replaced by the status | As 21 | As 21 | As 21 | As 21 | Pin and max-pain tile | As 21 |
| **6** | `v_gex_repriced_flip`: flip `SKIPPED_EXPIRY` | **Build in shadow; do not show yet** | To show: on 10 ordinary days the flip from the own w is within one strike step of the view's flip on ≥ 90 % of runs; and the operator rules what the sweep holds fixed | V-math. Price response under fixed volatility was off by up to 1.95 times in the morning (final diagnostic); the slide removes part | A flip is a size-and-sweep quantity: the evidence here is on rankings. Net gamma near zero is sensitive to small errors | Shadow only; `SKIPPED_EXPIRY` stays on the Board | Flip tile, regime sentence | Nothing to roll back until shown |
| **7–9** | `v_gex_greeks_l2_*`: the four ∂ tiles on the dte-0 leg | **Keep the two time rates suppressed** (∂Δ/∂t, ∂Γ/∂t). The two volatility sensitivities: **shadow, as 6** | — | The views' own S89 measurement: a per-calendar-day rate with a fraction of a day left has no defined unit | A demonstrated reason, of a different kind from the S62 finding | Suppression text says why | L2 tiles | — |
| **11** | `v_delta_drift_flow_vs_book`: empty on expiry day | **Keep**, follows 7–9 | — | Reads the suppressed time rate | — | — | Drift tile | — |
| **12** | `v_iv_surface`: derived IV withheld on the dte-0 leg | **Keep the withholding.** Offer the priced move to the stop, in points, beside the raw figures once 21 is applied | — | Q2: the vendor's expiry clock is not a fixed clock; an annualised IV on dte 0 needs one | A demonstrated reason | — | IV surface tile | — |

**Count:** compute now, with their tests: **1, 5, 10, 21, 22, 15**. Shadow, not shown: **6**, and the two volatility sensitivities of **7–9**. Keep suppressed, on a shown reason: the two time rates of **7–9**, **11**, **12**.

## 6. Outside the twelve, for the engine and the order-flow lane

- **The Board's own pin on expiry day** (vendor gamma, shown today): sound to 15:00 by V-vendor; in the final 30 minutes it wants the `LATE_EXPIRY` mark.
- **Tape scoring's expiry-day pin** (item 19, the order-flow lane's): the same finding.
- **Rule text** `.claude/rules/sql-views.md:20` (item 20): narrow to what S62 tested (net gex, flat volatility, one NIFTY day) and correct the vendor-greeks sentence. Wording goes with H1.
- Items 3, 4, 23–24, 26 (housekeeping and descriptions) as in the register draft.

## 7. What is not claimed

- No claim that gamma or the pin predicts where the index goes.
- No prospective confirmation. Q1-R (frozen) would add one; it is research and gates nothing here.
- No trading action is to be automated on any figure marked provisional, `OWN_SOLVE_EXPIRY` or `LATE_EXPIRY`.
- The acceptance thresholds in sections 4 and 5 were set by the lane from the measured results on seen days; they are engineering gates, and the engine may tighten them.

## 8. Decisions asked of the operator

1. Approve, item by item, the recommendations in section 5 (or strike any).
2. Approve the `LATE_EXPIRY` mark for the final 30 minutes before the contract's stop (section 3, finding 2).
3. On approval the lane writes hand-off H1 for the engine from this package. The engine reviews; nothing is applied without the operator's further word.
