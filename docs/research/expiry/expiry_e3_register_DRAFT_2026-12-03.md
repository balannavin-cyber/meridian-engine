<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_e3_register_DRAFT_2026-12-03.md -->
# E3 register, draft v0: keep or compute on expiry day, object by object (MR-EXP1, Thu 2026-12-03)

**State: DRAFT v0, started on the operator's word of 06:58 IST (R1-25). No ruling is asked yet.** It fixes, before Q1-R's result exists, what evidence each figure needs. The "direction" column is the lane's present view, for ruling after the February look. Nothing here changes a view, a table, a rule file or the Board.

**Objects:** the 26 of `expiry_inventory_record_2026-12-01.md` (sections 1 and 2), by their numbers there. File and line references are in that record and are not repeated.

## 1. The two questions asked of every object (R1-23, R1-24)

- **Expiry-specific:** is there a shown reason to treat expiry day differently from other days?
- **Absolute:** is the figure reliable enough for its use? The standard depends on what the figure needs:

| Need | Meaning | Evidence that can meet it |
|---|---|---|
| **None** | OI only, a label, or a decision gate | none needed |
| **Relative** | gammas right against one another across strikes (an argmax or a share) | leg agreement and the common-strike pin (Q1, the diagnostic, Q1-R P1-R) |
| **Absolute** | the size of gamma or exposure | P1-R, and the price-response check to within about 25 % (Q1-R P3-R); nothing finer exists |
| **Clock** | a time to expiry, a per-day rate, or an annualised volatility | not supplied by the own solve. The vendor's clock is not established (Q2: "not a fixed clock"; descriptively about 5 h 30 after the stop). Variance is not spent evenly late in the day (final diagnostic: about +7 % per 15 minutes against an even clock, 14:00–15:00) |
| **Sticky-volatility assumption** | repricing at a shifted spot with each strike's volatility unchanged | the final diagnostic: fixed volatility under-describes the response by up to 1.95 times in the morning; the smile slide removes part |

## 2. Evidence in hand (all on days to 2026-11-30; records named)

| Tag | Evidence | Record |
|---|---|---|
| E-a | Call and put gamma at one strike agree to 0.2–0.9 % near the money: snapshots, vendor bars, Fyers bars; expiry and control days | result record, 2 Dec |
| E-b | The SENSEX "not computable" was a strike missing from one arm, not a gamma disagreement; on common strikes the pins agree on every run in bands A to C | diagnostic record, 3 Dec |
| E-c | Price response, 15 minutes, expiry days from 12:00: within about 25 % of the solved gamma. Morning and control days: not, under fixed volatility; largely explained by a moving volatility surface. Not a certificate of the gamma | both diagnostic records |
| E-d | One-day sigma on expiry day is 1.74–2.42 times the priced move (M1). A corridor wall differs under a to-the-stop sigma on 7.6 % of NIFTY runs and 31.8 % of SENSEX runs (M2) | M1 and M2 records |
| E-e | The own sigma to the stop (F × w at the forward) against the nearest-strike straddle: 1.000–1.023 in bands A to C; call and put w agree within 0.05 at the bracketing strikes on every day. Descriptive in Q1 (its rule needed the external check to pass) | result record, section 2 |
| E-f | S62's test was of **net** gex on one NIFTY day against a second reconstruction on another clock; it tested no per-strike quantity, no gross, no delta, no SENSEX | inventory F2, F3, F8 |
| E-g | Vendor bars carry no quotes; snapshot last trades are the weak field (1,478,077 dropped by the bid–ask screen across both snapshot tables) | result and diagnostic records |
| **Owed** | **Q1-R** (frozen 3 Dec): both conclusions per index and band, on days from 2026-12-01, one look in early February 2027 | `expiry_q1r_prereg_FROZEN_2026-12-03.md` |

## 3. The register

