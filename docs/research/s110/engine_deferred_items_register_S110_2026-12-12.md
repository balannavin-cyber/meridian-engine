<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_deferred_items_register_S110_2026-12-12.md -->
# Deferred items register (S110): things decided "not now", so they are not lost

Written Sat 2026-12-12 17:17 IST (clock read) by the engine lane. The operator asked how a deferred point is tracked, since such points usually fall between the cracks.

## How it works

1. **Every "not now" gets a row here**, with a trigger (the event that brings it back), an owner, and the place where it must reappear.
2. **The trigger is an event the engine already has to pass through**, never a date someone must remember: a build plan, a freeze, a session close, a dated switch.
3. **The engine reads this file at three fixed points:** when it writes any implementation plan (each row whose trigger is "implementation" becomes a named decision in that plan); at every session open (the session prompt names this file); at every session close (open rows go into `tech_debt.md` as TD entries, which is where the repository keeps them after the chat is gone).
4. A row closes only with evidence or with the operator's word that it is dropped. A new version of this file is written as a new dated file; rows are never silently removed.

## Register

| # | Item | Why deferred | Trigger | Owner | Must reappear in |
|---|---|---|---|---|---|
| D1 | **Tape labels carry no expiry column.** SC-2 reads the label's expiry from the tape wall row's key at emission (SC-2 section 5, rule 2) | Works as written; adding a column changes the tape writer | The SC-2 implementation plan | Engine decides; tape lane builds if chosen | The plan, as a named decision: keep the rule, or ask for the column |
| D2 | **Read-at-emission visibility check** for tape labels (`written_at` is the insert time; a row is visible at commit) | No engine exists to run it; the consultant made it an acceptance test, not a freeze gate | The SC-2 implementation plan | Engine | The plan's acceptance tests |
| D3 | **The versioned coverage table** behind SC-3's disclosure at selection (cells, periods, denominators from the stored M1 and M2 outputs). The first NIFTY M2 piece exists only as text pasted in chat | Belongs to the build | The SC-3 implementation plan | Engine | The plan; the piece is re-run to a file before the table is built |
| D4 | **Recorder calendar gate** (no weekday or holiday rule; a daytime start on a closed day with a valid token can record to 15:55) | No change in the recorder's first week | The tape lane's one-page plan, due Wed 16 Dec; hard date Fri 25 Dec (holiday) | Tape lane plans; operator rules | The operator's decision on the plan. Until then: no Kite login on the morning of 25 Dec; no retail-box reboot 08:50 to 15:55 on a closed day with a valid token |
| D5 | **Kite callback: no journal line for the exchange and profile steps** (seen 12 Dec: four lines for five ticks) | Cosmetic; the page showed both | Next change to the callback service | Engine | That change's patch |
| D6 | **K10: the callback's `unwritten` flag** | Small; not on the path | Next change to the callback service | Engine | That change's patch |
| D7 | **21 Oct 2026: a trading day with no capture** (chain, gamma, history 0; spot 1 row) | Cause not read | The S0 readiness matrix (the engine's next deliverable) | Engine | The matrix, as a named gap with the cause or "cause unknown" after one read of that day's execution log |
| D8 | **October 2026 SENSEX second-expiry no-bid episode** (days and runs not identified) | Not a freeze blocker | The S0 readiness matrix | Engine | The matrix, after one counts-by-day read |
| D9 | **3 Dec breadth: 31 rows short** (gap-fill does not repair partly filled dates) | Low | Session close | Engine | `tech_debt.md` |
| D10 | **7 Dec vendor zero price: cause** (guards in place) | Low | Session close | Engine | `tech_debt.md`, or closed as unexplained with the guard evidence |
| D11 | **Board pin-state labels come from the netted ranking while the Pin tile shows the gross pin** (C3); the V1 sign-dependent qualifier inventory (C5) | Needs a SENSEX-only Board look with the operator | First free SENSEX session with the operator at the Board (Mon 14 Dec is one) | Engine, operator | A keep-alive ruling: relabel, or leave with a note |
| D12 | **`p3b2` once-daily invariant job for the V2 gamma tables** (approved, not built) | Behind the critical path | After the Tuesday switch | Engine | A build and install record |
| D13 | **Step 12: seven `v_gex2_*` views and the Board's move from V1 to V2 net gamma** | Its own increment; not needed by any of the three contracts | Increment 2 frozen and a slot free | Engine | The next-increment proposal to the operator |
| D14 | **Upstox for everyone; the retail lane's path to 10 brokers** | No date from the operator; two increments active | A slot free; the retail lane's broker table | Retail lane; operator names the increment | The next-increment proposal |
| D15 | **Retire MALPHA's 06:15 push, its sender line on the retail box and the security-group rule** (K9) | Needs five clean automatic mornings | The fifth clean morning (earliest Fri 18 Dec) | Engine says "retire"; retail removes | A record of the removal |
| D16 | **Tape writer re-sends at the newest grid point** (volume, not correctness); why SENSEX bumps far more than NIFTY | A rule change, so an increment | A day record showing slow cycles or write errors from re-sends | Tape lane | A keep-alive item if it bites |
| D17 | **`/tape` page: PIN anchor (X1), and its behaviour with a NULL wall on a switch day** (front-end source not read) | Operator's decision (X1); source not on Local | The Tue 15 Dec look; the operator's word on X1 | Operator; tape lane | The switch-day record |
| D18 | **System Map says `expiry.status.enabled` exists; no such row exists** | Found 12 Dec; harmless (missing row reads as enabled) | Session close | Engine | `tech_debt.md` and the map's next edit |
| D19 | **FOI: services running from the unmerged branch `foi/live-ingest`** | Awaiting the lane's table | The FOI lane's reply (asked for Mon 14 Dec) | Engine merges with the operator | A merge record |
| D20 | **Export of the S110 project documents to git** (K11); the two superseded candidate files, the candidate and amended-clauses files, the 05:28 tracker, for the operator to delete | Paper | Session close | Engine prepares; operator deletes and commits | The close record |
| D21 | **Q1-R: the one run** (about 21 Jan 2027; window to 29 Jan; look in early February) and the merge of `expiry/q1q2` | Dated | 21 Jan 2027 | Engine | The run record |
| D22 | **Tape scoring run** (option C: after Q1-R's look) | Ruled | Early February 2027 | Tape lane | Its scoring record |
| D23 | **Board 3D IV fence still draws after the `authenticated` revoke on `v_iv_surface`** | Operator's look owed | Next time the operator opens the Board | Operator | One line to the engine; rollback is one `grant` |
| D24 | **The gross-pin rule card cannot judge "unchanged across cycles"** (the view shows the latest run only) | Accepted limit | If the gross pin gets a kept history | Engine | The SC-1 implementation plan |
