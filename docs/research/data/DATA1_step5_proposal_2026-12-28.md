<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_step5_proposal_2026-12-28.md -->

# Step 5, the first month: NIFTY, June 2025. PROPOSAL (Mon 28 Dec 2026)

**ACCEPTED by the engine as written, 28 Dec, ~08:30 IST** (plan, section 17), with one added check (gate W1), one addition to report C (times and expiries of every THIN blank), and the load from the Local PC. The text below is as it was read. **Nothing is built yet.**

## 1. What is built

One row for each 5-minute mark (09:20 to 15:10, 71 a day), for the front and the next expiry. June 2025 has 21 NIFTY sessions: **21 x 71 x 2 = 2,982 rows.**

| Series | Rank | Method, and where it was accepted |
|---|---|---|
| Open interest a side; change since the previous close (from 10:00) | front, next | G2c, G1c |
| Max pain | front, next | G2 (front), same formula on the next |
| Put and call wall, full-day window | front, next | G2c. **Changed: the window's volatility is our own ATM IV**, since the older year has no stored one (G5) |
| Put and call wall, move-to-stop window, on the expiry day | front | ADR-034, with last trades for quotes. **Never tested**: in columns of its own, `WALL_STOP_NOT_CHECKED` |
| Gross in the 5 % band, pin, top share | front | G3 |
| Net gamma and its sign | front | N1, N2 |
| DEX, net and gross | front, next | G4, N2 |
| ATM IV, skew at 2 % a side, expected move | front, next | G5 |
| Front less next | on the front row | G5 |

**Left out, on purpose:** gamma of the next expiry (no stored row ever existed to test it against); DEX flow (allowed, not yet tested); the flip (last, by ruling R3); 15:15 and later.

**Inputs:** `hist_option_bars_1m` and `hist_spot_bars_1m`. A bar is used at a mark only if its minute is over. A leg with no bar yet that day carries its last open interest from the ten sessions before; for 2 June these are 19 to 30 May 2025. A price older than 15 minutes is never used. The solve is `data1_solve.py`, the module every gate used.

## 2. The table

`DATA1_step5_table_PROPOSED.sql`: one new table, `data1_series_5m`, with row security, policies and grants in the file. `merdian_ro` reads; `data1_w` only adds, and stays switched off except for the load; everyone else has nothing.

- **It takes only NIFTY, June 2025.** Each later month needs its own SQL, accepted first. So no reserved, hold-out or reserve day can enter by mistake.
- **On every row:** start time of the latest option bar, of the latest bar with a trade, of the oldest trade behind the forward, of the spot bar and of the previous close; the source of chain and spot; how much open interest was carried and from which day; the code's sha256.
- **The database itself refuses** a bar that was not over by the mark, a missing label, a label where its rule does not hold, a figure on an unsolved row, and a net sign that contradicts the net.
- **Rehearsed** on a scratch PostgreSQL 16 (`tests/sql_rehearsal/data1_step5_table_rehearsal.py`): 8 good rows go in, 28 of 28 broken rows are refused by the rule named for them, grants and row security read back.

## 3. Labels

