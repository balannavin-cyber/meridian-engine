# Engine intake I-001 (drafted Sat 2026-11-21 from the engine-lane chat; revised 09:55 IST after doc-close Phase 1 and 1b)

**Status: DRAFT for operator ruling.** Nothing here is filed until the operator approves it and the engine doc-close applies it in git. Every ID slot is `PROPOSED-ID` (ADR-027 D7); IDs are allocated at apply time. Next-free in git at `e4ef1b8` (Phase 1): **ADR-033, ENH-149, AR §D.60**; TDs are session-scoped.

**Cut-off.** Each lane's last *closed* session: OFL8, MR-S12 (+ MR-S13 interim progress note, engine-touching lines only), FOI2, PIN1; plus the engine-lane docs to 2026-11-21. OFL9, MR-S13, PIN2 are in session; their items come in I-002 through their own close inputs.

**Sources read:** `MR_OFL7_close_inputs.md`, `MR_OFL8_close_inputs.md`, `rulings_s105_tape_w.md`, `futoi/MR_FOI1_close_inputs.md`, `futoi/MR_FOI2_close_inputs.md`, `retail/MR_S11_close_inputs.md`, `retail/MR_S12_close_inputs.md`, `retail/MR_S13_progress_2026-11-18.md`, `pin/MR_PIN1_close_inputs.md`, `pin/ruling_D5a_reopen_2026-11-20.md`, `pin/gamma_rate_sensitivity_result_2026-11-20.md`, `engine_e1_e3_e10_deploy_and_first_live_drop_2026-11-21.md`, project `CURRENT.md`; git `_docclose_phase1.txt`, `_docclose_phase1b.txt` (wt-docclose, `e4ef1b8`). **Not read:** MR-OFL1–6, MR-S1–10 (engine items before 11-04 assumed taken by the S103/S104 closes; not verified).

Labels: **EVIDENCED**, **VERIFY** (read given), **DECIDE** (operator choice), **RESOLVED** (a VERIFY row settled by a read, with the read).

---

## 0. What git already holds, and the unclosed stretch

**Git S105 is closed** (`eba1193`, merged `7c64e7d`; CLAUDE.md v1.77, reference v83, TD-S105-NEW-1…7, AR §D.59, `rulings_s105.md` 14 lines). Its content is the tape scoring/recorder work of 2026-11-04→05 (TDs: CRLF/SHA256SUMS, `run_offline.sh` not run, `tape_minute_oi` timeout, `n_subscribed` 186 vs 148, timer NEXT blank).

**The engine-lane chat kept the name "S105" from 11-05 to 11-15 and closed without git access.** The project `CURRENT.md` and `session_log.md` describe that stretch; git does not. Then the engine lane worked 11-18→11-21 (pin basis note, greeks study draft, E1/E3/E10 plan, build, deploy, first live drop). **None of 11-05→11-21 is in the git registers.**

| # | Item | Label |
|---|---|---|
| 0.1 | Git CURRENT.md line 17, session_log S105 entry and `_s105_addendum.scope` say origin/main = `be197b3` "unchanged"; origin/main is `e4ef1b8` (7 commits later: `7c64e7d`, `ae2b10a`, `9107c79`, `79efb0b`, `8fde9df`, `ba505cf`, `e4ef1b8`). True at the S105 close; stale now. Git CURRENT NEXT item 5 (merge `ops/s105-close`) is done; `tape/scoring-v04` merged (`79efb0b`). | EVIDENCED |
| 0.2 | The project copies of `CURRENT.md` and `session_log.md` are not the git copies (different S105 text). After Phase 2 the git copies replace them in the project. | EVIDENCED |
| 0.3 | **Label for the unclosed stretch 11-05→11-21.** Proposed: close it as **S106 (engine lane)**, its block saying "includes the 11-05→11-15 work done under the S105 name in chat". Session IDs stay monotonic; "S105" keeps meaning the git close. | DECIDE |
| 0.4 | Engine-lane docs that exist **only in the project** and need a git home (proposed `docs/research/s106/`): `rulings_s105_tape_w.md`, `S105_live_reads_2026-11-04.md`, `engine_request_tape_2b_2026-11-14.md`, `engine_answer_tape_2b_2026-11-14.md`, `engine_request_one_login_2026-11-14.md`, `engine_answer_one_login_2026-11-14.md`, `engine_note_tape_pin_anchor_2026-11-07.md`, `engine_note_parity_target_observed_2026-11-12.md` (rename, E2), `engine_note_pin_basis_and_vendor_greeks_2026-11-18.md`, `engine_study_vendor_greeks_convention_DRAFT_2026-11-19.md`, `engine_e1_e3_e10_plan_review_2026-11-20.md`, `cc_prompt_engine_one_login_e1_e3_e10.md`, `engine_e1_e3_e10_deploy_and_first_live_drop_2026-11-21.md`, `parity_eval/05_…_synthesis.md` (rename), `parity_eval/06_parity_target_posts_2026-11-15_to_17.md`, `parity_eval/03_findings.md` (F6 addendum), this intake, `STREAMS.md`, the v5.1 draft. Phase 1 F8: none of the `tape_w`/one-login/engine-answer/request names are tracked. | EVIDENCED; route DECIDE |

