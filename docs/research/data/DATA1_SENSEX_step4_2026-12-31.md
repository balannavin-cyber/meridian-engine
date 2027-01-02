<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_SENSEX_step4_2026-12-31.md -->
# Step 4, SENSEX: the gates, the periods, the pass lines and the closed days. 31 Dec 2026

**The seven gates, their order, lines and closed days are ACCEPTED by the engine, 31 Dec 2026, 07:12 IST, with three changes, all in the text now (marked *engine*). No SENSEX price, chain or gate figure was read for this page before they were.** What has been run and pulled since: sections 7, 9 to 11, 13, 15, 16, 18, 21, 22 and 24; what the gates allow is section 26, the state section 27. The form of every gate is the one NIFTY passed. No line is made easier.

## 1. What SENSEX has passed already, and what is out

| Gate | Result | So |
|---|---|---|
| G1a, Fyers bars against our own chain, October 2026 | Front PASS; next FAIL on open interest | **Front only** for everything built on open interest. No series from the next expiry's bars, in any period (engine, 26 Dec) |
| G1b, older vendor against Fyers, four weeks | Front PASS, next PASS (on the corrected script) | The older vendor's prices may stand for Fyers' on both expiries, and its open interest on the front |
| SP1, older year's spot | PASS | 28 April 2025 is filled from Fyers' closes, with its own stamp (engine, 28 Dec) |

**So the front row carries every series. The next row carries prices only:** ATM IV, skew, expected move, and through it front less next.

**What this lane has seen of SENSEX:** the cells of those three gates, and counts of rows, legs and bars. No walls, no change of open interest, no gamma, no DEX and no volatility, in any period.

## 2. The gates

| # | Gate | What it proves | Days | Form taken from |
|---|---|---|---|---|
| S1 | Open interest: closing reading, change since the previous close, walls, max pain. Front. Beside it **S1f**, section 5a | The method on Fyers bars against our own chain | 2 to 13 November 2026, anchor 30 October | G2c; max pain from G2 |
| S2 | Gamma, formula half. Front | Our reading of the chain and rule v1.2 give the stored rows | October 2026 | G3, first half |
| S3 | Gamma, own solve: gross, pin, top share. Front | The solve on last trades | October 2026 | G3, second half |
| S4 | Net gamma and DEX on the vendor's forward. Front | Everything but the forward | 2 to 13 November 2026 | N1, G4 |
| S5 | **V, the older year: PASS, accepted. Q, August to November 2026: FAIL** (section 22) |
| S6 | Volatility. Front and next | Last trades against our own quotes | October 2026 | G5 |
| S7 | The walls on our own window. Front | The window from our own ATM IV | 2 to 13 November 2026 | W1 |

**Order: S1, S2, S3, S6, S4, S5, S7.** One at a time; each verdict goes to the engine before the next. The builder is not touched before all seven are ruled on. Net gamma and DEX need S4 and S5; walls need S1 and S7.

## 3. The periods

| Material | State |
|---|---|
| Fyers bars, 5 to 30 October 2026, 19 days | Loaded in the proof table |
| Fyers bars, four weeks of the older year (June, September, December 2025, March 2026) | Loaded |
| **Fyers bars, 30 October (closing reading only) and 2 to 13 November 2026, to the contract's stop at 15:40** | **To be pulled** |
| **Fyers bars from 15:30 to 15:40 on 8, 15, 22 and 29 October 2026, the contract that is next on that day** (section 5a, *engine*) | **To be pulled in the same login** |
| **Eight more weeks of the older year, for check B of the later builds** | **To be pulled**, the weeks NIFTY used: 21 to 25 April, 19 to 23 May, 14 to 18 July, 18 to 22 August, 13 to 17 October, 10 to 14 November 2025, 19 to 23 January, 9 to 13 February 2026 |

One login, one sitting, outside market hours, through `data1_pull.py`, at most 300 calls a minute. The number of contracts prints before the first one. The proof table must take the new days first: SQL to the engine. **The tables are not loaded before their gate's definitions are accepted.**

**The sessions of S1, S4 and S7, by name** (*engine*): **2, 3, 4, 5, 6, 9, 11, 12 and 13 November 2026**, nine, as for NIFTY. Expiry days expected: 5 and 12 November. Count 2 confirms both before the pull; a session that our own chain lacks is dropped and named.
- **Sunday 8 November (Muhurat)** is not in our capture. It is left out on both sides, and the cut drops its bars if Fyers sends them.
- **Tuesday 10 November** was a holiday.
- **The previous close of Monday 9 November is Friday 6 November's closing reading, on both sides of the comparison:** our own 15:40 run of the 6th, and the bars to 15:40 of the 6th. A contract not yet traded on the 9th carries its reading of the 6th. So the change of the 9th contains Sunday's session as well. The comparison is fair, because both sides do the same; it is not the exchange's own change of that day. In the rebuilt older year the special session is held, and its close is used.
- **The previous close of 11 November is the 9th's.**

**Why November and not October for S1:** the shared puller dropped October's bars from 15:30 on, and the change needs the reading at the stop. NIFTY failed G2b for that reason.

**S5, the days on which the front option and a SENSEX future expire together.** V: the older vendor, April 2025 to 27 March 2026. Q: our own quotes from 26 August 2026 on, October included, because this lane has not looked at SENSEX's forward there. The days are read by a count and named before the run.

## 4. The lines

**All lines are NIFTY's, unchanged** (plan, sections 5, 10, 11, 12, 14 and 17.1). In short:

| Gate | Lines |
|---|---|
| S1 | Closing reading within 0.6 % on every day and side. Change within 0.6 % of the side on 95 % of run-sides, 10:00 to 15:10. Both walls the same on 98 % of runs, either tied strike counting. Max pain: same strike on 95 %, never more than one strike away. Formula: 100 % |
| S2 | 100 % of runs within 1e-6 |
| S3 | Gross: median 5 %, nine runs in ten within 10 %. Pin the same on 95 % of all runs, either tied strike counting. Top share: median 1 point. Net's sign: shown, no line; S4 and S5 judge it |
| S4 | Net: median 1.0 % of gross and 2.5 % on 95 % of runs (expiry days 2.0 and 5.0); same sign on 95 % at or over the 95 % line. DEX: 3 % of gross on 95 % of runs; same sign on 95 % where net is 5 % or more |
| S5 | **V, the older year: PASS, accepted. Q, August to November 2026: FAIL** (section 22) |
| S6 | ATM IV: median 2 %, and 5 % on 95 % of runs. Skew and front less next: median 0.5 points. Expected move: median 2 % |
| S7 | Both walls the same on 98 % of runs, either tied strike counting |

