# E5 load record: Fyers 1-minute futures bars into `fyers_futures_bars_1m` (8 Dec 2026)

**Lane:** FOI · **Plan:** `claude/futoi/futoi_e5_fyers_backfill_plan_2026-12-08.md` · **Write route (engine ruling, 8 Dec):** the existing role `fyers_loader` (read and insert only, on the two Fyers tables), session pooler, password typed at the loader's hidden prompt. Operator rulings on the engine's items 2–4 were recommended by this lane: source `fyers_history` for live-API rows, no `merdian_ro` access, no data contract for now.

## Pull (laptop, 8 Dec ~10:15 IST)

**First attempt rejected.** `fyers_pull_futures_e5.py` v1 used `cont_flag 1`, which made Fyers return a **continuous** series: all three NIFTY contracts started 1 Jun with identical bar counts, though the FEB contract did not exist then. The expired-contract expiry list also failed (`-50`, a future `range_to`). That folder was deleted unloaded.

The fixed pull (`cont_flag 0`; the expiry list ending yesterday) gave plausible listing dates: DEC 30 Sep / 25 Sep, JAN 28 Oct / 2 Nov, FEB 25 Nov / 27 Nov (NIFTY / SENSEX).

The probe used to validate Fyers (30 Nov–4 Dec) also had `cont_flag 1`. Those five days contain no roll, and the 4 Dec close matched all six contracts exactly, so that comparison stands; the probe is fixed for future use.

## Load (laptop, `fyers_load_futures_v2.py`, 8 Dec 18:17–18:20 IST)

| Run | Kept | Inserted |
|---|---|---|
| New pull, NIFTY (NOV `fyers_expired` 23,178; DEC/JAN/FEB `fyers_history` 31,549) | 54,727 | 54,727 |
| New pull, SENSEX (NOV 22,250; DEC/JAN/FEB 28,993) | 51,243 | 51,243 |
| Old folder, NIFTY (the 15:30–15:39 bars the November loader dropped) | 438,226 | 1,171 |
| Old folder, SENSEX (same; 18,066 weekly-style rows skipped as before) | 359,659 | 1,170 |
| Old folder re-run by accident: idempotence confirmed | — | 0 and 0 |

The loader keeps bars starting before 15:45 IST, so none at or after 15:45 were found. It reported 15 NIFTY and 10 SENSEX bars at 15:40–15:44, all on 7 Dec.

## Read-back (SQL editor), contracts expiring from Aug 2026

| Underlying | Expiry | Source | Bars | First (IST) | Last (IST) | Bars ≥ 15:30 |
|---|---|---|---|---|---|---|
| NIFTY | 2026-08-25 | fyers_expired | 23,795 | 05-27 09:15 | 08-25 15:39 | 170 |
| NIFTY | 2026-09-29 | fyers_expired | 24,410 | 07-01 09:15 | 09-29 15:39 | 410 |
| NIFTY | 2026-10-27 | fyers_expired | 23,839 | 07-29 09:15 | 10-27 15:39 | 590 |
| NIFTY | 2026-11-23 | fyers_expired | 23,178 | 08-26 09:15 | 11-23 15:39 | 610 |
| NIFTY | 2026-12-29 | fyers_history | 17,473 | 09-30 09:15 | 12-08 10:17 | 465 |
| NIFTY | 2027-01-25 | fyers_history | 10,543 | 10-28 09:15 | 12-08 10:17 | 285 |
| NIFTY | 2027-02-23 | fyers_history | 3,533 | 11-25 09:15 | 12-08 10:17 | 95 |
| SENSEX | 2026-08-27 | fyers_expired | 23,239 | 06-01 12:49 | 08-27 15:39 | 190 |
| SENSEX | 2026-09-24 | fyers_expired | 22,147 | 06-29 12:52 | 09-24 15:39 | 370 |
| SENSEX | 2026-10-29 | fyers_expired | 23,239 | 07-31 09:29 | 10-29 15:39 | 610 |
| SENSEX | 2026-11-26 | fyers_expired | 22,250 | 08-31 11:26 | 11-26 15:39 | 600 |
| SENSEX | 2026-12-31 | fyers_history | 17,916 | 09-25 10:02 | 12-08 10:17 | 495 |
| SENSEX | 2027-01-28 | fyers_history | 9,149 | 11-02 11:12 | 12-08 10:17 | 255 |
| SENSEX | 2027-02-25 | fyers_history | 1,928 | 11-27 10:18 | 12-04 15:39 | 60 |

Every count equals the pull. Bars at or after 15:30 run 10 per session from about **29 Jul (NIFTY) / 31 Jul (SENSEX)**, a few sessions before the 3 Aug date reported in the press. The data is taken as the record of when trading actually ran.

## Effect on the gap register (`claude/futoi/futoi_gap_register_2026-12-08.md`)

| Gap | Now |
|---|---|
| 30 Oct – 27 Nov, all minutes, all contracts | covered by Fyers bars (NOV, DEC, JAN; FEB from 25/27 Nov) |
| 30 Nov morning outages; 15:31–15:39 on 30 Nov – 4 Dec | covered by Fyers bars |
| 30 Nov, FEB contracts | covered by Fyers bars from 25/27 Nov |
| 7 Dec 15:30 (Dhan empty) and 15:41–15:44 | covered by Fyers bars |
| Post-close reads (15:40 before 7 Dec, 15:55 from 8 Dec) on days the writer missed | **no Fyers equivalent**; they stay as named gaps |
| Next and far contracts in Sep–Oct (the table had 2 and 1 contracts) | now present (NOV from 26/31 Aug, DEC from 25/30 Sep) |

## Limits

- **Measure.** Fyers values are bar values (the bar's last OI and its close price), labelled by `source`. They sit within the measured distance of our :30 snapshots (plan §1). SENSEX FEB runs about one contract behind.
- **Untraded minutes.** No bar means no trade in that minute; thin SENSEX contracts often start late in the day. Consumers carry OI forward, labelled, and never read a missing bar as zero.
- **Today is partial.** Today's live contracts end at 10:17. A later pull extends them, and `ON CONFLICT DO NOTHING` makes a re-run safe; today's minutes are in `futures_oi_1m` anyway.
- **Standing use.** Re-running is idempotent, but the pull and load are manual and laptop-only (the Fyers login is a daily browser step). Folding them into the standing backfill tool is the engine's backfill-tool item.
