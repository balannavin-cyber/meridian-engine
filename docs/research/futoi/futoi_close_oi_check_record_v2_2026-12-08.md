<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_close_oi_check_record_v2_2026-12-08.md -->
# FUTOI close check: live 15:40 OI vs exchange official OI, 30 Nov–4 Dec 2026 (v2, updated 9–10 Dec)

**Date:** 2026-12-04, v2 2026-12-08, updated in place 2026-12-09 and 2026-12-10 (MR-FOI5) · **Lane:** FOI · **Status:** record of a measurement. No pre-registration, no verdict on the writer. Nothing in it is evidence under any pre-registration.

**10 Dec update (engine ruling R5-D, `claude/futoi/rulings_mr_foi5.md`):** the gate line in "Consequences" now records the engine's ruling that the Fyers match meets gate (b), and that it rests on one day.

**9 Dec update (MR-FOI5, close inputs item 5):** (1) 4 Dec added to every table, read from `futures_oi_eod` (E4) against `futures_oi_1m`; (2) the 7 Dec 09:15 opening added; (3) the Fyers confirmation added (new section); (4) "What this establishes" revised: on 4 Dec the NIFTY next contract (JAN) was −78 contracts, outside the 1–31 range v2 stated. Updated in place (PK P3.2); the file name keeps "v2".

**v2 corrections (8 Dec):** (1) F&O traded until **15:40** from 3 Aug 2026 (and until 15:45 from 7 Dec), so on 30 Nov–3 Dec the 15:31–15:40 OI movement was **live trading**, not post-close movement; the 15:40:30 read was the first read after the 15:40 close. The v1 wording "post-close movement" was wrong. (2) Added the 09:15 opening comparison and the intraday drift (sections below), measured 4 Dec. Supersedes `futoi_close_oi_check_record_2026-12-04.md`.

## Why this check

The designer brief (v1) required five sessions of live vs Fyers before display. That could not be met: stored Fyers futures data ended 27 Oct (NIFTY) / 29 Oct (SENSEX) at the time, and live capture starts 30 Nov. The official exchange end-of-day files give an independent check of the close for every live day.

## Sources

- **Official, 30 Nov–3 Dec:** NSE `BhavCopy_NSE_FO_0_0_0_<YYYYMMDD>_F_0000.csv` for 30 Nov, 1 Dec and 2 Dec (`OpnIntrst`, units). For NSE 3 Dec, the older-format `fo031226.csv` (`OI_NO_CON`, contracts × 65). BSE `BhavCopy_BSE_FO_0_0_0_<YYYYMMDD>_F_0000.CSV` for 30 Nov–3 Dec. Only the `FinInstrmTp = IDF` rows for NIFTY and SENSEX were extracted. Files were uploaded by the operator to the chat; they are not stored in the repo or in PK.
- **Official, 4 Dec (added 9 Dec):** `public.futures_oi_eod` (E4 loader, NSE/BSE UDiFF), `oi_units / lot_size`. **Cross-check:** the same query read 3 Dec from `futures_oi_eod`, and all six 3 Dec differences equal the file-based figures below (+2,467 / +1 / −1 / 0 / 0 / 0 contracts), as does the 4 Dec 09:15 opening (+20). The two official sources agree on 6 of 6 contracts.
- **Ours:** `public.futures_oi_1m`, the 09:15, 15:30 and 15:40 rows, read by the operator in the Supabase SQL editor (queries in chat, 2026-12-04 13:35 and 2026-12-09 ~12:00 IST).

## Result (diff = ours at 15:40 − official, in contracts)