**In every gate:** separate verdicts for ordinary and expiry days, before and from 10:00 (S1 and S7 as in their NIFTY form); over 10 % blanks is INCONCLUSIVE; expected runs are stated before the run, and under 90 % judged is INCONCLUSIVE; the control, the next session, must miss.

**Are NIFTY's lines right for another index? Checked beforehand, from scales and not from data:**
- Lines in % of the side, of gross or of the index carry over as they are. One strike is 100 points here, about 0.12 % of the index, against NIFTY's 50 points, about 0.2 %. So "one strike away" and "the same strike" are **stricter** for SENSEX.
- **S4 is the tightest.** The vendor's gamma is rounded to 1e-5 if SENSEX is stored as NIFTY is (to be read from the code, not from data). At an index about 3.3 times as high, gamma is about 3.3 times as small, so rounding weighs more: about 0.5 % of gross against 0.2 %. Expected: a median of about 0.75 and a 95th percentile of about 2.2, under lines of 1.0 and 2.5. **It should pass, not by much. If it misses, the miss stands;** rounding is not brought up afterwards as an excuse.
- **The vendor's 10 % a year** was read on NIFTY. The Board's tile showed the same rate on both indices (19 November log). S4 uses 10 % on SENSEX and fits nothing. If S4 misses, no other rate is tried on these days.

## 5. Three places where SENSEX is not NIFTY

**a. The first session of a new front: a new gate, S1f** (*engine*). Its previous close was read while the contract was still the next expiry, so today's ruling leaves the change blank on that day (26 Dec), about one session in five.
- **Sessions, six:** the closes of 8, 15, 22 and 29 October and 5 and 12 November, each with the first session after it: 9, 16, 23 and 30 October, 6 and 13 November. An October session counts only if our own chain has runs after 15:35 on the closing day (count 2).
- **Lines:** the closing reading of the contract that is next on that day, within 0.6 % on both sides on **every** session; and the change on the first session after it, 10:00 to 15:10, within 0.6 % of the side on 95 % of run-sides.
- **At least five sessions judged.** Fewer: shown, no verdict, and the change stays blank on such days.
- **What a PASS covers:** that one closing reading, for the change on the first session of a new front. **Nothing else of the next expiry's open interest**, which stays out by G1a.
- **Control:** the closing reading of the session before must miss. For the close of 22 October that is the 19th, on both sides; Fyers' bars of the 21st are not used (*engine, 31 Dec, 07:28*).
- **A second gate, S1v** (*engine, 31 Dec, 07:30*): the older vendor's closing reading against Fyers', for the contract that is next on the day, on 17 June, 18 September, 18 December 2025 and 12 March 2026; within 0.6 % on both sides on all four. **In the older year the change on the first session of a new front may be built only if S1f and S1v both pass.** Definitions: `DATA1_S1_compare.sql`, `DATA1_S1f_compare.sql`, `DATA1_S1v_compare.sql`.

**b. The future may be too thin to be a referee.** Fyers fills quiet minutes with copies. In S5 a future's bar counts only if it has volume and is at most 5 minutes old; a day is judged with 30 such marks or more. **Needed in V, set by the engine before any count: at least 20 judged ordinary days and 5 judged expiry days, from at least 6 different months. Otherwise NOT PROVEN, which is not a pass,** and net gamma and DEX are not built for SENSEX. The days of one month are not independent, and the sign of net hangs on this gate. Another referee would be a new gate, written first. Count 3 comes before the run. Q is judged by itself and does not stand in for V.

**c. The next expiry is thin in the older year** (TD-DATA1-NEW-6: 1 to 21 legs at 11:00 on the thinnest days). S6 is judged in October 2026, when it is deeper. So a PASS there does not say that front less next can be built on most days of 2025. The `THIN` rules decide each run, and the engine's coverage line each month. Check S17 counts it beforehand.

## 6. The days that are closed

| Days | Why | Here |
|---|---|---|
| Every expiry day from 1 December 2026 to 29 January 2027, and the two sessions before it | Q1-R. For SENSEX the first is 1 December | Closed. **No gate and no pull touches a day after 13 November 2026, but for S5's Q days, up to 26 November** |
| After 30 November 2026 | Nothing is built for SENSEX before the look in February | Closed |
| 25 May to 21 August 2026 | READ-2's hold-out | Closed |
| 30 March to 22 May 2026 | READ-2's reserve | Closed |
| 25, 28 and 29 September; 16 to 19 November 2026 | The chain's open interest was wrong (contamination register) | Out of every gate, S5 too |
| 2 October (holiday rows), 21 October 2025 (Muhurat) | As for NIFTY | Out |
| 5 June 2025 | No front chain at 11:00 (S01 to S16) | Named in every count; judged only if it has marks |

The contamination register is read again before each run.

## 7. The three counts, before anything is pulled

Read-only, SQL editor, before 08:30 or after 15:55 IST. They return days, times, expiries, legs and bars, and no price:
1. **S17**, as written in `DATA1_checks_2026-12-24.md`. Allowed by the engine.
2. **Our own chain,** SENSEX, 8 October to 13 November 2026: sessions, runs a day, expiries, runs after 15:35 and the expiries in them.
3. **The SENSEX future,** each day of S5 by name and month: the number of marks with a bar that has volume and began 1 to 5 minutes before.

The SQL of 2 and 3 is `DATA1_SENSEX_counts.sql`. Tried on a scratch PostgreSQL 16 with made-up rows: a bar without volume, a bar at the mark itself and a day of another front are not counted.

**What they gave, 31 Dec 2026, before 07:25 IST, each run once:**

| Count | Result |
|---|---|
| S17, pairs within 2 % traded in the last 15 minutes at 11:00 (the rule needs 5) | SENSEX front 24 to 32, middle 30; SENSEX next 7 to 30, middle 20.5; NIFTY next 17 to 21, middle 19 |
| 2, our own chain | 24 sessions from 8 October to 13 November; in November exactly the nine named; expiry days 5 and 12. Every session has 71 runs from 09:20 to 15:10 and 2 after 15:35, both expiries in them. So S1f has all six sessions |
| 3, the future, V | **45 judged ordinary days, 12 judged expiry days, 12 months**, against 20, 5 and 6. Marks 59 to 71 of 71, middle 70. It can be the referee; whether it agrees with our forward is S5's question |
| 3, the future, Q | 12 ordinary and 4 expiry days in 4 months, all judged; 60 to 71 marks |

