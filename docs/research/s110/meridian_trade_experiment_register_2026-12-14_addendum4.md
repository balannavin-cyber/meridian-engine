# MERIDIAN TRADE — experiment register, addendum 4 (PA-1b: protect the loser, keep the winner)

**Written:** Mon 14 Dec 2026, 08:42 IST (engine lane, S110). Follows addendum 3. **Registered before its first run and before any timeline was read.**
**Asked by:** the operator, 14 Dec ("IF the 2 rich days 1 was a big loss day, what might the parameters be that might have helped us to hedge to reduce losses an ride the winning day"), with the consultant's note (PA-1b; three outputs; rules registered before the replay; not a repeat of the wall-only exit).
**Rule accepted by the operator:** 14 Dec 08:34 IST ("accepted"), as proposed by the engine at 08:33. The consultant has not yet reviewed the rule text.

## 1. Why the rule is fixed first

The outcome of both rich cases is already known (PA-1a). A rule written after reading their timelines would fit those two weeks and mean nothing. The four signs below come from the read sheet frozen on 14 Dec 07:18 IST, not from either case.

## 2. Rule PROTECT-1

Each sign is evaluated at every 5-minute cycle from that cycle's own run and the previous session only.

| Sign | On when | Unknown when |
|---|---|---|
| W1 | spot is at or below the wall strike the position was entered against | no wall was known at entry |
| W2 | put OI at that same strike is lower than at the same grid time one session earlier | no wall; either reading missing |
| W3 | V2 net gamma is negative and R = \|net\| ÷ sum of \|strike net\| is 0.05 or more (strikes inside the 5 % band) | R below 0.05; no V2 row for the run |
| W4 | put OI is up and put IV is up against the previous session's last cycle. OI: summed over the put strikes below the current spot that are listed in both runs. IV: own implied volatility of the listed put nearest 2 % below the current forward, at that same strike in both runs | no earlier run; no forward; either IV cannot be solved |

An unknown sign is not on and never raises the count.

**Trigger:** at least **2 of 4** on two consecutive cycles that have a run; the second carries the signal; the action is taken at the next cycle with usable quotes. Sensitivity, reported and not chosen between: 1 of 4, 3 of 4.

## 3. Positions and policies

**Positions:** every PA-1 entry point (4, 3, 2, 1 sessions left) of every weekly cycle; two strike methods, WALL and DELTA-0.30; one lot; width 1 % of spot; entry at the PA-1 decision run; planned close 14:30 on expiry day; one tick of slippage per leg each way; charges from the versioned table. Entries inside one week overlap and are not independent.

| Policy | Management |
|---|---|
| BASE | hold; risk exit at twice the credit |
| HARVEST | close at half the credit (reference) |
| DEF-EXIT | BASE, and close after the trigger |
| DEF-HEDGE | BASE, and buy one extra lot of the long put at the cycle after the trigger; sold when the spread closes; its two orders charged. The spread itself is managed exactly as BASE |
| STATE-EXIT | harvest at half the credit only on a cycle with at least one sign on; close after the trigger |
| STATE-HEDGE | the same harvest gate; the hedge in place of the close |
| DEF-EXIT-k1, DEF-EXIT-k3 | sensitivity |

## 4. Reported

Per index, method and policy: number of positions; total and worst result after charges; wins; times the trigger fired; fired on positions the baseline closed in profit (false alarms by outcome); fired on baseline losers; loss avoided on baseline losers; profit given up on baseline winners. Per sign: share of held cycles on, and unknown. One line per position. Cycle-by-cycle timelines, as description only, for the wall entries of NIFTY 7 and 8 Oct and SENSEX 13 and 18 Nov 2026.

## 5. Code and conditions

| Field | Entry |
|---|---|
| Code | `run_pa1b_protect.py` `PA1B-v1`; `merdian_compute/situations/protect.py` rule `PROTECT-1`; gated harvest added to `harvest.py`. Patch `s110_pa1b.patch`, sha256 `1ffd9062dd1964b428aa4d9773b45aa134d0e23c1c1a0f245815eb10535dc5a5` |
| Tests | `tests/test_pa1b_protect.py` 17 cells, 15 mutants; `tests/test_situations_harvest.py` 13 cells, 24 mutants; pass on the engine's machine (Python 3.13, 3.11; syntax checked for 3.10) |
| V2 gamma | **Historically reconstructed** (rule `v2-1.2-gss`), joined to the chain run by run id; labelled so in every output (amendment A1.3) |
| Reserved days | None. Cycle list ends before 27 Nov (NIFTY) and 1 Dec (SENSEX) |
| Box | Read-only; under `ulimit -v 700000`. It reads every row of each cycle day, so it is a replay: **after 15:55 IST on a trading day** |

## 6. Known limits, stated before the run

1. Tape did not exist on these dates. Futures OI is not used (one reading a day).
2. W1 and W2 are unknown for every position entered before a wall was stored (before 5 Oct 2026), so those positions can trigger only on W3 with W4.
3. Near expiry a far put trades at or near the minimum tick, and its implied volatility rises for that reason alone. W4 may therefore come on late in a cycle without any change in demand. The share of cycles with each sign on is reported so this can be seen.
4. The four signs are not independent: a falling market tends to bring W1, W3 and W4 together.
5. The hedge is an overlay: it does not change when the spread's own risk exit fires.
6. All weeks are used history. Results are leads to confirm on new weeks; no rule is adopted from them, and the trigger is not re-cut afterwards.

## 7. Stated before the run (expectations, not measurements)

1. DEF-EXIT fires on fewer than half of the positions (the wall-only exit X3 fired on 19 of 29).
2. On the NIFTY wall entry of 7 Oct the trigger comes before the baseline's risk exit.
3. On the SENSEX wall entry of 13 Nov the trigger does not fire at 2 of 4.
4. DEF-HEDGE loses money in total against BASE (hedges bought after a warning cost more than they return), and DEF-EXIT gives up more profit on baseline winners than it saves on baseline losers.

Each is reported as met or not met.
