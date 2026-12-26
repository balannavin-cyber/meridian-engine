# CC prompt — Tape exploration on the exploration set 2026-11-02/03/04 (Local), Wed 2026-11-04

**Operator preface (PowerShell, `C:\GammaEnginePython`, engine `main`):**
```powershell
cd C:\GammaEnginePython; git log --oneline -1
git worktree add ..\wt-tape-x -b tape/exploration main
cd C:\wt-tape-x; git log --oneline -1; python -c "import pandas, numpy, matplotlib; print('pandas', pandas.__version__, 'numpy', numpy.__version__, 'mpl', matplotlib.__version__)"
claude
```
PASS: the same HEAD printed twice; three version numbers (if the import fails, say so to CC in the first message: it falls back to stdlib + SVG). Then `/model` → Opus and paste everything below the rule. Branch `tape/exploration` has no upstream; CC pushes it explicitly to `tape-staging`.

---

You are doing an **exploration** of the MERIDIAN tape (order-flow) layer against the board's strike constituents and spot, on three recorded days. Plan on Opus: read `docs/tape/`, `merdian_compute/tape/`, `services/tape_offline/`, `services/tape_chain/`, `services/tape_scoring/`, and this prompt; write `docs/tape/exploration_2026-11-02_04/PLAN.md` (episode definitions with their parameters, the analyses, the output list); **STOP for approval**; then build and run. Stay on Opus throughout (analysis, not boilerplate). No `/clear` between plan and build.

## 0. Why this is allowed, and its limits (binding)

Pre-registration **v0.3** (`meridian-tape-staging` `main` `072aa38`, file sha256 `5bb20731394b77311ff2d23915ec31d4de66982dc8b1b5c48e2c294d363c4252`) declares trading days **2026-11-02, 2026-11-03, 2026-11-04** an **exploration set**: joins of tape with chain, `gex_strike_snapshots` and spot are allowed on these three days and on no other day. These days are never scored and never counted toward the scoring trigger. v0.3 §0a also fixes what an exploration may and may not change: definitions (alignment conventions, bin edges, event thresholds, matching rules, the H-A outcome window) may be proposed for a v0.4; the decision thresholds in v0.3 §5 and the one-run rule may not. You produce **candidate** changes with evidence, never a verdict on H-A or H-B. Every output file carries the header line `EXPLORATION SET 2026-11-02..04 under pre-registration v0.3 — never scored`.

## 1. Scope line (binding)

