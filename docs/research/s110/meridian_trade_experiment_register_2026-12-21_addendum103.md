<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum103.md (not yet in git; rides in the next engine patch) -->

# MERIDIAN TRADE experiment register — addendum 103 (Mon 21 Dec 2026, 14:45 IST, read from the clock)

**(a) READ-2 (the market read at every moment) registered. Not frozen, not built, not run. (b) OPEN-READ-2F parked.**

## (a) READ-2

Origin. Operator, 14:29 and 14:34 IST: he rejected a forward test that could not be scored before February, and stated the problem: at any point MERIDIAN reads chain, tape, futures open interest and context, point in time, with how each developed, plus spot and futures; what framework reads the market from that. The engine answered in chat at 14:38. Operator, 14:40 IST: "go" (to writing the design).

Text: `meridian_trade_READ2_every_moment_read_v0.1_DESIGN_2026-12-21.md`, sha256 `6944eb755d2cadd02a59e79c998fc9981be92b952197804b5cbab408e1302f75`.

Mode: discovery, then one evaluation (rulings of 16 Dec, part 2). Tag T4.

In it:
- one table, a row per index per 5-minute point (09:20 to 15:10), each parameter as level, change and place against spot, known-by rule applied;
- three questions about what spot did next (how far, which levels, which way), in units of the previous official VIX close;
- each family read on the question it speaks to, combined in an order (damped or amplified first), not by vote;
- discovery on Apr 2025 to Mar 2026 and 24 Aug to 26 or 30 Nov 2026; hold-out 25 May to 21 Aug 2026, scored once after the read is frozen;
- the unit of evidence is the day or the expiry week, never the row;
- a coverage table taken from the docs (every cell to be counted again in stage 1).

Words needed: "freeze" on the text before stage 1 (build) and stage 2 (atlas); a second "freeze" on the read before stage 4 (hold-out).

The engine's own correction, recorded: in chat at 14:38 it gave "several thousand moments an index" as the gain in sample. Moments within a day are not independent (the consultant's correction of 16 Dec). The gain is in days: about 307 for NIFTY in discovery against 46 entries, and in grading, context and matched outcomes.

No reserved index-day is read at any stage: windows end NIFTY 26 Nov, SENSEX 30 Nov 2026.

## (b) OPEN-READ-2F

Registered in addendum 102. Parked on the operator's objection of 14:29 IST: not frozen, not built, no writer on the box. The text stays in project knowledge unchanged.

## For the close

Assumption Register candidates:
- A test whose unit is one decision a day, scored on a multi-day position, has about 50 samples an index a year. No amount of history rescues that design; the unit of observation has to change.
- A forward-only test is the last resort, not the first: check first what held-out history exists.
- When the operator asks for a framework, give the framework before the mechanics of the next job.
