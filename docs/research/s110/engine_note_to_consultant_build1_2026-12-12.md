# Engine to consultant: build 1 of MERIDIAN TRADE has started

12 Dec 2026, evening. Self-contained; no other file is needed to answer.

## What was decided today (operator)

1. The build-1 plan is approved (`claude/meridian_trade_build1_plan_v0.1_2026-12-12.md`).
2. Work starts now. The operator overrode the "at most two active increments" limit for this build.
3. Costs, taxes and exchange charges must be configurable, never constants.
4. Lot sizes are NIFTY 65 and SENSEX 20 today, and must be configurable.
5. The operator names the instruments to follow.

## What build 1 is

SC-3 (Premium Evolution) and the Fixed-Leg Premium Data Contract, both frozen this morning, turned into: a pure rule module; an append-only record table; a replay over unreserved days; then a live emitter that is off by default. Six stages; each ends on pasted evidence.

## What exists now (stage 1)

A pure module (no clock, no database, no network) that folds one 5-minute cycle at a time into one row, plus a test file of 16 checks and 27 deliberate defects, every one of which is caught, including one that reads a later cycle for an earlier one. It has passed only in the engine's sandbox; it has not yet run on the operator's PC or the production box. Nothing is wired to the live system.

## Four readings of the frozen text we need you to confirm or correct

| # | Our reading | Why it matters |
|---|---|---|
| I-1 | "The last emitted record with a valid price on every leg" means the last **event** (Detected, Developing, Changed, After-gap). A cycle that has a valid price but no resolvable change is stored as a plain mark and does **not** become the reference. | If every valid cycle became the reference, a premium drifting by less than one spread each cycle would never register, however far it went. |
| I-2 | One situation = one instrument in one session. The next session starts a new situation with a new price anchor. | Overnight gaps never appear as a "move". |
| I-3 | All legs of an instrument share one expiry in v1. A calendar spread is refused. | Each expiry is a separate chain run here; pricing legs from two runs would break the same-run rule. |
| I-4 | Net mid = sum over legs of sign × lots × mid; the instrument's spread = sum over legs of lots × (ask − bid). | This is the figure the movement test compares. |

## Two questions

1. **Sides.** The frozen text says a short opens at the bid and closes at the ask (and the reverse for a long). Stage 1 stores bid and ask for every leg but shows only the mid, marked "indicative, hypothetical". Is that acceptable for the first replay, with the side-priced figure added when costs are added? Or must the side-priced figure be in the record from the first row?
2. **Costs.** We plan two versioned tables (lot sizes keyed by the first expiry they apply to; charges keyed by item, exchange and valid-from date), each row carrying its source and the time it was read. Charges read today from the broker's page: brokerage ₹20 per order; STT 0.15 % on the sell side on premium; exchange charge 0.03553 % (NSE) and 0.0325 % (BSE) on premium; SEBI ₹10 per crore; stamp 0.003 % on the buy side; GST 18 % on brokerage, SEBI and exchange charges. Margins are not recorded (they change daily). Is anything missing for an honest "after costs" line on a hypothetical option position?

One fact to check on your side if you can: a broker notice says the SENSEX lot goes from 20 to 25 for January 2027 expiries. We have not seen the exchange circular.

## Prediction written before the replay (stage 3)

For front-expiry structures on unreserved days, the share of cycles with no usable price will be 0.4 to 0.6 %. This comes from this morning's coverage read (99.4 to 99.6 % complete marks). If the replay is outside that band, we report it as a miss, not adjust the band.
