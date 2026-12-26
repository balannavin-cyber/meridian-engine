<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA_register.md -->

# Data lane (MR-DATA): register DX

Session DATA1, Thu 24 Dec 2026, written from 17:19 IST (clock). First cut from documents and code (`main` `353e0ce`). **Second cut the same evening, after the operator ran S01 to S16 and L1 to L5** (read-only; no reserved index-day). **Third cut, the engine's rulings of the same day.** **Nothing is built.** Updated in place. Plan: `DATA_plan_v0.1_2026-12-24.md`. "Check Snn" is a statement in `DATA1_checks_2026-12-24.md` (git).

**States:** HELD (we have it) · TO BUILD · RULING (waits for a word) · CLOSED.

## 1. Items (state on 24 Dec 2026)

| ID | Item | What is held, where, from when to when | Not known | State |
|---|---|---|---|---|
| DX-01 | Chain price, OI, volume per strike | **(a)** `hist_option_bars_1m`, 1 min, 1 Apr 2025 to 30 Mar 2026, both indices, many expiries a day. Clock is IST labelled UTC, second 59. 247 NIFTY and 246 SENSEX days, OI on every leg counted at 11:00. The only days without a front chain at 11:00 are SENSEX 5 Jun 2025, and 21 Oct 2025 on both (Muhurat; bars begin 13:45). **(b)** `fyers_chain_bars_1m`, 1 min, true UTC, **30 Mar to 28 Aug 2026**: front, next and month-end expiry; NIFTY 17,293,259 rows, SENSEX 16,133,783; no OI null; plus SENSEX 16 to 19 Nov (666,130). Total 34,093,172. Bars from 15:30 were dropped (150,866). **(c)** `option_chain_snapshots`, 5 min, first row 24 Aug 15:30, **first usable day 26 Aug**; **front expiry only until 22 Sep, two expiries from 23 Sep 2026** (S08; Topology S81). **(d)** `historical_option_chain_snapshots`, 16 Mar to 3 Jun 2026, with missing days and three days from another source | S15 and S16 equal the load record to the row. S07: (d) does hold OI. **Open: how deep the next expiry is in (a)**, above all SENSEX: S17 | HELD, in four shapes |
| DX-02 | One readable chain, 5 min, source on every row | Nothing. **Front expiry: no gap** (30 Mar is in (a) and (b), 26 to 28 Aug in (b) and (c)). **Next expiry: a hole from 31 Aug to 22 Sep 2026** (DX-16) | Whether the two vendors agree minute by minute: gate G1 | TO BUILD, first |
| DX-03 | Bid and ask | `option_chain_snapshots` from 26 Aug 2026 | None | HELD. Not recoverable earlier |
| DX-04 | OI change, walls, corridor, max pain | Stored each cycle in `gex_cycle_history` from 5 Oct 2026 | S10: walls and max pain on all but 1 to 2 rows a month, 18 days in October, 17 in November (to the 26th) | TO BUILD |
| DX-05 | DEX book and flow | Not stored; the Board's views show the latest session only | None | TO BUILD |
| DX-06 | Gamma per strike, net, gross, sign, pin, lead, concentration | `gex_strike_v2`, `gex_run_v2`: 25 May to 26 Nov 2026 (19,224 runs), live from 1 Dec, **on the vendor's gamma**. `hist_gamma_metrics`: Apr 2025 to Mar 2026, net and flip, not divided by 1e7. `hist_option_greeks_1m`: per strike for the older year, with the faults in section 2 | None that a count settles | TO BUILD on our own solve |
| DX-07 | Flip | `hist_gamma_metrics` (old method); `gex_cycle_history` from 5 Oct (two kinds; the repriced one is empty on 36 % of October and 39 % of November rows, S10). The V2 method has no flip by rule (ADR-033) | None | RULED (R3). TO BUILD, last |
| DX-08 | ATM IV, skew, front against next, expected move | From quotes, 26 Aug 2026 on. `hist_option_greeks_1m` cannot supply it (section 2) | None | TO BUILD, same solve as DX-06 |
| DX-09 | Futures price, basis, OI | `fyers_futures_bars_1m`, 1 min, 31 Jan 2025 to 8 Dec 2026 10:17, near, next and far. `futures_oi_1m` live from 30 Nov | None on the count | **CLOSED on S09, 24 Dec.** 30 Oct to 26 Nov: 19 sessions on DEC and SENSEX NOV, 17 on NIFTY NOV, no empty OI. That is the expected 18 and 16 plus Muhurat. The basis half of G7 is still to run |
| DX-10 | Breadth, daily (share above 10, 20, 40-day average) | `equity_eod`: full from **1 Aug 2025** (about 1,310 names a day; 17 to 31 Jul only about 260). A 40-day average from it starts about 1 Oct 2025. `breadth_indicators_daily`: complete only in Oct and Nov 2026 (S13: 3 days in June, about 755 names a day in September) | None | TO BUILD. **Source proven by the probe of 26 Dec**: adjusted prices, full 2025, renamed companies under the new symbol. Fyers daily candles from Jan 2025 needed for Apr to Sep 2025 |
| DX-11 | Breadth inside the day (advances, declines) | `market_breadth_intraday` from 22 Feb 2026; stale 27 Mar to 23 Apr. The averages are not in it since 19 Apr, so the June to July freeze does not touch it. S11: 14 to 16 days a month in Apr to June, 17 to 22 after; some rows on as few as 207 names (Aug) | None | TO BUILD. **Source proven by the probe of 26 Dec**: 5-minute bars on all 187 sessions from 1 Apr to 31 Dec 2025 |
| DX-12 | Tape | Labels from about 23 Nov 2026; raw recordings from 2 Nov | None | HELD. Not recoverable |
| DX-13 | Overlap pull from Fyers (the proof material for DX-02 to DX-08) | Nothing | None. L6 (24 Dec 18:17 IST): the service answered for all 49 expiries, 22,670 contracts | **PULLED 26 Dec 2026**: 49 of 49 expiries, 22,670 contracts, 16,590,064 bars, no failed call, no empty OI, 146 MB on the Local PC. Two groups for gate G1 to test: 19 contracts, all in windows with a 15:40 stop, fall in no class of the puller's log (likely they traded only after 15:30); 6 contracts answered "error -99", which the puller counts as no data (1 SENSEX 15 Oct 2026, 5 NIFTY Dec 2025). **Cut 26 Dec**: 4,348,953 rows, every bar accounted for. **Loaded 26 Dec. G1a: NIFTY front and next PASS, SENSEX front PASS, SENSEX next FAIL** on the side line, 8 of 14 days (`DATA1_G1a_verdict_2026-12-26.md`). **Accepted by the engine 26 Dec**, all but SENSEX next. Next: second cut with the trade time, then G1b and G2 |
| DX-14 | Expiry days in the older year | Option bars are held. No per-strike gamma on **53 NIFTY and 52 SENSEX** expiry days to 30 Mar 2026 (S05, S06; corrected from 52 and 51) | None | **APPROVED by the operator, 24 Dec 18:07 IST** ("Yes go ahead"), on the terms in R2. TO BUILD |
| DX-15 | Days left out of every gate | SENSEX 25, 28, 29 Sep and 16 to 19 Nov (open interest); 2 Oct (holiday rows); 21 Oct (no capture); 16 Apr and SENSEX 3 Jun (another source) | None: S14 holds the same ranges | HELD |
| DX-16 | Next expiry, 31 Aug to 22 Sep 2026 | Nothing. The Fyers table ends 28 Aug; our own capture took one expiry until 22 Sep | None | PULLED and loaded 26 Dec (part C, 10 expiries). NIFTY passed G1a; SENSEX did not. **Engine, 26 Dec:** NIFTY OI may be used; SENSEX OI is out; prices on both wait for question D |

