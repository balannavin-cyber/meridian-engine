<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G1b_verdict_2026-12-26.md -->

# Gate G1b, the older vendor against Fyers. Verdict

## 1. NIFTY (Sat 26 Dec 2026): FAIL, front and next, on one cell each

Run by the operator on the production box, read-only, finished 20:45 IST, with `data1_g1b.py` at `28c79c8`. Definitions: plan section 11, confirmed by the engine before the run. Four weeks (June, September, December 2025, March 2026), 40 cells. Full output: `DATA1_G1b_NIFTY_output_2026-12-26.txt`.

| | Front | Next |
|---|---|---|
| Open-interest lines, cells passed of judged | **15 of 16** | 14 of 14 |
| Minute test, cells passed of tested | 20 of 20 | **19 of 20** |
| Control misses its line | 12 of 12 | 16 of 16 |
| **Verdict** | **FAIL** | **FAIL** |

**The two cells:**
- **Front, 16 December 2025 (expiry day):** call side 0.556 %, line 0.3 %. Its leg gap passes (0.307 %, line 1.0 %) and its put side is 0.000 %. The same contract shows 0.709 % on the call side the day before, which is not judged.
- **Next, 12 March 2026:** the open-interest half of the minute test. Sum of differences 686,855 a minute earlier, 69,615 at the same minute, **27,625 a minute later**. At the same minute 99.1 % of 1,068 readings are exactly equal. Price passes: 100.0 % equal.

**The rest is close to identical:**
- Leg gap at most 0.013 % on the other 15 judged front cells, and at most 0.017 % on 10 of the 14 next cells; the largest that passes is 0.431 % (next, 17 December 2025, line 1.5 %).
- At the same minute, price is exactly equal on 99.2 % of readings or more in every cell, and open interest on 98.6 % or more.
- The control gap is 8.86 % or more everywhere.

**So the two vendors' minutes and prices line up.** That is a reading, not a verdict: the gate failed and no line is changed.

## 2. What makes the two misses: diagnosis

Likely for the first: five NIFTY December 2025 contracts answered "error -99" in the pull and were counted as no data (register, DX-13). If they are calls of 16 December, the hole is at Fyers, not at the older vendor. **Not shown yet.** `data1_g1b_legs.py` names the contracts behind each gap and the readings behind the minute test. Not run yet.

## 3. SENSEX

Not run. It waits for the engine's word on this table.
