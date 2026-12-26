# MERIDIAN TRADE — Experiment register, addendum 11 (15 Dec 2026)

**Written:** 15 Dec 2026, 20:46 IST (engine lane, S110). Records the result of PA-1a step 2 (registered in addendum 10) and an audit asked for by the operator.

## 1. PA-1a step 2 result: implied move at entry against the move that followed

Run on the box 15 Dec 2026, 15:14 UTC; output pasted by the operator. 46 entries per index, none skipped; 4,674 (NIFTY) and 4,817 (SENSEX) spot points. No reserved day. Exploratory; used weeks; up to four overlapping entries per cycle; 13 cycles per index. The path ends at 14:30 on expiry day, an hour before the contract stops, which slightly understates the move against the implied figure.

| Measure (all entries) | Fairly priced random path | NIFTY | SENSEX |
|---|---|---|---|
| End move beyond one implied move | about 32 % | 26 % | 48 % |
| Mean size of end move, in implied moves | 0.80 | 0.78 | 1.06 |
| Median size | 0.67 | 0.54 | 0.89 |
| Put side reached (fall of half an implied move) | 62 % | 54 % | 61 % |
| Call side reached | 62 % | 48 % | 43 % |
| Both sides reached | 24 % | 7 % | 15 % |
| Neither side reached | 1 % | 4 % | 11 % |

By sessions left, end move beyond one implied move: NIFTY 43 % (4 left, 7 entries), 31 %, 31 %, 8 % (1 left, 13 entries). SENSEX 50 %, 50 %, 38 %, 54 %.

**Against the three readings fixed beforehand:**

- **NIFTY: reading (b).** Ordinary weeks were fairly priced or slightly quieter than priced (median 0.54), and the mean sits at the fair figure because of four large cycles (first-entry end moves of −1.55, −2.41, +2.17 and +2.32 implied moves; expiries 1 Sep, 29 Sep, 3 Nov, 9 Nov).
- **SENSEX: reading (a).** The index moved more than it was priced for at about half the entries.
- The engine's belief was (b). Right on NIFTY, wrong on SENSEX.

**Also seen, not predicted.** Both sides were reached far less often than a random path gives (7 % and 15 % against 24 %; none of the 13 first entries on either index). Inside a cycle the market mostly went one way. A two-sided position would usually have had one side tested and the other safe.

**What it explains.** A seller with no information should expect about nothing less costs on NIFTY in these weeks and a loss on SENSEX. That is what the held 0.30-delta puts gave: +2,863 on 46 (NIFTY) and −48,994 on 46 (SENSEX). The experiments so far reproduce what uninformed selling earns. Whether the NIFTY and SENSEX difference is lasting or chance cannot be told from 13 cycles.

**Lead, not a finding.** NIFTY entries with one session left: one end move in 13 beyond the implied move. To be looked at on other weeks before anything is built on it.

## 2. Audit: where a MERIDIAN read has decided anything so far

Asked by the operator at 20:45 IST: is a read of positioning taken before opening, closing, adding to or countering a position?

| Decision | Experiment | What decided it | MERIDIAN reading used |
|---|---|---|---|
| Open the put spread | X1, X4, PA-1b, CO-1 | the clock: 10:00 on each entry day | none; the put wall was used only to choose the strike in the wall arm |
| Close early | X1, all later ones | the spread's own price (half the credit; twice the credit) | none |
| Close early | X3 | the stored put wall dropped to the short strike | one |
| Close or hedge | PA-1b | two of four signs: spot against wall, OI at the wall, V2 gamma sign, put OI with put IV | four, as a vote. The only attempt. It fired on 70–87 % of positions |
| Open again after a harvest | X4 | a harvest had happened | none |
| Sell the call spread | CO-1 | the put spread's own price reached 1.5 × its credit | none. V2 sign, volatility and sessions left were recorded at that moment and not allowed to decide; corridor and futures were not read |

The read sheet of Strategy Architecture v1.4 section 3 (four active questions, nine voting readings, a recorded list including DEX, pin, skew and term structure) has not been computed in any run. In the frozen sequence it is step E4, as an entry filter only, behind E1 to E3. PA-1b and CO-1 were run ahead of it. The frozen design applies the read to no decision after entry; section 10 defers "an independent reassessment" to a later campaign study.

**Consequence.** The five experiments are tests of mechanical premium selling. They say almost nothing, for or against, about whether MERIDIAN's readings improve a decision. That question is still untested.
