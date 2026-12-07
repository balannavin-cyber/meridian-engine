<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/expiry_extraction_record_2026-12-02.md -->
# Q1/Q2 extraction record (MR-EXP1, Wed 2026-12-02)

Counts only: no price, IV or greek was read by the lane. Source: the operator's paste of `cut -f1-8 manifest.tsv` and Claude Code's step 4 report, 2026-12-02 05:25 IST.

## Run

| Run | When (IST) | Script | Result |
|---|---|---|---|
| 1 | Tue 1 Dec, to 23:14 | `d3289306…` | 140 of 260 day-pulls, then STOP: statement timeout on NIFTY 2026-09-14 (exchange holiday) |
| 2 | Tue 1 Dec 23:16 | `d3289306…` | same statement, same timeout, first after step 0 |
| 3 | Tue 1 Dec 23:37 → 23:49 | `7c666b04…` (amendment 1) | **PASS:** exit 0, `EXTRACT DONE: 260 manifest lines`, manifest sha256 `149f185c91d878f62c6db3848aca018b94826335d5782e27eef364eea08135fc`, 261 lines, no STOP |

Totals: `hocs` 116 day-pulls, 94 with rows, 3,149,846 rows; `ocs` 134, 124 with rows, 4,813,752 rows; `bars` 5, 343,872 rows; `spotbars` 5, 2,091 rows. Slowest statement 15.6 s (limit 30 s). 823 MB in `~/expiry_data/q1q2` on the box. Script committed alone: `meridian-engine` branch `expiry/q1q2` `e89df90`, pushed.

## Expiry days present (front expiry = the day)

| Gate / sample | NIFTY | SENSEX |
|---|---|---|
| (a) vendor bars + snapshots | 2026-03-24: bars 376 minutes; snapshots 9 stamps, 09:15–09:56 | 2026-03-25: bars 375 minutes; snapshots 75 stamps |
| (b1) `historical_option_chain_snapshots`, 03-31 → 06-03 | **9:** 04-07, 04-13 (Mon), 04-21, 04-28 (35 stamps), 05-05, 05-12, 05-19, 05-26, 06-02 | **9:** 04-02, 04-09, 04-16 (*), 04-23, 04-30, 05-07, 05-14 (*), 05-21, 05-27 (Wed) |
| (b3) `option_chain_snapshots`, 08-26 → 11-30 (seen days left out) | **12:** 09-01, 09-08, 09-15, 09-22 (77 stamps), 10-06, 10-13, 10-19 (Mon), 10-27, 11-03, 11-09 (Mon), 11-17 (78), 11-23 (Mon) | **12:** 09-03, 09-10, 09-17, 09-24, 10-08, 10-15, 10-22, 10-29, 11-05, 11-12, 11-19, 11-26 |
| Q2 period R1 (March to June) | 10 (03-24 and the 9 above) | 10 (03-25 and the 9 above) |

Every count is above the floors (Q1: 4 expiry days a gate; Q2: 5 an index and period). NIFTY's 2026-03-30 expiry (moved from the 31st, a holiday) has no snapshot rows.

## Found in the counts, to settle in the run script (before it meets the data)

1. **(*) Two cadences in `historical_option_chain_snapshots`.** On 2026-04-16 (both indices) and 2026-06-03 (SENSEX) the day has 375 stamps on the whole minute, 09:15:00–15:29:00, and about 62 rows a stamp; normal days have 70–85 stamps at irregular seconds and about 450–600 rows a stamp. 2026-05-14 has 275–277 stamps and about 470 rows a stamp, so it looks like both at once. The table has a `source` column that the extract did not pull. SENSEX 04-16 and 05-14 are expiry days in gate (b1). The rule for them goes in the run script, written before it reads a price; a counts-only read of `source` on those days settles what they are.
2. **Rows on an exchange holiday.** `option_chain_snapshots` has rows on 2026-10-02 (Gandhi Jayanti, a trading holiday), 83 stamps of the usual 08:50–15:40 shape. Q1's controls are "sessions", so a holiday is not one; the run script takes sessions from the exchange holiday list, not from the presence of rows. For the engine: the chain writer stores rows on a holiday (intake).
3. **Gaps, not holidays:** `option_chain_snapshots` has no rows on 2026-10-21 (recorded: Dhan data API lapse, `sql/2026-10-12_s97_applied_reconstructed.sql`). `historical_option_chain_snapshots` has none on 03-17 to 03-19, 03-26, 03-30, 05-28 or NIFTY 06-03, and one stamp only on 03-16 (SENSEX) and 03-27.
4. **Clocks as expected:** snapshot stamps are real UTC (09:15–15:26 IST for March to June; 08:30–15:40 IST for August to November). Bar labels are IST written as UTC (09:15–15:30), spot bars 09:00 or 09:07 to 16:00.

## Finding 1 settled (operator's counts-only read, 2026-12-02 05:28 IST)

| Day | Index | `source` | Rows (all expiries) | Stamps | IST |
|---|---|---|---|---|---|
| 04-15 | NIFTY / SENSEX | `ingest_option_chain_local` | 36,750 / 41,426 | 75 / 77 | 09:17–15:25 |
| **04-16** | NIFTY / SENSEX | **`breeze_backfill_s35`** | 61,899 / 45,731 | 375 / 375 | 09:15:00–15:29:00 |
| 05-13 | NIFTY / SENSEX | `ingest_option_chain_local` | 33,840 / 31,820 | 72 / 74 | 09:15–15:26 |
| **05-14** | NIFTY / SENSEX | `ingest_option_chain_local` | 129,250 / 119,110 | 275 / 277 | 09:15–15:27 |
| **06-03** | SENSEX | **`breeze_backfill_s44`** | 21,345 | 375 | 09:15:00–15:29:00 |

- **04-16 and 06-03 are a different source** (corrected 05:45 after reading the writer): a one-minute backfill from ICICI Breeze. The writer is in git history, not in the tree: `fill_2026_04_16_breeze_v3.py`, commit `bc1cb85` (md5 `5eae3849776ec2a6061ed2100ecb0e13`, matching the Topology register), later git-ignored (`656781f`). It stores, per strike and minute, `ltp` = the minute bar's close, `oi` and `volume`, for 31 strikes around a fixed anchor spot and three expiries. **It writes no `spot`, no `iv` and no greeks** (`:242-283`). The System Map already records this (`MERDIAN_System_Map.md:1661`: "no spot and no greeks"; SENSEX 2026-04-16 "has no `oi` either"). The s44 writer for SENSEX 06-03 is not in git; the same register line records the same shape. The 05:30 reason given to the operator ("IV of unknown origin") was wrong: there is no IV. **Ruled D13 (operator, 05:34): excluded from gate (b1) and from Q2.** Effect: SENSEX loses expiry day 04-16, so (b1) SENSEX 8 and Q2 R1 SENSEX 9. The promised descriptive line for SENSEX 04-16 cannot be computed: with no spot there is no forward band, with no OI no pin, with no IV nothing for Q2. The record says "not computable from this source" instead.
- **05-14 is the live writer at a faster cadence** (about one stamp a minute), not a second source. The run script takes runs "one per five minutes at the source's timestamps" as: the first stamp in each 5-minute slot from 09:15 IST. On ordinary days that keeps nearly every stamp; on 05-14 it keeps one in about four.
