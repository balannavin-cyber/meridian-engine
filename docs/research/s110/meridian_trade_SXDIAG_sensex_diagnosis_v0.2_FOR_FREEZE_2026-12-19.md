<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_SXDIAG_sensex_diagnosis_v0.2_FOR_FREEZE_2026-12-19.md -->

# SX-DIAG: why does SENSEX lose, and what did the losing positions offer first? v0.2 FOR FREEZE

Engine lane, Sat 19 Dec 2026, 13:34 IST. **Not frozen until the operator writes "freeze". No code written, nothing run.** v0.1 with the consultant's review of 13:33 IST (ten amendments). Exploratory, on the used weeks (24 Aug to late Nov 2026). It describes. It changes no rule, tunes nothing, simulates no new exit, reads no Q1-R day, and authorises no trade. ENTRY-1 stays frozen.

## 1. Questions

1. On the same structure and management NIFTY made +27,635 and SENSEX lost 48,492 (92 positions each, both sides blind). **Where does the SENSEX difference lie?**
2. **Before the losing positions became losses, how much profit had they shown, for how long, and did the loss come gradually or across a night?** This is the bridge to the position-management work.

## 2. Inputs, and what the stored fields support (checked in the code before this was written)

File only. Nothing new is read from the database.

| Stored | Supports |
|---|---|
| Each baseline position's path: every 5-minute checkpoint from entry to the last exit time on expiry day, with bid and ask of both legs, a usable-quote flag, and the index level | Value of the whole spread at executable quotes at every checkpoint, before and after a stop; mid prices; quote width; missing checkpoints; the index's travel |
| The exit rule's result for each arm (2 x stop with 13:30 close; no stop), with entry and exit quotes of each leg | Leg-by-leg accounting; overshoot at the stop; stopped against not stopped |
| The versioned charge rates, and the one-tick-a-leg allowance | Charges and allowance separately, to the rupee |
| Each position's margin by day; the v2 evidence sheets (with the time each read was formed and stored); the registered ENTRY-1 classification | Capital use; reading coverage and age; the read's chosen side |

**Not supported, and so not attempted:** what the Board's readings said while a position was open (they are stored at the entry read only); a mid price where a leg had no usable quote; anything between two checkpoints. None is rebuilt by assumption.

Every figure is per index. NIFTY is the comparison and is never pooled with SENSEX. Two groups throughout: **all 92 baseline positions**, and **the positions the read took** (11 and 10), the second for description only.

## 3. Measures

Money is one lot. "Executable" means the sold leg at its bid to open and ask to close, the bought leg the reverse. "Booked" adds one tick a leg and charges.

**Line 1. Entry selection and direction.** For every entry with a standing lean, taken or not: did the index move the lean's way from entry to the planned exit, and by how much against the sold strike's distance. The same for each family alone.

**Line 2. Time to expiry.** For each sessions-left (4, 3, 2, 1), per side and together: share of all positions; rupees per position; mean loss per losing position; stop rate; credit as a share of width; rupees per lakh of margin per day; **share of the index's losing rupees** (the sum of the losses of losing positions; never net profit and loss).

**Line 3. Premium against the move that followed.** Credit as a share of width; sold-strike distance as a per cent of spot and in expected moves; the index's largest travel toward the sold strike while the position was open, as a share of that distance; share of positions where the index reached the sold strike; win rate, mean win, mean loss, the break-even win rate they imply, and the gap to the actual win rate. Positions that end at exactly zero are counted apart.

**Line 4. Costs, quote width, execution.** One reconciliation per index, in rupees, that must close to the rupee:

> sold leg at executable quotes + bought leg at executable quotes − one-tick allowance − charges = booked result

with, beside it and outside the sum (so the quote width is not counted twice): the same positions at **mid** prices, and the difference between mid and executable (the cost of crossing the quotes). Also: quote width of each leg in ticks and as a share of the credit, at entry and at exit; total friction (mid result less booked result) as a share of the credit; charges by kind.

**Line 5. Stops.** Stop rate; cost to close at the stop as a multiple of the credit (the line is 2.0; above is overshoot). Then:

- *Across a night or within a session:* stops at a session's first usable checkpoint against stops later in a session; for the first kind, the spread's value at the previous session's last usable checkpoint and at the stop, the rupees between them, and whether the position was in profit before the night.
- *After the stop,* along the stored path to the planned exit: did the cost to close come back to the entry credit; did it offer an exit in profit after booked costs; time taken; the worst further value before that; the worst value overall; the no-stop arm's result. **In rupees, per index: the sum of the stopped results against the sum of the no-stop results for the same positions**, beside the share that recovered.

**Line 6. The bought leg.** On positions where the sold leg lost: bought-leg gain over sold-leg loss, as the **ratio of the sums** and as the **median of the positions**; a bought leg that lost is kept as a negative; positions where the sold leg did not lose are reported apart. The same at stops. The bought leg's entry premium as a share of the sold leg's.

**Line 7. Quality and reach of the readings.** Entries readable; coverage and state mix of each reading; how old each read was at the entry time and how old the futures reading was; share of checkpoints with no usable quote, over the whole life and in the 60 minutes before a stop; baseline economics with and without the six entries on registered defect days (diagnostic only: the baseline is not changed).