| Contract | 30 Nov | 1 Dec | 2 Dec | 3 Dec | 4 Dec |
|---|---|---|---|---|---|
| NIFTY DEC (near) | **+3,803 (+2.0 %)** | **+9,018 (+4.8 %)** | **+5,106 (+2.8 %)** | **+2,467 (+1.3 %)** | **+17,491 (+9.47 %)** |
| NIFTY JAN | −12 | −14 | +2 | +1 | **−78 (−0.46 %)** |
| NIFTY FEB | not captured¹ | +31 | −1 | −1 | −3 |
| SENSEX DEC | +1 | −4 | −1 | 0 | +4 (+0.25 %) |
| SENSEX JAN | 0 | 0 | 0 | 0 | 0 |
| SENSEX FEB | not captured¹ | 0 | 0 | 0 | 0 |

¹ On 30 Nov the scrip master held 2 of 3 contracts per symbol; the February contracts first appeared on 1 Dec.

4 Dec values (contracts): NIFTY DEC official 184,774, ours 202,265; NIFTY JAN official 17,108, ours 17,030; NIFTY FEB 3,260 / 3,257; SENSEX DEC 1,631 / 1,635; SENSEX JAN 144 / 144; SENSEX FEB 17 / 17.

**Other observations:**
- **OI and units:** every live OI is a whole multiple of its lot. The traded quantity ÷ number of trades in NSE's 3 Dec file is 65.0, which confirms NIFTY's lot of 65.
- **Price:** on 2 Dec our 15:40 NIFTY DEC LTP (25,747.7) equals NSE's `LastPric` exactly.
- **15:30 → 15:40 movement (corrected in v2):** F&O was still trading until 15:40 on these days, so this is live trading, not post-close. On 3 Dec NIFTY DEC rose +521 contracts from 15:30 to 15:40. The 15:40:30 read, 30 s after the 15:40 close, is the one compared here. For SENSEX it is closer to the official figure than the 15:30 read (3 Dec SENSEX DEC: 15:30 36,640; 15:40 36,320 = official, in index units).
- **3 Dec, NIFTY DEC intraday:** OI changed on nearly every minute from 15:00 to 15:30. The feed was not stale.

## Day-to-day change, NIFTY DEC (contracts)

| | Ours (15:40 → 15:40) | Official (close → close) |
|---|---|---|
| 30 Nov → 1 Dec | **+2,623** | **−2,592** |
| 1 Dec → 2 Dec | −5,030 | −1,118 |
| 2 Dec → 3 Dec | **−1,716** | **+923** |
| 3 Dec → 4 Dec | **+13,654** (188,611 → 202,265) | **−1,370** (186,144 → 184,774) |

The sign is opposite on 3 of the 4 days.

## The next morning: live OI opens at the official figure

NIFTY DEC, live OI at 09:15 against (a) the previous session's official end-of-day OI and (b) our previous 15:40 row, in contracts:

| Day | vs previous official | vs our previous 15:40 |
|---|---|---|
| 1 Dec | +165 | −3,638 |
| 2 Dec | +50 | −8,968 |
| 3 Dec | −22 | −5,128 |
| 4 Dec | +20 | −2,447 |
| **7 Dec** (after 4 Dec) | **−23** (184,751 vs 184,774) | **−17,514** (184,751 vs 202,265) |

7 Dec 09:15, the other five contracts against the 4 Dec official figure: NIFTY JAN +3, NIFTY FEB −1, SENSEX DEC +2, SENSEX JAN 0, SENSEX FEB 0.

The live feed starts each day from the official figure (6 of 6 contracts on 7 Dec, within ±23). The 17,491-contract excess of 4 Dec, the largest so far, was gone at the 7 Dec open. The source could not know that figure unless the exchange disseminated it, so the live OI is the exchange's own intraday figure, relayed faithfully; the Fyers comparison below confirms it independently. **The writer is not at fault.**

## Intraday drift, NIFTY DEC (contracts)

| Day | Live 09:15 → 15:40 | Official day change | Overstatement (drift − official change) |
|---|---|---|---|
| 1 Dec | +6,261 | −2,592 | +8,853 |
| 2 Dec | +3,938 | −1,118 | +5,056 |
| 3 Dec | +3,412 | +923 | +2,489 |
| 4 Dec | **+16,101** (186,164 → 202,265) | **−1,370** | **+17,471** |

