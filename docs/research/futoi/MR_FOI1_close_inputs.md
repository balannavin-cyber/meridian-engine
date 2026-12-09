# MR-FOI1 close inputs (written Tue 2026-11-17 ~14:15 IST on the operator's "EOS document"; series MR-FOI = futures OI dimension; next session MR-FOI2)

The series name MR-FOI is the advisor's working label; the operator may rename it. Read with: `claude/futoi/futoi_M1_M2_prereg_2026-11-17.md` (DRAFT, binding once hashed), `claude/futoi/cc_prompt_futoi_m1_m2.md`, `claude/parity_eval/05_hedgewall_updates_2026-11-15_synthesis.md` (where the futures question started), `MERDIAN_Data_Inventory.md`, `claude/P4_charm_sign_prereg_2026-10-10.md` (the convention M2 follows), `claude/MR_OFL8_close_inputs.md` (tape lane; shares the box and the triangulation). MR-FOI1 ran Mon 2026-11-16 to Tue 2026-11-17 ~14:15 IST. Figures below were pasted by the operator or computed from files he attached; where I did not see a result the line says so.

**No ADR, TD, AR or ENH ID was minted. No engine code changed. No commit or push was made. The roadmap line for Stage 4 (S99-D) is still not applied.**

## 1. State at close

- **Vendor purchase (about ₹40K): not needed.** Fyers Prime (about ₹499/month, live since 2026-11-17) supplies the same futures series and the missing chain history. Evidence in section 2.
- **Two operator-only tables created and loaded in MERIDIAN's Supabase** (RLS on; one policy each, for role `fyers_loader`; nothing granted to `anon`, `marketview_ro`, `merdian_ro` or retail roles):

| table | rows | span | grain | primary key |
|---|---|---|---|---|
| `public.fyers_futures_bars_1m` | 795,544 | 2025-01-31 → 2026-10-29 | 1-min, monthly contracts, 38 contracts (19 NIFTY, 19 SENSEX) | `underlying, expiry_date, ts` |
| `public.fyers_chain_bars_3m` | 3,039,415 | 2026-06-01 09:15 IST → 2026-08-28 15:27 IST | 3-min, full chain, nearest expiry, 28 expiries (14 + 14) | `underlying, expiry_date, strike, option_type, ts` |

  Both: `ts` is the **true UTC bar start**; columns `open, high, low, close, volume, oi, source` (`'fyers_expired'`). Counts verified by SQL after load.
- **Role `fyers_loader`** (login; `select, insert` on the two tables only; policy `loader_rw`). Its password is not recorded anywhere. Connection: session pooler, user `fyers_loader.<project-ref>`. The `postgres` password was **not** reset.
- **Chain history is now continuous** from 2026-03-16: HOCS (to 2026-06-03) + `fyers_chain_bars_3m` + OCS (from 2026-08-24).
- **Stage 1 (price × OI classes → 30-min continuation), design period: NOT MET on both indices.** Section 3. Its holdout (2026-04-01 onward) is sealed and unread.
- **M1 + M2 pre-registration drafted, not accepted, not hashed, not run.** Operator runs it after 15:40 IST (section 5).
- **Weekly updater / live futures ingest: dropped by the operator for now** ("forget the weekly updater"). Advisor view on record: weekly batch after Tuesday expiry is enough for research; a live ingest only after an edge check passes.
- **Local working folder `C:\fyers_test`** (not a repo; nothing committed): scripts `fyers_audit1.py`, `fyers_audit2.py`, `fyers_probe_sensex_sep.py`, `fyers_pull_futures.py`, `fyers_compare_futures.py`, `fyers_pull_chain.py`, `fyers_validate_chain.py`, `fyers_load_tables.py`, `check_dups.py`, `stage1_design.py`; outputs `fyers_audit_out\`, `fyers_futures_out\` (`fut_NIFTY_1m.csv` 438,226 rows, `fut_SENSEX_1m.csv` 377,725 rows, `fut_summary.txt`, `compare_futures.txt`), `fyers_chain_out\` (28 `.csv.gz`, `chain_summary.txt`, `validate_chain.txt`), `stage1_design_report.txt`, `vendor_fut_all.csv`, `chain_overlap.json`. **These scripts have no git home.**

## 2. Evidence (what was measured)

**Fyers expired-F&O API.** `expiry_dates` (≤ 366 days per call), `history_underlying_symbols`, `fno_historical_data` (≤ 100 days per call at minute resolutions; `include_oi`; resolution 3 accepted). Prime limits about 500 calls/min. Login is a daily browser step (auth code pasted from the redirect). Non-trading app on the dashboard, redirect `https://127.0.0.1/`.

