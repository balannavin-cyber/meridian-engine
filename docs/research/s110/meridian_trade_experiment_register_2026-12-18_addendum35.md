<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/ (export owed at the engine's close) -->

# MERIDIAN TRADE experiment register, addendum 35: S2B-CASES stage 1 result (discovery)

Engine lane, Fri 18 Dec 2026, written 11:29 IST. DISCOVERY: it describes; no rule is tested or proposed as proven. Used weeks. One position gives several nights, so nights are not independent and night sums count a position more than once.

## 1. Procedure

| Step | Record |
|---|---|
| Registered | Addendum 34, 11:21 IST, before the run |
| Code | PR #71, merge commit `a0921e5` (commit `4ab0b7a`) |
| Tests | Box, under `ulimit -v 700000`: 6 of 6 cells, 6 of 6 planted defects caught |
| Run | Box, about 11:28 IST, file only, exit 0 on both indices |
| Checks | Both arms equal their recorded totals on all six groups (S1 for 14:30, addendum 33 for 13:30) |
| Label defect | In table 3 the first column is headed "week" but prints the date of the night's close. Read it as the date. To be corrected in the next patch. |

## 2. Counts

406 nights carried (NIFTY 199, SENSEX 207). What happened next:

| Group | Nights | Stop at next open | Stop later next session | Stop on a later day | Held, won | Held, lost |
|---|---|---|---|---|---|---|
| NIFTY puts | 73 | 5 | 7 | 2 | 54 | 5 |
| NIFTY calls | 84 | 3 | 3 | 1 | 77 | 0 |
| NIFTY wall puts | 42 | 0 | 2 | 0 | 39 | 1 |
| SENSEX puts | 82 | 8 | 11 | 9 | 48 | 6 |
| SENSEX calls | 78 | 2 | 11 | 2 | 63 | 0 |
| SENSEX wall puts | 47 | 2 | 4 | 2 | 39 | 0 |

Stops at the next open: 20. Stops later in the next session: 38.

## 3. The 20 stops at the next open, as they stood at the close before

- **Behind at the close:** 18 of 20 had a price to close at or above the credit. None stood under 0.75 of the credit. The two that were ahead are both calls on the same market morning (2 and 4 Nov closes).
- **Puts were already at the strike.** All 13 put cases on the 0.30-delta spreads had spot within 0.5 % of the sold strike at the close, or past it. The gap that then stopped them was small: 0.13 % to 0.84 %.
- **Calls were surprised.** The 5 call cases stood 0.30 % to 1.00 % from the strike and were stopped by gaps of 0.87 % to 1.75 %.
- **The bought leg was not helping.** At the close its cover of the sold leg's loss was 0.30 at most. In about half the cases the bought leg had itself lost money since entry, because its own decay was larger than its gain.
- **What was left.** About ₹2,300 to ₹5,300 still to earn against ₹9,400 to ₹14,000 still at risk.
- **Overrun at the open:** 1 % to 103 %; price to close at the open 2.02 to 4.90 times the credit.
- **Closing these 20 at the prior close** would have ended better by ₹68,927 in all (NIFTY 25,253; SENSEX 43,674; of which wall puts 3,794).

## 4. The nights that looked the same

Nights with the price to close at or above the credit:

| Group | Nights | Stop at next open | Other stops | Held, won | Close-now better | Sum (now less carried) |
|---|---|---|---|---|---|---|
| NIFTY puts | 19 | 5 | 4 | 10 | 9 | −14,260 |
| SENSEX puts | 19 | 8 | 5 | 6 | 13 | +18,527 |
| NIFTY calls | 14 | 2 | 2 | 10 | 4 | −18,500 |
| SENSEX calls | 18 | 1 | 6 | 11 | 6 | −25,048 |

Nights with spot within 0.5 % of the sold strike, or past it:

| Group | Nights | Stop at next open | Other stops | Held, won | Held, lost | Close-now better | Sum (now less carried) |
|---|---|---|---|---|---|---|---|
| NIFTY puts | 20 | 5 | 6 | 8 | 1 | 12 | +6,228 |
| SENSEX puts | 20 | 8 | 6 | 6 | 0 | 14 | +24,724 |
| NIFTY calls | 10 | 1 | 1 | 8 | 0 | 2 | −15,567 |
| SENSEX calls | 12 | 0 | 3 | 9 | 0 | 3 | −21,973 |

Beyond 1.5 % from the strike no put night on either index ended in any stop (39 nights), and closing there only gave up premium.

## 5. Expectations written before the run

1. Most nights ending in a stop at the open stood behind at the close: **held** (18 of 20).
2. Among nights that stood the same, more came through than were stopped at the open: **held on three of four** (NIFTY puts 10 against 5; NIFTY calls 10 against 2; SENSEX calls 11 against 1). **Not held on SENSEX puts** (6 against 8).
3. The bought leg covers more on calls than on puts: **not held**. At the close before these stops the bought leg covered little on either side.

## 6. Reading

- The overnight stop on puts is mostly not a surprise. The spread was already behind, with spot sitting on the sold strike, and a modest adverse open finished it.
- The same picture on calls came through four times in five. In this period a put at the strike was a real danger and a call at the strike was usually not. That may be the period (the indices fell in September and rose from mid-October), so it is not taken as a property of puts and calls.
- Price to close against the credit is a poor sorter by itself: closing every night that stood behind costs money on three of four index-sides. Distance to the sold strike sorts the puts better.
- Even at the strike, 8 of 20 NIFTY put nights went on to win. The state of the spread cannot tell these from the ones that were stopped. That is the job for the market readings of stage 2.

## 7. Limits

Selection after the fact: any rule drawn from these tables is fitted to them. The bands were written before the run, but which band matters was learned from the run. Nights of one position are nested, so the sums in section 4 are not the result of a rule; a rule closes a position once. Thirteen weeks an index.

## 8. Next

Stage 2 (implied volatility and MERIDIAN readings at each close), after 15:55 IST, registered before it runs. The S2b experiment is proposed only after that, for review before any freeze.
