<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA_register.md -->

# Data lane (MR-DATA): register DX

Session DATA1, Thu 24 Dec 2026, written from 17:19 IST (clock). Documents and code only (`main` `353e0ce`). **No database was read and nothing was built.** Updated in place. Plan: `DATA_plan_v0.1_2026-12-24.md`. "Check Snn" is a statement in `DATA1_checks_2026-12-24.md` (git).

**States:** HELD (we have it) · TO BUILD · RULING (waits for a word) · CLOSED.

## 1. Items (state on 24 Dec 2026)

| ID | Item | What is held, where, from when to when | Not known | State |
|---|---|---|---|---|
| DX-01 | Chain price, OI, volume per strike | **(a)** `hist_option_bars_1m`, 1 min, 1 Apr 2025 to 30 Mar 2026, both indices, many expiries a day. Clock is IST labelled UTC, second 59. SENSEX 5 Jun 2025 has no bars. **(b)** `fyers_chain_bars_1m`, 1 min, true UTC, **30 Mar to 28 Aug 2026**: front, next and month-end expiry; NIFTY 17,293,259 rows, SENSEX 16,133,783; no OI null; plus SENSEX 16 to 19 Nov (666,130). Total 34,093,172. Bars from 15:30 were dropped (150,866). **(c)** `option_chain_snapshots`, 5 min, two expiries. First row 24 Aug 15:30, but **the first usable day is 26 Aug**. **(d)** `historical_option_chain_snapshots`, 16 Mar to 3 Jun 2026, with missing days and three days from another source | Legs and OI by month in (a): S06. The table in (b) against the load record: S15, S16. OI in (d): one record says it has none, two show it does: S07 | HELD, in four shapes |
| DX-02 | One readable chain, 5 min, source on every row | Nothing. (a), (b) and (c) meet with no gap: 30 Mar is in (a) and (b), 26 to 28 Aug in (b) and (c) | Whether the two vendors agree minute by minute: gate G1 | TO BUILD, first |
| DX-03 | Bid and ask | `option_chain_snapshots` from 26 Aug 2026 | None | HELD. Not recoverable earlier |
| DX-04 | OI change, walls, corridor, max pain | Stored each cycle in `gex_cycle_history` from 5 Oct 2026 | Filled rows by month: S10 | TO BUILD |
| DX-05 | DEX book and flow | Not stored; the Board's views show the latest session only | None | TO BUILD |
| DX-06 | Gamma per strike, net, gross, sign, pin, lead, concentration | `gex_strike_v2`, `gex_run_v2`: 25 May to 26 Nov 2026 (19,224 runs), live from 1 Dec, **on the vendor's gamma**. `hist_gamma_metrics`: Apr 2025 to Mar 2026, net and flip, not divided by 1e7. `hist_option_greeks_1m`: per strike for the older year, with the faults in section 2 | None that a count settles | TO BUILD on our own solve |
| DX-07 | Flip | `hist_gamma_metrics` (old method); `gex_cycle_history` from 5 Oct (two kinds). The V2 method has no flip by rule (ADR-033) | Which flip the engine wants | RULING |
| DX-08 | ATM IV, skew, front against next, expected move | From quotes, 26 Aug 2026 on. `hist_option_greeks_1m` cannot supply it (section 2) | None | TO BUILD, same solve as DX-06 |
| DX-09 | Futures price, basis, OI | `fyers_futures_bars_1m`, 1 min, 31 Jan 2025 to 8 Dec 2026 10:17, near, next and far. `futures_oi_1m` live from 30 Nov | S09 confirms the count | **The hole of 30 Oct to 29 Nov was filled on 8 Dec** by the futures lane. CLOSED on S09 |
| DX-10 | Breadth, daily (share above 10, 20, 40-day average) | `equity_eod`: daily closes since about Jul 2025. `breadth_indicators_daily`: averages frozen 4 Jun to about 10 Jul 2026 | First day and coverage: S12, S13 | TO BUILD. Can be done |
| DX-11 | Breadth inside the day (advances, declines) | `market_breadth_intraday` from 22 Feb 2026; stale 27 Mar to 23 Apr. The averages are not in it since 19 Apr, so the June to July freeze does not touch it | Rows and days: S11 | TO BUILD. Fyers documents enough history |
| DX-12 | Tape | Labels from about 23 Nov 2026; raw recordings from 2 Nov | None | HELD. Not recoverable |
| DX-13 | Overlap pull from Fyers (the proof material for DX-02 to DX-08) | Nothing | Prime still active; loader code: Local checks | TO BUILD, before any gate |
| DX-14 | Expiry days in the older year | Option bars are held. No per-strike gamma on 52 NIFTY and 51 SENSEX expiry days | None | RULING (section 3) |
| DX-15 | Days left out of every gate | SENSEX 25, 28, 29 Sep and 16 to 19 Nov (open interest); 2 Oct (holiday rows); 21 Oct (no capture); 16 Apr and SENSEX 3 Jun (another source) | Full list: S14 | HELD |

## 2. Findings of the reading pass

| ID | Finding | Effect |
|---|---|---|
| TD-DATA1-NEW-1 | **The brief's futures row and Inventory section 12 are out of date.** `futoi_e5_load_record_2026-12-08.md`: 108,311 rows added, so 903,855 by arithmetic, and the dropped 15:30 to 15:39 bars were loaded too | DX-09 needs a count, not a pull. Inventory to be corrected at the engine's close |
| TD-DATA1-NEW-2 | **`hist_option_greeks_1m` cannot carry DEX, gamma or volatility.** `backfill_hist_greeks.py`: front expiry only; expiry days skipped; time to expiry in whole days, the same all day; spot with a flat 6.5 % rate, no forward | The brief's DEX row cannot be built from it. One new solve replaces it for DX-05, 06 and 08 |
| TD-DATA1-NEW-3 | **`gamma_metrics`: both records were right when written.** A database job deleted rows 90 days after they were written, until it was switched off on 9 Sep 2026. The Apr 2025 to May 2026 rows were deleted | The first row should be about 10 Jun 2026: S04. No loss: `hist_gamma_metrics` holds the older year |
| TD-DATA1-NEW-4 | `.gitignore` line 41 (`data/`) also hides `docs/research/data/`, this lane's git folder | A patch applied with `git am` is not affected; a plain `git add` would silently skip new files. One line, `!docs/research/data/`, is proposed to the engine |

## 3. Rulings wanted (each with the lane's recommendation)

| # | Question | Recommendation |
|---|---|---|
| R1 | READ-2's frozen design keeps **25 May to 21 Aug 2026 as hold-out**, "its inputs are built last", and 30 Mar to 24 May in reserve | Prove on October 2026, build the older year first, and build the hold-out stretch last, on the engine's word |
| R2 | Expiry-day history: the operator's rulings of 3 Dec (R1-24, R1-28) ask for his explicit approval before a history backfill | Approve it for this lane's own tables: solved to the contract's stop, the last 30 minutes marked `LATE_EXPIRY`, no figure from them used |
| R3 | Which flip | The repriced flip, recomputed on our own volatility, as its own column. If not, leave the flip out |
| R4 | The box's read-only role cannot read `fyers_chain_bars_1m` | A temporary read grant, removed after the extraction, as on 2 Dec |