The live OI rose every day, even on the three days when the official OI fell. On 1–3 Dec the overstatement as a share of that day's NIFTY DEC traded contracts was 0.16 / 0.09 / 0.05: not stable, so **no correction formula exists**. The 4 Dec share is not measured (its traded contracts were not read). Cause not established.

**Consequence (carried into designer brief v3, §4a; built into H2 as `held_nifty_near_drift`):** the NIFTY near-month intraday OI direction stays out of the Read and the classes until the drift is understood; SENSEX and the NIFTY next and far contracts are not held back.

## Fyers confirmation: a second live vendor carries the same figure (added 9 Dec)

Source: `futoi_e5_fyers_backfill_plan_2026-12-08.md` §1 (measured 8 Dec, laptop), and `futoi_e5_load_record_2026-12-08.md` (the probe's `cont_flag 1` does not affect this comparison: 30 Nov–4 Dec has no roll).

- **4 Dec close:** Fyers' 15:39 bar OI equals our live 15:40 read **exactly on 6 of 6 contracts**, including the NIFTY DEC 202,265 and the NIFTY JAN 17,030 above.
- **Every minute, 30 Nov–4 Dec (10,112 live rows):** our HH:MM:30 read against the Fyers bar starting HH:MM. Median difference 0 contracts on 5 of 6 contracts and 1 on SENSEX FEB. For NIFTY DEC, the 95th percentile of the size of the difference is 71 contracts (0.04 % of about 190,000). The differences come from when within the minute each source reads OI, not from different numbers.
- **What it settles:** two vendors independent of each other (Dhan, Fyers) report the same live OI, above the official close. The NIFTY near-month drift is therefore in the exchange's disseminated live OI, not in Dhan and not in our writer. A same-minute check against NSE's own quote page has still not been made.

## What this establishes, and what it does not

**Establishes:**
- For SENSEX (all contracts), the live close is within 0–4 contracts of the official close on every day (30 Nov–4 Dec).
- For the NIFTY next and far contracts, the live close was within 1–31 contracts on 30 Nov–3 Dec, but **−78 contracts (−0.46 %) on NIFTY JAN on 4 Dec**. Not held back on the Board today; the size is small against NIFTY DEC but outside the range v2 stated.
- For the NIFTY near month, the live OI is above the official end-of-day OI on all 5 days, by 1.3 % to 9.47 % (2,467 to 17,491 contracts).
- The live OI opens each session at the previous official figure (5 of 5 mornings, within ±165 contracts for NIFTY DEC).
- A day-to-day change computed from live closes is not the official day change, and carried the opposite sign on 3 of 4 days.
- Dhan and Fyers report the same live figure (section above).

**Does not establish:**
- Why the exchange's NIFTY near-month live OI drifts upward intraday and is reset to a lower official figure overnight.
- Whether the 4 Dec NIFTY JAN −78 is the same effect in the other direction or a one-off; it needs more days, which E4's daily load now supplies.
- Intraday accuracy at any minute against the exchange's own quote.
- Behaviour on a roll or expiry day.

## Consequences (carried into designer brief v2/v3, §4a; in force through E4 and H2)

- Day-to-day quantities in any view use the official end-of-day OI. The daily load exists from 8 Dec (E4, `futures_oi_eod`, timer Mon–Fri 17:15–20:00 IST).
- Intraday quantities use the live feed.
- The gate wording changes from "five sessions live vs Fyers" to: (a) the close gap recorded daily against the official files; and (b) intraday OI checked against a second live source. **(b) is met, by engine ruling R5-D (10 Dec), on the Fyers comparison above. It rests on one day's close match (4 Dec, 6 of 6 contracts) and five days of minute-level agreement (30 Nov–4 Dec); no later day has been compared.**
