<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/MR_OFL9_close_inputs.md -->
# MR-OFL9 close inputs (written Tue 2026-11-24 ~08:40 IST on the operator's "close / EOS document"; series MR-OFL; next session MR-OFL10)

Read with: `rulings_mr_ofl9.md` (R8-J, R8-K, R8-L as ruled, plus the instance and CC decisions), `rulings_mr_ofl8.md` and `rulings_mr_ofl8_addendum_2026-11-15.md` (R8-A..R8-I), `2b_writer_plan.md` (section 12 is the path to the first live 2b day; section 5 is calibration), `tape_stage_2b_build_gate_record_2026-11-15.md`, `tape_r8g_live_day_record_2026-11-16.md`, `rulings_s105_tape_w.md`, `tape_preregistration_v0.4.md` (binding), `MERDIAN_Deployment_Topology.md`. MR-OFL9 ran Mon 2026-11-16 ~19:00 IST to Tue 2026-11-24 ~08:40 IST. Figures below were pasted by the operator or reported by CC; where I did not see a result, the line says so. Files and sections not listed here were not changed.

## 1. State at close

- **Code:** the 2b writer, the Stage C fix, the install note and the 2b unit template are committed as `d1f9ba243a4c1882ea72f28d42ed93249887bec1` on `tape/live-l2`. CC reported the push to `tape-staging`. I did not see an engine `origin` push result: OFL10 runs `git ls-remote` on both remotes before relying on it. Not on `main`.
- **Box suite at `d1f9ba2`** (production box, Python 3.10): exit 0, 35/35 guards, 194/194 x5 plus 1 skipped, 9:53:39.
- **Box code for the gate:** `/opt/tape-live/d1f9ba243a4c1882ea72f28d42ed93249887bec1` (`git archive` of the listed `merdian_compute`/`services` paths, a `CODE_SHA` file, root-owned). The old 2a code `/opt/tape-live/56bf0558...` remains.
- **Installed unit is still the 2a unit** (`/etc/systemd/system/tape-live.service`): loads only `/etc/tape-live/tape-live.env`, `MemoryMax` 700M, code `56bf0558`. The 2b template (`docs/tape/L2_live_runner_2b.service.template`: both env files, `--db-write`, `--rss-cap-mb 800`, `MemoryMax=900M`, `MemorySwapMax=0`, `CPUQuota=100%`, `Nice=10`) is **not installed**: installing it would let a Wed-Fri manual start write live rows.
- **`/etc/tape-live/`:** `tape-live.env` (600 tapelive), `tape-w.env` (600 tapelive, 169 bytes, `TAPE_LIVE_W_DSN=` with pooler user `tape_w.<ref>`, created 06:18 IST by `tape_w_password.py`, which refuses a re-run), leftover `tape-live.service.88912ef`. The engine's three scripts are staged in `/tmp/x3/` (harmless).
- **Box evidence (all PASS, pasted by the operator):** `cli live --check` (write side, both env files) `CHECK PASS (environment, code sha, database role)` 4.847 s (run-u41); `cli db-literal-check` `LITERAL CHECK PASS (16 cases)` 7.214 s (run-u42); login proof `PASS tape_w login ok | tape_w | 15s | 10s | 2 | 2026-11-24 | 17.6`; E-1 `PASS A ... 42501` and `PASS B ... too many connections for role (53300)`.
- **Database evidence (engine project `kilmcowcikwdhvdxwofi`):** V1 role attributes with limits (statement timeout 15 s, idle-in-transaction 10 s, connection limit 2, valid until 2027-12-10 16:00 IST); V2 10 rows; V3 4 rows; V4 10 `tape_w` policies; Read 1: 0 triggers, 0 FKs, 18 policy rows (10 `tape_w` + 8 reader); Read 2: `as_of` comment NULL on all four tables; V5 all lines PASS (T1, T2, T3, T3b, T4, T5, 15 T6), rolled back; four ZTEST counts 0; E-6 comments applied and read back (four rows). The engine's first "expected" lines for V2/V3 were written from memory and wrong; the engine accepted that and issued `x3_sql_pack_v2.md`.
- **Production box memory:** t3.small, 1,910 MB, no swap, Python 3.10.12, clock UTC. After the operator killed the stray `claude --resume` (pid 960, 460 MB) and the tmux session: used 238 MB, available 1,474 MB. No resize (operator, this session).
- **Reminders:** two scheduled tasks were set from OFL9 (`send_later`): Wed 2026-11-25 08:40 IST (`trig_01Dk11oMCJqsKM4aBedSjTfr`) and Sat 2026-11-28 07:30 IST (`trig_019soaEhUujUmLMfL2kEAuzq`). They deliver into the OFL9 chat. **They may not reach OFL10.** OFL10 lists triggers at open and re-sets them in its own chat, or the operator runs the dates from section 2 below.
- **Mon 2026-11-23 file-only live day:** no record written in OFL9. The box files hold the figures. OFL10 writes `tape_live_day_record_2026-11-23.md` from them.

