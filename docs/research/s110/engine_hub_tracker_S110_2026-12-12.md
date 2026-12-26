<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_hub_tracker_S110_2026-12-12.md -->
# Engine hub tracker (S110), Sat 2026-12-12

**Written** Sat 2026-12-12, clock read 05:28 IST. **Replaces** `claude/engine_hub_tracker_S110.md` (last updated 9 Dec;
stale; the operator removes the old copy). Built from the engine note to the consultant (11 Dec), the consultant's two
papers as adopted at 12:27 on 11 Dec, rulings parts 1 and 2, the Q1-R access register, and the lane relays.

**Who does what (operator, 9 Dec 07:00):** the engine manages progress and writes instructions to each lane; the lanes
execute and report back through the operator; the engine closes items and documents them.

**Tags.** The frozen framework says every item carries a tag or does not start. Tags below are the ones the records
state (KA = keep-alive, S0 = production stabilisation, Inc2 = increment 2). **"?" means no tag is recorded; the item
needs one before work starts.**

## A. Items from the consultant's rulings and notes

| ID | Item | Tag | Owner | State (12 Dec 05:28) | Next step |
|---|---|---|---|---|---|
| C1 | Q1: Structure Migration follows the gross pin, rebuilt from `gex_strike_snapshots` as `v_gex_strike_rank_gross` does | Inc2 | Engine | **Ruled** (a), 11 Dec 12:27 | Fold into contract SC-1 (see C10). Parity check M6 against the live pin view needs a data read: operator runs it |
| C2 | Cause labels, with `GAMMA_ELIGIBILITY_CHANGED` and `CAUSE_UNDETERMINED` | Inc2 | Engine | **Ruled** | Fold into SC-1 |
| C3 | Board pin-state mismatch (gross pin shown beside labels from the netted leader) | KA | Engine | **Half checked 12 Dec (code only).** Writer (`write_gex_cycle_history_local.py`) reads `v_gex_strike_rank` (the netted ranking); `pin_leader_strike`, `pin_state` and `held_for_cycles` come from that leader; `v_pin_board` returns those stored columns; the Pin tile reads `v_gex_pin_gross`. So the two come from different rankings. **Not yet seen:** whether the Board puts them side by side. The Board's front-end source is not in the engine clone | A Board look, **SENSEX view only** (SENSEX 11 Dec is a free day; NIFTY 11 and 14 Dec are reserved, so no NIFTY look). Browser call needs the operator present to approve. If confirmed: correct or suppress, as keep-alive |
| C4 | S108-J: heavy jobs barred in market hours; window now to 15:55 | KA | Engine | **Ruled and in force** (08:30–15:55 IST). Measurement of one representative session: not required now | Update the rule wording where it still says 15:40 (rule card and ways-of-working notes) |
| C5 | Step 12 (seven V2 views): own increment after Inc 2. Keep-alive now: V1 figures labelled V1; prominent qualifier where V1 sign decides a reading; unqualified long/short-gamma statements suppressed. No 0.05 cut without its own basis and test | KA now; own increment later | Engine | **Ruled**; the inventory of Board places that depend on V1 sign is **owed** | Inventory needs the Board source or a Board look |
| C6 | `p3b2` (V2 invariant checker), once a day after the close, new runs only | KA | Engine | **Approved**; no job exists | Read the check functions; write the wrapper and the cron line; rehearse on scratch; install after 16:30 IST. Record run time, range, failures |
| C7 | Hand-loaded tape days: option (i) backfill, outside market hours, free index-days only | S0 | OFL lane | Manifest done (2 Nov–11 Dec; 13 Nov has no raw data, noted N1). Backfill waits for the recorder build to reach its stop | OFL runs the depth check and backfill pass in one go. No reserved index-day in it |
| C8 | Wall Encounter v1: descriptive only, no probability claim | Inc2 | Engine | **Ruled** | Fold into SC-2 |
| C9 | Premium Evolution data contract | Inc2 | Engine | M1 (leg-level) **done**. M2 (structure-level) specification **frozen** 11 Dec 12:37; **query not written** | Write M2 query; rehearse on scratch; operator runs after a close. NIFTY to 26 Nov, SENSEX to 30 Nov |
| C10 | Design v0.3 amendment: measurements M5 (wall encounters by label), M6 (reconstruction parity), M7 (4 absent weekdays in `gex_cycle_history`), M8 (D-Archive manifest content); revise the three contracts and return for approval | Inc2 | Engine | v0.2 and v0.3 amendment written; **contracts not yet revised** | Revise SC-1, SC-2, SC-3 and the premium contract; send to the operator for approval. Approves no implementation |
| C11 | Tape scoring run | Lane | OFL lane | **Ruled** option C: after the expiry study's one look (early Feb 2027) | None now |
| C12 | Check of the access records for any read of NIFTY 27 or 30 Nov | Q1-R | Engine | **Done for the records held, 12 Dec 05:28.** See section C | Fold the result into addendum 5 section 16 at the next register entry |
| C13 | Send v0.2 and v0.3 to the consultant | Inc2 | Operator | Optional; not sent | Operator decides |

