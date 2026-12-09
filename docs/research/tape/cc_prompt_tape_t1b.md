# CC prompt — T1b: cycle aggregator + tape event candidates + merged chain events (offline, Local), Tue 2026-11-03

Paste into the Claude Code session already open in `C:\wt-tape-a` (PowerShell, Windows, Python 3.12, engine worktree on branch `tape/t1b` at `a1636b9`).

---

You are building phase **T1b** of the MERIDIAN tape layer (`claude/tape_design_v0.1.md` is not in this repo; the relevant parts are restated here). T1a (`services/tape_offline/process_day.py`, engine `main` `a1636b9`) turns a day of raw segments into `tape_minute.csv` and a G3 report; it has run on live day 1 (2026-11-02, G3 PASS) and will run on day 2 tonight. T1b consumes `tape_minute.csv` and produces the **5-minute cycle table**, **tape event candidates**, and — from a separate chain export — **merged chain events**. All offline, on this Windows machine, read-only inputs, deterministic outputs. Model routing: plan on Opus, then `/model` Sonnet to build. **Do not `/clear` between plan and build**; write the plan to a file and continue in the same session.

**Scope line (binding).** Worktree `C:\wt-tape-a`, branch `tape/t1b` (already created from `main` `a1636b9`). Remotes on this clone: `origin` = `meridian-engine` (the operator merges to `main` himself; **you never push to `origin`**), `tape-staging` = `balannavin-cyber/meridian-tape-staging` (push **only** `tape/*` branches, only there). No `git push --force`. Never commit `.env` or `.claude/settings.json`; add files by explicit path. No network from your own code except the one export script in §1.4, which **you write but never run** — the operator runs it. No S3, no Dhan, no production box, no retail box, no runner. Nothing you write is imported by `services/tape_runner/` or shipped by `install.sh` (guard). Standard library only, Windows-safe (explicit UTF-8, `newline="\n"`, `pathlib`, no `resource`/`fcntl`/`ulimit`).

**Pre-registration discipline (v0.2, sha256 `71950f92eb1313f2e58a40772c8671a2beefce220d5222213d39e8a80dfa4800`, binding).** Until the scoring SQL is hashed, **no code in this phase joins tape rows with chain rows** (`gex_strike_snapshots` or its export), spot outcomes, or computes agreement, lead time, coverage or range-by-group. T1b therefore has two independent halves — a tape-only half and a chain-only half — and **the join is deferred to the scoring SQL**. Concretely: the pre-registration's T1 WALL_HIT / T2 RUNNERUP_CONC / T3 WALL_THIN are defined *at the wall / runner-up strike*, which is chain state; you do **not** look that up. You emit strike-agnostic candidates at **every** subscribed strike-leg (`CONC`, `THIN`), and the hashed SQL later keeps only those at the wall / runner-up strike of that cycle and labels them T1/T2/T3. Likewise the H-A tape sign needs per-strike γ from the chain run; you emit per-strike-leg cumulative quantities and the SQL applies γ. Add a guard (text + AST scan) that fails if any new module references `gex_strike_snapshots`, `chain_events`, `lead`, `coverage`, `agreement`, `straddle_atm`, spot/outcome columns, or imports the chain-side module from the tape-side module or vice versa.

## 0. Housekeeping (print each PASS line)

1. `git status --porcelain` — PASS: empty, or only `?? .env` (do not add it; put `.env` in `.git/info/exclude` if it is not already ignored). `git rev-parse --short HEAD` — PASS: `a1636b9`. `git remote -v` — PASS: `origin` is the engine, `tape-staging` is the staging repo; quote both URLs.
2. Read before designing, and quote what you found in the plan: `merdian_compute/tape/minute.py`, `replay.py`, `classify.py`, `services/tape_offline/process_day.py` (the exact `tape_minute.csv` columns, their meaning — in particular what `bid_qty_5` / `ask_qty_5` sample: end-of-minute, mean, or max — and the `subscriptions_*.json` token map), `tests/test_tape_t1a.py` (the synthetic day generator and planted-truth pattern), `docs/tape/T1a_plan.md`. For the chain side: find how the engine already reads `gex_strike_snapshots` (its Supabase client, the column names `ts, symbol, expiry, strike, gex_cr, oi_call, oi_put`, how "front expiry" and the 5-minute run clock are identified) and quote the file and function.

## 1. Plan (Opus) — write `docs/tape/T1b_plan.md` before any code

Pin these (overrule only with a reason in the plan):

