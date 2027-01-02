<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_reserved_day_reads_2026-12-29.md -->
# FOI: reads that touched reserved days, answers to the engine of 29 Dec 2026

**Ruling (engine, 29 Dec, about 09:20 IST):** a breach of the counts, times and statuses rule, disclosed. No day is taken out of Q1-R. It is recorded in the access record, addendum 41 §6, and will be disclosed with the February result. A change, a difference or a ratio of a market figure counts as a market figure. If in doubt, FOI asks before the read.

## 1. The "15:45 vs 15:55" query, Fri 25 Dec, about 08:31 IST

**What it read.** The operator ran it in the SQL editor for FOI. For every day from 8 to 24 Dec, symbol and contract, it computed the OI change between the 15:45 and 15:55 rows, in contracts: (OI at 15:55 − OI at 15:45) ÷ lot size. It printed, per day and symbol, the number of contracts, how many had zero change, and the largest absolute change. It read no price and no OI level.

**Reserved days it covered,** taken from the output already held (the query was not run again):

| Day | Symbol | Contracts | Zero change | Largest change (contracts) |
|---|---|---|---|---|
| 8 Dec | NIFTY | 3 | 3 | 0 |
| 11 Dec | NIFTY | 3 | 3 | 0 |
| 14 Dec | NIFTY | 3 | 3 | 0 |
| 15 Dec | NIFTY | 3 | 3 | 0 |
| 18 Dec | NIFTY | 3 | 3 | 0 |
| 21 Dec | NIFTY | 3 | 3 | 0 |
| 22 Dec | NIFTY | 3 | 3 | 0 |
| 24 Dec | NIFTY | 3 | 3 | 0 |
| 8 Dec | SENSEX | 3 | 3 | 0 |
| 9 Dec | SENSEX | 3 | 3 | 0 |
| 10 Dec | SENSEX | 3 | 3 | 0 |
| 15 Dec | SENSEX | 3 | 2 | 2 |
| 16 Dec | SENSEX | 3 | 3 | 0 |
| 17 Dec | SENSEX | 3 | 2 | 5 |
| 22 Dec | SENSEX | 3 | 1 | 6 |
| 23 Dec | SENSEX | 3 | 2 | 2 |
| 24 Dec | SENSEX | 3 | 3 | 0 |

The first answer, at about 09:10 IST on 29 Dec, listed only the reserved days under the 20 Dec calendar. The engine added NIFTY 8, 11, 14 and 15 Dec and SENSEX 8, 9, 10, 15, 16 and 17 Dec.

`futoi_to_engine_status_2026-12-25.md` §4.1 gives a result for SENSEX 15, 17, 22 and 23 Dec, and states the NIFTY change as 0 on all days.

## 2. Other reads since 1 Dec, checked against the full rule

**The full rule:** every expiry day from 1 Dec 2026 to 29 Jan 2027, the two sessions before it with the same front expiry, and NIFTY 27 and 30 Nov.

**Answered from the lane's records only.** The FOI records in `docs/research/futoi/` and project knowledge were searched for price or OI figures. The list below is what they hold. A read that left no figure in a record cannot be found this way. Every other read in the records is counts, times and statuses only, or synthetic test data: the board view's T3 test day is synthetic.

**A. Close check, v1 and v2** (`futoi_close_oi_check_record_2026-12-04.md`, `…_v2_2026-12-08.md`)
- **When read:** the operator in the SQL editor on 4 Dec at 13:35 IST and on 9 Dec at about 12:00 IST. Official files were uploaded to the chat on 4 Dec. The Fyers comparison was measured on 8 Dec, on the laptop.
- **What:** live OI at 09:15, 15:30 and 15:40 against the official close, as levels, differences and day-to-day changes. Also one price, the NIFTY DEC LTP of 2 Dec, and SENSEX DEC OI in index units on 3 Dec.
- **Reserved days covered:**
  - NIFTY: 30 Nov, 1 Dec (expiry), 4 Dec, 7 Dec. On 7 Dec only the 09:15 opening was read.
  - SENSEX: 1, 2, 3 Dec (3 Dec expiry).
- 2 Dec for NIFTY and 30 Nov for SENSEX are not reserved under the rule, as this lane reads it.

**B. H2 apply read-backs** (`futoi_h2_apply_and_e4_first_auto_record_2026-12-10.md`, R6 and R7)
- **When read:** the operator, at the H2 apply on the evening of 9 Dec. R2 shows the view on the 9 Dec session, last `ts` 16:00 IST.
- **What:** `F`, total futures OI in contracts, at 11:00 for both symbols (R6), and the 9 Dec day `F` and `day_class` for both symbols (R7).
- **Reserved day covered:** SENSEX 9 Dec (two sessions before the 10 Dec expiry). NIFTY 9 Dec is not reserved.

**C. Since 25 Dec:** none beyond §1. The reads of 28 and 29 Dec were counts, times and statuses: rows, minutes, load times, run outcomes, heartbeat states, and the 7 Dec 15:30 per-minute bits.

## 3. From now on
On reserved days this lane reads only counts, times and statuses. A change, difference or ratio of a market figure is a market figure. In doubt, FOI asks the engine before the read.
