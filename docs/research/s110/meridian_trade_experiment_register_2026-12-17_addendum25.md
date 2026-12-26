# MERIDIAN TRADE experiment register — addendum 25 (CARRY-1: merge, fixed cuts, contamination read)

Written Thu 17 Dec 2026 06:55 IST by the engine lane, from the operator's pasted output. Stage 0 was started on the box at about 06:53 IST; no stage 0 or stage 1 line had been seen when this was written.

## 1. Merge and tests (evidence pasted)

- Patch sha256 on Local read `88AF1E13…FE329D6F` (matches). `git am` gave `aa8f96e`. PR #63 merged, `main` = `39dfc8b` on GitHub and box.
- `tests/test_carry1.py`: 13/13 cells, 18/18 planted defects, on Local (Windows) and on the box under `ulimit -v 700000`.

## 2. The fixed cuts (12-month run file, sha-checked by the runner; no outcome in that file)

| Index | Decision | Reading | n | Lower-third cut | Median | Upper-third cut = flag line |
|---|---|---|---|---|---|---|
| NIFTY | CARRY 14:15 | RQ | 193 | 0.87796 | 1.24841 | **1.79923** |
| NIFTY | CARRY 14:15 | MOVE | 193 | 0.00084 | 0.00135 | **0.00198** |
| NIFTY | EXPIRY-MORNING 10:00 | RQ | 53 | 0.10884 | 0.13605 | **0.21209** |
| NIFTY | EXPIRY-MORNING 10:00 | MOVE | 53 | 0.00228 | 0.00340 | **0.00501** |
| SENSEX | CARRY 14:15 | RQ | 191 | 0.85882 | 1.22317 | **1.79315** |
| SENSEX | CARRY 14:15 | MOVE | 191 | 0.00092 | 0.00137 | **0.00216** |
| SENSEX | EXPIRY-MORNING 10:00 | RQ | 52 | 0.12783 | 0.19993 | **0.27327** |
| SENSEX | EXPIRY-MORNING 10:00 | MOVE | 52 | 0.00255 | 0.00356 | **0.00582** |

These numbers are now fixed. They are not re-fitted on the CARRY-1 weeks.

Reading note (not a change): RQ divides realised variance by the variance implied for the calendar minutes the nine readings span. At 14:15 that span is 120 minutes inside the session, where movement is concentrated, so the level sits above 1 even when realised volatility is below implied. At 10:00 on expiry day the span runs from 14:00 the previous session and includes the night, so the level is far lower. The two decisions therefore have separate cuts, as frozen. RQ is used only as a rank within its own decision type, never as "realised above implied".

## 3. Contamination read (rule 13), six ranges on file

| Range | Overlaps window and fields read? | Treatment |
|---|---|---|
| 1 BREADTH-STALE-REF (Mar–Apr 2026) | No | none |
| 3 ORCH-LEDGER-FALSE-SUCCESS 21 Oct | Table not read. Its note says 21 Oct has no chain or spot rows at all | a GAP: that session is absent from its week; counted by stage 0 |
| 4 HOLIDAY-FROZEN-CHAIN 2 Oct | Yes, all fields, both indices | excluded by the cycle reader (needs more than one distinct spot in the day); to be confirmed from stage 0 counts |
| 2 SENSEX OI 25–29 Sep | Window yes; field is OI only | FLAGGED, not excluded (frozen text). CARRY-1 reads quotes and spot, not OI |
| 6 SENSEX OI 16–19 Nov | Window yes; field is OI only, "quotes are not affected" | FLAGGED, not excluded |
| 5 SENSEX spot zero 7 Dec | No (after the SENSEX window end) | none |
