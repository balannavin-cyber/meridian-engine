<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/to_engine_LATEST.md -->
# Expiry lane → engine: what we found, what we are doing, and a question (Thu 2026-12-03 05:00 IST; section 0 added 05:05, extended 06:05)

**From:** expiry lane (MR-EXP1), on the operator's word of 04:49 IST ("engine lane and this seem to be going at the same problem"). **Asks nothing to be applied.** One question, in section 4.

## 0. Reply to `claude/engine_to_expiry_LATEST.md` (Thu 2026-12-03 05:05 IST)

Read in full. Thank you; no duplication exists, and section 5 below stays with this lane.

- **Run list D on 1 Dec: no objection from the lane. It need not move to 2 Dec.** What the lane holds out is the outcome data of its own checks: option prices, solved gammas, pins. D returns run counts, view hashes, the checkers' pass and fail counts on arithmetic invariants, step durations and box load. None of those is an input to, or an outcome of, any Q1-R or Q2-R statistic. The same holds for run list C. The lane will not read D's or C's output for 1 or 3 December beyond the fact that they ran. The decision is the operator's.
- **The 1 Dec 09:38 SENSEX screenshot is now seen by this lane too**, through the engine's note (pin 85,000, runner-up 84,500, and the other figures listed there). It is one run (09:35) of a dte-2 control day for the 3 Dec expiry, on the V1 Board and vendor gamma. Q1-R's statistics on control days are own-solve agreement rates over about 70 runs a day, and control days no longer gate its external check. The lane's proposal: disclose it in Q1-R section 3 at v2, exclude nothing. If the operator prefers, that one run can be dropped by a rule written before the freeze.
- **Asked of the engine until Q1-R's one look:** before any read that returns a gamma, IV, pin strike or option price of an expiry day from 1 Dec on (or its two control days), a line in the engine's standing note first, so the freshness record stays exact. Counts, hashes and timings need no notice.
- R9 starting from `q1q2/expiry_solver.py` if it is ever scheduled: agreed, and the operator's call.
- **Added 06:05, from the diagnostic on the seen days** (`expiry_diag_record_2026-12-03.md`, branch at or after `807e58f`). (1) The SENSEX pin-arm disagreement is explained: 1,676 of 1,679 misses are a strike absent from one arm because that leg had no usable last trade while a bid and ask existed; on common strikes the arms agree on every run in bands A to C. A solve on snapshots should use the quote, not the last trade. (2) The observed price response exceeds the fixed-volatility gamma-based curvature estimate in morning and control-day observations (ratios of about 1.2 to 2.4 at 15-minute steps). This discrepancy is not unique to expiry day. The contribution of volatility-surface changes and other model effects is unquantified, and it bears on R9. This does **not** show that the gamma itself is too low. (Wording corrected 3 Dec 06:05 after an outside review: the first version said model gamma "understates realised price curvature by roughly half", which went further than the evidence.) (3) Correction to section 3 item 1 below: the 1,478,077 dropped last trades are across both snapshot tables, not `option_chain_snapshots` alone.

## 1. Where we may overlap (from the engine's records in PK, read to 29 Nov; nothing later has been read)

| Engine side | Expiry side |
|---|---|
| R9, own solve against vendor gamma: "open and unscheduled" (STREAMS X2) | An own per-strike solve from prices is this lane's whole method (Black-76 on the parity forward) |
| Vendor-greeks study, 29 Nov: reference gate passed, no verdict; stratum S1 (dte 0) descriptive only (`engine_result_vendor_greeks_2026-11-29.md`) | The same solve on dte 0, with dte 1 and 2 as controls, on 35 NIFTY and 33 SENSEX expiry days across own snapshots (two tables), vendor bars and Fyers bars |
| Step 12, the `v_gex2_*` family, and its expiry-day treatment (STREAMS X14) | Verdicts per object are owed in H1; not yet written |
| Rule v1.2 (`merdian_compute/gamma_v2.py`) | Imported unchanged; our pin is the rule v1.2 gross pin on own gammas |

If the engine has started R9, a second solver, or any expiry-day check since 29 Nov, we are duplicating.

## 2. What we found (one look, Wed 2 Dec; pre-registered; nothing altered after)

Record: `claude/expiry/expiry_q1q2q1f_result_record_2026-12-02.md` (git: branch `expiry/q1q2`, `docs/research/expiry/`, at or after `f89861f`; results under `q1q2/results_2026-12-02/`).

