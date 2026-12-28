<!-- pk: lane=data; git=meridian-engine:docs/research/data/DATA1_G1c_verdict_2026-12-28.md -->

# Gate G1c, the older vendor against Fyers, NIFTY, one-sided. Verdict (Mon 28 Dec 2026): PASS, front and next

**Scope: NIFTY, front and next expiry, four weeks not compared before: 19 to 23 May, 18 to 22 August, 10 to 14 November 2025, 19 to 23 January 2026.** Run by the operator on the production box, read-only, 06:44 to 06:49 IST, with `data1_g1c.py` sha256 `25e5c638...` at `2e2f2df`. Definitions: head of that script and plan section 14.2, written before any comparison of these weeks. Every cell: `DATA1_G1c_output_2026-12-28.txt`.

## 1. Result

| | Front | Next |
|---|---|---|
| Open-interest lines, cells passed of judged | 16 of 16 | 13 of 13 |
| Minute test, cells passed of tested | 20 of 20 | 20 of 20 |
| Cells over the 2 % cap | 0 | 0 |
| Control misses its line | 12 of 12 | 16 of 16 |
| **Verdict** | **PASS** | **PASS** |

- **Open interest:** the largest leg gap on a judged cell is 0.021 % front (line 1.0 %) and 0.003 % next (line 1.5 %). The largest side median is 0.001 % (line 0.3 %). The control gap is 10.03 % or more.
- **One-sided rule not needed:** Fyers lacked no contract that the older vendor holds, in any cell. So the cap decided nothing, and the fixed puller lost none.
- **Same minute:** at least 832 readings in every cell, over all 12 marks. Open interest exactly equal on 98.5 % or more in every cell; price on 98.2 % or more in 38 of 40.
- **The weakest day is 10 November 2025:** price equal on 94.7 % (front) and 91.7 % (next) of readings. It passes. Cause not looked at.

## 2. Leads (the engine's addition C)

A lead: the older vendor already shows the figure that Fyers shows one minute later.

| | Readings | Leads | Behind (Fyers' figure of a minute earlier) |
|---|---|---|---|
| Front | 27,327 | 38, 0.139 % | 6, 0.022 % |
| Next | 23,513 | 30, 0.128 % | 1, 0.004 % |
| **Both** | **50,840** | **68, 0.134 %** | **7, 0.014 %** |

- The largest share in one cell is 0.53 % (20 January 2026, front, 7 of 1,309); the line is 2 %. Leads are in 30 of the 40 cells and in all four weeks.
- **They are few, but not evenly spread in direction:** 68 ahead against 7 behind, and all 7 are on 10 November. So they look like a small real effect, not noise.
- **Their weight:** the open-interest lines of section 1 do not take leads out. Whatever they do to the totals is already inside the largest gap of 0.021 %.
- Which vendor has the right minute is not shown.
- **The engine, 28 Dec, ~07:05 IST: a trace.** The older year uses the bar finished one minute before the mark. The rebuilt series states the limit: on about 0.13 % of leg readings the older vendor's open interest may be up to one minute ahead of Fyers'; which vendor has the right minute is not shown.

## 3. What it changes

- **Accepted by the engine, 28 Dec:** PASS, front and next. The older vendor's bars are accepted for NIFTY open interest and prices.
- G1b's NIFTY verdict stays FAIL on record. G1c is a separate gate on other weeks.
- Limits: four weeks; NIFTY; front and next; the legs both vendors trade in the same minute for the price.
- Still owed before step 5: the check of the older year's spot source.

## 4. The load

722,066 rows, equal to the cut, counted week by week in the database (195,754, 163,608, 196,019, 166,685). Cut sha256 `e4f078d2...`; every one of the 2,514,155 pulled bars accounted for. The role `data1_w` was switched on with a new password for it and is off again (read back as false). Database size 52 GB before and after, as the database rounds it.
