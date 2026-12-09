# Fyers futures table: OI coverage, unit and alignment against the vendor series (2026-11-18)

**Provenance.** The queries were written by Claude and run by the operator in the Supabase SQL editor, because `merdian_ro` has no select on any `fyers_*` table (§6 of `docs/research/futoi/futoi_oi_source_reads_2026-11-18.md`). Results were pasted into chat. They were not run through `roq.sh` and are not covered by the closed M1/M2 `SHA256SUMS`. Nothing here is a pre-registered test. **No verdict is attached to anything below.** The first read (columns, sample rows) used `order by 1 desc` on JSON text, so its three rows are an arbitrary slice from 2026-04-07, not the latest rows.

## 1. The table

`public.fyers_futures_bars_1m`: `underlying text, symbol text, expiry_date date, ts timestamptz, open, high, low, close numeric, volume bigint, oi bigint, source text`. All sampled rows have `source = fyers_expired`; the coverage read returned only that source. Timestamps are real UTC: the 15:29 IST bar is stamped `09:59:00+00`.

## 2. Coverage by month (every symbol-month group, from the coverage read)

| | NIFTY | SENSEX |
|---|---|---|
| First / last bar | 2025-01-31 / 2026-10-27 | 2025-02-10 / 2026-10-29 |
| `oi` non-null | every row, every month | every row, every month |
| `oi = 0` rows | 2 (both in 2026-09) | 2,528: 2025-02 to 2026-01 (worst 2025-03: 696 of 8,940), plus 3 in 2026-09 and 2 in 2026-10 |
| Contracts per month (`n_sym`) | 3-4 in most months; **2 in 2026-09, 1 in 2026-10** | 3-4 in most months; **2 in 2026-09, 1 in 2026-10** |

Rows per month are days × 375 × the number of contracts live, so the table holds the near, next and far contracts. The monthly counts show only that. Whether the zeros are real or missing is not established. **No Fyers futures bar exists after 2026-10-27 (NIFTY) or 2026-10-29 (SENSEX);** the Dhan snapshot table carries no OI (§5 of the repo file), so no futures OI source exists from 2026-10-30.

## 3. Unit check, NIFTY (C2-style)

Query: per `expiry_date`, rows with `oi > 0`, how many are whole multiples of 75, of 65, and of neither.

- 437,053 rows with `oi > 0`. Under a date-based lot rule (75 up to 2025-12-30, 65 after), 23,421 (5.4 %) were not multiples. That rule was wrong, as the next point shows.
- **Per contract, `neither` is 0 on all 19 contracts.** The 9 contracts expiring 2025-04-24 to 2025-12-30 are 100 % multiples of 75. The 10 contracts expiring 2026-01-27 to 2026-10-27 are 100 % multiples of 65. The few multiples of the other lot in each row match the expected 1 in 13 (least common multiple 975).
- So the lot change applies **by contract**, not by date: the 2026-01-27 contract was already a multiple of 65 throughout, including during December 2025.

`oi` is an index-unit quantity, the same kind as the vendor series. Not checked: SENSEX; whether a given contract's lot ever changes within its life.

## 4. Level and clock alignment against the vendor series, NIFTY

Vendor rows: `hist_future_bars_1m`, instrument id prefix `9992f600`, `contract_series` 1-3, bar stamps `HH:MM:59` (IST written as UTC). Fyers rank = position among Fyers contracts with `expiry_date >=` the session date, ordered by expiry. The vendor table has no expiry label (NULL), so rank is the only join key.

**At the 15:29 close, series 1:** 246 of 246 shared sessions equal to the integer (maximum relative difference 0).

**Intraday, Fyers `HH:MM` against vendor `HH:MM:59` at offset 0 (same minute), `n_equal / n`:**

| Time (IST) | Rank 1 | Rank 2 | Rank 3 |
|---|---|---|---|
| 10:00 | 246 / 246 | 243 / 244 | 226 / 227 |
| 12:00 | 246 / 246 | 236 / 237 | 194 / 196 |
| 14:00 | 247 / 247 | 243 / 243 | 192 / 195 |
| 15:29 | 246 / 246 | 245 / 246 | 241 / 245 |

At offsets of ±1 minute, rank 1 matches 96-168 of 246 at 10:00 and 12:00, and more at 14:00 (242/247 at -1) and 15:29 (201/204 at +1). Presumably OI is unchanged between consecutive minutes more often later in the day; this was not examined. Offset 0 is the only offset that is exact at all four times for rank 1. The worst offset-0 cell is 98.4 %.

## 5. What this supports, and what it does not

**Supports.** For NIFTY, `fyers_futures_bars_1m.oi` continues the vendor OI series exactly where they overlap (2025-04 to 2026-03): same unit, same minute alignment at the four times sampled, lot assigned by contract.

**Does not cover.**
- SENSEX (the vendor SENSEX futures series covers 5 months only).
- Contracts and sessions outside the overlap: 2026-04 to 2026-10 has no vendor series to compare against.
- **F as used in M1/M2 is series 1+2+3.** The Fyers table has only 2 contracts in 2026-09 and 1 in 2026-10, so F cannot be built for those months from this table.
- Bar volume units (not examined).
- One session in the vendor window (247) did not appear in the close comparison (246); which one is not identified.
- Whether `oi = 0` rows are real.

## 6. Consequence for a forward pre-registration

Any forward test using this table covers 2026-04 to 2026-10-27 at most (through 2026-08 for the full series 1+2+3), which lies inside the sealed Stage 1 holdout (2026-04 onward). It needs its own pre-registration that fixes what is read, the number of looks and the primary estimate before any row is read. The 7.3 synthetic-forward candidate needs a chain with solved Greeks over the same months; whether the Fyers chain carries them is not examined.
