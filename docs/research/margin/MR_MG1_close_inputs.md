<!-- pk: lane=margin; git=meridian-engine:docs/research/margin/MR_MG1_close_inputs.md -->

# Margin lane (MR-MG), session MG1: close inputs and handover to the engine

Written Fri 18 Dec 2026 by the margin lane. The session ran Wed 16 Dec to Fri 18 Dec 2026, on Local only; nothing ran on the production box.

**The lane goes dormant at this close (PK Protocol P12).** By the operator's instruction (18 Dec 10:24 IST), the remaining items pass to the engine (section 5). The lane wakes only by `MR_MG2_session_prompt.md`.

## 1. What the lane was for

Historical exchange margin (SPAN + ELM) for MERIDIAN TRADE replays. Given a portfolio's legs and a date, it returns the exchange margin from the clearing corporation's published risk file, split into parts and naming its source file. Brief: `claude/engine_to_margin_lane_brief_2026-12-13.md` plus `margin_brief_addendum1_2026-12-16.md`.

## 2. Outcome

| Stage | Result | Record |
|---|---|---|
| 0. Feasibility | Files cover every trading day from 24 Aug 2026: NSE 77/77 days, BSE 154/154 files. Accepted by the hub 16 Dec. | `margin_feasibility_2026-12-16.md` |
| 1. Parse | 309 files parsed; structural check PASS. Later re-parse: 156 NSE files with futures, 24 Aug–17 Dec. | `margin_stage1_2_record_2026-12-16.md` |
| 2. Compute | `margin_calc.margin`, a pure stdlib function. 22 tests pass; 18 planted defects caught (gate rerun on Local). | `margin_stage1_2_record_2026-12-16.md`, `margin_stage3_record_2026-12-16.md` |
| 3. Accept | Matches Dhan to the paisa on 12 readings, 16–17 Dec (NIFTY and SENSEX; nakeds, spreads, expiry-day rules, 2 lots), once two named Dhan items are taken out. 11 of 12 are within the ₹100 tolerance; the 12th is explained by the second item. Accepted by the engine. | `margin_stage3_record_2026-12-16.md` |
| 4. History | All 184 LIFE-1 positions at three levels; none missing. Accepted by the engine 18 Dec 09:33. Tables in git: PR #66, `a7df229`. | `margin_stage4_result_2026-12-18.md` |

**The two Dhan items:**
- a flat ₹20 on each single order (none on baskets)
- a basket's long-leg premium, which Dhan prices at the order's limit price

**The rule (defaults of `margin_calc.margin`):**
1. Use NSE Clearing's beginning-of-day file (`nsccl.<date>.i1.zip`) for both indices. Brokers set the day's margin from it and hold it all session.
2. SPAN requirement = max(scan + calendar spread charge, short option minimum) − NOV, floored at 0 per portfolio. On an index's expiry day, that day's contracts form their own portfolio.
3. ELM, on short legs only:
   - 2 % normally
   - 3 % if more than 10 % out of the money against the underlying
   - 5.25 % if the expiry is more than 9 months out
   - plus 2 % on the contract's own expiry day

   The base is the price of the nearest index future expiring on or after the date, from the same file.
4. Exchange margin = SPAN requirement + ELM. Broker view = exchange margin + premium paid on long legs.

## 3. Operator rulings this session