## 2. Owed, in order

**Box (production, `ssm-user@ip-172-31-35-90`, bash; no box analysis 08:30-15:40 IST Mon-Fri):**
1. **Wed 2026-11-25, 08:50-09:20 IST:** start the 2a unit (file only; no database write; no 2b run). Pre-checks: `systemctl is-active tape-live.service` = `inactive`, `/var/lib/tape-live/KILL` absent, available memory above 1,200 MB. Start per install note section 9. PASS: active, heartbeat `cycling` or `waiting`, errors 0.
2. **Sat 2026-11-28, calibration** (plan section 5; R8-A, R8-E): re-dated 2026-11-06 at N=500, `CPUQuota=100%`, `MemoryMax=900M`. Before: free memory, service inactive, no latch file, 28/11 and 29/11 not special exchange sessions (the retail box timer list showed only 2026-11-08), 0 rows for 2026-11-28 in all four `tape_live_*` tables, `pg_stat_statements` BEFORE read (`x3_sql_pack_v2.md`). Run (detached `systemd-run`, unit `tape-live-cal-20261128`, both `EnvironmentFile`, `-E TAPE_LIVE_TEST_REDATE=2026-11-06`, `MemoryMax=900M`, `MemorySwapMax=0`, `CPUQuota=100%`, `Nice=10`, `OOMScoreAdjust=500`, `ProtectSystem=strict`, `ReadWritePaths=/var/lib/tape-live`, `RemainAfterExit=yes`; `cli live --day 2026-11-06 --out /var/lib/tape-live/cal_20261128 --source s3 --chain psql --clock sim --start 08:50 --db-write --db-batch-rows 500 --test-redate-today --rss-cap-mb 800`). Re-check the exact command against the box state the operator pastes before giving it. After: `live_metrics.csv` write columns, `N = floor(2.5 s / max s_per_row)` clamped to [100, 2000], `pg_stat_statements` AFTER read, cleanup SQL (date 2026-11-28), then the gate run at N, then cleanup again.
3. **Sun 2026-11-29:** spare for the gate run and cleanup; everything cleaned before Monday.
4. **Mon 2026-11-30, first live 2b day (earliest):** install the 2b unit before 08:30 (the install note has no 2b install, `--check` or `db-literal-check` steps: give the commands from the template and the plan), `cli live --check`, manual start 08:50-09:20 IST under R8-D and R8-I.

**Gate bounds (R8-C, unchanged):** every statement at most 5 s; largest re-emit at most 30 s over the 4 tables (R8-L adds: the 11,893-row 14:15 re-emit at most 20.4 s); lag + `wall_s` at most 240 s; 0 missed grid points; 0 write errors. Not loosened after a run. **The 14:35 SENSEX `subscriptions` rebuild (about 139-156 s offline) is the stress cycle for the 240 s bound** and stays an open risk with no ruling.

**Cleanup SQL (pack v2):** deletes `trading_day = <date>` from the four tables; refuses weekdays, refuses while any `tape_w` session is connected, refuses if another day's row count changes. Edit the date per gate date. Rows are visible to readers until cleaned (policies `merdian_ro_select` and `tape_ro_select`, `qual=true`, on all four tables).

**Engine stream / operator:**
- E-4 contract INSERTs (writer-start day).
- Engine confirmation that the offline path stores `''` in `tape_live_label.reason` and `tape_live_events.side` (NOT NULL columns; the writer renders `''`). A CC prompt on Local when wanted.
- `ddl.py:81` comment change held to a commit after the first live 2b day (a doc commit moves the code pin).
- Install note section 11 gap (no 2b install, `--check` or `db-literal-check` steps): fix after the first live 2b day.
- Carried from OFL8, not touched in OFL9: live-vs-offline equality 11-12; Lovable `/tape` update (R6-H); R-D stage 2; R-H; `.gitattributes`; operator merge to `main`; the livealgoorderflow review (two answers owed).

## 3. Platform findings (from the engine's reads; engine-owned, see section 4)

PUBLIC grants by `supabase_admin`: `cron.job` (r), `cron.job_run_details` (r, d), `extensions.pg_stat_statements` and `_info` (r), `net._http_response` and `net.http_request_queue` (arwdDxtm), net sequence (rwU), `net` schema USAGE. `net` tables have RLS off; `cron` tables RLS on. `postgres` is admin of `tape_w` (grantor `supabase_admin`, admin t, inherit f, set f). Postgres 17.6.