## A. Schema, roles and grants (System Map §B, Data Inventory, TD)

Phase 1 F9: `fyers` = 0 and `tape_live` = 0 in **both** the System Map and the Data Inventory.

| # | Source | Fact | Target | Label |
|---|---|---|---|---|
| A1 | FOI1 §1 | New tables `fyers_futures_bars_1m` (795,544 rows, 2025-01-31 → 2026-10-29, 1-min, 38 monthly contracts, PK `underlying, expiry_date, ts`) and `fyers_chain_bars_3m` (3,039,415 rows, 2026-06-01 → 08-28, 3-min, nearest expiry, full chain). `ts` true UTC. RLS on. Loaded from `C:\fyers_test` scripts with no git home. FOI2 §2 also names `fyers_chain_bars_1m`. | System Map §B; Data Inventory; `sql/` DDL (owed) | EVIDENCED; `fyers_chain_bars_1m` count VERIFY |
| A2 | FOI1 §1, FOI2 §5.5 | Role `fyers_loader` (login; SELECT, INSERT on the Fyers tables; policy `loader_rw`; `rolconfig` null — read 11-21). Password exposed in chat in MR-FOI1; rotation owed. | TD (security, S1); System Map roles | EVIDENCED |
| A3 | PIN1 §3 | `SELECT` on `fyers_futures_bars_1m` granted to `merdian_ro` + policy `ro_select_merdian` (operator, 2026-11-20); still in place. Changes TD-S81-NEW-3's expected state. | TD-S81-NEW-3 status footer; keep/undo | EVIDENCED; DECIDE |
| A4 | `rulings_s105_tape_w.md` | Role `tape_w` and grants on the four `tape_live_*` tables; register items: `tape_live_events` has no PK; `tape_live_cycle` carries two unique rules. | System Map roles + §B (four tables); 2 TDs | EVIDENCED |
| A5 | OFL7 §1 vs project CURRENT | **RESOLVED 2026-11-21:** `pg_policies` returns 10 rows for `tape_w` (S/I/U on cycle, events, wall; I on label). Applied. `rolconfig` `statement_timeout=15s`, `idle_in_transaction_session_timeout=10s`. The project CURRENT line "NOT APPLIED" is stale; OFL7 was right. Login (password step, V2/V3/V5) still owed (X3). | System Map roles | RESOLVED |
| A6 | `rulings_s105_tape_w.md` R-2 | **RESOLVED 2026-11-21:** `merdian_ro` `rolconfig` = `default_transaction_read_only=on`. R-2 applied. | TD-S81-NEW-3 expected state | RESOLVED |

## B. Data facts and defects (TD, Assumption Register, CLAUDE.md data-gotcha line)

| # | Source | Fact | Target | Label |
|---|---|---|---|---|
| B1 | FOI2 §2 | `historical_index_futures_1m.open_interest` null on every row. Cause: `archive_market_tape_history.py:153` reads OI from `index_futures_snapshots`, whose writer (`capture_index_futures_snapshot_local.py:370-390`) stores none. | TD (S2); System Map §B notes | EVIDENCED |
| B2 | FOI1 §2, PIN1 §2 | `hist_future_bars_1m`: `expiry_date` NULL on every row; NIFTY series 1/2/3 = 1st/2nd/3rd expiry; SENSEX series 0 only, duplicate bar timestamps on 101/101 sessions → unusable; SENSEX missing 7 of 12 sampled days; one unexplained 05-06 expiry row. | TD (S3); Data Inventory | EVIDENCED |
| B3 | PIN1 §2 | Clocks: Fyers `ts` = true UTC, bar at :00; `hist_*` = IST clock labelled +00:00 at :59; alignment offset 0. | CLAUDE.md data-gotcha line | EVIDENCED |
| B4 | PIN1 Part A | **Compute treats a blank gamma leg as zero** (one blank leg per strike); every downstream gamma figure affected. | TD (S1); fix scoped by PIN | EVIDENCED |
| B5 | PIN1 Part B; `gamma_rate_sensitivity_result_2026-11-20.md` | Own-solved `hist_option_greeks_1m` usable with one gamma per strike (OTM leg); call/put gamma ratio FAIL (NIFTY 5/12, SENSEX 6/12 days in band; misses 5.7–21.8 %). Futures-implied rate instead of flat 6.5 %: NIFTY 5 → 5 of 12 (FAIL), SENSEX 7 → 9 of 12 (FAIL, one short); replication gate exact (max \|Δγ/γ\| 4.4e-16). **The flat rate is not the main cause for NIFTY.** Untested causes: bar closes vs mids (non-synchronous legs), no intraday decay, calendar-day T. | AR row: "flat r = 6.5 % explains the call/put gamma gap" → REFUTED (NIFTY), not shown (SENSEX); cause OPEN. Production gamma scoping inherits it | EVIDENCED |
| B6 | PIN1 §5.8 | `backfill_basis_context.py` timezone contradiction (docstring/DDL vs `IST_SHIFT = 0`); `expected_writes` floor-of-1 (`compute_gamma_metrics_local.py:582`); Rule 25 md5 instability across PG 17. | 3 TDs (S3) | stated by the lane |
| B7 | FOI1 §1 | Post-close bars 15:30–15:39 IST from late July 2026; dropped at load; not examined. | Data Inventory note | EVIDENCED (existence) |

