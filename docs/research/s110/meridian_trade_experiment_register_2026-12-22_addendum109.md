<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-22_addendum109.md -->

# MERIDIAN TRADE experiment register — addendum 109 (Tue 22 Dec 2026, 05:15 IST, read from the clock)

**READ-2 stage 2, version 2 (the corrected atlas): registered, built and tested. Not run. Discovery; it gives no verdict.**

## 1. Why

**Operator, 21 Dec 20:02 IST, on the first atlas (addendum 108):** "this just tells me 2 things: 1. Either MeridianApha is throwing up ... data - computed or otherwise 2. Or we are testing wrong".

**The engine's reply, as given:** mostly the second, and the fault is in the engine's build. The first atlas was fair to price, VIX and breadth and unfair to the positioning readings:

| Reading | What was wrong with the test |
|---|---|
| Board walls and pin | Not tested: the split left the first half with almost no Board days (addendum 108, fault 1) |
| Largest open-interest strikes | Asked only whether a nearer strike is passed more often, which is geometry. Never asked whether the index stops at a wall more often than at an ordinary strike |
| Gamma | Every outcome was divided by VIX, so the question was what gamma adds beyond VIX, on about 12 days a group |

On the data: the base readings behaved as sound data must; the net gamma arithmetic was checked independently (ADR-033 section 10). Two weak points already on record: what net gamma means depends on which side dealers hold, and NSE participant data showed the assumed side only on some dates (S94, P2); NIFTY futures open interest drifts within the day (addendum 106). A third possibility stays open: after a fair test, positioning may add little beyond price and VIX at the one-hour scale.

**Operator, 22 Dec 04:41 IST:** "go", with the engine's own proposal attached: walls and pin against ordinary strikes; gamma without the VIX division; the three build faults fixed in the same patch.

## 2. What version 2 does

Script `run_read2_stage2.py`, version `READ2-S2-v2`; test `tests/test_read2_stage2.py` (5 cells, 73 planted faults). It reads the same two stage 1 tables (by hash) and the same index path as version 1. Output `runtime/read2/READ2-S2-atlas-v2.json`; version 1's file is not overwritten.

**A. Walls and pin against ordinary strikes (new).**

| Piece | Choice, fixed before the run |
|---|---|
| A reach | Two consecutive one-minute index points of a day with the strike strictly ahead of the first and at or behind the second. Only the first reach of a strike from each side on a day, after the day's first row and by 14:10 |
| Strike grid | 50 for NIFTY, 100 for SENSEX (SC-2 v1, section 2). The run checks that the stored wall levels lie on it |
| What the strike was | Read from the last table row at or before the reach, so nothing later is used: largest call or put open-interest strike within 5 %, Board call or put wall, Board pin, gamma peak strike. A strike with none of these is ordinary |
| Sides | A call-side strike is asked when reached from below, a put-side strike when reached from above. Pin and gamma peak from either side. Ordinary strikes are taken from the same side |
| Back first | From the reach to 15:10: 1 if the index went a quarter of the day's unit back before it went that far beyond; 0 if beyond first; left out if neither |
| Beyond, near | At 15:10: beyond the strike in the direction of the reach; within a quarter of the unit of the strike |
| The comparison | Pooled shares with reaches and days. Then the same-day gap: over the index-days holding both kinds, the mean of (role share less ordinary share) |
| Chance | The labels are reshuffled inside each index-day 2,000 times (seed 20261223). "As far" counts the reshuffles with a gap at least as far from zero on the observed side. Fewer than 5 days holding both kinds: no gap is given |
| Lines | 6 roles, 2 questions each, NIFTY, SENSEX and both: 36. By chance about 2 read under 100 of 2,000 |

Both kinds of strike were reached, so distance to the strike cancels. Ordinary round strikes (a multiple of ten steps) are shown beside, because walls tend to sit on round numbers.

**B. Gamma with and without the VIX division (new).** Range is also measured in plain per cent of the index (`rngp`), with no VIX in it. The ten gamma readings against four outcomes (range 60 minutes and to the close, each both ways) get their own count against 200 shuffles. The day's VIX-based unit is shown by fifth of gamma, to show how far gamma and VIX say the same thing.

**C. The three faults of addendum 108, fixed.**

