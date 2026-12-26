<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_CTX1_context_framework_v0.1_DESIGN_2026-12-24.md -->

# CTX-1: the week as a campaign with memory. Framework matrix, v0.1 DESIGN

Engine lane, Thu 24 Dec 2026, 17:36 IST (clock read). Asked for by the operator at 17:35 IST: "Market is a living animal. Why dont we keep context, take into considertaion what ahppened building up to the day 1 of th week, how the last week closed? how positions chaged or reaaranged over pre open, first 1 hour then take a small directional bet, on day 2 kep context of the previous daym, close and then decide what to do basis the paameters. If this were the case what is the frmaework matrix you would apply?"

**A design for discussion. Not registered as an experiment, not frozen, nothing built or run.**

## 1. The idea

Every test so far began each day blank and decided at one clock time. This framework carries a context from the week before into day 1, from each close into the next morning, and lets the position and the context decide together. Three clocks are read for each side (put side, call side). A slow clock sets the lean; a fast clock can veto it; no single clock opens a position.

## 2. The three clocks

Each answers one question for a side: is the market going **with** it (away from the strike we would sell), **against** it, or **neither**.

| Clock | Read | What it looks at | From MERIDIAN |
|---|---|---|---|
| **Week** (slow) | Before day 1; updated at each close | How last week closed (which third of its range; its move in expected moves); the 5-session return; where the index stands against the week's extreme so far; which way futures built over the last sessions; where the new front expiry's OI already sits (walls, corridor); IV against realised | Spot; futures end-of-day OI; chain OI and walls; volatility |
| **Night** (medium) | Pre-open to 09:20 | The gap against yesterday's close, in day's moves; how OI was rearranged since the pre-open row (which side added, did a wall move); basis at the open | Spot; chain OI change since pre-open; futures |
| **Morning** (fast) | 09:15 to 10:00 | Direction of the first 45 minutes; its size against the day's expected move; which side's OI is being written (OI up with its IV down); futures OI with price; tape at the walls (live only) | Spot; chain; futures 1-minute OI; tape |

## 3. Opening a position (a side with no position)

| Week | Morning | Action on that side |
|---|---|---|
| With | With | **Open, small** (one lot, hedged), in the 0.30-delta spread, once the first 45 minutes are complete |
| Neither | With | Open, small, only if the Night clock is not against |
| Against | With | Wait. One clock is not a turn; look again next morning |
| Any | Against | **No sale today** |
| Any | Index already over half a day's move toward the strike today | **No sale today** |
| Index a day's move or more back from the week's extreme | Any | **Side closed for the week** |
| Side was stopped this week | Any | **Side closed for the week** |

At most one position a side, two in the book.

## 4. Managing a position (read at events and at each close)

Two questions decide the cell: is the market coming at our strike, and is the positioning at our strike holding (OI at and behind our short strike not falling; the wall not moved through us; futures not building against us).

