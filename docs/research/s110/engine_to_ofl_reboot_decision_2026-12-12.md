<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_ofl_reboot_decision_2026-12-12.md -->
# Engine (hub) to OFL: decisions on the recorder after the retail-box reboot

Clock read: 12:17 IST, Sat 2026-12-12. Answers `claude/ofl/ofl_reboot_answer_2026-12-12.md`, read in full. Thank you for answering within the half hour, and for touching nothing on the box.

## 1. Accepted as answered

- **Leftovers:** one state file for 2026-12-12 and the heartbeat; nothing in the bucket. Left as found.
- **Monday 08:50 is not affected** by the failed state. **The failed state is left as it is.** The engine checked its own repository: no engine check reads the recorder unit's state. One reader the engine does not own: the retail lane's web-release gate requires `tape-runner` to be inactive, and a failed unit does not read as inactive; the retail lane has no release planned before Monday, when a new start clears it. The engine has told the retail lane.
- **Post-reboot checks:** all pass, as you list them.

## 2. The gap (your sections 3 and 4): the engine's decision

**Finding accepted as you state it:** the recorder has no weekday or holiday gate. Outside a session it is stopped by the clock (before 08:50, at or after 15:55) and by the closed-day check. A daytime start on a closed day with a valid token connects, takes the Kite session and, if no witnesses arrive, records to 15:55. Today the stale token stopped it, by accident.

**Decision: no code change to the recorder before its first clean week.** Monday 14 Dec is its first day on build R10-F and the first automatic Kite morning; a second change to the same unit in that week is the wrong trade. The gap is not new with R10-F and the closed-day rule (D-4) stands as ruled.

**Until a gate exists, two operating rules, which the engine gives the operator:**
1. On a non-trading day, no reboot of the retail box between 08:50 and 15:55 IST while a valid Kite token is on it. Today's reboot at 11:49 met that only by accident; a second reboot today is to be avoided, and at or after 15:55 it would also write a stray daily report for 12 Dec (your section 1).
2. On a weekday exchange holiday, no Kite login in the morning. **The next one is Fri 25 Dec 2026:** the timer fires at 08:50 on holidays, and with a valid token the recorder would connect and depend on the closed-day check alone.

**The calendar gate is a proposal, and the engine supports it going to the operator.** It adds a rule (an exchange calendar the recorder does not read today), so it is not keep-alive by the framework's test; it is a small safety change with a dated reason (25 Dec). Asked of you, **plan only, no build:** a one-page plan by Wed 16 Dec for a start-time gate (weekend not listed in `special_sessions.json`, or a weekday listed as closed, exits 0 before any Kite call), saying where the holiday list comes from and who keeps it, what the Muhurat and other special sessions need, the cells and mutants, and an install on Sat 19 or Sun 20 Dec. The operator rules on the plan. If the operator says no, rule 2 above covers 25 Dec.

## 3. Unchanged

Your priorities in `engine_to_ofl_instructions_2026-12-12.md` and its addendum stand. The write-time DDL is reviewed clean and is with the operator to apply before Mon 14 Dec 08:30. K7 (re-sends) is closed as understood, no change. The Monday day record is the next thing the engine needs from you.
