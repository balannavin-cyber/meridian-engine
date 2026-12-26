# Engine Q1-R access record — addendum 11 (15 Dec 2026)

**Written:** 15 Dec 2026, 07:01 IST (engine lane, S110), **before** the read below is run.

## Read entered

| Field | Entry |
|---|---|
| Purpose | SENSEX open-interest integrity audit, step 2b (ruling S110-15-3): per day and per expiry, how many chain snapshots carry exactly the day's first open-interest total |
| Table | `public.option_chain_snapshots`, read-only through `bin/roq.sh` on the production box, run by the operator |
| Days | every weekday 26 Aug–14 Dec 2026, both indices |
| Reserved index-days inside that range | NIFTY 27, 30 Nov, 1, 4, 7, 8, 11, 14 Dec; SENSEX 1, 2, 3, 8, 9, 10 Dec |
| What is returned | per index-day: the two nearest expiry dates, a count of snapshots from 09:20, and a count of those whose summed open interest equals the day's first snapshot |
| What is not returned | no price, strike, open-interest figure, gamma, pin, wall, quote or index level |
| Why reserved days are included | to learn whether the fault is present in the live data now; counts only |

## Earlier reads on 15 Dec (no reserved day)

Step 1 (16 Nov, both indices) and step 2 (24 Aug–26 Nov, both indices) read no reserved index-day.

## Note for the Q1-R owners

Step 1 found that on 16 Nov about three SENSEX front-expiry snapshots in ten carried the previous close's open interest for the whole book, with live quotes. Whether SENSEX reserved days are affected is not known. If they are, it bears on any Q1-R measure built from SENSEX open interest. This is raised for the operator and the consultant; the engine reads nothing more of the reserved days than the counts above.
