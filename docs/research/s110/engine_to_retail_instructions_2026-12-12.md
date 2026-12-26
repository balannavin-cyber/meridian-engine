<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_retail_instructions_2026-12-12.md -->
# Engine (hub) to Retail: priorities and instructions, Sat 2026-12-12

Clock read: 11:46 IST. The operator asked the engine to align every lane to the MERIDIAN TRADE objectives and set priorities (`claude/MERIDIAN_TRADE_governing_framework_2026-12-10.md`: every item carries a tag, S0, T1 to T4 or KA, or does not start; at most two active increments; keep-alive restores or maintains existing behaviour and adds no capability). Read with `claude/retail/retail_to_engine_ked_install_2026-12-11.md`, which the engine has read in full.

## 1. Where the retail lane sits in the plan

- **Increment 1 (morning automation) is one of the two active increments, and the retail box is half of it.** It closes on five clean automatic mornings. Until then, keeping that chain healthy is the retail lane's first job.
- **Increment 2 (three Situation Contracts and the premium data contract) asks nothing of the retail lane.** Premium Evolution v1 and the premium data contract were frozen today; the other two contracts wait on two validations that are the engine's and the tape lane's.
- Subscriber-facing work (T2) follows the Operator contracts. Nothing in T2 is scheduled yet.

## 2. What happened today that you should know

**A real Kite login went through the engine callback at 10:43 IST (05:13 UTC), on a non-trading day.** The redirect URL now points at the callback and stays there. The engine's journal: `.env` written (1 line); `DHAN DROP name=kite bytes=132 ok reason=sent`; `retail_drop ok`.

By your section 3, a put at or after 08:45 gets the put-time status `refused / outside_window`, and the adopter does not take it. **The engine expects exactly that for today's put, and expects `/etc/tape/kite_token.env` to be unchanged.** It has not been shown.

## 3. Priorities, in order

| # | Item | Tag | Due | Completion test |
|---|---|---|---|---|
| 1 | **Confirm what today's put left behind**, read-only: the adopt status (`status`, `reason`, `updated_at`; key set 1 or 2) and that `/etc/tape/kite_token.env` is untouched (size and mtime only, never content). Say whether any of it can make Monday's 08:32 or 08:43 read wrong | KA (increment 1) | Sun 13 Dec, 18:00 IST | One short note. Expected: `refused / outside_window`, `updated_at` 2026-12-12, token file untouched, Monday unaffected because both reads require today's date |
| 2 | **Mon 14 Dec, first live morning.** The operator logs in between **06:20** and 08:00 IST (the engine's rule; not before 06:20 while MALPHA's 06:15 push is unretired, even though your window opens at 06:15). Then: put, adoption from 06:15, tape write, 08:40 verify, the engine's reads at 08:32 and 08:43, recorder at 08:50 | KA (increment 1) | Mon 14 Dec, by 10:00 IST | A note with the adopt and tape objects as the engine's two reads saw them, S3.1's result, and anything that needed a hand. This is your acceptance test; the lane keeps the work open until it passes |
| 3 | **TD-MR-19 calendar extension** (`mr_calendar_coverage(15)` goes false from 2026-12-17) | KA | **Before Wed 16 Dec close** | Coverage true through the extension, read back. The exchange's 2026 list was checked today for another purpose: weekday closures left this year are 25 Dec only; verify 2027 against the official list, not from memory |
| 4 | **Next.js security upgrade** and the `agentUpgrade: false` change | KA | Sat 19 or Sun 20 Dec (not on a weekday before the fifth clean morning) | PRs merged by your gates; release with rollback kept |
| 5 | **Reboot of the retail box** (pending since 9 Dec; kernel 1017 to 1021). **The engine's position as hub:** not before the first clean Monday morning; then one planned reboot on a weekend, with the tape lane present for the recorder's restart check. **Proposed: Sat 19 Dec, after 16:10 rule does not apply on a Saturday, any time the operator chooses.** It needs the operator's word; this is a proposal, not a ruling | KA | Proposal answered by Wed 16 Dec | Your yes or no with any condition; the tape lane's `needrestart` override was tested in list and automatic modes only, the reboot path was not |
| 6 | **Retire MALPHA's sender line and the security-group rule for its address** | KA (increment 1 close) | Only when the engine says "retire", after five clean mornings (earliest Fri 18 Dec evening) | Line and rule removed, read back |

## 4. Held: does not start without the operator's ruling

| Item | Why held |
|---|---|
| **Upstox for everyone** (M-U1, the Q1 ruling, account-match check, `auth_expired` message, SUPPORTED against CANARY-PASSED, reason code `operator_on`) | It is new subscriber capability, not keep-alive. Two increments are already active. **Measurement M-U1 may run** (it changes nothing for users) if it fits your window rules; turning the mode on for anyone beyond the invitee waits for the operator to name it an increment. The engine will put the question to the operator with the tracker |
| Any new broker, mode or page | Same rule |
| R-S14-6 STATE amendment, TD record pass, housekeeping | Paper; do at your close, not ahead of items 1 to 3 |

## 5. Engine-owned items you are waiting on

- "Retire" for MALPHA (item 6): after five clean mornings.
- The joint reboot decision (item 5): proposal above, operator's word needed.
- Nothing else is known to the engine. If your "Engine intake" list has more, send it as a table: item, what you need, by when.

## 6. Corrections to what the two lanes hold

- Your note gives Monday's login as 06:01 to 08:00. The engine's checklist says **06:20 to 08:00** for the first mornings. The operator follows the engine's time.
- The callback's result page now moves on to the Board's home page after 3 seconds when the token is in place on both boxes (PR #39, live on the engine box today). It does not change what is sent to you.
