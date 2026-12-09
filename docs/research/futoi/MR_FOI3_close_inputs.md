<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/MR_FOI3_close_inputs.md -->
# MR-FOI3 close inputs (written Wed 2026-12-09 ~10:30 IST on the operator's "EOS document"; series MR-FOI = futures OI; next session MR-FOI4)

MR-FOI3 ran from Thu 2026-11-19 to Wed 2026-12-09. It took live futures OI from a design draft to a running product with four parts:
- **The live writer `futoi-1m`:** Dhan, one read a minute.
- **The official end-of-day loader E4:** NSE/BSE UDiFF.
- **A Fyers minute backfill E5.**
- **An approved Board view SQL H2,** to be applied today after 16:00.

Figures below are from the records named in each line; nothing is restated from memory where a record exists.

## 1. State at close

| Part | State | Record |
|---|---|---|
| Live writer `futoi-1m` (`futures_oi_1m`, role `futoi_w`) | **Live**, box `ip-172-31-35-90`. Grid 09:15–15:45 plus 15:55 (392 points), or 377 on a contract's own expiry day; 2,352 rows a day (2,337 on an expiry day). Deployed tree `~/futoi-1m-code` = `1033a2e`; `.prev` = `5ad2de1`. 9 Dec 09:53: healthy, rows 234 of 234, no failed reads, peak RSS 33 MB. | `futoi_gates_record_2026-11-30.md`, `futoi_gates_record_addendum_2026-12-08.md`, `cc_prompt_futoi_g2f_grid_1545_v2.md` |
| SEBI hours (circular 15 Oct, in force 7 Dec) | Writer adapted (G2f). Engine E1 (checker to 15:45) and E2 (`data_contracts` text) done, per the engine's 9 Dec note. | `futoi_to_engine_2026-12-08.md`; `claude/engine_to_futoi_2026-12-09.md` |
| Live vs official OI | NIFTY near-month live OI drifts up 1.3–9.5 % intraday and resets to the official figure overnight; Dhan and Fyers show the same live figure, so the drift is in the exchange's live OI. Day-to-day OI comes from the official files only; the NIFTY near-month intraday direction is held back. | `futoi_close_oi_check_record_v2_2026-12-08.md` |
| E4 official end-of-day loader (`futures_oi_eod`, role `futoi_eod_w`) | **Live.** History from 2026-09-01: 66 days, 395 rows, `bad_lots` 0. Timer `futoi-eod.timer` Mon–Fri 17:15–20:00 IST; **first automatic run tonight, 9 Dec 17:15 IST**. | `futoi_e4_ddl_FINAL_2026-12-08.md`, `futoi_e4_apply_record_2026-12-08.md`, `futoi_e4_golive_record_2026-12-08.md` |
| E5 Fyers backfill (`fyers_futures_bars_1m`, role `fyers_loader`) | **Done.** Covers the 30 Oct – 27 Nov hole, the 30 Nov outages and 15:30–15:44 on the days the writer missed. Manual and laptop-only. | `futoi_e5_fyers_backfill_plan_2026-12-08.md`, `futoi_e5_load_record_2026-12-08.md` |
| H2 Board views (`v_futoi_board_minute`, `v_futoi_board_day`) | **Approved with changes; FINAL posted.** The operator applies after 16:00 IST today: P1–P3, then the forward SQL, then R1–R8. No role, grant or route until the engine builds the Board tile. | `futoi_board_view_FINAL_2026-12-09.md`; `claude/engine_review_futoi_board_view_2026-12-09.md` |
| H3 after-close gaps | **Closed as not needed** (engine, 9 Dec). The 7 Dec and 30 Nov (FEB) after-close reads stay unfilled. The 15:55 read stays in the writer until about 5 sessions of 15:45-vs-15:55 data exist. | `futoi_h3_postclose_gap_report_2026-12-09.md` |
| Designer brief | v3 is current. | `futoi_view_brief_for_designer_v3_2026-12-08.md` |

## 2. Lane commits (`meridian-engine`, branch `foi/live-ingest`, pushed; not merged to `main`)

