# MERIDIAN TRADE — Strategy Architecture v1 (DRAFT, two pages)

**Written:** Mon 14 Dec 2026, 00:10 IST (engine lane, S110). **Status:** draft for the operator's ruling. Nothing here is built or run.
**Why:** operator, 14 Dec: a 1 % distance makes sense early in the cycle, not with one session left. Consultant, same night: start from the market state, let the structure and strike follow it, manage the week as one campaign; pause the standalone experiments; write this page first.
**Limits kept:** replay on stored history only; every run registered before it starts; used weeks are exploratory; no live trading follows; Q1-R reserved days untouched.

## 1. The chain of decisions

Market state → structure → strike → size and entry → management → accounting. Each step is a small, named rule with a version. A campaign is one index and one weekly expiry, from the session after the previous expiry to the close-out.

Time in the cycle is counted in **sessions left to expiry**, never by weekday name: the NIFTY cycle runs Wednesday to Tuesday and the SENSEX cycle Friday to Thursday, so "Monday" means one session left for NIFTY and three for SENSEX.

## 2. Market state: what is used, and from when it exists in store

| Read | Stored source | History usable for replay |
|---|---|---|
| Gamma sign, flip against spot | `gamma_metrics` | from 24 Aug 2026 |
| Put wall, call wall, pin leader | `gex_cycle_history`; recomputable from `gex_strike_snapshots` | from 5 Oct 2026; from 25 May 2026 if recomputed |
| Wall stability (changes over the last N stored rows) | same | same |
| IV level, skew, front against back | `option_chain_snapshots` (IV per strike, per expiry) | from 24 Aug 2026 |
| Expected move to expiry (ATM straddle ÷ 0.798) | `option_chain_snapshots` quotes | from 24 Aug 2026 |
| Delta per strike | `option_chain_snapshots` vendor delta; a missing delta is a gap, never zero | from 24 Aug 2026 |
| Tape label at the wall | tape tables | live from 30 Nov 2026 only |
| Futures OI | end-of-day from 1 Sep 2026; per minute from 30 Nov 2026 | end-of-day only |

Consequence, stated plainly: **tape cannot take part in the replay.** Almost all of its days are after 27 Nov and mostly reserved. In v1 it is recorded as "absent" and joins when unreserved days exist. Futures OI joins as a daily read only. Every read is taken as known at the decision time (stored-at time at or before the cycle), as in X1.

## 3. State to structure (v1: four outcomes, no more)

| State | Definition to be ruled (section 7) | Candidate structure |
|---|---|---|
| A. Supported | spot above flip, positive gamma, put wall below spot and stable | put credit spread |
| B. Unsupported | spot above flip but negative gamma, or put wall falling | no short puts: flat (a debit structure is a later version) |
| C. Contained | positive gamma, spot between two stable walls, near the pin | iron condor, shorts outside the walls |
| D. None of these | — | flat |

These are hypotheses, not validated signals. A call credit spread for a bearish state is left out of v1 until A to C have been run.

## 4. Strike, entry and size

- **Strike is chosen from a ladder, not fixed.** At the decision cycle, list the candidate short strikes with credit, delta, distance from spot, distance in expected moves, and position against the wall. Three selection methods are compared: by distance, by delta, by the wall.
- **A minimum credit applies to every method.** No position opens if the credit is below a floor stated as a share of maximum loss. This is the direct answer to the thin-premium problem late in the cycle.
- **Entry can be on any session of the cycle**, and the method must say what it does with four, three, two and one sessions left.
- **Size:** one lot per position in v1; at most two positions open per index.

## 5. Management: one campaign, six actions

Open, add, harvest, hedge, exit, reverse. At each 5-minute cycle the ledger records the position, the state of section 2, and which action fired and why. Harvest frees risk; what is done next with that freed risk is part of the same campaign result. Exits on quoted prices at the cycle after the trigger, as in X3.

## 6. Accounting

Per campaign: credit taken, maximum loss, margin (December snapshot, labelled an approximation, until the margin lane delivers), worst and best point reached, premium harvested, cost of protection, charges from the versioned tables, final result, sessions in the market.

## 7. The first study, and what needs a ruling

**One comparative grid, registered before it runs:** for each index and each weekly cycle in the unreserved history, a put credit spread opened at each of four entry points (4, 3, 2, 1 sessions left), with the short strike chosen three ways (distance, delta, wall), each with and without the state filter of section 3, held to the planned close with the existing 2x risk exit. Width stays 1 % of spot so that only the short strike varies. It reuses the X1 ledger, pricing and charges; the new code is the ladder, the delta and expected-move reads, and the state classifier.

It answers three questions at once: where in the cycle the premium pays for the risk; whether delta or the wall chooses better than a fixed distance at matched credit; whether the MERIDIAN state filter removes the losing weeks.

Honest size of the evidence: about 13 weekly cycles per index from late August, 7 and 6 with wall history unless the walls are recomputed from the per-strike snapshots back to May. Entries in one week are not independent of each other.

**Rulings needed from the operator:**

1. The grid values. Engine's proposal, fixed before any run and not taken from results: distances 0.5 %, 1 %, 1.5 %; deltas 0.10, 0.15, 0.20; wall = first strike below the put wall; minimum credit 10 % of maximum loss.
2. "Stable wall": engine's proposal, the wall strike unchanged over the last 6 stored rows (30 minutes).
3. "Near the pin" for state C: within one expected move for the remaining sessions.
4. Whether to recompute walls back to 25 May 2026 to lengthen the wall history (a separate, registered build).
5. Whether state C (the condor) is in the first study or follows it.

## 8. Not in v1

Ratio, calendar, butterfly and broken-wing structures; staged adds beyond two positions; any optimiser; portfolio margin; tape-conditioned rules; anything on a reserved day.
