# MERIDIAN TRADE — READ-1: does a MERIDIAN reading improve a trading decision? (for freeze)

**Written:** 15 Dec 2026, 21:09 IST (engine lane, S110). **Status:** not frozen. No build and no run until the operator freezes it. Replay on stored history only; used weeks are exploratory; no live trading follows; Q1-R reserved days untouched.

**Source:** the audit in register addendum 11 (no decision so far was made on a read of positioning); the consultant's READ-1 proposal (15 Dec); the engine's four changes (register addendum 12); the operator's word "Adopt. Proceed" (15 Dec 21:09 IST, ruling S110-15-8).

**Order of work changed by this text:** READ-1 comes before E1 to E4 of Strategy Architecture v1.4 and before any further management rule. E1 to E3 stay as the price-only benchmarks. The read sheet of v1.4 section 3 is unchanged and is used here as written.

## 1. The three questions, in order

1. What does MERIDIAN know at a decision moment? (stage 0)
2. Does that knowledge separate what the market does next, beyond a plain price measure and a plain volatility measure? (stage 1)
3. Does acting on it improve the result of a position after costs and gaps? (stage 2, only for readings that pass stage 1; its text is written and frozen separately)

## 2. Observations

| Item | Rule |
|---|---|
| Grid | every trading session, at 10:00, 11:30, 13:00 and 14:30 IST, whether or not any position would be held. The run used is the earliest stored run at or after the grid time, within 10 minutes; none means the observation is MISSING |
| Unit of evidence | the index-week (one index, one weekly expiry cycle). Four observations a day are not four trials |
| Explore window | 24 Aug to 26 Nov 2026 (used; 13 cycles per index) |
| Held-back window | 25 May to 21 Aug 2026, subject to stage 0 check 4 |
| Order | NIFTY first. SENSEX positioning readings only after the derived tables for 16–19 Nov are rebuilt |
| Expiry day | observed and reported apart; not in the primary measures |
| Left out | every Q1-R reserved index-day; every range in `data_contamination_ranges` that names the index and the table; closed days |

## 3. Readings and their hypotheses

A reading uses only rows stored at or before the observation time. A missing, stale or contaminated input gives UNKNOWN; nothing is filled in. The directions are those frozen on 14 Dec, before any outcome was read. "FOR" means the read sheet's "for selling puts".

| # | Reading (v1.4 section 3.1) | States | Hypothesis, fixed here | Outcome it is tested on |
|---|---|---|---|---|
| H1 | V2 net gamma sign, with the 0.05 near-zero rule (A1.2) | positive / negative / UNKNOWN | movement is smaller after positive than after negative | size |
| H2 | V2 dominance R, among positive readings | upper half / lower half of R within the window | movement is smaller in the upper half | size |
| H3 | V2 net gamma sign | as H1 | a pullback is recovered more often after positive | reversal |
| H4 | Put OI with put IV (3.5) | FOR / AGAINST / UNKNOWN | the return is higher after FOR | direction |
| H5 | Futures price with OI, last completed session | FOR / AGAINST | the return is higher after FOR | direction |
| H6 | Annualised basis against the previous session | rising / falling | the return is higher after rising | direction |
| H7 | Put wall stable and below spot | FOR / AGAINST / UNKNOWN | the deepest fall is smaller after FOR | downside |
| H8 | OI at the put-wall strike against one session earlier | higher / lower | the deepest fall is smaller after higher | downside |
| H9 | Spot inside the corridor | inside / outside | movement is smaller when inside | size |
| H10 | Front ATM IV against 5-session realised volatility | above / below | movement, as a share of the chain-implied move, is smaller when IV is above | size against premium |
| H11 | VIX against the previous official close | lower / higher | the return is higher after lower | direction |
| H12 | V2 net gamma sign, 14:30 observation only | as H1 | the overnight gap is smaller after positive | overnight |

**Recorded on every observation, described, not tested:** DEX flow and book; gross pin, its lead and distance from spot; max pain; put skew level and change; front against next-expiry IV; call-wall distance; 5-session return; both flip forms, labelled unqualified; breadth (UNAVAILABLE until V-BRD); tape (UNAVAILABLE). A direction for any of these needs a ruling before its first test.

## 4. Benchmarks

| Benchmark | Definition | States |
|---|---|---|
| Price-only | spot return over the last five completed sessions | up / down |
| Price-only, short | spot against the previous session's close | up / down |
| Volatility-only | 5-session realised volatility, against its median in the window | high / low |

A reading "adds to" a benchmark when its hypothesised direction still holds inside each state of that benchmark. Each benchmark is also tested alone on the same outcomes, so the reading is compared with what price and volatility give without it.

## 5. Outcomes (stage 1)

