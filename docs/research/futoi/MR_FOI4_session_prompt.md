<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/MR_FOI4_session_prompt.md -->
# MR-FOI4 session prompt: futures OI for MERIDIAN (series MR-FOI; continues MR-FOI3, written Wed 2026-12-09 ~10:30 IST)

**Read first, before asking me anything.** These are in project knowledge, `claude/futoi/`:
- `MR_FOI3_close_inputs.md`: state, the pending list (§4 is the order), and the PK delta.
- `rulings_mr_foi3.md`.
- `futoi_board_view_FINAL_2026-12-09.md`.
- `futoi_h3_postclose_gap_report_2026-12-09.md`.
- `futoi_close_oi_check_record_v2_2026-12-08.md`.
- `futoi_view_brief_for_designer_v3_2026-12-08.md`.
- `futoi_live_build_discipline_2026-11-28.md`.

Every older FOI record is in git, at `meridian-engine` `main` `docs/research/futoi/<same file name>`.

Read the documents before you ask me to check anything.

**Track with a task list**, one task per item. An item is DONE only on evidence I paste.

## State at MR-FOI4 open (detail in the close inputs §1)

- **Live writer `futoi-1m`** (`futures_oi_1m`): live, 392-point grid (377 on an expiry day), 2,352 rows a day. Box tree `~/futoi-1m-code` = `1033a2e`.
- **E4 official end-of-day loader** (`futures_oi_eod`): live from 2026-09-01, timer Mon–Fri 17:15–20:00 IST.
- **E5 Fyers backfill:** done; manual, laptop-only.
- **H2 Board views:** FINAL approved. Applied by the operator on 9 Dec after 16:00, if the close inputs or a later record say so; otherwise apply first.
- **H3:** closed as not needed. The 15:55 read stays pending the 5-session comparison.

## Daily routine (box `ssm-user@ip-172-31-35-90`, tmux `foi`, window 1, bash)

1. **After 08:20: Dhan token check.** Use `creds.read_dhan_credential(creds.DEFAULT_ENGINE_ENV_PATH)`. Print only the HTTP status and `tokenValidity`.
2. **Timers:** `systemctl list-timers futoi-1m.timer futoi-eod.timer --no-pager`.
3. **After 09:20: health from `heartbeat.json`.** Healthy means: state `cycling`, rows written equal to rows expected so far, no failed reads, no latch.
4. **After 15:56:** the verdict.
5. **After 17:15:** E4 rows for the day.

## Order of work

Follow close inputs §4: the H2 apply and read-backs if not done; the first E4 timer run; the 15:45-vs-15:55 comparison around 14 Dec; the close-check record update; the box commits; the frozen-file check.

## Standing rules (binding)

- **Research discipline.** Operator-only first. Pre-registration before the first outcome query, one look, nothing altered after test data is seen.
- **Rule 0.** A check must be able to fail for the reason it names. Units on every figure; denominators on every count.
- **Secrets.** No secrets in chat, repo or logs. Rule 19: never print `.env` or a script that sources it. Passwords only at hidden prompts.
- **SQL.** Claude never runs SQL on production; each query goes to me in its own block.
- **CC sessions.** Never root CC in `~/meridian-engine`; one CC session per tree. Every python run under `( ulimit -v 700000; … )`. No build or test 08:30–15:45 IST Mon–Fri. CC never edits `.gitignore`, `sql/` or engine-owned files, and stages by explicit path. Every CC prompt carries its conditions inside it; at a CC permission screen I answer with a bare number.
- **Commands.** Every command is labelled with the box and shell.
- **Naming.** Never name the reference product ("the parity target"). Do not build on the ICT signal stream.
- **Session conduct.** Session close is when I say so; do not remind me. Never mention sleep or rest; never suggest pausing.

PK (binding, claude/MERDIAN_PK_Protocol_v1.md): lane=futoi; PK folder claude/futoi/;
git mirror meridian-engine:docs/research/futoi/ on main. Write only in your folder; new files carry the
P2.2 header; executed prompts leave PK at the close; no reference-product name.
At close: P4 steps 1–7 and the "PK delta" section. Open: P5.
