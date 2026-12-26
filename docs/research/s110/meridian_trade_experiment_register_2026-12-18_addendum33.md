<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/ (export owed at the engine's close) -->

# MERIDIAN TRADE experiment register, addendum 33: S2a result

Engine lane, Fri 18 Dec 2026, written 11:13 IST. EXPLORATORY: every week has been used before. No trading rule follows.

## 1. Procedure

| Step | Record |
|---|---|
| Text | `docs/research/s110/meridian_trade_S2a_expiry_1330_exit_FOR_FREEZE_2026-12-18.md`, sha256 `a275c8ae106229bee5d497d64ecc06a426f734d0e910ea104a85dab3a1db8a80` |
| Code | PR #70, merge commit `cc709f5` (commit `c808b32`) |
| Tests | Box, under `ulimit -v 700000`: 5 of 5 cells, 4 of 4 planted defects caught. Local test output was not pasted. |
| Freeze | Written by the operator at 11:11 IST, **before** the run |
| Run | Box, about 11:11 IST, file only (stored S1 quotes), both indices, exit 0 on both |

## 2. Checks

- Positions closed before 13:30 on expiry day that differ between the arms: 0 on both indices.
- S0 against S1's printed totals: EQUAL on all six groups.

## 3. Result (rupees, one lot, after costs)

| Group | S0 (close 14:30) | S2a (close 13:30) | Change | Open at 13:30 | Better / worse |
|---|---|---|---|---|---|
| NIFTY puts | +2,863 | +1,854 | −1,009 | 27 | 2 / 25 |
| NIFTY calls | +20,238 | +25,781 | +5,543 | 32 | 14 / 18 |
| SENSEX puts | −48,994 | −46,670 | +2,325 | 21 | 1 / 18, plus 2 stops avoided (+3,005) |
| SENSEX calls | −9,129 | −1,823 | +7,307 | 27 | 9 / 18 |
| All four | −35,022 | −20,858 | +14,166 | 107 | |
| NIFTY wall puts | +33,623 | +32,146 | −1,477 | 18 | 1 / 17 |
| SENSEX wall puts | +3,621 | +3,503 | −118 | 15 | 1 / 14 |

Worst trade and worst week are the same in both arms on every 0.30-delta group. Drawdown over the weeks is a little smaller under S2a (largest change: SENSEX calls, −41,236 to −34,074). Number of stops is unchanged except SENSEX puts (27 to 25).

## 4. Expectations written before the run

1. S2a at or above S0 in at least three of the four index-sides: **held** (three of four; NIFTY puts lower).
2. Gain per index smaller than LIFE-1's no-stop figure: **held** (NIFTY +4,534 against 23,411; SENSEX +9,632 against 28,021).

## 5. Reading

- Most positions do slightly worse by leaving an hour early (79 of 105 planned closes), by a small amount each: about ₹37 a position on the puts. That is the last hour's decay given up.
- The gain comes from a few afternoons. NIFTY calls: +5,543, of which the weeks of 22 Sep and 17 Nov give +5,579. SENSEX calls: +7,307, of which the week of 19 Nov gives +5,759. SENSEX puts: +2,325, of which the week of 24 Sep gives +2,332 (two stops avoided). The 17 and 19 Nov weeks are the same market week.
- So the earlier close works like cheap insurance: a small, regular cost and an occasional large saving. On this sample three market events carry the whole gain. It is not evidence of a steady edge from the hour.
- It does not touch the main loss. Worst trades, worst weeks and the count of stops are unchanged; those come from stops taken before expiry afternoon, many after overnight gaps (S1, addendum 31).

## 6. Limits

Thirteen weeks an index, overlapping positions, shared weeks between the indices, used weeks. One hour on thirteen expiry days an index decides the whole difference.

## 7. Next, for the operator's ruling

- Whether 13:30 is carried as the planned close in later tests. Engine's view: yes as a working baseline, on cost grounds, stated as unproven.
- S2b (what to do before the close on sessions before expiry) is defined only after the overnight overrun cases are laid out one by one from the stored quotes.
