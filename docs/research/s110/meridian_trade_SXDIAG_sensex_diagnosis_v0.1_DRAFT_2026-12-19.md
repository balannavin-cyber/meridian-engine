<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_SXDIAG_sensex_diagnosis_v0.1_DRAFT_2026-12-19.md -->

# SX-DIAG: why does SENSEX lose? Definition, v0.1 DRAFT for review

Engine lane, Sat 19 Dec 2026, 13:20 IST. **Draft. Not frozen. No code written, nothing run.** For the operator and the consultant to change; the operator freezes the final text. Exploratory, on the used weeks (24 Aug to late Nov 2026). It describes; it changes no rule, tunes nothing, and authorises no trade.

## 1. Question

On the same structure and management, NIFTY made +27,635 and SENSEX lost 48,492 (92 positions each, both sides blind). Under the ENTRY-1 read NIFTY made +14,653 on 11 positions and SENSEX lost 8,725 on 10. **Where does the SENSEX loss come from?** Seven candidate sources are measured side by side with NIFTY. Entry selection is one implicated candidate; its share is not assumed.

## 2. Inputs (file only; nothing new is read from the database)

The stored baseline positions of both indices with their quote paths (`S1-paths`), the same exits as ENTRY-1 (2 x stop, 13:30 expiry-day close) and the no-stop arm already computed beside it, each position's margin by day, the v2 evidence sheets and the registered ENTRY-1 classification. Every figure is per index; NIFTY is the comparison, never pooled with SENSEX.

Two groups are reported throughout: **all 92 baseline positions**, and **the positions the read took** (11 and 10). The second group is too small to conclude from and is shown for description only.

## 3. The seven lines of inquiry

Each has its measures fixed here. Money is one lot after costs unless it says "quoted".

| # | Candidate | Measures |
|---|---|---|
| **1** | **Entry selection and direction** | For every entry with a standing lean (taken or not): did the index, from the entry to the planned exit, move the lean's way (yes or no), and by how much against the sold strike's distance. The same for each family alone (price, positioning, participation). Then the read's chosen side against the other side at the same entries: credit as a share of width, distance to the sold strike, win rate, mean win, mean loss |
| **2** | **Time to expiry** | By sessions left at entry (4, 3, 2, 1) and side: positions, rupees, stop rate, credit as a share of width, rupees per lakh of margin per day. By the session a stop fell on: entry day, a later day, expiry day |
| **3** | **Premium against the move that followed** | Credit as a share of width; distance to the sold strike as a per cent of spot and in expected moves; the largest move of the index toward the sold strike while the position was open, as a share of that distance; share of positions where the index reached the sold strike; the break-even win rate implied by mean win and mean loss, against the actual win rate |
| **4** | **Costs, quote width, execution** | At entry and at exit: quoted width of each leg in ticks and as a share of the credit; the round trip's friction (quoted profit less booked rupees) as a share of the credit, split into charges and the one-tick-a-leg allowance; results quoted against results after costs; share of checkpoints with no usable quote |
| **5** | **Stops: frequency, overshoot, recovery** | Stop rate; at the stop, cost to close as a multiple of the credit (the line is 2.0; anything above is overshoot); time from the checkpoint before to the stop checkpoint; for each stopped position, what the no-stop arm ended at: share that would have ended better than the stop, and share that would have ended in profit |
| **6** | **The bought leg** | On every losing position: the bought leg's gain as a share of the sold leg's loss, entry to exit; the same on stopped positions at the stop; by sessions left |
| **7** | **Quality and reach of the readings** | Entries readable; each reading's coverage and state mix (from the v2 sheets); entries on registered defect days and their baseline result; share of entries where each family spoke |

**OBS-E4 (registered hypothesis, tested inside lines 1 and 3):** on SENSEX the read chose positions that lose less in total but fail more often: lower credit for the distance, or shorter distance, on the chosen side than on the other side of the same entries.

## 4. How a result is read (fixed now)

- A candidate is called **"differs from NIFTY"** when the SENSEX figure and the NIFTY figure are on opposite sides of a stated line, or differ by the stated amount below. Otherwise **"no clear difference"**. There is no third grade and no ranking of candidates by importance: the sources overlap and their rupee shares do not add up.

| Line | "Differs" means |
|---|---|
| 1 | Lean hit rate differs by 15 points or more |
| 2 | The share of the index's total loss that falls at one session left differs by 20 points or more |
| 3 | The gap between break-even and actual win rate differs by 10 points or more |
| 4 | Friction as a share of credit differs by half again or more (ratio 1.5) |
| 5 | Mean overshoot multiple differs by 0.25 or more; or the share of stops that would have ended in profit differs by 15 points or more |
| 6 | The bought leg's cover differs by 10 points or more |
| 7 | Readable entries differ by 5 or more of 46 |

- These lines are set from the scale of each quantity before any figure is seen. If one turns out to be mis-set, it is recorded as mis-set and not moved.
- "Differs" does not mean "causes". The record will say which candidates differ and which do not, and nothing about how much of the loss each explains.

## 5. Expectations, written before any figure is computed

Already known and so not expectations: SENSEX has 39 readable entries against 46 (line 7 will read "differs"); both sides blind, entered with one session left, made +1,125 on NIFTY and lost 22,453 on SENSEX.

1. **Line 4:** SENSEX friction as a share of credit is at least half again NIFTY's. "Differs."
2. **Line 5:** SENSEX's mean overshoot is higher than NIFTY's by 0.25 or more. Fewer than half of stopped positions, in either index, would have ended in profit if held.
3. **Line 6:** the bought leg covers under 40 % of the sold leg's loss in both indices. "No clear difference."
4. **Line 1:** SENSEX's lean hit rate is below NIFTY's, by less than 15 points. "No clear difference."
5. **Line 3:** credit as a share of width is within 3 points between the indices; the index reached the sold strike more often on SENSEX.
6. **Line 2:** stop rate rises as sessions left fall, in both indices.
7. **OBS-E4:** not supported; the chosen side's credit for its distance is about the same as the other side's.

The engine's overall expectation: costs and stop overshoot differ; direction and the bought leg do not clearly differ.

## 6. Limits

Thirteen weeks, one market phase each way; positions of one week move together; quotes are 5-minute checkpoints, so a stop's overshoot includes the wait for the next checkpoint; SENSEX has six entries on defect days; 21 positions is too few to say anything firm about the read itself. Nothing here can show that a change would have worked.

## 7. What follows

The findings feed the stop research (S0 to S4) and the position-management work. They do not change ENTRY-1, its forward run, or any frozen text.
