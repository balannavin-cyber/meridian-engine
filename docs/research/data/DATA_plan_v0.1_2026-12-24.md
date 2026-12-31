<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA_plan_v0.1_2026-12-24.md -->

# Data lane: the plan, v0.3 (Thu 24 Dec 2026, evening): ACCEPTED by the engine with changes

*The file keeps its first name. v0.2 changes, all made before any comparison: part C added; pull time corrected; the thin-chain rule; the reference days of G6; the route for the pulled bars.*

*v0.3: the engine's rulings of 24 Dec, written in before any comparison (section 8). They override anything above them that differs.*

**Nothing is built.** Every pass line below was written before any comparison. A failed gate is recorded and not loosened; the build stops there.

## 1. The method in one paragraph

Take the 1-minute bars we hold for 1 Apr 2025 to 28 Aug 2026 and the stored snapshots from 26 Aug 2026, and cut them to one 5-minute chain (front and next expiry; the next expiry for 31 Aug to 22 Sep comes from part C of the pull). From each leg's **last trade** and its open interest, solve once per run: forward from put-call parity, then volatility, gamma and delta. The solver exists and was checked: the expiry lane's `expiry_solver.py`, used unchanged. Every series below comes from that one pass. Last trades are used throughout, because quotes exist only from 26 Aug; quotes serve to check them.

## 2. Series by series

| Series | Source | Method |
|---|---|---|
| Chain (DX-02) | `hist_option_bars_1m` to 30 Mar 2026; `fyers_chain_bars_1m` to 25 Aug; `option_chain_snapshots` from 26 Aug | Last finished bar at each 5-minute mark, 09:20 to 15:10. A leg with no trade yet keeps its last known OI, with its age stored. Source on every row, and **the time of the latest bar used, never later than the 5-minute mark**; also the time of the last bar with volume (`trade_ts`), which is the row's age (accepted 26 Dec) |
| OI change, walls, corridor, max pain (DX-04) | DX-02 | Board's formulas: largest put and call OI within 1.5 daily moves. OI change from two anchors, kept apart: the previous session's last OI, and 09:20. Expiry days follow ADR-034, with last trades in place of quotes for the straddle |
| Gamma family (DX-06) | DX-02 and the solve | Aggregation by the V2 rule v1.2, imported unchanged; only the gamma's source differs. Same method on every day from 1 Apr 2025, including the days V2 already covers |
| DEX (DX-05) | DX-02 and the solve | Call delta x OI x spot / 1e7; put delta = call delta - 1 |
| Volatility (DX-08) | DX-02 and the solve, both expiries | ATM IV, skew at 2 % each side, front less next, expected move. **Thin chain:** an expiry is solved only where at least five strikes within 2 % of the forward have a call and a put both traded in the last 15 minutes (**a bar with volume**; a copied bar is not a trade, 26 Dec); otherwise the reading is blank and marked `THIN`. Clock: exact seconds to the contract's stop in force that day |
| Futures (DX-09) | Held | Count done (S09); basis = near contract less spot |
| Breadth, daily (DX-10) | `equity_eod`; Fyers daily candles from January 2025 to 30 Sep 2025, and for any missing name after it (`equity_eod` is full only from 1 Aug 2025) | 10, 20, 40-day averages recomputed for every day |
| Breadth in the day (DX-11) | Fyers 5-minute stock candles, kept as files | Advance or decline against the previous close, with the live 0.05 % band |

**SENSEX before 23 Sep 2026 is `front only`** for OI change, walls, corridor, max pain, DEX, gamma and flip (engine, 26 Dec, after G1a). List and one consequence: `DATA1_D_copied_bars_2026-12-26.md`, section 3.

## 3. What Fyers allows (its documentation, read 24 Dec)

| Service | Prime plan | Meaning |
|---|---|---|
| Expired options and futures | NSE from 10 Oct 2018, BSE from 7 Aug 2023; 100 days a request; OI optional; IV and greeks optional | Covers the whole target period on both indices, so it can prove the older vendor year and replace any bad part of it. Its greeks are a third opinion only, never a source |
| Stock candles | Inside the day: NSE from 4 Dec 2017 (another page says 3 Jul 2017), 100 days a request. Daily: from 1998, 366 days a request | **Enough history to rebuild breadth from 1 Apr 2025**, once the probe below passes |
| Limits | 10 a second, 500 a minute, 500,000 a day. More than 3 breaches of the minute limit in a day blocks the account for that day | November's pull ran at 2.9 a second with no error |

**Not in the documentation:** whether stock candles are adjusted for splits and bonuses, and whether renamed or delisted names still return. **The probe of 26 Dec settled both.** HDFC Bank and Bajaj Finance show no break at their 2025 bonus or split, daily or 5-minute (largest moves 3.6 % and 7.4 %), so candles are adjusted. Every session is there: 249 days in 2025; 187 days of 5-minute bars from 1 Apr to 31 Dec, the same count as our index days. A renamed company answers under its new symbol with its history (ETERNAL, TMPV); the old symbol is refused. So breadth takes both the price and the previous close from Fyers, never one from each source. **A limit that stays:** the list of about 1,381 names is today's list, so names that have since left the market are missing from the past.

**Futures hole:** no pull is needed. It was filled on 8 Dec.

## 4. The proof material: overlap pull (DX-13)

The older periods have no stored walls, DEX or volatility to compare with. So the bar-based method is proven where both exist, and the older vendor is proven against Fyers.

- **Part A:** both indices, 5 to 30 Oct 2026 (18 sessions, free days, outside the hold-out), 14 expiries: 12 front and next, plus 2 month-end ones the puller adds.
- **Part B:** four weeks an index inside Apr 2025 to Mar 2026, one a quarter, fixed before the pull: the weeks of 16 Jun, 15 Sep and 15 Dec 2025 and 9 Mar 2026; three expiries a week so that front and next exist every day, about 25 expiries.
- **Part C:** both indices, 31 Aug to 22 Sep 2026, about 10 expiries: the next expiry our own capture did not take. It is data, not proof, and is used only once G1a has passed.
- Together **49 expiries, 22,670 calls** (plan-only run L6, 24 Dec 18:17 IST: A 6,542, B 11,854, C 4,274), 80 to 130 minutes on the Local PC. Run by `data1_pull.py`, which holds the engine's limits (section 8).
- **Route to the box (R6).** The puller's files stay on the PC. A cut goes into **two new tables of the lane's own** (`DATA1_R6_tables_PROPOSED.sql`): parts A and B in one that is dropped whole, part C in one that is kept. `data1_cut.py` makes the rows on the PC: every 5-minute mark and the 15:30 reading, plus the minutes 3 before, 1 before and 1 after at twelve half-hour marks a day, which is what the minute tests of G1 need. **Cut done 26 Dec: 4,348,953 rows (3,498,357 and 850,596), about 0.75 GB**, against a database of 51 GB; every one of the 16,590,064 bars accounted for. `fyers_chain_bars_1m` is not touched.

## 5. The gates

Compared at each stored run's own time, on October 2026, 09:20 to 15:10, NIFTY first, then SENSEX with its own verdict. Expiry days (NIFTY 6, 13, 19, 27; SENSEX 8, 15, 22, 29) get their own verdict, to 15:00. **Near-tie** = the runner-up holds 98 % or more of the leader (OI) or 95 % or more (gamma); near-ties are counted apart, and over 15 % of them makes the gate inconclusive. **Control on every gate:** the same comparison with the days shifted by one session must fail.

