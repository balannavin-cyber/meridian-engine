# FUTOI close check: live 15:40 OI vs exchange official OI, 30 Nov–3 Dec 2026 (v2)

**Date:** 2026-12-04, v2 2026-12-08 · **Lane:** FOI · **Status:** record of a measurement. No pre-registration, no verdict on the writer. Nothing in it is evidence under any pre-registration.

**v2 corrections (8 Dec):** (1) F&O traded until **15:40** from 3 Aug 2026 (and until 15:45 from 7 Dec), so on 30 Nov–3 Dec the 15:31–15:40 OI movement was **live trading**, not post-close movement; the 15:40:30 read was the first read after the 15:40 close. The v1 wording "post-close movement" was wrong. (2) Added the 09:15 opening comparison and the intraday drift (sections below), measured 4 Dec. Supersedes `futoi_close_oi_check_record_2026-12-04.md`.

## Why this check

The designer brief (v1) required five sessions of live vs Fyers before display. That could not be met: stored Fyers futures data ends 27 Oct (NIFTY) / 29 Oct (SENSEX), and live capture starts 30 Nov. The official exchange end-of-day files give an independent check of the close for every live day.

## Sources

- **Official:** NSE `BhavCopy_NSE_FO_0_0_0_<YYYYMMDD>_F_0000.csv` for 30 Nov, 1 Dec and 2 Dec (`OpnIntrst`, units). For NSE 3 Dec, the older-format `fo031226.csv` (`OI_NO_CON`, contracts × 65). BSE `BhavCopy_BSE_FO_0_0_0_<YYYYMMDD>_F_0000.CSV` for 30 Nov–3 Dec. Only the `FinInstrmTp = IDF` rows for NIFTY and SENSEX were extracted. Files were uploaded by the operator to the chat; they are not stored in the repo or in PK.
- **Ours:** `public.futures_oi_1m`, the 15:30 and 15:40 rows, read by the operator in the Supabase SQL editor (query in chat, 2026-12-04 13:35).

## Result (diff = ours at 15:40 − official, in contracts)

| Contract | 30 Nov | 1 Dec | 2 Dec | 3 Dec |
|---|---|---|---|---|
| NIFTY DEC (near) | **+3,803 (+2.0 %)** | **+9,018 (+4.8 %)** | **+5,106 (+2.8 %)** | **+2,467 (+1.3 %)** |
| NIFTY JAN | −12 | −14 | +2 | +1 |
| NIFTY FEB | not captured¹ | +31 | −1 | −1 |
| SENSEX DEC | +1 | −4 | −1 | 0 |
| SENSEX JAN | 0 | 0 | 0 | 0 |
| SENSEX FEB | not captured¹ | 0 | 0 | 0 |

¹ On 30 Nov the scrip master held 2 of 3 contracts per symbol; the February contracts first appeared on 1 Dec.

**Other observations:**
- **OI and units:** every live OI is a whole multiple of its lot. The traded quantity ÷ number of trades in NSE's 3 Dec file is 65.0, which confirms NIFTY's lot of 65.
- **Price:** on 2 Dec our 15:40 NIFTY DEC LTP (25,747.7) equals NSE's `LastPric` exactly.
- **15:30 → 15:40 movement (corrected in v2):** F&O was still trading until 15:40 on these days, so this is live trading, not post-close. On 3 Dec NIFTY DEC rose +521 contracts from 15:30 to 15:40. The 15:40:30 read, 30 s after the 15:40 close, is the one compared here. For SENSEX it is closer to the official figure than the 15:30 read (3 Dec SENSEX DEC: 15:30 36,640; 15:40 36,320 = official).
- **3 Dec, NIFTY DEC intraday:** OI changed on nearly every minute from 15:00 to 15:30. The feed was not stale.

## Day-to-day change, NIFTY DEC (contracts)

| | Ours (15:40 → 15:40) | Official (close → close) |
|---|---|---|
| 30 Nov → 1 Dec | **+2,623** | **−2,592** |
| 1 Dec → 2 Dec | −5,030 | −1,118 |
| 2 Dec → 3 Dec | **−1,716** | **+923** |

The sign is opposite on 2 of the 3 days.

## The next morning: live OI opens at the official figure (measured 4 Dec)

NIFTY DEC, live OI at 09:15 against (a) the previous day's official end-of-day OI and (b) our previous 15:40 row, in contracts:

| Day | vs previous official | vs our previous 15:40 |
|---|---|---|
| 1 Dec | +165 | −3,638 |
| 2 Dec | +50 | −8,968 |
| 3 Dec | −22 | −5,128 |
| 4 Dec | +20 | −2,447 |

The live feed starts each day from the official figure. The source could not know that figure unless the exchange disseminated it, so the live OI is almost certainly the exchange's own intraday figure, relayed faithfully. **The writer is not at fault.** A same-minute comparison with NSE's own quote page has not been made yet.

## Intraday drift, NIFTY DEC (contracts)

| Day | Live 09:15 → 15:40 | Official day change |
|---|---|---|
| 1 Dec | +6,261 | −2,592 |
| 2 Dec | +3,938 | −1,118 |
| 3 Dec | +3,412 | +923 |

The live OI rose every day, even on the two days when the official OI fell. The overstatement (+8,853 / +5,056 / +2,489) as a share of that day's NIFTY DEC traded contracts is 0.16 / 0.09 / 0.05: not stable, so **no correction formula exists**. Cause not established.

**Consequence (carried into designer brief v3, §4a):** the NIFTY near-month intraday OI direction stays out of the Read and the classes until the drift is understood; SENSEX and the NIFTY next and far contracts are not held back.

## What this establishes, and what it does not

**Establishes:**
- For SENSEX (all contracts) and for the NIFTY next and far contracts, the live close is effectively equal to the official close.
- For the NIFTY near month, the live OI is above the official end-of-day OI on all 4 days, by a varying amount.
- A day-to-day change computed from live closes is not the official day change, and can carry the opposite sign.

**Does not establish:**
- Why the NIFTY near-month live OI drifts upward intraday and is reset to a lower official figure overnight. The opening comparison points to the exchange's intraday figure rather than the vendor or the writer. The pending Fyers intraday probe (`fyers_live_oi_probe.py`) and a same-minute check against NSE's quote page can confirm it.
- Intraday accuracy at any minute.
- Behaviour on a roll or expiry day.

## Consequences (carried into designer brief v2, §4a)

- Day-to-day quantities in any view use the official end-of-day OI. A daily load of the exchange files is needed and does not exist yet.
- Intraday quantities use the live feed.
- The gate wording changes from "five sessions live vs Fyers" to: (a) the close gap recorded daily against the official files; and (b) intraday OI checked against a second live source.
