# FUTOI close check: live 15:40 OI vs exchange official OI, 30 Nov–3 Dec 2026

**Date:** 2026-12-04 · **Lane:** FOI · **Status:** record of a measurement. No pre-registration, no verdict on the writer. Nothing in it is evidence under any pre-registration.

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
- **Post-close movement:** the live OI changes after 15:30 with no trading. On 3 Dec NIFTY DEC rose +521 contracts from 15:30 to 15:40. For SENSEX the 15:40 read is closer to the official figure than the 15:30 read is (3 Dec SENSEX DEC: 15:30 36,640; 15:40 36,320 = official).
- **3 Dec, NIFTY DEC intraday:** OI changed on nearly every minute from 15:00 to 15:30. The feed was not stale.

## Day-to-day change, NIFTY DEC (contracts)

| | Ours (15:40 → 15:40) | Official (close → close) |
|---|---|---|
| 30 Nov → 1 Dec | **+2,623** | **−2,592** |
| 1 Dec → 2 Dec | −5,030 | −1,118 |
| 2 Dec → 3 Dec | **−1,716** | **+923** |

The sign is opposite on 2 of the 3 days.

## What this establishes, and what it does not

**Establishes:**
- For SENSEX (all contracts) and for the NIFTY next and far contracts, the live close is effectively equal to the official close.
- For the NIFTY near month, the live OI is above the official end-of-day OI on all 4 days, by a varying amount.
- A day-to-day change computed from live closes is not the official day change, and can carry the opposite sign.

**Does not establish:**
- Why the NIFTY near month differs. Possibilities, untested: exchange end-of-day reconciliation, the live OI definition at the vendor, or the vendor's feed. The pending Fyers intraday probe (`fyers_live_oi_probe.py`) can show whether a second live source agrees with ours.
- Intraday accuracy at any minute.
- Behaviour on a roll or expiry day.

## Consequences (carried into designer brief v2, §4a)

- Day-to-day quantities in any view use the official end-of-day OI. A daily load of the exchange files is needed and does not exist yet.
- Intraday quantities use the live feed.
- The gate wording changes from "five sessions live vs Fyers" to: (a) the close gap recorded daily against the official files; and (b) intraday OI checked against a second live source.
