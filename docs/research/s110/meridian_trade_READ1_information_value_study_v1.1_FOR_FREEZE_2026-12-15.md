# MERIDIAN TRADE — READ-1 v1.1: does a MERIDIAN reading improve a trading decision? (for freeze)

**Written:** 15 Dec 2026, 21:23 IST (engine lane, S110). **Replaces:** the text of 21:09 IST the same day (kept; superseded). **Status:** not frozen. No build and no run until the operator freezes it. Replay on stored history only; used weeks are exploratory; no live trading follows; Q1-R reserved days untouched.

**Takes in:** the consultant's review of v1 (relayed 21:22 IST): his rulings on the five freeze questions and four corrections (paired-week eligibility; no absolute gate before the economic study; point-in-time classification and matched horizons; hypothesis-specific held-back coverage). Changes from v1 are marked **[v1.1]**.

**Order of work:** READ-1 comes before E1 to E4 of Strategy Architecture v1.4 and before any further put, call or hedge trigger. E1 to E3 stay as the price-only benchmarks. The read sheet of v1.4 section 3 is used as written.

## 1. The three questions, in order

1. What does MERIDIAN know at a decision moment? (stage 0)
2. Does that knowledge separate what the market does next, beyond a plain price measure and a plain volatility measure? (stage 1)
3. Does acting on it improve the result of a position after costs and gaps? (stage 2; its full text is frozen separately)

**[v1.1] Stage 1 is a screen, not an absolute gate.** Stage 2 runs for every reading stage 1 nominates, **and** for the three economically motivated tests named in section 8 whatever stage 1 shows. A reading may be worth money without moving the average of what the market does next.

## 2. Observations

| Item | Rule |
|---|---|
| Grid | every trading session, at 10:00, 11:30, 13:00 and 14:30 IST, whether or not any position would be held. The run used is the earliest stored run at or after the grid time, within 10 minutes; none means MISSING |
| **[v1.1] Decision time** | the latest stored-at time among all inputs the observation uses. Every outcome starts at the first spot point **after** the decision time, never at the nominal grid time |
| Unit of evidence | the index-week (one index, one weekly expiry cycle) |
| Explore window | 24 Aug to 26 Nov 2026 (used; 13 cycles per index) |
| Held-back window | 25 May to 21 Aug 2026, per hypothesis (section 6, check 4) |
| Order | NIFTY first. SENSEX positioning readings only after the derived tables for 16–19 Nov are rebuilt |
| Expiry day | observed and reported apart; not in the primary measures |
| Left out | every Q1-R reserved index-day; every range in `data_contamination_ranges` that names the index and the table; closed days |

## 3. Readings and their hypotheses

A reading uses only rows stored at or before the decision time. A missing, stale or contaminated input gives UNKNOWN; nothing is filled in. The directions are those frozen on 14 Dec, before any outcome was read. "FOR" means the read sheet's "for selling puts".

| # | Reading (v1.4 section 3.1) | States | Hypothesis | Outcome |
|---|---|---|---|---|
| H1 | V2 net gamma sign, 0.05 near-zero rule (A1.2) | positive / negative / UNKNOWN | movement is smaller after positive | size; downside tail |
| H2 | V2 dominance R, among positive readings | upper / lower half | movement is smaller in the upper half | size; downside tail |
| H3 | V2 net gamma sign | as H1 | a pullback is recovered more often after positive | reversal |
| H4 | Put OI with put IV (3.5) | FOR / AGAINST / UNKNOWN | the return is higher after FOR | direction |
| H5 | Futures price with OI, last completed session | FOR / AGAINST | the return is higher after FOR | direction |
| H6 | Annualised basis against the previous session | rising / falling | the return is higher after rising | direction |
| H7 | Put wall stable and below spot | FOR / AGAINST / UNKNOWN | the deepest fall is smaller after FOR | downside; downside tail |
| H8 | OI at the put-wall strike against one session earlier | higher / lower | the deepest fall is smaller after higher | downside |
| H9 | Spot inside the corridor | inside / outside | movement is smaller when inside | size |
| H10 | Front ATM IV against 5-session realised volatility | above / below | movement to expiry, as a share of the chain-implied move to expiry at the decision time, is smaller when IV is above | size against premium |
| H11 | VIX against the previous official close | lower / higher | the return is higher after lower | direction; overnight |
| H12 | V2 net gamma sign, 14:30 observation only | as H1 | the overnight gap is smaller after positive | overnight; gap tail |

