# MERIDIAN TRADE experiment register — addendum 75 (Sun 20 Dec 2026, 19:28 IST, read from the clock)

**PM-1 stage 1: the rule of addendum 74 was wrong and is withdrawn. The frozen text's own rule stands. Measured, not guessed.**

## 1. The reruns under addendum 74's rule (18:35 to about 19:20 IST, box on the merge of PR #91; both exit 0)

Part 2a: OK / LATE NIFTY 98 / 159, SENSEX 78 / 146 — unchanged from the first run (98 / 160, 78 / 148). Part 1: Board
readings LATE where there had been none (NIFTY P25: 14 of 68). Evidence files of these reruns are **not registered**:
part 1 NIFTY `0a6df91b…310ee`, SENSEX `9d7620c1…31d55`; part 2a NIFTY `105c2678…6cae1`, SENSEX `1186ac96…5404b`.

The engine's account in addendum 74 (the valuation run fires late in its window) was a second wrong guess, not a
measurement. Had it been true, measuring from the run's own stamp would have rescued the late readings. It did not.

## 2. What was measured (19:26 IST; counts of runs by minutes between a row's stamp and its storing)

| Input | Stored after its stamp |
|---|---|
| Option chain (quotes), 14 Oct | under 1 minute: 150 of 150 runs, each index |
| Gamma by strike, 14 Oct | 5 minutes: 74 of 74, each index |
| Gamma metrics and VIX, 14 Oct | 5 minutes: 74 of 74, each index |
| Per-cycle history, 5 Oct to 26 Nov | NIFTY: under 2 minutes 1,898, 5 to 6 minutes 947, later 14. SENSEX: under 3 minutes 1,903, 5 to 6 minutes 941, later 14 |
| Futures basis, 14 Oct | under 1 minute: 144 of 144, each index |

So the position's value at a checkpoint is known within a minute, while the gamma figures built from the same run
are stored about five minutes later (one day measured for those two inputs). At the moment the value is known, the
Board's gamma reading is one run old.

## 3. The rule, as the frozen text has it

"The latest stored run at or before the moment's checkpoint whose rows were all stored by that checkpoint's time; step
back one at a time, at most three; otherwise LATE." Built as: stored by T + 5 minutes; T, then T − 5, T − 10, T − 15.

- Part 1: `run_pm1_stage1a.py` v1.4 is v1.2's rule again (test 6 cells, 21 planted faults). Its result of addendum 72
  is expected to be reproduced; the rerun's hashes are the ones to register.
- Part 2a: `run_pm1_stage1b.py` v1.2 now takes the step back it lacked: the ENTRY-1 code is pointed at T, then at each
  earlier run, and the newest reading wholly stored by T + 5 minutes is taken, with its age (test 4 cells, 17 planted
  faults). The engine's first reading of the first run (no step back was the fault) was the right one.
- Operator's word on returning to this rule: asked for with this addendum.

## 4. For the fix lane

Gamma figures reach the database five minutes after the quotes they are built from. Whether that is the design (the
gamma cycle runs one step behind the chain capture) or a delay is not established. It bears on what the live Board
shows at any moment.
