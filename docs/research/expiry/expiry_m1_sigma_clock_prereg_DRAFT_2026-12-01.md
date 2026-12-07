<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_m1_sigma_clock_prereg_DRAFT_2026-12-01.md -->
# Pre-registration DRAFT: M1, how wrong is the one-day σ on expiry day (for ruling D6)

**Lane:** expiry (MR-EXP1). **Written:** Tue 2026-12-01. **State: DRAFT, ready to freeze.** Not frozen; no outcome read. Step 0 and the rehearsal are done (§5). It exists so that D6 (`v_gex2_strike_rank` on expiry day, STREAMS X14) is ruled on a measurement, not on the one figure in a view comment.

## 1. Why

`v_gex_strike_rank` (and `v_gex_strike_walls`) size "one typical move" as σ = spot · ATM IV/100 · √(GREATEST(dte, 1)/252). On expiry day that is one full trading day, though only part of one is left. The view's own figure, "about 1.9× at 13:45 on 2026-09-22", is **arithmetic, not a measurement**: √(375/105) = 1.89, one session of 375 minutes against 105 minutes left. It assumes the ATM IV is annualised on trading time and on a 15:30 clock. Neither is checked, and the vendor's IV on expiry day may run on a later clock (Q2). So the true size of the error is not known. It may be larger or smaller than 1.9×.

## 2. What is compared (no vendor greek beyond the IV the view already uses)

Per run on an expiry day:

- **σ_view** = spot · `atm_iv_avg`/100 · √(1/252): what the view uses on dte 0.
- **σ_priced** = `straddle_atm` / 0.798: the move to the close that the market prices, from the ATM call and put prices alone (`merdian_compute/gamma.py:335-356`; for an at-the-money straddle the price is about 0.798 × the one-standard-deviation move). It needs no IV and no clock.
- **R** = σ_view / σ_priced. R = 1 means the view's σ is right; R = 2 means every `dist_sigma` is half what it should be.

## 3. Days, runs, bands

