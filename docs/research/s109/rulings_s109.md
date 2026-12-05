<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/rulings_s109.md -->
# Operator rulings, engine session S109 (Mon 2026-11-30 to Sat 2026-12-05)

**Written:** Sat 2026-12-05, started 10:38 IST (clock read), at the close the operator called at 10:26 IST.

**How this file was built, and its limit.** The session's chat ran to 276 turns and was compacted once. This file was built from: the commits on `main`, the project-knowledge notes written during the session, the working files, the summary of the compacted part, and a re-read of about 45 turns of the chat. It was **not** built from a full re-read. A ruling is listed only where one of those sources shows the operator's own word. Times marked "about" come from a commit, a paste or a tracker line near the ruling, not from the ruling's own message. A ruling given in chat and not listed here is not withdrawn; the chat stays the record.

A paste, a merge or an applied statement is not a ruling (standing rule). Where the operator acted without a recorded word, the row says "by act".

## 1. Rulings

| # | When (IST) | Ruling | Carried out |
|---|---|---|---|
| **S109-A** | Tue 1 Dec, about 08:55 | The expiry-day lane (MR-EXP) is opened by approval of its row in `STREAMS.md` (PK Protocol P9 step 3). Step 12 is **not held** for that lane. Until the lane's H1 packet the engine adds no expiry-day skip that cites S62. | PR #10, `0d6b64b` |
| **S109-B** | Tue 1 Dec, 06:11 | Stage two of the V2 writer hook (flag on), under S108-D. By act: the operator appended `MERDIAN_GAMMA_V2=1` and read it back through `dotenv_values`. | First V2 rows at the 08:30 cycle, 1 Dec |
| **S109-C** | Fri 4 Dec, about 07:00 to 07:20 | For the market-timing change of Mon 7 Dec: the spot close guard follows the timing regime by date (15:14 last bar before 7 Dec, 15:29 from 7 Dec); the settled-close capture is held and the morning reconciliation reports without correcting, until the vendor's bars for the new auction are seen. The hold was approved by act (the operator ran it). | PR #11, `3722841`; crontab installed 4 Dec 17:11 |
| **S109-D** | Fri 4 Dec, about 09:00 | "Move fast, market open in 14 m": the volatility step is fixed **now**, in market run-up, outside the window for capture-path changes. An exception for an outage, not a change to the window. | PR #12, `30b6b71` |
| **S109-E** | Fri 4 Dec, about 09:20 | India VIX is taken from Dhan (index security id 21); the exchange website is dropped as a source. Standing from the same morning: **no hand calls to Dhan quote APIs during market hours.** | PR #13 `6e6d266`, reverted by PR #14 `dbe0396`, restored by PR #15 `f32463b` |
| **S109-F** | Fri 4 Dec | "Yes to all 5" on the engine's review of hand-off H1 (the expiry lane records it as R1-29): two statuses, `LATE_EXPIRY` and `POST_STOP`, on all four pin reads; the engine drafts `expiry_contract_stop`; an exact-formula gate for the corridor; the BSE stop from 7 Dec is taken as 15:30; the lane's branch merges to `main` once, at the lane's close. | H1-A live; H1-B built |
| **S109-G** | Fri 4 Dec, about 17:35 | "Fix the monitor": the contract runner is changed to judge an intraday product on any time column, then the eight `tape_live_*` contract rows are applied as intraday rows (not daily rows). | PR #16, `a5ad99d`; 8 rows applied |
| **S109-H** | Sat 5 Dec, about 04:30 | "Let's complete these": the open, doable list is worked through (run list D, V2 contract rows, H1-B). The two streams of the session are named by the operator: fixing the call and put legs (gamma V2), and the hand-over from the expiry lane. | Tasks 5, 8 done; 18d built |
| **S109-I** | Sat 5 Dec, about 05:30 | The consultant's first two rulings on H1-B are taken as the operator's. Who can see the Board: "Only me (operator) for now." "Freeze unless you have a counter." | Spec drafts v1 to v4 |
| **S109-J** | Sat 5 Dec, 06:32 | "Freeze": the H1-B build spec and acceptance rules, draft v4 (sha256 `0dffdf6053ec…`), before any replay statement existed. | `engine_h1b_build_spec_FROZEN_2026-12-05.md` |
| **S109-K** | Sat 5 Dec, about 07:05 | "Take it to consultant": the post-replay amendment is not ruled by the operator alone. | `engine_note_consultant_h1b_replay_2026-12-05.md` |
| **S109-L** | Sat 5 Dec, 07:21 | "Adopt": the consultant's replay ruling. A plausibility guard as a dated amendment; no new corridor in the 30 minutes before the stop; the band stays 1.5, provisional, not retuned; 8 Dec is not inspected; SENSEX on Thu 10 Dec stays the target, on the operator's explicit approval of a final acceptance package. | PATCH2 live; amended replay all zeros |
| **S109-M** | Sat 5 Dec, 10:26 | Session close called; end-of-session documents per protocol; before that, a note to the consultant on what the session achieved. | This close |