### 1.1 Tape side — cycle aggregator (`merdian_compute/tape/cycle.py`, pure)
Input: `tape_minute.csv` rows + the day's token map. Clock: fixed IST 5-minute grid, bin `(T−5 min, T]`, T at `:00, :05, …` from 09:20 to 15:30 (the chain run clock is reconciled in SQL, not here). Output `tape_strike_cycle.csv`, one row per `symbol × expiry × strike × leg(CE/PE) × T`, plus `FUT` rows per symbol:
`buy_5, sell_5, uncl_5, gap_5, trades_5` (the bin), `buy_15, sell_15, buy_30, sell_30` (trailing windows, same-day only), `balance_5 = (buy_5 − sell_5)/(buy_5 + sell_5)` (empty when the denominator is 0; same for 15/30), `resting_imb = (bid_qty_5 − ask_qty_5)/(bid_qty_5 + ask_qty_5)` at the bin's last minute, `classified_share_5 = (buy_5+sell_5)/(buy_5+sell_5+uncl_5)`, `buy_cum, sell_cum, uncl_cum, gap_cum` since 09:15, `oi_last, oi_delta_5`, `minutes_present_5` (0–5), `first_seen_T` (grow-only window: a strike's rows start at the minute it was subscribed; before that, no row — never zeros). Design columns `dw_balance` and `signed_gex_cr` are **deliberately omitted** (they need chain γ/Δ; the SQL computes them). Say so in the plan.

