<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_q1f_prereg_FROZEN_2026-12-02.md -->
# Pre-registration FROZEN (v2): Q1-F, own-solved gamma and gross pin on expiry day, on Fyers chain bars (gate b2)

**Lane:** expiry (MR-EXP1). **Written:** Wed 2026-12-02 06:00 IST, on the operator's "Agree go ahead" (05:48) to the lane's proposal of 05:45. **FROZEN Wed 2026-12-02 06:04 IST by the operator's word "Freeze q1-f" (ruling R1-18).** The frozen design is draft v2, file sha256 `ca2e4ba4a974d3b0dbf4c28c3c6d098ef46a0e50818862fe020bd545bf0ffc68`. This file differs from it only in this stamp, the file name in line 1, the title and section 7's last row. Amendments: new dated sections at the end, at most two, of Q1 section 11's kinds. No Fyers price has been read by the lane. v2 writes in the days, the control days and the spot rule from the coverage read the operator ran at 05:52 (counts only; section 7).

**Relation to Q1.** Q1 is frozen (`expiry_q1_prereg_FROZEN_2026-12-01.md`). It left the Fyers chain out (ruling D3) and said it "may serve a later replication under its own pre-registration, never an addition to this one". This is that pre-registration. It changes nothing in Q1: not its samples, lines, floors or verdicts. Where this text says "as Q1", it means Q1's frozen text at sha256 `aac8e954…` (with amendment 1) and the solver `q1q2/expiry_solver.py` at `620c4756…`, unchanged.

## 1. Why

- **Q1 has no source for June to mid-August 2026.** About twelve expiry days per index fall there. `fyers_chain_bars_3m` covers 2026-06-01 → 2026-08-28: full chain, nearest expiry, 3-minute bars, close and OI (MR-FOI1 close inputs, section 1).
- **Q1's gate (b1) has one price source, so its P2 cannot run.** On the days where Fyers overlaps the lane's other sources, Fyers is an independent second source on the same minutes.
- **The history solve (Q4, E4) will need a filling source** where the vendor bars are thin. This gate shows whether Fyers bars carry an expiry-day solve before Q4 relies on them.

## 2. What Fyers prices are, and what that means for the checks

- **A bar close is a last trade.** Each leg's price is the last trade inside its 3-minute bar, so call and put at one strike can be up to 3 minutes apart in time. P1 sees exactly this (Q1 section 7, NC1: a 15-minute stale put raises R1 by 0.05–0.13). A P1 failure here can mean "Fyers last trades are too asynchronous on expiry day", not "the solve fails"; the record will say which the controls point to.
- **Only traded bars exist.** MR-FOI1 measured bars on about 40 % of NIFTY and 65 % of SENSEX contracts in the period. Far strikes will be missing. Untraded legs give no price at that run (no carry-forward), as Q1 does for the vendor bars.
- **No spot, no IV, no greeks.** Spot comes from `hist_spot_bars_1m` (section 3). No vendor greek is used anywhere (as Q1).
- **Checked against the lane's own captures** (MR-FOI1): the snapshot price lay inside the containing Fyers bar on 99.71–100 % of 3,953 checks; total OI within 0.30 %. OI as of a time T is the **last completed** bar's OI (the bar containing T matched only about 26 %).

## 3. The solve on Fyers bars

