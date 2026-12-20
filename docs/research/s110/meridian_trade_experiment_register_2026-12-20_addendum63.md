# MERIDIAN TRADE experiment register — addendum 63 (Sun 20 Dec 2026, 06:25 IST)

**SPOT-1: first run on the box failed before any bar was read into a count. Fixed as v1.1. No result exists yet.**

- Run of 06:12 IST on `b55a98a` (PR #84): test 7/7 and 15/15, the frozen text's hash matched, then
  `TypeError: string indices must be integers` in `read_rows`; exit 1. Nothing was counted or written.
- Cause (engine's fault): the time column was aliased `t`. The query helper wraps every query as
  `SELECT jsonb_agg(t) FROM ( ... ) t`, so `t` meant that one column and the read returned text values, not rows.
  The test had used a stand-in reader and could not see it.
- Fix: the column is named `label`; test cell C8 and a planted fault now cover it (8 cells, 16 planted faults).
  Also: a contamination range with no end date is treated as still open instead of stopping the run.
- No definition changed. The frozen text and its hash are unchanged. The run that follows is still the one run.
