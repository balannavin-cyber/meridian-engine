# MERIDIAN TRADE experiment register — addendum 24 (CARRY-1 registration)

Written Wed 16 Dec 2026 15:41 IST by the engine lane, BEFORE any CARRY-1 run. No CARRY-1 number exists yet.

## 1. What is registered

| Field | Value |
|---|---|
| ID | CARRY-1 — "is the premium left worth the risk of holding?" (hold or close at a fixed decision point) |
| Mode | Evaluation of one discovery lead (EXPLORE-1 Clue A: recent realised-over-implied movement). Used weeks, so every result is EXPLORATORY. |
| Frozen text | `meridian_trade_CARRY1_hold_or_close_v1.1_FOR_FREEZE_2026-12-16.md`, sha256 `2b31d4f939cacb2d140d71d48b7b7c951b502841b07b2d1b0e3f313df68e654d` |
| Ruling | Operator, 16 Dec 2026 15:30 IST: "Freeze". v1.1 carries the consultant's five corrections to v1. |
| Git home | `docs/research/s110/` (text), `merdian_compute/situations/carry.py`, `run_carry1.py`, `tests/test_carry1.py` |
| Patch | `s110_carry1.patch`, sha256 `88AF1E13522BC8C5B13AEF147441ACFA86F7EA13ED89D02E2F74FF9AFE329D6F`, on `main` `0c88796` |
| Window | Sessions from 24 Aug 2026 to the day before each index's first reserved day (code: `X1.WINDOW_END`). No reserved index-day is read, so no Q1-R access entry is needed. |
| Order | cuts (12-month file, no outcome in it) → stage 0 (counts and comparability, no outcome) → stage 1 (section 8) |

## 2. Readings made while building (none is a new parameter)

- R1 A mark is the first cycle at or after the stated time, within 10 minutes, that has a run. If a leg has no usable quote there the mark is UNKNOWN; a later cycle is not searched.
- R2 Closing observation: last cycle from 15:15 to 15:30 with usable quotes on both legs. Opening observation: first at or after 09:20.
- R3 Spot at a quarter-hour mark: last stored spot at or before the mark, not more than 5 minutes old.
- R4 At-the-money volatility: mean of put and call Black-76 volatility at the strike nearest spot (one if only one solves).
- R5 IV-UP on the first session of a week is UNKNOWN (no earlier session in the week's data).
- R6 A policy whose exit mark is UNKNOWN has no result for that position; it is counted, not filled in.
- R7 Upper-third cut of n sorted values = smallest value of the top third, `sorted[n - n // 3]`.
- R8 (runner) Tables by sessions remaining are written to the output file for every discriminator; the RQ lines are also printed.
- R9 (runner) The cuts stage refuses any file whose sha256 is not the pin study's run file (`305dc48d…f7cd9f`); stages 0 and 1 refuse to start without the cuts file.

## 3. Checks before the run

Sandbox, Python 3.13 and 3.10: 13 of 13 cells pass; 18 of 18 planted defects caught. Each cell states what would make it fail (rule 0). Planted defects cover: liability at the wrong side of the quote; spot read after the decision; step ending at the wrong time; opening observation from the wrong day; overnight part signed wrongly (parts do not sum); charges counted twice; RQ from 5-minute changes; flag ignoring the fixed cut; cut = median instead of upper third; indices sharing a cut; missing quote searched for later; non-positive stress kept; puts and calls pooled; steps counted as independent; adverse condition dropped; weekly line ignored; planned exit moved; close-on rule firing on an unflagged decision.

Not covered by a planted defect, stated: the database reads in `run_carry1.build` (reused, already-run code paths from CO-1, PA-1 and X4) are exercised only by the live run; cell E1 runs both reports end to end on a synthetic week.

## 4. What the words will mean (unchanged from the frozen text)

SEPARATES: at least 7 weeks holding both kinds of step, the week count meets the binomial line, and the adverse share is larger when flagged. NOT SHOWN: otherwise. INADEQUATE: fewer than 7 such weeks (economics still printed). No threshold is tuned after the read. A failed or inadequate result is recorded as such.

## 5. Limits known before the run

About 13 expiry-weeks an index; one-lot research positions, not a portfolio; margin not measured; the stress loss is a model value; the 12-month cuts come from a 15-minute file whose volatility column is the pin study's, so stage 0 prints a comparability check and flags LEVEL SHIFT.
