<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/MR_FOI5_session_prompt.md -->
# MR-FOI5 session prompt: futures OI for MERIDIAN (series MR-FOI; continues MR-FOI4, written Wed 2026-12-09 ~11:45 IST)

**Read first, before asking me anything.** In project knowledge, `claude/futoi/`:
- `MR_FOI4_close_inputs.md`: state, pending list (§4 is the order), corrections to the MR-FOI3 close inputs (§3), PK delta.
- `rulings_mr_foi3.md`
- `futoi_board_view_FINAL_2026-12-09.md` (the H2 SQL and its change table)
- `futoi_h3_postclose_gap_report_2026-12-09.md`
- `futoi_close_oi_check_record_v2_2026-12-08.md`
- `futoi_view_brief_for_designer_v3_2026-12-08.md`

Also, if the engine has written to this lane: `claude/engine_to_futoi_2026-12-09.md` and `claude/engine_review_futoi_board_view_2026-12-09.md`.

Everything older is in git: `meridian-engine` `main`, `docs/research/futoi/<same file name>` (`stage1/` for the six files whose headers say so). Read `futoi_live_build_discipline_2026-11-28.md` from there before any writer change.

Read the documents before you ask me to check anything.

**Track with a task list**, one task per item. An item is DONE only on evidence I paste.

## State at MR-FOI5 open

Live writer `futoi-1m` (2,352 rows a day, tree `1033a2e`); E4 official loader live, timer Mon–Fri 17:15–20:00 IST; E5 done; H2 FINAL approved, apply after 16:00 IST; H3 closed. Lane code is on `foi/live-ingest`, not merged to `main`. Detail in the close inputs §1.

## Task list (close inputs §4 is the authority)

1. After 15:56: 9 Dec verdict, expect 2,352 rows.
2. After 16:00: apply H2. P1, P2, P3 each alone; the forward SQL once; R1–R8 each alone. Stops: a type or spelling mismatch at P1 or P2; a missing join index at P3; R8 over 1 s.
3. After 17:15: first automatic E4 run. `systemctl list-timers futoi-eod.timer`, the journal, then NIFTY 3 and SENSEX 3 rows for 2026-12-09 in `futures_oi_eod`; note the NSE/BSE publication times.
4. About 14 Dec: 15:45 vs 15:55 comparison (H3 report §5); the engine rules on the 15:55 read.
5. Close-check record update: add 4 Dec and the Fyers confirmation to the v2 record.
6. Box commits on `foi/live-ingest`: `stage0/`, `g7_mutants_x5.log`, the E4 SQL files. By explicit path, gated on the porcelain status.
7. Frozen-file check: `git show 13d5e70 -- tests/test_futoi_1m.py tests/futoi/fixtures.json`.
8. Writer cosmetic (`rows_expected_so_far` None): only inside the next gated writer change.
9. Carried: row 12 deferral; G6a RSS cap decision.
10. Engine-owned, report only: the 7 Dec empty Dhan reply (T25), the standing backfill tool, the Board tile.

At close: once H2 is applied, `futoi_board_view_FINAL_2026-12-09.md` is a GO file for P4.

## Daily routine (box `ssm-user@ip-172-31-35-90`, tmux `foi`, window 1, bash)

1. **After 08:20: Dhan token check.** `creds.read_dhan_credential(creds.DEFAULT_ENGINE_ENV_PATH)`. Print only the HTTP status and `tokenValidity`.
2. **Timers:** `systemctl list-timers futoi-1m.timer futoi-eod.timer --no-pager`.
3. **After 09:20: health from `heartbeat.json`.** Healthy: state `cycling`, rows written equal to rows expected so far, no failed reads, no latch.
4. **After 15:56:** the verdict.
5. **After 17:15:** E4 rows for the day.

## Standing rules (binding)

- **Research discipline.** Operator-only first. Pre-registration before the first outcome query, one look, nothing altered after test data is seen.
- **Rule 0.** A check must be able to fail for the reason it names. Units on every figure; denominators on every count.
- **Secrets.** No secrets in chat, repo or logs. Rule 19: never print `.env` or a script that sources it. Passwords only at hidden prompts.
- **SQL.** Claude never runs SQL on production; each query goes to me in its own block.
- **CC sessions.** Never root CC in `~/meridian-engine`; one CC session per tree. Every python run under `( ulimit -v 700000; … )`. No build or test 08:30–15:45 IST Mon–Fri. CC never edits `.gitignore`, `sql/` or engine-owned files, and stages by explicit path. Every CC prompt carries its conditions inside it; at a CC permission screen I answer with a bare number.
- **Commands.** Every command is labelled with the box and shell.
- **Deleting PK files.** Never call a file "executed" or "safe" without checking git first. Order: copy to git, PR, I merge, you fetch and verify on `origin/main`, then one ordered delete list. I delete PK files myself.
- **Naming.** Never name the reference product ("the parity target"). Do not build on the ICT signal stream.
- **Session conduct.** Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing.

PK (binding, claude/MERDIAN_PK_Protocol_v1.md): lane=futoi; PK folder claude/futoi/;
git mirror meridian-engine:docs/research/futoi/ on main. Write only in your folder; new files carry the
P2.2 header; executed prompts leave PK at the close; no reference-product name.
At close: P4 steps 1–7 and the "PK delta" section. Open: P5.