| Market against our side | Positioning holds | Positioning leaving |
|---|---|---|
| **Moving away** | Hold; harvest at half the credit; then re-sell closer on a **shallow** pull-back (a quarter to half a day's move) | Harvest now; no re-sale today |
| **Quiet** | Hold; let time work | Hold; no add |
| **Coming, still far** (over one expected move away) | Hold; no add | Close before the night |
| **Coming, near** (within 0.5 % of the strike) | At the close: bring the hedge to two strikes away for the night, or close if already losing | Close now |
| **Stop hit** | Close. The side is closed for the week, and the Week clock now leans the other way | The same |

The other side is opened only by section 3's rules, read for that side. A week that has run far one way gives a late, small sale on the far side only when that side's own three clocks allow it.

## 5. Carrying context from day to day

At each close a short card is written: the day's direction and where it closed in its range; distance from the week's extreme; which side's OI built and whether a wall moved; futures build; IV change; each position's state. Next morning the Night and Morning clocks are read **against that card**:

| Next morning | Meaning | Lean |
|---|---|---|
| Night and Morning both continue yesterday | Continuation | Kept; follow it |
| One of them turns | A test, not a turn | Kept; no new sale on the threatened side |
| Both turn, or a stop on the leaned side | A turn | Flipped; the old side is closed for the week |

The lean is changed by two clocks or by a stop, never by one move.

## 6. What rests on evidence and what is a hypothesis

| Part | Standing |
|---|---|
| No sale when the first 45 minutes are against the side | Seen on both indices at 10:00 (PM-1 stage 2, OPEN-1) and across all start times (ET-1): -774 and -933 a sale against +426 and -34 |
| No sale after a move of over half a day's move toward the strike; none a day's move back from the week's extreme | Seen on both indices (ET-1) |
| A stopped side is not sold again that week | Seen on both indices (MP-1, MP-1P, MP-1PM) |
| Re-sale on a shallow pull-back, not a deep one | Seen on both indices (ET-1); the half-day's-move line of MP-1P and MP-1PM was too deep |
| The 5-session return in the Week clock | One both-index lead (PM-1 stage 2) |
| Hedge closer for the night when near the strike | Supported in rupees on the worst nights (S2b, addenda 35 and 38); mixed over all nights |
| Last week's close, the Night clock, every positioning column, the lean-flip rule | **Hypotheses.** The Board's structure readings (gamma sign, concentration, wall cover) have not separated outcomes so far; OI change at our own strike and intraday futures OI have not been tested |

All of the evidence is from the same thirteen weeks.

## 7. How it would be tested

1. **Price-only version first.** The Week, Night and Morning clocks from the index alone, with sections 3 to 5. It can be replayed as a book from the files held today, scored across all start times (ET-1's lesson), and then on the year Apr 2025 to Mar 2026 once its option paths are copied.
2. **Positioning columns added one at a time**, each only if it improves the price-only book on both indices: OI change at our strike and wall moves (needs OI copied beside the quotes), then futures build, then volatility. The data lane's rebuild gives these their long history.
3. Tape enters last and forward only.

The matrix is fixed before step 1 runs and is not tuned on the thirteen weeks.

## 8. Added 17:45 IST, after the operator's challenge

Operator, 17:41 IST: "With all the data we have it appears we still are purely relying on spot and OI, thats it - against all that we have on meirdian?"

He is right about the matrix as written. Two dimensions that have shown something on record were left out and are added; the rest are named with their standing, so none sits unused without a reason.

**Added to the matrix: a width gate.** READ-2's atlas (addendum 108) found, beyond its chance reference: when VIX is up on the day, the rest of the day is wider than was priced, with more downside; when the market is down on the day (breadth net and score, price below the open and the previous close), the next 30 to 60 minutes are wider; a day already stretched keeps going to the close. So: on a day with VIX up on the day, or breadth falling with price, no new put sale is opened and an open put position near its strike is treated as "positioning leaving". Breadth is used only where its data is clean.

**Standing of every dimension**

| Dimension | Tested on its own question? | Result | Place in the matrix |
|---|---|---|---|
| Spot and direction | Yes, many times | Shows on both indices | Decides the side; the vetoes |
| VIX on the day; IV against realised | Yes (READ-2) | Shows: the day's width | Width gate; size |
| Breadth | Yes (READ-2) | Shows: width on down days. Data has two bad stretches | Width gate, where clean |
| Skew at our strike; volatility at our wall since entry | Yes (PM-1 stage 2) | Show on both indices at one point type | Hold or close; strike choice. On trial |
| Gamma sign and level; concentration | Yes, three times (P1c, OPEN-1G, READ-2) | Nothing beyond chance | None yet. Not tested: distance to the flip; the Board family over its own sessions |
| Walls, corridor, wall cover | Partly (P1, PM-1 stage 2; READ-2 could not test them) | Not shown | None yet. On trial |
| Futures OI within the day; basis | Yes (futures lane, READ-2) | Not stable | None yet. One thin lead on nights near the strike (addendum 38) |
| DEX flow; OI change at our own strike; zero-delta level; delta drift; pin and max pain late in the week; tape | **No** | Unknown | None yet. The largest unused part |

**The test that gives the untested dimensions their turn.** ET-1 left about 12,700 stand-alone sales on file. Each dimension's reading at the moment of each sale is attached (from the stored 5-minute tables, used weeks only), and one question is asked of each: does it separate the sales that were stopped from those that were not, on both indices, counted by days, against a shuffle. A dimension that does earns a column in the matrix; one that does not is left out and said to be left out.
