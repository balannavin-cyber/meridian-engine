<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_H1_handoff_DRAFT_2026-12-03.md -->
# H1: expiry-day computation, hand-off to the engine (MR-EXP1, DRAFT, written Thu 2026-12-03 12:42 IST)

**State: DRAFT for the engine's review. This hand-off authorises a build and its acceptance tests. It authorises no production change:** the tested item-level results return to the operator for final approval. The lane changes nothing the engine owns.

**Authority.** Operator's ruling R1-26 (3 Dec 08:10) and the ruling text of 12:40 (section 1, verbatim). Evidence: `expiry_e3_release_package_2026-12-03.md` (branch `expiry/q1q2`, `fe54b24`). The evidence is engineering validation on days already seen (to 2026-11-30); it is not a prospective confirmation and certifies no market gamma. No calendar-based confirmation is a prerequisite.

## 1. The ruling, as given

> Proceed with the additive, version-isolated own-solve implementation and historical acceptance tests for the E3 objects.
>
> Approve the proposed compute pathways for items 1, 5, 10, 21, 22 and 15, subject to object-specific evidence. Treat pin and max-pain sigma separately.
>
> Keep item 6 and the two volatility sensitivities in shadow. Retain suppression of the two time rates, delta drift and expiry-leg annualised IV.
>
> Approve LATE_EXPIRY, defined as the final 30 minutes before the actual contract stop. In that period, retain calculated outputs for diagnostics but suppress authoritative pin presentation unless a separately established reliability gate permits it. Apply the same qualification to the existing vendor-derived pin.
>
> Do not silently apply a price gate that changes the selected pin. Preserve V1/V2 history, calculation lineage and one-flag rollback.
>
> Complete all applicable Board-level acceptance tests using existing historical data. No further calendar-based confirmation is a prerequisite for this engineering release.
>
> Return the tested item-level results for final production approval. No production change is authorised by this hand-off.

These are authorisations to implement and to run the acceptance tests, not approvals to publish.

## 2. What the lane hands over

| Thing | Where (branch `expiry/q1q2`, under `docs/research/expiry/`) | sha256 (first 12) |
|---|---|---|
| The own solve: `solve_run`, `solve_w`, `leg_gamma`, `leg_delta`, `pin`, `stop_minute` | `q1q2/expiry_solver.py` | `620c4756d5d2` |
| Arithmetic check against a second routine (six lines, run 3 passes; runs 1 and 2 kept) | `q1q2/verify_math.py` and three outputs | `d8dc42391279` |
| Quote filter (`quote_arm`) and the frozen Q1-R run script (research; gates nothing) | `q1q2/run_qr.py` | `185469044a49` |
| The engineering validation and its test | `q1q2/eng_val.py`, `q1q2/test_eng_val.py` | `ef11dc284a2a`, `9e5292506b82` |
| Its outputs on the stored days | `q1q2/engval_2026-12-03/` (commit `937aa12`) | — |
| Synthetic-day generator used by every test | `q1q2/synth.py` | `81b960752774` |
| The stored observations, on the box, outside every tree | `~/expiry_data/q1q2` (snapshots March–June and August–November, vendor bars for 5 day-pulls, `manifest.tsv`) and `~/expiry_data/q1f` (Fyers bars June–August) | manifest in each folder |

## 3. The own solve, as a specification

1. **Price of a leg:** the mid of a usable quote: bid > 0, ask ≥ bid, and spread ≤ 5 % of the mid or ≤ 4 ticks. Where a source has no quotes (vendor bars), the last trade, and the row says so.
2. **Forward:** from put-call parity on the strikes nearest spot (`solve_run`). No forward, no solve: the run is marked and nothing is shown for it.
3. **Total volatility w = sigma × sqrt(T)** per leg, solved from the price on the forward. A leg at or under intrinsic plus one tick gets none. **No clock enters.**
4. **Gamma:** Black-Scholes spot gamma, pdf(d1) / (S × w), per index point: the stored vendor gamma's unit, so `gamma × OI × S² / 1e7` is the engine's stored exposure unit (ADR-032; the `_1pct` views scale it).
5. **Delta:** forward delta; call minus put is exactly 1. A spot delta differs by F/S.
6. **Discount** taken as 1: an error of F/S − 1 in gamma (0.02 % at a 5-point basis, 0.25 % at 60).
7. **Strike gamma and pin:** rule v1.2 unchanged (`merdian_compute/gamma_v2.strike_gamma_v2`; mean of both legs, else the single leg; gross pin inside 5 % of spot).
8. **Sigma to the stop, in points:** forward × w at the forward. A priced move, not a forecast, and not an annualised IV.
9. **No price gate** is applied to gammas. (Measured: before the late period neither a ₹1 floor nor a 5 %-per-tick gate moves the pin; inside it either can.)

## 4. LATE_EXPIRY