| Gate | Pass lines, all needed | Where the figure comes from |
|---|---|---|
| **G1a** Fyers bars against stored snapshots (Part A) | Sum of leg OI differences / total OI: at most 1.0 % front and 1.5 % next, every day. Total OI a side: median difference at most 0.3 %. Error at the right minute below the error three minutes earlier, every day (at the twelve half-hour marks). **Exact definitions: the head of `DATA1_G1a_compare.sql`, fixed 26 Dec before any comparison.** A leg not traded that day carries its last earlier reading; a leg Fyers does not hold counts in full as a difference; an expiry's first pulled day is shown but not judged | 15 Dec: 0.18 to 0.70 % over 8 groups. 17 Nov: medians 0.14 and 0.005 % |
| **G1b** Older vendor against Fyers (Part B) | The same lines; and at the same minute, error in price and OI below that of the minute before and after, every day (at the twelve half-hour marks). **Fixed 26 Dec, before any comparison:** the minute test uses only legs with a trade in that minute at both vendors, and its smallest cell is in section 9 | Futures OI from the same two vendors was equal at the same minute on 98 % or more of cells |
| **G2** OI and walls | Formula: stored chain through our code gives the Board's wall on 100 % of runs. Bars: same put wall and same call wall on 98 % of runs that are not near-ties. OI change a side: error at most 0.6 % of that side's OI on 95 % of runs. Max pain: same strike on 95 %, never more than one strike away | 17 Nov: largest strikes the same on 8 of 8 snapshots. The 0.6 % is two OI readings, each within 0.3 % |
| **G2b** Pre-open anchor | Previous session's last OI a side within 1 % of the stored pre-open figure. If it fails, only the "since 09:20" change is kept | Same basis; one test, one consequence |
| **G3** Gamma | Formula: stored vendor gamma through our code gives the stored V2 row to 1e-6. Own solve: same gross pin on 95 % of runs that are not near-ties; gross in the 5 % band within 5 % (median) and 10 % (nine runs in ten); same net sign on 95 % of runs where net is 5 % or more of gross; top share within 1 point (median) | 3 Dec: own pin equals the vendor pin on 98 to 100 % of ordinary runs; bars against quotes, gamma 0.8 to 3.0 % apart in 17 of 18 cells |
| **G4** DEX | Against the book rebuilt from stored vendor call deltas (put = call - 1): net difference at most 3 % of gross on 95 % of runs; same sign on 95 % where net is 5 % or more of gross. Ordinary days only: on expiry day the vendor's delta runs on another clock, so no comparison is valid and the series is marked "not externally checked" | Median gap between solved and vendor delta 0.003 to 0.0185 on ordinary days |
| **G5** Volatility | Against the same solve on quote mids: ATM IV within 2 % (median) and 5 % (95 % of runs); skew and front-less-next within 0.5 volatility points (median); expected move within 2 % (median) | Gamma moves as 1 / volatility, so the 0.8 to 3.0 % above applies; two readings of 2 % at IV 12 to 17 give about 0.5 points |
| **G6** Breadth | Stored good days, Sep to 26 Nov 2026: net score (-100 to +100) within 2 points (median) and 5 points (95 % of marks); same regime word on 95 %. Shares above the averages within 2 points on every day. **Reference days (set after S11 and S13, before any comparison):** score, only marks with 1,250 names or more; shares, 1 Oct to 26 Nov only, because September's stored averages cover about 755 names a day | About 5.6 % of names have no live tick; at a 40-point difference that moves the score by 2.2 |
| **G7** Futures | S09: 18 sessions on DEC and SENSEX NOV, 16 on NIFTY NOV (expired 23 Nov), one more each if Muhurat traded; no empty OI. **Count half PASSED 24 Dec** (19, 19 and 17, Muhurat traded). Basis against stored basis: median difference at most 0.02 % of the index | The futures lane measured 3 to 5 points |

`hist_gamma_metrics` is compared with the rebuilt net gamma over the older year and **reported without a pass line**: it is another method.

## 6. Size

| Job | Machine | Size |
|---|---|---|
| Overlap pull | Local | 22,670 calls, 80 to 130 minutes |
| Cut to 5 minutes | Box, after 15:55 | About 407 sessions x 2 indices, one query a day. The expiry lane's like job took about 6 seconds a day-pull: under 2 hours, in parts |
| Solve | Box, `ulimit -v 700000` | About 115,600 solves (407 x 71 x 2 x 2). The expiry lane's check ran 8,501 runs in 59 minutes, each solved about nine times: at that rate about 1.5 hours |
| Stored result | New table, one row a run and expiry: about 115,600 rows. Per-strike rows in files, not the database (51 GB on 24 Dec; the largest table is 19 GB) | The table's DDL goes to the engine |
| Breadth pull | Local | About 12,400 calls, about 70 minutes at the measured speed; about 42 million 5-minute bars, files only, closes only (the PC has 3.7 GB free); the result is about 29,000 rows |

## 7. Order

