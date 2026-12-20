# MERIDIAN TRADE experiment register — addendum 69 (Sun 20 Dec 2026, 07:49 IST, read from the clock)

**PM-1 stage 1 frozen and its read authorised; built in two parts; part 1 written, not yet run.**

- Operator, 07:43 IST, on `meridian_trade_PM1_stage1_v0.5_FOR_FREEZE_2026-12-20.md`
  (sha256 `37d1c49f346dab78d889ef6f436286a45a09151b09eba4d2fc5e9384ecf5caf4`) and on the read of its section 6:
  "Freeze. Go ahead". Access register addendum 19 written before the run.

## Built in two parts (the engine's choice; the definition is unchanged)

| Part | What | Reads | Time |
|---|---|---|---|
| 1 — `run_pm1_stage1a.py` (this patch) | Section 4 B from the per-cycle history (flip distance, net peak and the net peak as centre, walls, corridor; gross pin absent), 4 C wall cover and the wall's move since entry, 4 E, 4 F candles | `gex_cycle_history`, `market_spot_snapshots` | minutes |
| 2 — not yet written | Section 4 A, V2 net against gross and concentration, open interest and implied volatility at the wall, skew, 4 D (the entry rules' answer), and the expected-move scaling of part 1's distances | the option chain at every moment and the rest of section 6's tables | several hours |

Each part writes its own evidence file with its own hash; stage 2 may use only the registered files. Neither part reads,
prints or stores anything that followed an observation. Part 1 records distances in per cent of the index; part 2 adds
them in expected moves. Until part 2 has run, stage 1 is **not complete** and stage 2 is not frozen.

## Readings of the frozen text where it leaves a choice (set before the run)

1. **The rule for time.** The paths took, for the checkpoint at T, the earliest run stamped in [T, T + 5 min). A Board
   row counts for T if its own five-minute point is T, T − 5, T − 10 or T − 15 (nearest first) and it was stored by
   T + 5 min. Rows present but none stored in time: LATE. None present: MISSING. Before the expiry's first row: BEFORE.
2. Net gamma sign and the top-strike share in part 1 are the **earlier stored figures** (per-cycle history), labelled
   so; the V2 figures and the agreement between the two come in part 2.
3. "The week's first run" for the net peak's drift: the first stored row of that expiry within six days of its expiry.
4. Wall cover has a fourth state, WALL PASSED, when the index is already beyond the wall on the position's side.
5. The index level at a moment, for candle distances, is the close of the last five-minute bar complete at T.
6. The last completed 75-minute candle may be the previous session's last one.
7. Section 4 E's other-index series takes the first snapshot of each five-minute bucket.

## Stamps

The times written at the head of register addenda 62 to 68, of access register addenda 17 and 18, and of the v0.5 stage 1
text were **estimated, not read from the clock**, and several run ahead of the operator's message they answer (the
frozen stage 1 text says 07:45; it was written before the freeze of 07:43). The order of events is as the operator's
message times give it. From this addendum the stamp is read from the clock. (Rule: a stamp is read, never recalled.)