## 2. Findings of the reading pass

| ID | Finding | Effect |
|---|---|---|
| TD-DATA1-NEW-1 | **The brief's futures row and Inventory section 12 are out of date.** `futoi_e5_load_record_2026-12-08.md`: 108,311 rows added, so 903,855 by arithmetic, and the dropped 15:30 to 15:39 bars were loaded too | DX-09 needs a count, not a pull. Inventory to be corrected at the engine's close |
| TD-DATA1-NEW-2 | **`hist_option_greeks_1m` cannot carry DEX, gamma or volatility.** `backfill_hist_greeks.py`: front expiry only; expiry days skipped; time to expiry in whole days, the same all day; spot with a flat 6.5 % rate, no forward | The brief's DEX row cannot be built from it. One new solve replaces it for DX-05, 06 and 08 |
| TD-DATA1-NEW-3 | **`gamma_metrics`: both records were right when written.** A database job deleted rows 90 days after they were written, until it was switched off on 9 Sep 2026. The Apr 2025 to May 2026 rows were deleted | **Confirmed by S04:** first rows 10 Jun (SENSEX) and 12 Jun 2026 (NIFTY). No loss: `hist_gamma_metrics` holds the older year |
| TD-DATA1-NEW-4 | `.gitignore` line 41 (`data/`) also hides `docs/research/data/`, this lane's git folder | A patch applied with `git am` is not affected; a plain `git add` would silently skip new files. One line, `!docs/research/data/`, is proposed to the engine |
| TD-DATA1-NEW-5 | **The first cut's "no gap in the chain" was wrong for the next expiry** (DX-16). S08 showed it | About 4,500 more Fyers calls. Front-expiry series are not touched |
| TD-DATA1-NEW-6 | **SENSEX's next expiry is thin in the older year.** On the thinnest day of each month (June and October aside, for the two empty days) it had 1 to 21 legs at 11:00, against 53 to 81 for NIFTY; the front had 104 or more | Front-less-next volatility for SENSEX may be missing on many days before April 2026. S17 measures it; plan section 2 has the rule. **Corrected 26 Dec:** it said here that Fyers bars exist only where a trade took place. That is wrong (TD-DATA1-NEW-8) |
| TD-DATA1-NEW-7 | **SENSEX's next expiry fails gate G1a**: total open interest a side is off by up to 1.56 % (line 0.3 %) on 8 of 14 judged October days | **Engine, 26 Dec: no open-interest series from bars for it, in any period.** Part of the cause: legs with no bar yet that day hold 1.0 % of the OI and make 24 % of the gap. A later attempt is a new gate, registered first |
| TD-DATA1-NEW-8 | **Fyers fills quiet minutes with a copy of the last bar.** 42.6 % of the pulled bars have no volume (NIFTY 37.8 to 39.8 %, SENSEX 44.9 to 49.9 %); close and OI unchanged on 99.3 % of them or more, every expiry | The bar time is not an age. Second cut and column `trade_ts` proposed; `THIN` and G1b's minute test use bars with volume only. `DATA1_D_copied_bars_2026-12-26.md` |
| TD-DATA1-NEW-9 | **On the first session of a new SENSEX front, the "previous session" OI was read while the contract was the next expiry**, so the engine's ruling covers it | Default: that change left blank on those sessions; the change since 09:20 kept. The engine may let G2b test it (SENSEX next passed on all four October expiry days) |