- Expiry days from 2026-03-08 (the live writer's first row) to the last full trading day before the freeze, both indices, less the seen days (2025-11-25, 2026-08-27, 2026-09-29, 2026-10-01).
- One run per five minutes, joined on symbol and timestamp to the latest `volatility_snapshots` row at or before it (as the view's lateral does).
- Bands A 09:20–11:59, B 12:00–13:59, C 14:00–14:59, D 15:00–15:24 IST.
- **Control (can fail):** dte 1 sessions, 15:00–15:24. There about one session is left to expiry, so the view's formula is roughly right, and R must lie within 0.80–1.25. If it does not, the view's annualisation itself is off, and that is reported before anything about expiry day.

## 4. Lines (per index and band; R as the median over runs, each with its denominator)

| Result | Meaning for D6 |
|---|---|
| Control passes and expiry-day R ≥ 1.25 in a band on at least 80 % of expiry days | The error is material in that band: recommend a fix on dte 0 in step 12 (σ from the priced straddle), not a flag alone |
| Control passes and R < 1.25 in every band on at least 80 % of days | Copy like-for-like with the warning flag; the fix waits for H1 |
| Control fails, or fewer than 8 expiry days per index | No verdict: copy like-for-like with the flag, and record why |

## 5. Step 0, rehearsal, execution

**Step 0 (done, 1 Dec 09:36 IST, not an outcome read):** the columns exist as named: `gamma_metrics.ts` (timestamptz), `symbol`, `spot`, `straddle_atm`, `expiry_date`, `dte`, `run_id`; `volatility_snapshots.ts`, `symbol`, `atm_iv_avg`, `atm_call_iv`, `atm_put_iv`, `atm_strike`, `expiry_date`, `expiry_type`, `dte`. `volatility_snapshots` has no `run_id`, so the join is the view's own: the latest `atm_iv_avg` at or before the run, same symbol, no age bound (`v_gex_strike_rank.sql:186-194`); the median age is reported.

**Definitions in the SQL.** Expiry day: `gamma_metrics.expiry_date` equals the IST date of `ts`. Control: `expiry_date` minus the IST date equals 1. Days 2026-03-08 → 2026-11-30 (IST); 2026-08-27, 2026-09-29 and 2026-10-01 excluded. One row per (symbol, ts) (duplicates collapsed). Runs with `straddle_atm` ≤ 0 or `spot` ≤ 0 dropped; runs with no ATM IV counted (`n_no_iv`). R uses the view's own dte-0 formula, √(1/252), in both statements. If `atm_iv_avg` were stored as a fraction rather than in percent (TD-095), R would read about 0.01 and the control would fail: that is one of the things the control is for.

**Rehearsal (done, 1 Dec, scratch PostgreSQL 16, synthetic data, `m1/fixture.py`).** Planted: an expiry day with R = 1.0, 1.5, 2.0, 3.0 in bands A to D, a duplicate run, runs at 09:15 and 15:40 with R = 50; a seen day and a pre-window day with R = 9; an index-day with no IV rows and one zero straddle; a dte-1 day with R = 1.0 from 15:00 and R = 7 before. Recovered exactly: bands 1.000 / 1.500 / 2.000 / 3.000 on 32 / 24 / 12 / 5 runs (the duplicate counted once); 15:40, 09:15, the seen day and the pre-window day absent; the no-IV day shows 8 runs in `n_no_iv` and no R; control 1.000 on 5 runs, the R = 7 rows absent.

| File | SHA-256 |
|---|---|
| `m1/m1a.sql` | `4b6e571176e13217bac0f866e4177246410109fa58b7f2749e5af5e585292628` |
| `m1/m1b.sql` | `3b7ee41f0f366f3cf4fc1a2a6db96cac1de1dc6cf98aa0c9ff9be532e7e5dd4d` |
| `m1/fixture.py` | `db1eb67d9eabd8beabbd5667a242460b4083b5295e863870eed339fa4e00e1c9` |

(Hashes of the files with their `pk:` header line; the rehearsal was re-run on these bytes with the same results.)

**Execution.** Two statements, each run once by the operator in the SQL editor. **When:** in market hours only if the plan check passes for that statement; otherwise after 15:40 IST. Plan check (plain `EXPLAIN`, which estimates and reads no table data, so it is not a look): no sequential scan on the two large tables (`hist_option_bars_1m`, about 54.8 million rows, 19 GB; `historical_option_chain_snapshots`, about 3.2 million rows, 2.5 GB), and rows read under 1,000,000. The reason is the live writers sharing the database, not this lane's own rule. (Amended 09:49 IST after the plans were read: the first wording also barred sequential scans on `gamma_metrics`, about 25,000 rows, and `volatility_snapshots`, about 53,000 rows, which carry no load worth the rule. A plan shows no data, so this is not a change after a look.) **Result for M1:** both statements pass: one sequential scan of `gamma_metrics`, then one backward index probe on `idx_volatility_snapshots_ts` per run (`LIMIT 1`), about 5,500 runs for M1-A and 400 for M1-B. They may run in market hours once frozen. Each returns at most about 73 rows (one per index and day). Claude applies §4's lines to the pasted rows. Reading rules fixed now: an index with far fewer expiry days than weeks in the window is reported as a coverage gap (it would mean `expiry_date` is not the front expiry on expiry day), and the verdict for that index is then no verdict.

**M1-A, expiry days:**

```sql
-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/m1/m1a.sql
-- M1-A (expiry days): one row per index and expiry day; median R per band. Read only.
WITH gm AS (
  SELECT DISTINCT ON (g.symbol, g.ts)
         g.symbol, g.ts, g.spot, g.straddle_atm, (g.ts AT TIME ZONE 'Asia/Kolkata') AS ist
  FROM gamma_metrics g
  WHERE g.symbol IN ('NIFTY','SENSEX')
    AND g.ts >= TIMESTAMPTZ '2026-03-07 18:30:00+00'
    AND g.ts <  TIMESTAMPTZ '2026-11-30 18:30:00+00'
    AND g.expiry_date = (g.ts AT TIME ZONE 'Asia/Kolkata')::date
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::date NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01')
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= TIME '09:20'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time <  TIME '15:25'
  ORDER BY g.symbol, g.ts
), j AS (
  SELECT gm.symbol, gm.ist::date AS d,
         CASE WHEN gm.ist::time < TIME '12:00' THEN 'A'
              WHEN gm.ist::time < TIME '14:00' THEN 'B'
              WHEN gm.ist::time < TIME '15:00' THEN 'C' ELSE 'D' END AS band,
         (gm.spot * v.atm_iv_avg / 100.0 * sqrt(1.0 / 252.0))
           / NULLIF(gm.straddle_atm / 0.798, 0) AS r,
         EXTRACT(epoch FROM gm.ts - v.ts) / 60.0 AS iv_age_min
  FROM gm
  LEFT JOIN LATERAL (
       SELECT vs.ts, vs.atm_iv_avg FROM volatility_snapshots vs
        WHERE vs.symbol = gm.symbol AND vs.ts <= gm.ts AND vs.atm_iv_avg IS NOT NULL
        ORDER BY vs.ts DESC LIMIT 1) v ON true
  WHERE gm.straddle_atm > 0 AND gm.spot > 0
)
SELECT symbol, d,
       count(r) FILTER (WHERE band = 'A') AS n_a,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'A'))::numeric, 3) AS r_a,
       count(r) FILTER (WHERE band = 'B') AS n_b,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'B'))::numeric, 3) AS r_b,
       count(r) FILTER (WHERE band = 'C') AS n_c,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'C'))::numeric, 3) AS r_c,
       count(r) FILTER (WHERE band = 'D') AS n_d,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r) FILTER (WHERE band = 'D'))::numeric, 3) AS r_d,
       count(*) FILTER (WHERE r IS NULL) AS n_no_iv,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY iv_age_min))::numeric, 1) AS med_iv_age_min
FROM j
GROUP BY symbol, d
ORDER BY symbol, d;
```

**M1-B, control (dte 1, 15:00–15:24 IST):**

```sql
-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/m1/m1b.sql
-- M1-B (control, dte 1, 15:00-15:24 IST): one row per index and day. Read only.
WITH gm AS (
  SELECT DISTINCT ON (g.symbol, g.ts)
         g.symbol, g.ts, g.spot, g.straddle_atm, (g.ts AT TIME ZONE 'Asia/Kolkata') AS ist
  FROM gamma_metrics g
  WHERE g.symbol IN ('NIFTY','SENSEX')
    AND g.ts >= TIMESTAMPTZ '2026-03-07 18:30:00+00'
    AND g.ts <  TIMESTAMPTZ '2026-11-30 18:30:00+00'
    AND g.expiry_date - (g.ts AT TIME ZONE 'Asia/Kolkata')::date = 1
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::date NOT IN (DATE '2026-08-27', DATE '2026-09-29', DATE '2026-10-01')
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time >= TIME '15:00'
    AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time <  TIME '15:25'
  ORDER BY g.symbol, g.ts
), j AS (
  SELECT gm.symbol, gm.ist::date AS d,
         (gm.spot * v.atm_iv_avg / 100.0 * sqrt(1.0 / 252.0))
           / NULLIF(gm.straddle_atm / 0.798, 0) AS r
  FROM gm
  LEFT JOIN LATERAL (
       SELECT vs.ts, vs.atm_iv_avg FROM volatility_snapshots vs
        WHERE vs.symbol = gm.symbol AND vs.ts <= gm.ts AND vs.atm_iv_avg IS NOT NULL
        ORDER BY vs.ts DESC LIMIT 1) v ON true
  WHERE gm.straddle_atm > 0 AND gm.spot > 0
)
SELECT symbol, d,
       count(r) AS n_runs,
       round((percentile_cont(0.5) WITHIN GROUP (ORDER BY r))::numeric, 3) AS r_control,
       count(*) FILTER (WHERE r IS NULL) AS n_no_iv
FROM j
GROUP BY symbol, d
ORDER BY symbol, d;
```

## 6. Will not settle

Whether the straddle move is the right distance for a Board reader; the vendor's clock (Q2); any day other than dte 0 and the dte 1 control.