| Commit | What |
|---|---|
| `13d5e70` | G2f grid code (15:45 and the expiry-day rule) |
| `5ad2de1` | G2f red-first log (the real one) |
| `53c64b7` | E4 loader. Its first real run failed with 42804. |
| `1033a2e` | E4 hotfix: explicit casts, and a write failure exits 2 with its SQLSTATE. **Deployed.** |

The code on `foi/live-ingest` reaches `main` only through an engine merge decision; this lane does not merge code. The records in §6 go to `main` under `docs/research/futoi/` (the PK mirror).

## 3. Rulings this session

The full list is in `rulings_mr_foi3.md` (R3-A … R3-M). Added at this close:
- **R3-H:** H2 approved with changes 1–3, apply after 16:00.
- **R3-I:** H3 closed as not needed.
- **R3-J:** the `service_role` default stays.
- **R3-K:** Fyers values are operator-only.
- **R3-L:** no Board role or grant before the tile.
- **R3-M:** day-to-day OI from official files only.

## 4. Pending at close (in order, for MR-FOI4)

1. **Today, after 15:56.** Verdict check for 9 Dec. Expect a pass with 2,352 rows.
2. **Today, after 16:00. Apply H2.** Run P1, P2 and P3, each on its own. Then run the forward SQL once, and R1–R8 each on its own. Paste the results to the engine. **Stops:** a type or spelling mismatch at P1 or P2; a missing join index at P3; R8 over 1 s.
3. **Today, after 17:15. First automatic E4 run.** `systemctl list-timers futoi-eod.timer`, the unit's journal, then in SQL: `select trade_date, symbol, count(*) from futures_oi_eod where trade_date = '2026-12-09' group by 1,2;`. Expect NIFTY 3 and SENSEX 3. Record the NSE/BSE publication times from the ledger (the timer may need tuning).
4. **About 14 Dec. 15:45 vs 15:55 comparison** (H3 report §5), once about 5 sessions exist. Engine ruling on whether to keep the 15:55 read follows. Dropping it would be its own gated writer change.
5. **Close-check record update.** Add 4 Dec (NIFTY DEC +17,491 contracts, +9.5 %; reset at 09:15 on 7 Dec) and the Fyers confirmation to the v2 record. A new versioned record, or replace in place per PK P3.2.
6. **Box commits outstanding (lane branch).** These are on the box tree `~/meridian-foi` and uncommitted: `stage0/`, `g7_mutants_x5.log` and the E4 SQL files. Commit them by explicit path (`git add -f` where `.gitignore` blocks) and push.
7. **Frozen-file check.** Confirm the hand-recomputed comments in the G2f changes: `git show 13d5e70 -- tests/test_futoi_1m.py tests/futoi/fixtures.json`.
8. **Writer cosmetic.** `rows_expected_so_far` reads None in the final verdict heartbeat. Fold this into the next gated writer change; never change it alone.
9. **Carried from earlier:** row 12 deferral; the G6a RSS cap decision.
10. **Engine-owned, not this lane:**
    - The 7 Dec empty Dhan reply at 15:30 (engine T25). Report only if it recurs, with the time and the raw reply status.
    - Folding the Fyers pull and load into the standing backfill tool.
    - The Board tile, its role, grant and route.

## 5. Things I got wrong in MR-FOI3 (so they are not repeated)

- **A bad token-check helper.** I gave a `creds.load()` one-liner that does not exist. Read the module before giving a command.
- **7 Dec empty minute.** I claimed a database skip; the verdict code showed Dhan returned empty data. Read the verdict fields before naming a cause.
- **Designer brief v1.** It called 15:40 "settled" and set a validation gate that could not be met. The G2f prompt v1 missed the expiry-day rule. The operator had to tell me to read the SEBI circular before designing. Read the governing source first.
- **The 3 Dec "post-close movement" claim** was wrong: F&O was trading to 15:40.
- **A historical E4 range ending on a Saturday** (5 Dec) missed Monday 7 Dec.
- **E5 pull with `cont_flag 1`** returned continuous series. It was caught by implausible listing dates, deleted unloaded, and the pull was fixed.
- **E4 column type guessed (`text` for a `bigint`),** causing 42804 on the first real run. Types come from the applied catalogue, never a guess.
- **H2 tests found two defects before sending:**
  - the expiring contract's 15:40 read made it look open;
  - NIFTY's ΔF against the previous official close was not held.