## 2. The consultant's rulings on H1-B, as adopted (S109-I, S109-L)

Recorded here in the engine's words; the consultant's own text is in the chat.

**First and second rulings (seven answers, four clarifications).**
- Quotes come from the stored chain; the tape is a cross-check, not the source.
- The stamp gate is dropped.
- The band multiplier stays 1.5, provisionally. It is not calibrated and is not retuned on the replay.
- Target: SENSEX, Thu 10 Dec. No mandatory shadow day.
- Order: views first, the history writer last, but before activation.
- `POST_STOP` is inclusive of the stop minute.
- The tie-break (lower strike) applies on the new path only.
- Fail closed: no wall rather than a doubtful wall; no fifth corridor state.
- Stability is tested with the anchor held, and by a separate anchor test.
- Board access for the changed corridor: the operator only (condition met, S109-I).

**Third ruling (after the replay).**
- The guard (`MOVE_ABOVE_FULL_DAY`) enters as a post-replay amendment and is described as such.
- No new corridor in the final 30 minutes before the stop, for the initial release.
- Do not inspect 8 Dec (NIFTY shadow): execution health only.
- Gates still to show before enabling: null-wall behaviour in the actual Board, Home and history writer; writer provenance fields; tests of the guard and the late rule, with precedence and rollback; the own-solve comparison and the quote-source cross-check, shown as diagnostics; a final acceptance package to the operator.

## 3. The consultant's close review (pasted by the operator Sat 5 Dec 10:32 IST)

Pasted after the close was called. **The operator gave no word on it; it is recorded, not ruled.** Its points, in the engine's words:

- No reason to reopen the H1-B design or add a research requirement. H1-A deployed, H1-B implemented and disabled, V2 beside V1: three different states, correctly kept apart.
- The own-solve comparison and the tape cross-check are diagnostics, not release gates. An incomplete one does not by itself delay H1-B; a material contradiction one actually shows must be resolved before activation; an unperformed comparison is never presented as support.
- The 1.5 multiplier is left unchanged.
- Four checks before 10 Dec: (1) Mon: the history writer persists its new fields; separately, whether days are missing from the V2 history. (2) Tue: H1-A's real status and suppression, without reading reserved Q1-R outcomes. (3) Before activation: the production rollback demonstration and null-wall handling on Board and Home. (4) Wed: one acceptance record, pass / fail / unverified per original gate.
- One qualification: Monday's ordinary-day writer test does not prove the expiry-specific branch; its fixture evidence is to be identified separately. **The engine's answer, for the package:** the writer has no expiry branch of its own; it copies what the wall view returns. The view's null-wall cases are covered by scratch fixtures. A run of the writer against a row with `window_kind = UNAVAILABLE` has not been made and is **unverified**.
- 10 Dec is a target for the operator's approval, not an automatic switch-on.
- The 105-session historical backfill and the live own-solve stay separate workstreams.

The review speaks of 26 and 27 Nov as the V2 days to check. That came from the engine's note, which was wrong on the dates; the note is corrected (27 Nov and 30 Nov).

## 4. Standing practice adopted in the session (proposed for CLAUDE.md; not yet a rule)

1. Every new function, view or table revokes from `PUBLIC`, `anon` and `authenticated` **by name**. `REVOKE … FROM PUBLIC` alone leaves the platform's default grants in place (found 5 Dec on the H1-B function and view; closed the same sitting).
2. The scratch database should carry the platform's default grants before a rehearsal, so a rehearsal can show such a leak.
3. Any engine read of a day from 2026-12-01 is checked against section 7 of the frozen Q1-R pre-registration first, and entered in the access record.
4. After a Board promote, every named surface is opened on live, not one page.
