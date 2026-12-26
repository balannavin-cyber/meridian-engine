<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/ (export owed at the engine's close) -->

# MERIDIAN TRADE experiment register, addendum 34: S2a ruling logged; S2b discovery registered

Engine lane, Fri 18 Dec 2026, written 11:21 IST, before the first run of the study below.

## 1. Ruling on S2a (consultant's, relayed by the operator at 11:18 IST)

- S2a is accepted as a reconciled exploratory result; the freeze before the run is on record.
- 13:30 is carried as the **provisional** expiry-day close in later exploratory work. The 14:30 arm (S0) is kept beside it as the comparator. 13:30 is not described as validated.
- Next: S2b **discovery only**. No overnight threshold, no new stop schedule, no rolling rule and no hedge-retention strategy yet. The engine returns the case evidence and the smallest defensible S2b experiment for review before anything is frozen or run.

The operator relayed this ruling; his own word on adopting 13:30 as the provisional close is taken from that relay and is confirmed or changed by him at any time.

## 2. Registered: S2B-CASES (discovery)

| Field | Entry |
|---|---|
| ID | S110_S2B_CASES |
| Mode | Discovery. It describes; it tests no rule. Used weeks; one position gives several nights, so nights are not independent. |
| Question | On each night a spread was carried, how did it stand at that session's close, what would closing it there have cost, and what did carrying it go on to make? How do the nights that ended in a stop at the next open differ, at the close, from the nights that stood the same and came through? |
| Positions | The 184 LIFE-1 positions and, apart, the wall put spreads (23 NIFTY, 25 SENSEX) |
| Data | The quotes stored on 18 Dec by `run_s1.py --stage paths`. No database. No reserved index-day is in the files. |
| Management | As S2a's provisional arm: the 2 x stop at any 5-minute checkpoint, planned close at 13:30 on expiry day. The 14:30 arm is computed beside it. |
| Night | One position on one session before expiry day on which it is still open after 15:25 |
| At the close | The last checkpoint at or before 15:25 with usable quotes on both legs |
| Facts at the close | Price to close over credit; net of the spread; sold leg and bought leg apart, and the bought leg's cover; what is left to earn (price to close) and what is still at risk (width less price to close); spot's distance to each strike; sessions left; the day's move and the move since entry, signed against the position |
| Outcomes (later facts) | The next session's first usable checkpoint, the gap, whether the stop fired there and by how much it was overrun; what the position went on to make |
| Economics | "Close now": the whole spread closed at that close, at its quotes plus one tick a leg, after costs, against "carried" |
| Bands | Written in the code before any night was read. Price to close over credit: under 0.50, 0.50 to 0.75, 0.75 to 1.00, 1.00 to 1.25, 1.25 to 1.50, 1.50 and over. Spot to sold strike: past it, 0 to 0.5 %, 0.5 to 1.0 %, 1.0 to 1.5 %, 1.5 to 2.5 %, 2.5 % and over. They sort the nights for reading; none is a threshold. |
| Checks that decide the exit code | Both arms equal their recorded totals (S1 for 14:30, addendum 33 for 13:30) |
| Code | `run_s2b_cases.py`, `tests/test_s2b_cases.py` (6 cells, 6 planted defects, including the prefix check of rule 0a) |

## 3. Not in this stage, and why

- **Implied volatility and MERIDIAN readings at each close** (gamma regime, walls, pin, flow, futures OI). They are not in the stored quote files and need a database read, which is not run in market hours. Stage 2, after 15:55 IST, registered separately before it runs. It reads only what was stored at or before each close.
- Any rule. None is proposed until the operator and consultant have seen the cases.

## 4. Expectations, written before the run (engine)

1. Most nights that end in a stop at the next open stood **behind** at the close before (price to close above the credit). If many stood ahead, the gaps are surprises and the close tells little.
2. Among nights that stood the same at the close, more came through than were stopped at the open. If so, closing every such night costs more than it saves, and the close-state alone will not be enough; the market readings of stage 2 would have to carry the decision.
3. The bought leg covers a larger share of the sold leg's loss on calls than on puts, as LIFE-1 found.
