<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum96.md -->

# MERIDIAN TRADE experiment register — addendum 96 (Mon 21 Dec 2026, 10:59 IST, read from the clock)

**OPEN-1G: the layout was probed and the script is built and tested. Not frozen. Not run.**

## 1. State

The operator pasted two probes (10:53 and 10:56 IST). He has **not** written "freeze". The script was written ahead of the word so that no time is lost; **it is not to be run until the operator writes "freeze"**, and the text is unchanged (sha256 `f8a56dad51a5dedfb5f4a015a25cda54af5338f8289a575a7a6b39882b2a8c75`).

## 2. What the probes showed (names, counts and times only; no value)

`hist_gamma_metrics`, 16 columns: id, instrument_id, symbol, bar_ts, trade_date, spot, net_gex, gamma_concentration, flip_level, flip_distance, flip_distance_pct, straddle_slope, regime, gamma_zone, expansion_probability, created_at.

| | NIFTY | SENSEX |
|---|---|---|
| Bars, 1 Apr 2025 to 30 Mar 2026 | 91,325 | 91,136 |
| Days | 244 | 244 |
| `net_gex` missing | 0 | 0 |
| Days with a bar labelled 09:15 to 09:55 | 243 | 243 |
| Labels on 10 Jun 2025 | 09:15:59 to 15:30:59 (376 bars) | 09:15:59 to 15:28:59 (374 bars) |

The labels are the Indian clock at second 59 written as +00:00, the same convention as the one-minute bar tables used by OPEN-1X.

## 3. Choices made in the build, before any result (none changes the text)

1. **"The last bar at or before 09:55"** is built as the last bar that had **closed** by 09:55: labels 09:15:59 to 09:54:59. The bar labelled 09:55:59 covers the minute after 09:55 and is not used. This is the stricter of the two readings.
2. **Only the sign leaves the database** (`sign(net_gex)`), never the value. A zero has no state.
3. **`regime` and `gamma_zone` are not read.** The text fixes the test on the sign of net gamma.
4. **The gap an entry** counts an entry with a coloured candle and at least one position; a side that was not opened counts as nothing. This is the same accounting as OPEN-SIDE less MIRROR in OPEN-1 and OPEN-1X.
5. **The thirteen weeks** take the stored entry sheet's H1 by (week, sessions left): POS or NEG; UNKNOWN, LATE, MISSING and LEFT OUT are left out and counted.
6. **The 95th percentile** is by nearest rank over the 2,000 shuffles; "above" is strictly above.

## 4. The build

`run_open1g.py` (sha256 `ee85ca3b74e133f377d7b4910071e61ea1277fd351c5ff623104a03b7577d754`), `tests/test_open1g.py` (`e7597284dca60d5e1b2d563b71aac5f4f732cfd93f930640f43e8c1cec93f874`): 4 cells pass; 30 of 30 planted faults caught. It refuses to run unless the definition and both registered entry files match their hashes. One database read an index (two in all), of the year only. No query aliases a column `t` (tested). It writes `runtime/s1/OPEN1G-result.json`.

## 5. What it cannot see

The thirteen-week cells have 46 entries an index before any are left out; a cell can fall under 15 in a state and be "too few". The year's series is a backfill; its sign near zero is unreliable (text, section 7).
