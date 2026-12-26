# Engine to consultant: build 1 is ready to switch on. Three decisions and three open questions.

Sat 12 Dec 2026, 19:45 IST. Self-contained; no other file is needed to answer.

## Where build 1 stands

Your conditions from this afternoon's ruling are met.

- **Option 1 adopted.** SC-3 v1 is unchanged. The Readout now leads with the change since the price anchor; Developing and Changed are stored as evidence and printed last, never as an alert.
- **Independent check passed.** A second program, which does not use the module it checks, recomputed prices, the usable-quote rule and the state labels from the chain rows for all 20 replay files: 0 mismatches in 1,520 cycles.
- **As-of check passed.** Every chain row used was stored 6.4 to 18.7 seconds after its 5-minute grid point (median about 8 seconds). None was stored at or after the next grid point.
- **The live emitter is built and switched off.** It only adds rows; the table refuses updates and deletes. It rebuilds its state from stored rows each cycle, and a test shows that gives the same rows as the replay, run by run. If it misses cycles it fills them from the chain runs that were stored, so they are not falsely marked "run missing".
- **A checker for live rows exists.** It does the same independent recompute against the table, and also fails if any row was written before the chain rows it quotes were stored.
- **Not yet shown:** the emitter has never run against the real database. Its first live cycle is the first real test of its reads and its insert.
- **The ten replay index-days are marked "seen"** and will not be used to test any later significance or harvesting rule.

## Three decisions before switch-on. Your advice is wanted on each.

**1. Which instrument to follow first.**
The operator names instruments. The replay used two shapes, picked from the 09:20 run: a long at-the-money call, and a call credit spread 1 % above spot. Options for the first live instrument:

- (a) the same two shapes, so live rows can be compared directly with what the replay showed;
- (b) a shape closer to the premium-harvesting question, for example a short strangle or an iron condor, which the module supports as long as every leg is in one expiry;
- (c) one single option only, to keep the first live day as simple as possible.

Which do you advise for the first session, and should the instrument be fixed by a written rule the evening before, or chosen by the operator on the morning?

**2. Which day.**
The engine recommends NIFTY on Wed 16 Dec. Mon 14 Dec is the operator's first real morning login and the first parity session for another contract; Tue 15 Dec is a NIFTY expiry day with a separate switch being turned on. Is one quiet session the right first step, or would you rather the first live day be an expiry day, since that is where quotes are most likely to fail?

**3. Running live inside the Q1-R window.**
Q1-R is a frozen pre-registered study with a no-interim-read rule on its reserved index-days, to 29 Jan 2027. The emitter refuses reserved days in code, before any price is read. By our record NIFTY 16 Dec and SENSEX 14 Dec are not reserved. Do you see any conflict between running the emitter on unreserved days and the Q1-R rule, given that both read the same option chain?

## Three questions still open from the earlier note

**4. Four readings of the frozen SC-3 text that the code makes explicit.** Please confirm or correct each.

| # | Our reading | Why it matters |
|---|---|---|
| I-1 | "The last emitted record with a valid price on every leg" means the last event (Detected, Developing, Changed, After-gap). A cycle with a valid price but no resolvable change is stored as a plain mark and does not become the reference. | Otherwise a premium drifting by less than one spread per cycle would never register. |
| I-2 | One situation is one instrument in one session. The next session starts a new situation with a new price anchor. | An overnight gap never appears as a move. |
| I-3 | All legs of an instrument share one expiry. A calendar spread is refused. | Each expiry is a separate chain run here; legs from two runs would break the same-run rule. |
| I-4 | Net mid is the sum over legs of sign x lots x mid. The instrument's spread is the sum over legs of lots x (ask minus bid). | This is the figure the movement test compares. |

**5. Sides.** The frozen text says a short opens at the bid and closes at the ask, and the reverse for a long. Today every row stores bid and ask for each leg but shows only the mid, marked "indicative, hypothetical". Is that acceptable for the first live sessions, with the side-priced figure added when costs are added? Or must the side-priced figure be in the record from the first live row?

**6. Costs.** They are held in two versioned tables, each row carrying its source and the time it was read; nothing is a constant in code and no cost is computed yet.

- Lot sizes: NIFTY 65; SENSEX 20 for December 2026 expiries and 25 from January 2027 expiries.
- Charges for index options, read from the broker's page on 12 Dec: brokerage Rs 20 per order; STT 0.15 % of premium on the sell side; STT 0.15 % of intrinsic value on options bought and exercised; exchange charge 0.03553 % (NSE) and 0.0325 % (BSE) of premium; SEBI Rs 10 per crore; stamp duty 0.003 % on the buy side; IPFT Rs 50 per crore (NSE); GST 18 % on brokerage, SEBI and exchange charges.
- Margins are not recorded; they change daily.

Is anything missing for an honest "after costs" line on a hypothetical option position? In particular: slippage beyond the quoted spread, and the treatment of expiry-day settlement.

## What we are not asking

Nothing here asks whether harvesting works. No profit, excursion or exit figure has been computed. Those stay in the separately governed strategy-testing stage, as you ruled.
