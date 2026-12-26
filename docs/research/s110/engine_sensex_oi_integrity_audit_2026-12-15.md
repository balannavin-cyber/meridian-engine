# SENSEX open-interest integrity audit — record (15 Dec 2026)

**Written:** 15 Dec 2026, 07:25 IST (engine lane, S110). Ruling S110-15-3. **Status:** scale established; cause and downstream effect open.

## How it was found

The PA-1b replay timelines (14 Dec) showed SENSEX open interest at a strike returning several times a day to exactly its first value of the day.

## Reads (all read-only, `bin/roq.sh`, production box, run by the operator on 15 Dec before 08:30 IST)

| Step | Scope | What it counted |
|---|---|---|
| 1 | 16 Nov 2026, front expiry, both indices | per snapshot: rows, rows with the day's first open interest, rows with the day's first bid |
| 2 | every weekday 24 Aug–26 Nov, both indices, all expiries added together | snapshots whose open-interest total equals the day's first |
| 2b | every weekday 26 Aug–14 Dec, both indices, the two nearest expiries separately (entered in Q1-R access record addendum 11 before the run) | the same, per expiry |

## Findings

1. **Whole book, live quotes.** On 16 Nov, 22 of the 77 SENSEX front-expiry snapshots from 09:20 carried, on all 488 rows, the open interest of the 09:00 snapshot, while only 22 of 488 bids were unchanged. NIFTY that day: none.
2. **Four days only.** Stale snapshots, front expiry ; next expiry, of 77 each:

| Day | 19 Nov expiry | 26 Nov expiry |
|---|---|---|
| 16 Nov | 22 | 22 |
| 17 Nov | 23 | 28 |
| 18 Nov | 19 | 15 |
| 19 Nov | 17 | 21 |

3. **Every other SENSEX day from 26 Aug to 14 Dec: 0**, including the SENSEX reserved days 1, 2, 3, 8, 9, 10 Dec.
4. **NIFTY: 0 on every trading day** in the range.
5. **2 Oct 2026 (Gandhi Jayanti, market holiday):** both indices show 77 of 77. The capture ran on a closed day and stored an unchanging book. Not a feed fault. (Operator's correction, 15 Dec 07:24 IST.)
6. Days with no snapshots: 14 Sep, 20–21 Oct, 10 Nov, 24 Nov.

## Limits of the method

- Step 2 (all expiries together) undercounted: it showed 7, 7, 4, 6 for the four days. An expiry can be stale while others are live. Step 2b replaced it.
- Step 2b counts a snapshot only when an expiry's **whole** total equals the day's first. A partly stale expiry would not be counted.
- The first snapshot of the day is taken as the reference; a day whose first snapshot is itself wrong would not be seen.

## Not yet known

- **Cause** (vendor answer or our ingest).
- **Downstream:** whether the SENSEX gamma, wall, pin and DEX rows stored on 16–19 Nov were built from the stale snapshots.
- Whether the same happened **before 26 Aug**.

## Consequences so far

- SENSEX readings built on open interest on **16, 17, 18, 19 Nov 2026** are quarantined. Entry for `data_contamination_ranges` is owed (symbols = SENSEX), operator to apply.
- Research results that used SENSEX open interest in that week (X1, X4, PA-1 and PA-1b wall entries of the 19 Nov cycle, the 18 Nov entry in particular) are to be re-read with the stale snapshots removed. Quote-only results are not affected.
- A content check is owed on the chain cards: open interest must differ from the day's first snapshot within the session.
- The capture on a market holiday (2 Oct) stored 77 snapshots; any study that treats 2 Oct as a session is wrong for that day.
