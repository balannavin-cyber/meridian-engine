<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum104.md -->

# MERIDIAN TRADE experiment register — addendum 104 (Mon 21 Dec 2026, 16:30 IST, read from the clock)

**READ-2: frozen by the operator at 16:04 IST ("freeze"), text sha256 `6944eb755d2cadd02a59e79c998fc9981be92b952197804b5cbab408e1302f75`. Stage 1 for the thirteen weeks is built and tested. Not run.**

## 1. The build

| File | sha256 |
|---|---|
| `run_read2_stage1.py` (`READ2-S1-v1`) | `8b0dee700e3a72393abae901813832e9a0ba9c0cb4ef3583c52886beb1faab67` |
| `tests/test_read2_stage1.py` | `72b023e348a22172529f760a8db1b7bee61b6f9905acb271e970c719080ab594` |

Test: 4 cells pass; 51 of 51 planted faults caught; Python 3.10.20 (the box's version) and 3.13 in the engine's sandbox. One cell builds the whole table on a planted database and then shifts every value stamped or stored after a cut: no row at or before the cut may change.

A dry run of the whole script against the planted database, with the real windows, ended with exit 0 for both indices. Its first attempt found a fault before anything reached the box: the reserved-day guard was asked about Saturday 28 Nov and refused SENSEX, whose window crosses that weekend. The guard now checks every weekday of the window before any query and every session found after it; both are tested.

It refuses to run unless the design's hash matches, refuses any window past each index's window end, and refuses every reserved day. No query aliases a column `t` (tested). It writes `runtime/read2/READ2-S1-<INDEX>.jsonl` (stays on the box) and prints coverage only.

## 2. Choices made in the build, before any result (none changes the text)

1. **The rule for time.** A reading counts at moment T when its stamp is at or before T, it was stored at or before T, and it is at most 15 minutes old. If the newest row is not yet stored, the newest stored one is taken. LATE, MISSING and BEFORE are kept apart.
2. **No stored-at time:** index prices and breadth count by their stamp; an index price older than 2 minutes is not used. A one-minute futures bar counts one minute after its start.
3. **"Since the previous close"** is against the previous session's 15:10 row, the table's last moment.
4. **"Since the open"** is against the day's first known reading of that parameter.
5. **Distances** are in one-day units (the previous session's official VIX close). Stage 2 scales the unit to each horizon.
6. **Gamma** is V2, formed as READ-1 formed it (in-band net against in-band gross, the 0.05 near-zero rule), with the run's stored concentration figures and its net-peak strike.
7. **Walls.** The Board's walls, pin and flip are read as stored (from 5 Oct). They are **not rebuilt** in this build. Beside them, for the whole window, the table carries the largest put and call open-interest strikes within 5 % of the index from the V2 rows. That is a different calculation; it is never pooled with the Board's walls, and the run reports how often the two agree.
8. **Open interest at a wall** is from the V2 strike rows of the gamma run known at that moment, on the wall's own leg. A change in it is formed only when the strike is the same at both ends.
9. **Premium:** the expected move and at-the-money volatility from quotes within 1 % of the index, by the existing ladder code.
10. **Futures:** the official class of the last two completed sessions; basis of the nearest unexpired contract; from the one-minute bars, the near contract's price and the open interest of the two nearest contracts together, with the four cases over 15, 30 and 60 minutes and since the open.
11. **Defect days** are marked on the row, not dropped.
12. A failed read is tried three times.

## 3. Not in this build (said plainly)

- **Tape:** not read. The column says so.
- **Walls before 5 Oct** by the Board's own rule: the approved rebuild is the next patch, with a check against the stored rows.
- **Skew, and front against next expiry.**
- **Put and call open interest paired with volatility:** both are in the table as separate columns; the pairing is left to the atlas.
- **The gross pin** (it exists from late November only).
- **The previous day's high and low, and the start of the last 60-minute move:** these are formed in stage 2 from the same index path; they need no new read.

## 4. Two corrections to the design's coverage table (the frozen text is unchanged)

1. **The futures minute gap of 30 Oct to 27 Nov was already filled** by the futures lane's load of 8 Dec (`futoi_e5_load_record_2026-12-08.md`). Default 5 of the design (a Fyers pull) is not needed.
2. **Whether the read-only role can see `fyers_futures_bars_1m` is not known.** A grant and policy were added on 20 Nov and their removal was ruled; the 8 Dec load was done with "no `merdian_ro` access". The script tries, and reports NOT READABLE if no row comes back. If so, the route is the operator's ruling: a grant, or a hashed file export (his stated preference of 19 Nov).

## 5. Expectations, written before the run

1. Sessions: NIFTY 63; SENSEX 64 to 66.
2. Gamma is OK at over nine rows in ten, and its usual age is 10 minutes.
3. The Board's walls are OK at 50 to 60 % of rows.
4. Premium is OK at over 85 % of rows; its usual age is 5 minutes.
5. Breadth is OK at 60 to 75 % of rows.
6. The futures one-minute bars come back NOT READABLE (the engine puts this at one chance in two).
7. The Board's put wall is the largest put open-interest strike within 5 % at over half the rows where both exist.
8. The unit is missing for SENSEX 30 Nov (no official VIX close is held for 27 Nov).

## 6. Q1-R

Access addendum 26, written before the run. No reserved index-day is read.

## 7. Also in this patch (project knowledge to git)

Register addenda 101 (OPEN-1G freeze confirmed), 102 (OPEN-READ-2F registered), 103 (READ-2 registered; OPEN-READ-2F parked); the OPEN-READ-2F text; the READ-2 design.