**[v1.1] H2, the cut for R.** In the explore window the cut is the median of R over that window. This uses later observations to classify earlier ones and is labelled **retrospective** in every table. That median is then frozen as a number and applied unchanged to any other window. It is not a threshold a decision could have used at the time.

**[v1.1] H10, matched horizon.** The outcome runs from the decision time to 14:30 on expiry day and is divided by the front-expiry implied move read from the chain at the decision time: the same horizon on both sides. It is reported by sessions left.

**Recorded on every observation, described, not tested:** DEX flow and book; gross pin, its lead and distance from spot; max pain; put skew level and change; front against next-expiry IV; call-wall distance; 5-session return; both flip forms, labelled unqualified; breadth (UNAVAILABLE until V-BRD); tape (UNAVAILABLE). A direction for any of these needs a ruling before its first test.

## 4. Benchmarks

| Benchmark | Definition | States |
|---|---|---|
| Price-only | spot return over the last five completed sessions | up / down |
| Price-only, short | spot against the previous session's close | up / down |
| Volatility-only | 5-session realised volatility against a fixed cut | high / low |

**[v1.1]** The volatility cut is the explore-window median, labelled retrospective and frozen as a number for any other window, as for H2. A reading "adds to" a benchmark when its hypothesised direction still holds inside each state of that benchmark. Each benchmark is also tested alone on the same outcomes.

## 5. Outcomes (stage 1)

All from the 5-minute spot path, starting after the decision time. The unit is the **one-day implied move**: spot × (previous official VIX close ÷ 100) ÷ √252. It is a normalisation unit only; for SENSEX it is a NIFTY-derived proxy, not a measured SENSEX implied move. The pullback figure and the tail figures below are exploratory definitions, not trading triggers.

| Outcome | Definition | Horizons |
|---|---|---|
| Size | absolute return | 30 minutes; to the session close; to 10:00 of the next session (primary) |
| Direction | signed return | to the session close; to 10:00 of the next session (primary) |
| Downside | deepest fall below the starting spot | to the session close; to 10:00 of the next session (primary) |
| **[v1.1] Downside tail** | share of observations followed by a fall of 1.5 units or more | to 10:00 of the next session |
| Overnight | absolute change from the session close to 09:20 of the next session (14:30 observation) | one |
| **[v1.1] Gap tail** | share of 14:30 observations followed by an overnight change of 1 unit or more, either way | one |
| Reversal | only at a pullback observation: spot at least 0.5 units below the previous session's close. By 10:00 of the next session: RECOVERED (regained half of that fall or more), CONTINUED (fell a further half or more), else NEITHER; the first to happen decides | one |

**[v1.1] By observation time.** A 14:30 observation has far less of the session left than a 10:00 one. Every outcome that ends at the session close is reported separately for each of the four grid times and is never pooled across them. The primary horizons end at 10:00 of the next session, a full session-and-night ahead from every grid time; they too are shown by grid time beside the pooled figure.

## 6. Stage 0: counts only, before any outcome is read

1. **[v1.1] State counts, three ways.** Per reading and window: index-weeks containing each state; index-weeks containing **both** states; index-weeks containing neither or fewer than four valid observations. Also observations per state, UNKNOWN and MISSING.
2. **Known at the time.** For V2: the input rows of each run were stored by the decision time (A1.3). For walls: the row's stored-at time. The spread between grid time and decision time is printed.
3. **Rebuilt against live.** Every rebuilt quantity (DEX, volatility readings, pin) matches its live view on one free day.
4. **[v1.1] Held-back coverage, per hypothesis.**