## 4. Engine intake (for the next engine doc-close; v5.1 Rule 13)

Only changes to engine-owned facts. Labels: EVIDENCED / VERIFY / DECIDE.

| # | Fact | Engine object | Target register | Proposed ID | Label | Evidence |
|---|---|---|---|---|---|---|
| 1 | PUBLIC has read on `cron.job` and `cron.job_run_details` (plus delete on the latter), read on `pg_stat_statements`, and `arwdDxtm` on `net._http_response` and `net.http_request_queue`; `net` tables have RLS off | Supabase engine project | Assumption Register / CASE | PROPOSED-ID | EVIDENCED | engine privilege read, section 3 |
| 2 | Whether revoking those PUBLIC grants survives platform upgrades is not known | same | Assumption Register | PROPOSED-ID | VERIFY (read after a revoke on a non-production project, or ask the vendor) | none yet |
| 3 | `tape_w`: statement timeout 15 s, idle-in-transaction 10 s, connection limit 2, valid until 2027-12-10 16:00 IST; 10 policies; `postgres` is admin with inherit f, set f | `tape_w` role | System Map / Topology / Data Inventory | PROPOSED-ID | EVIDENCED | V1-V4, login proof |
| 4 | Read policies `merdian_ro_select` and `tape_ro_select` (`qual=true`) on all four `tape_live_*` tables: test rows are readable until cleanup | `tape_live_*` tables | Data Inventory | PROPOSED-ID | EVIDENCED | Read 1 |
| 5 | `tape_live_label.reason` and `tape_live_events.side` are NOT NULL; live writer renders `''` | `tape_live_*` DDL | Data Inventory | PROPOSED-ID | VERIFY (offline stores `''`: engine read) | writer code |
| 6 | `as_of` column comments applied on the four tables (E-6) | `tape_live_*` | Data Inventory | PROPOSED-ID | EVIDENCED | E-6 read-back |
| 7 | Production box has no swap; 1,910 MB; stray `claude` processes took 460 MB; 2b unit `MemoryMax=900M` (R8-J) | production box | Topology | PROPOSED-ID | EVIDENCED | `ps`, `free -m` pasted |

TD candidates under the lane prefix (all VERIFY unless noted; IDs allocated by the operator's approval of these close inputs): **TD-OFL9-NEW-1** NUL byte crash on Python 3.10; **-2** the 35 guards use 631 MB RSS against `ulimit -v 700000`; **-3** the `_*.py` pattern in `.gitignore` swallows `services/tape_live/__init__.py`; **-4** `--rss-cap-mb` default; **-5** a `TypeError` at line 3452 (file named in CC's report, not retained here); **-6** the live-2b-stop header comment counts a wrong number of items; **-7** install note section 11 has no 2b install or check steps; **-8** `ddl.py:81` comment.

Blocks another lane? No. Git: OFL records held (PK delta below); code committed at `d1f9ba2`.

## 5. PK delta (PK Protocol v1, P4)

knowledge_size at close start: 1,706,735 / 2,000,000 (85.3 %, above the 85 % prune line). After the three added files: 1,716,524 / 2,000,000 (85.8 %, `project_info`; each new path appears once, no duplicate paths). Still above the 85 % prune line: the deletions in the table clear it once git copies exist; none is made in OFL9.   **Step reached: 2 of 7**, plus the three new files below.

The lane's git copies are not made: steps 3-6 need the OFL records exported byte for byte from PK to the Local worktree, and the check at step 4 runs there. Neither is possible from this chat. The deletion list below stays until the check passes. **The sorting below is my recommendation; the operator can change it before OFL10 deletes anything.**

