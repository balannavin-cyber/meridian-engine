<!-- pk: lane=data; git=meridian-engine:docs/research/data/PK_INDEX_data.md -->

# Data lane (MR-DATA): pointer (what is in project knowledge, and where everything else is)

One file, replaced in place (PK Protocol v1.2, H5). Last sweep: Thu 31 Dec 2026, checked against `origin/main` `81e8f15`; carried out 31 Dec, 06:45 IST, on the engine's and the operator's word, after a comparison with git.

Repository: `https://github.com/balannavin-cyber/meridian-engine`. Read a moved file with `git show origin/main:<path>`.

## 1. The rule

A data-lane file `claude/data/<name>` lives in git at `docs/research/data/<name>`, with the same file name. Row-by-row ledger: `docs/operational/pk_ledger/data.md`.

**Exception:** the lane's brief, `claude/MR_DATA1_brief_and_session_prompt_2026-12-24.md`, is the engine's file; git `docs/research/s110/`.

## 2. What has left project knowledge

| File | Left | Why it could go |
|---|---|---|
| `DATA1_report_to_engine_2026-12-24.md` | 26 Dec 2026 | Answered by the engine's rulings of 24 Dec (plan, section 8). Its findings are in the register; its open hand-overs are register section 4 |
| `DATA1_G1a_verdict_2026-12-26.md` | 26 Dec 2026 | Ruled on by the engine; result in the register; its 72 cells are also in `DATA1_G1a_recheck_NIFTY.sql` and `_SENSEX.sql` |
| `DATA1_G2_verdict_2026-12-26.md` | 26 Dec 2026 | Ruled on; its two failures and their causes are findings NEW-10 and NEW-11 in the register; G2c followed it up and is accepted |
| `DATA1_G1b_verdict_2026-12-26.md` | 31 Dec 2026 | G1c, its successor for NIFTY, is ruled on; SENSEX passed; the lost contracts are finding NEW-15 |
| `DATA1_G3_verdict_2026-12-26.md` | 31 Dec 2026 | Net gamma is ruled on; result in DX-06, causes in NEW-13 and NEW-14 |
| `DATA1_net_verdict_2026-12-27.md` | 31 Dec 2026 | Ruled on; the older year is built on it; DX-05, DX-06, NEW-16 |
| `DATA1_G1c_verdict_2026-12-28.md` | 31 Dec 2026 | Accepted; DX-13, NEW-17 |
| `DATA1_SP1_verdict_2026-12-28.md` | 31 Dec 2026 | Accepted; DX-13, NEW-18; plan |
| `DATA1_step5_proposal_2026-12-28.md` | 31 Dec 2026 | The year is built; its labels are now in register section 6 |
| `DATA1_step5_build_report_2026-12-28.md`, `DATA1_step5_build_report_2025-09_2026-12-28.md` | 31 Dec 2026 | Accepted; limits in register section 5, the months in section 6 |
| `DATA1_W1_verdict_2026-12-28.md` | 31 Dec 2026 | Accepted; its limits are L5 and plan section 19.1, its open item DX-17 |
| `DATA1_remaining_months_2026-12-29.md` | 31 Dec 2026 | Its last month is loaded |

The reports on the last ten months (`DATA1_five_months_report_2026-12-30.md`, `DATA1_last_five_months_report_2026-12-31.md`) and the September proposal were never put in project knowledge; an earlier version of this pointer listed them by mistake or in advance. They are in git.

Never in project knowledge, git only: DX-18's test, output and verdict (its result is in the register, limit L4); SENSEX's page `DATA1_SENSEX_step4_2026-12-31.md`, which carries step 4's gates, results and state; the checks and their SQL, the pull, cut and load scripts, the table SQL, the G1a comparison and diagnosis, the record of question D (`DATA1_D_copied_bars_2026-12-26.md`).

## 3. Held in project knowledge now, and what lets each go

| File | Why it is held | Leaves when |
|---|---|---|
| `DATA_register.md` | Items, findings, rulings; section 5, the limits on use; section 6, what the table holds and its labels. The lane's digest (H2) | Never while the lane runs; replaced in place |
| `DATA_plan_v0.1_2026-12-24.md` | Gates, pass lines, order, the engine's rulings | Replaced in place; leaves when the last gate is ruled on |
| `DATA1_G2c_verdict_2026-12-26.md` | The gate behind the accepted walls and OI change; its form is reused for SENSEX | SENSEX's own test is written and cites it from git |
| `DATA1_G5_verdict_2026-12-26.md` | Volatility gate, NIFTY; its form is reused for SENSEX | SENSEX's own test is written and cites it from git |
| `PK_INDEX_data.md` (this file) | The pointer | Never; replaced in place |
