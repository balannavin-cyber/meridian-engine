<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum4_2026-12-10.md -->
# Engine lane: accesses to Q1-R sample days, fourth addendum (S110, Thu 10 Dec)

**Written** Thu 2026-12-10 14:10 IST, **before** the reads in section 11 were run. It continues the access record of
5 Dec and its three addenda, which are unchanged. The engine lane owns Q1-R from today (operator, 07:47 IST).
Section 12 was added at 15:56 IST, after the reads. Section 13 was added at 17:00 IST, before its read. Section 14
records that read's result.

**Sample day in scope:** SENSEX 10 Dec is a SENSEX expiry day. NIFTY 10 Dec is not a sample day (the controls for the
NIFTY expiry of 15 Dec are 11 and 14 Dec).

**Rule applied:** a read of a sample day returns counts, times, statuses and classifications only. It returns no price,
gamma, pin, wall strike or quote.

## 10. Reads already made today (morning; all counts, times, labels)

| Time | Read | Returned |
|---|---|---|
| 07:01 | `cycle_health` for 9 Dec 15:25–15:55 (SENSEX 9 Dec is a control day) | statuses and counts |
| 07:11 | `cycle_health` at 9 Dec 15:40, non-OK rows; `option_chain_snapshots` runs with spot ≤ 0 since 7 Dec 16:00 | product names, reasons with row counts and times; an empty result |
| 08:33 | `cycle_health` UNKNOWN rows of 9 Dec; `gex_cycle_history` span and null counts; `tape_live_label` counts by label and reason; `tape_live_cycle` rows per grid point on 9 Dec | names, dates, counts |
| 08:46 | `data_contracts` read-back for the tape cards | counts |

## 11. Planned: the live Board, SENSEX, 10 Dec, by the engine in the operator's Chrome (operator's request, 14:08 IST)

- **When:** about 15:06 and 15:36 IST.
- **Why:** to verify the expiry run status on a SENSEX expiry day. The diagnostic pins should be hidden as "late
  expiry" from 15:00 and as "contract stopped" from 15:30.
- **How the rule is kept:** the page is not read as text and no screenshot is taken. A script run in the page returns
  only:
  - whether the SENSEX view is selected and shows 0 days to expiry (true or false);
  - which of the fixed status phrases are present ("late expiry", "contract stopped", "stop time unknown");
  - whether a test-override banner is present (true or false).

  No figure from the page enters the chat or any record.
- **A setup run at about 14:10 IST** opens the Board on its default NIFTY view (not a sample day) to obtain the browser
  permission. It returns the same booleans only.

## 12. What was actually run (recorded 15:56 IST)

| Planned | Actual time (IST) | Result |
|---|---|---|
| Setup run, NIFTY view | 14:11 | Page loaded; NIFTY view; no status phrase; no test override |
| SENSEX look, "late expiry", 15:06 | **not run** | The browser call waited for the operator's approval and was closed unanswered. No read took place. |
| SENSEX look, "contract stopped", 15:36 | **not run at 15:36** | The browser call waited for approval for about 16 minutes; the next call was declined at 15:52. No read took place. |
| SENSEX look, "contract stopped" (operator said "go" at 15:53) | 15:53:55 | SENSEX button clicked; phrase present: "contract stopped" only; no test override; view returned to NIFTY |
| Confirming run, same script shape | 15:54:16 | Before the click (NIFTY view): no phrase. After the click (SENSEX view): "contract stopped" only. Back on NIFTY: no phrase. So the phrase belongs to the SENSEX view. |

- **Finding:** at 15:54 IST on the SENSEX expiry day the live Board showed "contract stopped" on the SENSEX view and
  nothing on the NIFTY view. This is the expected state after 15:30.
- **Not verified:** the "late expiry" state between 15:00 and 15:30 was not seen on the Board.
- **Correction (17:00 IST):** the line first written here said the per-cycle status is stored. It is not. The status
  is computed when read, by `public.expiry_run_status(symbol, expiry_date, ts)`, from the run's time and the stop
  table. A database read can therefore show which runs exist and what the function returns for them. It cannot show
  what the Board displayed at 15:06.
- **Script note:** the header test "SENSEX · n DTE" returned false on the SENSEX view; a looser test for an expiry word
  after "SENSEX ·" returned true. The header text itself was not read. The test in the script should be corrected
  before the 15 Dec looks.
- **Rule check:** all runs returned true/false values and fixed phrases only. No screenshot, no page text, no figure.
  The tab was closed at 15:54.
- **Cause of the two missed looks (engine's error):** one successful call at 14:11 was taken as proof that later
  scheduled calls would run unattended. Each scheduled run needed approval again.

## 13. Planned read (entered 17:00 IST, before it is run; the operator runs it)

- **Read:** `gex_cycle_history`, SENSEX, IST day 2026-12-10, grouped by the value of
  `public.expiry_run_status(symbol, expiry_date, ts)`.
- **Returns:** the status word (or NULL), the number of rows, and the first and last run time (IST). Nothing else.
- **Why:** to show that runs exist in 15:00–15:29 and from 15:30, and that the function names them `LATE_EXPIRY` and
  `POST_STOP`. Expected from the definition: `LATE_EXPIRY` for runs 15:00–15:25 and `POST_STOP` from 15:30.
- **Tape lane, same day:** the OFL lane was asked for row counts by table and by index for the live runner on 9 and
  10 Dec, to explain a lower row total on 10 Dec. Counts only; the OFL lane makes that read and records it.

## 14. Result of the section 13 read (operator's paste, 16:50 IST by his message clock)

| Status | Rows | First run (IST) | Last run (IST) |
|---|---|---|---|
| NULL | 78 | 08:30:20 | 14:55:05 |
| `LATE_EXPIRY` | 6 | 15:00:06 | 15:25:06 |
| `POST_STOP` | 4 | 15:30:06 | 15:45:05 |

- 88 rows in all. The split is the one expected, and it equals the split seen for NIFTY on 8 Dec (78 / 6 / 4).
- This shows the runs exist and the function names them correctly on a SENSEX expiry day under the 15:30 stop. It
  does not show what the Board displayed between 15:00 and 15:30.
- The time written for section 13 ("17:00") was my estimate; the read was entered in this record before the SQL was
  sent to the operator.