## C. Research verdicts bearing on engine assumptions (AR, Experiment Compendium)

| # | Source | Verdict | Target | Label |
|---|---|---|---|---|
| C1 | PIN1 §1 | Pin proof Stage 1: six of six FAIL. Netted-gamma pin = gross-gamma strike on 15–36 % of runs; pin strike negative gamma on 21–47 %. Nothing for the Board. | AR row "the Board pin marks the dominant-gamma strike" → REFUTED (Stage 1). Cross-lane X1 | EVIDENCED |
| C2 | FOI1 §3 | Futures Stage 1 (price × OI classes → 30-min): NOT MET both indices; spec never hashed. | Compendium; AR row | EVIDENCED |
| C3 | FOI2 §1 | M1 NOT DETECTED; M2 NOT OBSERVED; C1 NOT CONFIRMED (underpowered vs −20 bp). Holdout 2026-04..08 spent. | Compendium; AR rows; holdout note | EVIDENCED |
| C4 | `ruling_D5a_reopen_2026-11-20.md` §6 | D-5a re-opened for the pin look-back only. | ENH-125: dated pointer; `pressure_leg_decline_S89.md`: dated pointer | EVIDENCED |
| C5 | project CURRENT NEXT 1, FOI2 | S99-D tracker line for the futures OI build-up class never applied; FOI has since tested it null. | Tracker (`docs/registers/agentic_layer_roadmap_S90.md`, v2.21) | DECIDE |

## D. Hosts, crons, tokens (Deployment Topology, System Map §D)

| # | Source | Fact | Target | Label |
|---|---|---|---|---|
| D1 | E1 deploy doc | E1/E3/E10 live at `e4ef1b8`: `dhan_drop.py`, `bin/dhan_login.sh` (300 s stamp `logs/dhan_login_attempt.stamp`). E9 crontab `50 2 * * 1-5` → `50 2 * * *`. First live drop 2026-11-21 08:20 IST; retail `feed_adopted` 28 s later. | Topology §7; System Map §A; §5 token flow | EVIDENCED |
| D2 | E1 deploy doc | Engine `.env` gains `MERIDIAN_RETAIL_DROP_KEY/KNOWN_HOSTS/HOST`; `.env` and three backups 644/664 → 600; older `.env.bak_*`/`.env.save*` kept. | Topology §8; TD (modes closed on evidence) | EVIDENCED; DECIDE (delete old backups) |
| D3 | learnings; Phase 1 7(e) | Dhan mint is 08:20 IST (S100-G); Topology still says 08:35. | Topology fix | EVIDENCED |
| D4 | OFL7/8 §1 | Production box: `tape-live.service` (user `tapelive`, `/etc/tape-live/`, `CPUQuota=100%`, `Nice=10`, `MemoryMax=734003200`), timer installed not enabled, Phase B `56bf055`. R8-J owed. | Topology; System Map §D | EVIDENCED |
| D5 | MR-S11/12 | Retail box `i-0246c770d9d55685f`, ap-south-1, t4g.medium, EIP 16.4.29.153, Paid plan; hosts `tape-runner.timer` 08:50 IST, drop inbox, gateways. MALPHA EIP 16.192.223.197 since 11-16. | Topology §1 | EVIDENCED |
| D6 | MALPHA crontab read 2026-11-21 | **RESOLVED:** one line, `45 0 * * 1-5` (06:15 IST Mon–Fri): if `.env` changed in the last 300 min, ssh `ssm-user@172.31.35.90` with **`StrictHostKeyChecking=no`**, write `ZERODHA_ACCESS_TOKEN` to `/tmp/ztoken` on the engine box, `sed` it into `~/meridian-engine/.env`, remove the file; log `logs/token_sync_YYYYMM.log`. **Contradicts** the memory/overview line "the engine hop is manual". | Topology §5/§7 (fix); **TD (security, S2): host-key checking off; token passes through `/tmp` on the engine box; `.env` edited in place by `sed`** | RESOLVED; new TD |
| D7 | FOI1 §2 | Fyers is a new data source (Fyers Prime, daily browser login, loaders with no git home). Rule 10: ADR mandatory for a new infrastructure dependency. | ADR-033 now, or research-only until a live ingest | DECIDE |
| D8 | FOI1 §6, E1 doc | AWS `refresh_dhan_token.py` "Invalid TOTP" (11-17); 11-21 shows `DHAN TOKEN REFRESH SUCCESS`; RECOVERED alert unknown. | TD close-on-evidence after the 11-22 run | VERIFY |
| D9 | E1 doc | `main` protected; admin push bypassed it. | branch protection ruling | DECIDE |
| D10 | OFL7 §2.8 | Box role still `AmazonS3FullAccess`; bucket-scoped policy owed. | TD (security) | EVIDENCED |

