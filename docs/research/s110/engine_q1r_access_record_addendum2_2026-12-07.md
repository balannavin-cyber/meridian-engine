<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum2_2026-12-07.md -->
# Engine lane: accesses to Q1-R sample days, second addendum (S110)

**Written:** Mon 2026-12-07 10:29 IST (clock read), engine session S110, **before** any of the reads in section 6 were run. Section 7 added 16:33 IST; 7.4 added 17:22 IST; 7.5 added 20:20 IST and completed Tue 2026-12-08 02:48 IST. Continues `engine_q1r_access_record_2026-12-05.md` (sections 1 to 4) and its first addendum (section 5). Both are unchanged.

**Sample days touched today, from section 3 of the frozen text:** NIFTY 4 Dec and 7 Dec are the controls for the NIFTY expiry of Tue 8 Dec. SENSEX 7 Dec is **not** in the sample (its controls for 10 Dec are 8 and 9 Dec). NIFTY 9 Dec is **not** in the sample (the controls for the NIFTY expiry of 15 Dec are 11 and 14 Dec).

**Rule the engine applies today:** on a NIFTY sample day, a read may return counts, timestamps, statuses and classifications, and nothing that is a price, a gamma, a pin, a wall or a quote. SENSEX 7 Dec is read without that limit.

## 6. Reads planned for Mon 7 Dec (each checked against section 7 of the frozen text first)

| # | Read | Days and symbols | What it returns |
|---|---|---|---|
| 6.1 | `gex_cycle_history`, SENSEX, 7 Dec: rows by `expiry_date`, `wall_window_kind`, `wall_move_status`, with counts of non-null walls and figure | SENSEX 7 Dec only (not in sample) | counts and the two provenance labels; no strike |
| 6.2 | `gex_run_v2`: distinct runs per IST day, symbol and rule version, 23 to 30 Nov | before 1 Dec only | counts |
| 6.3 | `hist_spot_bars_1m`, 7 Dec 15:10 to 15:35 IST, both symbols: which minute slots exist | NIFTY 7 Dec (control) and SENSEX 7 Dec | slot times and counts; **no open, high, low or close** |
| 6.4 | Dhan 1-minute index bars 15:20 to 15:46, after 16:20 IST | **SENSEX 7 Dec only**, full OHLCV. NIFTY is deferred to Wed 9 Dec (not a sample day) | SENSEX prices |
| 6.5 | `logs/cas_recon.log`, the 08:50 run of 7 Dec (range 30 Nov to 6 Dec, both symbols) | NIFTY 1 Dec (expiry), 4 Dec (control); SENSEX 1, 2, 3 Dec | the header, the MATCH / MISSING / MISMATCH counts, and for each listed line its first three fields only (class, date, symbol); **prices stripped by the command** |
| 6.6 | `v_cycle_health_daily` for the eight `tape_live_*` products, 7 Dec; `tape_live_cycle` rows per grid point (min / median / max) and epochs, 7 Dec | NIFTY 7 Dec (control), SENSEX 7 Dec | statuses, counts, reasons |
| 6.7 | Box measurement (`free`, `uptime`, `ps`, `vmstat`) and the count of `gamma_v2_status=` values in the runner log | none (no market data) | memory, CPU, process sizes, status counts |

Tue 8 Dec (NIFTY expiry): execution health of H1-B only, as section 4 of the first record. Nothing else of that day is read.

## 7. Unplanned reads on Mon 7 Dec (runner failures 15:05 to 15:30 IST)

**7.1 16:29 IST. `script_execution_log`, all failed runs of 7 Dec, and the runner log's FAILED lines.** Statuses and error text only: the runner, `compute_gamma_metrics` and `compute_volatility_metrics` failed on SENSEX, and `write_gex_cycle_history` failed on NIFTY ("division by zero"), on the cycles 15:05, 15:15, 15:20, 15:25 and 15:30. No price, gamma, pin or wall. Checked against the rule above: within it.

**7.2 16:29 IST. A breach of the rule above, by the engine's command.** The engine's step 13 printed the 40 runner-log lines before the first FAILED line, without excluding NIFTY. They contain the stdout of `compute_gamma_metrics NIFTY` for the **NIFTY 7 Dec 15:05 run** (a control day for 8 Dec), seen by the operator and the engine chat: `gex_strike_snapshots` and `gex_strike_v2` row counts (134), `gamma_v2_status=OK`, net GEX, gamma concentration, flip level and distance, gamma zone, ATM straddle with its slope and velocity, OTM OI velocity, regime, expansion probability, VIX, max-gamma strike, pin-risk score. These are vendor-gamma (V1) figures for one run of a control day, of the kind listed in section 3 of the first record. No own-solved gamma, no quote. **The command was not checked against the rule before it was sent; that is the error.** Whether the day's treatment changes is the expiry lane's to record.

**7.3 16:34 IST, within the rule:** `option_chain_snapshots` and `gex_strike_snapshots` for **SENSEX** 7 Dec 14:55 to 15:45 (SENSEX 7 Dec is not in the sample); for NIFTY, only the count of `gex_cycle_history` rows per 5-minute slot 14:55 to 15:45, with no value. 17:12 IST: SENSEX chain spot against SENSEX 1-minute bars, 14:50 to 15:30 (SENSEX only).

**7.4 18:36 IST (run): the SENSEX backfill read NIFTY rows without showing them.** `s110_backfill_sensex_20261207.py` took India VIX as of each of the five SENSEX runs (15:05, 15:15, 15:20, 15:25, 15:30) from the **NIFTY 7 Dec** `volatility_snapshots` row of the same cycle (`india_vix`, `vix_change`, `vix_regime`, `raw->>stale_vix`), because India VIX is market-wide and a live fetch would stamp the evening value. The script printed counts and return codes only; the values went into the SENSEX `volatility_snapshots` and `gamma_metrics` rows it wrote and into its own log files, which the engine has not read. India VIX is computed from NIFTY option prices, so this is listed as a use of a control day's market-wide figure. Readback of the backfilled SENSEX rows was counts only.

**7.5 Done (Tue 2026-12-08, started 01:37, finished by 02:48 IST): the history backfill rebuilt and wrote NIFTY 7 Dec rows without showing them.** `backfill_cycle.py history --day 2026-12-07 --symbol NIFTY --apply --age-tolerance 0.21`: (a) its proof rebuilt every existing NIFTY 7 Dec `gex_cycle_history` row (82) from the stored inputs and compared each with the stored row inside the script; it printed only `rows_compared=82 of 82 rows_with_difference=0` and `PROVEN`; (b) it wrote the five missing NIFTY rows (15:05, 15:15, 15:20, 15:25, 15:30), printing only `written=5 history_rows_now=87 backfilled_rows_on_day=5`. No NIFTY value was printed or read by the engine or the operator. The rows are derived from vendor-gamma tables, not from the Q1-R source (`option_chain_snapshots` quotes), and are marked `writer_version '+backfill_cycle'`. The output log `~/s110/bf_NIFTY_apply.log` on the production box holds counts only. Listed so the expiry lane can record it.