| When (IST) | Ruling |
|---|---|
| 16 Dec 07:53 | PK hard stop waived for this lane's small files ("You proceed. I will ask Engine lane to clean up PK"). |
| 16 Dec 11:31 | Tolerance: at most ₹100 of unexplained difference per portfolio. Data folder: `C:\GammaEnginePython\margin_data\`. |
| 16 Dec | Broker readings from Dhan or Kite live. Zerodha's calculator was ruled out: it gives monthly margins only. |
| 16 Dec | Clearing file: NSE for NIFTY, BSE for SENSEX. **Superseded on 17 Dec.** |
| 17 Dec 13:48 | **NSE Clearing's file for both indices.** |
| 17 Dec 17:26 | "go": cut the Stage 3 record in PK back to differences only (Q1-R; section 6). |

## 4. Q1-R incident (recorded, not repeated)

On 17 Dec the lane wrote into the PK Stage 3 record the following, for reserved index-days (SENSEX 16 and 17 Dec, possibly NIFTY 17 Dec):
- clearing-file underlying and futures prices
- an intraday index move
- option prices and strikes
- rupee totals

The brief reserves later control days as well, and the lane did not check its dates first. The engine read that version and recorded it in `claude/engine_q1r_access_record_addendum14_2026-12-17.md`.

On the operator's instruction:
- The record and `margin_case.py` were deleted from PK and re-uploaded with differences only.
- The full version is on Local (`margin_data\`, outside git) and goes to neither PK nor git.
- None of those values appears in this document or in any margin file in git.

**Operator rulings still owed (engine addendum 14):**
1. Do SENSEX 16 and 17 Dec stay in the Q1-R sample?
2. Confirm the cut-back.
3. Should the December readings be recorded as differences only? The lane already works this way.

## 5. Handover: items passing to the engine (Engine intake)

| ID | Item | When | How |
|---|---|---|---|
| TD-MG1-NEW-1 | **Which future the ELM base uses on the near future's own expiry day.** The Stage 4 rule took the expiring future on 24 and 29 Sep, 27 and 29 Oct, 23 and 26 Nov. | Readings 29 Dec (NIFTY) and 31 Dec (SENSEX), before the open | Read in Dhan: sell 1 lot of the next-weekly put, about 1 % OTM, single order, Normal, Market. Fetch that day's `nsccl.<date>.i1.zip` and run `margin_case.py nse <INDEX> <date> bod "<legs>" <dhan>`. Compare the difference with ELM on the expiring future against ELM on the next one. If it rolls, change `margin_calc.near_future` and rerun `margin_stage4.py`. Only those 6 days change; report whether any peak moved. |
| TD-MG1-NEW-2 | **NIFTY expiry-day rules not yet read from a broker** (confirmed for SENSEX only) | Tue 22 Dec, before the open | Sell a NIFTY 22 Dec put about 1 % OTM (single order), and a basket of that put + buy the 29 Dec put at the same strike. Expect about +₹20 and 0.00. |
| TD-MG1-NEW-3 | **Rules no broker figure has checked:** 3 % ELM (more than 10 % OTM), 5.25 % ELM (more than 9 months out), and Dhan's price for a put+call pair | When a replay first uses one | One pre-open Dhan reading each |
| TD-MG1-NEW-4 | **Days after 17 Dec are not downloaded; lot sizes are not verified** | Before any replay past 17 Dec | Daily `margin_fetch_nse.py` (or one curl) into `margin_data\nse\`, then `margin_parse.py`. Check the lot-size table: SENSEX is reported to move to 25 from January 2027 expiries, unverified; NIFTY is 65 from January 2026 contracts (S110-B4). |
| TD-MG1-NEW-5 | **Residuals of ₹0–53 on spreads not explained** (within tolerance) | None | Recorded, not modelled |
| TD-MG1-NEW-6 | **BSE scripts superseded** by the 17 Dec ruling (NSE file for both): `margin_probe_bse.py`, `margin_bse_console_fetch.js`, `margin_bse_refetch.py` | None | Kept in git for the record. BSE files stay on Local, unused. |

**Recording rule for the December readings:** Q1-R applies until the operator rules. PK gets broker − computed differences only; totals, prices and levels stay on Local (engine §3 of `claude/engine_to_margin_stage4_2026-12-17.md`).

**Where everything is:**
- **Git:** scripts and records in `meridian-engine:docs/research/margin/`; Stage 4 tables in `docs/research/margin/stage4/`.
- **Local:** risk files, parsed files and the full Stage 3 record in `C:\GammaEnginePython\margin_data\`. Excluded from git by `.git/info/exclude`.
- **Running the scripts:** they run from one folder holding `margin_calc.py`, `margin_parse.py`, `margin_try.py`, `margin_case.py`, `margin_stage4.py`, `test_margin_calc.py`, `test_margin_stage4.py` and `margin_selftest.py`.

## 6. Requests to other lanes

None. STREAMS §1: the margin row, if written, should read **dormant**, 18 Dec 2026.

## 7. PK delta (PK Protocol v1, P4)

knowledge_size at close: 1,727,120 / 2,000,000 (86.4 %); it was 1,767,636 before the deletes. Step reached: 7 of 7.
Commits on `meridian-engine` `main`:
- `a7df229` (PR #66): Stage 4 tables in `docs/research/margin/stage4/`, never in PK
- `71bfd4e` (PR #67): the 23 files below, squash-merged

P4 step 4 was run on Local PowerShell, `C:\GammaEnginePython`, on `main` after `git fetch`: `git ls-files --error-unmatch` printed all 23 paths, with no error. Before the commit the files were checked against the lane's sha256 list: 23 checked, 0 mismatches. The operator approved the deletes on 18 Dec 10:36 IST.

| PK path | Action | Mirror path | In git (P4 step 4) | Note |
|---|---|---|---|---|
| claude/margin/MR_MG1_close_inputs.md | ADDED, KEPT | meridian-engine:docs/research/margin/MR_MG1_close_inputs.md | yes | dormant lane: the last close inputs. Re-committed with this section. |
| claude/margin/MR_MG2_session_prompt.md | ADDED, KEPT | meridian-engine:docs/research/margin/MR_MG2_session_prompt.md | yes | dormant lane: the next session prompt |
| claude/margin/margin_probe_bse.py | DELETED | meridian-engine:docs/research/margin/margin_probe_bse.py | yes | superseded (NSE file for both, 17 Dec) |
| claude/margin/margin_bse_console_fetch.js | DELETED | meridian-engine:docs/research/margin/margin_bse_console_fetch.js | yes | superseded (NSE file for both, 17 Dec) |
| claude/margin/margin_bse_refetch.py | DELETED | meridian-engine:docs/research/margin/margin_bse_refetch.py | yes | superseded (NSE file for both, 17 Dec) |
| claude/margin/margin_probe_nse.py | DELETED | meridian-engine:docs/research/margin/margin_probe_nse.py | yes | one-off (Stage 0) |
| claude/margin/margin_inventory.py | DELETED | meridian-engine:docs/research/margin/margin_inventory.py | yes | one-off (Stage 1) |
| claude/margin/margin_try.py | DELETED | meridian-engine:docs/research/margin/margin_try.py | yes | one-off runner; `margin_case.py` imports `load`, `LOTS` from it, so run them together from git |
| claude/margin/margin_to_engine_stage3_2026-12-17.md | DELETED | meridian-engine:docs/research/margin/margin_to_engine_stage3_2026-12-17.md | yes | answered by the engine 17 Dec |
| claude/margin/margin_feasibility_2026-12-16.md | DELETED | meridian-engine:docs/research/margin/margin_feasibility_2026-12-16.md | yes | record or code finished; git is the copy |
| claude/margin/margin_build_plan_v0.1_2026-12-16.md | DELETED | meridian-engine:docs/research/margin/margin_build_plan_v0.1_2026-12-16.md | yes | record or code finished; git is the copy |
| claude/margin/margin_brief_addendum1_2026-12-16.md | DELETED | meridian-engine:docs/research/margin/margin_brief_addendum1_2026-12-16.md | yes | record or code finished; git is the copy |
| claude/margin/margin_stage1_2_record_2026-12-16.md | DELETED | meridian-engine:docs/research/margin/margin_stage1_2_record_2026-12-16.md | yes | record or code finished; git is the copy |
| claude/margin/margin_stage3_record_2026-12-16.md | DELETED | meridian-engine:docs/research/margin/margin_stage3_record_2026-12-16.md | yes | record or code finished; git is the copy |
| claude/margin/margin_stage4_result_2026-12-18.md | DELETED | meridian-engine:docs/research/margin/margin_stage4_result_2026-12-18.md | yes | record or code finished; git is the copy |
| claude/margin/margin_calc.py | DELETED | meridian-engine:docs/research/margin/margin_calc.py | yes | record or code finished; git is the copy |
| claude/margin/margin_parse.py | DELETED | meridian-engine:docs/research/margin/margin_parse.py | yes | record or code finished; git is the copy |
| claude/margin/margin_case.py | DELETED | meridian-engine:docs/research/margin/margin_case.py | yes | record or code finished; git is the copy |
| claude/margin/margin_fetch_nse.py | DELETED | meridian-engine:docs/research/margin/margin_fetch_nse.py | yes | record or code finished; git is the copy |
| claude/margin/margin_stage4.py | DELETED | meridian-engine:docs/research/margin/margin_stage4.py | yes | record or code finished; git is the copy |
| claude/margin/margin_selftest.py | DELETED | meridian-engine:docs/research/margin/margin_selftest.py | yes | record or code finished; git is the copy |
| claude/margin/test_margin_calc.py | DELETED | meridian-engine:docs/research/margin/test_margin_calc.py | yes | record or code finished; git is the copy |
| claude/margin/test_margin_stage4.py | DELETED | meridian-engine:docs/research/margin/test_margin_stage4.py | yes | record or code finished; git is the copy |

Carried (not in git, still in PK): 0.
Never in PK or git, by Q1-R: `margin_stage3_record_FULL_LOCAL_ONLY_2026-12-17.md`, on Local in `C:\GammaEnginePython\margin_data\` only.
Requests to other lanes: the engine sets the margin row in STREAMS §1 to **dormant** (18 Dec 2026), and takes TD-MG1-NEW-1…6 at intake (§5).
