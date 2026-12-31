<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_SENSEX_step4_2026-12-31.md -->
# Step 4, SENSEX: the gates, the periods, the pass lines and the closed days. 31 Dec 2026

**The seven gates, their order, lines and closed days are ACCEPTED by the engine, 31 Dec 2026, 07:12 IST, with three changes, all in the text now (marked *engine*). No SENSEX price, chain or gate figure was read for this page. Nothing is pulled or run yet: the pull waits for the counts of section 7 and for the engine's word on the definitions of S1.** The form of every gate is the one NIFTY passed. No line is made easier.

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
| S5 | Our forward against the future that expires with it | The forward | Section 3 | N2 |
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
| S5 | Day median within 0.035 % of the index (expiry days 0.020 %) on 90 % of days; runs within 0.085 % on 95 %; ours nearer the future than the vendor's forward on 90 % of the days that tell them apart (at least 5) |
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

The SQL of 2 and 3 is `DATA1_SENSEX_counts.sql`. **It waits for the engine's reading.** Tried on a scratch PostgreSQL 16 with made-up rows: a bar without volume, a bar at the mark itself and a day of another front are not counted.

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

## 9. State

| Point | State, 31 Dec 2026 |
|---|---|
| Gates, order, lines, closed days | Accepted |
| Sessions by name; S1f; the future as referee | Written in, as ruled |
| The SQL of counts 2 and 3 | With the engine |
| The pull | Waits for the counts and for the engine's word on S1's definitions (the head of its script) |
