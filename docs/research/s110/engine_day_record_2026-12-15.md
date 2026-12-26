# Engine day record — Tue 15 Dec 2026 (S110)

**Written:** 15 Dec 2026, 18:20 IST (engine lane). NIFTY expiry day; NIFTY and SENSEX both reserved Q1-R index-days. State at the time of writing; the session is open.

## Code

| PR | Merge | Content | Where |
|---|---|---|---|
| #54 | `41cbdaa` | PA-1b replay, slim day load (`PA1B-v2`) | Local, box (14 Dec) |
| #55 | `6d06900` | `S110_OI_GUARD` in `ingest_option_chain_local.py`; `tests/test_ingest_oi_guard.py` (11 cells, 13 mutants) | Local and box at 18:20 IST; box tests pass |

## Rulings (operator)

- 06:44: CO-1 v1.1 frozen; the consultant's six decisions on PA-1b ratified (`claude/rulings_s110_2026-12-15.md`).
- 07:33: the stale SENSEX open interest is to be found and fixed.
- 08:23: Fyers Prime is active; this lane runs the pull and the fix.
- 08:57: no read of NIFTY for 14 or 15 Dec; the Q1-R rule stands. (A request at 08:53 for yesterday's NIFTY positioning and a gap-up read was declined under the frozen rule; general mechanics only were given. A request at 15:02 for the engine to open the Board was declined for the same reason.)
- 10:01–10:54: by running it, approved the replacement validation gate (Fyers against carry-forward).
- 16:36: in-place fill of the chain `oi`, the original kept in `raw`, with an audit table.
- 17:14: go-ahead for the derived-table rebuild; the engine decides the order; the Dhan ticket (sent 18:12).

## Research

- PA-1b result: PROTECT-1 not adopted (`claude/meridian_trade_PA1b_protect_result_2026-12-14.md`, register addendum 5).
- CO-1 v1.1 frozen and registered (register addendum 6). Not built.

## SENSEX open-interest fault (records: the audit note and addenda 1–3)

- Cause: the vendor's reply carried the previous day's open interest in place of the live figure, SENSEX only, 16–19 Nov 2026, 167 runs over two expiries; quotes and volume live.
- Register row id 6, `SENSEX-CHAIN-OI-PREV-2026-11-16`.
- Fyers pull and load (666,130 rows). Gate 1 failed and stands as mis-specified; gate 2 and the keep rule passed.
- Chain filled 16:52 IST: 32,742 legs, read-back exact; audit table `public.option_chain_oi_repair`. Archive holds no rows for those days.
- Guard scale read 17:22 IST (26 Aug–26 Nov, both indices): highest share on a good run 0.444; all stale runs at 0.8 or above; runs at 0.8 or above on 16–19 Nov: 44, 51, 34, 38, equal to the stale counts of the two expiries added. Limit 0.70. Guard merged and on the box (PR #55).
- Open: derived-table rebuild; chain-card content check; re-read of the SENSEX 19 Nov cycle in X1, X4, PA-1, PA-1b; the same audit before 26 Aug; why the archive has no rows for 16–19 Nov; the vendor's answer.

## Operations

- Kite token refreshed by the automation; Telegram received (operator, 08:23). Clean morning two on the operator's word.
- Box before the open: `41cbdaa`, 2,348 MB available, disk 68 %, futures timer enabled, checker scheduled.
- Checker fix (PR #53) proven: `v_gex_pin_gross` OK from 09:15, both indices, all day (MISSING on 79 cycles on 14 Dec).
- End of day, 87 cycles, 32 products: futures OI 1 MISSING (09:15) and the tape cycle, label and wall cards 2 MISSING each (09:15, 09:20), first-cycle artefacts; weighted breadth NIFTY 1 STALE + 1 MISSING, SENSEX 6 STALE + 1 MISSING (78 STALE each on 14 Dec; cause of the change not established); everything else clean, including both chains and every gamma table after the 14 Dec range corrections.
- NIFTY expiry-day wall window, first live day: MOVE_TO_STOP / OK on 71 cycles with both walls; UNAVAILABLE / NO_FORWARD on 7 pre-open cycles; UNAVAILABLE / LATE_EXPIRY on 6 cycles 15:00–15:25; UNAVAILABLE / POST_STOP on 4 cycles 15:30–15:45; no zero wall on any of 88. Board Corridor tile 15:05 "window unavailable: within 30 minutes of the stop", 15:35 "window unavailable: contract stopped". PASS. Left on.
- Follow-up: two pre-open cycles (08:30 and one other) read OK with walls.

## Q1-R

- Access record addenda 11 and 12 written before their reads. Reads of reserved days returned counts, expiry dates, statuses, classifications and clock times only.
- A tape-card status read at 09:47 (statuses only) was not listed in addendum 12; it is the same table and the same kind of return as read 1 there. Recorded here.
- Board text pasted by the operator at 15:05, 15:06 and 17:14 held label text only, no strike or level.
- Owed: the ruling, with the consultant, on NIFTY 14 Dec in the sample (addendum 10).

## Next

- Wed 16 Dec: 09:20 first proof of the guard (chain cards OK from 09:20); NIFTY gross-pin parity session, then unschedule the parity job; SENSEX wall-window switch-on (the operator may run it on the evening of 15 Dec; it acts only on Thursday).
- Thu 17 Dec: SENSEX expiry; switch-day read 09:30, Corridor tile 15:05 and 15:35, read again after 16:30.
- Build order: derived-table rebuild (prove, then replace), CO-1, the re-read, the chain-card content check.
