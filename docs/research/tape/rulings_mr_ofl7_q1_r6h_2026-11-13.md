# MR-OFL7 rulings: Q-1 and R6-H (Fri 2026-11-13, operator)

| Id | Ruling |
|---|---|
| Q-1 | **Accept as built.** A drop-triggered epoch bump re-emits every row of that symbol (107,770 re-sent vs ~15,700 base rows on 11-06). Advisor condition carried with it: a measured upsert-cost gate before stage 2b (the Phase B per-run volume report is the evidence). No silent redesign; if the gate fails, options are re-emit only rows whose key survives, or keep the id per key. |
| R6-H | **Yes.** Newest epoch per (trading_day, symbol) = the epoch of the row with the latest `as_of` across cycle, events and wall; labels exempt; tie rule asserted. To be written into plan section 15 and the Lovable `/tape` prompt update (`wall` lowercase). Plan section 15 item 1 is in commit `56bf055`; the Lovable prompt update is still owed. |
| Item 14 (plan 15) | The "18-run matrix" is 9 gate invocations; the operator accepted it on 2026-11-11 ("Matrix is 9 runs, accepted."). Recorded in plan section 15 item 14. |

Releases the hold on: CC merge of `821f36a`, `d170a38`, `88912ef` into the Phase B tree (done), then the operator-run matrices (done, PASS). Phase B committed as `56bf055` and pushed to `tape-staging` and engine `origin` (`tape/live-l2`) on 2026-11-13.

## Rulings still owed from the operator (not yet given)
- **CPUQuota** (advisor recommendation, not a ruling: 100% with `Nice=10`, measured on the box before 2b).
- **Upsert-gate method and thresholds** (real figure from the 2b rehearsal against `tape_w`; scratch Postgres on Local is a lower bound only).
- R-D stage 2, R-H (carried from earlier sessions).
