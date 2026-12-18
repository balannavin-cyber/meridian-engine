# MERIDIAN TRADE — S2a: leave expiry day at 13:30, the 2 x stop unchanged (for freeze)

Engine lane, Fri 18 Dec 2026. Source: the consultant's ruling on S1, relayed by the operator 09:29 IST ("Next experiment:
S2a only"). EXPLORATORY: every week has been used before. No trading rule follows from it.

## 1. Question

With the existing stop kept exactly as it is, what changes if every position still open is closed at 13:30 on expiry
day instead of 14:30?

## 2. Positions and data (unchanged)

The 184 LIFE-1 positions and, apart from them, the PA-1b wall put spreads (23 NIFTY, 25 SENSEX), from the quotes stored
on 18 Dec by `run_s1.py --stage paths`. No database is read. No reserved index-day is in the files.

## 3. Arms

| Arm | Stop | Planned close |
|---|---|---|
| S0 | price to close at 2.00 x the credit, any 5-minute checkpoint | first checkpoint at or after 14:30 on expiry day |
| S2a | the same | first checkpoint at or after 13:30 on expiry day |

Convention as S1 (section 3 of its text): credit and price to close as quoted, the stop filled at the checkpoint's own
quotes plus one tick a leg, a checkpoint without a usable quote on both legs skipped. A stop that fires before the
planned close is kept as it is. Nothing else differs: entries, strikes, lots, costs, no re-entry.

## 4. Not in S2a

No pre-close rule for the nights, no other exit time, no other stop size, no market reading, no change to the legs, no
added positions.

## 5. Checks that decide the run's exit code

1. S0 equals the totals S1 printed on 18 Dec (NIFTY: puts +2,863, calls +20,238, wall +33,623; SENSEX: -48,994,
   -9,129, +3,621).
2. No position closed before 13:30 on expiry day differs between the arms.

## 6. Reported (per index; puts and calls apart; the wall cohort apart)

Each arm: total, mean, wins and rate, worst trade, worst expiry week, drawdown over the weeks, number of stops. The
change S2a less S0 for positions open at 13:30 on expiry day, split into stops S0 took after 13:30 (now avoided) and
planned closes moved an hour earlier (how many better, how many worse); by sessions left at entry; by expiry week, with
the total also shown without its biggest week. A ledger file with both arms for every position.

## 7. Expectations, written before the run (engine)

LIFE-1, with no stop, found 13:30 better than 14:30 by 23,411 on NIFTY and 28,021 on SENSEX. With the 2 x stop many of
the positions behind those figures are already closed before expiry afternoon.

1. S2a's total is at or above S0's in at least three of the four 0.30-delta index-sides.
2. On each index the gain of S2a over S0 (puts and calls together) is smaller than LIFE-1's figure above.

## 8. Limits

Thirteen weeks an index, overlapping positions, the indices share the weeks. One hour on thirteen expiry days an index
decides the whole difference. This test says nothing about overnight gaps.

## 9. Procedure note carried from S1

S1's results stage was run before the operator's "freeze" had been written. S1 stands as a reconciled exploratory
result and is not described as frozen before execution. S2a is not run until the operator writes "freeze" on this text.
