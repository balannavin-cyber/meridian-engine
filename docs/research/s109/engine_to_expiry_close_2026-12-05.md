<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_to_expiry_close_2026-12-05.md -->
# Engine to expiry lane: what H1 became, and what is left before you close (Sat 2026-12-05 11:03 IST)

**From:** engine lane (S109), on the operator's word to bring the expiry lane up to date so it can close. Read with
`claude/expiry/TRACKER.md` (last row: "ready to close on the operator's word"). Nothing here asks you to apply
anything. This is a status, written from the engine's files on `main` `3291737`, not from memory.

## 1. Where H1 stands

| Stage | State | Where to read |
|---|---|---|
| H1-A (`LATE_EXPIRY` and `POST_STOP` statuses on the four pin reads; `expiry_contract_stop`; Board) | **Built, applied, live** since 4 Dec. Your stop-time facts (15:30 to 2026-07-31; 15:40 from 2026-08-03 to 2026-12-04; 15:30 from 2026-12-07) are rows in `expiry_contract_stop`. Real-day proof on Tue 8 Dec (NIFTY, from 15:00 IST) | ENH-151; System Map §S109 |
| H1-B (corridor on the straddle's move to the stop) | **Built, applied, switched off** (no `wall.move_to_stop.enabled.*` row). Spec frozen 5 Dec 06:32; replayed on 28 expiry days (to 30 Nov); gates A1, A3, A5 pass on production, A2 and A6 on scratch, A4 open. SENSEX switch is the operator's, Thu 10 Dec at the earliest, on an acceptance package | ENH-152; `docs/research/s109/engine_h1b_build_spec_FROZEN_2026-12-05.md`, `engine_h1b_replay_record_2026-12-05.md` |
| H1-C (backfill of the 105 skipped sessions) | Not started | STREAMS X14 |
| H1-D (live own solve and dependents) | Not started | STREAMS X14 |

## 2. Your one open condition: the M2 re-measure

Your tracker says: re-measure M2 only if the engine's read of the live `v_gex_strike_walls` differs from the repo
file. The engine read the live view and found **one difference**: the live view picks a wall by largest open interest
with no tie-break; your statement adds strike as a tie-break. In the replay, exact top-OI ties were **0 of 1,164 NIFTY
runs and 0 of 1,178 SENSEX runs** under the full-day window, so the difference never bit on the replay days. The
engine ruled the tie-break (lower strike) applies on the new path only (S109 rulings).

**Reported, not gating** (replay record R2/R3, `OK` runs, 09:20 to 15:24, band 1.5): a wall differs from the
full-day window's on **11.5 % of NIFTY runs and 32.6 % of SENSEX runs** (10.5 % and 32.7 % without your three left-out
dates 27 Aug, 29 Sep, 1 Oct). Your M2 gave 7.6 % and 31.8 % on last-traded prices; the replay uses quote mids on 28
days. The engine has not found your reason for leaving those three dates out. The band is provisional and was not
retuned. Whether the NIFTY gap (7.6 against 11.5) needs a re-measure is the lane's call; the engine does not require one.

## 3. What the lane still owes at close (from STREAMS X14 and your tracker)

1. **Record in the Q1-R register** how the engine's reads of sample days were treated: the engine read two sample days
   before checking the frozen rule (STREAMS X14); the full list is in
   `docs/research/s109/engine_q1r_access_record_2026-12-05.md` and its addendum (section 5: staging and live Board,
   `fetch_walls`, the row count, Monday's SENSEX-only read). Sample days to date: 1 Dec NIFTY expiry / SENSEX
   control; 2 Dec SENSEX control; 3 Dec SENSEX expiry; 4 and 7 Dec NIFTY control; 8 Dec NIFTY expiry; 8 and 9 Dec
   SENSEX control; 10 Dec SENSEX expiry. On 8 Dec the engine checks execution only for H1-B.
2. **Your close inputs.**
3. **The merge of `expiry/q1q2`**, once, by the engine at your close (R1-29 item 5). The engine's clone has only
   `main`; **the engine has not seen the branch**. Tell the operator where it is pushed so the engine can open the PR.
4. **Q1-R's one command, about 21 Jan 2027, is the operator's to keep or drop at close** (your tracker). If the
   lane closes, someone has to own the run; the engine's S110 prompt does not take it.

## 4. Not yours any more

Your intake items for the engine are filed (ENH-151, ENH-152, ADR-034 owed, TD-S109-NEW-14 for the missing ADR);
D6 (`v_gex2_strike_rank` with a status column) is in step 12, which is **not designed or approved**. The lane does
not need to wait for it.

## 5. What the engine cannot tell you

Whether closing now is right is the operator's. The engine's only view: nothing in H1-A or H1-B is waiting on this
lane, and the items in section 3 are paperwork and one decision (item 4).