**Futures, Fyers vs vendor `hist_future_bars_1m` (2025-04-01 → 2026-03-30, 15:29 close):**
- NIFTY: vendor `contract_series` 1/2/3 = 1st/2nd/3rd expiry; the expiring contract stays series 1 through expiry day. OI identical on **247/247** (series 1), **246/247**, **242/247** sessions; worst OI difference 0.82 %. Close exact on 222 / 232 / 229 of 247; max gap 3.8 / 3.9 / 15.3 points. Vendor `expiry_date` is NULL on every row.
- SENSEX: vendor data is `contract_series` 0 only, 101 sessions, duplicate bar timestamps on **101/101** sessions (several contracts mixed). **Unusable.** Fyers has 19 clean monthly contracts. Far-month SENSEX minutes are sparse (thin market). Vendor SENSEX futures OI at close is in the low thousands.
- Fyers lists spurious weekly-style SENSEX "futures" for Apr-Aug 2025 (18,066 rows); the loader keeps monthly symbols only.
- Live contracts (NOV/DEC/JAN, both indices) return 7-column candles from the regular history API through 2026-11-17 10:51. **Not checked: that the OI column is non-null on live contracts.**

**Chain backfill (3-min, full chain, nearest expiry, 2026-06-01 → 08-28):** 11,839 calls, 0 errors, 0 null OI. Only traded minutes come back: about 40 % of NIFTY contracts and 65 % of SENSEX returned bars. Fourteen contracts on the two monthly-coincident expiries (NIFTY 06-30, SENSEX 06-25) are listed twice under the same symbol; 7,370 duplicate rows carried identical data and loaded once.

**Chain validation against own captures (HOCS 2026-06-02/03, OCS 2026-08-26/27, snapshots at 10:00 and 14:00 IST; 3,953 rows):**
- Price: snapshot ltp inside the containing 3-min bar on 99.71 % (HOCS NIFTY, n 348), 100 % (HOCS SENSEX, n 113), 99.84 % (OCS NIFTY, n 608), 100 % (OCS SENSEX, n 806).
- Coverage: OCS strikes with OI > 0 that have a Fyers bar that session: 89.5 % NIFTY, 95.4 % SENSEX; **share of total OI covered 100.0 %**, top-20 OI strikes 100 %.
- Chain-wide OI (Fyers last completed bar vs OCS, 4 snapshots per index): total OI median difference 0.137 % NIFTY / 0.005 % SENSEX (max 0.294 % / 0.123 %); put/call OI ratio max difference 0.244 % / 0.030 %; largest-OI call and put strike identical 4/4 on both.
- Use rule: OI as of T = the **last completed** bar (the bar containing T matches only about 26 %); carry last known OI forward for untraded minutes.
- Limits: 4 OCS snapshots per index on two days; June-July OI is validated by extension, not directly. HOCS carries no OI.

**Earlier phases (same session):** phase 1 coverage (NIFTY pass; SENSEX 2026-09-24 listed only under monthly `26SEP` names, workable); phase 2 HOCS ltp vs Fyers 1-min on 2,100 NIFTY snapshots: 99.57 % in range, 0 missing.

**Post-close bars.** Bars starting 15:30-15:39 IST appear from late July 2026 (chain: first seen on days 07-29 onward NIFTY, 07-31 onward SENSEX; futures: contracts `26AUG` onward end 15:39). **Dropped from both tables (2,341 futures bars at load; chain bars at pull). Content not examined.**

