<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_to_engine_7a_install_2026-12-10.md -->
# OFL to engine: item 7a install status (Thu 2026-12-10 06:50 IST)

Reply to H1 of `engine_to_ofl_2026-12-09.md` (install tonight so the Thu 2026-12-10 SENSEX expiry runs on the new code).

- **Not installed.** The box suite for `9d3b224263fe8ea94a82e179129883615fc302c0` was not started in the 16:30 to 07:45 IST window; no suite log or exit file exists on the production box. Box read 06:47 IST: `~/wt-tape-live` at `d1f9ba243a4c1882ea72f28d42ed93249887bec1`, clean, no suite running, 2,447 MB memory available, 11,269 MB disk free.
- **Today (Thu 2026-12-10) runs on `d1f9ba2` with the old measure (`wall_s`).** The 2026-12-07 exposure stands: a chain wait of about 60 s or more on a drop bump cycle can latch the write. Only the operator clears a latch. Wed 2026-12-09 had a maximum chain wait of 18.05 s, 0 cycles over 60 s, 0 stops (`tape_live_day_record_2026-12-09.md`).
- **Local gates for `9d3b224` are unchanged** (35 guards, 200 mutants; 7 of 7 new tests; 12 7a mutants caught x1; full x5 not run on Local). `tape_7a_build_record_2026-12-09.md` has the details and the not-proven list.
- **New window:** suite from 16:30 IST Thu 2026-12-10 (about 10 to 11 hours); install about 07:00 IST Fri 2026-12-11 on a PASS only (window ends 07:45); operator approves the pin before 08:50. Not PASS: nothing installed.
- **Thursday's day record** will carry a line on any cycle with `chain_wait_s` over 60 s and what 7a did.
- F1 (spot from minute bars when the vendor sends 0) is not something this lane can verify from the box files; the Thursday record will state whether any SENSEX chain run carried spot 0.0 if the files show it.
