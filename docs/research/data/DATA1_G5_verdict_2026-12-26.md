<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G5_verdict_2026-12-26.md -->

# Gate G5, volatility, NIFTY, October 2026. Verdict (Sat 26 Dec 2026): PASS on every judged line

**Accepted by the engine, 26 Dec, ~22:25 IST**, with four limits: plan, section 13.

**Scope: NIFTY, front and next expiry, Fyers bars, stored spot and quotes.** Our solve on the bars' last trades against the same solve on the mids of our own stored quotes. Run by the operator on the production box, read-only, finished 22:12 IST, with `data1_g5.py` at `3de7165` (sha256 `99dffbef...`). Definitions: plan section 12, confirmed by the engine before the run. 18 sessions, 2,548 readings, no blank on either side. Full output: `DATA1_G5_output_2026-12-26.txt`.

## 1. Result

Median gap; for ATM IV every run is within 5 % in all six groups (line: 95 % of runs).

| Quantity, line | Front, ordinary: before / from 10:00 | Front, expiry day: before / from | Next: before / from |
|---|---|---|---|
| ATM IV, 2 % | 0.197 / 0.135: **PASS** | 0.383 / 0.259: **PASS** | 0.156 / 0.136: **PASS** |
| Skew, put side, 0.5 pt | 0.159 / 0.150: **PASS** | 1.083 / 2.123: not judged | 0.148 / 0.129: **PASS**, weak control |
| Skew, call side, 0.5 pt | 0.159 / 0.200: **PASS** | 1.531 / 1.732: not judged | 0.188 / 0.157: **PASS**, weak control |
| Front less next, 0.5 pt | 0.027 / 0.024: **PASS** | 0.103 / 0.066: **PASS** | - |
| Expected move, 2 % | 0.184 / 0.148: **PASS** | 0.460 / 0.337: **PASS** | 0.189 / 0.156: **PASS** |
| Runs | 112 / 882 | 32 / 244 | 144 / 1,134 |

24 verdicts, all PASS. The control misses the ATM line in all six groups.

## 2. What to know beside it

- **Weak control on the next expiry's skew.** One session later that skew differs by only 0.31 to 0.38 points, inside the 0.5 line. So the line alone says little there. Our own gap, 0.13 to 0.19 points, is still less than two thirds of that.
- **Expiry-day skew would have failed**, by 2 to 4 times the line. It was set aside by a rule fixed before the run. In the rebuilt series it carries `SKEW_NOT_CHECKED`.
- **The THIN rules were not tried:** no run was blank.
- **Forward, last trades less quote mids, shown and not judged:** median size 1.7 to 4.1 points, 95th percentile 6.4 to 12.9, no steady lean (medians -1.05 to +0.33). So the parity forward is not an effect of stale trades. This supports finding TD-DATA1-NEW-14, where the vendor's forward was 34 and 54 points from the future on 23 and 26 October.
- The gate covers the price side only. For the older year the same prices must come from the older vendor, which is G1b's question, and spot from another source, which is still owed.