## 6. PK delta (PK Protocol v1, P4)

knowledge_size at open of close: 1,736,768 / 2,000,000 (86.8 %, above the 85 % prune line). Step reached: **4 of 7.** The lane records are committed on the lane branch `foi/foi3-close-docs`. P2.3 counts only `origin/main`, so no file below leaves PK on the strength of that branch alone. The merge to `main` is the engine's close step (P8). Steps 5–7 run after it.

**Deleted by the operator now (superseded; the replacement is in PK):**

| PK path | Replaced by |
|---|---|
| `claude/futoi/futoi_board_view_DRAFT_2026-12-09.md` | `futoi_board_view_FINAL_2026-12-09.md` (carries the whole SQL and a change table) |
| `claude/futoi/cc_prompt_futoi_g2f_grid_1545.md` | executed; v2 also executed |
| `claude/futoi/futoi_view_brief_for_designer_2026-12-04.md`, `…_v2_2026-12-04.md` | `…_v3_2026-12-08.md` |
| `claude/futoi/futoi_close_oi_check_record_2026-12-04.md` | `…_v2_2026-12-08.md` |

**On the lane branch, to delete from PK after the merge to `main`** (check with `git ls-files --error-unmatch` on `main`):
`MR_FOI2_close_inputs.md`, `MR_FOI3_session_prompt.md`, `futoi_live_ingest_and_display_design_DRAFT_2026-11-19.md`, `futoi_e4_eod_loader_design_DRAFT_2026-12-08.md`, `futoi_e4_golive_record_2026-12-08.md`, `futoi_e5_load_record_2026-12-08.md`, `futoi_gap_register_2026-12-08.md`, `futoi_to_engine_2026-12-08.md`.

**Not yet in git, still in PK (carried):** the older FOI files not listed above, including the executed CC prompts (`cc_prompt_futoi_*`), `futoi_stage1_writer_and_table_DRAFT`, the 2026-11-18/19 validation and atlas summaries, `MR_FOI1_close_inputs`, `MR_FOI1/2_session_prompt`, the 2026-11-29 DDL and review records, the E4 DDL/apply records, the E5 plan, the gates records and the H3 report. I did not read them all this session, so I did not copy them. Clearing them is the first job of MR-FOI4 (P4 steps 2–5).

**PK files at the MR-FOI3 close (kept):** `MR_FOI3_close_inputs.md`, `MR_FOI4_session_prompt.md`, `rulings_mr_foi3.md`, `futoi_board_view_FINAL_2026-12-09.md`, `futoi_view_brief_for_designer_v3_2026-12-08.md`, `futoi_close_oi_check_record_v2_2026-12-08.md`, `futoi_h3_postclose_gap_report_2026-12-09.md`.

Requests to other lanes (also for STREAMS.md §3): the engine merges `foi/foi3-close-docs` to `main` at its close, per P8.

## 7. Binding rules (carry unchanged)

- **Research discipline.** Operator-only first. Pre-registration before the first outcome query, one look, nothing altered after test data is seen.
- **Rule 0.** A check must be able to fail for the reason it names. Units on every figure; denominators on every count.
- **Secrets.** No secrets in chat, repo or logs. Rule 19: never print `.env` or a script that sources it. Token checks print only the HTTP status and `tokenValidity`.
- **SQL.** Claude never runs SQL on production; each query goes to the operator in its own block.
- **CC sessions.** Never root CC in `~/meridian-engine`; one CC session per tree. Every python run under `( ulimit -v 700000; … )`. No build or test 08:30–15:45 IST Mon–Fri. CC never edits `.gitignore`, `sql/` or engine-owned files, and stages by explicit path. At a CC permission screen the operator answers with a bare number.
- **Commands.** Every command is labelled with the box and shell.
- **Naming.** Never name the reference product ("the parity target"). Do not build on the ICT signal stream.
- **Session conduct.** Session close is when the operator says so; no reminders. Never mention sleep or rest; never suggest pausing.
- **PK.** Files go in `claude/futoi/` only; new files carry the P2.2 header; executed prompts leave PK at the close. The operator deletes PK files; for revisions, write a new versioned name and list the superseded file.
