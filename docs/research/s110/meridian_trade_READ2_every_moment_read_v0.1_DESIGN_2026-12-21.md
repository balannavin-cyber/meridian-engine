<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_READ2_every_moment_read_v0.1_DESIGN_2026-12-21.md -->

# READ-2: the market read at every moment. Design v0.1

Engine lane, Mon 21 Dec 2026, 14:45 IST (read from the clock). Asked for by the operator at 14:34 IST and started on his "go" at 14:40 IST. Tag: **T4** (research), feeding T1 (the operator's read) and T3 (positions). **Mode: discovery first, then one evaluation** (rulings of 16 Dec, part 2). **Not frozen. Nothing built, nothing read.** It adds no rule and authorises no trade. Q1-R is untouched: no day after NIFTY 26 Nov or SENSEX 30 Nov 2026 is read.

## 1. The problem, in the operator's words (14:34 IST)

At any point MERIDIAN reads chain, tape, futures open interest and context. It has the point in time. It has how each of these developed up to that point. It has spot and futures. **What framework reads the market from that?**

## 2. What was wrong with the tests so far

1. Each reading was cut to yes or no. Size and path were thrown away.
2. One reading at a time, or equal votes. The governing framework (10 Dec) says "evidence, not votes".
3. One moment a day (10:00), or four.
4. The outcome was a spread held for days. That mixes the read with the strike, the stop and the costs.
5. The direction of each reading was assumed from the textbook and then marked pass or fail. When the data leaned the other way it was filed as "not claimable". The system never learned what its own readings mean.
6. So the sample was 46 entries an index. A real effect could not show.

## 3. The framework

### 3.1 One table: every moment, everything known then

- **A row** is one index at one 5-minute point, 09:20 to 15:10 IST (71 points a day).
- **Known-by rule.** Only values stored by that moment are used. In the live period the stored-at time decides. In the older periods, where rows were filled in later, a value counts as known 5 minutes after its bar, which is how late live gamma arrives.
- **Each parameter is held three ways:** its level now; its change over the last 15, 30 and 60 minutes, since 09:20 and since the previous close; and where spot stands against it.
- Every value carries the calculation it came from. Two calculations of the same thing are never pooled.

### 3.2 Three questions about what spot did next

Horizons: the next 30 minutes, the next 60 minutes, to 15:10 that day, to 15:10 of the next session, and to the planned close on expiry day.

**The unit** is the same in every period: the previous official VIX close turned into the expected move for that horizon. Where the chain gives its own expected move, that is shown beside it.

| Question | Measured as |
|---|---|
| **How far** | the range of spot over the horizon, in units; the largest move up and the largest move down (what a call seller and a put seller each faced) |
| **Which levels** | for each wall, the pin, the day's open, the previous day's high and low, and the start of the last 60-minute move: was it reached, and was spot beyond it at the end; for the pin, did the distance shrink |
| **Which way** | the signed move in units; and whether the last 30-minute move went on or came back |

A horizon that ends at the close is compared only within the same time of day (the fault found in READ-1).

### 3.3 Each family answers the question it speaks to

| Family | Parameters | Question |
|---|---|---|
| Chain, gamma | net gamma sign, its size against gross, concentration, distance to the flip | How far |
| Chain, structure | wall strikes, distance to them, open interest at the wall building or leaving, a wall moving, corridor width against the expected move, pin strike, its stability and share | Which levels |
| Chain, premium | implied against realised, front against next expiry, skew, VIX against its previous close, put and call open interest with their volatility | How far; whether selling is paid |
| Futures | price with open interest (build, covering, unwinding) over the window and over the last session; basis and its change; roll week | Which way, hours to days |
| Breadth | advances less declines and its change | Which way, within the day |
| Tape | hit, absorbed, thinning or quiet at a wall | Which levels, in minutes |
| Spot itself | the move so far today, place against the open, the previous close and the 10-session range, the candle | The baseline every other family must beat |
| Context | sessions left, time of day, expiry day, gap at the open | No vote. It decides which family matters now |

### 3.4 The order of the read (not a vote)

1. **Damped or amplified?** (gamma, premium)
2. **If damped:** the levels decide. A range or pin read.
3. **If amplified:** the pressure decides. A trend read.
4. **A wall being left while pressure builds toward it:** a break warning.

| Situation | What it claims about spot | Seller's stance |
|---|---|---|
| RANGE | stays between the walls; range under the unit | both sides, outside the walls |
| PIN | late in the week, distance to the pin shrinks | centred on the pin, defined risk |
| TREND UP / DOWN | does not come back through the start of the move | only behind the move |
| BREAK WARNING | a wall is broken; range over the unit | flat, or protect |
| UNREADABLE | essential inputs missing or disagreeing | flat |

**The cut points and the directions are not set in this text.** They are read from history in stage 2 and frozen in stage 3. Where history contradicts the textbook, history is taken.

### 3.5 What the read says at a moment

One line: how far, which levels, which way, the situation, the stance, and what changed since the last line. A line once written is never rewritten; later lines add to it (governing framework, principle 2). The same recipe serves entry, adding, closing and reversing, because it exists at every moment.

## 4. What we hold, from the docs

| Family | Apr 2025 to Mar 2026 (244 days) | 30 Mar to 24 May 2026 | 25 May to 21 Aug 2026 (58 NIFTY sessions) | 24 Aug to 26 Nov NIFTY, 30 Nov SENSEX (63 NIFTY sessions) |
|---|---|---|---|---|
| Spot, 1 minute | stored | stored | stored | stored; ends 15:14 |
| Gamma | stored each minute, none missing (older calculation, has a flip) | not stored; can be built from the Fyers chain bars | V2, every 5 minutes; broken days to 17 Jun | V2, every 5 minutes |
| Walls, corridor | not stored; can be built from the option bars (open interest 99.9 % filled) | can be built from the Fyers chain bars | can be built from the per-strike snapshots (the approved rebuild, not yet done) | stored from 5 Oct; before that, the same rebuild |
| Pin | in the PIN-1 twelve-month file | can be built | can be built from the per-strike snapshots | stored from 5 Oct; gross pin can be built |
| Premium, open interest by strike | option bars, volatility and market-state rows each minute | Fyers chain bars, 1 minute (span to be counted) | Fyers chain bars; VIX within the day from 10 to 12 Jun | chain quotes every 5 minutes |
| Futures price with open interest, 1 minute | stored (Fyers, from 31 Jan 2025) | stored | stored | stored to 27 Oct NIFTY, 29 Oct SENSEX; after that official day-end only. **Minute gap 30 Oct to 26 Nov: one Fyers pull fills it** |
| Basis | futures bars against spot | the same | the same; own readings from 18 Jun | stored |
| Breadth | none before Feb 2026 | stale 27 Mar to 23 Apr (registered) | frozen averages 4 Jun to about 10 Jul | present at 72 % (NIFTY) and 65 % (SENSEX) of PM-1's moments |
| VIX official close | stored | stored | stored | stored to 26 Nov |
| Tape | none | none | none | raw recordings from 2 Nov, not 13 Nov; free days being loaded |

Sources: register addenda 14, 16, 17, 70, 80, 96; Data Inventory sections 12 to 15; Assumption Register D.12.4; Strategy Architecture v1.4 section 2; the futures lane's designer brief v3; intake I001; the tape manifest record of 11 Dec; rulings of 16 Dec part 2. **Every cell is counted again in stage 1 before it is used.**

Known faults that travel with the data: NIFTY near-month futures open interest drifts up within the day and is reset overnight, in both vendors (a stated limit on NIFTY's within-day futures reading; day-to-day change uses the official figures where they exist); SENSEX chain open interest froze on registered defect days in November (those days are marked and reported apart); the old tables carry the Indian clock labelled +00:00 before April 2026; breadth is the weakest input.

## 5. Discovery, hold-out, and what was looked at before

- **Discovery (explore freely):** Apr 2025 to Mar 2026, and 24 Aug to 26 or 30 Nov 2026. About 307 days for NIFTY (244 + 63); SENSEX counted in stage 1.
- **Hold-out (scored once, after the read is frozen):** 25 May to 21 Aug 2026. Its inputs are built last and its outcomes are not joined until stage 4.
- **In reserve:** 30 Mar to 24 May 2026, and every day after the Q1-R look.

Earlier looks at the hold-out window, none of which scored a combined read: the walls against day highs and lows (P1, NIFTY, 85 sessions: no better than random strikes); the morning gamma against the day's range (P1c: inconclusive); the futures lane's basis test and its daily sign test (April to August: not confirmed); READ-1 stage 0 (counts only).

## 6. Stages, and the word each needs

| Stage | What | Reads outcomes? | Word needed |
|---|---|---|---|
| 1 | Build the table: the thirteen weeks first, then the 2025 to 2026 year. Report coverage only | No | "freeze" on this text |
| 2 | The atlas: each reading, graded in fifths, by sessions left and time of day, against the three questions. Then the pairs of section 3.4. Discovery set only | Yes | the same "freeze"; stage 1's coverage goes on record first, and any change to section 3.2 after that is a dated amendment |
| 3 | Write the read: cut points and directions taken from the atlas, at most three cuts a reading, by hand, no fitting by machine | No | "freeze" on the read |
| 4 | Score the frozen read once on the hold-out. Then what the stored positions made, by situation at entry and through their life | Yes | the same |

Box work runs outside market hours under the memory cap, as PM-1 did.

## 7. How the atlas is judged

- **Rows are not independent trials** (the consultant's correction of 16 Dec). For a horizon inside the day the unit is the day; for a horizon to expiry it is the expiry week. Every table shows days and weeks behind each figure.
- Every figure is shown for both indices and for the first and second half of its period. A relation that holds on one index or one half only is listed as not stable and is not used (PM-1: a one-index lead is close to worthless; OPEN-1X: the halves reversed).
- Every reading is shown beside spot's own state. A reading that says no more than price is listed as such.
- **Chance count.** The number of cells where the top fifth and the bottom fifth differ with the same sign on both indices and both halves, against the same count with whole days shuffled, 200 times.
- Fifths cut over a whole period are retrospective and are marked so; stage 3 freezes them as numbers.

## 8. What single readings showed before (the honest starting point)

Gamma sign against movement: nothing at four moments a day (READ-1). Futures price with open interest against the next 30 minutes on the 2025 to 2026 year: the rule not met (futures lane). Walls as fixed levels: no better than random (P1). The pin frozen at 10:00: not shown (PIN-1, a design the engine itself called poor). Three direction readings leaned against the textbook (READ-1). Readings of movement at many points earned 6 both-index leads against a chance line of 3 (PM-1 stage 2). **What is different here:** graded, read together in an order, at every moment, each on its own question, on a year and a quarter instead of thirteen weeks.

## 9. Limits

- The combined read may still add little. This design shows where and by how much; it does not hide it in one verdict.
- Tape cannot be learned from yet: about four weeks of history.
- Breadth is missing for most of the 2025 to 2026 year.
- The year's gamma is an older calculation than V2. Relations are compared in shape across the two, never pooled.
- Exposure readings are modelled from open interest and do not show who traded.
- Our live spot record ends at 15:14, so the read stops at 15:10 in every period; nothing is said about the last twenty minutes.

## 10. Defaults taken, for the operator to change before "freeze"

1. Hold-out: 25 May to 21 Aug 2026.
2. Tape: carried as a column; its relation to outcomes is **not** read here, because the tape lane's own frozen test uses those days (ruling of 11 Dec, option C).
3. Moments every 5 minutes, 09:20 to 15:10.
4. The unit: the previous official VIX close.
5. The futures minute gap of 30 Oct to 26 Nov is filled by one Fyers pull on Local (operator runs it; no reserved day asked for).
6. OPEN-READ-2F (the 10:05 forward job, register addendum 102) is parked: not frozen, not built.
