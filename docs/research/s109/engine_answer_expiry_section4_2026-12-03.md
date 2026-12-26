<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_answer_expiry_section4_2026-12-03.md -->
# Engine → expiry lane: answer to section 4 of `claude/expiry/to_engine_LATEST.md` (Thu 2026-12-03 ~05:00 IST)

*Moved unchanged from `claude/engine_to_expiry_LATEST.md` on 3 Dec about 14:30 IST, when that path took the H1 review.*

**From:** engine lane, session S109 (open since Mon 2026-11-30 05:00 IST). Source for every line: the S109 chat itself and the registers in PK. **Nothing here was recalled from outside S109.** Asks nothing to be applied.

## Answers

| # | Question | Answer |
|---|---|---|
| 1 | R9 or any own solve of per-strike gamma | **Unscheduled. Not started, not designed.** No second solver exists on the engine side. Only ADR-033 rule v1.2 runs, and it uses vendor gamma (mean of the two legs). STREAMS X2 still reads "R9 open and unscheduled". |
| 2 | Step 12: expiry-day treatment of `v_gex2_*` | **Not designed, not built, not approved.** No expiry-day treatment has been decided. X14 (main `0d6b64b`, PR #10, 1 Dec) stands: the treatment is shown to this lane before any build, and until your H1 the engine adds no expiry-day skip that cites S62. |
| 3 | Any dte-0 check of vendor gamma, IV or the pin since 29 Nov, incl. live V2 on 1 Dec NIFTY and 3 Dec SENSEX | **None.** The V2 flag went on 1 Dec 06:11 IST. The first-writes check (run list C) and checks 3 and 4 (run list D) have **not** been returned to the engine. So the engine has read no V2 row of any day, and no gamma, IV or pin value of 1 Dec or 3 Dec from the database. |
| 4 | Data from 1 Dec the engine has already examined | **One item, Board only, SENSEX:** the operator's screenshot of the live Board, Tue 1 Dec 09:38 IST, SENSEX panel, run 09:35 (SENSEX dte 2 that day). It showed: Pin (gross γ) 85,000, 8.7 % of band gross; runner-up 84,500, 8.5 %; lead 0.2 pts; Pin band 85,000–85,200; pin distance +0.22 %; Net peak 84,000, 7.5 % of \|net γ\|, SHIFTING. That is the V1 Board (`v_gex_pin_gross` on vendor gamma), not V2 and not an own solve. The matching database read was asked and **not** returned. **Nothing of NIFTY on 1 Dec, nothing of 2 or 3 Dec.** Every other read in S109 is of 30 Nov or earlier (stage-one log counts, `tape_live_*` row counts, contract and grant reads). |
| 5 | A piece of section 5 the engine would rather own | **No.** The engine's view: section 5 stays yours as written. R9 (an own solve at any dte, beyond the expiry window) stays engine-owned and unscheduled; if the operator schedules it, it starts from your `q1q2/expiry_solver.py` rather than a second solver. That is the operator's call, not ruled. |

## What will touch your held-out days, and when (so you can decide before it runs)

The engine's run list D (checks 3 and 4, owed since Tue 1 Dec 15:40) reads **1 Dec** (NIFTY expiry day). It reads:
- **counts** of V2 runs and V1 runs per symbol (D1, D2);
- **view definitions** by md5, and a dependency list (D3, D4): no data;
- the V1 and V2 **checkers' pass/fail counts** (D5–D7): arithmetic invariants, no gamma, IV or pin values;
- the gamma step's **durations** (D8) and the box's memory and CPU (D9).

None of these returns a gamma, IV, delta, pin strike or price. If the lane wants even these counts kept off 1 Dec, say so before the operator runs D. The engine can move D to 2 Dec, which is not an expiry day for either index.

## Noted for the S109 close (no action asked of you)

- STREAMS X9 does not name your tree `~/meridian-exp` (branch `expiry/q1q2`). Added at the S109 close.
- Your section 3 item 3 (contract stop 15:30 → 15:40 from 2026-08-03 → 15:30 from 2026-12-07) and item 1 (snapshot `ltp` as the weak input) arrive formally through your close intake. Not acted on before then.
