# MERIDIAN TRADE experiment register — addendum 30 (S1 registration)

Written Fri 18 Dec 2026 06:56 IST by the engine lane, BEFORE any S1 run. No S1 number exists.

## 1. What is registered

| Field | Value |
|---|---|
| ID | S1 — early-stage loss limits of 25 % and 50 % of the credit, against the existing stop |
| Source | The operator's consolidated brief "Discussion, Decisions and Iterative Test Plan", 18 Dec 2026, sent to the engine 06:42 IST; sections 9 and 11 ("Run S1 only"). S2, S3, S4, leg changes, scaling and condors are not started. |
| Text for freeze | `meridian-engine:docs/research/s110/meridian_trade_S1_early_stop_limits_FOR_FREEZE_2026-12-18.md`, sha256 `156cc480b847fca731508a1db1e1fd5579d57982d382f816eccfc7645f506fb5`. **Not yet frozen**: the operator's word is owed on section 4 (the early stage). |
| Patch | `s110_s1.patch`, sha256 `E879FAFD55BC67FD1618500AC76F7888D2CC6EB2F82ADEDC7ECC5EE921DBB414`, on `main` d462a05 |
| Mode | Exploratory, used weeks. No reserved index-day is read. |

## 2. Arms and the early stage

HOLD (no stop); S0 (price to close at 2.00 x the credit, every checkpoint); S1a (1.25 x on the entry date, then 2.00 x); S1b (1.50 x on the entry date, then 2.00 x). Early stage = every 5-minute checkpoint on the position's entry date, the brief's recommended reading. Nothing else differs between arms; a stopped position is not reopened.

## 3. The terminology lock, checked in code

`harvest.simulate` (in use since X1): the stop fires at the first checkpoint where the quoted price to close (short ask less long bid) is at or above the multiple times the quoted credit (short bid less long ask); it is filled at that checkpoint's quotes plus one tick a leg. So "2 x credit" is a loss of about one credit before costs. **This is the brief's meaning; no discrepancy.** S1 keeps it.

## 4. Positions

The 184 LIFE-1 positions. Apart from them, the PA-1b wall put spreads (23 NIFTY, 25 SENSEX). **Correction to the brief's wording:** the wall results of 14 Dec are for different strikes (short just below the stored put wall) at the same entry moments; they are not a subset of the 0.30-delta positions. S1 runs them as their own cohort and flags each 0.30-delta put whose entry moment also had a wall trade.

## 5. Checks that set the exit code

HOLD equals LIFE-1 on all four index-sides; S0 on puts equals PA-1b (0.30-delta +2,863 and −48,994 on 46; wall +33,623 on 23 and +3,621 on 25); the new stop code equals the existing ledger code on S0 for every position. Sandbox, Python 3.13 and 3.10: 11 of 11 cells, 14 of 14 planted defects.

## 6. Expectations (engine, before any run)

1. S1a stops at least one third of the 0.30-delta positions on the entry date in every index-side; S1b at least 15 %.
2. In every index-side, more than half of S1a's entry-date stops are positions HOLD would have won.
3. S0's total is at or above S1a's in at least three of the four 0.30-delta index-sides.

Basis: LIFE-1 found the average worst point of an ordinary day to be 7 to 9 % of width from the day's start; 25 % of the credit is about 4.4 % of width and 50 % about 8.8 %.

## 7. Readings made while building

B1 checkpoints are the stored 5-minute cycles 09:15 to 15:40 with usable quotes on both legs. B2 "back under the line" looks at the next three checkpoints of the same session. B3 "at the open" is the first checkpoint of a session at which that position has usable quotes. B4 a win is a result above zero after costs. B5 drawdown is over expiry weeks in date order, per group. B6 the run has two stages: `paths` reads the database once and stores each position's quotes, computing no result; `eval` reads that file only. `paths` may run before the freeze; `eval` may not.