**The pull:** `data1_sensex_pull.py`, with the window for the proof table in `DATA1_SENSEX_window_PROPOSED.sql`. The older year's expiries were read from the expiry days on record (`pin_proof/gamma_inputs/_partB5_raw.txt`), not from the calendar rule; the week of 18 to 22 August 2025 goes from Tuesday to Thursday (19 and 26 August, 4 September).

## 8. After the gates

The builder needs a SENSEX form: open interest and all that rests on it on the front row only, a label for that, the spot fill of 28 April 2025, and the table's own rules for both. That is a new version with its own tests, for the engine to read. One month first (June 2025), then the others, each built twice and checked as NIFTY's were.

## 9. S1v, the older vendor's closing reading: PASS, accepted by the engine, 31 Dec 2026

Run in the SQL editor before 17:24 IST, `DATA1_S1v_compare.sql` (`941caf36...`). Open interest of the contract that is next on the day, at 15:30, older vendor against Fyers.

| Day | Contract | Gap, call and put side, % (line 0.6) | Control, call and put, % | Older vendor, call and put | Fyers, call and put | Legs carried, each |
|---|---|---|---|---|---|---|
| 17 June 2025 | 24 June | 0.103, 0.121 | 67.290, 58.694 | 2,637,640, 1,695,580 | 2,640,360, 1,697,640 | 6 |
| 18 September 2025 | 25 September | 0.000, 0.000 | 67.866, 67.109 | 3,762,040, 3,857,280 | 3,762,040, 3,857,280 | 12 |
| 18 December 2025 | 24 December | 0.000, 0.007 | 54.458, 60.280 | 4,880,220, 3,646,140 | 4,880,220, 3,646,400 | 37 |
| 12 March 2026 | 19 March | 0.070, 0.000 | 65.846, 64.651 | 3,505,080, 2,871,720 | 3,507,520, 2,871,720 | 27 |

No leg is held by one vendor only; the last bar is 15:29 at both on all four days. **A pass was likely beforehand** (G1b), only the last twenty minutes were new, and four days are few. **It is one half:** the change on the first session of a new front stays blank in the older year until S1f passes too.

## 10. The pull and the cut, 31 Dec 2026

**The pull:** 17:40 to 18:58 IST, one login. 13,718 contracts, no error, no empty open interest, no part left out; every expiry the expected one. **The cut:** complete.

| Part | Rows | Days |
|---|---|---|
| NOV26 | 328,714 | 30 October (15:40 only) and the nine sessions; 8 November left out. Last bar behind each 15:40 reading: 15:39 |
| CLOSES, 8, 15, 22, 29 October | 168, 161, 196, 184 | The next contract at 15:40; last bar 15:39 on all four. The rows loaded on 26 December for these days (15,743, 15,472, 17,000, 16,164) are all there and equal |
| Eight weeks | 187,842 April, 194,300 May, 190,414 July, 159,194 August, 229,992 October, 232,020 November 2025, 199,166 January, 278,623 February 2026 | Five each |

```
df21f23b6f78ee5f1cfccf35465bdde09ae2bdf0a5df1c2c46905b67ed5721f3  gates_SENSEX.csv.gz  rows 329423
7d265e33ae079a9e826cb7c5023b9c2ac2890235dfc1e7a6ed29ce2e52743a3c  weeks_SENSEX.csv.gz  rows 1671551
```

- **Ten contracts that the loaded file lacks are not lost:** 2 on 15, 7 on 22 and 1 on 29 October. Their first bar of the day begins between 15:31 and 15:35; that file ends at 15:30.
- **The eight weeks stay on the PC,** `C:\fyers_test\data1_sensex_cut`, with their manifest, until the first SENSEX month is proposed (*engine*).
- **The database, 31 Dec:** 53 GB; the proof table 1,009 MB. The gates' rows add about 62 MB, the weeks about 313 MB.

## 11. S1 and S1f: both PASS, accepted by the engine, 31 Dec 2026, 20:31 IST

The window SQL was applied and read back (fourteen windows, none for NIFTY only). The load of "gates": 329,423 rows added, the table's count the same; `data1_w` off, read back false; the proof table holds NIFTY 3,726,486 and SENSEX 1,988,852 rows. Each gate ran once. **Every column as returned: `DATA1_S1_S1f_output_2026-12-31.txt`.**

| S1 | Closing, largest gap, call and put, % (line 0.6) | Change from 10:00, % of run-sides (95) | Both walls, % of runs (98) | Max pain, % (95), farthest | Formula | Control: closing, change, walls, max pain |
|---|---|---|---|---|---|---|
| Ordinary days, 497 runs | 0.034, 0.019 | 98.57 of 630 | 100.00 | 99.40, 1 strike | 100 | 47.776, 0.00, 15.96, 3.05 |
| Expiry days, 138 runs | 0.200, 0.279 | 97.13 of 244 | 100.00 | 97.83, 1 strike | 100 | 32.130, 0.00, 0.72, 0.00 |

| S1f, close of | Closing gap, call and put, % (0.6) | Change on the first session, % (95 over all) | Control, closing, % |
|---|---|---|---|
| **5 November** | 0.062, 0.024 | 100.00 | 66.565 |
| **12 November** | 0.150, 0.197 | 100.00 | 66.306 |
| 8 October | 0.026, 0.087 | 100.00 | 65.603 |
| 15 October | 0.029, 0.050 | 98.41 | 64.456 |
| 22 October | 0.040, 0.090 | 99.21 | 80.767 |
| 29 October | 0.058, 0.183 | 98.41 | 63.669 |
| All six | | 99.34 of 756; control 0.00 | |

