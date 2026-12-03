<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_H1_handoff_DRAFT_2026-12-03.md -->
# H1: expiry-day computation, hand-off to the engine in four stages (MR-EXP1, DRAFT v2, written Thu 2026-12-03 14:11 IST)

**State: DRAFT v2 for the engine's review.** v1 (12:42) authorised one broad build; v2 replaces it with four independently shippable stages, on the operator's ruling text of 14:09 (section 1). **This hand-off authorises builds and their acceptance tests. It authorises no production change:** each stage's tested result returns to the operator for approval. The lane changes nothing the engine owns.

**Evidence:** `expiry_e3_release_package_2026-12-03.md` (branch `expiry/q1q2`, `fe54b24`). Engineering validation on days already seen (to 2026-11-30); not a prospective confirmation; certifies no market gamma. No calendar-based confirmation is a prerequisite. Q1-R stays on file as independent research and is not a shipping gate.

## 1. The ruling

Rulings of 3 Dec: R1-26 (08:10), the text of 12:40, and the text of 14:09, which governs where they differ. From 14:09:

> Do not make the full own-solve engine the prerequisite for correcting the Board's two most immediate expiry-day problems. Ship LATE_EXPIRY protection first, correct the corridor second, reconstruct history independently, and reserve the full gamma build for calculations where it delivers genuine incremental value.

> Each stage should have its own acceptance result and rollback. No stage waits for a later stage unless there is a genuine technical dependency. Actual production changes still require the agreed Operator approval.

**A reading the engine should carry:** the 99–100 % agreement between the vendor-gamma pin and the own-solve pin before the late period is evidence that the pin is stable. It is not evidence that the gamma values are accurate. Replacing the Board's pin calculation is therefore not a stage.

## 2. The stages

| Stage | What | Depends on | Release |
|---|---|---|---|
| **H1-A** | `LATE_EXPIRY` on the existing Board pin; label the existing expiry-day corridor limitation | nothing | after focused integration and rollback checks |
| **H1-B** | Expiry-day corridor on a price-derived move to the stop | nothing (no gamma solve) | once the historical Board-level comparisons pass |
| **H1-C** | Backfill of the 105 skipped historical sessions, offline, versioned, isolated | the own solve as a library (offline only) | completeness, lineage and correctness shown; no existing record changed |
| **H1-D** | Live own solve; concentration, dealer-delta zero and other dependent quantities, each on its own test. Flip and the two volatility sensitivities: shadow, last | the own solve live | per object |

Kept suppressed throughout, on shown reasons: the two time rates of items 7–9, item 11 (delta drift), item 12 (derived expiry-leg IV).

## 3. H1-A: immediate Board integrity

**3.1 `LATE_EXPIRY`**