| Step | What | Waits for |
|---|---|---|
| 0 | The read-only checks | Done, except S17 |
| 1 | Overlap pull A, B and C; stock probe | **DONE 26 Dec**, 06:05 to 07:46 IST: 49 expiries, 22,670 contracts, 16,590,064 bars, no empty OI. **Corrected 27 Dec: not "no failed call"; six contracts were lost to a passing error (TD-DATA1-NEW-15).** Manifest sha256 `99041e43c60b745562934fa470a85ad92c8a1802ffe58cbf0bdf38ab007aeaef` |
| 1b | Cut the bars to load-ready files on the Local PC, `data1_cut.py` | **DONE 26 Dec** |
| 2 | G1a and G1b | Tables applied and loaded 26 Dec. **G1a, 26 Dec: NIFTY front and next PASS, SENSEX front PASS, SENSEX next FAIL** (`DATA1_G1a_verdict_2026-12-26.md`). **Accepted by the engine 26 Dec, SENSEX next recorded as failed.** **G1b, NIFTY, 26 Dec: FAIL, front and next, on one cell each** (`DATA1_G1b_verdict_2026-12-26.md`); accepted as recorded, step 5 waits. **Rerun on the corrected script: SENSEX front and next PASS; NIFTY FAIL on the same two cells.** **The new one-sided gate for NIFTY, G1c, 28 Dec: PASS, front and next** (section 14.2) |
| 3 | **NIFTY, October 2026:** walls, gamma, DEX, volatility, one gate at a time | **G2, 26 Dec: max pain PASS; walls PASS on expiry days, INCONCLUSIVE on ordinary days, not tested for the next expiry; OI change FAIL; G2b FAIL** (`DATA1_G2_verdict_2026-12-26.md`). Accepted as recorded, 26 Dec. **G2c PASSED, 26 Dec** (section 10); G3, G5 and the DEX book may go on, each with its verdict before and from 10:00. **Formula half of G3: PASS, 26 Dec**, 1,270 of 1,270 runs (`DATA1_G3_verdict_2026-12-26.md`), accepted by the engine 26 Dec. **Its own solve, 26 Dec: PASS on ordinary days (before and from 10:00) and on expiry days before 10:00; FAIL on expiry days from 10:00, net sign 93.18 % against 95 %.** Accepted as recorded by the engine, 26 Dec: **gross in the band, pin with `NEAR_TIE`, and top share are accepted methods** (NIFTY front, Fyers bars, stored spot); **net and its sign are not**, on any day type. **Diagnosis, 26 Dec:** the gammas differ in shape inside the band, by about 4 % of gross in net; the 5 % floor lies inside that. **Cause found, 26 Dec: the vendor's forward (spot plus about 10 % a year). The October future sides with ours** (verdict, sections 4 and 5). **G5, 26 Dec: PASS on every judged line** (`DATA1_G5_verdict_2026-12-26.md`), accepted by the engine with four limits (section 13). G4 waits: the vendor's deltas, its reference, rest on the same forward |
| 4 | The same for SENSEX | Step 3 accepted |
| 5 | NIFTY June 2025, one month, then the older year, both indices | G1c accepted 28 Dec (R2 is given); **the check of the spot source for the older year, gate SP1** (section 15.1); then the engine's word |
| 6 | 24 Aug to 26 Nov 2026 | Step 5; part C; read grant (R4). The top-up pull for 24 and 25 August, NIFTY, is allowed (engine, 26 Dec): `data1_topup.py`, files only. **Pulled 26 Dec** |
| 6a | 30 Mar to 22 May 2026 (READ-2's reserve) | **The engine's separate word** |
| 7 | 25 May to 21 Aug 2026 (the hold-out) | The engine's separate word (R1) |
| Beside 2 to 6 | Breadth: probe, pull, G6. Local PC only | Step 1 |
| Last | Repriced flip on own volatility (R3) | Every other series accepted |

Nothing is built after 26 Nov 2026 (NIFTY) or 30 Nov (SENSEX) before the Q1-R look.

## 8. The engine's rulings, 24 Dec 2026

| # | Ruling | Where it is held |
|---|---|---|
| R1 | Hold-out last, on a separate word. The reserve, 30 Mar to 22 May, also waits for a separate word | Section 7, steps 6a and 7 |
| R3 | Repriced flip on own volatility: own column, built last, on the code after FX-23b, marked "not externally checked". Compared with the stored flip and reported without a pass line; empty rows reported by month | Section 7, last line |
| R4 | Read grant and undo together; the undo runs the day the extraction ends | `DATA1_R4_read_grant.sql`, `DATA1_R4_read_grant_UNDO.sql` |
| R5.1 | Pull outside market hours, at most 300 calls a minute, stop at the first rate-limit error; first confirm the account | `data1_pull.py`. **Account confirmed from the code:** the live futures capture (`services/futoi`) calls Dhan with the Dhan credential; no Fyers call exists in the engine's code. The pull uses the operator's own Fyers login |
| R5.2 | Latest-bar time on every rebuilt row, none later than its mark | Section 2; refused by the tables themselves (R6) |
| R5.3 | **Coverage line, reported, not a gate:** a month of a series is "usable" when the reading exists on at least 90 % of runs on at least 90 % of its days; otherwise kept and marked thin | Every coverage report |
| R5.4 | Each gate's verdict table goes to the engine before the next step starts | Section 7 |
| R6 | DDL to the engine first; box role reads only; row security on; dropped by the operator after the gates, except part C | `DATA1_R6_tables_PROPOSED.sql` |
| Disk | **Room found (engine, 26 Dec).** 56 % full, 13 GB free on 25 Dec. The build may start after the engine has seen G1a's verdict. **Stop at 80 % disk** | Steps 3 onward |

On the box: one month at a time, finished files moved off, **stop at 80 % disk** (engine, 26 Dec; was 89 %). The market-hours rule and `ulimit -v 700000` hold.

**Added 26 Dec by the engine:** the proof table accepts only the five pulled windows; G1a's definitions are confirmed; in its control a leg with no bar takes the same earlier reading as the main comparison; the verdict table also reports runs against 71 expected, the cells not judged, and the database size before and after the load; if the loader hits its 120-second limit it stops and reports.

## 9. Question D: the engine's conditions, 26 Dec 2026, and the rules they ask for

**Condition A, after the reload:** 3,498,357 and 850,596 rows again, and G1a rerun equal to the 72 cells of its verdict (`DATA1_G1a_recheck_NIFTY.sql`, `DATA1_G1a_recheck_SENSEX.sql`: the database does the comparing).

**G1b, minute test: legs used and the smallest cell.** A cell is one index, day and expiry, at the twelve half-hour marks. A leg is used at a mark only if both vendors have a trade in that very minute. The number of leg readings is shown for each cell. **A cell counts as tested with at least 100 leg readings, spread over at least 8 of the 12 marks.** A smaller cell is shown as "not tested": it neither passes nor fails. An index and rank with fewer than half of its cells tested is "not proven", which is not a pass.

**Condition B: which legs feed the solve** (accepted by the engine as written, 26 Dec, before any comparison of G3 to G5). `expiry_solver.py` stays unchanged: an old price is handed to it as empty. For the older vendor `trade_ts` is its bar time.

| Quantity | Legs that feed it | If they are missing |
|---|---|---|
| Any price | **Fresh** = `trade_ts` within the 15 minutes before the mark. Everything else is **stale** and its price is not used anywhere | - |
| Whole expiry | At least 5 strikes within 2 % of the forward with call and put both fresh (the `THIN` rule) | Blank, `THIN` |
| Forward | Strikes within 0.4 % of spot (the solver's own band) with call and put both traded in the last **5** minutes, because a call and a put from different moments bend the forward; median of strike + call - put; at least 2 such strikes | Blank, `THIN_FWD` |
| ATM volatility | The nearest fresh, solved strike on each side of the forward, each within 1 % of it; straight line between them; a strike's volatility is the mean of its fresh legs | Blank, `THIN_ATM` |
| Skew at 2 % a side | The same, around the strike 2 % away | That side blank |
| Front less next | Both expiries' ATM volatility | Blank |

**A strike with a stale price keeps its full open interest and gets a filled volatility:** the straight line, in strike, between the nearest fresh solved strikes on its two sides; beyond the outermost one, that one's value. Gamma and delta come from the filled value by the solver's own formulas, on the same forward. If one leg of a strike is fresh, the strike uses that leg. A fresh price that cannot be solved (at or below its intrinsic value plus one tick) is treated as stale.

**Every run stores** the number of filled strikes and their share of gross gamma, and the gates report them beside the verdict. No pass line is attached to that share, and none of section 5 changes. **Label, fixed 26 Dec before G3 runs:** a row where filled strikes hold more than **20 %** of gross gamma is marked `FILLED_HIGH`. It is a label, not a gate. Why 20 %: if the filled strikes' gamma were wrong by a quarter, a 20 % share would move gross by 5 %, which is G3's median line.

**SENSEX, first session of a new front:** the change from the previous session stays blank. G2b tests that reading as its own line in step 4; it is used only if that passes and the engine accepts it.

## 10. Gate G2c: a new gate for what G2 left open. ACCEPTED by the engine, 26 Dec 2026, with four additions

**Result, 26 Dec: PASS on every line**, front and next (`DATA1_G2c_verdict_2026-12-26.md`). The 10:00 cut stays.

**Accepted by the engine, 26 Dec, ~18:00 IST, as methods:** OI change since the previous close, put and call walls, corridor, max pain. **Limits, all of them binding:**
1. NIFTY only, front and next. SENSEX has its own test (step 4).
2. Fyers bars only. The older vendor waits for G1b.
3. Only where the bars run to the contract's stop: 15:30 to 31 July 2026, 15:40 from 3 August to 4 December 2026.
4. From 10:00 only.

**DEX flow** may be built and tested, starting from the previous close. **Order:** G3's formula half, G3's own solve, G5, G4, for NIFTY October, each verdict split before 10:00 and from 10:00; G1b beside them. Asked for, not blocking: how many runs the near-tie rule decided. **0 of 635 front runs, 2 of 639 next runs**; the walls pass without the rule too.

It loosens no line of G2: it tests a different quantity, on days this lane has not compared. Everything below was written before the November pull. The exact definitions are the head of `DATA1_G2c_compare.sql`.

| Line | Definition | Pass |
|---|---|---|
| Closing reading | Side total OI of the bars at 15:40, the contract's stop, against our own 15:40 run | Within 0.6 % on every day and side, 30 October included |
| **OI change since the previous close** | OI at the mark less the closing reading of the previous session; stored against stored, bars against bars. 10:00 to 15:10 | At most 0.6 % of the side's OI on 95 % of run-sides |
| Walls, near-ties included | As G2, but on a near-tie the bars' wall may be either of the two tied strikes. All runs count | 98 % of runs |
| Walls, next expiry | As above. The window for both sides comes from the stored vendor volatility at the strike nearest spot | 98 % of runs |
| Control | The same marks against the next session's bars | Must miss each line |

**(a)** The side gap is reported at every mark from 09:20 to 10:30 (`DATA1_G2c_opening.sql`), shown and not judged. The 10:00 cut may move later on it, never earlier.

**(b)** The pull starts on 30 October and keeps bars to the contract's stop, 15:40. 30 October gives only its closing reading, the anchor for 2 November. The shared puller drops bars from 15:30 on; `data1_g2c.py` moves that one limit in memory and leaves the file unchanged.

**(c) Sessions, listed before the pull** (`DATA1_G2c_sessions.sql`, run 26 Dec): 2, 3, 4, 5, 6, 9, 11, 12 and 13 November, nine sessions; anchor 30 October. Each has 71 runs from 09:20 to 15:10, two runs after 15:35, no empty OI and vendor volatility on every row. Expiry days: **3 and 9 November**. Expiries: 3, 9, 17 and 23 November. 10 November is not in our capture. Muhurat is left out: our capture holds no session on another day, and a day outside this list is dropped by the cut and named.

The next expiry of 4 and of 11 November was not in our chain the session before, so its change has no stored start: blank, not judged.

**(d) How late the October bars were** (`data1_open_lag.py`, run 26 Dec): on the 20 failing day-sides the bars reach our 09:20 total **1 to 5 minutes later, 1 minute on 13 of them**. OI grows so fast after the open that one minute is enough to fail. Table in `DATA1_G2_verdict_2026-12-26.md`, section 6. Why only some days lag is still not known.

**The series is "since the previous close"**, not the Board's "since the pre-open chain". The two are the same except where the exchange revises OI overnight (up to 2.3 % of a side in October).

**`OPENING`:** every rebuilt row before 10:00 carries this label, on every rebuilt day, the older year included, where it cannot be tested. The OI change is blank there.

**G3, G5 and the DEX book go on** while G2c is open, on the engine's condition: each reports its verdict twice, before 10:00 and from 10:00. DEX flow waits for G2c.

**If G2c passes:** a top-up pull of the last ten minutes for 24 and 25 August 2026 only. 3 to 21 August waits for the engine's separate word.

The proof table takes the November rows only after `DATA1_G2c_table_window_PROPOSED.sql` is accepted.

## 11. Definitions of G3's own solve and of G1b, written 26 Dec 2026 before either was run. CONFIRMED by the engine the same evening, with two additions and one amendment

**The engine, 26 Dec, ~20:15 IST, before either was run:** all definitions accepted, the 10 % limit on blanks included.
- **Addition A:** G3's control must miss the gross line. That line has two halves (median 5 %, nine runs in ten within 10 %); missing either is a miss. Every line of the control is shown. If it does not miss the gross line, the group has no verdict.
- **Addition B:** the verdict opens with its scope: NIFTY, front expiry, October 2026, Fyers bars, stored spot.
- **AMENDMENT of section 5, the engine's, 26 Dec:** G3's pin line is "same strike on 95 % of **all** runs, either tied strike counting on a near-tie". The first line (95 % of the runs that are no near-tie, over 15 % near-ties inconclusive) is shown beside it and decides nothing. **Condition:** every rebuilt row whose own runner-up holds 95 % or more of its own leader carries the label **`NEAR_TIE`**.
- **Runs:** on the production box, read-only, one at a time: G3, G1b NIFTY, G1b SENSEX. Each verdict table goes to the engine before the next run.
- **Owed before step 5:** a check of the spot source for the older year. G3 uses the stored spot, and the older year has none.

The rules of section 9 are not changed. The exact text is the head of each script: `data1_g3_own.py`, `data1_g1b.py`. The solve itself is `data1_solve.py`, one module for G3, G4, G5 and the rebuild. `expiry_solver.py` here is an unchanged copy of the expiry lane's file (branch `expiry/q1q2`, sha256 `620c4756...`), checked each time it is loaded.

**What sections 5 and 9 left open, and how it is settled:**

| # | Gate | Point | Definition |
|---|---|---|---|
| 1 | G3 | Order of the blanks | `THIN_FWD` is tested first, because `THIN` and `THIN_ATM` need a forward. A blank run has no gamma row at all, also for `THIN_ATM` |
| 2 | G3 | How blanks count | Never a match, in no median, counted by kind. **New:** more than 10 % blanks in a group makes the group INCONCLUSIVE (the engine's own coverage line, 90 % of runs) |
| 3 | G3 | Groups | Ordinary and expiry days, each before 10:00 and from 10:00: four verdicts |
| 4 | G3 | Near-tie | Read from the stored rows only. Pin over all runs, either tied strike counting: **decides** (amendment above). The first line is shown beside it |
| 5 | G3 | `FILLED_HIGH` | Every line on all rows, which is the verdict, and again without those rows. The share is of gross in the 5 % band |
| 6 | G3 | Open interest and spot | Open interest from the bars, as G1a. Spot is the stored run's on both sides: it sets the bands and the scale only |
| 7 | G3 | Days | 5 October is shown, not judged: no earlier session to carry open interest from. 20 October has no stored row |
| 8 | G3 | Control | The next session's solve, same contract and clock; on the expiry day the session before, since the contract has no next one. It must miss the gross line (addition A) |
| 9 | G1b | Which vendor is the base | Fyers: differences are a share of its open interest. A leg only one vendor holds counts in full |
| 10 | G1b | Carried readings | Both vendors carry from earlier sessions of the same week only, because Fyers was pulled for those weeks. An expiry's first pulled day is not judged on open interest; the minute test needs no carry and counts on every day |
| 11 | G1b | Verdict | One for each index and rank. FAIL if any judged cell misses a line, any tested cell misses the minute test, or any control does not miss; NOT PROVEN under half tested; else PASS |
| 12 | G1b | Shown, not judged | Leg differences before and from 10:00; share of same-minute readings with equal price and equal open interest; share of open interest on legs the older vendor never shows |

**Tests:** `tests/test_data1_own_solve.py`, 48 of 48 with the diagnosis: an artificial market with a known answer, and each rule broken on purpose. Both scripts also ran on a scratch PostgreSQL 16 through the box reader's own wrapper and gave the known answer. No real price was read.

## 12. Definitions of G5, volatility, written 26 Dec 2026 before it was run. CONFIRMED by the engine the same evening, with two additions

**The engine, 26 Dec, ~22:05 IST, before the run:** definitions accepted as written.
- **Addition (a):** the exception of row 6 covers only the expiring contract on its own expiry day. The next contract's skew stays judged. In the rebuilt series an expiring-day skew carries the label **`SKEW_NOT_CHECKED`**.
- **Addition (b):** shown, not judged: the forward from last trades less the forward from quote mids, in points, for each group, median and 95th percentile.
- G5 and the two G1b reruns run one at a time; each table goes to the engine before any proposal.

The lines of section 5 are not changed. Exact text: the head of `data1_g5.py`. Both sides go through one function, `data1_solve.solve_mark`; only the prices differ: last trades of the Fyers bars against the mids of our own stored quotes at the same run. No vendor figure is read, so the vendor's forward (TD-DATA1-NEW-14) cannot touch this gate. This lane has not compared October's bars with its quotes.

| # | Point | Definition |
|---|---|---|
| 1 | Reference | Mid of a usable quote: bid above 0, ask not below bid, spread at most 5 % of the mid or 4 ticks (the expiry lane's rule). The same `THIN` rules apply to it |
| 2 | Clock | Minutes from the mark to the contract's stop, 15:40 in October, the same on both sides |
| 3 | Skew | IV at 2 % below (put side) and above (call side) the forward, less ATM IV, in volatility points |
| 4 | Expected move | (Call + put at the strike nearest the forward) / 0.798, the expiry lane's formula. Ours needs both legs fresh |
| 5 | Verdicts | One for each quantity, in each group: front on ordinary days, front on expiry days, next; before and from 10:00 |
| 6 | **Exception, accepted** | Skew on expiry days is shown and not judged: 2 % away, the expiring option is worth about a tick |
| 7 | Blanks | Over 10 % of runs with a reference that ours lacks, or over 10 % of runs without a reference: INCONCLUSIVE |
| 8 | Control | The next session, same contract; on the expiry day the session before. It must miss the ATM line, else nothing in the group has a verdict. Where another quantity's own control does not miss its line, its verdict carries `WEAK CONTROL` |
| 9 | Days | 5 to 30 October, 21 October left out. 5 October is judged: no open interest is used |

**Tests:** `tests/test_data1_g5.py`, 16 of 16, and one run on a scratch PostgreSQL 16 through the box reader's own wrapper. No real price was read.

## 13. The engine's rulings of 26 Dec 2026, ~22:25 IST

**G5 accepted as methods:** ATM IV, front less next, expected move and skew, for NIFTY, Fyers bars, stored spot. **Limits:** (1) no skew for the expiring contract on its expiry day (`SKEW_NOT_CHECKED`); (2) the next expiry's skew carries its weak control; (3) the THIN rules are untried; (4) the older year still needs G1b and a spot source.

| # | Ruling | What this lane does |
|---|---|---|
| 1 | G1b, SENSEX front: PASS, accepted | - |
| 2 | Both indices are rerun on the corrected `data1_g1b.py` (`4aeca17f...`). Every cell reported, first tables kept. NIFTY stays FAIL on its two cells | To run |
| 3 | A new G1b gate for NIFTY, on weeks not yet compared, **one-sided**: a leg the older vendor lacks counts in full; a leg Fyers lacks is not judged, is counted, and above a cap stated beforehand the cell is not tested. The treatment of readings where the older vendor leads by a minute is stated too. Weeks and definitions to the engine before the pull | To write |
| 4 | Net gamma and its sign are proven by two gates, both written first. **(a) Reproduction:** our solve on spot plus 10 % a year against the stored net, NIFTY 2 to 13 November. **(b) Forward:** our parity forward against the future on co-expiry days not yet looked at, every such week held outside the hold-out and the reserve, the older year included. Each line is derived from the quantity's scale before measuring | To write |
| 5 | **G4's reference is replaced before any run.** The vendor's deltas rest on spot plus about 10 % a year (TD-DATA1-NEW-14), so a test against them would measure the vendor's forward and not our book. New form: reproduction on the vendor's forward, then our own forward as the series built. The line of section 5 is void | To write |
| 6 | One Fyers call for four named contracts (27,400 call and put, 27,450 call of 16 Dec 2025; 17,000 call of 30 Dec 2025), nothing loaded: `data1_ask.py`. From now on every refused contract is logged by name: `data1_pull.py` writes `data1_refused.csv` | To run |

**An order given as a safeguard holds** (engine, on the runs of 26 Dec): where the engine names the order of runs, no run is moved ahead of another.

## 14. New gates, written 26 Dec 2026 before any of them was run. ACCEPTED by the engine, 27 Dec 2026, with three additions

- **(A)** N2 gives separate verdicts for source V (older vendor) and source Q (own quotes). Said beforehand: a pass on Q with a fail on V points at the older vendor's prices or clock, not at the method.
- **(B)** The older year's spot source in N2 is `hist_spot_bars_1m`, and only a bar finished by the mark is used.
- **(C)** G1c reports the share of leads for every cell and overall. **If they are more than a trace, the engine will rule that the older year uses the bar finished two minutes before the mark**, so that no rebuilt row can hold open interest from after its mark.
- Order on the box: `repro`, then `forward`, one at a time. Each verdict table goes to the engine before any proposal.
- G1c's pull (`data1_g1c_pull.py`): outside market hours, at most 300 calls a minute, with the fixed puller. SQL for the proof table's window goes to the engine before the load.
- **Every later pull of any kind goes through `data1_pull.py`.** The shared `fyers_pull_chain_1m.py` was fixed at the source by the fix lane the same day; from now on it is taken from `tools/fyers_pull/` on `main`, and its hash is recorded with each pull. Lost contracts are not patched into the loaded proof table.

### 14.1 Net gamma, DEX and the forward (`data1_net.py`; exact text at its head)

**Result, 27 Dec** (`DATA1_net_verdict_2026-12-27.md`): **N1 PASS, four of four. G4 PASS, four of four. N2, older vendor: PASS, four of four. N2, own quotes: FAIL on ordinary days before 10:00 and on expiry days, PASS on ordinary days from 10:00.** To the engine.

**Why two steps:** the stored net and the vendor's deltas rest on the vendor's forward. Reproduction on that forward proves everything but the forward. The future proves our own forward. Both are needed.

| Gate | Days | Lines |
|---|---|---|
| **N1** net gamma, reproduction on spot plus 10 % a year | NIFTY front, 2 to 13 Nov 2026 | Gap in % of the stored gross. Ordinary days: median at most 1.0, and at most 2.5 on 95 % of runs. Expiry days: 2.0 and 5.0. Same sign on 95 % of runs where the stored net is at or over 2.5 (5.0) |
| **G4** DEX, reproduction. **Replaces the line of section 5 before any run**, because the old reference carries the vendor's forward (TD-DATA1-NEW-14) | The same, front and next; not the expiring contract on its expiry day | Net difference at most 3 % of gross on 95 % of runs; same sign on 95 % where net is 5 % of gross or more. The numbers of section 5 stay |
| **N2** the forward against the future | NIFTY, every held day on which the front option and a future expire together, outside the reserve, the hold-out and October 2026. V: older vendor, Apr 2025 to 27 Mar 2026. Q: own quotes, 23 to 29 Sep and 18 to 23 Nov 2026 | Day median within 0.035 % of the index (8 points) on ordinary days and 0.020 % (5 points) on expiry days, on 90 % of the days. Single runs within 0.085 % (20 points) on 95 %. Where our forward and the vendor's differ by 0.07 % or more, ours is nearer the future on 90 % of such days (at least 5 needed) |

**Scales behind the lines:** one point of forward moves net gamma by about 0.14 % of gross on an ordinary day and 0.5 % on an expiry day (October, not used in these gates); the forward from trades differs from the one from quotes by 1.7 to 4.1 points in the median and up to 12.9 at the 95th percentile (G5); the 10 % is good to about 1 %, which is 4 points at six days; the vendor rounds gamma to 1e-5, about 0.2 % of gross; the index moves about 9 points in a minute. Expected: N1 about 0.6 and 2 on ordinary days, 1.3 and 4 on expiry days.

**In the rebuilt series** a net gamma under the 95 % line (2.5 or 5.0 % of our gross) gives no sign and carries **`NET_SMALL`**.

**Found on artificial data, before any run:** on a forward that is not the market's, an in-the-money put gives a far call worth one tick a delta near 0.1. A call without a volatility of its own therefore takes the out-of-the-money side's.

Verdicts before and from 10:00; blanks over 10 % are INCONCLUSIVE; the next session as control must miss a line. **Tests:** `tests/test_data1_net.py`, 22 of 22, and one run on a scratch PostgreSQL 16 through the box reader's wrapper.

### 14.2 G1c: the older vendor against Fyers, NIFTY, one-sided

**Result, 28 Dec: PASS, front and next** (`DATA1_G1c_verdict_2026-12-28.md`). Leads 0.134 % of readings. To the engine.

**Pulled 27 Dec, 09:01 to 09:25 IST, COMPLETE:** 12 expiries, 5,676 contracts, 2,514,155 bars, no error, no empty OI; `DATA1_G1c_pull_output_2026-12-27.txt`. Puller sha256 on the PC `a846f8e6...` (Windows line ends), `a2029204...` in git; `data1_pull.py` `bc7f6de5...` / `bf82b805...`. **Written before any comparison:** the cut and load `data1_g1c_cut.py`, the gate `data1_g1c.py`, the table's window `DATA1_G1c_table_window_PROPOSED.sql`.

**Fixed where the table below leaves it open, before any comparison:** a cell over the cap has no part in the verdict (lines, minute test, control); "tested" means under the cap and with 100 readings over 8 marks; the cap is taken on open interest summed over the marks, call side and put side apart; leads leave the open-interest sums only, never price; readings where the older vendor is a minute behind are counted and shown.

| Point | Definition |
|---|---|
| **Weeks**, one a quarter, none compared before | 19 to 23 May 2025, 18 to 22 Aug 2025, 10 to 14 Nov 2025, 19 to 23 Jan 2026. The contracts Fyers lists for front, next and month-end, as in part B |
| Lines | Those of G1b, unchanged: leg gap 1.0 % front and 1.5 % next; each side's median 0.3 %; error at the mark below the error three minutes earlier; the minute test |
| **One-sided** | (27 Dec: the pull now asks again after an error, so missing legs should be rare; the rule stays.) A leg the older vendor lacks counts in full. A leg Fyers lacks (no reading that day or earlier in the week) is taken out of both sides, counted and listed by name |
| **Cap** | If such legs hold more than **2 %** of the older vendor's open interest on either side of the chain, the cell is NOT TESTED. Reason: on 15 and 16 December they held 0.7 and 0.6 %; at 2 % the comparison would miss more than six times its own side line |
| **The older vendor a minute ahead** | An open-interest reading that equals Fyers' figure one minute later, while Fyers shows the same figure at the mark and a minute before, is a **lead**. Leads are taken out of the three sums and counted. Over **2 %** of a cell's readings = the cell misses the minute test. On 12 March 8 of 1,068 were leads (0.7 %). The other way round (behind Fyers) counts as a difference |
| Why leads are not harmless by definition | If the older vendor is right, Fyers is late; if not, the older vendor shows a figure up to one minute early. The rebuilt rows of the older year therefore state that their open interest may be up to one minute ahead |
| Cells, control, verdict | As G1b: 100 readings over 8 of 12 marks; the next session must miss; FAIL, NOT PROVEN or PASS for front and next apart. **An index and rank with fewer than half its cells tested is NOT PROVEN** |
| Size | Four weeks of three expiries each, about 1,400 contracts a week in part B: about 5,700 calls, about 20 minutes at 300 a minute, outside market hours |
| Table | The proof table's window check must take these four weeks: SQL to the engine before the load. At most 869,076 rows (8,047 contract-days with data, 108 moments each) |

## 15. The engine's rulings of 28 Dec 2026, ~07:05 IST, and the two definitions that follow

| # | Ruling | Effect |
|---|---|---|
| 1 | **N1 and G4: PASS, 8 of 8, accepted.** N2 on V: PASS, 4 of 4, accepted. N2 on Q: PASS on ordinary days from 10:00, FAIL before 10:00 and on expiry days. No line changes | `DATA1_net_verdict_2026-12-27.md` |
| 2 | **Accepted as methods, NIFTY, on our own forward: net gamma (with `NET_SMALL`) and DEX.** Older year: all four groups, once the spot check is done. September to November 2026: ordinary days from 10:00 only | There, rows before 10:00 and on expiry days are built and carry the label **`FWD_NOT_PROVEN`** (accepted by the engine, ~07:20 IST, as the one name) |
| 3 | **DEX's sign line proved nothing in the two weeks of 2 to 13 November:** the control had every sign right too. The size of the gap carried the result | Said wherever DEX is cited |
| 4 | **G1c: PASS, front and next, accepted.** The older vendor's bars are accepted for NIFTY open interest and prices. G1b's NIFTY verdict stays FAIL on record | - |
| 5 | **The leads are a trace.** The older year uses the bar finished one minute before the mark, as elsewhere | **Limit, to be written into the rebuilt series:** on about 0.13 % of leg readings the older vendor's open interest may be up to one minute ahead of Fyers'; which vendor has the right minute is not shown |
| 6 | The G1c table window: accepted, applied by the operator 27 Dec. The gate's three settled points: accepted before the run | - |
| 7 | Lost contracts: closed. 22,459 asked, none lost, the SENSEX pull of 15 Dec included | - |
| 8 | **Order from here:** the spot-source definitions, then the diagnosis definitions, both to the engine before any run. Step 5 (NIFTY, June 2025 first, one month) may be proposed once the spot check has run. **Nothing is built before that word** | Below |

### 15.1 Gate SP1: the older year's spot source. Written 28 Dec 2026, before any comparison. ACCEPTED by the engine as written, 28 Dec, ~07:20 IST

**Result, 28 Dec: PASS, NIFTY and SENSEX** (`DATA1_SP1_verdict_2026-12-28.md`). No day named. SENSEX has no stored spot on 28 April 2025. To the engine.

`hist_spot_bars_1m` against Fyers' own 1-minute candles of the two indices, 1 April 2025 to 27 March 2026 (30 March begins the reserve). NIFTY and SENSEX, separate verdicts. Exact text: the head of `data1_spot.py`.

**What spot does in the rebuilt series:** it sets the 5 % band and the Crore scale, picks the forward's strikes (0.4 %) and centres the walls' window. It is not the forward. An error of x % moves gross, net and DEX by about x %.

| Line | Definition | Pass |
|---|---|---|
| Reading | At each mark, 09:20 to 15:10: the last stored bar whose minute is over, begun no more than 5 minutes before the mark. Fyers: the bar that begins exactly one minute before it | - |
| Day line | The day's median gap at most 0.010 % (2.5 points at 25,000). Scale: two copies of one index can close a minute a second or two apart; the index moves about 0.005 % in a second | 98 % of judged days |
| Mark line | The gap at most 0.040 %, about one minute's move | 99 % of marks |
| Clock | The day's sum of gaps smaller against Fyers' bar of the mark than against the one a minute earlier and a minute later | Every judged day |
| Coverage | The engine's line: a stored reading on 90 % of marks | 90 % of days |
| Control | Fyers' next session | Must miss the day line and the mark line |

A day with fewer than 30 marks on both sides is not judged; over 5 % of such days is INCONCLUSIVE. Muhurat is shown, not judged. **Every day over the day line or missing the clock is named, on a PASS too, and stays out of the rebuild until the engine has seen it.**

**The reference:** `data1_spot_pull.py`, about 10 calls through `data1_pull.py`, outside market hours. It keeps only the closes the check needs (three minutes a mark) in one small file. That file goes to the box through git, `docs/research/data/spot_fyers.csv.gz`, with its sha256: no table, no role. If Fyers does not serve index candles for this year the pull says NOT COMPLETE, and we come back with another reference.

### 15.2 Diagnosis of N2's miss on our own quotes. Allowed by the engine 28 Dec 2026; definitions written before the run. ACCEPTED as written, 28 Dec, ~07:20 IST

**Run 28 Dec** (`DATA1_net_verdict_2026-12-27.md`, section 5): not the options' spread, not the clock, not one side's quotes, not a carry. The two markets stood apart. N2's verdict on Q stays FAIL.

NIFTY, the nine days of source Q (23 to 29 September, 18 to 23 November 2026). It judges nothing and changes no line. Exact text, with what each answer would mean: the head of `data1_fwd_diag.py`.

1. **Bid and ask.** The forward at which the options can be sold and bought, strike by strike; the median of each is the band. Is the future inside, above or below?
2. **Clock.** The gap against the future's bar 3, 2, 1 (N2's) minutes before, at, and 1 minute after the mark; and how many seconds after the mark each run was stamped.
3. **Below and above** (the engine's addition). The forward from strikes below our forward and from strikes above it, each less the future.
4. **Hours to expiry** (the engine's addition). The gap by whole hours to the stop on expiry days; before and from 10:00 on the others.

**Tests for both:** `tests/test_data1_spot.py`, 23 of 23, and one run of each on a scratch PostgreSQL 16 through the box reader's wrapper. No real price was read.

## 16. The engine's rulings of 28 Dec 2026, ~08:15 IST

| # | Ruling | Effect |
|---|---|---|
| a | **SP1: PASS, NIFTY and SENSEX, accepted.** The older year's spot source is `hist_spot_bars_1m`, as checked | Owed before the rebuild starts: the count of days we hold and Fyers does not, by index |
| b | SENSEX, 28 April 2025: filled from Fyers' closes, with its own source stamp on the row (`fyers_index_candles`). The missing spot is a defect: TD-DATA1-NEW-18 | At SENSEX's turn |
| c | **The diagnosis of N2's miss is accepted as read. `FWD_NOT_PROVEN` stays; N2 on Q stays FAIL.** | **What the label means:** the future, our referee, stood apart from the options on those days; our forward has not been tested there another way. It does not say that the forward is wrong |
| c2 | Offered, not required: a later gate with another referee. Under our forward, call and put implied volatility should agree at strikes further from the money than those the forward was built from | Not taken up now; definitions first if it is |
| d | Write the proposal for step 5, NIFTY, June 2025, one month | `DATA1_step5_proposal_2026-12-28.md`, `DATA1_step5_table_PROPOSED.sql`. **Nothing is built before the engine's word on it** |

## 17. The engine's rulings of 28 Dec 2026, ~08:30 IST, on step 5

**The proposal and `DATA1_step5_table_PROPOSED.sql` are accepted as written.**

| # | Ruling | What this lane does |
|---|---|---|
| 3a | Our own ATM IV in the walls' window: accepted as a stated limit, with one added check | Gate W1, section 17.1. A pass answers limit 3; a miss means that rebuilt walls carry a label that their window is unchecked. It does not hold up the builder |
| 3b, 3c | Both windows on expiry days, and the four new labels: accepted | In the builder |
| 3d | **The load runs from the Local PC, the file through git. The box keeps only its read role** | The loader is written after the build is read |
| C | For each THIN blank, the times and expiries where it fired, not only the counts | In `data1_build_check.py` |
| Owed | The count of days we hold and Fyers does not | **CLOSED 28 Dec, by 08:15 IST: none.** Stored: NIFTY 246, SENSEX 245. Fyers: 246 and 246. SP1 found a stored counterpart for every Fyers day but SENSEX 28 April 2025 |

**Order:** the builder with its tests and sha256 to the engine; the operator applies the table; the build, twice, outside market hours; A1, A2, A4, B, C, D to the engine; the load and A3. Nobody uses the rows before the engine accepts the month.

**The builder** is `data1_build.py`, the checks are `data1_build_check.py`; tests `tests/test_data1_build.py`, 29 of 29. On a scratch PostgreSQL 16 a built month of artificial prices went into the accepted table definition row for row, and every check held. **Two things the proposal did not say:** (1) the two stability rules of ADR-034 need bid and ask, so the move-to-stop walls are made without them; (2) A4 is not one statement: the database picks each leg's last bar, one query a day, and six lines of Python carry the ten sessions and add up. One statement over eleven days would risk the reader's 30-second limit.

### 17.1 Gate W1: the walls on our own window. Written 28 Dec 2026, before any such comparison. Allowed by the engine 28 Dec, in the evening

**Result, 28 Dec: PASS, three groups of three** (`DATA1_W1_verdict_2026-12-28.md`). To the engine.

NIFTY, 2 to 13 November 2026, front and next. Exact text: the head of `data1_wallvol.py`.

| Point | Definition |
|---|---|
| Stored side | The stored chain's open interest, in the window of stored figures, as in G2c: the Board's own spot, ATM IV and dte for the front; the vendor's IV at the strike nearest spot for the next |
| Our side | The builder itself on the Fyers bars of those days: bars' open interest, our own ATM IV, stored spot |
| Line | G2c's, unchanged: both walls the same on 98 % of runs; on a stored near-tie either tied strike counts |
| Groups | Front ordinary days, front expiry days, next: three verdicts over all marks. From 10:00: shown |
| Blanks | A run where our side has no wall is a miss. A run without a stored window is not judged, and counted |
| Control | The next session's walls must fall under 98 % |
| Shown | How far our window's width is from the stored one; how many misses the stored window would cure |

## 18. Step 5 built, 28 Dec 2026: NIFTY June 2025. Loaded the same evening (section 20)

Built twice, identical (sha256 `3beeda84...`), 2,982 rows of 2,982; A1, A2, A4 and B hold; no THIN blank. **The net sign misses the coverage line** (77.06 % of runs, 7 of 21 days), because `NET_SMALL` blanks it by rule; every other series is usable. Report: `DATA1_step5_build_report_2026-12-28.md`. The engine reads it first; then gate W1, and the load with A3 (`data1_series_load.py`) on its separate word.

## 19. The engine's rulings of 28 Dec 2026, evening, on the step 5 report

| # | Ruling | What this lane does |
|---|---|---|
| 1 | **The build report is accepted.** The month is accepted only when it is loaded and A3 holds. Until then nobody uses the rows | - |
| 2 | **Net sign: loaded as built, blanks kept, recorded as NOT USABLE by itself on the coverage line.** No rule changes. **The blanks are not random** (39 % of expiry-day runs, 19 % of others): a study that uses the sign counts "no clear sign" as a state of its own and never drops those runs | Stated wherever the sign is cited |
| 3 | W1: go. Runs judged are stated against 497, 138 and 639; under 90 % judged is INCONCLUSIVE | Done, section 17.1 |
| 4a | The loader refuses if the table holds ANY row of that index and those days, whatever the build | Done, test first: the old loader put a second build beside the first (440 rows for 220). 11 refusals in the rehearsal |
| 4b | The result file goes through git, with `git add -f`, its sha256 and row count in the pull request | `data1_series_2025-06.csv.gz`, sha256 `3beeda84...`, 2,982 rows |
| 5 | **The load: on hold until the engine's separate word** | - |

**Order:** W1; its report; the loader change and the result file in one pull request; the engine's review; its word; the load with A3; `data1_w` off and read back.

### 19.1 On gate W1, the same evening: PASS ACCEPTED, all three groups. No new label, no change to the table

Limits, binding:
- **a. Next expiry:** passed with 10 misses where 12 are allowed. All come from a wider window that takes in a farther, larger strike.
- **b. Expiry days:** the walls agree on two days; the window width does not (median gap 60.57 %, largest 203.97 %). **The width on an expiry day is NOT proven.** A study that uses expiry-day walls states this, and none uses `wall_window_pts` of an expiry day as a reading.

The cause this lane gave for the expiry-day gap (seconds to the stop against the vendor's figure) is LIKELY, not shown. Open item DX-17; needed before anything rests on the width; it does not hold the load.

## 20. June 2025 LOADED, 28 Dec 2026; the second month proposed

**The load: A3 holds**, and the read-back equals the engine's scratch load on every figure (build report, section 7). `data1_w` is off. The month is accepted when the engine says so.

**Proposed next: NIFTY September 2025** (`DATA1_step5_proposal_2025-09_2026-12-28.md`), because its Fyers week is held and the weekly expiry had moved to Tuesday. The builder and the checks stay unchanged; `data1_month.py` hands them the month. Table change: `DATA1_step5_window_2025-09_PROPOSED.sql`. **Nothing is built before the engine's word.** Asked: what replaces check B in the four months without a Fyers week (April, July, October 2025, February 2026).

## 21. The engine's rulings of 28 Dec 2026, 21:35 IST, and September 2025

| # | Ruling | State |
|---|---|---|
| 1 | **June 2025, NIFTY: ACCEPTED**, for registered experiments only, with its limits | Build report, sections 6 and 7 |
| 2 | September 2025 next; `data1_month.py` hands the month to the unchanged code | Built |
| 3 | B: expected runs stated before the run; under 90 % judged is INCONCLUSIVE | 284 and 284, all judged |
| 4 | The table change for September: accepted as written. It and the load: each on a separate word | On hold |
| 5 | The four months without a Fyers week: one week each is pulled; check B is not waived | `DATA1_remaining_months_2026-12-29.md`, section 1 |
| 6 | One list with the order of the remaining months | The same file, section 2 |

**September 2025, built 28 Dec, twice, identical** (sha256 `d1470ebf...`), 3,124 rows of 3,124; A1, A2, A4 and B hold; no THIN blank; the net sign again under the coverage line. **Not loaded** (`DATA1_step5_build_report_2025-09_2026-12-28.md`).

## 22. The engine's rulings of 29 Dec 2026: September's load, the remaining months

September's build report is accepted; its table change and load have their word. The order of the remaining months, the four Fyers weeks and the new builder version: `DATA1_remaining_months_2026-12-29.md`, sections 4 and 5. DX-18 stays open: the engine needs it for OPEN-1G, which read the older year's sign from `hist_gamma_metrics`; the table by days to expiry is in section 6 there.

**September 2025: loaded 29 Dec, A3 holds, ACCEPTED** (its report, section 6). **Evening of 29 Dec: May, August, November 2025, January and March 2026 have their word to be built, in that order, in one run.** The table change for the six months is accepted and is applied with the first load. Loads wait for the reports. The tool for the missing weeks is written: `DATA1_remaining_months_2026-12-29.md`, section 7.

## 23. 29 and 30 Dec 2026: five months built, the missing weeks pulled

**May, August, November 2025, January and March 2026: built 29 Dec, all checks hold, NOT LOADED** (`DATA1_five_months_report_2026-12-30.md`). The net sign misses the coverage line in every month. Two things to know: carried open interest of the next expiry on 25 and 27 March 2026, and three late marks of 21 August 2025.

**The four Fyers weeks and December: pulled and cut 29 Dec, complete; accepted by the engine 30 Dec.** 7,181 contracts, none refused or lost. 806,119 rows (sha256 `6197fd5a...`) and 682 rows of December's lost contracts (`1e15b6e3...`): 16 Dec 27,400 call and put, 27,450 call; 30 Dec 17,000 call. All 195,165 rows loaded before are there again and equal. **The fifth lost contract is recorded as "no bars at Fyers, by exclusion"**: every contract of its expiry was asked for without an error, and none with bars is missing; a contract wrongly answered as "no data" would leave no trace. The engine's condition on December is met.

**Order set by the engine for the evening of 30 Dec, each step on its word:** the overlap change and the load of both files; the merge of pull request #198; the June and September comparisons; December's build, only if both read EQUAL.

## 24. 30 and 31 Dec 2026: seven months in the table, the last five built

- **Loaded and accepted, 30 Dec:** May, August, November 2025, January, March 2026; and the four Fyers weeks with December's lost contracts (`DATA1_five_months_report_2026-12-30.md`, section 7). The engine's limits on use are in the register, section 5.
- **The second builder version against June and September: both `EQUAL`,** 48 columns; accepted by the engine.
- **The last table change, `661b7fe9...`: applied 30 Dec.** The window is 1 April 2025 to 27 March 2026 without a gap.
- **December, July, October 2025, February 2026, April 2025: built 30 Dec, all checks hold, NOT LOADED** (`DATA1_last_five_months_report_2026-12-31.md`). The older year of NIFTY is built whole, 246 sessions. The loads wait for the engine's word.

## 25. 31 Dec 2026: step 5 is complete for NIFTY's older year

The last five months are accepted and loaded (`DATA1_last_five_months_report_2026-12-31.md`, section 8). The table holds twelve months, 34,824 rows, 246 sessions; what it holds, its labels and the limits on its use are in the register, sections 5 and 6.

**After it, 31 Dec:** DX-18 is run and closed, "the roads disagree" (`DATA1_DX18_verdict_2026-12-31.md`). Step 4, SENSEX, has its own page, `DATA1_SENSEX_step4_2026-12-31.md`: seven gates and S1f, S1v; S1, S1f and S1v passed. The proof rows stay until SENSEX's gates are closed.