## B. Step 0 and other engine items

| ID | Item | Tag | Owner | State | Next step |
|---|---|---|---|---|---|
| K1 | Kite one-login callback (plan A) | S0 | Engine / operator | Installed, dormant, flag file on (20:22 IST 11 Dec). **No real login has ever gone through it** (journal read 12 Dec). Reminder set for **08:45 IST today** | Real login test today after 08:45; steps in the reminder. Then 08:32 and 08:43 retail checks run on Monday |
| K2 | NIFTY wall-window switch (ADR-034) | S0 | Engine / operator | Ruled for **Tue 15 Dec** (NIFTY) and **Thu 17 Dec** (SENSEX); both engine conditions installed | Mon 14 Dec evening: exact steps. Tue before 08:30: insert `wall.move_to_stop.enabled.NIFTY` = 1, read back, Board/Home look, rollback drill, looks at 15:05 and 15:35 (browser needs approval) |
| K3 | "Late expiry" state on the Board (15:00–15:29) | S0 | Engine | **Never seen** (SENSEX 10 Dec missed; "contract stopped" seen 15:54) | First chance NIFTY 15 Dec 15:05. Fix the SENSEX header test in the look script before then |
| K4 | Daily breadth table not updated since 4 Dec (H13) | S0 | Engine | Cause not read. None of the three contracts uses it | Read the writer code and its log; report cause |
| K5 | SENSEX rule-card row ranges out of date (chain reads "degraded" on good data) | S0 | Engine | Not started | Recalibrate ranges from measured row counts; operator applies |
| K6 | T25: cause of the vendor's zero spot on 7 Dec | S0 | Engine | Unknown; guard in place since 10 Dec | `Spot source:` counts after a close |
| K7 | H15: what makes the tape writer re-send rows | S0 | Engine | Open (28,486 of 28,544 rows on 10 Dec were re-sends) | Read the writer; report trigger |
| K8 | H16: `v_iv_surface` still grants SELECT to `authenticated` | S0 | Operator decides | Open since T22b read-back | Operator rules: revoke or keep; engine writes the statement if revoke |
| K9 | Retire MALPHA's 06:15 push and sender | KA | Engine | After five clean morning checks | Count clean mornings from 15 Dec |
| K10 | Callback result page does not flag `ok status=unwritten` | KA | Engine | Not built; the 08:32 check would catch it | Small patch to the sender; decide after K1 |
| K11 | S110 documents into git | ? | Engine | Not exported | Export at the close |

## C. Result of C12 (records read 12 Dec 05:28; no market data was read for it)

Read: the access record of 5 Dec, its addenda 1 to 5a, and the OFL manifest plan. NIFTY 27 Nov and 30 Nov appear only in:

- the 5 Dec record, section 2: `tape_live_*` rows per 5-minute mark, 30 Nov to 4 Dec (counts), and V1 checker rows by status and day, 23 Nov to 4 Dec (statuses and counts);
- addendum 2, 6.2: `gex_run_v2` distinct runs per day, 23 to 30 Nov (counts);
- addendum 4, section 10: `gex_cycle_history` span and null counts; `tape_live_label` counts from 30 Nov.

No price, gamma, pin, wall or quote of those two days is recorded as seen. The 5 Dec addendum (5.3) tried a SENSEX wall read before 26 and 30 Nov and got no rows.

**Not opened, so not covered:** the H1-B replay record (its days are expiry days, and 27 and 30 Nov are not NIFTY expiry days, but the record was not read for this check), and any S108 notes from before the 3 Dec freeze.

## D. Lanes

| Lane | Open | Note |
|---|---|---|
| OFL (tape) | Recorder extension to 15:45 and 15:55; retail-box suite; `needrestart` override test; Saturday 12 Dec install (fallback Sun 13); depth check and backfill on free index-days; log read after the 23:00 upgrade | Install is in the capture window rules: 16:30–07:45 |
| Retail | Adopter behaviour on a weekday with no drop; read the reboot setting on the retail box | |
| FOI | 15:45 vs 15:55 comparison about 14 Dec; timer tuning | Ledger label done (PR #36) |
| Expiry | Stopped 10 Dec; the engine owns Q1-R | Window to 2027-01-29; one look in early February |
| MALPHA | See K9 | |

## E. Q1-R reminders

Reserved index-days: NIFTY 27 Nov, 30 Nov, 1, 4, 7, 8, 11, 14 Dec; SENSEX 1, 2, 3, 8, 9, 10 Dec. Next: NIFTY expiry 15 Dec (controls 11 and 14 Dec), SENSEX expiry 17 Dec (controls 15 and 16 Dec). Check the data's front expiry before treating any later day as free.