- October was likely to pass, by G1a; only 5 and 12 November were not looked at before in any form.
- **Before 10:00 the change is weaker:** 91.25 % of run-sides on ordinary and 84.38 % on expiry days. Shown, not judged; it stays blank there.
- Near-ties: 9.7 and 17.4 % of runs. **How many runs passed only by that rule: none,** of 497 and of 138 (`DATA1_S1_ties.sql`, run once; `DATA1_S1_ties_output.txt`). Near-ties, put and call: 26 and 25 on ordinary days, 13 and 11 on expiry days. The walls pass at 100 % without the rule too.
- S1 rests on two expiry days. S1f covers one reading and nothing else of the next expiry.
- **S1f and S1v have both passed. Confirmed by the engine, 31 Dec, 20:31 IST:** the change on the first session of a new SENSEX front may be built in the older year, from 10:00. The builder is still not touched before all seven gates are ruled on.
- **The narrowest line** is the change on expiry days, 97.13 % against 95.

## 12. S3's definitions, written 31 Dec 2026, before S2 was run

Script `data1_s3.py`, test `tests/test_data1_s3.py`; the exact text is the script's head. NIFTY's code runs unchanged (`data1_g3_own.py`, `data1_solve.py`, sha256 checked). Three things are set in memory: the symbol, the scope line, and the net sign, which has no line here (section 4).

- **Expected runs:** 13 ordinary days (6 to 30 October without the 20th and 21st) and 4 expiry days: 104 and 819, 32 and 244; 1,199 in all. 5 October is shown, not judged. **If S2 shows a missing day, the days go to the engine before S3 runs;** the numbers do not change after the event.
- **No control on 19, 22 and 30 October:** their neighbour is the 20th, or the month's end. So three of four expiry days have one.
- **One refusal more than NIFTY's form:** it stops if one mark has stored rows of two expiries.

**What the vendor's five decimals do by themselves,** from scales, before any SENSEX gamma was read. Made-up open interest, 4,000 draws a case, volatility 12 %, strikes 50 apart at 25,000 and 100 apart at 82,000:

| Time to the stop | Near-ties, NIFTY / SENSEX, % | Pin turned by rounding, SENSEX, % of runs | Gross moved, median, NIFTY / SENSEX, % |
|---|---|---|---|
| 6 days | 8.0 / 9.1 | 0.02 | 0.09 / 0.23 |
| 3 days | 7.3 / 9.3 | 0.05 | 0.07 / 0.24 |
| 1 day and 5 hours | 6.6 / 8.0 | 0.00 | 0.07 / 0.19 |
| 6 hours | 4.1 / 6.2 | 0.00 | 0.05 / 0.14 |

So rounding cannot explain a miss of S3. The shares of near-ties depend on the made-up open interest; only the comparison of the two indices is meant.

## 13. S2, the formula half: PASS, accepted by the engine, 1 Jan 2027, 13:13 IST

Run once, 20:53 to 20:57 IST, production box, `~/data1-code` at `5da758f`, script `00e9ffd9...`. Output: `DATA1_S2_output_2026-12-31.txt`, sha256 `5467aa29...`, equal to the file on the box.

| Group | Expected | Judged | Equal |
|---|---|---|---|
| Ordinary days, before 10:00 | 112 | 112 | 112 |
| Ordinary days, from 10:00 | 882 | 881 | 881 |
| Expiry days, before 10:00 | 32 | 32 | 32 |
| Expiry days, from 10:00 | 244 | 242 | 242 |

- All 18 sessions are there, 5 to 7 October included. The control differs on 845 of 845 runs.
- **Three runs have no stored V2 row:** one each on 6, 15 and 22 October, from 10:00. Counted, not judged; the cause was not looked for. So S3 can read at most 1,196 of its 1,199.
- **The order:** the engine wanted the near-tie count first. S2 was started before this lane had seen that count. Neither feeds the other, and both stand (*engine*). **When the count was run is not known:** the operator cannot recall it; its rows reached this lane on 1 January, 13:06 IST. So neither the order nor the market-hours rule can be shown as kept. Possibly a breach; one read, no effect on the figures.

## 14. S6's definitions, written 1 Jan 2027, before S3 was run

Script `data1_s6.py`, test `tests/test_data1_s6.py`; the exact text is the script's head. NIFTY's G5 runs unchanged (`data1_g5.py`, sha256 checked); the symbol and the scope line are set in memory. Lines: section 4.

- **Expected runs:** front 112 and 882 on ordinary days, 32 and 244 on expiry days; next 144 and 1,134. 2,548 in all, 18 sessions, 5 October included.
- **Skew of the expiring contract on its own expiry day** is shown and not judged, as for NIFTY. The next contract's skew is judged on every day.
- **No open interest and no vendor figure is read,** so the next expiry's failed open interest (G1a) does not touch it.
- **Each quantity has its own verdict in each group.** A FAIL stops that quantity there and no other.
- **19 and 22 October are each other's control:** the day between them without quotes is no session here.
- **The weak place is the next expiry:** too few trades near spot, or quotes too wide to be a reference, on more than 10 % of runs gives INCONCLUSIVE. That is said beforehand, and the rule is not loosened for it.

## 15. S3, our own gamma solve: PASS, accepted by the engine, 2 Jan 2027, 05:13 IST

Run once, ended 05:08:46 IST, production box, `~/data1-code` at `d1911a6`, script `5b218290...`. The engine had moved the run from Friday 15:55. Output: `DATA1_S3_output_2027-01-02.txt`, sha256 `e3b4cda6...`, equal to the file on the box.

- 1,196 of 1,199 runs read, as said beforehand; no blank; every control misses.
- In the four groups: gross, median gap 0.80, 1.17, 0.79 and 0.94 % (line 5), within 10 % on 100 %; pin by the tie rule 100, 100, 100 and 99.59 % (line 95); top share 0.08 to 0.17 points (line 1).
- **Accepted as methods,** SENSEX, front, Fyers bars, stored spot: gross in the 5 % band, pin with `NEAR_TIE`, top share. **Not accepted by it:** net gamma and its sign, shown at 98.74 to 100 %. S4 and S5 decide.
- Limits: register, L11.

## 16. S6, volatility: FAIL, one quantity in one group; 23 others PASS. Recorded by the engine, 2 Jan 2027, 05:39 IST

Run once, 05:31:58 to 05:37:24 IST, production box, `~/data1-code` at `468b979`, script `5ef3c484...`. Output: `DATA1_S6_output_2027-01-02.txt`, sha256 `3b40ff99...`, equal to the file on the box. All 2,548 expected runs are there; every control misses the ATM line.

