<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_DIM1_readings_against_stops_v0.1_FOR_FREEZE_2026-12-24.md -->

# DIM-1: every reading MERIDIAN held when a spread was sold, against whether the sale was stopped. v0.1 FOR FREEZE

Engine lane, Thu 24 Dec 2026, 18:38 IST (clock read). Proposed in the CTX-1 design (section 8) after the operator's challenge of 17:41 IST: "With all the data we have it appears we still are purely relying on spot and OI, thats it - against all that we have on meirdian?" Operator, 18:10 IST: "go". **Not frozen until the operator writes "freeze". Built and tested; not run.**

**Exploratory: a search for leads, not a test of a rule.** The thirteen used weeks. It reads four files already on the box and nothing else. No database, no reserved day. It authorises no trade and changes no rule or result.

## 1. The question

ET-1 left 12,669 stand-alone sales on file: the same 0.30-delta spread sold at every 5-minute checkpoint from 09:20 to 15:00, both sides, every session before expiry day, each managed alike and each ending in a harvest, a stop or the planned exit. READ-2 stage 1 left a table of what MERIDIAN knew at every 5-minute moment of the same weeks.

**One question is asked of every reading in that table: were the sales made when the reading stood high stopped more often, or less often, than the sales made when it stood low?** A reading that answers the same way on NIFTY and on SENSEX, beyond what chance gives, and in both halves of the window, is a lead. A lead earns a column in the CTX-1 matrix and a test on other data. A reading that is not a lead is left out of the matrix and said to be left out.

## 2. What is read

| File (on the box) | From | sha256 |
|---|---|---|
| `runtime/s1/ET1-NIFTY-sales.csv` (6,344 sales) | ET-1, register addendum 122 | `5d56125af386159344daf5627a29d8778e58d24189d294c98fe0eb0a07cb6287` |
| `runtime/s1/ET1-SENSEX-sales.csv` (6,325 sales) | the same | `05ea24b8b59e0bf243267e0bfd39a9cd9c365f95fd77a50c9a3698ba2bc04ee2` |
| `runtime/read2/READ2-S1-NIFTY.jsonl` (4,473 rows) | READ-2 stage 1, register addendum 106 | `8e3e711be4b66c8bb1ead352f6a0d2d16ee9cfbc31244c22e9121a8483f9f74a` |
| `runtime/read2/READ2-S1-SENSEX.jsonl` (4,473 rows) | the same | `2faa5fc7b18438002a2e5eb6e562909e733a8cf5073a454e241ff729311b2964` |

The script refuses to run if any of the four is not the file of that hash.

**The join.** Each sale is given the table's row of its own index, day and time. That row holds only readings stamped and stored at or before that time and at most 15 minutes old (READ-2's rule for time, tested there). The outcome of a sale is kept apart from what a reading may see; the script checks this by turning every outcome over and confirming that no label moves.

**The outcome.** A sale counts as stopped when ET-1 closed it at the 2 x stop. Rupees a sale are shown beside it for each half; they are description, not the criterion.

## 3. The readings: 66, in eight families

"With the side" means: up for a put spread, down for a call spread. "The strike's side" is the put side for a put spread and the call side for a call spread. A unit is one day's move implied by the previous session's VIX close.

