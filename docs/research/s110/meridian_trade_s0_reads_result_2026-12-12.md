<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_s0_reads_result_2026-12-12.md -->
# MERIDIAN TRADE increment 2: results of the S0 reads of Sat 2026-12-12

Written 07:42 IST (read from the clock) by the engine lane. Tag: S0. All reads were run by the operator in the SQL editor as postgres, on unreserved index-days, and return counts, flags, times and dates only. It goes to the consultant with `meridian_trade_sc3_premium_contract_FREEZE_CANDIDATE_v2_2026-12-12.md`, whose section 5 item 1 it completes.

## 1. SENSEX second-expiry diagnostic (consultant's item D)

**What was counted:** every leg row of the non-front SENSEX expiry within 2 % of spot, 09:15 to 15:39 IST, 21 Sep to 30 Nov 2026. Each row has one reason, tested in order: no bid, no ask, crossed, spread too wide (the frozen rule), usable. 212,344 leg rows.

| Month | Leg rows | No bid | Crossed | Spread too wide | Usable |
|---|---|---|---|---|---|
| Sep (from 21st) | 27,132 | 0.3 % | 0.3 % | 8.4 % | 91.0 % |
| Oct | 89,946 | 5.2 % | 0.1 % | 2.5 % | 92.2 % |
| Nov | 95,266 | 0.3 % | 0.2 % | 6.8 % | 92.8 % |

No row has a bid and no ask.

**Findings:**
1. **The standing cause is the spread rule, on the legs 1 to 2 % from spot.** Spread too wide, 1 to 2 % from spot: 14.1 % (Sep), 4.4 % (Oct), 10.9 % (Nov). Within 1 % of spot: 2.7 %, 0.6 %, 2.6 %. The M2 fixtures place their short legs about 1 % out and long legs further, which is where this falls.
2. **October holds a separate episode: no bid on 20 % of rows in the "11 or more days to expiry" group** (4,542 of 22,576), in almost equal numbers for calls and puts and for both distance groups (1,166 / 1,171 / 1,102 / 1,103). That evenness reads as whole runs arriving with no bids, a data condition, and not as thin trading at particular strikes. **Which days and runs is not measured; this is an inference from the counts.**
3. **At leg level there is no month-by-month deterioration** (91.0, 92.2, 92.8 % usable). M2's worse November at structure level comes from the wide-spread rows at 1 to 2 % (10.9 % in November against 4.4 % in October), where one unusable leg voids a whole three- or four-leg mark.
4. The split by days to expiry is uneven month to month (November "4 to 7 days", puts 1 to 2 % out: 11.1 % too wide). Nothing further is read into it.

**Consequences, per the consultant's decision:** no threshold, fixture or cohort rule changes. The disclosure at selection and the exclusion of SENSEX second expiry from the default research cohort stand. The October no-bid episode is added to the named data-integrity items (section 4).

## 2. Wall encounters (M5 and M5b; consultant's item C)

Eight free index-days with live labels: NIFTY 2, 3, 9, 10 Dec; SENSEX 30 Nov, 4, 7, 11 Dec. About 300 grid points per wall per index. Spot per grid point from the per-cycle history, chosen by the tape's own rule (latest run whose time, floored to the grid, is at or before the point).

**Board wall against tape wall, every grid point:**

| | Same strike | Different strike |
|---|---|---|
| NIFTY call | 244 | 56 (18.7 %) |
| NIFTY put | 261 | 39 (13.0 %) |
| SENSEX call | 226 | 69 (23.4 %) |
| SENSEX put | 271 | 24 (8.1 %) |

**Grid points with spot within one strike step of the BOARD wall: 189** (NIFTY call 21, put 53; SENSEX call 77, put 38). Evidence state at those points:

| State | Points | Share |
|---|---|---|
| Matching tape label, QUIET | 92 | 48.7 % |
| Matching tape label, THINNING | 20 (all SENSEX) | 10.6 % |
| Matching tape label, HIT or ABSORBED | 0 | 0 |
| Matching label but NO_READ ("flow not yet evaluable" 48, "insufficient history" 18) | 66 | 34.9 % |
| `WALL_DEFINITION_MISMATCH` (tape wall is another strike) | 11 | 5.8 % |

- So at a Board-wall encounter a usable, matching tape read existed on 112 of 189 points (59.3 %).
- The walls differ on 8 to 23 % of all grid points but on only 5.8 % of near-wall points.
- One `CROSSED_BETWEEN_SAMPLES` (SENSEX put). Entry kinds at the tape's walls: spot approached 27, wall moved to spot 8, first point of the day 5; the rest continuing.
- **Limits:** four days per index. "Matching" here means same strike and same grid point; availability time is not proven (section 3). The first M5 query matched nothing because `tape_live_wall.chain_run_ts` never equals `gex_cycle_history.chain_ts` (0 of 1,190); the join was replaced by the grid rule.

## 3. Write times (the as-of rule)

- Every source table has a write-time column: chain, per-strike gamma, per-cycle history and spot `created_at`; futures `captured_at` and `loaded_at`; tape `as_of`.
- Lag, one free day per index (write time minus the run's own time): per-strike gamma median 12.9 s / max 23.9 s (NIFTY 10 Dec), 22.3 s / 30.3 s (SENSEX 11 Dec); per-cycle history 47.9 s / 58.2 s and 59.1 s / 64.0 s. The chain table's own lag was not measured.
- **Tape `as_of` equals the grid point on all 300 label rows read. It is a nominal time, not a write time.** Consultant's decision: a true write time for new labels; nothing invented for old ones. Draft DDL (`written_at`, set by the database) is with the tape lane for review; not applied.

## 4. Named data-integrity items

1. **2026-10-21.** Marked "Normal trading day" in `trading_calendar` (row created 2026-06-26). The exchange's 2026 holiday list (NSE circular FAOP71777) has 20 Oct (Dussehra), 10 Nov and 24 Nov and does not list 21 Oct, so the calendar row agrees with the exchange. Rows that day, each index: chain 0, per-strike gamma 0, per-cycle history 0, spot 1. **So a trading day with no capture. Cause not read.** Kept as a named gap; not a holiday, not filled.
2. **October 2026, SENSEX second expiry, no-bid runs** (section 1, finding 2). Days and runs not identified.
3. `tape_live_wall.chain_run_ts` and `gex_cycle_history.chain_ts` are different clocks. Asked of the tape lane which time it is.

## 5. Gross-pin parity (M6)

First check passed on the latest SENSEX run (11 Dec): leader, runner-up and both shares equal exactly. The full-session gate is a flags-only per-cycle log, approved by the operator 12 Dec 07:41 IST ("I agree if you do"): SENSEX Mon 14 Dec, NIFTY Wed 16 Dec. Not yet applied at the time of writing.