## E. Board and docs hygiene

| # | Source | Fact | Target | Label |
|---|---|---|---|---|
| E1 | MR-S11 §4, FOI2 §5.4 | Marketview stale after a hidden tab returns; Lovable fix drafted; sent? unknown. | TD (S3) | VERIFY |
| E2 | preferences; Phase 1 F11 | Reference-product name in file names: **git** has one (`docs/registers/MERDIAN_Parity_Target_Spec.md`); the **project** has three (that, `parity_eval/05_parity_target_updates_2026-11-15_synthesis.md`, `engine_note_parity_target_observed_2026-11-12.md`). | `git mv` + referrers; project renames at upload | EVIDENCED |
| E3 | S104 prune audit | v5 DRAFT header stale. | v5.1 | EVIDENCED |
| E4 | S104 prune audit; Phase 1 7(d) | `post_parity_candidates` A/B ENH ids — Phase 1 7(d) output not yet read by the advisor. | read the line in `_docclose_phase1.txt` §7(d) | VERIFY |
| E5 | TD-S79 | Rule 12 upload list omits ADRs, System Map, Topology, AR, Decision Index. | v5.1 Rule 3 | EVIDENCED |
| E6 | Phase 1 F3, F4 | ADR-013 and ADR-027 have no file in `docs/decisions/` (027 is a DRAFT in `docs/research/s85_rag/`); ADR-010 has two files. `merdian_reference.json` `change_log` frozen at S91; S92–S105 in `_sNN_addendum` keys. | Decision Index note; v5.1: the reference file's update form (addendum key per session) written down | EVIDENCED |

---

## Counts

A 6 (2 RESOLVED), B 7, C 5, D 10 (1 RESOLVED, 1 new TD), E 6, §0 4. VERIFY open 4 (A1 sub-count, D8, E1, E4). DECIDE 8 (0.3, 0.4 route, A3, C5, D2, D7, D9, branch). New TDs proposed ≈ 15. AR rows 5–6. ENH edits 1. ADR 0 or 1 (ADR-033).

## Apply order (engine doc-close Phase 2, `doc-close` skill order, in `~/wt-docclose` only)

1. Operator rules the DECIDE rows and v5.1.
2. ADR-033 (if D7 ruled) → Decision Index.
3. TDs: engine-origin as `TD-S106-NEW-n`; lane-origin under v5.1 Rule 14 prefixes (`TD-FOI1-NEW-n`, `TD-PIN1-NEW-n`, `TD-OFL7-NEW-n`).
4. AR §D.60 (C1–C3, B5, D6).
5. Enhancement Register (C4).
6. System Map, Topology, Data Inventory (A, D).
7. CURRENT.md roll (S104 → history verbatim, byte-equal), S106 block (0.1, 0.3); session_log; tracker (C5); `merdian_reference.json` `_s106_addendum`; CLAUDE.md v1.78 (B3 line, footer).
8. Engine docs of 0.4 committed under `docs/research/s106/`; FOI result folder copied from `~/meridian-cc` and committed (no git command in `~/meridian-cc`).
9. Commit by explicit path, push branch, operator merges, three-way sha; project re-upload of the git registers.
10. Each row here gets `taken: <ID / file §>`; this file moves to `docs/registers/intake/I001.md`.