**Schema reads.** `historical_index_futures_1m` has `open_interest`, `ltp`, `volume`, `basis`, `expiry_date`. `index_futures_snapshots` has no OI column (`futures_price`, `basis`, `raw` jsonb). **Not read: whether `open_interest` is populated, and what `raw` holds** (two SQL reads given, not run; section 5).

## 3. Stage 1 result (design period 2025-04-01 → 2026-03-31; `stage1_design.py`, local CSVs)

Spec: near contract, 15-min ΔP × ΔOI classes, eligibility at 0.5 × trailing 20-session slot median, last 6 sessions before futures expiry excluded, outcome 30-min return, day-clustered bootstrap (10,000).

| | NIFTY | SENSEX |
|---|---|---|
| sessions used | 155 | 154 |
| S = long build-up − short build-up | −0.35 bp | −1.51 bp |
| one-sided 95 % lower bound | −2.08 bp | −3.14 bp |
| rule 8a | NOT MET | NOT MET |
| half-split S (Apr-Sep / Oct-Mar) | +1.79 / −1.71 bp | −1.53 / −1.95 bp |

Class n: NIFTY 482 / 576 / 403 / 329; SENSEX 463 / 587 / 448 / 373 (LB / SB / SC / LU). The same code on synthetic noise (4 seeds) gave hit rates 49.9-51.6 %. The spec was written in chat, never hashed or committed. `τ_econ` was never set. **Operator's judgement: the test was too basic.** It stands as a null on one reading and is not to be re-mined on the design period without a new pre-registration.