| Family | Readings |
|---|---|
| **The sale** (7), from ET-1's own columns | E1 first 45 minutes with the side or against. E2 index against the previous session's last point, with or against. E3 index since the day's first point, away from the strike. E4 back from the day's extreme toward the strike. E5 back from the week's extreme toward the strike. E6 credit as a share of the spread's width. K1 skew as the sale met it: this side's credit share less the other side's at the same moment |
| **Price** (10) | P1 room from the index to the sold strike, in units. P2 index since the previous 15:10, with the side. P3 the opening gap, with the side. P4, P5 the last 30 and 60 minutes, with the side. P6 the day's range so far. P7 five-session return, with the side. P8 previous session's return, with the side. P9 place in the ten-session range. P10 five-session realised volatility |
| **Gamma** (8), V2 | G1 net gamma sign, positive or negative. G2 net over gross. G3 concentration. G4 top strike's share. G5, G6 change in net over gross since the open and since the previous 15:10. G7 the gamma peak strike lies away from the sold strike. G8 readings in a row with the same sign |
| **Open interest** (9) | O1 distance from the index to the largest open-interest strike on the strike's side. O2 that strike is nearer the index than the sold strike (it stands in the way). O3, O4 open interest at that strike, change since the open and over 30 minutes. O5, O6 open interest within 5 % on the strike's side and on the other side, change since the open. O7 the same on the strike's side since the previous 15:10. O8 put over call open interest within 5 %, with the side. O9 that largest strike unchanged since the open, or moved |
| **Board** (12); 34 sessions from 6 Oct (addendum 105) | B1 distance to the wall on the strike's side. B2 that wall is nearer the index than the sold strike. B3 open interest at that wall since the open. B4 that wall unchanged since the open, or moved. B5 index above or below the flip. B6 distance above the flip. B7 index inside or outside the corridor. B8 place in the corridor. B9 corridor width. B10 the pin lies away from the sold strike. B11 pin concentration. B12 readings in a row with the same pin |
| **Volatility** (8) | V1 the premium's expected move, in units. V2 at-the-money implied volatility. V3 implied less realised. V4, V5 implied volatility since the open and since the previous 15:10. V6 VIX level. V7 VIX against the previous close. V8 VIX on the day, with the side (down for a put spread, up for a call spread) |
| **Futures** (8) | F1 the last completed session: fresh positions with the side or against (price and open interest both up, or price down with open interest up). F2 that session's change in open interest. F3 basis. F4 basis since the open, with the side. F5, F6 futures open interest since the open and over 30 minutes. F7, F8 fresh positions with the side or against, since the open and over 30 minutes |
| **Breadth** (4) | R1 net advances, with the side. R2 breadth score, with the side. R3, R4 net advances over 30 minutes and since the open, with the side |

The exact column of each reading is in `run_dim1.py`; the test works every one of the 66 by hand for a put spread and for a call spread.

