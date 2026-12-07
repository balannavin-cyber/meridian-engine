<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_m2_corridor_prereg_DRAFT_2026-12-01.md -->
# Pre-registration DRAFT: M2, the corridor's walls on expiry day (ruling D6, second part)

**Lane:** expiry (MR-EXP1). **Written:** Tue 2026-12-01. **State: DRAFT, ready to freeze.** No outcome read. Ruled 10:46 IST: measure how often the corridor's walls change on expiry day under a to-the-stop sigma, then decide whether to label or recompute it.

## 1. Why

The Board does not read `dist_sigma`. Sigma reaches the Board on expiry day through the corridor: `v_gex_strike_walls` picks the put wall and the call wall as the largest put and call OI among strikes within ±band·σ of spot (band 1.5 unless `wall.band.<symbol>` is set), with σ = spot · ATM IV/100 · √(GREATEST(dte, 1)/252) (`sql/2026-09-15_s79_v_gex_strike_walls.sql:127`, `:149`). M1 measured that σ at 1.74–2.42 times the move priced to the close on expiry days. The window is that much too wide. Whether the walls shown change because of it is not known.

## 2. What is compared

Per run, the walls chosen twice from the same stored strikes (`gex_strike_snapshots`: `strike`, `oi_call`, `oi_put`, `spot`):
- **view:** window ±band·σ_view, σ_view as the view computes it (latest `atm_iv_avg` at or before the run);
- **to the stop:** window ±band·σ_stop, σ_stop = `straddle_atm` / 0.798 (M1's reference; the Q1 rehearsal shows it overstates the true figure by up to 6 % late in the day, which widens this window slightly and so undercounts differences).
Same rule otherwise: largest OI, OI > 0, ties to the lower strike in both arms. A wall **differs** when the two strikes are not the same, or one is undefined.

## 3. Runs

Expiry-day runs (`gamma_metrics.expiry_date` = the IST date of `ts`), 2026-06-11 → 2026-11-30, both indices, 09:20–15:24 IST, `straddle_atm` > 0, joined to `gex_strike_snapshots` on `run_id` and `symbol`. Excluded: 2026-08-27, 2026-09-29, 2026-10-01. Bands A to D as M1. **Control (can fail):** dte 1, 15:00–15:24, where M1 found the two sigmas within 8 %.

## 4. Lines (each index on its own; every count with its denominator)

- **Control:** on the dte-1 control, a wall differs on at most 10 % of runs. Otherwise no verdict for that index.
- **Floor:** at least 8 expiry days with at least 40 runs each. Otherwise no verdict.
- **MATERIAL:** a wall differs on at least 20 % of the day's runs, on at least 80 % of the expiry days.
- **NOT MATERIAL:** a wall differs on under 5 % of the day's runs, on at least 80 % of the expiry days.
- **MIXED:** anything else.
- Reported, no line: by band; put and call separately; how often the to-the-stop window holds no strike with OI (an undefined wall), which matters for whether a narrower corridor is definable late in the day.

**What follows (the operator's ruling in either case):** MATERIAL → H1 recommends computing the corridor on a to-the-stop sigma on expiry day, and a label on the Board's corridor until then. MIXED → a label. NOT MATERIAL → no change; recorded.

## 5. Step 0, rehearsal, execution

- **Step 0 (done 1 Dec 11:52 IST, catalog only):** `gex_strike_snapshots` has `run_id` (uuid, the type of `gamma_metrics.run_id`), `symbol`, `ts`, `expiry_date`, `dte` (integer), `strike`, `spot` (numeric), `oi_call`, `oi_put` (bigint); indexes include `idx_gss_run_id`. No column or type fix needed.
- **Plan check before the run:** plain `EXPLAIN` of M2-A. In market hours only if there is no sequential scan on `gex_strike_snapshots` (about 2.7 million rows) and the scans' estimated rows are under 1,000,000; otherwise after 15:40 IST.
  **Result (1 Dec 11:52 IST): passes.** One sequential scan of `gamma_metrics` (about 25,000 rows), one index probe per run into `volatility_snapshots`, and an index scan on `idx_gss_run_id` per run; no sequential scan on `gex_strike_snapshots`. The planner's own row estimate (75) is far too low; the lane's count is about 3,700 runs of about 141 strikes, roughly 520,000 rows by index, under the line. M2 may run in market hours.
- **Rehearsal (done, scratch PostgreSQL 16, `m2/m2_fixture.sql`):** five planted runs. Recovered as planted: a run whose put wall lies outside the narrower window (put differs, call the same); a run with equal sigmas (no difference); a run whose narrow window holds one strike with no put OI (put undefined, call differs); the dte-1 control at 15:05 (no difference); a dte-1 run at 11:00 (absent).

| File | SHA-256 |
|---|---|
| `m2/m2a.sql` | `9489f82237c2ebe5bfb12ce31e53adc99ddb562e774d3153a71f3e756a53802c` |
| `m2/m2b.sql` | `2a9ee905d6b3b71337f27a8527e9e648834d4dbbf57cdd8171e8100a8c93ffa7` |
| `m2/m2_fixture.sql` | `e5696244e89e43696f45f657e0fa26bcb52629658479697aebac34b1db4ba2d5` |

- **Execution:** M2-A (one row per index and expiry day, at most 46 rows) and M2-B (one row per index, dte and band, at most 10 rows), each run once by the operator in the SQL editor. One look. Permitted amendments before any result: a column-name or type fix from Step 0. **Running M2-A is the operator's freeze of this text as it then stands in project knowledge.**

## 6. Will not settle

Whether the walls or the corridor predict anything; what the right band is; days before 2026-06-11; the `dist_sigma` column (not on the Board).