**Operator rules given for this lane:** new additions are operator-only first and edge-checked before subscriber release; no minimum-sample cutoff, every cell reported with n (advisor's condition, not yet ruled: an underpowered cell cannot satisfy a release gate); triangulate chain, futures OI and tape however small the sample (three-way only from tape confirmatory days, 2026-11-05 onward).

## 4. The thesis carried forward (advisor's, untested)

Each exposure layer is a predicted hedge demand; the side **s** that holds and hedges is not in the chain (P2: REGIME-DEPENDENT). Futures are where s can be observed. Five tests, in order:

1. **M1** hedge ratio at weekly option expiry (drafted).
2. **M2** basis response to spot, scaled by net ÷ gross γ (drafted).
3. Retention |ΔOI| ÷ volume as the test of whether a move into a wall or pin is sponsored.
4. SENSEX γ hedged in NIFTY futures (previewed descriptively inside M1).
5. ∂Δ/∂σ and ∂Δ/∂t flows against the futures path (links to P4).
6. Cheaper: intraday signatures regressed on `participant_oi_daily` to nowcast participant flow.

Tests 3-6 are worth specifying only if M1 or M2 shows the mechanism.

## 5. Owed, in order

**Operator, after 15:40 IST (earliest today):**
1. Read `futoi_M1_M2_prereg_2026-11-17.md`; change anything before it is committed. Commit it to `docs/research/futoi/` from Local, push, and pull on the box (Rule 24).
2. Run `cc_prompt_futoi_m1_m2.md` on the production box in `~/meridian-cc` (start command and prompt are in that file). Paste the first 40 lines of the result doc, or `STOPPED.md` if a control failed.

**Advisor, on the result:**
3. Read the verdicts against the pre-registration; no reinterpretation. If the mechanism shows: specify tests 3 and 4 under their own pre-registration. If not: say so and record what the futures dimension can still be (participant positioning only).

**Reads owed (Supabase SQL editor, read-only):**
4. Is `historical_index_futures_1m.open_interest` populated, and by what writer, through which date:
```sql
select date_trunc('month', ts) as m, symbol, count(*) as n, count(open_interest) as n_oi,
       count(distinct expiry_date) as n_expiry, min(ts) as lo, max(ts) as hi
from historical_index_futures_1m group by 1, 2 order by 1, 2;
```
5. What `index_futures_snapshots.raw` carries:
```sql
select ts, symbol, contract_symbol, expiry_date, raw from index_futures_snapshots order by ts desc limit 3;
```

**Decisions owed from the operator:**
6. Accept or rename the series (MR-FOI). Accept the release-gate condition in section 3.
7. Git home for the `C:\fyers_test` scripts and for the two table DDLs (`sql/`), or leave them outside the repo.
8. The S99-D roadmap line for Stage 4 (text in `05_..._synthesis.md` §6): apply or keep held.
9. Futures data past 2026-10-29 and chain past 2026-08-28 in the Fyers tables: no refresh is scheduled. NIFTY's November monthly expiry is expected **Mon 2026-11-23** (11-24 is an exchange holiday per the tape lane); to be confirmed from the Fyers expiry list. I wrote "Tue 24 Nov" in chat on 11-17; that was wrong.

**Not examined (carry):** 15:30-15:39 bars; Fyers `include_greeks` against OCS `iv`; SENSEX phase-2 against HOCS; chain backfill for Apr-May 2026 at 3-min (HOCS covers it at 5-min); a second expiry per day.

## 6. Engine items from the morning of 2026-11-17 (outside this lane; for the engine stream)

- 09:05 IST alerts (compute-contracts WARNING, orchestrator CRITICAL exit 1): cause was an invalid Dhan token (401 / 808, DH-901) → `ingest_option_chain_local.py` TOKEN_EXPIRED → shadow runner `S98_CYCLE_WAIT` exit 1. Fixed by `python3 pull_token_from_supabase.py` on AWS (token written by `local_token_refresh` at 03:42:48 UTC); ingests SUCCESS from 03:45 UTC.
- **Open:** AWS `refresh_dhan_token.py` fails with "Invalid TOTP" (undated `cron.log` lines; clock sync or secret not checked). The operator said on 11-17 that everything appears to be working; I saw no evidence of a fix. **Open:** whether the RECOVERED alert arrived.
- Parked from earlier: the retail-lane drop reply (drafted, not confirmed sent; engine owes E1, E3, E10, then E9 daily 08:20 login); the Breeze overlap fallback test (unrun).

## 7. Things I got wrong in MR-FOI1 (so they are not repeated)

- I assumed HOCS covered Apr-Oct 2026 (it ends early June) and that the live chain was ATM ± N (it is full chain, about 235 strikes). Measure coverage and width before designing on them.
- I wrote SQL against `bar_ts` on HOCS from conflicting docs; the column is `ts`. I selected ATM strikes without `ltp > 0`.
- My vendor comparison query grouped three series into one row and assumed `expiry_date` was populated (it is NULL). The SQL editor's 100-row cap truncated two exports before I wrapped results in `jsonb_agg`.
- A regex range (`[+-Z]`) truncated fractional seconds; a weekly symbol had a wrong digit; the compare script shipped once without the `jsonb_agg` unwrap.
- I estimated 6.2M chain rows; 3.05M came back, because only traded minutes are returned.
- I led with a context-free price × OI test before thinking through the hedging mechanism. The operator called it. Start from the mechanism and the existing rulings (P1, P1c, P2, P4), then pick the test.
- I gave "Tue 24 Nov" for NIFTY's monthly expiry without checking the holiday.

## 8. Binding rules (carry unchanged)

- Operator-only first; edge-checked before subscriber release. Pre-registration before the first outcome query; a sealed holdout is not read early. Rule 0: a check must be able to fail for the reason it names; computed expected values; units on every figure.
- No secrets in chat, repo or logs. The engine stream owns grants and authors SQL; the operator applies it. `merdian_ro` through `bin/roq.sh` for reads on the box; never root CC in `~/meridian-engine`; one CC session per tree; no box runs 08:30-15:40 IST Mon-Fri; every run under an explicit `ulimit -v`; CC in the plain SSM shell, not tmux.
- Never name the reference product in artifacts; say "the parity target". Do not build on the ICT signal stream.
- Every CC step carries the start command and the exact prompt. Each SQL query in its own block. Read project docs before asking the operator to check anything. Session close is when the operator says so; no reminders. Never mention sleep or rest; never suggest pausing or ending.
- Doc protocol for this series: `claude/futoi/MR_FOIn_close_inputs.md`, `MR_FOIn_session_prompt.md`, plus pre-registrations and CC prompts in the same folder; update, do not duplicate.
