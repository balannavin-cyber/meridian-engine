# Runbook: backfill one day's cycle products (`backfill_cycle.py`)

**Owner:** engine lane. **Created:** S110, 2026-12-07 (operator approval 18:48 IST: "a standing backfill
script that can be run should something go wrong"). **Status:** stage 3 built; stages 1, 2 and 4 to be folded in.

## When to use it

A cycle ran but some of its products were not written (a step failed, a view raised, a bad input was later
repaired). The tool rebuilds only what is **missing**, from data that **exists**, with the production code.

It does **not** recover a chain run that never arrived. Without the vendor snapshot there is no vendor gamma;
any rebuild would need the own solve, which is not approved for production. It cannot write tape rows
(`tape_w` writes today only).

## Stages

| Stage | What | State |
|---|---|---|
| 1 | Chain runs with a zero or missing spot: fill from `hist_spot_bars_1m`, close of the minute before, only if that rule holds exactly on the day's good neighbouring runs | S110 one-off SQL (`sql/2026-12-07_s110_spot_fill_sensex.sql`); to be folded in |
| 2 | Re-run `compute_gamma_metrics_local.py` and `compute_volatility_metrics_local.py` per run, oldest first, India VIX as of the run (never a live fetch) | S110 one-off script; to be folded in |
| 3 | Missing `gex_cycle_history` rows | **`backfill_cycle.py history`** |
| 4 | Futures OI (`futures_oi_1m`) from Fyers | after the vendor decision; needs a backfill role (futures-OI lane sign-off) |

## Stage 3: how it works

The history writer reads six views that hold only the newest run. The tool reads each view's **live text**
(`pg_get_viewdef`) at every run, replaces only its newest-run block with one named run (and `now()` in
`v_gex_max_pain` with the time the row would have been written: the run's `ts` plus the day's median write
delay), and runs the unchanged writer's `build_row` on those reads, as `merdian_ro` through `bin/roq.sh`.
If a view's newest-run block cannot be found exactly once, it refuses: the view changed and the scoping must
be re-checked.

## Steps (production box, bash, outside 08:30-15:50 IST on a weekday, from `~/meridian-engine`)

```bash
whoami; hostname; TZ=Asia/Kolkata date
( ulimit -v 700000; python3 backfill_cycle.py history --day YYYY-MM-DD --symbol SENSEX --check )
( ulimit -v 700000; python3 backfill_cycle.py history --day YYYY-MM-DD --symbol SENSEX --prove )
( ulimit -v 700000; python3 backfill_cycle.py history --day YYYY-MM-DD --symbol SENSEX --apply )
```

1. `--check` writes nothing: counts, the missing runs, each live view resolved, one scoped read of each view.
   Must end `CHECK OK`.
2. `--prove` writes nothing: rebuilds **every existing row** of that day and symbol and compares each column
   with the stored row. Prints counts and column names only (safe on a Q1-R reserved day). Must end `PROVEN`.
   `snapshot_age_min` may differ by one rounding step (0.1); nothing else may differ.
   **S110 ruling (2026-12-07 20:55 IST): use `--age-tolerance 0.21`.** Evidence: the first SENSEX proof
   (82 rows) matched every column exactly except `snapshot_age_min` on 2 rows (10:10:06, 11:05:05), stored
   0.8 against 1.0 at write time: the writer reads its views ~10-12 s before it writes the row, so `created_at`
   is not the read moment. `snapshot_age_min` of a backfilled row is an estimate (run ts + the day's median
   write delay) and is recorded as such.
3. `--apply` proves again, then writes only the missing rows, marked `writer_version = '<live>+backfill_cycle'`.
   It refuses if any target row appeared meanwhile. Prints `written=N` and `DONE`.
4. The next 16:25 IST reconciler pass finalises `pin_state` and `held_for_cycles` for that day, the
   backfilled rows included.

Record each use in the day's contamination row (or a new one) and in the session's close inputs.

## Evidence the scoping is right (S110, 2026-12-07)

- The seven live view texts (read 19:36 IST) were recreated on a scratch PostgreSQL; `pg_get_viewdef`
  reproduced **all seven live md5s**, so the scratch column types match production.
- Run A loaded and read through the live views while it was the newest run; then a newer run B loaded. The
  scoped copies for A returned **exactly** the earlier rows (0 rows differing either way) for all seven views;
  the unscoped view differed (control). Max-pain age with `now` = ts + 64 s read 1.1 minutes, fresh.
- `tests/test_backfill_cycle_scoping.py`: 6 offline cells (anchors, untouched tail, `now()`, nested views,
  refusal on a changed view, refusal of a non-id literal).

## Not covered

- The read role's privileges are shown by `--check`, not assumed.
- A view changed in a way that keeps its anchors but alters the meaning of "newest run" would not be refused;
  `--prove` on existing rows is the guard against that.