- **Definition:** on the expiring contract's last day, every run at or after (stop time − 30 minutes). The stop time is the contract's actual one, by exchange and date: 15:30 to 2026-07-31; 15:40 from 2026-08-03 to 2026-12-04; 15:30 on NSE from 2026-12-07. **BSE from 2026-12-07 is not confirmed (operator's decision D10); until it is, the lane proposes that SENSEX take the earlier candidate, 15:30, so the late period starts no later than it should.** The lane's request stands that these session facts become engine reference data.
- **Treatment:** the calculated figures are kept for diagnostics with the status; the pin is not presented as authoritative on the Board. No late-period reliability rule exists, so none permits display today.
- **Scope:** the own-solve pin **and the vendor-gamma pin the Board shows now**, and tape scoring's expiry-day pin (order-flow lane, to be told).
- **Use:** late-period figures do not drive entry or harvesting decisions.
- **Why 30 minutes** (measured, seen days): on a 15:30 stop the final 30 minutes show the vendor and own-solve pins agreeing on 65 % and 90 % of runs and the sensitivity gate changing the pin on 3 of 39 and 13 of 44. On a 15:40 stop, the stretch 40 to 16 minutes before the stop still agrees on 87 % and 96 % with no gate effect, and the final 15 minutes fall to 52 % and 59 %. The data place the weakness inside the last 30 minutes and do not fix where within it; 30 is the conservative edge.

## 5. Items, rulings and the acceptance tests

All tests run on the stored March–November observations. The ordinary-day comparison is a regression test; it does not replace the expiry-day replay of each object. **Thresholds marked (L) are the lane's proposals from the measured results; the engine sets the final values with the operator before running, and writes beside each what would make it fail.**

| # | Object | Ruling | Expiry-day replay (object-specific) | Ordinary-day regression | Other conditions |
|---|---|---|---|---|---|
| 1 | History gamma, the 105 skipped sessions | Build and controlled backfill; versioned, isolated outputs; nothing overwritten | Per day before writing: call-put gamma gap ≤ 0.10 (L); a forward on ≥ 90 % of minutes (L). A day that misses is listed, not written. No annualised IV for those days | On 10 non-expiry days: own-solve gamma against the stored gamma per strike near the money, median gap reported | New source stamp; resume log must not count `SKIPPED_EXPIRY` as done; out of market hours |
| 5 | Concentration | Conditional | The concentration values themselves and the strike-level exposure distribution: on days with both bars and snapshots, bar-based against snapshot-mid concentration, and the top five strikes by exposure (L: same set on ≥ 90 % of runs) | Own-solve concentration against the stored value on ordinary days (L: median relative gap ≤ 10 %) | Runs only on days item 1 wrote |
| 10 | Dealer-delta zero S* | Conditional | A single crossing exists on (L) ≥ 90 % of runs; S* moves at most one strike step when every price is redrawn inside its bid-ask (L: ≥ 90 % of draws) | S* from the own w within one strike step of the view's S* (L: ≥ 90 % of runs) | Positioning-proxy labelling kept: dealer inventory is not observed. Status `OWN_SOLVE_EXPIRY` |
| 21 | Corridor walls | Correction pathway | Wall strikes under the own sigma to the stop, validated independently: against the M2 to-the-stop walls on the M2 days, and under the bid-ask redraw (L: unchanged on ≥ 90 % of draws). Sigma available on ≥ 95 % of runs (L); otherwise the present wall with the D11 label | Walls unchanged on ordinary days (the formula switches on dte 0 only) | SENSEX first (R1-15). `gex_cycle_history.call_wall, put_wall` carry the status |
| 22 | Distance in sigma | Correction pathway | Same sigma as 21; the column states it is a price-based move to the stop | Unchanged on ordinary days | Status column (D6) |
| 15a | Pin (replacement pathway, before the late period) | Approved pathway | Own-solve pin against vendor pin on expiry days, bands before the late period (measured 99–100 %; L: ≥ 95 %) | Own-solve pin = stored pin (measured 98–100 %; L: ≥ 98 % of runs) | Section 4 applies |
| 15b | Max-pain sigma | Separate evidence needed | Its own test, to be specified by the engine; the lane's proposal is item 21's test applied to this view's output | — | Not shown on the strength of 15a |
| 6 | Repriced flip | Shadow only | Stored, not shown | — | A ruling on what the sweep holds fixed is needed before any display |
| 7–9 | Two volatility sensitivities | Shadow only | Stored, not shown | — | — |
| 7–9 | Two time rates | Stay suppressed | — | — | Unresolved time convention |
| 11 | Delta drift | Stays suppressed | — | — | — |
| 12 | Derived expiry-leg IV | Stays suppressed | — | — | Own total volatility does not establish an annualised IV |

## 6. The four checks the engine returns

1. **Numerical correctness:** the engine's implementation reproduces the own solve of section 3 (the lane's `verify_math.py` lines, and equality with `expiry_solver.solve_run` on the stored runs).
2. **Object-level correctness:** each item's row in section 5.
3. **Board integration:** every view and downstream read carries the calculation version, the as-of timestamp and the expiry status (`OWN_SOLVE_EXPIRY`, `LATE_EXPIRY`); a new relation states its grants in its own DDL (rule 26).
4. **Operational reversibility:** one flag disables the new calculation; V1 and V2 records and existing view bodies are untouched; rollback demonstrated, view identity by md5 (rule 25).

## 7. Limits the engine should carry forward

- Cross-source evidence is supportive, not conclusive: vendor bars on 2 (NIFTY) and 3 (SENSEX) days, Fyers bars on 4.
- Pin stability does not validate sizes. Items 5, 10, 21, 22 and 15b each need their own row to pass.
- Vendor-era history has bars only: last trades, no quotes.
- No figure with a provisional status drives an automated trading action.

## 8. Also for the engine (from the lane's intake list)

- Rule text `.claude/rules/sql-views.md:20`: narrow to what S62 tested (net gex, flat volatility, one NIFTY day); correct the vendor-greeks sentence.
- D11's corridor label and D6's status column stand until item 21 is applied.
- Expiry-day session facts as reference data; the fourth tree `~/meridian-exp` in STREAMS X9; the chain writer storing rows on an exchange holiday (2026-10-02).
- Housekeeping items 3, 4, 23–24, 26 of the inventory.

## 9. Open with the operator

- **D10:** BSE stop time from 2026-12-07.
- The word that makes the 12:40 text ruling R1-27 (it arrived as a paste without one).
