<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_lane_mandate_2026-12-01.md -->
# Expiry-day lane: mandate (series MR-EXP)

| Field | Value |
|---|---|
| Opened by | The operator, Tue 2026-12-01 ("start a new one and define its mandate"). |
| Status | **OPEN on the operator's word. The STREAMS row is owed by the engine (PK Protocol P9 step 2) and the operator's approval of that row (step 3).** Until both exist the lane is read-only: no Claude Code session, no box work, no note that asks another lane to act. |
| Lane key / series / IDs | `expiry` / MR-EXP / `TD-EXP<n>-NEW-k`. ADR, ENH, AR and CASE IDs stay engine-minted (`PROPOSED-ID`). |
| PK folder / git mirror | `claude/expiry/` / `meridian-engine:docs/research/expiry/` on `main`. |
| Written by | The chat that found the problem (no lane). Every figure below was produced there on 1 Dec and is exploratory. |

## 1. Purpose

Make expiry day a computed day. Today it is skipped or blanked in the history and on the Board on the strength of one finding that tested one quantity.

**Default: compute.** A skip stays only where this lane shows, with evidence, that nothing recovers the quantity. "It was skipped before" is not evidence. (Operator's standing rule, 2026-12-01: find the route; say no only in the absolute case.)

Why it matters: NIFTY expires weekly on Tuesday and SENSEX on Thursday. For each index one session in five is an expiry day, and on two sessions in five one of the two indices is on expiry. Pin and premium work is centred on those days.

## 2. Where the skip came from

- **S62 (2026-07-01).** `diag_1125.py`, one day (NIFTY, 2025-11-25). It compared a reconstructed **net** gex with the live figure: morning ratio about 0.97, afternoon unstable. A minutes-to-expiry T was tried and reverted (`EXPIRY_T_FLOOR_MIN` at `backfill_hist_greeks.py:57` is declared and unused).
- **Codified** in `.claude/rules/sql-views.md:20`: expiry-day 0-DTE net gex is unreconstructible, so it is live-sourced, never reconstructed.
- **Not tested then:** gross exposure, per-strike gamma, IV, delta, theta, vega, SENSEX, any second day.
- **Inherited since** by views and jobs that cite S62 without their own test (section 3).

## 3. What skips today

Found by grep at engine `main` `44ac6f6` (2026-11-30). **Not read line by line; reading each one is this lane's first job.**

| Object | What it does on expiry day |
|---|---|
| `backfill_hist_greeks.py:284-285`, `:446` | Drops the whole day; logs `SKIPPED_EXPIRY`. NIFTY 53 and SENSEX 52 sessions, 2025-04 to 2026-03, have no per-strike IV or gamma in `hist_option_greeks_1m`. |
| `backfill_hist_greeks.py:290` | On every other day T = whole days / 365, the same for every minute of the day. |
| `fill_gamma_concentration.py` | `hist_gamma_metrics.gamma_concentration` is null on expiry days. |
| `v_gex_repriced_flip` | Flip: `SKIPPED_EXPIRY`. |
| `v_gex_greeks_l2_net`, `_strike`, `_leg` | The ∂ tiles and the expiry-leg line: `SKIPPED_EXPIRY`. |
| `v_dex_repriced_zero` | S*: not computed. |
| `v_delta_drift_flow_vs_book` | "no flow on expiry day". |
| `v_iv_surface` | Skew: partial skip ("skipped · expiry day"). |
| `v_iv_term_structure` | Flags a 0-DTE front leg; does not skip. |
| `v_gex_pin_maxpain`, `v_gex_max_pain` | Carry a dte branch; not read. |
| `build_trade_signal_local.py`, `detect_structural_manipulation.py`, `premium_outcome_writer.py`, `services/tape_scoring/score.py` | Carry expiry-day branches; not read. |

Already working on expiry day: the gross pin in the live era (`gex_strike_v2`, `gex_run_v2`, from 2026-05-25).

## 4. Exploratory evidence (1 Dec; NOT pre-registered; one look each)

Data: the repo's golden days `tests/golden/2026-09-29_NIFTY`, `2026-10-01_SENSEX`, `2026-08-27_SENSEX` (all expiry days), 75 in-session runs each, 225 in all; control `2026-08-27_NIFTY` (5 days to expiry), 76 runs.

Method: the script's own bisection (`implied_vol_vec`, `bs_gamma_vec`) on last price; T = minutes to 15:30 IST on the expiry date / 525,600; flat r 6.5 %; spot from the row. The solved gamma went through rule v1.2 (`merdian_compute/gamma_v2.py`) unchanged and was compared with rule v1.2 on the vendor's gamma, run by run.

| Result | Figure |
|---|---|
| Gross pin strike equal, expiry days | 221 of 225 runs (NIFTY 75/75; SENSEX 73/75 and 73/75) |
| Same, with untraded legs dropped and spot shifted by a random 0.02 % | 216 of 225 |
| Same, last 30 minutes of the session | 18 of 18 |
| Same, control day | 73 of 76 |
| Gross top-share difference, median | 0.08 to 0.25 percentage points on the expiry days; 0.33 on the control day |
| Net, own against vendor, more than 50 % apart | up to 44 % of the runs in a time window on expiry days; 0 % on the control day |
| Near-money delta, own against vendor, median absolute difference | 0.004 |
| Vendor expiry clock | The T that reproduces the vendor's IV from last price puts expiry about 340 minutes after 15:30 IST. Range 335 to 348, constant through the day, on all three days. At 5 days to expiry the effect is small (vega ratio 0.98). |

A separate simulation (synthetic chains, 1,000 draws per time point) reproduced the S62 result for net and suggested using only the out-of-the-money leg. The real days did not support that: plain rule v1.2 matched better.

**These three expiry days and NIFTY 2025-11-25 are seen. They are excluded from every confirmatory sample.** The scripts are not in git and not in PK.

## 5. Questions, each under its own pre-registration

| # | Question | Gate |
|---|---|---|
| Q1 | Does an own solve give per-strike gamma and the gross pin on an expiry day? | (a) Vendor era: March 2026 days where vendor bars and own snapshots overlap. (b) Live era: expiry days other than the seen ones. |
| Q2 | What clock do the vendor's expiry-day IV, theta and vega run on? | Confirm or refute section 4. List every tile and stored column that shows a vendor IV, theta or vega on an expiry day, and what it should show. |
| Q3 | For each object in section 3: keep the skip, or compute? | One verdict per object, with the evidence. "Keep" needs a shown failure, not a citation of S62. |
| Q4 | History | Per-strike IV and gamma for the 105 skipped sessions; `gamma_concentration` on those days; a gross-pin history from 2025-04. |
| Q5 | Boundaries | How close to 15:30 each quantity stays usable; runs stored after 15:30 (TD-S108-NEW-4); the whole-day T on days 1 and 2 before expiry (`:290`), as a measurement only. |

## 6. Stages

| Stage | What | Ends with |
|---|---|---|
| E0 | Inventory: read every object in section 3; record the quantity, its type (net of cancelling terms, gross, per-strike, clock-dependent, flow), the reason given, and the Board tile that shows it | an inventory record |
| E1 | Q1 gates | results, or "no verdict" |
| E2 | Q2 | result |
| E3 | Q3 verdicts and **hand-off H1** | the operator's rulings |
| E4 | Q4: the history solve, drafted here, reviewed by the engine, run by the operator on Local | rows under a new source stamp |
| E5 | **Hand-off H2** | applied, or declined |

One tracker, `claude/expiry/TRACKER.md`: what was set out, what is done, where it stands.

## 7. What the lane may and may not do

**May:** read the repo; read the database as `merdian_ro`; draft pre-registrations, studies, scripts, SQL and view text; draft the two hand-off packets.

**May not:** change a view, table, grant, rule file, register or the Board; run SQL on production (the operator runs it); write to an engine-owned table itself; overwrite an existing row (`hist_greeks_s62` rows stay as they are; new rows carry a new source stamp, as ADR-033 does for gamma V2); read the tape tables or the Fyers futures table (sealed sets of other lanes).

**Out of scope:** reconstructing net gex on an expiry day unless Q3 evidence reopens it; dealer positioning; any prediction; an own solve for days further from expiry (R9), though results here feed it.

## 8. Hand-offs to the engine: two

- **H1, ruling packet:** the scope of the S62 rule, and the keep-or-compute verdict per object.
- **H2, apply packet:** DDL, views, rule-file text and register rows, for the engine to apply on the operator's approval.

Standing notes, one each way: `claude/expiry/to_engine_LATEST.md` and the engine's reply.

**One dependency to rule on now (DECIDE):** the engine's step 12 builds the `v_gex2_*` views as one family (STREAMS X11, not yet approved). If it copies the dte-0 skips forward, H1 arrives after the fact. Either step 12 waits for H1 on the objects in section 3, or it proceeds and the lane's verdicts become a later revision.

## 9. Done when

Q1 to Q5 each have a recorded result or a recorded "no verdict"; H1 is ruled; H2 is applied or declined; the lane is then dormant or retired under P12.

## 10. Method rules

Pre-registration before the first outcome read; one look; nothing altered after the data is seen. A check must be able to fail for the reason it names. Units on every figure, denominators on every count. Reads on the box through `bin/roq.sh`; one Claude Code session per tree; every box job under `ulimit -v`; box hours as STREAMS X9. The vendor-era solve runs on Local, as in S62. No reference-product name.
