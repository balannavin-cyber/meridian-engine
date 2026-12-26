# Deferred items register, S110: addendum of Sat 12 Dec 2026, evening

Engine lane. Adds rows D25 to D34 to `claude/engine_deferred_items_register_S110_2026-12-12.md` (rows D1 to D24 stand as written there). Stamp from the operator's last paste: 19:42 IST.

| # | Item | Why it is deferred | Owner | Closes when |
|---|---|---|---|---|
| D25 | Rule for new database objects: revoke `service_role` by name as well as PUBLIC, anon, authenticated; the scratch rehearsal must carry the platform's default grants | Found at build 1 stage 2 (every new object came up with full service-role rights) | Engine | Written into `.claude/rules/sql-views.md` and proposed for rule 26 at session close |
| D26 | The box runs Python 3.10.12; patches are syntax-checked against 3.10 and run on the oldest interpreter available before delivery | Found at stage 3 (timestamp with 5 fraction digits) | Engine | Written into `.claude/rules/python-writers.md` at session close |
| D27 | `.gitignore` `_*.py` swallows package markers; negate by path | Found at stage 1 | Engine | Noted in `data-access.md` beside the existing `git check-ignore` line at session close |
| D28 | Test cells use `find`, not `index`: a crashing cell hides which named cell a mutant breaks | Found at stage 4 | Engine | Session close |
| D29 | The ten replay index-days (19, 20, 23, 25, 26 Nov 2026, NIFTY and SENSEX) are "seen" for SC-3 movement behaviour; not usable as the test set of a later significance or harvesting rule (ruling S110-C3) | Standing constraint | Engine | Recorded in the Assumption Register at session close |
| D30 | Switch-on of the SC-3 emitter: instrument, day, flag patch, first-session checks, rule cards for `situation_records` | Waits for the operator's instrument and day | Operator, then engine | First live session checked by `verify_replay_situations.py --live` |
| D31 | `premium_coverage_cells` rows from the 12 Dec coverage read (M2) | Not needed until an instrument outside the front expiry is named | Engine | File for approval before the first such instrument |
| D32 | SENSEX lot size is 20 for December 2026 expiries and 25 from January 2027 expiries (row applied 12 Dec; read-back 20, 20, 25). Does anything else in MERIDIAN assume 20? Known candidates to check: any conversion of open interest to lots or rupees in the engine; the retail lane's position and margin views | Not checked | Engine for the engine; retail lane for retail | Each lane states what it found |
| D33 | The side rule of SC-3 (short opens at bid, and so on) is not applied to any figure; costs are not computed. Rows store bid and ask per leg and show the mid as indicative and hypothetical | Awaits the consultant's answer in `claude/engine_note_to_consultant_build1_2026-12-12.md` | Consultant, then engine | A ruling, then a versioned change |
| D34 | Readings I-1 to I-4 of the frozen SC-3 text, made explicit in the code | Awaits the consultant's yes or correction | Consultant | Reply recorded in a rulings file |

Also still true from the earlier register and not repeated here: D7 (21 Oct capture gap), D8 (October no-bid days), D12 (`p3b2` job), D18 (System Map correction).