## 3. Rulings (all given 24 Dec 2026; the engine's wording is in plan section 8)

| # | Question | Outcome |
|---|---|---|
| R1 | READ-2's frozen design keeps **25 May to 21 Aug 2026 as hold-out**, "its inputs are built last", and 30 Mar to 24 May in reserve | **YES.** Hold-out last on a separate word; the reserve also on a separate word |
| R2 | **GIVEN, 24 Dec 18:07 IST.** Expiry-day history (his rulings R1-24 and R1-28 of 3 Dec asked for explicit approval) | As approved: this lane's own tables; solved to the contract's stop, the last 30 minutes marked `LATE_EXPIRY`, no figure from them used |
| R3 | Which flip | **YES**, built last, after FX-23b, marked "not externally checked" |
| R4 | The box's read-only role cannot read `fyers_chain_bars_1m` | **YES.** Files ready, tested on a scratch database. **Not applied**: to be run on the day the extraction starts, since no build may start on the box yet |
| R5 | Plan and gates | **ACCEPTED** with four changes, plan v0.3 |
| R6 | How the pulled bars reach the box | **ACCEPTED 26 Dec** with one change, made: the proof table takes only the five pulled windows (`DATA1_R6_tables_PROPOSED.sql`). Applied and loaded by the operator 26 Dec; the database grew by 0.82 GB |
| Disk | Room on the box | **FOUND (engine, 26 Dec).** The build starts after the engine has seen G1a's verdict; stop at 80 % disk |
| G1a | The engine's rulings on the verdict, 26 Dec 2026 | NIFTY front and next and SENSEX front **accepted**; SENSEX next **failed**, no line changed. G2 (NIFTY October) and the formula half of G3 may run. The solved halves of G3, G4 and G5 wait for question D. Table changes come to the engine as SQL first |

## 4. Handed to the engine on 24 Dec, for its own registers

Carried here from the DATA1 report: the lane's row in `STREAMS.md` and the PK Protocol table; `!docs/research/data/` in `.gitignore`; Data Inventory section 12 (futures rows and span, the chain table's span, the dropped post-close bars, still missing for the chain).
