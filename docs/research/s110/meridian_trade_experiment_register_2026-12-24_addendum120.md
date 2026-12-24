<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-24_addendum120.md -->

# MERIDIAN TRADE experiment register, addendum 120 (Thu 24 Dec 2026, 13:54 IST, read from the clock)

**ET-1, the entry-time map: registered, built and tested. Not frozen, not run. Also: the operator's two questions of 12:03 IST and the engine's answers, and one command run by mistake that did nothing.**

## 1. The operator's questions

Operator, 12:03 IST: "The point I want ro you to think through, why are we stuck to 10am, why not 9:55 or 10:35 or any other time. On another note, how do we find cheaper hedges?"

**On 10:00.** The engine's answer: there is no good reason. 10:00 was the one fixed time in the first replay's rules (13 Dec) and stayed because the stored files held one entry a day; since CHAIN-STORE any checkpoint is open. Three things follow: (a) it is not known how far any arm's total moves when only the clock moves, so arms that differ by 10,000 to 20,000 rupees have been ranked without that figure; (b) the clock is a stand-in for what is known by then (the first 45 minutes at 10:00, the first 75 at 10:30); (c) the trigger should be a state of the market, not a time.

**On cheaper hedges.** From the record: the bought leg, 1 % beyond the sold strike, costs 31 % (NIFTY) and 34 % (SENSEX) of the premium collected and covers 33 % and 26 % of the sold leg's loss when it loses (addendum 54); before an overnight stop it covered 30 % at most and in half those cases had itself lost money (addendum 35). Within the day the stop protects; across a night the hedge is the only defence, and a quarter of stops came at a session's first checkpoint. So the hedge has two jobs that can each be bought more cheaply: a wing further out, all week, for margin; a wing two strikes away, at the close, only when the index is within 0.5 % of the sold strike (addendum 38: about Rs 150 to 175 on a quiet night; the worst book night cut from -9,199 to -2,931; beyond 1.5 % from the strike no put night was stopped, addendum 35). A third route is next week's option as the wing; for index derivatives the offset across expiries is not given on the expiry day of the expiring contract (SEBI master circular of 30 Dec 2024, clause 1.2.7, as restated in SEBI's circular of 5 Feb 2026). Proposed: a hedge map that prices each candidate on every position already on file (cost on the winners, cover on the losers and on the nights, margin from the margin lane). **Not built yet; it follows ET-1.**

## 2. ET-1

The definition is `meridian_trade_ET1_entry_time_map_v0.1_FOR_FREEZE_2026-12-24.md`, sha256 `b0337c83437dfa2cc3385fc3fd4d609e94b1697523c636c40914bb70ab67a601`. The script refuses to run on any other text. It becomes a frozen test only by the operator's word, before the run.

| Field | Entry |
|---|---|
| Kind | Exploratory; a map, not a test of a rule. The thirteen used weeks. File only: the chain store and the stored paths. No database, no reserved day |
| What is done | The stored positions' own 0.30-delta spread sold at every stored checkpoint from 09:20 to 15:00 (69 a day), every session before expiry day, both sides; each sale stands alone, managed as MP-1's ONE-H50 position. About 6,300 sales an index |
| Read | By the clock, each start time against the 10:00 sale of the same day and side; the place of 10:00 among the 69 start times; by half hour; by what the index had done at the sale (moved since the open, back from the day's and the week's extreme, first 45 and 75 minutes, previous close, sessions left) |
| Unit | The day. Every group shows its days beside its sales |
| Self-checks | Thirteen weeks on file; the map's sale at each stored position's own entry is that stored position, to the rupee; hours; every checkpoint and side counted; none sold twice |
| Fixed before any result | The hours, the bands, the states, eight expectations |
| Code | `run_et1.py` (`ET1-v1`), `tests/test_et1.py`. It reuses MP-1PM's spread rule and position management unchanged |
| Test | `ET1 PASS (3/3 cells; mutants caught 67/67)` on Python 3.10 and 3.13, in the sandbox |
| Cost on the box | About ten minutes of processor time at low priority, files only; the test takes about as long |
| Status | **Not frozen. Not run.** |

## 3. A command run by mistake

At 13:20 IST the operator ran the MP-1PM start command again from a new terminal, in the SSM agent's folder. The log path did not exist there, so the shell refused the redirect and nothing started. MP-1PM's log and ledgers of 11:37 are untouched (addendum 119 stands). Nothing was due at 13:00.

## 4. Still open from addendum 119

The book built from what held on both indices, and the copy of the year 1 Apr 2025 to 30 Mar 2026 on which to test it: proposed, awaiting the operator's word.