| Label | When | What it does |
|---|---|---|
| `OPENING` | Before 10:00 | Open-interest change is blank |
| `LATE_EXPIRY` | Expiry day, 30 minutes or less to the stop: 15:00, 15:05, 15:10 | Solved and stored; no figure of the row is used (R2) |
| `THIN_FWD`, `THIN`, `THIN_ATM` | Too few fresh prices for the forward, the chain, the ATM | Everything solved is blank, the walls too. Open interest and max pain stay |
| `FILLED_HIGH` | Filled strikes hold over 20 % of gross gamma | Label only |
| `NEAR_TIE` | The pin's runner-up holds 95 % or more of the leader | Label only |
| `WALL_NEAR_TIE` | The same for a wall, 98 % (**new name**, G2c's rule) | Label only |
| `NET_SMALL` | Net under 2.5 % of our gross, 5.0 % on the expiry day | The sign is blank |
| `SKEW_NOT_CHECKED` | Skew of the expiring contract on its expiry day | Label only |
| `DEX_NOT_CHECKED` | DEX of the expiring contract on its expiry day (**new name**): G4 left it out | Label only |
| `WALL_STOP_NOT_CHECKED` | The move-to-stop walls (**new name**) | Label only |
| `NO_PREV_CLOSE` | The contract had no reading in the previous session (**new name**) | The change is blank |
| `FWD_NOT_PROVEN` | September to November 2026 only | Never fires in June 2025 |

## 4. What accepting the month means

**A. Must all hold, or the month is not loaded or is taken out again:**
1. 2,982 rows; a mark without a row is named with its reason.
2. The build run twice gives the same file, byte for byte.
3. The table holds what the file holds: rows, and the sum of every number column.
4. Open interest of each side recomputed by a plain SQL statement, by another road, at 10:00 and 15:00 of every day, both expiries: equal to the unit.

**B. The same code on Fyers' bars, 16 to 20 June 2025** (already loaded, part B1). This tests the builder itself, end to end. Lines are those of the accepted gates, unchanged; 16 June is shown and not judged, because Fyers has no earlier session to carry from:

| Figure | Line |
|---|---|
| Walls (either tied strike) | 98 % of runs |
| Max pain, same strike; never more than one strike away | 95 % |
| Open-interest change within 0.6 % of the side, from 10:00 | 95 % |
| Gross | median 5 %, nine in ten within 10 % |
| Pin (either tied strike); top share within 1 point (median) | 95 % |
| Net within 2.5 % of gross, 5.0 % on the expiry day | 95 % |
| DEX net within 3 % of gross | 95 % |
| ATM IV: median 2 %, and within 5 % | 95 % |
| Skew and front less next: median 0.5 points | - |

A miss stops the step; it is recorded and no line is moved.

**C. Reported, no line of its own:** for each series the engine's coverage figure (usable = present on 90 % of runs on 90 % of days); how often each label and each kind of blank fires, by rank, day type and half; the share of carried open interest.

**D. Shown, no line:** our net beside `hist_gamma_metrics`, which is another method.

**Then the engine reads A to D and says whether June 2025 is accepted.** Until then nobody uses the rows. Every later month runs the same code, with the same sha256.

## 5. The box plan

- Outside market hours only: before 08:30 or after 15:40 IST. `ulimit -v 700000`, `nice`, one job at a time, queries paced by `run_chain_store.Gate`. Not started if it cannot end by 08:28.
- **The build writes files only**, under `~/data1-code/runtime/`: one result file for the month, a few MB at most. Per-strike rows are not kept: they can be made again from the same code and tables.
- Disk is read before and after. **Stop at 80 %.** The month adds about 1.4 MB by estimate; the whole older year, both indices, about 70,000 rows and 35 MB.
- **The load, on a separate word from the build:** from the box, as `data1_w`, password typed at a hidden prompt, held only in that one process, never on a command line or in a file. The role is switched on before and off after, read back. If the engine prefers the Local PC, the file goes there through git instead.
- After the load is proven, the result file is copied to git (it is small), and deleted from the box.

**Order after the engine's word:** (1) the builder with its tests, and its sha256 to the engine; (2) the operator applies the table; (3) the build, twice, and checks A1, A2, A4, B, C, D from the file; (4) to the engine; (5) the load and A3.

## 6. Limits, all in one place

1. **Open interest may be up to one minute ahead** of Fyers' on about 0.13 % of leg readings; which vendor has the right minute is not shown (G1c).
2. **Before 10:00** open interest can lag. Every figure that uses it carries `OPENING`. The lag was measured in October 2026; in the older year it cannot be tested.
3. **The walls' window uses our own ATM IV.** The walls were tested with the stored one. Our ATM IV was within 5 % of the quotes' on every run of G5, but a wall near the edge of the window can still differ. Check B compares two vendors on the same window and does not show this.
4. **The band of 1.5 is not calibrated** (ADR-034). The move-to-stop walls are untested on last trades.
5. **Gamma, DEX and volatility were proven on autumn 2026**, on Fyers' bars or our quotes. For June 2025 they rest on G1c (same bars), N2 on the older vendor (same forward) and SP1 (same spot). No stored figure of June 2025 exists to compare with.
6. **N2 proves the forward on days near a month-end expiry only.**
7. DEX's sign line proved nothing in its two weeks; the size of the gap carried the result.
8. The next expiry's skew has a weak control (G5). Skew, and DEX, of the expiring contract on its expiry day are unchecked.
9. **The THIN rules have never fired in a gate.** June 2025 is their first trial.
10. Net under 2.5 % of gross (5.0 % on expiry days) gives no sign.
11. A leg that did not trade in ten sessions is missing, with its open interest.
12. NIFTY only. Nothing here says anything about SENSEX.
13. The time to expiry assumes the contract's stop at 15:30, as in force in 2025.