| Median gap | Front, ordinary, before / from 10:00 | Front, expiry days, before / from 10:00 | Next, before / from 10:00 | Line |
|---|---|---|---|---|
| ATM IV, % | 0.248 / 0.137 | 0.391 / 0.379 | 0.431 / 0.256 | 2.0 |
| Skew put, points | **0.660 FAIL** / 0.378 | not judged | 0.176 / 0.147, weak control | 0.5 |
| Skew call, points | 0.402 / 0.419 | not judged | 0.206 / 0.164, weak control | 0.5 |
| Front less next, points | 0.100 / 0.055 | 0.083 / 0.097 | - | 0.5 |
| Expected move, % | 0.290 / 0.164 | 0.480 / 0.369 | 0.444 / 0.294 | 2.0 |

- **The miss stands:** no second run, no line moved, no diagnosis now. In the build, the front's put skew on ordinary days is blank before 10:00, with the label `SKEW_PUT_OPENING`, and is not filled from a later reading.
- **Accepted as methods,** SENSEX, Fyers bars, stored spot: ATM IV and expected move, front and next, from 09:20; front less next from 09:20; on ordinary days the front's call skew from 09:20 and its put skew from 10:00; the next expiry's skew with the label `WEAK CONTROL`. The expiring contract's skew on its expiry day stays `SKEW_NOT_CHECKED`.
- **The front's skew passes close to its line;** how a study may use it: register, L12.
- **What was said beforehand was wrong on the weak place:** the next expiry was not it. At most 24 of its 1,134 runs from 10:00 are blank, and none lacks a reference. The miss came in the front, which was called likely to pass.
- S6 was merged as #227 (`3252e2c`) by mistake before the engine's reading.

## 17. S4's definitions, written 2 Jan 2027, before it was run

Script `data1_s4.py`, test `tests/test_data1_s4.py`; the exact text is the script's head. NIFTY's pair N1 and G4 runs unchanged (`data1_net.py`, part `repro`). Set in memory: the symbol, and the question to the stored chain, which asks for the front expiry only. Lines and what was said beforehand: section 4.

- **Expected runs:** net gamma 56 and 441 on seven ordinary days, 16 and 122 on two expiry days (5 and 12 November); DEX 56 and 441 on the ordinary days; 1,132 in all.
- **Net gamma and DEX have separate verdicts.** A FAIL in one does not touch the other.
- **The rate is 10 % a year** and no other is tried.
- **13 November has no control:** its contract is the front on no other day here.
- **A PASS allows nothing by itself.** Net gamma and DEX need S5 as well.

## 18. S4, net gamma and DEX on the vendor's forward: FAIL, both series, recorded by the engine, 2 Jan 2027, 06:24 IST

Definitions accepted as written, 06:04 IST. Run once, 06:04 to 06:08 IST, production box, `~/data1-code` at `a216b7c`, script `62e88fce...`, exit 0. Output: `DATA1_S4_output_2027-01-02.txt`, sha256 `1b6f2b91...`, equal to the file on the box. All 1,132 expected runs read, no blank, every control misses.

| Group | Verdict | Median, % of gross (line) | Within the wide line, % of runs (95) | 95th percentile | Sign right, of tested |
|---|---|---|---|---|---|
| Net gamma, ordinary days, before 10:00 | **FAIL** | 0.956 (1.0) | **85.71** within 2.5 | 3.304 | 42 of 42 |
| Net gamma, ordinary days, from 10:00 | **FAIL** | 0.738 (1.0) | **88.89** within 2.5 | 3.379 | 341 of 341 |
| Net gamma, expiry days, before 10:00 | PASS | 1.221 (2.0) | 100.00 within 5.0 | 2.694 | 15 of 15 |
| Net gamma, expiry days, from 10:00 | PASS | 0.826 (2.0) | 100.00 within 5.0 | 2.840 | 82 of 82 |
| DEX, before 10:00 | **FAIL** | 0.697 (none) | **89.29** within 3.0 | 4.246 | 53 of 53 |
| DEX, from 10:00 | PASS | 0.799 (none) | 98.64 within 3.0 | 2.328 | 433 of 433 |

- **The miss stands.** No second run, no other rate, no line moved.
- **Against the forecast:** the median came as said (about 0.75), the 95th percentile did not (about 2.2 said, 3.3 and 3.4 found). "It should pass, not by much" was wrong.
- **DEX's sign lines prove nothing,** as said: the control has every sign right too.
- **Not excused by rounding** (section 4). It would not be the whole of it in any case: DEX does not use the vendor's gamma and misses before 10:00 as well. The cause is not known.
- **Engine:** nothing of S4 is accepted as a method yet, the passed groups included, until the diagnosis of section 20 is read. A new gate may follow only if the cause is in one day's data or in the vendor's rounding, with its own lines, on days not yet compared, never on these nine. If the cause is our method, the method is repaired first.
- **Engine, 2 Jan, 08:05 IST: no new gate. SENSEX's net gamma and DEX are not built, in any period.** The reason: a new gate was allowed only if the cause lay in one day's data or in the vendor's rounding, and the diagnosis (section 21) answered no to both. The referee that this lane proposed, the same solve on our own quotes, would test last trades against quotes and little else.
- **Shown, not judged:** on our own forward the net DEX lies about 8 % of gross (median) from the stored one, net gamma 1.8 to 3.0 %. So the stored SENSEX figures carry the vendor's forward, as DX-18 found for NIFTY. S5 says which forward is right: ours, in the older year (section 22).

## 19. S5's definitions, written 2 Jan 2027, before S4's result was seen

Script `data1_s5.py`, test `tests/test_data1_s5.py`; the exact text is the script's head. NIFTY's N2 runs unchanged (`data1_net.py`, part `forward`). Set in memory: the index in its three questions, `volume > 0` for the future, and the named days. Lines: section 4; the counts that V needs: section 5b.

- **The days, by name** (count 3). V, expiry days marked X: 23, 24, 25, 28, 29X April; 21, 22, 23, 26, 27X May; 18, 19, 20, 23, 24X June; 23, 24, 25, 28, 29X July; 20, 21, 22, 25, 26X August; 19, 22, 23, 24, 25X September; 24, 27, 28, 29, 30X October; 21, 24, 25, 26, 27X November; 19, 22, 23, 24X December 2025; 23, 27, 28, 29X January; 20, 23, 24, 25, 26X February; 20, 23, 24, 25X March 2026. Q: 26, 27X August; 18, 21, 22, 23, 24X September; 23, 26, 27, 28, 29X October; 20, 23, 25, 26X November 2026.
- **28 April 2025** has no stored spot. Fyers' index closes of gate SP1 pick the strikes there, on that day only.
- **V and Q have separate verdicts;** V below 20 ordinary days, 5 expiry days or 6 months is NOT PROVEN.
- **Shown:** how old the future's last trade is at the marks.
- **Said beforehand:** in V the run line (0.085 %) is the tight place, if the future does not trade every minute. In Q a miss on expiry days and before 10:00 is likely, as for NIFTY (TD-DATA1-NEW-16).

