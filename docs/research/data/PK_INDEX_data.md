<!-- pk: lane=data; git=meridian-engine:docs/research/data/PK_INDEX_data.md -->

# Data lane (MR-DATA): pointer (what is in project knowledge, and where everything else is)

One file, replaced in place (PK Protocol v1.2, H5). Last sweep: Sat 26 Dec 2026, checked against `origin/main` `e165061`.

Repository: `https://github.com/balannavin-cyber/meridian-engine`. Read a moved file with `git show origin/main:<path>`.

## 1. The rule

A data-lane file `claude/data/<name>` lives in git at `docs/research/data/<name>`, with the same file name. Row-by-row ledger: `docs/operational/pk_ledger/data.md`.

**Exception:** the lane's brief, `claude/MR_DATA1_brief_and_session_prompt_2026-12-24.md`, is the engine's file; git `docs/research/s110/`.

## 2. What has left project knowledge

| File | Left | Why it could go |
|---|---|---|
| `DATA1_report_to_engine_2026-12-24.md` | 26 Dec 2026 | Answered by the engine's rulings of 24 Dec (plan, section 8). Its findings are in the register; its open hand-overs are register section 4 |

Never in project knowledge, git only: the checks and their SQL, the pull, cut and load scripts, the table SQL, the G1a comparison and diagnosis, the record of question D (`DATA1_D_copied_bars_2026-12-26.md`).

## 3. Held in project knowledge now, and what lets each go

| File | Why it is held | Leaves when |
|---|---|---|
| `DATA_register.md` | Items, findings, rulings: the lane's digest (H2) | Never while the lane runs; replaced in place |
| `DATA_plan_v0.1_2026-12-24.md` | Gates, pass lines, order, the engine's rulings | Replaced in place; leaves when the last gate is ruled on |
| `DATA1_G1a_verdict_2026-12-26.md` | First gate; its 72 cells are cited by the next ones | The next PK sweep after the engine has read G2's verdict (the result stays in the register) |
| `DATA1_G2_verdict_2026-12-26.md` | Second gate; not passed, its follow-up waits for the engine | G2c is ruled on and its verdict recorded |
| `PK_INDEX_data.md` (this file) | The pointer | Never; replaced in place |
