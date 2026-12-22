<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-22_addendum111.md (not yet in git; rides in the next engine patch) -->

# MERIDIAN TRADE experiment register — addendum 111 (Tue 22 Dec 2026, 06:17 IST, read from the clock)

**The file-only reading of the corrected atlas (registered in addendum 110, section 6): run. It changes the engine's reading of walls. Discovery; candidates only.**

Run by the operator on the box at 06:14 IST (box clock 00:44 UTC), from `runtime/read2/READ2-S2-atlas-v2.json` only. No database. The whole script ran; all three sections printed.

## 1. Walls, like against like

For each wall reach, the expected value is the share among ordinary strikes of the same index, the same side and the same number of strikes beyond the day's first reached strike. "Ended here" means no further strike was reached from that side that day (reaches are counted to 14:10).

| Wall | Reaches | Ended here: observed | Expected | Beyond at 15:10: observed | Expected |
|---|---|---|---|---|---|
| Largest put OI strike, from above | 39 | **20** | 11.1 | 26 | 22.0 |
| Board put wall, from above | 15 | 7 | 3.9 | 11 | 8.4 |
| Largest call OI strike, from below | 32 | 14 | 9.2 | 15 | 17.6 |
| Board call wall, from below | 24 | 7 | 7.0 | 16 | 13.4 |

Put OI strike by steps (wall against ordinary): 0 steps 43 % of 7 against 30 %; 1 step 50 % of 14 against 30 %; 2 steps 33 % of 3 against 31 %; 3 steps 50 % of 4 against 29 %; 4 or more 75 % of 8 against 28 %.

A rough count of how often chance alone gives "ended here" this high (from the printed bucket shares, reaches taken as independent, 200,000 draws in the sandbox): put OI strike about 1 in 1,000; call OI strike about 1 in 45; Board put wall about 1 in 27; Board call wall about 1 in 2. "Beyond at 15:10" for the put OI strike: about 1 in 14.

**Reading.** On the put side the fall stopped extending at the wall about twice as often as at an ordinary strike equally far into the move (20 of 39 against 11 expected). It did not turn back: the index closed below the wall strike on 26 of 39, a little more than expected. So the move stalls at or just under the wall. The call side is weaker and its two definitions disagree (14 against 9.2; 7 against 7.0).

**This corrects addendum 110, section 1**, which said that on these thirteen weeks a wall is not shown to stop the index. Closer: **a put-side wall is shown to cap how far a fall extends; no wall is shown to turn the index back.**

## 2. Pin and gamma peak

| | Reaches | Median time of reach | Near at 15:10, reached before 12:00 | Reached from 12:00 |
|---|---|---|---|---|
| Board pin | 37 | 10:16 | 43 % of 30 | 71 % of 7 |
| Gamma peak strike | 46 | 10:16 | 57 % of 37 | 56 % of 9 |
| Ordinary strikes | 1,060 | 10:10 | 32 % of 805 | 45 % of 255 |

They are reached at the same time of day as ordinary strikes, so the time of reach does not explain the result, and the share is higher in both parts of the day. The candidate of addendum 110 stands.

## 3. Candidate C (a stretched day continues)

| Cell | NIFTY halves | SENSEX halves | Shuffles as strong | In the first atlas |
|---|---|---|---|---|
| Distance from the open against continuation to the close | +0.24 +0.28 | +0.11 +0.35 | 4 | 0 |
| The same against continuation over 60 minutes | +0.14 +0.17 | +0.06 +0.15 | 15 | 1 |
| Range so far against continuation to the close | +0.32 +0.23 | +0.07 +0.22 | 15 | 0 |
| VIX since the open against continuation to the close | +0.09 +0.20 | +0.12 +0.18 | 6 | 1 |
| VIX against the previous close against continuation to the close | +0.11 +0.18 | +0.11 +0.18 | 6 | 2 |

Still positive in all four quarters, but weaker than reported in addendum 108. The only change is that one session moved from the first half to the second (the halves are now taken over each reading's own sessions). A result that moves this much on one session is fragile. C stays a candidate, a weaker one.

## 4. One picture, offered as a reading and not a finding

The largest open-interest and gamma strikes behave like places the index is drawn to and stays at, not like barriers it bounces off: once the pin or gamma peak is touched the close is near it more often; a fall stops extending at the put wall more often and the close is at or just under it; nothing shows the index being thrown back.

For a seller this would mean: a sold strike at the wall sits where the index tends to end up; a sold strike one or more strikes beyond it is where the stop in extension helps (no further strike reached on 51 % of put-wall reaches against 28 % expected); the pin is a centre. On record and pointing the same way, though not a clean comparison because the weeks differ: put spreads placed below the Board's put wall made +33,623 on 23 (NIFTY) and +3,621 on 25 (SENSEX) against +2,863 and -48,994 on 46 for the 0.30-delta ones (addendum 31).

## 5. Limits

This is the third way the same thirteen weeks have been cut on walls. 39 put-wall reaches on 35 index-days. The largest open-interest strike is often a round number, and this reading cannot tell the two apart. "Ended here" is counted to 14:10; what happened to the next strike after 14:10 is not in it. The rough chance counts treat reaches as independent and take the expected shares as exact.

## 6. Expectations (addendum 110, section 6), scored

| # | Expectation | Outcome |
|---|---|---|
| 1 | "Ended here" observed within 3 of expected for the largest call and put OI strikes | **Wrong on both:** 14 against 9.2; 20 against 11.1 |
| 2 | Pin and gamma peak reached earlier than ordinary strikes; "near" higher in both parts of the day | Earlier: **wrong** (10:16 against 10:10). Higher in both parts: held |
| 3 | Distance from the open against continuation to the close: stable, 0 to 3 shuffles | Stable; **wrong narrowly** on the count (4) |
