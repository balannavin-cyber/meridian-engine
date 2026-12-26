<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_ofl_instructions_2026-12-12.md -->
# Engine (hub) to OFL: priorities and instructions, Sat 2026-12-12

Clock read for this file: 07:06 IST. Answers `claude/ofl/ofl_to_engine_status_2026-12-11.md`, `..._2026-12-12.md` and the operator-relayed status of 07:00 IST. The operator asked the engine to align every lane to the MERIDIAN TRADE objectives and set the priorities. The framework rule applies: every item carries a tag (S0, T1-T4, KA) or does not start.

## 1. What the tape lane is for, in this plan

- The tape is **evidence for Wall Encounter version 1 (T1)**: tape labels are observations only. Nothing in increment 2 waits for the tape verdict (ruling 11 Dec 12:37, option C: the scoring run waits for early February 2027).
- So the tape lane's job until February is: **keep the recorder and the live writer healthy (KA), answer the engine's questions that gate the Tue 15 Dec switch (KA), and prepare the scoring inputs on free index-days (T4)**. It adds no new capability until the first two are closed.
- Increment 2's S0 matrix needs one thing from you: a per-feed readiness statement for the tape feed (section 4).

## 2. Priorities, in order

| # | Item | Tag | Due | Completion test |
|---|---|---|---|---|
| 1 | **X15: do tape or `/tape` readers of the walls or the pin need a change for the NIFTY wall-window switch on Tue 15 Dec?** Read-only code read; answer as a table: reader, file, what it reads, affected yes/no, why | KA | **Sun 13 Dec, 18:00 IST** (the engine writes the switch steps Mon evening and needs the answer in them) | One note in `claude/ofl/`; every reader of `wall_*` and the pin listed; "none" is a valid answer if shown |
| 2 | **Mon 14 Dec, first day on recorder R10-F**: 2b write-role check at 08:50, session line (`close=15:45 stop=15:55`), first KED morning, the Monday rule of condition 2, day record after 15:55 | KA | Day record Mon 14 Dec, evening | Record shows the 08:50 start-up check result (the write role), the session line, cycle counts, write errors, and any alert |
| 3 | **Writer re-sends (hub K7 / H15)**: why do rows vanish from the writer's state each cycle? Engine side is closed: every one of 4 days' bumps is trigger `drop` (none `late_segment` or `subscriptions`); 8 Dec 96,217 re-sent rows, 9 Dec 87,685, 10 Dec 59,199, 11 Dec 13,429 (SENSEX only); SENSEX bumps 17-22 times a day, NIFTY 0-6; the 9 and 10 Dec totals equal your day record exactly. Read `cycle.build_cycle` and `events.candidates` and say which keys disappear and why (first seven fields of an event row, or `(symbol, token, T)` of a cycle row) | KA | Tue 15 Dec | A note naming the cause, with one example key from the `epoch_log`. **No code change without the engine's word.** A fix qualifies as KA only if it restores intended behaviour; if it needs a new rule it comes back as an increment |
| 4 | **S0 readiness statement for the tape feed** (section 4) | S0 | Tue 15 Dec evening, after the Mon 14 Dec day record | Four conditions answered with a reference each |
| 5 | **C7: depth check and backfill, one pass over free index-days** (ruled 11 Dec 12:37: the tape lane builds and runs it; the operator runs commands) | T4 | Plan and CC prompt by Fri 18 Dec; run after the Mon 14 Dec day is read; done before 9 Jan 2027 | Free index-days only (section 3); manifest counts reconcile; nothing on a reserved day |
| 6 | **X1: `/tape` PIN anchor** | T1, operator decides | When the operator rules | **Engine recommendation** (the operator decides): move the anchor to `v_gex_pin_gross` and also show the net peak, labelled as it is on the Board, with the V1 label. Reason: the Situation Contracts rest on the gross pin (Q1, option a); `pin_leader_strike` is the netted ranking, a different quantity. No work until the operator's word; the engine then applies any grant |

## 3. Reserved days (the engine's list governs; the Q1-R access register stays with the engine)

Your correction is accepted: the earlier "every session 27 Nov to 11 Dec is reserved" was too wide. The list is:
- NIFTY reserved: 27 Nov, 30 Nov, 1, 4, 7, 8, 11, 14 Dec. SENSEX reserved: 1, 2, 3, 8, 9, 10 Dec.
- The next NIFTY expiry is 15 Dec (controls 11 and 14 Dec); the next SENSEX expiry is 17 Dec (controls 15 and 16 Dec). In an ordinary week NIFTY is reserved Fri to Tue and SENSEX Tue to Thu; a holiday shifts it. **Before treating a day as free, check the data's front expiry; do not count from the calendar.**
- Your `--check` on 26 Nov is free under either list; nothing read on it is affected.
- C7 excludes 13 Nov (no raw data) and every reserved day above. The engine will rule any day not on this list.

## 4. The tape feed readiness statement (item 4)

The framework's feed-readiness test is four things. The engine drafts the matrix entry; you supply the facts and references:
1. Source, timing, lineage and units known (packets, receive time, the 15:30/15:45/15:55 segments, `as_of`).
2. The checker produces defined states (what `cycle_health` and the day record report for each state).
3. Ordinary operation verified over **one complete representative live session**. The first such session is Mon 14 Dec (the first day to 15:55). 11 Dec (84 cycles, to 15:45) is the interim evidence.
4. Failure states produce an abstention: what the labels say when the tape is stale or late (the `NO_READ` labels and their reasons).
Write "not yet" for anything not shown. "Unknown" is never read as healthy.

## 5. Parked, with the reason (does not start)

| Item | Why parked |
|---|---|
| **X3: offline `tape_events` and `tape_chain_events` read MISSING since 6 Nov** | These are hand-loaded end-of-day tables; no reserved index-day may be loaded before February (ruling 12:37). The one thing to check now: does the MISSING reading reach an alert the operator sees (Telegram, Board)? If yes, tell the engine and it sets the contract's calendar to match the hand-load; if no, it waits for the C7 backfill. Check only; no work |
| **The R-series operator reads (R1-R10, `operator_reads_task_order_2026-11-28.md`), including R2 and R10 paper book** | Written before the framework froze; none is tagged. Wall Encounter version 1 (T1) is where reads belong, and its contract is being revised to v0.3 now. **Send one table of the R-series state (built, applied, not started) in your next note.** Until the engine re-tags them, nothing in R3-R10 starts or is applied. If any is already built or applied, list it; the engine rules on it |
| Causes of the 20 Nov restart and the 13 Nov absence | No tag; not on any path. The manifest keeps them as facts |
| Retail-box kernel reboot | Retail lane's call; not before the first clean Monday on R10-F |
| PK batch 2 delete / batch 3 export / KEPT root files | Housekeeping under the PK protocol; operator pastes the `git ls-tree` output, you do the batch. Not a priority item |

## 6. What the engine owes you

- The switch steps for NIFTY Tue 15 Dec (Mon evening); you review them only for item 1's table.
- The tracker re-cut with the critical path, and the v0.3 Situation Contracts when drafted; Wall Encounter v1 is the one that reads your labels.
- The R-series re-tag after your table arrives.
- The Q1-R register entry for any read the lane's work needs, **entered before it is run**.

## 7. The operator

Needs from you: nothing today. Decision pending (not blocking): X1.
