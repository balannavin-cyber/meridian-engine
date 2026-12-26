<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/S110_close_inputs_HANDOVER_addendum3_2026-12-23.md -->

# S110 close inputs: hand-over addendum 3 (a ruling and a calendar fix, 23 Dec)

Engine lane, Wed 23 Dec 2026. Clock read 09:25 IST before writing. **Not the close.** It records one ruling of the operator and the fix lane's calendar change, and what they alter for the engine. Not yet in git.

## 1. Ruling: an exception to the box window

| Item | Record |
|---|---|
| Rule | Capture-path changes on the production box go in the 16:30 to 07:45 IST window |
| Exception | On Wed 23 Dec at about 09:15 IST the operator allowed TD-FIX1-NEW-1 to be applied in market hours |
| Reason given | The change alters only the verdict for 25 Dec; today's gates read today's open row, which is untouched; the 08:00 seeder had already run |
| Scope | This one change only. The window rule and the research rule (no test or research run on the box 08:30 to 15:40 IST on trading days) stand as they were |
| Source | Reported by the fix lane (FIX1) and relayed by the operator. The operator's own wording of the ruling was not seen in this chat |

## 2. TD-FIX1-NEW-1 (25 Dec 2026 was held as an open day)

| Step | State | How known |
|---|---|---|
| Engine review of the patch description, 23 Dec about 09:07 | Approved with one change (the UPDATE also clears `close_time` and `final_eod_ltp_time`) and one count check on test H2 | This chat |
| PR #107 merged, `main` at `668a5a2` (parent `4ac56ba`; commit `855cc63`); two files: `trading_calendar.json`, `tests/test_trading_calendar_holidays_2026.py` | Done | Read by the engine from `origin/main` |
| Holiday test on `668a5a2` | `CALENDAR 2026 PASS (4/4)` | Run by the engine in the sandbox |
| Production box at `668a5a2`; rule engine prints 25 Dec open False, today open True | Done | Fix lane's report, not seen by the engine |
| UPDATE of the 25 Dec row (engine's form; all three time columns accept null); read-back 23 to 28 Dec: 23, 24, 28 open, 25 closed with times null and name Christmas, 26 and 27 untouched | Done | Fix lane's report, not seen by the engine |
| Closing read after the Thu 24 Dec 08:00 seeder run (25 Dec still closed) | **Open** | Fix lane owns it |

FX-01 for 25 Dec: fallback F1 (no Kite login that day), agreed. The code gate is the fix lane's, before the next weekday holiday.

## 3. What changes for the engine

- **`main` is now `668a5a2`, not `4ac56ba`.** The MP-1 commands given on 22 Dec said to expect `4ac56ba` after the pull on Local; the expected value is now `668a5a2`. The patch itself is unchanged (`s110_mp1.patch`, sha256 `490C71AC…85797E`). The engine applied the MP-1 commit on `668a5a2` in the sandbox: `MP1 PASS (4/4 cells; mutants caught 32/32)` and `CALENDAR 2026 PASS (4/4)`.
- **Q1-R.** With 25 Dec closed, the controls of the NIFTY 29 Dec expiry are Thu 24 and Mon 28 Dec (fix lane's statement; the engine has not yet entered it in the access register).
- **Still PK-only:** register addenda 110, 111, 112, the MP-1 text, and this file.

## 4. Open items raised by the fix lane

| Item | Owner | State |
|---|---|---|
| TD-FIX1-NEW-2: 2027 holidays in `trading_calendar.json`, before about 12 Jan (26 Jan 2027 is a NIFTY expiry Tuesday inside Q1-R) | Fix lane | Open; waits on the exchange's 2027 list |
| `trading_calendar.close_time` reads 15:30 on open days though the session has run to 15:45 since 7 Dec | Fix lane | Being checked: which readers use the column, before it is called a defect |
| H2 wording: the test's expected set should hold 16 dates (15 of the circular plus 15 Jan) | Fix lane | Not answered in its report |

## 4a. Rulings of the operator, 11:27 IST 23 Dec ("all as recco'd")

Given on three points the engine put to him after the fix lane's batches 4 and 5:

| Point | Ruling |
|---|---|
| NIFTY 21 and 22 Dec, whose Board figures the engine saw without an entry (access addendum 29, Part A) | The engine had offered two courses and named neither as its recommendation. It reads the ruling as: passed to the expiry lane, which owns Q1-R. Until that lane answers, the engine reads nothing further on either day |
| Start of the futures snapshot job (now 09:30) | No change before the Q1-R look in early February. The Board shows "not measurable yet" meanwhile (FX-52) |
| Register v0.1 and the FIX1 brief in the `claude/` root | The fix lane may copy both into `claude/fix/`. The root copies are deleted only on a further word from the operator; none has been given |

Also on 23 Dec: MP-1 frozen at 09:47 and run at 10:23 in market hours on the operator's exception (register addenda 113 and 114).

## 5. Not verified by the engine

- The box state and the table rows in section 2 (taken from the fix lane's report).
- Whether any engine research code reads `close_time` or the 15:30 figure. The engine's own stage code uses fixed times of its own (for example 15:10 and 15:30 in MP-1), set in frozen texts; a check of those against the 15:45 session is owed before any test is run on a day after 7 Dec.