| # | Object and what it does on expiry day | Needs | Evidence in hand | Still needed before a ruling | Interim | Direction (lane's view) |
|---|---|---|---|---|---|---|
| 1 | `backfill_hist_greeks.py`: drops the whole day; no per-strike IV or gamma for 105 sessions (2025-04 to 2026-03) | gamma: relative and absolute; IV: clock | E-a (bars: 2 expiry days in the vendor era, both clean; Fyers bars clean), E-f | Q1-R is on snapshots and mids; **the vendor era has bars only**. So: a rule inside the history solve itself (E4): each day reports its own leg agreement and is written only if it passes; and a ruling that gamma is written without an annualised IV, or with one on a stated clock | skip stays | **Compute gamma** per strike from bar closes by the own solve, new source stamp, old rows untouched. **Do not write an annualised IV** for expiry day unless a clock is ruled |
| 2, 3, 4 | The same script: whole-day T on other days; an unused expiry floor constant; the resume log treats skipped days as done | clock (2); none (3, 4) | inventory | none for 3 and 4. Item 2 is not an expiry-day matter (T is the same for every minute of every day): handed to the engine as a finding | — | 3: remove at the engine's convenience. 4: a re-run must not treat `SKIPPED_EXPIRY` as done once 1 is ruled. 2: engine |
| 5 | `fill_gamma_concentration.py`: concentration null on expiry days | relative (a share of per-strike net; scale-free) | E-a, E-b | follows 1 | null stays | **Compute** once 1 writes rows. The lightest case: a uniform gamma error cancels in a share |
| 6 | `v_gex_repriced_flip`: flip `SKIPPED_EXPIRY` | absolute, **and** the sticky-volatility assumption, **and** today a clock (vendor IV with an own T) | E-c, E-f; the mixing of two clocks (inventory F6) | Q1-R conclusion 2. A ruling on what the sweep holds fixed when spot moves. Repricing from the own w removes the clock | skip stays | **Compute from the own w**, labelled with its assumption, **only** in bands where Q1-R reads "price response within 25 %". Otherwise keep |
| 7, 8, 9 | `v_gex_greeks_l2_leg`, `_strike`, `_net`: the ∂ tiles NULL on the dte-0 leg | the two per-day rates (∂Δ/∂t, ∂Γ/∂t): **clock**; the two volatility sensitivities: absolute | the views' own S89 measurement (a per-calendar-day rate with a fraction of a day left "extrapolates over a horizon that does not exist"); the uneven late-day clock | Not a validation gap for the rates: **the unit is undefined on dte 0**. A redefinition (a rate per hour to the stop, say) is a design question for the engine, outside this lane's tests | skip stays | **Keep the two time rates suppressed** on dte 0: a shown reason, of a different kind from S62. The two volatility sensitivities: compute from the own w, on the same condition as 6 |
| 10 | `v_dex_repriced_zero`: S* `SKIPPED_EXPIRY`, citing a **gamma** reason for a **delta** quantity | delta from the own w (clock-free, bounded); the sticky-volatility assumption for the sweep | E-a (call delta minus put delta is fixed by the same w), E-f | Q1-R conclusion 1. No finding exists against delta on expiry day | skip stays | **Compute from the own w.** The strongest case in the register: the cited reason never applied |
| 11 | `v_delta_drift_flow_vs_book`: empty on expiry day (front leg only) | as 7 (reads it) | as 7 | follows 7, 8, 9 | empty stays | follows 7, 8, 9; a later-expiry fallback is the engine's design choice |
| 12 | `v_iv_surface`: derived IV fields withheld on the dte-0 leg; raw vendor IV shown | clock (an annualised IV) | Q2 (no fixed vendor clock shown; descriptively about 21:00 IST); the view's own narrower measurement | A ruling on what expiry-day "IV" means on the Board. The own solve offers a clock-free quantity instead: the priced move to the stop, in points | as today | **Keep the withholding**; offer the priced move to the stop (E-e) beside the raw figures, if item 21 is ruled that way |
| 13 | `v_iv_term_structure`: computes with a flag; the forward volatility on leg 2 degenerates when the front is dte 0 | clock | none measured | none from this lane: no skip to rule on | as today (flag) | **Keep as it is.** Note for the engine: the degenerate forward-volatility line |
| 14 | `v_gex_max_pain`: OI only; computes | none | — | none | — | no change |
| 15 | `v_gex_pin_maxpain`: computes, with a flag that sigma is overstated on expiry day | clock (sigma) | E-d, E-e | follows 21 | as today (flag) | follows 21 |
| 16, 17, 18 | Trade gate on dte ≤ 0; the expiry squeeze score; the DTE bucket label | none (a gate, a score built for dte 0, a label) | — | none: not quantities this lane tests. The gate is a trading rule, outside the mandate | — | no change proposed |
| 19 | Tape scoring's expiry-day pin (order-flow lane's code): computes on vendor gamma | relative | E-b bears on it (one-leg strikes) | none from this lane; the order-flow lane's object | — | **Inform, not rule:** the finding on last trades and one-leg strikes goes to that lane |
| 20 | `.claude/rules/sql-views.md:20`: "0-DTE flat-vol net gex is unreconstructible" | — | E-f; its closing sentence on vendor greeks is wrong (inventory F3) | Q1-R conclusion 1 | the rule stands; the engine cites it for no new skip (STREAMS X14) | **Narrow the rule to what S62 tested** (net gex, flat volatility, one day), state that per-strike gamma, gross exposure and delta were never tested by it, and correct the vendor-greeks sentence. Wording for H1 |
| 21 | `v_gex_strike_walls`: the corridor on a full-day sigma on expiry day | clock (sigma to the stop) | E-d, E-e; ruled D11: a label now | **A gap the lane must name: the frozen Q1-R does not test the own sigma to the stop** (section 4). Evidence is E-e, on seen days only | label (D11), through the engine | **Recompute on the own sigma to the stop**, SENSEX first (R1-15), if the operator accepts E-e or orders the small check of section 4 |
| 22 | `v_gex_strike_rank`: `dist_sigma` on the same full-day sigma | clock | E-d; ruled D6: copy as it is with a status column | as 21 | status column (D6) | follows 21 |
| 23, 24 | `hist_gamma_metrics`: net gex exists on expiry days by an own solve; its DDL describes expiry rows as copied from live | — | inventory F2, F3, F4 | the open catalog reads of the inventory (section 4 there), the operator's | — | **Correct the description** (the rows are an own solve); no recomputation proposed by this lane |
| 25 | `v_gex_net_gamma_river`: computes from live rows | none special | — | none | — | no change |
| 26 | `diag_1125.py`: the S62 diagnostic, which now prints nothing | — | E-f | none | — | keep as the historical record; note in H1 that it no longer runs |