## 20. The diagnosis of S4's miss: definitions, written 2 Jan 2027, before any figure by day was seen

Ordered by the engine, 06:24 IST. Script `data1_s4_diag.py`, test `tests/test_data1_s4_diag.py`; the exact text is the script's head. **It judges nothing and proposes no line.** The same nine days, runs, solve and 10 % a year as S4. It first checks that it has S4's own runs; if not, nothing below counts.

- **(a)** The gap by day, with its sign and the days to expiry; outside runs by day and hour.
- **(b)** One input at a time: only our gamma (delta), only our open interest, both.
- **(c)** Where the gap sits: inside and outside the 5 % band, strikes without a vendor gamma, open interest, strikes without a stored row, filled strikes. And our gamma rounded to five decimals before the sum.
- **(d)** 6 and 13 November, the first sessions of a new front, apart.

| Name | What it would point to | When it is YES, on the 57 outside runs of net gamma's ordinary days |
|---|---|---|
| ONE DAY | One day's data | One day holds 80 % or more |
| NEW FRONT | The reading carried from the day before | 6 and 13 November hold 80 % or more |
| OPEN INTEREST | The bars' open interest | Half or more stay outside with only the open interest ours, and under half with only the gamma ours |
| GAMMA | The gamma, not the open interest | The other way round |
| FAR STRIKES | Net over all strikes against gross over the band | Strikes outside the band make half or more of the gap |
| ROUNDING | The vendor's five decimals | Half or more come inside when ours is rounded too |
| OUR FILL | **Our method** | Filled strikes make half or more of the gap |
| ONE SIDE | Another forward or clock at the vendor on those days | GAMMA is YES, 90 % or more have their day's sign, and the same days hold half or more of DEX's outside runs |
| NONE | The cause is not found here | No YES, or GAMMA alone |

Several can be YES. A YES is a pointer, not a proof. ONE SIDE cannot tell a forward from a clock, and no other rate is tried.

## 21. The diagnosis, run 2 Jan 2027; accepted by the engine, 07:10 IST. It judges nothing; S4 stays FAIL

Run once, 06:50 to 06:59 IST, production box, `~/data1-code` at `2d2db1a`, script `fff84631...`. Output: `DATA1_S4_DIAG_output_2027-01-02.txt`, sha256 `ab2160eb...`, equal to the file on the box. The runs are S4's own; the parts add up.

| Day, days to expiry | Net gamma: outside of 71 | Median with sign, % of gross | DEX: outside of 71 | Median with sign, % |
|---|---|---|---|---|
| 2 November, 3 | 1 | -0.96 | 2 | -0.73 |
| 3 November, 2 | 0 | +0.49 | 0 | -0.48 |
| 4 November, 1 | 0 | -0.42 | 2 | -0.84 |
| **6 November, 6** | **30** | **+2.28** | 1 | -0.90 |
| 9 November, 3 | 0 | +0.43 | 0 | +0.37 |
| **11 November, 1** | **26** | **-1.21** | **6** | -0.76 |
| 13 November, 6 | 0 | -0.37 | 1 | +1.17 |

