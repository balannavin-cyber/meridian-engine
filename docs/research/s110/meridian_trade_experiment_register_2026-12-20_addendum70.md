# MERIDIAN TRADE experiment register — addendum 70 (Sun 20 Dec 2026, 08:15 IST, read from the clock)

**PM-1 stage 1 part 1: first run. The Board readings and the index comparison came back; the candle readings did not
(engine's fault). Fixed as v1.1. A second run is needed.**

Run of 07:52 IST on `68f16b7` (PR #87), exit 0, the five checks YES. Coverage only; no outcome joined.

## 1. What failed

Candle status was NO SESSION at every observation: candles formed for 1 NIFTY session and 0 SENSEX sessions, 76 and 79
dropped. The run did not print why (a refusal that is not visible: the engine's omission). Most likely cause, not yet
proven: one-minute snapshots outside market hours made the code read the day's clock as the wrong kind and discard the
session. v1.1 keeps only 09:15 to 15:30 points for the bars, prints the reason for every dropped session, and adds a
check that fails the run unless candles form for at least nine sessions in ten. The test now plants off-hours points
(6 cells, 19 planted faults). If the cause is something else, the next run will name it.

## 2. What came back (Board readings; these do not change in the second run)

| | NIFTY | SENSEX |
|---|---|---|
| Observations / distinct moments | 480 / 262 | 493 / 270 |
| With Board readings (history begins 5 Oct) | 264 (55 %) | 299 (61 %) |
| Before 5 Oct | 208 | 190 |
| Missing | 8 | 4 |
| Stored too late to use | 0 | 0 |
| On registered defect days | 0 | 74 |

Of the observations with walls: sold strike UNCOVERED (in front of its wall) at about 90 of 264 NIFTY and 132 of 299
SENSEX; COVERED at 154 and 138. The net peak was the same strike at the last three closes at 3 observations in all,
and had moved since entry at most: it is not a fixed centre through a week. Corridor: MIDDLE at about seven in ten.

## 3. Section 4 E — the open question of stage 0, answered

With a continuous series every late-put interval is comparable (26 and 26; stage 0 had 12 of 26).

| | Fell more than the other index | Fell less | Median fall, own / other |
|---|---|---|---|
| SENSEX's 26 late-put intervals | 12 | 14 | 0.69 % / 0.73 % |
| NIFTY's 26 late-put intervals | 6 | 18 (2 the same) | 0.46 % / 0.50 % |

**SENSEX did not fall more than NIFTY over the hours its late puts were open.** The SENSEX late-put loss
(−49,679) is not explained by a bigger move in the index.

## 4. Expectations scored so far (text section 7)

| # | Expectation | Result |
|---|---|---|
| 1 | Walls, corridor, net peak, flip distance at under half the moments | WRONG: 55 % and 61 % |
| 3 | Fewer than one in twenty LATE | HELD: none |
| 5 | Of moments with walls, sold strike UNCOVERED at more than half | WRONG: about 34 % and 44 % |
| 6 | SENSEX fell more than NIFTY on 40 to 60 % of its late-put intervals | HELD: 12 of 26 |
| 2, 4, 7 | need part 2 or the candle readings | open |

Evidence files of this run (superseded by the second run): NIFTY `890dd298…b49941`, SENSEX `87392e0d…00cbe4`.
