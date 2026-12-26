# MERIDIAN TRADE experiment register — addendum 28 (LIFE-1 registration)

Written Thu 17 Dec 2026 09:19 IST by the engine lane, BEFORE any LIFE-1 run. No LIFE-1 number exists yet.

## 1. What is registered

| Field | Value |
|---|---|
| ID | LIFE-1 — the daily life of every CARRY-1 position |
| Mode | DESCRIPTIVE DISCOVERY. No hypothesis, no result word, no rule, no threshold on an outcome. |
| Origin | Operator's question, 17 Dec about 09:10 IST: we only read the result at the end of the week; should we drill down to an end-of-day basis and see how each position performed. Consultant's note of the same hour asks for the same reconstruction. |
| Positions | Exactly CARRY-1's: per index and weekly expiry, a put and a call credit spread entered at 10:00 with 4, 3, 2, 1 sessions left, short strike nearest 0.30 own delta, long leg 1 % of spot further out, one lot, planned exit 14:30 on expiry day. 92 an index. Used weeks (24 Aug to the day before each index's first reserved day). No reserved index-day is read. |
| Git | `merdian_compute/situations/lifecycle.py`, `run_life1.py`, `tests/test_life1.py`; patch `s110_life1.patch`, sha256 `679204F283EA5F414681F9E22AFC0770D632BA2B11B9B9706008BCD70B4A573C`, on `main` 39dfc8b |

## 2. What it records for every position

Marks: ENTRY; each close before expiry day (last cycle 15:15–15:30 with usable quotes on both legs); each open (first usable cycle at or after 09:20); expiry day at 10:00, 13:30, 14:15, 14:30 and 15:15. At each mark: bid and ask of both legs, cost to close, cumulative and incremental result, result after costs if closed there, the sold leg and the bought leg apart, spot, short-strike delta, distance to the short strike, at-the-money volatility, intrinsic and time value. Each day's best and worst point on 5-minute quotes. Each part of life (entry day, each night, each session, five parts of expiry day) in rupees, with a model split into spot, time, volatility and other.

## 3. Readings made while building

L1 a timed mark is the first cycle at or after the time, within 10 minutes, that has a run; an unusable quote there is UNKNOWN and a later cycle is not searched. L2 a part of life joins two consecutive known marks; an unknown mark is counted, never bridged. L3 the quote spread paid at entry is its own line, so the lines of a life add up to credit minus cost to close. L4 the split is Black-76, each leg at its own solved volatility, in the order spot, time, volatility; the remainder is "other"; it is an explanation, not a ledger. L5 intrinsic value uses the spot of the same run. L6 a day's extremes run from that day's first mark to its last (expiry day: to 14:30). Printout bins (a "dip" of 10 % of width, a swing of 25 % of width, "ahead by half the credit") only describe; nothing is selected by them.

## 4. Checks

Sandbox, Python 3.13 and 3.10: 12 of 12 cells, 15 of 15 planted defects. Two checks are built into the run itself and decide its exit code: (a) LIFE-1's totals at 14:30 must equal CARRY-1's HOLD totals as printed on 17 Dec (NIFTY puts −22,563, calls −2,151; SENSEX puts −79,461, calls −46,947) — two code paths over the same positions; (b) every life's lines must add up to credit minus cost to close. Database reads reuse the CARRY-1 path and are first exercised by the run.

## 5. Corrections carried from the consultant's review of CARRY-1 (not changes to its verdict)

Cost to close over width is not called "rich premium" (it may be a threatened spread). Losses are reported against width in rupees; the CARRY-1 "adverse step" flag is not used here.