- **YES: GAMMA** (54 of 57 stay outside with only our gamma, 1 with only our open interest) **and ONE SIDE** (54 of 57 have the sign of their day; 6 and 11 November hold 7 of DEX's 12).
- **No:** one day, new front, open interest, far strikes, rounding (4 of 57 come inside), our fill (0.0 %). So neither our open interest nor our fill is the cause.
- **The engine's reading** (07:10 IST, changed 08:05 IST): for **11 November** another forward or clock at the vendor is likely and not proven (*withdrawn on 2 January, 10:27 IST, after the second diagnosis, section 25*). For **6 November** it is withdrawn: **cause open.** Its own guess of one bad day was wrong, and is recorded so at its wish.
- **Why not on 6 November** (this lane's doubt, accepted by the engine): DEX does not follow there, 1 run of 71 outside and a median of 0.90 %, while net gamma lies 2.28 % off. In S4's own output a change of forward moves DEX about three times as much as net gamma (medians 8.2 against 2.6 %, ordinary days from 10:00; over all days, not for that day). ONE SIDE is YES because of 11 November, which holds 6 of DEX's 12: the rule was written too loosely.
- **The vendor's five decimals:** 22,347 of 79,154 stored strike gammas have a sixth. Rule v1.2 takes the mean of call and put there, so this count says nothing about the legs.

## 22. S5, our forward against the future: V PASS, Q FAIL; accepted as read by the engine, 2 Jan 2027, 08:05 IST

Definitions accepted as written, 07:10 IST. Run once, 07:21 to 07:36 IST, production box, `~/data1-code` at `2d2db1a`, script `4190c132...`, exit 0. Output: `DATA1_S5_output_2027-01-02.txt`, sha256 `5ccdb8c3...`, equal to the file on the box. Before it: no entry of the contamination register on any named day in the four tables it reads. All 73 named days were used; every control misses.

| Group | Verdict | Days within the line (90 %) | Runs within 0.085 % (95) | Ours nearer than the vendor's |
|---|---|---|---|---|
| V, ordinary, before 10:00 | PASS | 45 of 45 | 99.44 of 359 | 17 of 17 |
| V, ordinary, from 10:00 | PASS | 45 of 45 | 99.52 of 2,717 | 13 of 13 |
| V, expiry days, before 10:00 | PASS | 12 of 12 | 98.96 of 96 | 2 of 2, not tested |
| V, expiry days, from 10:00 | PASS | 12 of 12 | 99.73 of 728 | none, not tested |
| Q, ordinary, before 10:00 | **FAIL** | **10 of 12** | **94.44** of 90 | **6 of 7** |
| Q, ordinary, from 10:00 | **FAIL** | 12 of 12 | **94.91** of 707 | 7 of 7 |
| Q, expiry days, before 10:00 | **FAIL** | **2 of 4** | 96.88 of 32 | none, not tested |
| Q, expiry days, from 10:00 | **FAIL** | **3 of 4** | 97.93 of 242 | none, not tested |

- **Engine:** our forward is accepted for SENSEX's front in the older year. On expiry days the comparison with the vendor's forward was not tested: 2 days and none. Any SENSEX row built for 26 August to November 2026 carries `FWD_NOT_PROVEN` in every group, ordinary days from 10:00 included. What S3 and S6 proved is not touched.
- **V, the older year: our forward is the market's.** Day medians: 0.007 % of the index in the middle (5.8 points), 0.021 % at most. The vendor's forward (10 % a year) lies 0.039 % off in the middle and up to 0.149 %. V has its 45, 12 and 12.
- **Q, September to November 2026 and two days of August: not proven in any group.** From 10:00 on ordinary days by a hair, 94.91 against 95. No line moves. **Worse than NIFTY,** which passed that group.
- **Forecast:** right that V's day medians pass and that Q misses on expiry days and before 10:00. Wrong on V's run line, called tight: it held with room. Q's miss from 10:00 was not foreseen.
- **Ours lies below the future nearly always:** on 53 of 57 days in V, 15 of 16 in Q. Small in V; the cause is not known (TD-DATA1-NEW-16 has the same side).
- **The future's last trade** began one minute before the mark on 68.1 % of V's marks and 64.3 % of Q's; three minutes or more on 13.8 and 15.9 %.

## 23. S7's definitions, written 2 Jan 2027, before S5's result was seen

Script `data1_s7.py`, test `tests/test_data1_s7.py`; the exact text is the script's head. NIFTY's W1 runs unchanged (`data1_wallvol.py` with the builder `data1_build.py`, sha256 checked). Set in memory: the index, and the question to the stored chain, which asks for the front expiry only. Line: section 4.

- **Expected runs:** 497 on seven ordinary days, 138 on 5 and 12 November. Under 90 % judged, or over 10 % without a stored window: INCONCLUSIVE.
- **The builder also solves the next expiry,** because it needs two; nothing of that row is read, compared or shown.
- **A PASS does not prove the width of the window on an expiry day** (DX-17, L5).
- **Said beforehand:** likely to pass. What can go wrong: a slightly other window takes in or leaves out a large strike at its edge, and SENSEX's strikes stand closer together.

## 24. S7, the walls on our own window: FAIL on ordinary days, PASS on expiry days; recorded by the engine, 2 Jan 2027, 08:47 IST

Definitions accepted as written, 08:05 IST. Run once, 08:29 to 08:33 IST, production box, `~/data1-code` at `cb59646`, script `1b9ecc65...`, exit 0. Output: `DATA1_S7_output_2027-01-02.txt`, sha256 `4334b1ac...`, equal to the file on the box. Before it: no entry of the contamination register in its tables and days.

| Group | Verdict | Both walls the same, % of runs (98) | From 10:00, % | Control, % | Our window against the stored one: median, largest, % |
|---|---|---|---|---|---|
| Ordinary days, 497 runs | **FAIL** | **90.95** | 90.48 | 11.74 | 3.96, 11.50 |
| Expiry days, 138 runs | PASS | 99.28 | 100.00 | 5.07 | 60.80, 198.19 |

- **The miss stands.** No second run, no line moved.
- **All 45 misses are the window's width and nothing else:** with the stored window our open interest gives the right wall on every one. That agrees with S1. In the 15 misses that the output lists, our wall is always the farther strike, so our window was the wider one there.
- **The forecast was wrong** ("likely to pass"). What was named as the risk is what happened: a large round strike at the edge of a slightly other window.
- **The likely cause, not shown:** the clock. Ours counts to the contract's stop at 15:40. If the vendor counts to midnight, the same price gives our ATM IV about 3 % more at six days to expiry, 5 % at three, 14 % at one and 67 % on the expiry day at 11:00 (arithmetic, not data). The median of 60.80 % on expiry days is near that, and NIFTY's 60.57 % too (DX-17). Section 25, point (d), showed it: midnight is supported on ordinary days and not proven, and on expiry days neither clock fits (TD-DATA1-NEW-20). No window changes because of it.
- **Engine's ruling:** SENSEX's front walls may be built on our own window. Every ordinary-day row carries `WALL_WINDOW_NOT_PROVEN`, and no study uses those walls without saying so. Expiry-day rows need no such label; the limit on the width is stated in the coverage report. Why yes here and no for net gamma: here the cause is known and explains every miss.
- **Offered, not taken up now:** a finer label for runs whose wall would change with a window up to 12 % narrower or wider, tested on October 2026 under a line of its own. S7 stays FAIL whatever comes of it.
- **Neither window is the right one by nature.** The Board's rests on the vendor's volatility; ours would rest on ours, in every month alike.

## 25. A second diagnosis of S4's miss, 6 and 11 November: definitions, written 2 Jan 2027, before any figure of it was read

Allowed by the engine, 08:05 IST. Script `data1_s4_diag2.py`, test `tests/test_data1_s4_diag2.py`; the exact text is the script's head. **It judges nothing and proposes no line and no gate.** The same nine days as S4.

**The question:** is the vendor's stored gamma consistent with the vendor's own stored volatility on 6 and 11 November, as it is on the other days?

- **How:** from each stored leg's own volatility the gamma is computed on S4's forward, rounded to five decimals, and laid beside the stored one. The vendor's clock is not known, so all is done twice: to 15:40 and to midnight. An answer stands only if both clocks give it.
- **For each of the two days, against the other five ordinary days:** (1) the share of legs that agree within 0.00001 + 3 % lies below the lowest of the five; (2) net from the vendor's own volatility lies more than 1.5 times as far from the stored net as on the worst of the five; (3) with that net in place of the stored one, S4's outside runs of the day fall to half or fewer.
- **All three under both clocks: FAULT IN THE VENDOR'S DATA. None under both: CONSISTENT,** and the difference from ours lies in the volatility. Anything else: UNCLEAR.
- **Side by side:** 6 and 13 November, six days to expiry each; 11 and 4 November, one day each. A clock error alone would hit both of a pair.
- **(d), shown and deciding nothing:** the vendor's total volatility against ours, by day and clock.
- **Nothing follows from it by itself.** A fault would go to the operator through the engine (*engine*).

### The result, run once on 2 January 2027, 09:51 to 09:55 IST

Exit 0; output `DATA1_S4_DIAG2_output_2027-01-02.txt`, sha256 `16588a79`. Check: the stored legs by rule v1.2 against the stored net, largest difference 0. **Accepted by the engine, 10:27 IST. S4 stays FAIL. The question is closed; no third diagnosis.**

| Day | Days to expiry | (a) Legs that agree, to 15:40 / to midnight | (b) Own net | (c) Outside: S4, with the vendor's own volatility | (d) Vendor's total volatility / ours |
|---|---|---|---|---|---|
| 2 Nov | 3 | 99.17 / 99.45 % | 0.47 / 0.58 | 1, 3 / 1 | 0.9691 / 1.0213 |
| 3 Nov | 2 | 95.54 / 99.95 % | 0.54 / 0.48 | 0, 0 / 0 | 0.9559 / 1.0317 |
| 4 Nov | 1 | 68.24 / 98.23 % | 1.04 / 0.82 | 0, 8 / 0 | 0.9029 / 1.0342 |
| 5 Nov, expiry | 0 | 3.34 / 36.93 % | 4.39 / 1.36 | 0, 33 / 0 | 0.6902 / 1.2758 |
| **6 Nov** | 6 | 99.73 / 99.81 % | 0.39 / 0.19 | 30, 19 / 35 | 0.9558 / 0.9825 |
| 9 Nov | 3 | 98.88 / 99.28 % | 0.51 / 0.39 | 0, 0 / 0 | 1.0005 / 1.0541 |
| **11 Nov** | 1 | 69.06 / 93.84 % | 1.19 / 1.09 | 26, 16 / 8 | 0.8990 / 1.0486 |
| 12 Nov, expiry | 0 | 4.03 / 42.36 % | 2.60 / 0.47 | 0, 8 / 0 | 0.6849 / 1.0977 |
| 13 Nov | 6 | 98.79 / 98.74 % | 0.24 / 0.20 | 0, 0 / 0 | 0.9799 / 1.0072 |

- **6 November: CONSISTENT.** None of the three signs under either clock. The vendor's gamma follows its own volatility, so the difference from ours lies in the volatility. Its ratio in (d) is 2.5 % below that of 13 November under both clocks. Who is right is not shown.
- **11 November: UNCLEAR.** None under 15:40; signs 1 and 3 under midnight. 4 November has the same one day to expiry and no run outside, so a clock error alone does not explain it. **Cause open;** "likely another forward or clock" (section 21) is withdrawn for this day too (*engine*).
- **No fault in the vendor's data is shown,** so nothing goes to the operator.

**The 7,394 legs in the band without a usable volatility** (the engine's question; counted by day, 2 January, the same legs, the sum agrees):

| | 2 Nov | 3 Nov | 4 Nov | 5 Nov | **6 Nov** | 9 Nov | **11 Nov** | 12 Nov | 13 Nov |
|---|---|---|---|---|---|---|---|---|---|
| Legs | 0 | 1,591 | 1,306 | 1,111 | **1,136** | 915 | **594** | 446 | 295 |
| % of the day's legs | 0 | 17.70 | 13.76 | 11.74 | **11.68** | 9.05 | **5.66** | 4.85 | 2.90 |

- **Every one has a stored volatility above 100;** none is missing and none is below 1. 7,298 are puts in the money, 86 calls in the money, 10 out of the money.
- **Neither day stands out.** The share falls day by day from 3 to 13 November, and both days lie on that slope. 3 and 4 November have more, and no run outside. 6 November does have more than its pair 13 November (11.68 against 2.90 %), 11 November less than its pair 4 November (5.66 against 13.76 %).
- **They touch neither sign 1 nor sign 2:** (a) leaves them out, and (b) keeps the stored gamma for them. Why the vendor gives puts in the money such volatilities is not known, and not asked here.

## 26. What the gates allow for SENSEX's older year

| Series | State |
|---|---|
| Open interest a side, front; its change since the previous close from 10:00, the first session of a new front included; max pain | Accepted: S1, S1f, S1v |
| Gross gamma in the 5 % band, pin with `NEAR_TIE`, top share, front | Accepted: S3 (S2) |
| ATM IV and expected move, front and next; front less next | Accepted: S6 |
| Skew, front, ordinary days: call side; put side from 10:00 (`SKEW_PUT_OPENING` before). Next: with `WEAK CONTROL` | Accepted: S6, with L12 |
| Our own forward, front | Accepted: S5, V |
| Put and call walls, front, on our own window | Expiry days accepted; ordinary days with `WALL_WINDOW_NOT_PROVEN` (S7) |
| Net gamma, its sign, DEX | **Not built** |
| Skew of the expiring contract on its expiry day | `SKEW_NOT_CHECKED` |

## 27. State

| Point | State, 2 Jan 2027, 11:15 IST |
|---|---|
| Gates, order, lines, closed days; S1f; the future as referee | Accepted; the counts are enough (section 7) |
| S1v | **PASS** |
| S1 and S1f | **PASS, both; accepted** |
| The pull and the cut | Complete |
| The window SQL; the load of "gates" | Done and read back. Disk: 61 % of about 89 GB, settled by the engine; before any load its size in MB is said, and none goes past 80 % (about 71 GB) without its word |
| S2 | **PASS, accepted** (section 13) |
| S3 | **PASS, accepted** (section 15) |
| S6 | **FAIL,** the front's put skew on ordinary days before 10:00; 23 others PASS, accepted (section 16) |
| S4 | **FAIL** (section 18); net gamma and DEX are not built, in any period. The diagnosis is run and accepted (section 21). A second one, for 6 and 11 November, is written, `data1_s4_diag2.py` (section 25); **run and accepted: 6 November CONSISTENT, 11 November UNCLEAR; closed** |
| S5 | **V, the older year: PASS, accepted. Q, August to November 2026: FAIL** (section 22) |
| S7 | **FAIL on ordinary days, PASS on expiry days;** ruled on (section 24) |
| All seven gates | Run. What they allow: section 26. All ruled on, 2 January 2027 |
| The build of the older year | **Accepted, 2 January, 09:09 IST,** `DATA1_SENSEX_build_proposal_2027-01-02.md`, section 9. The code, the table's SQL and the tests are accepted at `2a8f507` (10:03 IST). `count 2025-06` is run: 20 sessions, no option bar on 5 June. Nothing is built, applied or loaded |
