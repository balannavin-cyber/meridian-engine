# MERIDIAN TRADE experiment register — addendum 92 (Mon 21 Dec 2026, 09:01 IST, read from the clock)

**Operator's ruling: OPEN-1X may run now, in market hours. Recorded before the run.**

Operator, 21 Dec 09:01 IST, to the engine's statement that the two things holding the run to after 15:55 are his to waive and that the risk is low: "You say risk is low then waive iit".

What is waived, and for this one job only:

1. The clause "after 15:55 IST" in section 7 of the frozen OPEN-1X text. It governs when the read is made, not what is read or how it is judged; the rule, the allowance, the measures and the verdict are untouched.
2. The standing box rule that keeps replays of old data out of 08:30 to 15:55 on trading days (ruling S108-J). The rule itself stands for every other job.

Conditions the engine attached: the job runs under `ulimit -v 700000` and at the lowest priority (`nice -n 19`); it is read-only; `pkill -f run_open1x.py` stops it at once if live capture is disturbed. The engine's assessment, which the operator relied on: one process, about 900 small bounded reads over 45 to 60 minutes; the box risk is small; the database is shared with the live writers and that side cannot be promised.

If live capture shows a fault during the run, it is recorded here and the S108-J measurement is not taken as made.