| Step | Rule |
|---|---|
| Run | One per 3-minute bar boundary T (IST): T = 09:18, 09:21, …, 15:27 (the table's bars start 09:15 … 15:27, 125 a session; FOI dropped bars from 15:30 at the pull). The run at T = 15:30 is not used |
| Leg price at T | `close` of the leg's bar that **starts at T − 3 min** (the last completed bar). No bar: no price at T |
| Leg OI at T | `oi` of the last completed bar at or before T − 3 min, carried forward within the session (FOI's use rule); used for the pin only |
| Spot S at T | `hist_spot_bars_1m.close` of the bar whose `bar_ts` is T − 1 minute. In this window `bar_ts` is **true UTC** (coverage read: first label 03:45 or 03:35, last 09:58 or 09:59, i.e. 09:15 to 15:29 IST), unlike the vendor-era rows, which are IST written as UTC. No bar at T − 1: the latest bar in the 15 minutes before T, counted as carried. None: run dropped and counted. (From 2026-08-03 the table has about 361 bars a session, not 375: the minutes from 15:15, when the index is in the closing auction and not a traded level, are missing; band D runs then carry the 15:14 spot, as the Board does) |
| Forward, w, gamma, pin, units, near-tie | As Q1 sections 3 and 4, same solver, same constants |
| Expiry day | A session whose nearest expiry in the table equals the session date. Sessions from the exchange holiday list, not from the presence of rows |
| Stop time | 15:30 IST to 2026-07-31; 15:40 IST from 2026-08-03 (`stop_minute()`) |

## 4. Days

- **Expiry days (from the coverage read):**
  - **NIFTY, 13:** 06-02, 06-09, 06-16, 06-23, 06-30, 07-07, 07-14, 07-21, 07-28, 08-04, 08-11, 08-18, 08-25.
  - **SENSEX, 12:** 06-04, 06-11, 06-18, 06-25, 07-02, 07-09, 07-16, 07-23, 07-30, 08-06, 08-13, 08-20. SENSEX 08-27 is in the table and **excluded** (seen; Q1 section 5).
  - Every one has 125 bars, 0 null OI and 0 bad prices. Stop time 15:30 IST to 07-31 (NIFTY 9, SENSEX 9) and 15:40 IST from 08-03 (NIFTY 4, SENSEX 3).
- **Controls:** the sessions 1 and 2 trading days before each expiry day, where they are in the table (the table starts 06-01, so NIFTY 06-02 has its dte-1 control 06-01 only). Sessions follow the exchange holiday list; 06-26 (Muharram) is absent from the table, as it should be.
- **Overlap days (P2, descriptive):** against `historical_option_chain_snapshots`: 06-01 and 06-02, both indices (NIFTY 06-03 has no snapshot rows; SENSEX 06-03 is `breeze_backfill_s44`, excluded by D13). Against `option_chain_snapshots`: 08-26 and 08-28, both indices (08-27 is seen). On all eight the front expiry matches between the two sources. A snapshot at time t is compared with the Fyers bar that contains t; one expiry day among them (NIFTY 06-02).
- **What was seen in this window.** M1 read, for expiry days from 2026-06-11, the at-the-money IV and straddle from `gamma_metrics` and `volatility_snapshots`; M2 read the corridor's walls. Neither read a Fyers price, an own-solved gamma or any P1, P3 or pin quantity. The window is treated as unseen for this gate, and this paragraph is the disclosure.
- **Bands (IST), by run time T:** A 09:21–11:57, B 12:00–13:57, C 14:00–14:57, D 15:00–15:24. T = 09:18 and T = 15:27 are reported, descriptive only.

## 5. Checks, lines, verdicts

- **P1, P3, the σ-to-stop leg, NC1, NC2:** as Q1 section 6 and 7, same lines, same floors, same verdict words. P3's run pairs are two runs **6 minutes** apart, i.e. two bars (Q1 takes 4 to 6); P3 uses the next run's parity forward from Fyers bars.
- **P2 (Fyers against a snapshot source):** computed on the overlap days with Q1's lines, **descriptive only**: one expiry day cannot meet Q1's floor of 4. Reported per band with its denominators.
- **Verdict per index and band:** COMPUTABLE / COMPUTABLE, consistency only / NOT COMPUTABLE / NO VERDICT, as Q1, floors ≥ 4 expiry days and ≥ 30 runs.
- **How it combines with Q1 (fixed now):** Q1's verdicts stand as frozen. This gate's verdict is reported beside them as gate (b2). Where the two disagree in a band (one COMPUTABLE, the other NOT COMPUTABLE), H1 carries both and says so; neither overrides the other. For Q4, a NOT COMPUTABLE here in a band means Fyers bars are not used for that band in the history solve.

## 6. What this will not settle

Anything about Q2 (Fyers carries no IV); April and May 2026 (not in the table; a new Fyers pull would be the FOI lane's, under its own record); gamma per index point after 15:00 (Q1 section 2); anything after 15:27.

## 7. Before the freeze

**Coverage read (counts only; operator, SQL editor; two blocks, one per index, each under 100 rows).** It gives, per session and expiry: Fyers rows, bars, strikes, null OI, bad prices, first and last bar in IST; and the spot bars of that session with their first and last label (to fix the spot mapping). It reads no price.

**Access for the extraction (after the freeze; the operator's DDL).** `merdian_ro` has no select on `fyers_chain_bars_3m`, and the table has row-level security with one policy (`loader_rw`, for `fyers_loader`). Precedent: STREAMS X6 (FOI → PIN, `fyers_futures_bars_1m`, granted then undone 2026-11-23). The grant would be a select grant plus a select policy for `merdian_ro` on `fyers_chain_bars_3m` only; never on `fyers_futures_bars_1m` (sealed, mandate section 7). Undone after the extraction, as X6 was.

**Execution:** as Q1 section 11 (extraction to files on the box through `bin/roq.sh`, outside 08:30–15:40 IST, under `ulimit -v`; one look; at most two amendments of Q1's kinds).

| Item | State |
|---|---|
| Coverage read | **done** 05:52 (two blocks, 61 NIFTY and 61 SENSEX session rows; counts only) |
| Expiry days and controls | written in (section 4) |
| Spot rule | written in (section 3) |
| Solver | `q1q2/expiry_solver.py` `620c4756…`, unchanged; the run script for this gate is written and hashed after the freeze, before it meets the data |
| The freeze | Done: Wed 2026-12-02 06:04 IST |

## Execution note (Wed 2026-12-02 06:25 IST; not an amendment: no design text changes)

- **Extraction script:** `q1q2/extract_f.py`, sha256 `606a8743ab79710aa11f7109933161273483eb5dffd4f604f373091820e63d59`. It imports `q1q2/extract.py` (`7c666b04…`) unchanged. Pulls every weekday 2026-06-01 → 2026-08-28 for both indices (the whole session from `fyers_chain_bars_3m`, and that session's `hist_spot_bars_1m` bars); SENSEX 2026-08-27 is never pulled. 258 statements. Expiry days, controls and overlap days are selected from these files by the run script, by section 4.
- **Tested on a local fixture through the real `roq.sh`:** no grant stops it (exit 3); a grant with no row-level policy returned zero rows and "passed" in the first version, so a visibility check was added (no rows on 2026-06-02 stops it, exit 3); with grant and policy it pulls all 258 and the plan check passes.
- **Access:** select on `fyers_chain_bars_3m` and a select policy for `merdian_ro`, granted by the operator for the extraction and undone after (STREAMS X6 pattern). Nothing on `fyers_futures_bars_1m`.

## Execution note 2 (Wed 2026-12-02 08:35 IST; not an amendment)

- **Extraction PASS** (run 06:14 → about 08:20 IST): exit 0, `EXTRACT DONE: 258 manifest lines`, manifest sha256 `96f135b2dbb18e7b99c4eded1a0d63f98b40020ea19a0715181b21aab36be4e6`, no STOP. `fyers` 129 day-pulls, 127 with rows, 3,014,264 rows (the table's 3,039,415 less SENSEX 2026-08-27's 25,151); `spotbars` 129, 127 with rows, 46,815 bars. The two empty day-pulls are 2026-06-26 (exchange holiday) for each index. Slowest statement 5.5 s; 168 MB on the box. Script committed alone: `meridian-engine` branch `expiry/q1q2` `7daf1bf`.
- **Grant undone 08:33 IST:** policy `ro_select_merdian_exp` dropped, select revoked; check: `has_table_privilege` false, policies `loader_rw {fyers_loader}` only.
- **Correction to section 7:** "61 NIFTY and 61 SENSEX session rows" was written without counting. The coverage read returned 64 sessions per index (65 weekdays less 2026-06-26; SENSEX then still including 2026-08-27). No design figure depends on it.

