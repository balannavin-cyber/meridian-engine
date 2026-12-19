<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-18_addendum38.md -->

# MERIDIAN TRADE experiment register, addendum 38: S2B-STAGE2 result (discovery) and the S2b proposal

Engine lane, Fri 18 Dec 2026, written 16:45 IST. DISCOVERY: it describes; no rule is tested. Used weeks. Nights of one position are nested, so the sums below count a position once for each night and are not the result of a rule.

## 1. Procedure

| Step | Record |
|---|---|
| Registered | Addendum 36, 15:11 IST, before the read |
| Code | PR #72, merge commit `8fa847b` |
| Database read | Box, out of market hours. Output files stamped 10:49 UTC (NIFTY) and 11:10 UTC (SENSEX), that is 16:19 and 16:40 IST. The start time was not printed; from the 21 minutes SENSEX took, the read began at about 15:58 IST. |
| Stored | 115 NIFTY and 117 SENSEX positions; 59 session closes an index. No reserved index-day read. |
| Eval | Box, about 16:43 IST, file only, exit 0 on both |
| Checks | Positions matched the stored quotes one for one on both indices. No night's close checkpoint differs between the files. No reading was stored after the close. The nearer strike was priced at the close and at the next session's end on every night (199 NIFTY, 207 SENSEX); on 3 SENSEX nights it has no usable quote at the next open, and those nights are left out of the action sums. 32 SENSEX nights fall on days with a registered data defect; their readings are shown as LEFT OUT and not used. |

## 2. The finding that changes stage 1's reading

Stage 1 said a put sitting on its sold strike overnight was a real danger (about two in three stopped). Stage 2 shows that this was September.

Per-cycle wall history begins on 5 Oct, so "wall reading missing" marks the nights before that date. Nights with spot within 0.5 % of the sold strike, 0.30-delta puts:

| | Before 5 Oct | From 5 Oct |
|---|---|---|
| NIFTY | 12 nights: 10 stopped, 1 won, 1 lost | 8 nights: 1 stopped, 7 won |
| SENSEX | 12 nights: 11 stopped, 1 won | 5 nights: 2 stopped, 3 won (3 more on defect days: 1 stopped, 2 won) |

The wall reading itself is therefore not shown to separate anything: its two states are two periods. The indices fell in September and rose from mid-October.

## 3. Readings at the close, near-strike put nights (stopped / nights)

| Reading | State | NIFTY | SENSEX | Note |
|---|---|---|---|---|
| Futures build of the prior day | AGAINST | 4 / 4 | 4 / 4 | 2 weeks an index; most nights are UNKNOWN (15 and 13) |
| Day's move against the position | under 0.25 % | 7 / 10 | 6 / 7 | Drifted to the strike |
| | 0.50 % and over | 0 / 3 | 3 / 6 | Arrived by a sharp move that day |
| Net gamma sign (V2) | POS | 10 / 16 | 11 / 14 | Positive net gamma did not protect |
| VIX change | LOWER | 6 / 7 | 4 / 4 | HIGHER: 5 / 13 and 9 / 13 |
| Basis change | FALLING | 3 / 3 | 5 / 6 | RISING: 4 / 12 and 6 / 9 |
| Near at an earlier close | none | 9 / 16 | 12 / 18 | one or more: 2 / 4 and 2 / 2 |

All put nights: when the bought leg's delta is at least half the sold leg's, 2 of 34 put nights ended in a stop across both indices; when it is under a third, 20 of 46. The ratio falls as expiry nears and spot reaches the sold strike, so it restates distance and time.

No reading separates the calls.

## 4. The four actions at the close (sums in rupees, one lot; CLOSE = 0; near-strike 0.30-delta put nights)

| | NIFTY hold | roll | add | SENSEX hold | roll | add |
|---|---|---|---|---|---|---|
| Nights then stopped, value at next open | −20,881 | −11,709 | −5,196 | −33,414 | −12,078 | −2,656 |
| Nights then stopped, at next session's end | −18,609 | −11,099 | −8,456 | −40,329 | −13,613 | −4,976 |
| Nights that came through, at next session's end | +17,417 | +8,752 | −1,898 | +18,764 | +6,494 | −4,694 |
| All 20 nights, at next session's end | −1,193 | −2,346 | −10,354 | −21,565 | −7,119 | −9,670 |

- Cost at the close, per night: roll about ₹1,350 (NIFTY) and ₹2,130 (SENSEX); add about ₹2,690 and ₹3,580.
- The roll roughly halves both the loss on bad nights and the gain on good ones. It is a smaller position bought at a price, not an edge by itself.
- The add protects most on bad nights and costs most on good ones.
- Night before expiry, nights that came through, value at the next open: the roll gave up about ₹175 a night on NIFTY and ₹150 on SENSEX against holding; the add about ₹370 on each. The loss in the first hour exists and is small on this sample.
- Rolling on every night, all nights, against holding, at the next session's end: NIFTY puts −5,951, NIFTY calls −425, SENSEX puts +30,543, SENSEX calls +1,770.
- Worst book nights (puts and calls together, change to the next open): SENSEX 19 Oct hold −9,199, roll −2,931, add +1,531; SENSEX 4 Nov −8,047, −2,673, +1,831; NIFTY 10 Sep −4,963, −2,256, +344.

## 5. Expectations written before the run (addendum 36)

1. On stopped nights roll and add beat hold at the next open: **held** on both indices.
2. On nights that came through they cost money: **held**. That the cost is larger per night on the night before expiry: **not held** (it is larger on earlier nights, because more of the spread's remaining gain is given up).
3. Roll at or above hold over all near-strike put nights, below hold on calls: **held on SENSEX, not on NIFTY**, on both sides.
4. No single reading separates the stopped from the survivors on both indices: **held in substance**. The futures build is the one candidate (8 of 8), on two weeks an index.
5. Positions that arrived that day are stopped more often than ones that had sat near the strike: **not held**. Sharp same-day arrivals mostly recovered; drifts were stopped.

## 6. Gaps

Breadth, intraday futures OI and since-open flow were not available for these weeks. Wall readings do not exist before 5 Oct. The futures-build reading is UNKNOWN on most nights.

## 7. The smallest S2b experiment, proposed for review (not frozen, not run)

| Field | Proposal |
|---|---|
| Trigger | At the 15:25 checkpoint of a session before expiry day, spot within 0.5 % of the sold strike or past it. Both sides, both indices. No market reading in the trigger. |
| Arms | NONE (the baseline: 2 x stop, 13:30 expiry close); NEAR-CLOSE (close the whole spread); NEAR-ROLL (sell the bought leg, buy the second strike beyond the sold strike; once in a position's life). NEAR-ADD is run beside them as a secondary arm if the operator wants his second variant measured. |
| Machine | `run_s2b.py` (PR #73): sequential, one action per position, the stop counting the action's cost, fills at the checkpoint's quotes plus one tick, charges on every order |
| Reported | Per index and side: total, wins, worst trade, worst week, drawdown, stops, actions taken; the change against NONE by expiry week with and without its biggest week; September apart from October and November |
| Stated limits | The 0.5 % band was learned from stage 1 on these weeks, so the result is fitted. The September split means a favourable total may be one month. The honest test is forward weeks. |
| Carried as a hypothesis, not in the rule | A prior-day futures build against the position at a near-strike close; a drift to the strike against a sharp same-day arrival |