**Set aside, by rule:** every table reading on a registered defect day; the gamma, open-interest and Board families on a day of frozen open interest; any reading that the table marks late, missing or before its start (the Board's readings before 6 Oct).

## 4. The grading

1. **High against low, like with like.** For a number, a sale is "high" when its reading is above the median of the sales **with the same sessions left and in the same half hour** (half hours from 09:20; the last runs 14:20 to 15:00). A value at the median is low. So a reading that only grows through the day, or differs by distance to expiry, is not graded on that. A two-state reading (with or against, positive or negative, inside or outside) has state A as the upper half; it is not balanced by half hour.
2. **D.** The share stopped in the upper half less the share stopped in the lower half, in points, formed inside each sessions-left group and weighted by the group's sales. Above zero: the upper half was stopped more.
3. **Both indices.** A reading counts only if D has the same sign on NIFTY and on SENSEX. Its **strength** is the smaller of the two.
4. **Both halves.** For each index the reading's own days are cut in two by date. D must have the same sign in the early half and the late half, on both indices.
5. **Enough days.** Each half of the split must draw on at least 8 days on each index. Otherwise the reading is shown and marked "too few days".
6. **Large enough to matter.** The strength must be at least 5 points. With some 6,300 sales an index, a difference of two points can stand clear of chance and still be worth nothing; five points of the share stopped is roughly 300 rupees a sale (a stop costs about 3,150 to 3,600 rupees and a win brings about 2,400 to 2,500: addendum 119).

## 5. Two passes

**ALONE.** Every reading by itself, as above.

**BESIDE DIRECTION.** The same, but high and low are told apart, and D is formed, inside the sales that were **with** the first 45 minutes and inside those that were **against** them, apart. Direction is the one thing the record already shows on both indices; in this pass a reading has to add something to it. Sales before 10:00 have no first 45 minutes and are not in this pass. E1 is direction itself and is not graded here.

## 6. Against chance

Sales of one day stand or fall together, so the day is the unit, and the two indices share market days.

**The deal.** Each market day's outcomes are given to another day **with the same sessions left on NIFTY and on SENSEX**; each sale takes the outcome of the sale of the same time and side on the day dealt to it. The readings stay where they were. One deal moves the same days on both indices, so whatever the two indices share on a day stays shared. 1,000 deals, from a fixed seed (20261224).

**A lead** is a reading that passes 3, 4, 5 and 6 of section 4 and whose strength is matched or beaten by **at most 10 of the 1,000 deals**.

**How many leads chance gives.** With 66 readings some will pass by luck. Each deal is read the same way as the real outcomes (ranked against the other deals), and the number of leads it gives is counted. Each pass reports its leads beside the deals' median and 95th, and the number of deals that give as many.

Sessions left cannot be graded this way (the deal holds it fixed); ET-1 read it and found nothing common to both indices.

## 7. What is printed

For every reading, each index: the share stopped in the lower and upper half, D, D of each half of the window, rupees a sale in each half, sales, days, and for numbers the share stopped in each third (for the eye; not judged). Then its strength, the number of deals as strong, and one verdict: LEAD, too few days, not formed on both indices, the two indices disagree, matched by chance, not the same sign in both halves, or beyond chance but under 5 points. Each pass ends with its leads, its ten strongest agreeing readings, and the count against chance.

## 8. What this pass cannot say

1. It is **about 46 days of sales an index in thirteen weeks** (59 stored days less the expiry days), the same weeks as every result so far. A lead is a lead; it becomes a rule only on other data (the year from April 2025 once the data lane has rebuilt it, and the reserved days at evaluation).
2. One cut, high against low. A reading that matters only at its extremes shows in the thirds, and would need its own registered question.
3. It grades the sale, not the management. "Hold or close" readings (what changed after entry) are PM-1's kind of question and are not here.
4. The Board family has 34 sessions (from 6 Oct). Futures open interest within the day drifts up on NIFTY in both vendors (addendum 106); the half-hour balance takes the time of day out, not the drift between days.

## 9. Not in this pass, and how each gets its turn

| Dimension | Why not here | Its turn |
|---|---|---|
| Front expiry against the next (term structure) | The files hold the front expiry only | DIM-2: a guarded copy from the stored chain, used weeks only |
| DEX flow; open-interest change **at the sold strike**; zero-delta level; delta drift; max pain | Not in READ-2's table; they need per-strike open interest beside the quotes | DIM-2, the same copy |
| Event-day flag | No dated list of events is held | Needs a list the operator accepts; then one column |
| Tape | Ruling of 11 Dec: its relation to outcomes is not read | Forward only |

## 10. Expectations, written before the run

1. **Direction leads the first pass.** E1 is a lead with D below zero by at least 10 points on both indices (with the side: stopped less). E2, E3 or P2 are leads too.
2. **A pull-back toward the strike is stopped more.** E5 has D above zero on both indices and is a lead.
3. **VIX on the day, with the side (V8), is a lead alone and is not a lead beside direction** (it mostly repeats direction).
4. **No Board reading is a lead in either pass.**
5. **Gamma sign (G1) is not a lead**; on NIFTY it may have too few days.
6. **Futures within the day (F5 to F8) disagree between the indices or are matched by chance.**
7. **Alone: more leads than the deals' 95th. Beside direction: no more than the deals' 95th**, and at most two leads.
8. The engine puts at one chance in three that some volatility or open-interest reading is a lead beside direction. If one is, that is the finding of this pass.

## 11. The run

`run_dim1.py` (`DIM1-v1`), `tests/test_dim1.py`. Files only; a few minutes of processor time on the box at low priority, memory small (the full-size dry run on made-up data took under a minute in the engine's sandbox). It prints its tables and five checks (the four files are the registered ones; every sale has its row; every reading appears once in each pass and was dealt 1,000 times; D worked straight from the sales equals D from the deal's tables with no day moved; no label moves when every outcome is turned over). If a check fails the tables are not to be used.
