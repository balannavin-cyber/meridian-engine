# MERIDIAN TRADE build 1, stage 3: replay result

Engine lane. Stamp read from the clock: 2026-12-12 18:53 IST. Run by the operator on the production box at 13:20 UTC, code `0740b34`, Python 3.10.12. Figures below are computed from the pasted output, not typed from memory.

## 1. What was run

`replay_situations.py` over five days free for both indices (19, 20, 23, 25, 26 Nov 2026), NIFTY and SENSEX, two instruments each, picked from the 09:20 run by the rule fixed in the file (G-3): a long call at the strike nearest spot (SINGLE), and a call spread 1 % above spot (SPREAD). All front expiry. Three of the ten index-days are expiry days (SENSEX 19 and 26 Nov, NIFTY 23 Nov). Read-only; nothing written to the database. The reserved-day control (NIFTY 14 Dec) was refused before any read.

## 2. Integrity checks

| Check | Result |
|---|---|
| Cycles per instrument-day, 09:20 to 15:35 | 76 on all 20 |
| Cycles with no chain run | 0 of 1,520 |
| Cycles with an unusable quote on any leg | 0 of 1,520 |
| Two runs in one grid point | 0 |
| A run written before its grid point | 0 |
| Same rows on a second fold | 20 of 20 |
| Last row | Resolved on all 20 |

81 runs per index-day against 78 grid points: three runs fall outside 09:15 to 15:40 and are not used.

## 3. The prediction: a miss

Written before the run: for the long call, 0.4 to 0.6 % of cycles with a run would have no usable quote. Observed: 0 of 760. Under 0.4 % the chance of seeing none in 760 is 0.048; under 0.6 % it is 0.010. So this is a miss on the low side: the at-the-money call at these times was better covered than the band said. The band is not moved. Likely reason, not shown: the band came from a morning read over whole structures across the full session of three months, and these are two liquid shapes on five days.

No prediction was made for the spread. Observed: 0 of 760.

## 4. The finding: the movement rule fires almost every cycle

Counts over the 750 cycles after the anchor, per shape (10 instrument-days each):

| Shape | Developing | Changed | Quiet (mark) | Events share | Changed share of events | Quiet share, lowest to highest day |
|---|---|---|---|---|---|---|
| SINGLE (at-the-money call) | 404 | 319 | 27 | 96.4 % | 44.1 % | 1.3 % to 9.3 % |
| SPREAD (1 % out call spread) | 222 | 219 | 309 | 58.8 % | 49.7 % | 12.0 % to 69.3 % |

What this says:

- For the at-the-money call, the frozen movement test (a move larger than the wider spread) is passed on 96 of every 100 cycles, and the direction reverses on 44 of every 100 events. The state label is close to a coin toss repeated every five minutes. It reports the fact correctly and tells the operator almost nothing.
- For the spread the rule separates quiet from moving cycles, but half of the events are reversals.
- The module is doing what the frozen text says. The tests, the second fold and the zero-gap counts support that this is the rule's behaviour on real data, not a defect in the code. That last sentence is an inference: no hand check of individual rows against the chain has been done yet.

What this does not say: nothing about whether any instrument was worth holding. No price, premium level or profit figure was read or reported.

## 5. Question for the operator and the consultant

The rule is frozen and the engine will not tune it. Three ways forward, for a ruling:

1. Keep the rule as frozen and accept that for liquid single options the state is nearly always "moving"; rely on "change since the anchor" (already stored on every row) for the picture.
2. Amend the frozen text so that the reference is the price anchor, or the last change of direction, not the last event; a move then has to be larger than one spread from a fixed point, not from five minutes ago. This needs a new version of SC-3 and a new replay.
3. Amend the threshold itself (for example a multiple of the spread, or a share of premium). Any such number must be derived before the next replay, not fitted to this one.

The engine's view: option 2 is closest to what the contract is for (how a named position has evolved since it was named), and it needs no new number. It is still a change to a frozen text and is the operator's call.

## 6. State of build 1

| Stage | State |
|---|---|
| 1 Pure module and tests | Closed (PR #41) |
| 2 Database objects, lot sizes, charges | Closed; service_role default grants removed by file 1b |
| 3 Replay | Run; integrity clean; prediction missed low; movement-rule finding open for ruling |
| 4 Live emitter, off by default | Not started; should wait for the ruling in section 5 |
| 5 Five sessions of monitoring | Not started |
| 6 Board page | Not started; separately approved |

Carried to the session-close register: (a) new objects must revoke `service_role` by name and the scratch rehearsal must carry the platform's default grants; (b) the box runs Python 3.10, so patches are also run on the oldest interpreter available before delivery; (c) `.gitignore` `_*.py` swallows package markers.
