<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_SP1_verdict_2026-12-28.md -->

# Gate SP1, the older year's spot source. Verdict (Mon 28 Dec 2026): PASS, NIFTY and SENSEX

**Scope: `hist_spot_bars_1m` against Fyers' own 1-minute index candles, 1 April 2025 to 27 March 2026, at the 71 marks a day.** Run by the operator on the production box, read-only, from 07:15 IST and finished by 07:59, with `data1_spot.py` sha256 `e526af36...` at `5c9242e`. Definitions: head of that script and plan section 15.1, accepted by the engine before the run. Full output: `DATA1_SP1_output_2026-12-28.txt`.

## 1. Result

| Line | NIFTY | SENSEX |
|---|---|---|
| Days judged, of the 246 Fyers has | 245 | 244 |
| Day's median gap within 0.010 %, needs 98 % of days | 100 % | 100 % |
| Marks within 0.040 %, needs 99 % | 100 % of 17,395 | 99.99 % of 17,324 |
| Clock, needs every judged day | 245 of 245 | 244 of 244 |
| Coverage, needs 90 % of days | 100 % | 99.59 % |
| Control, marks inside the line | 5.51 %, misses | 5.28 %, misses |
| **Verdict** | **PASS** | **PASS** |

- **No day is over the day line and none misses the clock**, so no day is named and none stays out of the rebuild for a bad reading.
- The two sources give exactly the same value on 56 to 75 % of marks a month for NIFTY and 80 to 87 % for SENSEX. The median gap is 0.0000 % in every month.
- The largest single gap is 0.0240 % for NIFTY and 0.0432 % for SENSEX (January 2026).
- No minute holds more than one stored bar.

## 2. What to know beside it

- **SENSEX has no stored spot on 28 April 2025.** On that day the rebuilt SENSEX series would be blank. Fyers' closes for the day are held. Whether to fill it from them is the engine's to rule. NIFTY is not touched.
- **Muhurat (21 October 2025)** is shown and not judged: 12 marks, median gap 0.0000 %.
- **Not checked, against the definition:** it says days that only one side has are named. The script goes through Fyers' days only, so a day that we hold and Fyers does not would not show. Found by this lane after the run. **Counted 28 Dec, by 08:15 IST: there is none.** Stored days: NIFTY 246, SENSEX 245; Fyers 246 each; every Fyers day but SENSEX 28 April has its stored counterpart.
- **How it was run:** the first try stopped at 07:14 IST before any read, because the script does not say where the box reader lives. The folder was then given on the command line (`PYTHONPATH`); the script stayed as accepted. The test had passed because it supplied that folder itself.

**The engine, 28 Dec, ~08:15 IST:** PASS accepted, both indices. 28 April 2025 for SENSEX is filled from Fyers' closes with its own source stamp. The count of days that we hold and Fyers does not was owed before the rebuild: done, none.

## 3. The reference

`data1_spot_pull.py`, Local PC, 28 Dec, 07:11 IST, outside market hours: 246 days for each index, the same days, no error. `spot_fyers.csv.gz`, 104,444 rows, sha256 `fca5a689cc358c24577b51cdaa2a869b8f910aed72520a482a5765dfd18df1b1`, the same on the PC and the box. Puller sha256 `a846f8e6...` on the PC.
