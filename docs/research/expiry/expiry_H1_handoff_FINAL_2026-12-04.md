<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_H1_handoff_FINAL_2026-12-04.md -->
# H1: expiry-day computation, hand-off to the engine in four stages (MR-EXP1, FINAL v3, Fri 2026-12-04 06:46 IST)

**State: FINAL.** v3 = draft v2 (3 Dec 14:11) with every change of the engine's review (`claude/engine_to_expiry_LATEST.md`, 3 Dec) and the operator's ruling R1-29 (4 Dec 06:44, "yes to all 5"). It replaces `expiry_H1_handoff_DRAFT_2026-12-03.md`. **It authorises builds and their acceptance tests. It authorises no production change:** each stage's tested result goes to the operator for approval. The lane changes nothing the engine owns. Where this text and the engine's review differ on an object the engine owns, the engine's review governs.

**Evidence:** `expiry_e3_release_package_2026-12-03.md`. Engineering validation on days already seen (to 2026-11-30); not a prospective confirmation; certifies no market gamma. No calendar-based confirmation is a prerequisite. Q1-R stays frozen as independent research and gates nothing.

## 1. Rulings this rests on

| # | When | What |
|---|---|---|
| R1-26 | 3 Dec 08:10 | February is not a release dependency; validate on data held; one item-level package |
| R1-27 | 3 Dec 12:40, adopted 14:17 | Item-level pathways; `LATE_EXPIRY` suppresses the authoritative pin; no silent price gate |
| R1-28 | 3 Dec 14:09, adopted 14:17 | Four independently shippable stages; the full own solve is not a prerequisite for the first two |
| R1-29 | 4 Dec 06:44 | (1) two statuses, `LATE_EXPIRY` and `POST_STOP`, on all four pin reads; (2) the engine drafts `expiry_contract_stop` for the operator's review; (3) exact-formula gate for the corridor, the lane's percentages reported only; (4) BSE stop from 2026-12-07 = 15:30 on SEBI's circular; (5) the lane's branch merges to `main` once, at the lane's close |

**To carry when reading the evidence:** the 99–100 % agreement between the vendor-gamma pin and the own-solve pin before the late period is measured on the **gross pin only** (rule v1.2, the Pin tile), and it shows that pin is stable. It does not show gamma values are accurate, and it says nothing about the Pin band, the Net peak or the max-pain tile's pin, which rest on net exposure and were not tested in either direction. Replacing the pin calculation is not a stage.

## 2. The stages

| Stage | What | Depends on | Engine's order |
|---|---|---|---|
| **H1-A** | `LATE_EXPIRY` and `POST_STOP` on the four pin reads; the D11 label on the expiry-day corridor | the stop-time table | first, ahead of step 12 |
| **H1-B** | Expiry-day corridor on a price-derived move to the stop | H1-A's status function; the read of the live view | second |
| **H1-C** | The 105 skipped historical sessions, offline, isolated | reader trace and key read | any out-of-hours slot |
| **H1-D** | Live own solve; concentration and dealer-delta zero each on its own test; flip and the two volatility sensitivities in shadow, last | checks 3 and 4, the box measurement, the operator's word | last; not scheduled |

Stay suppressed, on shown reasons: the two time rates of items 7–9, item 11 (delta drift), item 12 (derived expiry-leg IV).

## 3. Stop-time facts (reference data, first)

A new table, proposed by the engine as `expiry_contract_stop` (exchange, valid_from, valid_to, stop_time_ist, source, verified), seeded from a cited JSON file; not in `trading_calendar`, whose `close` is a different fact. DDL authored by the engine, applied by the operator.

| Exchange | From | To | Expiring index contract stops | Source |
|---|---|---|---|---|
| NSE, BSE | — | 2026-07-31 | 15:30 | pre-CAS regime |
| NSE, BSE | 2026-08-03 | 2026-12-04 | 15:40 | ADR-022 |
| NSE | 2026-12-07 | — | 15:30 | SEBI circular of 15 Oct 2026; NSE circular (read by the lane 1 Dec) |
| BSE | 2026-12-07 | — | 15:30 | SEBI circular of 15 Oct 2026, which applies to all exchanges (R1-29 item 4). **BSE's own notice not read:** the row says so until the operator has seen it |

