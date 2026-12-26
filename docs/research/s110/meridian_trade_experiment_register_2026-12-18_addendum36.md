<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/ (export owed at the engine's close) -->

# MERIDIAN TRADE experiment register, addendum 36: ruling on S2B-CASES logged; stage 2 registered

Engine lane, Fri 18 Dec 2026, written 15:11 IST, before the first run of the study below.

## 1. Relayed by the operator at 15:05 IST

**Consultant's ruling.** S2B-CASES stage 1 is accepted. Proceed with stage 2 discovery on these conditions: all position-nights, not only the failures; position and expiry-week identities kept so that repeated nights are not read as independent; only point-in-time readings with verified timestamps, expiry alignment and data-quality flags; price movement, implied volatility, breadth, gamma structure, open interest and hedge effectiveness looked at together, with modelled positioning never treated as observed trading; show whether readings tell a threatened position that recovers from one that deteriorates; no S2b exit threshold chosen or run yet; correct the date-column label. Keep the 2 x stop and the provisional 13:30 close as baselines. The ₹68,927 of stage 1 is hindsight-selected and is not a strategy result; any S2b rule is replayed in sequence, closing each position once. Also: tell a position that reached its sold strike by a rapid adverse move from one that has sat near it for several sessions.

**The operator's own idea** (his words, to the consultant): "IN this situation, i would as a trader, buy just an overnight protection (buy another/or move currenr hedge much closer maybe even 2 strikes lower)" and "Except at the close of the day before expiry, losing position may lose further and the closer buy leg will lose a lot in the first hour of the expiry day, (if market remains in 100 pt range)". He asked for an independent evaluation.

**Consultant's view of it.** Worth exploring. Look at moving the existing hedge closer before adding a second hedge, with closing the whole spread as the comparator; treat the night before expiry apart; run the comparison on nights that recovered as well as nights that were stopped; show the combined exposure of all open positions; no hedge rule frozen.

## 2. Registered: S2B-STAGE2 (discovery)

| Field | Entry |
|---|---|
| ID | S110_S2B_STAGE2 |
| Mode | Discovery. No rule, no threshold. Used weeks. |
| Positions and nights | The same as stage 1 (184 LIFE-1 positions and the wall puts; 406 nights). The run fails unless the positions match the stored quotes one for one and every night's close checkpoint is the same in both files. |
| Database read | One read per index, out of market hours, by `run_s2b_stage2.py --stage read`. Weeks end before the first reserved Q1-R day of each index (`refuse_reserved` is called); no reserved index-day is read, so no access-register entry is made. |
| Decision time | The close checkpoint: the last 5-minute checkpoint at or before 15:25 with usable quotes on both legs |
| Readings | READ-1's functions (`run_read1_stage0.observe`), formed at 15:15 from the first run at or after 15:15: net gamma sign (V2), put OI with IV, futures build of the prior day, basis change, put wall state, wall corridor, implied against realised, VIX change, level against the previous close. A reading whose last input was stored after 15:25 is LATE and not used. A day with a registered data defect is LEFT OUT. |
| From the chain at the close | At-the-money implied volatility against the session's first run and against the previous close; own delta of the sold leg, the bought leg and the nearer strike (the bought leg's responsiveness) |
| From the stored spot path | The day's move and the last two hours' move against the position; the number of earlier closes at which the position already stood near its sold strike (rapid arrival against lingering) |
| Not included | Breadth: no point-in-time breadth reading has been built for these weeks. Intraday futures OI and since-open flow: not stored for these weeks. Stated as gaps, not filled. |
| The nearer strike | The second listed strike beyond the sold strike, away from spot, if it lies inside the spread |
| Actions at the close | CLOSE (zero by definition), HOLD, ROLL (bought leg sold, nearer strike bought), ADD (nearer strike bought, bought leg kept). Executable quotes, one tick of slippage on each leg traded at the close, exchange charges not included (the same for every action). |
| Valued at | The next session's first usable checkpoint, and that session's end (last checkpoint at or before 15:25; on expiry day the first at or after 13:30) |
| Reported | Per index and group. Readings against outcome for the nights near the sold strike and for all nights, with nights, positions and weeks counted in every cell. The four actions for nights that were then stopped and nights that came through, the night before expiry apart. The whole book on its worst nights. |
| Code | `run_s2b_stage2.py`, `tests/test_s2b_stage2.py` (8 cells, 6 planted defects, including the prefix check). Patch sha256 `2C8A7B99BCAA4F1866332B1DB057A2636212AB9B3AACD1FDACB73F762E9ED7D4`. |

"Near the sold strike" is stage 1's band (within 0.5 % or past it). It sorts the nights for reading. It is not a threshold and was learned from stage 1, which is said wherever it is used.

## 3. Engine's independent view of the overnight-hedge idea, before the run

- The idea is sound in principle. Stage 1 showed the bought leg covering at most 30 % of the sold leg's loss on the evenings before a stop. A leg two strikes away responds sooner.
- ROLL and ADD are different trades. ROLL narrows the spread: it lowers the worst case and costs the price difference. ADD buys a second option: it costs more and, past the nearer strike, turns the position into a net buyer of the move.
- The operator's caution about the night before expiry is the main risk. A near-the-money option with one session left is mostly time value, and it loses that quickly in a quiet morning.
- The fair test is the cost on the nights when nothing happened, which is most nights.

## 4. Expectations, written before the run (engine)

1. On nights near the sold strike that were then stopped, ROLL and ADD end better than HOLD at the next open on both indices.
2. On nights near the sold strike that came through, ROLL and ADD end worse than HOLD, and the loss is larger on the night before expiry than on earlier nights, per night.
3. Over all near-strike put nights together, ROLL ends at or above HOLD at the next session's end; over all near-strike call nights it ends below HOLD.
4. No single reading separates the near-strike nights that were stopped from those that came through on both indices. If one does on both, it is the candidate for the S2b proposal.
5. Positions that arrived at the strike that day (no earlier near close) are stopped more often than positions that had already sat near it.