All from the 5-minute spot path. The unit is the **one-day implied move**: spot × (previous official VIX close ÷ 100) ÷ √252. It is one figure per day, available in both windows; it is NIFTY's volatility index and serves SENSEX as a common unit only.

| Outcome | Definition | Horizons |
|---|---|---|
| Size | absolute return | 30 minutes; to the session close (primary); to 14:30 on expiry day |
| Direction | signed return | to the session close; to 10:00 of the next session (primary) |
| Downside | deepest fall below the observation spot | to the session close; to 10:00 of the next session (primary) |
| Overnight | absolute change from the 14:30 observation's session close to 09:20 of the next session | one |
| Reversal | only at a **pullback observation**: spot at least 0.5 units below the previous session's close. By 10:00 of the next session: RECOVERED (regained half of that fall or more), CONTINUED (fell a further half or more), else NEITHER. First of the two to happen decides | one |

## 6. Stage 0: counts only, before any outcome is read

1. **State counts.** Per reading and window: how many observations and how many index-weeks fall in each state, and how many are UNKNOWN or MISSING. A reading is **testable** in a window only if each of its two states occurs in at least 6 index-weeks. A reading that fails is set aside as untestable, not as failed.
2. **Known at the time.** For V2: that the input rows of each run used were stored by the observation time (A1.3). For walls: the row's stored-at time.
3. **Rebuilt against live.** Every rebuilt quantity (DEX, volatility readings, pin) matches its live view on one free day.
4. **Prior use of the held-back window.** A read of the registers and research records for any earlier study that read market outcomes against these readings between 25 May and 21 Aug 2026. Known so far: the guard study read arithmetic only; the flip study compared the stored flip with the gamma sign, June to September; the P1 walls test compared day highs and lows with walls (n = 85, NIFTY); the expiry lane read expiry days to 30 Nov for its own questions. If a reading's hypothesis was already examined on that window, it has no held-back confirmation and is labelled so.
5. **Spans.** The first and last date of each input (VIX closes, spot path, futures OI from 1 Sep, walls from 5 Oct or from 25 May if the approved rebuild is done, chain quotes).

Stage 0's output is the list of tests that will run, with their windows. That list is recorded in the register before stage 1 runs.

## 7. Stage 1: measures and what counts

- **Per index-week:** the mean outcome in each state of the reading. A week counts only if both states occur in it.
- **Primary measure:** the number of counting weeks in which the difference has the hypothesised sign, with the pooled difference in units beside it.
- **Nominated:** the count reaches the smallest number whose one-sided binomial chance under "no information" is 0.05 or less (10 of 13; 10 of 12; 9 of 11; 9 of 10; 8 of 9; 7 of 7 or 8; fewer than 7 weeks cannot nominate), **and** the direction holds inside each state of all three benchmarks in the pooled figures.
- **Adds nothing:** the count is within one of half the weeks. Reported as such.
- **Between the two:** reported as undecided.
- **Confirmation:** a nominated reading is run once, unchanged, on the held-back window where its inputs exist there. Same bar. Readings whose inputs start on 24 Aug or later cannot be confirmed this way and wait for new weeks.
- With up to 12 tests at 0.05, about one false nomination in two runs of this study is expected by chance. A nomination is a lead. Only a confirmation is a finding, and only for movement, not for money.

No threshold is moved after an outcome is read. A bar that turns out to be badly set is recorded as badly set and is not loosened.

## 8. Stage 2 (outline only; frozen separately)

For each confirmed or nominated reading: at the decision moments already held (entries; points where a put spread reached 1.5 × its credit; harvest points) and at the grid observations, the result of hold, close, reduce, opposite 0.30-delta spread, and flat, on the same path, with executable quotes and charges, by state of the reading, against the same actions without it. Quote-backed weeks only. Campaign result, worst loss and overnight exposure are reported together.

## 9. What READ-1 cannot say

It cannot validate a trading rule. Stage 1 can remove readings, nominate a few, and confirm a movement relation on one held-back window of about 12 weeks. It says nothing about dealer positions as such; V2 carries its stated limits (within 5 % of spot; in session; a stopgap; "historically reconstructed" before its live writer).

## 10. Build

A read-sheet module of pure functions (one per reading, inputs passed in, UNKNOWN on any gap); an observation builder; an outcome builder; a stage-0 runner and a stage-1 runner. Tests by cells and mutants, including one that fails if a reading uses a row stored after the observation time. Box rules as standing (memory cap; no heavy job 08:30–15:55 IST on trading days).

## 11. For the operator's ruling at freeze

1. The grid times (10:00, 11:30, 13:00, 14:30).
2. The unit (one-day implied move from the previous VIX close).
3. The pullback definition and its 0.5 figure.
4. The bar for "nominated", and the six-week rule for "testable".
5. The held-back window, subject to stage 0 check 4.
6. The word to freeze.
