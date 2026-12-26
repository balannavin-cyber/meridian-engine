# Consultant's view after the Marketview capability audit (logged 17 Dec 2026)

Logged Thu 17 Dec 2026 17:36 IST by the engine lane on the operator's instruction: "Just log this as consultants view after having seen every part of Marketview meridian". **Status: a logged view. It is not the operator's ruling and no work was started from it.** Written in the engine's words; the consultant's text is with the operator.

One passage is left out on purpose: a table of Board readings for SENSEX at two times on 17 Dec, a reserved index-day (see access register addendum 15). Its point is kept without the values: the prominent levels (pin, corridor) stayed where they were while the modelled net gamma changed sign between two readings ten minutes apart.

## 1. What the consultant says changed

The consultant audited Marketview on 17 Dec with an authenticated session and says the Board holds more usable information than the experiments have drawn on, above all about how conditions change within the day.

| Earlier understanding | After the audit | Consequence drawn |
|---|---|---|
| Gamma is mainly a plus or minus reading | Aggregate and local gamma, strike contributions, intraday history and net against gross are all shown | Study changes in the risk environment, not the sign |
| Pin, wall and corridor are the main references | Gross pin, net peak, concentration, persistence, corridor and walls are separate measurements | Unchanged levels do not mean unchanged conditions |
| DEX could show directional flow | DEX is an OI-weighted proxy and its OI-change part is unclassified | Treat it as positioning, never as observed buying or selling |
| Futures and breadth could confirm DEX | Basis and breadth were seen; a futures-OI series and participant flows were not verified in the audit | Check the real history before proposing any triangulation |

Three changes to the consultant's own earlier DEX advice: stop calling DEX changes buying or selling pressure; separate changes caused by repricing (spot, time, volatility) from changes in open interest; stop treating all panels as one expiry at one time (on a SENSEX expiry day some sensitivity panels skipped the expiring contract while DEX kept it).

The audit checked what the interface shows. It did not check backend correctness or how far back each reading exists.

## 2. The revised direction the consultant would send to Engineering

1. **Position lifecycle first.** Every existing position from entry through each close to the planned exit: cumulative and incremental result after costs, the two legs apart, premium earned or given back each day, best and worst point inside the day, overnight against intraday, and the state at each point. Reconciled to the campaign totals. No new rules.
2. **A coverage matrix before any correlation.** For each MERIDIAN reading: source, how far back it exists, sampling interval, which expiry, calculation convention, known defects, and whether it was truly available at the decision time. Do not infer history from today's Board, do not rebuild missing values silently, do not mix expiries.
3. **Market-state changes beside position economics.** Take real events (a profitable spread starts giving back, a short leg becomes threatened, a reversal after a strong move, a volatility change, modelled gamma changing while levels hold, walls moving, a hedge gaining while the short leg loses, an overnight gap) and compare the readings before them with comparable periods where the event did not happen.
4. **A small number of real portfolio actions at the same decision points.** Hold, close, close the sold leg and keep the bought leg, close the sold leg and move the bought leg nearer, or stay flat. Executable quotes, real costs, and the kept hedge charged at its price at that moment.
5. **Discipline.** Earlier negative results stand. This is discovery on used data; any hypothesis from it is registered separately before testing on later data. No new thresholds, strategies, production changes or redesign.

Output asked for: the lifecycle and its attribution; the verified coverage and quality matrix; a few significant market-state changes with examples for and against; one or two portfolio decisions worth testing next.

The consultant's central question: can MERIDIAN recognise, before the fact, that an existing exposure is becoming less attractive, and does harvesting, reducing, changing or avoiding it improve the whole portfolio.

## 3. Where the engine's work stands against it (facts only)

- Item 1 is LIFE-1 (register addendum 28), started on the box at about 17:28 IST today.
- Items 2 to 4 are not started and wait for the operator's word. Known from earlier engine records and relevant to item 2: per-cycle history exists from 5 Oct; since-open flow and DEX flow/book are not stored per cycle; stored chains exist from 24 Aug.
