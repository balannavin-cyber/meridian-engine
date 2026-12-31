<!-- pk: lane=data; git=meridian-engine:docs/research/data/PK_INDEX_data.md -->

# Data lane (MR-DATA): pointer (what is in project knowledge, and where everything else is)

One file, replaced in place (PK Protocol v1.2, H5). Last sweep: Mon 28 Dec 2026, checked against `origin/main` `20ff619`.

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

Never in project knowledge, git only: the checks and their SQL, the pull, cut and load scripts, the table SQL, the G1a comparison and diagnosis, the record of question D (`DATA1_D_copied_bars_2026-12-26.md`).

## 3. Held in project knowledge now, and what lets each go

| File | Why it is held | Leaves when |
|---|---|---|
| `DATA_register.md` | Items, findings, rulings: the lane's digest (H2) | Never while the lane runs; replaced in place |
| `DATA_plan_v0.1_2026-12-24.md` | Gates, pass lines, order, the engine's rulings | Replaced in place; leaves when the last gate is ruled on |
| `DATA1_G2c_verdict_2026-12-26.md` | The gate behind the accepted walls and OI change; its form is reused for SENSEX | SENSEX's own test is written and cites it from git |
| `DATA1_G3_verdict_2026-12-26.md` | Gamma gate; formula half passed; own solve passed on three groups of four; the vendor's forward is the cause of the sign gap | Net gamma is ruled on (N1, N2) |
| `DATA1_G1b_verdict_2026-12-26.md` | The older vendor against Fyers; NIFTY failed on two cells, SENSEX passed; the six lost contracts | G1c, the new NIFTY gate, is ruled on |
| `DATA1_G5_verdict_2026-12-26.md` | Volatility gate, NIFTY; its form is reused for SENSEX | Ruled on, and SENSEX's own test cites it from git |
| `DATA1_net_verdict_2026-12-27.md` | Net gamma, DEX and the forward; the forward failed on own quotes; its diagnosis | Ruled on 28 Dec; leaves when the first month is built and cites it from git |
| `DATA1_G1c_verdict_2026-12-28.md` | The older vendor against Fyers, the new NIFTY gate; the question of leads; accepted 28 Dec | The older year's first month is built and cites it from git |
| `DATA1_SP1_verdict_2026-12-28.md` | The older year's spot source, passed | Ruled on, and the first month is built |
| `DATA1_step5_proposal_2026-12-28.md` | The first month's build: series, labels, checks, limits | The month is accepted and its record holds them |
| `DATA1_step5_build_report_2026-12-28.md` | The first month's build: checks, coverage, limits, the load | The month is accepted and later work cites it from git |
| `DATA1_W1_verdict_2026-12-28.md` | The walls on our own window, passed; its three limits | The month is accepted and its record cites it from git |
| `DATA1_step5_build_report_2025-09_2026-12-28.md` | The second month's build: checks, coverage, the load | The month is accepted and later work cites it from git |
| `DATA1_remaining_months_2026-12-29.md` | The four weeks to pull, the order of the months, three special cases | Its last month is built |
| `DATA1_five_months_report_2026-12-30.md` | Five months built and loaded: checks, coverage, two things to know | Later work cites it from git |
| `DATA1_last_five_months_report_2026-12-31.md` | The last five months built: checks, the three special cases, DX-18 over the whole year; not loaded | The months are accepted and later work cites it from git |
| `PK_INDEX_data.md` (this file) | The pointer | Never; replaced in place |