**Count.** 26 objects: 9 need no ruling on expiry day (13, 14, 16, 17, 18, 19, 25, 26, and 2 as an expiry matter); 4 are corrections of text or housekeeping (3, 4, 20, 23–24 as one); the keep-or-compute rulings are on **1, 5, 6, 7–9, 10, 11, 12, 15, 21, 22**.

## 4. A gap in the frozen Q1-R, named

Q1 tested the own sigma to the stop (F × w at the forward). Q1-R's first draft carried that leg; **versions 2 and 3, and so the frozen text, do not**, and the lane did not say so when it dropped. Q1-R therefore says nothing about items 15, 21 and 22. What exists is E-e, on seen days.

Two routes, the operator's choice:
- **Accept E-e** as the evidence for the corridor's sigma, stated as descriptive on seen days.
- **A small separate pre-registration** for that one quantity, on the same fresh days and the same extraction, with Q1's own rule unchanged (call and put w within 0.05 at the two strikes bracketing the forward on ≥ 80 % of days; the straddle comparison reported). It is a new frozen text, not an amendment of Q1-R, and it needs no exploratory work.

## 5. What happens to this register

- v0 is for reading. Comments change it freely until Q1-R's look.
- After the February look: each row gets its Q1-R outcomes per band, and the rows listed in the count go to the operator for rulings, band by band where the evidence differs.
- The ruled register is hand-off H1 to the engine. Nothing is applied before the operator's explicit approval (R1-24, item 7).