1. A reading is halved over the sessions on which it exists. The Board family is now tested.
2. An outcome that runs to the expiry is graded and centred among rows of the same time of day and the same number of sessions left.
3. "In order" takes the size of a push (top two fifths for that time of day) and asks how far the index went on in the push's own direction over 60 minutes, where gamma against gross is high (damped) and low (amplified). The gap between the two is set against 200 shuffles, counted only when both indices agree in sign.

The count over 69 readings and 19 primary outcomes is as in version 1, so the two can be compared.

## 3. Dry run on random walks, full size (63 days, both indices, random readings and levels)

- Walls and pin: nothing systematic. "Back first" was 43 to 49 % for ordinary strikes, a little under half because the race starts with the index at or just past the strike; the same holds for a wall, so it cancels. One line of 36 read 11 of 2,000 by chance.
- Gamma family: 4 stable cells of 40 against a shuffled median of 5; none unmatched.
- Count: 147 stable primary cells against a shuffled median of 160; 3 cells no shuffle matched, against a median of 6 for a single shuffle. Noise reads as noise.
- Time 165 to 217 seconds in the sandbox, against about 146 for version 1 on the same machine today. Version 1 took at most 23 minutes on the box, so expect 25 to 35 minutes. Peak memory 287 MB.

## 4. Limits, stated before the run

- Thirteen weeks, 63 sessions an index. A wall is reached on a minority of days, so each wall line rests on tens of reaches, not hundreds. The Board walls have 34 sessions.
- The reshuffle treats the reaches of one day as exchangeable. A wall reached late in a day and an ordinary strike reached early are not quite alike.
- Tape is not read. The year (Apr 2025 to Mar 2026) is not built. The hold-out is untouched.
- Discovery: whatever shows is a candidate for the read written at stage 3.

## 5. Expectations, written before the run

| # | Expectation |
|---|---|
| 1 | Largest call and put open-interest strikes, both indices together: "back first" higher than at ordinary strikes (a positive same-day gap) on both. At most one of the two reads under 100 of 2,000 |
| 2 | Board walls: too few days for a gap on at least one index |
| 3 | Pin and gamma peak, both together: "near" higher than at ordinary strikes; neither under 100 of 2,000 |
| 4 | Gamma against gross against the 60-minute range in plain per cent: negative in all four quarters, and matched by fewer shuffles than the VIX-scaled one (14 in version 1). The day's unit falls from the lowest fifth of gamma to the highest |
| 5 | In order: for the 30-minute index move the gap is positive on both indices; more than 10 of 200 shuffles are as strong |
| 6 | Board family: at least one primary cell matched by 2 shuffles or fewer |
| 7 | The count of stable primary cells stays under the 95th of the shuffles |
| 8 | 25 to 35 minutes on the box; peak memory under 450 MB |

## 6. Also on record (no run, no ruling)

**Operator, 21 Dec 21:29 and 21:30 IST,** on learning that the replay baseline opened a new pair of spreads each day on the same expiry and carried each to expiry unless stopped: "Was this your idea of testing?????"; "You would carry day 1 trade because it was not stopped out??? Without chcking what ... premium maybe left in this. What a gamma move could have done the this position???"

**The engine's reply, as given:** yes; the baseline (17 Dec) was the engine's, built as a measuring grid and then left to stand in for a trading plan. Every rupee figure since is summed over stacked positions carried to expiry with one check only, the 2 x stop. The records already bear out both points (PM-1 stage 0: about 500 rupees left to earn against about 5,000 of room to the stop once a position was up 75 % of its credit; addendum 56: SENSEX put spreads opened with two or one sessions left lost 49,679 on 26; addendum 31: later stops overran the line). RE-1 (close at 50 % or 75 % of the credit, then stay flat or re-enter) was drafted on 19 Dec and has no freeze or run on record.

**Proposed, not registered, not built:** a managed-position test on the stored paths (no database read): one pair at a time per expiry; a carry check at every close (premium left against room to the stop, distance to the sold strike, sessions left, the cost of a 1 % move by the next open); four arms fixed before any result. It waits for the operator's word; his "go" of 04:38 was followed at 04:41 by the "go" of section 1, which names the corrected atlas.
