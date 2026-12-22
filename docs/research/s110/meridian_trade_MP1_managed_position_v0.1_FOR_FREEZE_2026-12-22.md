<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_MP1_managed_position_v0.1_FOR_FREEZE_2026-12-22.md -->

# MP-1: the baseline's positions, held as a position is held. v0.1 FOR FREEZE

Engine lane, Tue 22 Dec 2026. Asked for by the operator at 06:36 IST ("go managed"). **Not frozen until the operator writes "freeze". Built and tested; not run.**

**Exploratory.** The thirteen used weeks, the same 184 stored positions. It reads files only: the stored quote paths (`runtime/s1/S1-paths-<INDEX>.json`) and the margin lane's margin by day. No database, no reserved day. It authorises no trade and changes no existing rule or result.

## 1. Why

The baseline opened a put spread and a call spread at 10:00 with 4, 3, 2 and 1 sessions left on one expiry, and held every one to 13:30 on expiry day unless the price to close reached twice the credit. Up to four pairs were open together, and a position was carried night after night with nothing checked but that stop. Operator, 21 Dec: "You would carry day 1 trade because it was not stopped out??? Without chcking what ... premium maybe left in this. What a gamma move could have done the this position???" And, the same evening: at any point the book holds at most two positions, one from either side.

## 2. Question

Run as a position is held (one a side at a time, premium taken when it is earned, a check before each night), what do the same thirteen weeks give, and against how much margin?

## 3. The arms

Every arm uses the stored 0.30-delta positions as they are (strikes, 10:00 entries, one lot, quotes, costs). Every arm keeps the 2 x stop and the 13:30 close on expiry day.

| Arm | Rule |
|---|---|
| STACK | The baseline as it was. The reference: it must reproduce the recorded totals |
| ONE | One position a side at a time. A day's 10:00 position is opened only if that side holds nothing |
| ONE-H50 | ONE, and a position is closed when its price to close is at or under 50 % of its credit |
| ONE-H75 | ONE, closed when the price to close is at or under 25 % of its credit (75 % earned) |
| ONE-R | ONE, with carry check 1 at the close of every session before expiry day |
| ONE-H50-T | ONE-H50, with carry check 2 |
| ONE-R-T | ONE, with both checks |

**One at a time.** Per index, expiry and side, in entry order. A position is opened only if the one before it was closed strictly before its own entry checkpoint. The put side and the call side are separate; so are expiries. A side emptied by a harvest, a stop or a carry check is refilled at the next day's 10:00 entry, at that day's stored strikes. Nothing is opened on expiry day.

**Order of tests at a 5-minute checkpoint,** as in the existing ledger: the 2 x stop; the harvest; a close called by an earlier carry check; the planned close.

## 4. The carry checks

Made at the first checkpoint from 15:10 to 15:20 that has usable quotes on both legs, on every session before expiry day. One check a session. A position that fails is closed at the **next** checkpoint with usable quotes: the check is seen, then acted on.

| Term | Definition |
|---|---|
| Premium left | The price to close, as quoted |
| A day's move | The sold leg's own implied volatility times the square root of 1/252, as a share of the index |
| Loss on it | The spread's modelled price with the index moved that far against the position, less its modelled price now. Black 1976, each leg at its own volatility from its own mid, the forward taken as the index, time to 15:30 on expiry day, volatilities unchanged |
| R | Premium left divided by that loss |

- **Check 1, little left for the risk:** R under 0.20. A one-day move of that size against the position happens about one day in six. Holding breaks even when the premium left is about a fifth of the loss on it; below that the night is not paid for.
- **Check 2, threatened on a day that went against it:** the sold strike is within half a day's move of the index, and the index has moved against the position by half a day's move or more since the day's first stored point (the entry, on the entry day).
- **Where the model cannot be formed** (a leg's volatility has no solution): a position whose price to close is at or above its credit is not carried, under any of the three arms.

The figures 0.20, one half and one half are fixed here, before any result. Section 6 shows what other lines would have met, as description.

## 5. Margin

Each position's own exchange margin at the start of each day it is held, from the margin lane's stored history, added up over the positions open that day. That is an upper figure: positions held together need less (about 16 % less for a put and call pair). Entry day and exit day both count.

## 6. What is reported

Per index, and for both together:

1. **The answer:** for each arm, rupees after costs; positions, wins, and how each ended; the worst expiry week and the largest fall from a peak; peak margin, mean margin on days in the market; rupees for each lakh of margin for one day.
2. Puts and calls apart.
3. By expiry week, with the week's peak margin for STACK and for ONE-R-T.
4. What the refills did: first positions of a week against positions opened after a harvest, after a stop, after a carry check.
5. The carry checks, described on ONE's positions (which no check closes): closes checked; for check 2, and for check 1 by R (under 0.10, 0.10 to 0.20, 0.20 to 0.40, 0.40 and over): how many, the premium left, the loss on a day's move, and what holding on from that close added.
6. Where the strike sits, puts only: the 0.30-delta spread against the spread sold below the Board's put wall, at the entries that have both, position by position, under three managements. The wall spreads have no margin history; rupees only.

## 7. Checks the run makes on itself

STACK's totals by side equal the record (NIFTY puts 1,854, calls 25,781; SENSEX puts -46,670, calls -1,823: register addendum 33). Every position under the base rules equals the recorded arm's own result. No arm that holds one at a time ever holds two positions of a side. 92 positions an index. Every held day has a margin figure. If any fails, the run says its tables are not to be used.

## 8. Expectations, written before any figure

1. STACK reproduces the record: NIFTY +27,635, SENSEX -48,492.
2. Peak margin of every one-at-a-time arm is under 2.0 lakh on each index; STACK's is above 5 lakh.
3. ONE makes less than STACK on NIFTY and loses less than STACK on SENSEX.
4. ONE-H50 does better than ONE on SENSEX and worse than ONE on NIFTY (holding on after half the credit added money on NIFTY and cost it on SENSEX: PM-1 stage 0).
5. SENSEX puts lose money in every arm.
6. Positions opened after a stop lose money in total on SENSEX.
7. Check 2 fires at fewer than one close in ten, and holding on from those closes lost money in total on both indices.
8. Below the wall beats 0.30 delta at the same entries on NIFTY under each management.
9. On rupees for each lakh of margin per day, the best one-at-a-time arm beats STACK on both indices.

## 9. Limits

Thirteen used weeks; about 26 index-weeks of independent information; the arms were written by people who know how these weeks went. A refill uses the next day's stored 10:00 strikes: there is no same-day re-entry and no choice of strike. The carry model takes the forward as the index and the contract's stop as 15:30. The two indices share market weeks. A better arm here is a reason to run it on unused weeks, and nothing more.