- **Definition:** on the expiring contract's last day, every run at or after (the contract's actual stop time − 30 minutes): from 15:00 on a 15:30 stop, from 15:10 on a 15:40 stop. Stop times by exchange and date: 15:30 to 2026-07-31; 15:40 from 2026-08-03 to 2026-12-04; 15:30 on NSE from 2026-12-07. **BSE from 2026-12-07 is not confirmed (operator's decision D10); until it is, the lane proposes 15:30 for SENSEX, so the late period starts no later than it should.**
- **Scope, precisely:** the authoritative pin (the vendor-gamma pin the Board shows today) and the reads whose reliability rests on that pin. Not every expiry-day metric: others get their own treatment in their own stage. The engine lists the dependent reads at review; those the lane found are the pin tile, the pin-and-max-pain tile's pin, and any Read or Home sentence that names the pin. Tape scoring's expiry-day pin belongs to the order-flow lane, which is to be told.
- **Treatment:** the calculated value is kept for diagnostics with the status; it is not presented as authoritative. No late-period reliability rule exists, so nothing permits display today. Late-period figures do not drive entry or harvesting decisions.
- **No price gate** is applied silently: before the late period neither a ₹1 floor nor a 5 %-per-tick gate moved the pin on any run; inside it either can.
- **Why 30 minutes** (seen days): on a 15:30 stop the final 30 minutes show the vendor and own-solve pins agreeing on 65 % and 90 % of runs, and the sensitivity gate changing the pin on 3 of 39 and 13 of 44. On a 15:40 stop the stretch 40 to 16 minutes before the stop still agrees on 87 % and 96 % with no gate effect; the final 15 minutes fall to 52 % and 59 %. The weakness lies inside the last 30 minutes; the data do not fix where. 30 is the conservative edge.
- **Acceptance:** on stored expiry days under each stop-time regime, the status is set on exactly the runs the definition names (first late run, last non-late run, a non-expiry day, an expiry day of the other index); the pin is absent from every dependent read while set and present otherwise. **Rollback:** one flag.

**3.2 Corridor label, until H1-B ships** (ruled D11, 1 Dec): on dte 0, both indices, wherever the walls appear: wording to the effect of "window sized for a full day; walls may sit wider than the priced move". Places found by the lane (Board `d7642c2`): the corridor tile and the call-wall and put-wall rows (`src/components/board/LadderPanel.tsx`, from `v_gex_strike_walls`), the Read sentence (`src/lib/read.ts:18`), Home (`src/pages/Home.tsx:121`). Evidence: a wall differs on 7.6 % of NIFTY runs and 31.8 % of SENSEX runs (M2).

## 4. H1-B: the corridor on a price-derived move to the stop

- **The quantity:** the at-the-money straddle, scaled: `move_to_stop_points = (call + put at the strike nearest the forward) / 0.798`. It is a price-derived measure of remaining movement, an approximation; it is not an observed or forecast standard deviation and not an annualised IV. On dte 0 it replaces the one-day sigma in the corridor's window; on every other day the corridor is unchanged.
- **What is measured about it:** on the seen days this figure read 1.000 to 1.023 times the own solve's forward × w at the forward, in bands A to C (2 Dec result record, section 2; there on last trades). The one-day sigma it replaces read 1.74 to 2.42 times the priced move (M1).
- **Prices:** the mid of a usable quote on both legs (bid > 0, ask ≥ bid, spread ≤ 5 % of the mid or ≤ 4 ticks).
- **Acceptance, on stored expiry days (a small engineering exercise):**
  1. **The window is calculated as intended:** the figure equals the formula on the stored quotes, and sits within (L) 5 % of the reference forward × w at the forward from `expiry_solver.solve_run` on bands A to C.
  2. **Walls agree with an independent reference:** the call wall and put wall chosen under this window equal those chosen under the reference window on (L) ≥ 95 % of runs.
  3. **Poor inputs withhold, they do not invent:** where either leg at that strike has no usable quote, or the two legs' stamps differ, or the strike nearest the forward is more than one strike step from it, no window is produced; the present wall is shown with the 3.2 label and a status.
  4. **The contract's actual stop time** decides dte 0 and the late period.
  5. Ordinary days: walls unchanged, byte for byte.
- **Lineage:** `gex_cycle_history.call_wall, put_wall` and `v_gex_strike_rank.dist_sigma` (item 22) carry the status on dte 0; `dist_sigma` states that it is a price-based move to the stop. SENSEX first (R1-15). Max-pain sigma (item 15b) takes the same figure only on its own acceptance evidence.
- **Rollback:** one flag; the view body restored from its `sql/` file, identity by md5 (rule 25).

Thresholds marked (L) here and below are the lane's proposals from measured results; the engine sets final values with the operator before running and writes beside each what would make it fail.

## 5. H1-C: the 105 skipped historical sessions

- **What:** per-strike gamma by the own solve (section 7) from bar closes, for the sessions `backfill_hist_greeks.py` skipped. Offline, out of market hours, under `ulimit -v`.
- **Isolation:** a new source stamp or version; existing rows untouched; nothing overwritten. The resume log must not count `SKIPPED_EXPIRY` as done.
- **Per day, before its rows are written:** call-put gamma gap (median over two-legged strikes near the money) ≤ 0.10 (L); a forward on ≥ 90 % of minutes (L). A day that misses is listed, not written.
- **No annualised IV** is written for those days. Rows in the final 30 minutes carry `LATE_EXPIRY`.
- **Verification:** completeness (days written, days listed, with reasons), lineage (source stamp, solver hash), correctness (the lane's `verify_math.py` lines; on the days that also have snapshots, bar-based gamma against snapshot-mid gamma, measured so far at a median gap of 0.8–1.7 % in bands A to C on 2 and 3 days).
- **Concentration (item 5)** runs only on days this stage wrote, and is accepted on its own values: bar-based against snapshot-mid concentration where both exist, and the top five strikes by exposure (L: the same set on ≥ 90 % of runs).
- **Limit:** bars are last trades with no quotes; cheap far legs are unreliable.
- **Rollback:** delete by source stamp; concentration back to null by date list.

## 6. H1-D: the live own solve and what depends on it

Staged separately; nothing in A, B or C waits for it.

| # | Object | Ruling | Expiry-day replay | Ordinary-day regression | Conditions |
|---|---|---|---|---|---|
| — | The live solve itself | Build, additive | Equality with `expiry_solver.solve_run` on the stored runs | Own-solve pin = stored pin (measured 98–100 %; L: ≥ 98 % of runs) | New table or columns; one flag |
| 5 | Concentration, live | Conditional | Values and strike-level distribution, as section 5 | Own-solve against stored (L: median relative gap ≤ 10 %) | — |
| 10 | Dealer-delta zero S* | Conditional | A single crossing on (L) ≥ 90 % of runs; S* moves at most one strike step when every price is redrawn inside its bid-ask (L: ≥ 90 % of draws) | Within one strike step of the view's S* (L: ≥ 90 % of runs) | Positioning-proxy labelling kept; status `OWN_SOLVE_EXPIRY` |
| 6 | Repriced flip | Shadow, last | Stored, not shown | — | A ruling on what the sweep holds fixed before any display |
| 7–9 | Two volatility sensitivities | Shadow, last | Stored, not shown | — | — |

## 7. The own solve, as a specification (stages C and D)

1. **Price of a leg:** the mid of a usable quote (as section 4). Where a source has no quotes (vendor bars), the last trade, and the row says so.
2. **Forward:** from put-call parity on the strikes nearest spot (`solve_run`). No forward, no solve.
3. **Total volatility w = sigma × sqrt(T)** per leg, solved from the price on the forward; a leg at or under intrinsic plus one tick gets none. No clock enters.
4. **Gamma:** Black-Scholes spot gamma, pdf(d1) / (S × w), per index point: the stored vendor gamma's unit, so `gamma × OI × S² / 1e7` is the engine's stored exposure unit (ADR-032).
5. **Delta:** forward delta; call minus put is exactly 1. A spot delta differs by F/S.
6. **Discount** taken as 1: an error of F/S − 1 in gamma (0.02 % at a 5-point basis, 0.25 % at 60).
7. **Strike gamma and pin:** rule v1.2 unchanged (`merdian_compute/gamma_v2.strike_gamma_v2`).
8. **No price gate** on gammas.

## 8. What the lane hands over

| Thing | Where (branch `expiry/q1q2`, under `docs/research/expiry/`) | sha256 (first 12) |
|---|---|---|
| The own solve | `q1q2/expiry_solver.py` | `620c4756d5d2` |
| Arithmetic check against a second routine (run 3 passes; runs 1 and 2 kept) | `q1q2/verify_math.py` and three outputs | `d8dc42391279` |
| Quote filter (`quote_arm`); the frozen Q1-R run script (research only) | `q1q2/run_qr.py` | `185469044a49` |
| The engineering validation, its test, its outputs | `q1q2/eng_val.py`, `q1q2/test_eng_val.py`, `q1q2/engval_2026-12-03/` (`937aa12`) | `ef11dc284a2a`, `9e5292506b82` |
| Synthetic-day generator | `q1q2/synth.py` | `81b960752774` |
| Stored observations, on the box, outside every tree | `~/expiry_data/q1q2` (snapshots March–June and August–November; vendor bars, 5 day-pulls; `manifest.tsv`), `~/expiry_data/q1f` (Fyers bars June–August) | manifests |

## 9. What each stage returns

Its own acceptance result and a demonstrated rollback, covering as they apply: numerical correctness; object-level correctness; Board integration (calculation version, as-of timestamp and expiry status on every view and downstream read; grants in the DDL of any new relation, rule 26); operational reversibility (one flag; V1 and V2 records and existing view bodies untouched).

## 10. Limits to carry forward

- Pin stability is not gamma accuracy, and does not validate sizes.
- The straddle figure is an approximation of the priced move.
- Cross-source evidence is supportive, not conclusive: vendor bars on 2 (NIFTY) and 3 (SENSEX) days, Fyers bars on 4.
- The lane's thresholds were set after the results were seen.
- No figure with a provisional status drives an automated trading action. The corridor is market intelligence, not a trade-entry signal.

## 11. Also for the engine (the lane's intake list)

- Rule text `.claude/rules/sql-views.md:20`: narrow to what S62 tested (net gex, flat volatility, one NIFTY day); correct the vendor-greeks sentence.
- Expiry-day session facts (stop time by exchange and date range) as reference data; the fourth tree `~/meridian-exp` in STREAMS X9; the chain writer storing rows on an exchange holiday (2026-10-02).
- Housekeeping items 3, 4, 23–24, 26 of the inventory.

## 12. Open with the operator

- **D10:** BSE stop time from 2026-12-07.
- The 12:40 and 14:09 texts arrived as pastes without a word; the lane has acted on them as the operator's direction and will number them R1-27 and R1-28 on his "adopt".