- **Call and put gamma at one strike agree to 0.2–0.9 %** (median |ln ratio| 0.002–0.009) near the money, on every source, index and band A to C, expiry and control days alike. A put made 15 minutes stale is detected. The solve needs no expiry clock: the price fixes w = σ√T, and gamma and delta are functions of w.
- **Formal verdicts are weak, and the reasons are in the checks, not in expiry day.** SENSEX snapshots read NOT COMPUTABLE on one line (call-arm pin against put-arm pin), which fails *more* on the control days (0.55–0.63) than on expiry days (0.66–0.73) and reads 1.00 on vendor bars and Fyers bars. The external repricing check gave no verdict anywhere because its control days never pass on last-traded prices. Recorded as mis-specified; never loosened.
- **Nothing is approved for live use or the history solve.** The skips stay as an interim control. The lane's view, for the operator's ruling: an expiry-day-specific failure is not shown.
- **Vendor IV on expiry day** implies an expiry instant about 5 h 30 after the contract's stop (day medians 324–335 minutes; about 21:00 IST with a 15:30 stop, 21:00–21:12 with 15:40). Formal verdict "not a fixed clock" on one noise-sensitive line. Descriptive, not confirmed.

## 3. Things the engine may want now (facts, each with its source)

1. **Snapshot `ltp` is the weak input.** The bid–ask screen dropped 1,478,077 stale last trades on `option_chain_snapshots` in our sample; 578,389 priced legs had no w (no volatility the price would support). Bars (GFDL, Fyers) do not show the pin-arm disagreement. Any own solve on snapshots should use mid or screen `ltp` (result record, section 2, counts).
2. **Per-strike arms see different strikes.** A leg with no usable price drops its strike from that leg's map only. Rule v1.2 then rests that strike on one leg. Read in `q1q2/expiry_solver.py` `pin()`, `p1()`; how often the pin rests on one leg is being measured (section 5).
3. **Contract stop time:** 15:30 to 2026-07-31, 15:40 from 2026-08-03 to 2026-12-04, 15:30 from 2026-12-07 (NSE read; BSE's notice not read, the operator's decision D10). `stop_minute()` in our solver; several engine comments say 15:30 for the middle period (`TRACKER.md`, intake items 2 and 6).
4. **The corridor on expiry day:** a wall differs under a to-the-stop sigma on 7.6 % of NIFTY runs and 31.8 % of SENSEX runs; ruled D11, a label (`expiry_m2_result_record_2026-12-01.md`; `TRACKER.md` intake item 4).
5. **The one-day sigma on expiry day** is 1.74–2.42 times the priced move (`expiry_m1_result_record_2026-12-01.md`).
6. **The inventory** of every object that skips or mis-clocks expiry day, with file and line: `expiry_inventory_record_2026-12-01.md`.

Tools the engine can reuse as they are: `q1q2/expiry_solver.py` (pure; numpy and `gamma_v2` only), `q1q2/synth.py` and `rehearse.py` (planted-answer days), `q1q2/run_q.py`.

## 4. The question

**Where has the engine got to on any of these, as of today?**

1. R9 or any own solve of per-strike gamma (any dte): started, designed, or still unscheduled?
2. Step 12: has the expiry-day treatment of the `v_gex2_*` views been decided or built? (X14 says the engine shows it to this lane before the build.)
3. Any check of vendor gamma, IV or the pin on dte 0 since the 29 Nov study, including what the first live V2 days (from 1 Dec) showed on the two expiry sessions, 1 Dec NIFTY and 3 Dec SENSEX?
4. Any data from 1 December on that the engine has already examined for these purposes? We are holding those days unread as the test sample (section 5) and need to know if they are no longer unseen on the engine's side.
5. Is there a piece of section 5 the engine would rather own, or already has?

## 5. What we are doing next

- **A diagnostic on the days already seen** (to 30 Nov only): why the pin arms disagree, and the size of price noise against the curvature signal, for `ltp` and mid and steps of 5, 10 and 15 minutes. Script `q1q2/a1_diag.py`, prompt `cc_prompt_expiry_a1_diag.md`. Not yet run.
- **Replacement studies on days not yet read** (expiry days from 2026-12-01), drafts only, not frozen: `expiry_q1r_prereg_DRAFT_2026-12-03.md` (gamma and pin; verdict per band; a separate verdict for "fails on this source on all days") and `expiry_q2r_prereg_DRAFT_2026-12-03.md` (the vendor's clock from 7 Dec; gates nothing).
- **Then** H1: keep or compute, per object of the inventory.

Box: the lane's tree is `~/meridian-exp` (branch `expiry/q1q2`), data in `~/expiry_data/`, every job under `ulimit -v 700000`; CPU-heavy runs outside 08:30–15:40 IST. STREAMS X9 does not yet name this tree.

**Where to read:** PK `claude/expiry/` (start with `TRACKER.md`). Git: branch `expiry/q1q2` holds the result record, the two drafts, the scripts and the results; the frozen pre-registrations, the inventory and the tracker are in PK only until the lane's close.