**Two more facts from the same circular, for the engine (reported in the press; the lane has not read the circular's text):** from 2026-12-07 (a) non-expiring index contracts and all stock derivatives trade to **15:45**, while the box's last cycle is 15:40; (b) an expiring index contract settles on the constituents' volume-weighted prices over **15:00–15:30**, and the closing auction runs 15:30–15:40. Whether the cycle schedule changes is the engine's to rule on with the operator.

## 4. H1-A: immediate Board integrity

**4.1 The two statuses.** One SQL function, `expiry_run_status(symbol, expiry_date, ts)`, the only implementation (rulings S92-G, S92-J), reading section 3's table:
- `LATE_EXPIRY`: stop − 30 minutes ≤ run < stop (from 15:00 on a 15:30 stop; from 15:10 on a 15:40 stop).
- `POST_STOP`: run ≥ stop. A run on an expired contract. First affected day: the NIFTY expiry of Tue 2026-12-08 (the 15:35 and 15:40 cycles).
- `NULL` otherwise.

**4.2 Where it is set: all four pin reads** (engine's list, review section 2.1): the Pin tile (`v_gex_pin_gross`), the Pin band (`v_gex_strike_pin_zone`), the Net peak card and its history (`v_pin_board`, `gex_cycle_history`), the pin-and-max-pain tile (`v_gex_pin_maxpain`), and any Read or Home sentence naming a pin. Readers in other lanes are told before the build: `/tape`'s PIN anchor and tape scoring's expiry-day pin (order-flow lane), the daily pin monitor (pin lane).

**4.3 Treatment.** While a status is set the calculated value is kept for diagnostics and the tile shows the status and no strike; the Read and Home sentences drop the pin. No late-period reliability rule exists, so nothing permits display. Late-period figures do not drive entry or harvesting decisions. No price gate is applied silently.

**4.4 Why 30 minutes.**
- **Structure:** to 2026-07-31 and again from 2026-12-07, the 30 minutes before the stop are the window over which the settlement value is fixed.
- **Measured, seen days, gross pin only:** on a 15:30 stop the final 30 minutes show the vendor and own-solve pins agreeing on 65 % and 90 % of runs, and a 5 %-per-tick sensitivity gate changing the pin on 3 of 39 and 13 of 44 runs. On a 15:40 stop, 40 to 16 minutes before the stop still agrees on 87 % and 96 % with no gate effect; the final 15 minutes fall to 52 % and 59 %. Before the late period: 99–100 %, and no gate effect on any run.

**4.5 Corridor label, until H1-B ships** (D11): on dte 0, both indices, wherever the walls appear: wording to the effect of "window sized for a full day; walls may sit wider than the priced move". Places as the engine's review section 2.2; the Board paths the lane cited are confirmed by the engine's grep at build time.

**4.6 Build plan, acceptance and rollback:** as the engine's review section 2.3, which the lane accepts whole: the table; the function; additive status columns on the four views, each re-created with its `_1pct` wrapper in one batch; the Board round; acceptance on hand-written expected statuses under each regime including the first post-stop run; unchanged md5 for every view not touched; rollback by the parameter `expiry.status.enabled` and the kept Board build.

## 5. H1-B: the corridor on a price-derived move to the stop

- **The quantity:** `(call mid + put mid at the strike nearest the forward) / 0.798` (0.798 = √(2/π)), in index points. A price-derived measure of the remaining move; an approximation; not a forecast, not a sigma, not an annualised IV. The engine names the column so it cannot be read as a sigma.
- **Step 1, before anything is replaced:** the engine reads the live body of `v_gex_strike_walls` and states the present dte-0 window (which expiry's IV, which join). The lane's M2 figures (a wall differs on 7.6 % of NIFTY runs and 31.8 % of SENSEX runs) used the repo file's formula (`sql/2026-09-15_s79_v_gex_strike_walls.sql:127`, `:149`) on the latest non-null `volatility_snapshots.atm_iv_avg` at or before the run; they describe the live comparison only if the live body and its IV join match. **If they do not, the lane re-measures before the build.**
- **Prices:** the mid of a usable quote on both legs (bid > 0, ask ≥ bid, spread ≤ 5 % of the mid or ≤ 4 ticks).
- **Build, acceptance, rollback:** as the engine's review section 2.4: an additive view or function for the figure with a status per withhold reason; the window switched on dte 0 only, by a symbol-keyed parameter, SENSEX first; a new column `dist_move_to_stop` beside `dist_sigma`, not a change of meaning; new nullable columns in `gex_cycle_history` with a writer change in the deploy window.
- **Acceptance (R1-29 item 3):**
  1. **Gate:** the figure equals the formula on the stored quotes, to rounding.
  2. **Reported, not gating:** its ratio to the own solve's forward × w at the forward (measured on last trades on seen days: 1.000–1.023 in bands A to C), and the share of runs on which the walls match those under the reference window. A wall-agreement gate only if a bound is derived before the run.
  3. **Poor inputs withhold:** a leg without a usable quote, legs with different stamps, or a nearest strike more than one step from the forward produce no window; the present wall is shown with the 4.5 label and a status.
  4. The contract's actual stop time; a `POST_STOP` run returns no window.
  5. Ordinary days unchanged: `EXCEPT ALL` both ways against a pre-change snapshot on 10 ordinary days; fails on one row.
- **Max-pain sigma (item 15b)** takes this figure only on its own acceptance evidence.

## 6. H1-C: the 105 skipped historical sessions

- **What:** per-strike gamma by the own solve (section 8) from bar closes, for the sessions `backfill_hist_greeks.py` skipped. Offline, out of market hours, under `ulimit -v`; on Local as S62 was, or on the box outside 08:30–15:40.
- **Before the write:** the reader trace and the table's key read (engine's review 1.8). The days are registered in `data_contamination_ranges` as a different construction (bar closes, own solve, no IV).
- **Isolation:** a new source stamp; nothing overwritten. The resume log must not count `SKIPPED_EXPIRY` as done.
- **Per day, before its rows are written:** the call-put gamma gap and the share of minutes with a forward are computed and recorded; the gate values are set by the engine with the operator before the run (the lane's 0.10 and 90 % are proposals made after seeing results). A day that misses is listed, not written.
- **No annualised IV.** Rows in the late period carry the status.
- **Concentration (item 5):** to a new stamped column or a side table; the existing nulls in `hist_gamma_metrics.gamma_concentration` stay (ADR-031 D3). Accepted on its own values and the strike-level distribution, not on the pin.
- **Verification:** completeness, lineage, correctness (`verify_math.py`; bar-based against snapshot-mid gamma where both exist: a median gap of 0.8–1.7 % in bands A to C on 2 and 3 days so far).
- **Limit:** bars are last trades with no quotes. **Rollback:** delete by source stamp.

## 7. H1-D: the live own solve and what depends on it

Not scheduled. It is R9. It waits on checks 3 and 4 of the V2 hook, the box measurement and the second S108-J ruling, and the operator's word; not on step 12. Built in the V2 hook's pattern: its own table, after V1 succeeds, bounded in time, off unless a flag is set. V1 columns take no new values (ADR-033 D1).

| # | Object | Ruling | Tests (values set by the engine with the operator before any run) |
|---|---|---|---|
| — | The live solve | Build, additive | Equality with `expiry_solver.solve_run` on stored runs; own-solve gross pin against the stored gross pin on ordinary days (measured 98–100 %) |
| 5 | Concentration, live | Conditional | Values and strike-level distribution against stored, ordinary days and expiry replay; a new column or table |
| 10 | Dealer-delta zero S* | Conditional | A single crossing; stability when prices are redrawn inside the bid-ask; against the view's S* on ordinary days. Positioning-proxy labelling kept |
| 6 | Repriced flip | Shadow, last | Stored, not shown. A ruling on what the sweep holds fixed before any display |
| 7–9 | Two volatility sensitivities | Shadow, last | Stored, not shown |

## 8. The own solve, as a specification (stages C and D)

1. **Leg price:** the mid of a usable quote (section 5). With no quotes (vendor bars), the last trade, marked.
2. **Forward:** put-call parity on the strikes nearest spot (`solve_run`). No forward, no solve.
3. **Total volatility w = sigma × sqrt(T)** per leg, from the price on the forward; a leg at or under intrinsic plus one tick gets none. No clock enters.
4. **Gamma:** Black-Scholes spot gamma, pdf(d1) / (S × w), per index point: the stored vendor gamma's unit, so `gamma × OI × S² / 1e7` is the engine's stored exposure unit (ADR-032).
5. **Delta:** forward delta; call minus put is exactly 1. A spot delta differs by F/S.
6. **Discount** taken as 1: an error of F/S − 1 in gamma (0.02 % at a 5-point basis, 0.25 % at 60).
7. **Strike gamma and gross pin:** rule v1.2 unchanged (`merdian_compute/gamma_v2.strike_gamma_v2`).
8. **No price gate** on gammas.

## 9. What the lane hands over

On `origin`, branch `expiry/q1q2`, under `docs/research/expiry/`; merged to `main` by the engine at the lane's close (R1-29 item 5). Until then the engine reads the project copies, or fetches the branch by name.

| Thing | Path | sha256 (first 12) |
|---|---|---|
| The own solve | `q1q2/expiry_solver.py` | `620c4756d5d2` |
| Arithmetic check against a second routine (run 3 passes; runs 1 and 2 kept) | `q1q2/verify_math.py`, three outputs | `d8dc42391279` |
| Quote filter (`quote_arm`); the frozen Q1-R run script (research) | `q1q2/run_qr.py` | `185469044a49` |
| Engineering validation, its test, its outputs | `q1q2/eng_val.py`, `q1q2/test_eng_val.py`, `q1q2/engval_2026-12-03/` | `ef11dc284a2a`, `9e5292506b82` |
| Synthetic-day generator | `q1q2/synth.py` | `81b960752774` |
| M2's two statements (for a re-measure) | `m2/m2a.sql`, `m2/m2b.sql` | — |
| Stored observations, on the box, outside every tree, read-only for the engine | `~/expiry_data/q1q2`, `~/expiry_data/q1f` | manifests |

## 10. What each stage returns to the operator

Its own acceptance result and a demonstrated rollback: numerical correctness; object-level correctness; Board integration (calculation version, as-of timestamp and status on every view and downstream read; grants in the DDL of any new relation, rule 26; identity by md5, rule 25); operational reversibility (a `merdian_parameters` row; V1 and V2 records and existing view bodies untouched).

## 11. Limits to carry forward

- The pin evidence is on the gross pin only, and pin stability is not gamma accuracy.
- The straddle figure is an approximation of the priced move.
- Cross-source evidence is supportive, not conclusive: vendor bars on 2 (NIFTY) and 3 (SENSEX) days, Fyers bars on 4.
- Every threshold the lane proposed was set after results were seen; none is a gate unless the engine and the operator make it one before a run.
- No figure with a status drives an automated trading action. The corridor is market intelligence, not a trade-entry signal.

## 12. Also for the engine (the lane's intake list)

- Rule text `.claude/rules/sql-views.md:20`: narrow to what S62 tested (net gex, flat volatility, one NIFTY day); correct the vendor-greeks sentence.
- The engine comments that say 15:30 for August to December; the fourth tree `~/meridian-exp` in STREAMS X9; the chain writer storing rows on an exchange holiday (2026-10-02); the Fyers grant pattern (X6) used and undone on 2 Dec.
- Housekeeping items 3, 4, 23–24, 26 of the inventory.
- **Q1-R** (frozen 3 Dec): one command once 8 expiry days per index exist from 2026-12-01 (about 21 Jan 2027; window ends 2027-01-29). `q1q2/run_qr.py DATA OUT --bse-stop 930`. Research only; whether it is run is the operator's to say at the lane's close.

## 13. What the lane still owes

Only this: if H1-B's step 1 finds the live corridor view differs from the file the lane measured against, the lane re-measures M2 on the live definition (two statements, run by the operator).