Worktree `C:\wt-tape-x`, branch `tape/exploration`. `origin` = engine (**never push**); `tape-staging` (push **only** `tape/*`, no force). Never commit `.env`; never read it. **You never connect to any database, never read `.env`, never touch the network, never run `services/tape_scoring/score.py` on real data** (it refuses anyway; do not try). You read **only** the extract at `C:\tape_data\explore_1102_1104\` (27 CSVs; `manifest.tsv` has their sha256 — verify all 27 first and print `MANIFEST OK 27/27`; refuse to continue on any mismatch) and the repo. You write only under `docs/tape/exploration_2026-11-02_04/` (report, tables, plots, and the scripts that made them, so every number is reproducible by `python docs/tape/exploration_2026-11-02_04/run_all.py`). Nothing you write is imported by anything in `services/` or `merdian_compute/`; no existing file changes. pandas / numpy / matplotlib if installed, else stdlib + hand-written SVG. Windows-safe paths, ASCII-only `print()`.

The extract: per relation, one CSV per day — `tape_minute`, `tape_strike_cycle`, `tape_events`, `tape_chain_events`, `tape_chain_runs`, `tape_daily_report`, `gex_strike_snapshots`, `gamma_metrics`, `hist_spot_bars_1m`. Read each header; column names for the `tape_*` relations are in `services/tape_db/tape_schema.py`. Note that `tape_events.kind` on these days is `THIN` / `CONC` (strike-agnostic candidates from T1b), not the pre-registration's T1/T2/T3 — map them in the glossary and say what each is.

## 2. Part A — the clocks, from the code (read-only; cite file:line for every claim; mark UNVERIFIED what the code does not settle)

1. **Board clock.** How often γ runs fire; what spot value a run uses and that spot's timestamp relative to the run `ts`; the lag from exchange time to the row being readable (run `ts` vs written time, if recorded).
2. **Spot clock.** What feeds `hist_spot_bars_1m` and `market_spot_snapshots`; bar timestamp = open or close of the minute; cadence; IST/UTC convention in the CSV.
3. **Tape clock.** Grain at each layer (tick → `tape_minute` → `tape_strike_cycle`). For a cycle at `ts_ist` = T, exactly which minutes feed `balance_5` / `_15` / `_30` (`[T−5, T)` per T1b — confirm, and say whether minute T itself is in or out). Whether anything at T uses tape stamped after the chain snapshot used for T. Where `exch_ts` vs `recv_ts` enters, and what the measured ~0.7 s median skew does to minute bucketing.
4. **Sign glossary** (a table, checked against `classify.py` and `cycle.py`): aggressor BUY/SELL; what `balance` > 0 means; what `resting_imb` > 0 means; what the chain's `gex_cr` sign means (CE positive, PE negative); U; S and D; and the dealer-hedging reading (customer buys an option → dealer short it → dealer short gamma → hedging amplifies). Every later table uses these words and no others.
5. **Alignment assumptions no test proves** — a numbered list.

## 3. Part B — alignment, checked on the data

- Do `tape_strike_cycle.ts_ist` values coincide one-to-one with `gex_strike_snapshots.ts` / `gamma_metrics.ts` run times, per symbol per day? Count matched, tape-only, chain-only.
- Is a `hist_spot_bars_1m` bar's timestamp its open or its close? Decide from the data (compare against `gamma_metrics.spot` at run times, and against `tape_minute.vwap` of the index/future if present) and state the evidence.
- Missing spot minutes per day: which minutes (list them), and whether they cluster (open, close, a specific hour). The first row of each day looked anomalous in an earlier read — characterise it.
- Front expiry per symbol per day from `tape_strike_cycle.expiry` vs `gex_strike_snapshots.expiry_date`; they must agree (NIFTY 2026-11-03 then 2026-11-09; SENSEX 2026-11-05).
- Subscribed window vs chain strikes: how many chain strikes per run fall outside the tape window, per day.

## 4. Part C — the spot episode catalogue (the anchor; defined from spot ALONE, parameters fixed here)

Per symbol per day, from `hist_spot_bars_1m` only, with `straddle_atm` from the nearest `gamma_metrics` run as the scale:

- **Pivot:** a local high (low) that spot does not exceed (undercut) for ≥ 30 min after, where the retrace from it within 30 min is ≥ 0.5 × `straddle_atm`. Record pivot minute, pivot price, pivot strike (nearest strike), direction.
- **Sustained move:** a directional run ≥ 30 min in which no retrace exceeds 1/3 of the move so far; record start, end, extent in points and in straddle units, and how it ended (pivot / stall / session end).
- **Stall:** ≥ 30 min with spot inside one strike step.
- **Wall test:** spot within one strike step of the current call wall or put wall (from `tape_chain_runs` / `gex_strike_snapshots`); outcome held (pivot within 30 min) or broke (sustained through).
- **Gap open:** open vs previous close (from `gamma_metrics` or the chain) ≥ 0.5 × straddle; filled or extended by 10:30.

Print the catalogue as a table (`episodes.csv`) with an id per episode. Also draw **control windows**: for each symbol-day, 20 random 60-minute windows (seeded, seed printed) that contain no episode; every episode statistic in Part D is reported beside the same statistic on controls. The episode rules are fixed before any tape is read; if you later want a different rule, add it as a second catalogue and keep the first.

## 5. Part D — each episode on one clock (cards)

For each episode, a card over T−30 … T+30 (pivot) or start−15 … end+15 (sustained / stall), three columns on the same minute axis:

- **Spot:** 1-minute path; the straddle scale; cumulative move.
- **Tape** at the strikes within ±2 steps of spot and at both walls, per leg: `balance_5/15/30`, `resting_imb`, `classified_share_5`, cumulative buy−sell since open; the 1-minute `tape_minute` buy/sell/uncl at those strikes; any `THIN` / `CONC` events there.
- **Board constituents, run by run:** per-strike `gex_cr`, `oi_call`, `oi_put` at those strikes; wall strikes; leader strike; U (net sign); `straddle_atm`; any E1/E2 chain events (`tape_chain_events`).

One line per card: **who moved first** — spot, tape, or board — by timestamp, with the minutes between.

**Into each pivot, classify the tape read** as one of:
- **Absorption:** aggressors keep hitting the wall-side strike (aggressor qty in the trend direction not declining) while `resting_imb` stays high / depth refills and wall OI builds across runs; spot then turns. Record minutes from the first absorption bin to the pivot.
- **Exhaustion:** aggressor qty in the trend direction declines bin by bin before the pivot, and the leg's flow sign flips before the pivot minute. Record minutes from the flip to the pivot.
- **Neither** (say what it looked like instead).

**Through each sustained move:** did the walls move with spot (E2 ahead of spot) or hold (spot hit the wall and stalled)? Did OI build at strikes ahead of spot or unwind? Did S and U agree through the move and diverge before it ended? Was tape balance at the strikes being traversed signed with the move? A yes/no/mixed per question per episode, in a table, with the same questions answered on the control windows.

## 6. Part E — scale-level reads (descriptive, with controls; n = 3 days, say so on every table)

1. **1-minute lead/lag, tape vs spot.** Net tape flow per minute (buy−sell per leg summed over the subscribed window; also Δ-weighted using the run's per-strike gamma as a proxy if delta is not available — say which) against 1-minute spot returns at lags −10 … +10 min. Report the correlation by lag per symbol-day and pooled; the lag of max |corr|; and the same on shuffled minutes (seeded) as the null.
2. **The four minutes the board cannot see.** Does tape in minutes T+1 … T+4 predict what the next run at T+5 shows — wall OI change ≥ 5 %, leader step, U change? Report hit rates against the base rate of those changes.
3. **H-A at episode level and overall, descriptively.** Per cycle 10:00–14:45: U, S, D, classified share; R(T) over (T, T+30]; distributions of R by agree/disagree in both strata; per-day Δ. Print the numbers; **no decision rule applied, no p-value reported as a verdict** (you may compute the Wilcoxon statistic with `services/tape_scoring/wilcoxon.py` for information, labelled "n=3, meaningless as a test").
4. **H-B at this scale, descriptively.** Merged chain events, coverage and nearest-preceding lead by `THIN` / `CONC` at K, with the 100-draw strike null per v0.3 §3; report coverage and median lead beside the null's 95th percentile, labelled descriptive.
5. **Classification under stress.** `classified_share_5` during the five fastest 5-minute spot moves per day vs the day's median share. If it collapses, say by how much.
6. **THIN vs breaks.** Walls with a `THIN` event in the preceding 30 min: fraction broken vs walls without.
7. **Expiry day (NIFTY 2026-11-03).** Into the close: tape at the pin strike and both walls from 14:00; when (if at all) the tape showed the pin forming; close vs pin distance.

## 7. Output (all under `docs/tape/exploration_2026-11-02_04/`)

- `REPORT.md` — in this order: the header line; Part A (clocks, glossary, unproven assumptions); Part B findings; the episode catalogue; the cards (one subsection each, with its plot); Part E tables; **"What three days cannot tell us"** (frequency, thresholds, anything with n < 10); **"Candidate changes for v0.4"** — each a one-line proposed definition change + the figure/table that motivated it + what it would and would not touch in v0.3 (never a §5 threshold); **"Would a live view add anything"** — answered from E.2 only, in five lines; a 10-line trader summary at the top.
- `episodes.csv`, `cards/<episode_id>.png` (or .svg), `tables/*.csv`, `plots/*.png`: at most 8 scale-level plots.
- `run_all.py` that regenerates everything from the extract; `SHA256SUMS` of every output.
- Commit on `tape/exploration`, push to `tape-staging`, report the head sha. Message: `tape: exploration 2026-11-02..04 under pre-registration v0.3 (descriptive; never scored)`.

## 8. Rules of evidence

Rule 0 applies: every statistic has its base rate or control beside it; expected values computed, never recalled; every figure carries its unit (points, straddle units, minutes, %, Cr). A pattern seen in 2 of 3 days is "seen in 2 of 3 days", not a finding. Where the sign convention could be read two ways, show both and say which the code uses. If the data cannot answer a question (missing spot minutes, no episode of a type), say so and move on; do not fill the gap with a guess. Report what you could not verify.
