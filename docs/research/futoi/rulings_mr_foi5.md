<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/rulings_mr_foi5.md -->
# MR-FOI5 rulings (engine relayed by the operator, Thu 2026-12-10)

| # | Ruling | Time (IST) |
|---|---|---|
| R5-A | **H2 closed** by the engine on the read-backs in `claude/futoi/futoi_h2_apply_and_e4_first_auto_record_2026-12-10.md` (views applied 10 Dec ~06:45, R1–R8 pass, R8 44.8 ms). | ~16:49 |
| R5-B | **E4 ledger label: fix in this lane.** A run that writes rows must not be recorded as skipped (9 Dec: 17:45, 18:00, 18:15 recorded `SKIPPED_NO_INPUT` with 3 rows written each). No hurry. It is a gated change to the E4 loader, built under the lane's discipline outside 08:30–15:45 IST Mon–Fri. | ~16:49 |
| R5-C | **E4 timer: no change** until five days of NSE/BSE publication times exist. | ~16:49 |
| R5-D | **Close-check gate:** the engine's view is that the Fyers match (6 of 6 contracts, 4 Dec close) meets the gate "intraday OI checked against a second live source". It is one day, and the record says so. | ~16:49 |
| R5-E | **Branch read:** the engine read `foi/live-ingest` against `main`: 21 commits, 62 files, additions only, all in futoi paths plus `deploy/systemd`, `sql` and `tests`; it merges clean. No merge instruction was given. | ~16:49 |
