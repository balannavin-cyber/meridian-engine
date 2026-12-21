# MERIDIAN TRADE experiment register — addendum 93 (Mon 21 Dec 2026, 09:06 IST, read from the clock)

**OPEN-1X: first run stopped on a defect in the code, before any old option price was used. Corrected as v1.1.**

Started 09:04 IST on `ef654e0` under the ruling of addendum 92; ended within about a minute with `TypeError: string indices must be integers`, exit 1. No table, no figure and no verdict was printed.

Cause: two queries named a column `t`. The box's reader wraps every query as `select jsonb_agg(t) from (...) t`, so a column of that name returns text instead of rows. It is the same defect as SPOT-1's first run (addendum 63), which the engine had written down as a lesson and repeated. The test did not catch it because its stand-in for the database returns rows directly.

Correction (`run_open1x.py` v1.1): the column is `minute_label`. The test now refuses any query text that names a column `t`, and a planted fault of exactly this kind is caught (4 cells, 22 planted faults). Nothing else is changed: the rule, the allowance, the measures and the verdict are as frozen. This is the "defect in the code" case the frozen text allows a second run for.

Box during the minute it ran: load average 0.35, 2,258 MB available.