### 1.2 Tape side — event candidates (`merdian_compute/tape/events.py`, pure)
From the cycle rows, per strike-leg, within-day only (no prior-day data):
- **CONC** (the pre-registration's z-rule, strike-agnostic): aggressor quantity `agg_5 = buy_5 + sell_5` in bin T has `z ≥ 3` against that strike-leg's **own session-to-date bins strictly before T** (mean and population std of those bins; requires **≥ 12 prior bins**; std = 0 → no z, no event), for **2 consecutive bins**. Event time = the second bin's T; carry `z_1, z_2, n_hist, agg_5` for both bins, and `side_5 = sign(buy_5 − sell_5)` of the second bin.
- **THIN**: per minute, for each of `bid_qty_5` and `ask_qty_5` separately, value ≤ 50 % of that series' **trailing-30-minute median** (minutes strictly before, ≥ 20 minutes present required) for **≥ 2 consecutive minutes**. Event time = the second minute; carry `side ∈ {bid, ask}`, `depth, median_30`. The SQL decides which side is "passive" for a given wall leg.
- Both: one event per onset (no re-firing every bin while the condition persists; a new event needs the condition to clear for ≥ 1 bin/minute first). Output `tape_events.csv`: `symbol, expiry, strike, leg, kind, ts_ist, side, magnitude, detail_json`.
Rows are restricted to the subscribed window by construction (no row before `first_seen`); report the count of candidates per kind per symbol per day.

### 1.3 Chain side — merged chain events (`merdian_compute/tape/chain_events.py`, pure; CLI `services/tape_offline/chain_events_day.py`)
Input: a CSV export of `gex_strike_snapshots` for one day (§1.4), **front expiry only**, runs ≥ 10:00 IST, consecutive runs of the same symbol and expiry. Exactly the pre-registration definitions:
- **E1 leader step**: the strike with the largest `|gex_cr|` differs from the previous run's. K = new leader.
- **E2 wall move**: call wall (largest `oi_call`) or put wall (largest `oi_put`) changes strike, **or** the wall strike's own OI changes by ≥ 5 % of its previous-run value. K = wall strike (the new one on a move). Kinds `E2-call`, `E2-put`.
- E3 net-sign flip: counted only (`sign(Σ gex_cr)` changes), no strike, not an event row.
- **Merge**: same kind at the same K within 15 minutes of the previous **counted** event of that kind/K is merged into it (only the first counts; carry `merged_n`). Output `chain_events.csv`: `symbol, expiry, kind, ts_ist, strike, prev_strike, prev_value, new_value, merged_n`, plus a per-day count line per kind per symbol (compare with the v0.2 feasibility count: NIFTY 501 / SENSEX 548 events over 19 days ≈ 26–29 a day; if a day is far off that, say so). Also emit `chain_runs.csv`: `symbol, expiry, ts_ist, n_strikes, leader_strike, call_wall, put_wall, net_sign` so the SQL can reconcile the clock.

### 1.4 Chain export CLI (`services/tape_offline/export_chain.py`) — written by you, **run only by the operator**
Reads `.env` for `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` using the engine's existing client code; **select only** on `gex_strike_snapshots` (and whatever table the engine uses to resolve the front expiry, if one is needed) for `--symbol`, `--day` (IST), writing `C:\tape_data\chain_<day>\gex_strike_snapshots_<symbol>.csv` with a sha256 sidecar. Guard `export-select-only`: AST/text scan proves it calls no insert/upsert/update/delete/rpc and no other table. You do not run it; you do not read `.env`. Tests use synthetic CSVs.

### 1.5 CLI and outputs
`services/tape_offline/cycle_day.py --in C:\tape_data\out_<day> --session C:\tape_data\<day>\session --out C:\tape_data\cyc_<day>` → `tape_strike_cycle.csv`, `tape_events.csv`, `cycle_report.json/.txt`, `run_manifest.json` (inputs with sha256, code git sha, output sha256s). `chain_events_day.py --in C:\tape_data\chain_<day> --out C:\tape_data\chain_<day>\events` → `chain_events.csv`, `chain_runs.csv`, `run_manifest.json`. Deterministic: sorted rows and keys, fixed float format (6 dp), LF, UTF-8; byte-identical across runs. Streaming where it matters; report wall time and peak working set on a synthetic full day.

## 2. Build (Sonnet) — tester first: must-fail guards and mutants before the code

Fixtures: a **synthetic `tape_minute.csv` + token-map generator** with planted truth (a strike subscribed late; a strike-leg with exactly 12 prior bins then a 2-bin burst at a known z; a 1-bin burst that must not fire; a burst with std = 0 history; a depth collapse of exactly 2 minutes and one of 1 minute; a persisting condition that must yield one event; a day crossing a gap with `gap_qty`), and a **synthetic chain export generator** (a leader step, a call-wall move, a put-wall OI change of 5.0 % and of 4.9 %, three same-strike E1s inside 15 minutes and one at 16 minutes, a non-front expiry that must be ignored, a run before 10:00 that must be ignored). Ground truth is computed by the generators, not by the code under test.

| Guard | PASS | Mutant (caught 5/5, each with a control) |
|---|---|---|
| `cyc-bins` | planted per-bin buy/sell/uncl/gap equal truth; trailing 15/30 sums equal truth; cum since open equals truth | M-T1B-BIN-OFF-BY-ONE (bin is `[T, T+5)`), M-T1B-CUM-RESET |
| `cyc-window` | no row before a strike's first subscription minute; `minutes_present_5` correct | M-T1B-ZERO-FILL |
| `cyc-invariant` | Σ over cycle rows of buy+sell+uncl+gap == Σ over `tape_minute` rows, per token and total | M-T1B-DROPS-UNCL |
| `ev-conc-z` | fires on the planted 2-bin burst with z computed from prior bins only; not on 1 bin; not with < 12 prior bins; not with std = 0 | M-T1B-Z-INCLUDES-CURRENT, M-T1B-Z-THRESHOLD-2, M-T1B-ONE-BIN-FIRES, M-T1B-HIST-11 |
| `ev-thin` | fires on the 2-minute collapse at ≤ 50 % of the trailing-30-min median; not on 1 minute; not at 51 % | M-T1B-THIN-MEAN-NOT-MEDIAN, M-T1B-THIN-60PCT |
| `ev-onset` | a persisting condition yields exactly one event | M-T1B-REFIRE |
| `ch-e1-e2` | planted leader step, wall moves and the 5.0 % OI change produce events; 4.9 % does not; pre-10:00 and non-front-expiry runs ignored | M-T1B-E2-4PCT, M-T1B-ALL-EXPIRIES |
| `ch-merge` | three same-strike E1s within 15 min → one event with `merged_n = 3`; the 16-minute one is separate | M-T1B-MERGE-20MIN, M-T1B-NO-MERGE |
| `ch-e3-count-only` | E3 is counted, never a row | M-T1B-E3-AS-EVENT |
| `t1b-no-join` | text + AST scan: tape-side modules never import or reference chain-side modules/columns and vice versa; no `lead`, `coverage`, `agreement`, `straddle_atm`, spot/outcome references | M-T1B-JOINS-CHAIN |
| `t1b-pure` | AST scan: no `time`/`datetime.now`/`random`/network/boto3/kiteconnect/supabase import in the new `merdian_compute/tape/` modules | M-T1B-WALLCLOCK |
| `t1b-deterministic` | two runs byte-identical; manifest hashes match | M-T1B-NONDETERMINISTIC |
| `t1b-isolated` | not imported by `services/tape_runner/`; not shipped by `install.sh`; stdlib-only (AST), except `export_chain.py` which may use the engine's client | M-T1B-RUNNER-IMPORTS |
| `export-select-only` | `export_chain.py` makes no write call and names no other table | M-T1B-EXPORT-UPSERT |

Add the suite to `tests/run_offline.sh` (report step count before → after); on Windows run the Python tests directly. Each mutant ×5 with its control. Nothing here touches the real day-1 data until the suite is green; then run `cycle_day.py` on `C:\tape_data\out_2026-11-02` with `--session C:\tape_data\2026-11-02\session` and report the counts (rows, candidates per kind per symbol) — **data-quality numbers only**; do not run `chain_events_day.py` on real data yourself (the operator exports and runs it).

## 3. Evidence to report, then stop

- Housekeeping PASS lines; `docs/tape/T1b_plan.md`; files and commit list; branch `tape/t1b` pushed to **`tape-staging` only**, head sha.
- The guard table with results and the 5/5 lines; step counts before → after; wall time and peak working set on the synthetic full day and on the real day 1.
- **Exact operator commands, PowerShell, from `C:\GammaEnginePython` or `C:\wt-tape-a`:** run `export_chain.py` for 2026-11-02 and 2026-11-03 (both symbols); run `chain_events_day.py` on each; run `cycle_day.py` on `out_2026-11-02` and `out_2026-11-03`; where outputs land; each with the output line that means PASS.
- Anything you could not verify; slips in their own section. `/cost` is pasted by the operator.

## Rules (binding)

One CC process; worktree only; no `.env` reads by you; never push to `origin`; push only `tape/*` to `tape-staging`; no force push; no database access by you; no S3, Dhan, network, production or retail box; no code that places an order, ever; no tape↔chain join anywhere in this phase; the recorder and the retail box are not yours.