| Readings | 25 May to 21 Aug |
|---|---|
| V2 gamma (H1, H2, H3, H12) | potentially usable; "historically reconstructed" |
| Walls and corridor (H7, H8, H9) | only after the approved reconstruction passes its parity checks. The P1 walls test already compared day highs and lows with walls (n = 85, NIFTY); any overlap is labelled **previously explored**, never independent confirmation |
| Put OI with put IV, IV against realised (H4, H10) | not available before 24 Aug |
| Futures OI, basis (H5, H6) | not available before 1 Sep |
| VIX and spot (H11, benchmarks, the unit) | potentially usable, subject to source checks |

   A read of the registers and research records confirms, per hypothesis, whether its outcome was already examined on that window. Fresh weeks after the Q1-R look remain the strongest later confirmation.
5. **Spans.** First and last date of each input.

**[v1.1] Stage 0's output is one row per hypothesis:** inputs available (yes, no, from when); weeks with each state, with both, with neither; the comparison stage 1 will make (paired within week, across weeks only, or none); held-back standing (independent, previously explored, or not available). That table is recorded in the register before stage 1 runs.

## 7. Stage 1: measures and what counts

- **[v1.1] Paired comparison (primary).** Per index-week containing both states: the difference in mean outcome between the two states. Used when at least 7 weeks contain both. The measure is the number of those weeks with the hypothesised sign, with the pooled difference in units beside it.
- **[v1.1] Across-week contrast (always reported).** The mean outcome over weeks in one state against weeks in the other. It is marked in every table as open to differences in market regime between the weeks. Where fewer than 7 weeks contain both states it is the only comparison, it is descriptive, and it cannot nominate.
- **Nominated:** the paired count reaches the smallest number whose one-sided binomial chance, under independent and equally likely signs, is 0.05 or less (10 of 13; 10 of 12; 9 of 11; 9 of 10; 8 of 9; 7 of 7 or 8), and the direction holds inside each state of all three benchmarks in the pooled figures.
- **[v1.1] What the bar is.** A descriptive nomination bar. It is not a statement of statistical significance and it is not a 5 % rate for the study: twelve correlated hypotheses are examined, and weeks are not fully independent.
- **Adds nothing:** the paired count is within one of half the weeks. **Between the two:** undecided.
- **Confirmation:** a nominated reading is run once, unchanged, on the held-back window only where stage 0 marks it independent. Same bar.
- A nomination is a lead. Only a confirmation is a finding, and only about movement.

No figure is moved after an outcome is read. A bar that turns out to be badly set is recorded as badly set and is not loosened.

## 8. Stage 2 (named here; full text frozen separately)

**[v1.1] Three economic tests that run whatever stage 1 shows:**

| Id | Question | Reading |
|---|---|---|
| EC-1 Volatility compensation | Is a defined-risk premium sale better paid, after costs, when IV stands above realised volatility? | H10 |
| EC-2 Downside tail | Does the reading mark the small set of large falls, so that closing or not adding avoids them, even if the average is unchanged? | H1, H2, H7 |
| EC-3 Overnight carry | Is carrying an open spread overnight worse after the reading's adverse state? | H11, H12 |

For these and for every nominated reading: at the decision moments already held (entries; points where a put spread reached 1.5 × its credit; harvest points) and at the grid observations, the result of hold, close, reduce, opposite 0.30-delta spread, and flat, on the same path, with executable quotes and charges, by state of the reading, against the same actions without it. Quote-backed weeks only. Campaign result, worst loss and overnight exposure are reported together. No further test is added to this list after stage 1 is read without a ruling.

## 9. What READ-1 cannot say

It cannot validate a trading rule. It can remove readings, nominate a few, confirm a movement relation on one held-back window where that window is independent, and describe three economic questions on 13 quote-backed weeks. It says nothing about dealer positions as such; V2 carries its stated limits.

## 10. Build

A read-sheet module of pure functions (one per reading, inputs passed in, UNKNOWN on any gap); an observation builder that carries the decision time; an outcome builder; a stage-0 runner and a stage-1 runner. Tests by cells and mutants, including one that fails if a reading uses a row stored after the decision time, and one that fails if an outcome starts at or before it. Box rules as standing.

## 11. For the freeze

The consultant approves the grid, the unit, the pullback definition and the held-back window (conditionally), and amends the bar as in section 7. Operator: the word to freeze. On it the engine builds and runs stage 0 only.
