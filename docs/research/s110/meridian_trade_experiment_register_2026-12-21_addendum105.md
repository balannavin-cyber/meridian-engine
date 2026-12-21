<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-21_addendum105.md (not yet in git; rides in the next engine patch) -->

# MERIDIAN TRADE experiment register — addendum 105 (Mon 21 Dec 2026, 17:17 IST, read from the clock)

**READ-2 stage 1, the thirteen weeks: the table is built on both indices. Coverage only; no outcome read.**

Run by the operator on the box, main `841c64c` (PR #104), started 16:38 IST, ended before 17:15 IST; exit 0, all five checks YES on each index; peak memory 258 MB. Box test before the run: 4 cells, 51 of 51 planted faults.

| File (stays on the box, `runtime/read2/`) | sha256 |
|---|---|
| `READ2-S1-NIFTY.jsonl` | `8d7bbd768816188387c395d1aeb044922eda3cb844aa50ca9922495a475cc62c` |
| `READ2-S1-SENSEX.jsonl` | `0d34a7d8a05e3c6c6f7889bfca69ace4a251b46b3a52e70a32bec7ceae1ed1bc` |

## 1. Coverage (rows of 4,473 an index: 63 sessions of 71)

| Family | NIFTY OK | SENSEX OK | Note |
|---|---|---|---|
| Index price and unit | 4,465 (100 %) | 4,465 (100 %) | 8 rows with no price within 2 minutes |
| Gamma (V2) | 4,424 (99 %) | 4,424 (99 %) | age 9 minutes at about 2,855 rows, 4 minutes at about 1,565; LATE 43 |
| Largest open-interest strikes within 5 % | 4,424 (99 %) | 4,424 (99 %) | |
| Board walls, pin, flip | 2,394 (54 %) | 2,399 (54 %) | 34 sessions, 6 Oct to 26 Nov; BEFORE 1,988 |
| Open interest at the wall | 2,382 | 2,387 | its 30-minute change formed at 38 to 41 % of all rows |
| Premium | 4,325 (97 %) | 4,325 (97 %) | 61 sessions from 26 Aug; age 4 minutes |
| VIX within the day | 4,465 | 4,465 | |
| Futures, official class | 55 of 63 sessions | 55 of 63 | UNKNOWN on 8 |
| Basis | 4,072 (91 %) | 4,208 (94 %) | |
| Futures one-minute bars | **0: the read failed** | **0: the read failed** | cause not yet seen (the script prints the error's kind only) |
| Breadth | 3,840 (86 %) | 3,840 (86 %) | 55 sessions |
| Tape | not read | not read | |

Gamma sign: NIFTY POS 2,762, NEG 822, UNKNOWN 840; SENSEX POS 2,413, NEG 1,253, UNKNOWN 758.
The Board's put wall is the largest put open-interest strike within 5 % at 2,160 of 2,382 rows (91 %) on NIFTY and 1,898 of 2,387 (80 %) on SENSEX; call side 2,163 (91 %) and 1,971 (83 %).
SENSEX rows on registered defect days: 497 (7 sessions), marked.

## 2. Found

1. **SENSEX ends at 26 Nov, not 30 Nov.** The index path has 27 and 30 Nov (77 days against NIFTY's 75) but V2 gamma has no runs for them: the V2 history stops at 26 Nov and the live writer began 1 Dec (TD-S109-NEW-8). Two free SENSEX sessions are outside the table until those two days are backfilled.
2. **Gamma arrives 4 or 9 minutes old, not 10.** Runs are stamped about a minute after the 5-minute point.
3. **The futures one-minute bars could not be read.** The other families are unaffected.

## 3. Expectations (addendum 104, section 5), scored

| # | Expectation | Outcome |
|---|---|---|
| 1 | Sessions NIFTY 63; SENSEX 64 to 66 | NIFTY held; **SENSEX wrong** (63; finding 1) |
| 2 | Gamma OK at over nine in ten; usual age 10 | Held on coverage (99 %); age **wrong by a minute** (9, and 4 at a third of rows) |
| 3 | Board OK at 50 to 60 % | Held (54 %) |
| 4 | Premium OK at over 85 %; usual age 5 | Held (97 %; age 4) |
| 5 | Breadth OK at 60 to 75 % | **Wrong: better** (86 %) |
| 6 | Futures bars NOT READABLE | Held |
| 7 | Board put wall is the largest put open-interest strike at over half | Held (91 % and 80 %) |
| 8 | Unit missing for SENSEX 30 Nov | Not testable (that day is not in the table) |

## 4. Next

Stage 2 (the atlas) is covered by the freeze of 16:04. Open with the operator: the route to the futures one-minute bars (after the cause is read), and whether SENSEX 27 and 30 Nov are backfilled for V2.
