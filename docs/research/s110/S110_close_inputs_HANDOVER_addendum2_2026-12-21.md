<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/S110_close_inputs_HANDOVER_addendum2_2026-12-21.md -->

# S110 close inputs: hand-over addendum 2 (the delta after PR #100)

Engine lane, Mon 21 Dec 2026, 12:47 IST (read from the clock). **Not the close.** It covers only what happened after `S110_close_inputs_HANDOVER_2026-12-21.md` (PR #99) and its addendum 1 (PR #100, main `a3008b5`), from 10:45 to 12:46 IST. Read those two first; nothing in them is repeated here.

## 1. What to tell the next session to get started

Paste this as the opening message, with the three hand-over files named:

> You are the engine lane (the hub) continuing S110. Read, in this order: `claude/S110_close_inputs_HANDOVER_2026-12-21.md`, its addendum 1, and its addendum 2. Then read register addenda 95 to 100 and Q1-R access addendum 25. Do not start the documentation close until I say so. All standing rules in the hand-over file apply: plain English; no secrets; nothing read on a Q1-R reserved index-day; every test registered and frozen by my written "freeze" before it runs; commands numbered with the box and shell named; nothing deleted from project knowledge without my approval. First task: tell me in a short table the state of the three open research lines (opening candle, gamma, the Open Read) and what you propose next. Then give me tomorrow's NIFTY margin-reading commands if the exchange file is published.

What the next session must know at once:

| Item | State |
|---|---|
| Git `main` | Holds everything up to the Open Read build (register addendum 99). The merge commit of that last pull request was not pasted and is **not verified here**; the box ran the code, so it is on `main` |
| **Not yet in git** | Register addendum 100 (the Open Read result) and this file. Both are in project knowledge. They ride in `s110_handover2.patch` |
| Box | Nothing of the engine's is running |
| Q1-R | Unchanged. No reserved day was read. Last access record is addendum 25 |
| Frozen texts run today after the hand-over | OPEN-1G and OPEN-READ-1; both verdicts MIXED |

## 2. What happened (10:45 to 12:46 IST)

| Time | Event | Record |
|---|---|---|
| 10:45 | `/tape` on Marketview read with the operator, SENSEX only; NIFTY was held in all four places. OFL's free-day entry for 21 Dec confirmed in place | Access addendum 25; register addendum 95 |
| 10:47 | OPEN-1G (gamma sign) written for freeze | Text sha256 `f8a56dad…2b2a8c75`; addendum 95 |
| 10:49 | Operator asked for each tile of `/tape` to be explained; done in chat; later given to him as a file for his own reading (**not in project knowledge, by his instruction**) | none |
| 10:53, 10:56 | Two layout probes of `hist_gamma_metrics` pasted (names, counts, times) | Addendum 96 |
| 10:59 | OPEN-1G built ahead of the word: 4 cells, 30 of 30 planted faults | Addendum 96; patch `s110_open1g.patch` `090BEB3F…7068B1A3` |
| 11:08 | Operator merged (main `51e06af`) and ran it. **The word "freeze" was not written first** | Addendum 97 |
| 11:11 | OPEN-1G result: **MIXED** | Addendum 97; result file sha256 `072091a6…c91d75af` |
| 11:15 to 11:25 | Operator's questions: were readings point-in-time (yes, almost all); one parameter or all together (one at a time). Operator: this "should be able to read the positioning the way it is intendd to be". Ruled: no probe of the untouched months; no tape; four families approved ("Yes.") | Addendum 98 |
| 11:28 | OPEN-READ-1 (the Open Read) **frozen** ("freeze") | Text sha256 `b0c72c44…b4014dfd`; addendum 99 |
| about 11:45 | Built: 3 cells, 45 of 45 planted faults | Addendum 99; patch `s110_openread1.patch` `CADE53E5…F77511F8` |
| 12:35 | Run by the operator in market hours; result: **MIXED** | Addendum 100; result file sha256 `02af5025…4226c291` |

## 3. The two results in one paragraph each

**OPEN-1G.** The sign of net gamma just before 10:00 does not tell when the first-45-minutes rule works. Year NIFTY supports (+1,036 an entry), year SENSEX is against (-886), both thirteen-week cells are too few. Pooled D is +27 against a shuffle line of +1,063. It does not explain why the rule worked in the first half of the year and failed in the second.

**OPEN-READ-1.** The first read of several parameters together, each watched over 09:15 to 09:55. Four families (gamma, structure, futures, breadth), equal weight. NIFTY D +662, SENSEX -2,031, pooled -769 (beats 25.3 per cent of shuffles). Seen for description only: futures pointed the claimed way on both indices; structure pointed the opposite way on both, but that is confounded with the calendar, because pin and wall history starts in early October.

## 4. Next steps, in the order the engine proposes

1. **Operator to confirm** that his merge and run of OPEN-1G stood as its freeze (asked at 11:11; not yet answered).
2. **Apply `s110_handover2.patch`** so addendum 100 and this file reach git.
3. **Tomorrow's NIFTY expiry-day margin reading** (Tue 22 Dec, before the open; TD-MG1-NEW-2). Commands are owed this evening once the exchange publishes its file. Chat and project knowledge receive broker-minus-computed differences only.
4. **Decide the next read.** The engine's proposal: rewrite the Open Read's question for a seller ("will the opening move hold, meaning not be reversed, to expiry") and score it only on entries not used today. The practical way is a script that writes the read each morning with no result attached, on each index's free days only, and is scored once enough new entries exist. This needs a new registered text and the operator's freeze. **Nothing is to be turned round, dropped or reweighted on the thirteen weeks.**
5. **Still registered and undefined:** OPEN-2 (add the other side later on a read); the operator's daily strong-candle test (offered, not registered).
6. **Hub items carried, unchanged:** see section 9 of the hand-over file. Added today: ask FOI to confirm the unit of the SENSEX futures contract count on `/tape` (about 2,200 contracts shown at 10:45).

## 5. Additions to the close inputs (to be merged into the lists in the hand-over file)

**Experiments to enter in the compendium:** OPEN-1G (MIXED); OPEN-READ-1 (MIXED).

**Lessons proposed for the Assumption Register (section D):**
- Almost every MERIDIAN reading tested in S110 was a single snapshot of one parameter. Of six both-index leads in PM-1 stage 2, five were readings of movement. A read should say whether each input is a state or a change over a stated window.
- A composite that adds families with equal weight cancels when the families disagree in direction; each family's direction must be argued from the trade actually taken. The Open Read asked a buyer's question ("does the move carry") of a seller's trade.
- When a data source starts part-way through a sample, "the source speaks" and "the later period" are the same entries; a family effect cannot be told from a calendar effect.
- A run was made before the written "freeze" (OPEN-1G). Run commands should not be given before the word is on record, even conditionally.

**Tech-debt candidates:**
- `market_breadth_intraday` and `market_spot_snapshots` are read without a stored-at time; a "known by" rule cannot be applied to them.
- The newer gamma calculation stores no flip level, so a flip crossing can only be read through a change of sign.

**Enhancement candidate:** a daily "situation read" writer (the read recorded each morning, results joined later), as the forward test bed for the Market Situation Engine.

**Files added to project knowledge since addendum 1 (all engine, `claude/` root):** access addendum 25; `meridian_trade_OPEN1G_gamma_sign_v0.1_FOR_FREEZE_2026-12-21.md`; `meridian_trade_OPENREAD1_open_read_v0.1_FOR_FREEZE_2026-12-21.md`; register addenda 95 to 100; this file. Project knowledge now lists 453 documents; its size was not measured. The prune still comes first at the close, and nothing is deleted without the operator's approval.

## 6. Not verified

- The pull-request numbers and merge commits for the OPEN-1G and Open Read patches (only `51e06af` was seen, in a box pull).
- The unit of the SENSEX futures contract count on `/tape`.
- Whether intraday futures open interest exists for the thirteen weeks (not checked with FOI; the Open Read used the previous session's official figures).