**Addition A. What a position showed before it ended.** For every position, on the whole spread at executable quotes with booked costs taken off: best unrealised result (MFE) and worst (MAE), each as a share of the original credit; time from entry to the best; time from the best to the exit; cost to close at the best (what was still at risk); profit given back (best less booked result). For stopped positions and for all losing positions: how many had shown at least 25 %, 50 %, 75 % and 90 % of the credit. These bands describe; they are not exit rules and no exit is simulated.

**Addition D. Concentration by expiry week.** Each week's share of the index's losing rupees; the worst one, two and three weeks together; and every labelled comparison of section 4 repeated with one expiry week left out, each week in turn.

(The consultant's additions B and C are inside line 5.)

**OBS-E4, refined.** Three separate comparisons for the read's chosen side, none assumed to explain the others: against the **opposite side** of the same entries; against **calls at every one of those entries** and **puts at every one**; against **RAND-1's side deals** (already recorded: place 42.2 on rupees, 71.1 on losses, 22.2 on stops). For the first two, kept apart: credit, distance, how often it failed, and how much it lost when it failed.

## 4. How a result is labelled (fixed now)

Three labels: **differs from NIFTY**, **no clear difference**, **insufficient evidence**.

- **Insufficient evidence** when either index has fewer than 8 positions behind the figure, or the figure is undefined for more than a quarter of the positions it should cover. It is never read as "no difference".
- A **differs** label that does not hold in every leave-one-week-out repeat is written **differs (rests on one week)** and the week is named.

| Line | "Differs" when |
|---|---|
| 1 | Lean hit rates are 15 points or more apart |
| 2 | The share of losing rupees at one session left is 20 points or more apart |
| 3 | The gaps between actual and break-even win rate are 10 points or more apart |
| 4 | Friction as a share of credit is half again or more (ratio 1.5), **or** 5 points of credit or more apart |
| 5 | Mean overshoot multiples are 0.25 or more apart; or the shares of stops that later offered a profitable exit are 15 points or more apart; or the shares of stops falling at a session's first checkpoint are 15 points or more apart |
| 6 | The bought leg's cover (ratio of sums) is 10 points or more apart |
| 7 | Readable entries are 5 or more of 46 apart |

These are materiality lines for exploratory work, set from each quantity's scale before any figure is seen. They are not tests of significance. A line found to be mis-set is recorded as mis-set and not moved. "Differs" does not mean "causes".

**No rupee share of the loss is given to any candidate.** What is measured directly is given in rupees: charges, the one-tick allowance, the cost of crossing the quotes, each leg's contribution, and stopped against not stopped.

**At the end**, the record lists the candidates to carry into further work, each with three plain attributes and no causal ranking: its direct rupee size where one exists; whether its label is stable across weeks; whether its evidence is sufficient.

## 5. Already known, registered before the freeze

- Readable entries: 46 against 39. Line 7 reads "differs".
- From addendum 45, assuming no position ended at exactly zero (to be verified): NIFTY 57 winners of 92, mean win about 2,420, mean loss about 3,152, break-even 56.6 %, actual 62.0 % (+5.4). SENSEX 46 of 92, about 2,522 and 3,576, break-even 58.6 %, actual 50.0 % (−8.6). The gaps are about 14 points apart, so **line 3 already reads "differs"**. SENSEX's winners were not smaller than NIFTY's; it won less often and lost more when it lost.
- Both sides blind, entered with one session left: +1,125 NIFTY, −22,453 SENSEX.
- The read's SENSEX sides (−8,725) beat their opposites (−16,132) and lost to calls at those entries (−7,062).
- Without the stop SENSEX did worse in total than with it (margin view, addendum 37).

## 6. Expectations, written before any new figure is computed

1. **Line 4:** SENSEX friction as a share of credit is half again NIFTY's or more. "Differs."
2. **Line 5:** SENSEX's mean overshoot is higher by 0.25 or more. Between 20 % and 35 % of stops in each index fall at a session's first checkpoint. Fewer than half of stopped positions in either index later offered a profitable exit.
3. **Line 6:** the bought leg covers under 40 % of the sold leg's loss in both indices. "No clear difference."
4. **Line 1:** SENSEX's lean hit rate is below NIFTY's by less than 15 points. "No clear difference", or "insufficient evidence" if SENSEX has fewer than 8 standing leans.
5. **Line 2:** stop rate rises as sessions left fall, in both indices. SENSEX's share of losing rupees at one session left is not 20 points above NIFTY's.
6. **Addition A:** of SENSEX's stopped positions, at least a quarter had shown 25 % of the credit, and fewer than a quarter had shown 50 %. Most losses were never meaningfully in profit.
7. **Addition D:** the worst three weeks carry between 40 % and 60 % of SENSEX's losing rupees. At least one "differs" label rests on one week.
8. **OBS-E4:** against its opposite side, the read's SENSEX side failed about as often and lost less when it failed; not explained by a thinner credit.

The engine's overall expectation: costs and overshoot differ; direction and the bought leg do not clearly differ; most SENSEX losers offered little to harvest first. If expectation 6 fails, the position-management work has more to work with than the engine thinks.

## 7. Limits

Thirteen weeks and one market phase each way. Positions of one week move together. Values exist only at 5-minute checkpoints, so an overshoot includes the wait for the next checkpoint and a best or worst value may have been passed between two. SENSEX has six entries on defect days. Twenty-one positions say nothing firm about the read. "Recovered after the stop" describes these paths; **it is not permission to override the hard stop**. Nothing here can show that a change would have worked.

## 8. What follows

The findings go to the stop research and to the position-management programme, which the engine returns to after this. They change nothing in ENTRY-1, its forward run, or any frozen text.