| PK path | Action | Mirror path (`meridian-engine:docs/research/tape/`) | In git (step 4) | Note |
|---|---|---|---|---|
| `claude/ofl/MR_OFL9_close_inputs.md`, `claude/ofl/rulings_mr_ofl9.md`, `claude/ofl/MR_OFL10_session_prompt.md` | ADDED | same file names | no | in git at OFL10 open (export from the output files) |
| `claude/rulings_mr_ofl8.md`, `rulings_mr_ofl8_addendum_2026-11-15.md`, `tape_preregistration_v0.4.md`, `tape_live_flow_vs_book_spec_v0.3.md`, `2b_writer_plan.md`, `rulings_s105_tape_w.md`, `tape_stage_2b_build_gate_record_2026-11-15.md`, `tape_r8g_live_day_record_2026-11-16.md` | KEPT (Tier C), to move to `claude/ofl/` | same file names | no | the move to `claude/ofl/` (v5.1 Rule 16, STREAMS R6) clears at OFL10, once git copies exist |
| `claude/MR_OFL1`..`MR_OFL8` close inputs and session prompts, `MR_OFL9_session_prompt.md`, `rulings_mr_ofl2/4/5/5_addendum/6/7_q1_r6h`, `MR_OFL1_t0_1_afternoon_run_list.md` | GO after git | same file names | no | CARRIED |
| `claude/cc_prompt_tape_*` (t0_raw_runner, t0_1_watchdog_muhurat, t1a_offline_processor, t1b, t1_db, scoring, scoring_v04, exploration, live_l0, live_ts_width, live_rebuild_scope, live_2b_writer), `lovable_prompt_tape_flow_vs_book`, `lovable_prompt_tape_pin_anchor` | GO after git (executed prompts, P3.6) | same file names | no | CARRIED |
| `claude/tape_preregistration_v0.1/v0.2/v0.3`, `tape_design_v0.1`, `tape_live_flow_vs_book_spec_v0.1/v0.2`, `tape_T0_state_2026-11-01`, `tape_T1a_g3_result_2026-11-02`, `tape_band_history_2026-11-06`, `tape_phase_b_gate_record_2026-11-13`, `tape_stage_2a_record_2026-11-12`, `Q1_upsert_gate_plan`, `engine_note_tape_pin_anchor_2026-11-07` | GO after git (superseded or read by no open session) | same file names | no | CARRIED |

Carried (not in git, still in PK): all rows above except the three added. Reason: git export and the step 4 check run on Local. Clears at: OFL10. The OFL10 prompt gives the first steps. `anon_*`, `muhurat_*` and other engine-root files are not OFL files and are not touched.
Requests to other lanes (also in STREAMS.md section 3): none.

## 6. Things I got wrong in MR-OFL9 (so they are not repeated)

- I left a literal `N` in `sed -n 'N,+45p' ...dbwrite.py`; the sed failed (corrected to `152,200p`).
- I wrote that the writer renders empty values as NULL in `label.reason` and `events.side`; they are NOT NULL and the writer renders `''`.
- The operator asked a question about the project `abwxlurhbbzixhwdgdne`: it is the retail sandbox; tape SQL goes to `kilmcowcikwdhvdxwofi`. Every SQL command now carries the project link.
- I expected `git status --short` to be empty after the commit; `?? _l2_logs/` (the untracked evidence-log folder) is expected.
- The operator ran the step-5 `--check` before `tape-w.env` existed (`Finished with result: resources`, CPU 0): nothing had run; I explained it as the missing `EnvironmentFile`.
- The operator pasted an `ALTER ROLE` verifier line in chat: a verifier, not the password; keep such output in the terminal.
- The engine's V2/V3 expected lines were from memory and wrong (see section 1).

## 7. Binding rules (carry unchanged)

- **Security first.** No secrets in chat, repo, `/tmp` or logs. No `service_role` on the tape box. The engine stream owns write grants and authors the SQL; the operator applies it; nothing is applied without approval. Rule 19: never `cat`, `grep` or `bash -x` an env file. No component reads the database with the anon key. Never approve "don't ask again" for `TAPE_RULE23_OVERRIDE_R1`.
- Rule 0 (a check must be able to fail for the reason it names; computed expected values; units on every figure). Rule 21 (`Tee-Object`, not `*>`). Rule 23 (no production-box test or build 08:30-15:40 Mon-Fri IST; Local uses `TAPE_RULE23_OVERRIDE_R1=1`). Rule 24 (code reaches the box only by pushed commit).
- DONE only on PASS evidence pasted by the operator. Commands in full, labelled by box and shell (Local = PowerShell, `C:\wt-tape-live`; retail = `ubuntu@ip-172-31-30-166` in tmux `tape`; production = `ssm-user@ip-172-31-35-90`, reached by AWS Console > EC2 > Connect > Session Manager, instance `i-0878c118835386ec2`); box clocks are UTC. If a Session Manager tab prints nothing, open a new tab.
- CC: plan on Opus, STOP, build on Sonnet; the operator pastes permission screens and the advisor answers with the bare option number; never "don't ask again", never auto or accept-edits mode; commit only on the operator's word by explicit path; push only `tape/*` on his word; `C:\tape_data` read-only; one heavy job at a time; 1,200 MB free-memory floor on Local. Every CC prompt says how to open CC: PowerShell `Set-Location C:\wt-tape-live; claude -c`, footer must show manual mode.
- Never give commands for the retail MR-S4/S5 side. Pre-registration discipline: no tape-vs-outcome analysis before the one scoring run.
- Read project docs before asking the operator to check anything. Session close is when the operator says so; no reminders. Never mention sleep or rest; never suggest pausing or ending.
