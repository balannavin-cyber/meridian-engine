# Experiment X1: put-wall premium harvesting. Freeze candidate

Engine lane, Sun 13 Dec 2026, 18:40 IST. Replay only. It replaces the study design of 12 Dec (`meridian_trade_H1_premium_harvesting_study_design_v0.1_2026-12-12.md`), which was too wide. Nothing runs on market data until the operator says "Freeze".

## 1. The one question

Does the Board's put wall make a better place to sell a protected put, early in the weekly cycle, than a fixed distance from spot?

## 2. The trade

One position per index per weekly expiry cycle. Put credit spread, 1 lot per leg, front expiry.

| | Rule |
|---|---|
| Entry day | The first trading day after the previous expiry of that index |
| Entry time | The 10:00 grid point (the first 45 minutes are not trusted). If any leg has no usable quote, the next grid point, up to 10:30; otherwise the cycle is skipped and counted |
| **Wall entry (W)** | Short put: the highest listed strike strictly below the Board's put wall. Long put: the listed strike nearest to 1 % of spot below the short. Taken only if spot is above the wall and a wall exists |
| **Control entry (C)** | Short put: the highest listed strike at or below spot x 0.99. Long put: by the same 1 % rule. Same day, same time |
| The wall read | `gex_cycle_history.put_wall_strike` for the front expiry, from the latest row stored (`created_at`) at or before the entry time. It is the wall as the Board had it then, not a recomputation |

## 3. Management (each decision uses only what was stored by that cycle)

| | Rule |
|---|---|
| **Hold (H)** | Close at the 15:00 grid point on expiry day |
| **Harvest (V)** | Close at the first cycle where the cost to close is half the credit received or less; otherwise as Hold |
| Risk exit, in both | Close at the first cycle where the cost to close is twice the credit received or more |
| Not in X1 | Adding, averaging, rolling, reversing to the call side, wall-move exits. Those are the next experiments |

Four results on the same cycles: W-H, W-V, C-H, C-V.

## 4. Prices, costs, missing data

- Open: sell the short at its bid, buy the long at its ask. Close: buy the short at its ask, sell the long at its bid. The mid is never a result.
- Shown under three assumptions: quoted prices; one tick (0.05) worse per leg each way; two ticks worse.
- Costs from the versioned tables, per order per leg. The NSE investor-protection charge is in dispute between two sources and is shown separately until checked against a contract note.
- A cycle where a leg has no usable quote: no action, counted. A position that cannot be closed at its exit cycle closes at the next cycle with usable quotes; if none before 15:25 on expiry day it is reported as "not closable" and counted apart. Nothing is filled or carried.
- Overnight: the position is carried. A gap shows at the next session's first usable cycle. The loss is capped by the long put.

## 5. What is reported

Per index and per result (W-H, W-V, C-H, C-V): number of cycles traded and skipped; credit; outcome in rupees per lot after costs and as a share of the maximum loss (strike width minus credit); worst point reached; day and time of exit; share ended by harvest, by risk exit, at expiry. Then the paired difference W minus C on the same cycles, and V minus H.

Also recorded for every position, for later experiments and not used by any rule here: the wall's distance from spot at entry, whether the wall moved during the cycle and when, the gamma regime and flip, the pin, days to expiry.

## 6. What it can and cannot say

- The wall history starts on about 6 Oct 2026. With reserved days excluded this is roughly seven or eight cycles per index. The exact count comes from the input read (section 7) and is written here before the freeze.
- That is too few to prove anything. X1 gives a first, indicative answer and a working multi-day ledger. Every rule above is fixed before the first run, which is the control against fitting; there is no held-out set at this size. The forward test is each new live week.
- Quotes are indicative. No depth, no fills, nothing between 5-minute points.
- A wall is a large open-interest level, not proven support.

## 7. Input read before the freeze (count-only; unreserved days)

One read of `gex_cycle_history` per index: per session day of each cycle, the number of cycles, how many carry a put wall, whether a wall was stored by 10:00, whether spot was above it, and the storage lag. No strike or price is printed.

## 8. Engineering

| Piece | State |
|---|---|
| Chain reading, same-run leg pricing, usable-quote rule, reserved-day refusal | Built and verified on 12 Dec |
| Multi-day position ledger with side prices and the three exit rules | To write (pure code, tests with deliberate defects, including one that reads a later cycle) |
| Cost calculation from the tables | To write |
| Runner over the cycles, wall read by storage time | To write |
| Independent recheck of a sample of positions | To write |

## 9. Rulings wanted

1. The word "Freeze" on sections 2 to 4, or changes to: entry time 10:00; control distance 1 %; spread width 1 %; harvest at half the credit; risk exit at twice the credit; close at 15:00 on expiry day.
2. This is a third active item. The operator's override of the two-item limit is needed, as for build 1.
