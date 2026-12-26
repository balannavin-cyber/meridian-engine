<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum30_2026-12-23.md -->

# Q1-R access register — addendum 30 (23 Dec 2026)

**Written:** Wed 23 Dec 2026. Clock read 12:06 IST (engine lane, S110), **before** the reads in Part B. Not yet in git.

## Part A. Batch 2 as it ran (record)

Entered in addendum 29, Part B. The fix lane reports it ran on 23 Dec before 12:00 IST, in market hours, on the operator's word, as light reads after an index check. Addendum 29 had said outside 08:30 to 15:55; the operator's word overrides that for this batch. What came back, as reported to the engine: check names, verdicts, product names, script names, statuses, row counts and times. No price, level, strike, open interest, greek or volatility was reported to the engine.

## Part B. Three further reads for the fix lane (entered before they run)

| Read | Item | What is read | Reserved index-days touched |
|---|---|---|---|
| B1 | FX-11 | `eod_health_check.log`: the VERDICT, [WARN] and [FAIL] lines of the runs of 12 to 23 Dec | The runs judge sessions 11 to 22 Dec: NIFTY 11, 14, 15, 18, 21, 22 Dec and SENSEX 15, 16, 17, 22 Dec are reserved |
| B2 | FX-19 | `script_execution_log`: runs that ended DATA_ERROR, by day and script, 15:00 to 15:45 IST, 8 to 22 Dec | NIFTY 8, 11, 14, 15, 18, 21, 22 Dec; SENSEX 8, 9, 10, 15, 16, 17, 22 Dec |
| B3 | FX-19 | `script_execution_log.error_message` of four scripts at 7 Dec 15:05 IST | NIFTY 7 Dec |

**What may be returned**

- B1: check names and verdicts, with a row count or a time where the line carries one. A line that carries a price, level, strike, open interest, greek or volatility is not pasted; its check name and verdict are written instead.
- B2: counts and statuses by day and script. Nothing else.
- B3: the message cut to 80 characters **with every digit replaced by `#` in the statement itself**, so that no figure can leave the database whatever the message holds. Form: `regexp_replace(left(error_message, 80), '[0-9]', '#', 'g')`. The raw message is not selected.

**Who runs them:** the operator, with the fix lane. The engine sees the fix lane's summary only.

**When:** the fix lane's rule is outside 08:30 to 15:55 IST. If the operator again allows market hours, each statement filters on an indexed column and carries a date bound, as in batch 2.
