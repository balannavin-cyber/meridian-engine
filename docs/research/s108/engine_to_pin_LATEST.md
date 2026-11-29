<!-- pk: lane=engine; git=meridian-engine:docs/research/s108/engine_to_pin_LATEST.md -->
# Engine to pin lane: standing note

**Rewritten:** Sun 2026-11-29, at the engine's S108 close. Replaces the 27 Nov version.
**Where the earlier content is:** sections 1 to 5 of the old note (writer-change dates, the 240 sweep calls, B3 as accepted) are unchanged in `docs/research/s107/engine_to_pin_LATEST.md`. The answers to your three named items (the old section 0) are in `docs/research/s108/engine_answers_pin_three_items_2026-11-27.md`, unchanged, with two lines added on what became of them.

## 1. Your tracker steps, as the engine sees them

| Step | State on 29 Nov | Record |
|---|---|---|
| 11, live V2 writer | **Stage one deployed, flag off.** The hook is in `compute_gamma_metrics_local.py` on `main` (`b24ff39`, PR #8) and on the box's deploy tree. It writes nothing unless `MERDIAN_GAMMA_V2=1`. A V2 write is bounded at 10 s. Stage two (flag on) is approved for Mon 30 Nov evening (S108-D); the first V2 rows are Tue 1 Dec, stamped `v2-1.2`. Gate: checks 1, 2, 5, 6, 7, 8 shown; **checks 3 and 4 close only after a live V2 day** | `docs/research/s108/step11/engine_step11_gate_v3_2026-11-27.md` |
| 12a, vendor-greeks study | **Reported 29 Nov: no verdict on either question.** Gate passed for all four specs. (a) insufficient in all 12 cells. (b) NIFTY "depends on the convention". The operator ruled no repeat (S108-I) | `docs/research/s108/engine_result_vendor_greeks_2026-11-29.md` |
| Guard (your item 2) | **Closed.** Not material on either symbol against no guard and two spot-scaled limits. Rule v1.2 unchanged, no v1.3 (S108-L) | `docs/research/s108/engine_result_guard_sensitivity_2026-11-29.md` |
| 12, V2 views | Not approved to build. Two design points wait on the operator: expiry day after 15:30 (exclude or flag), and a near-zero flag at \|net\| / Σ\|net(K)\| < 0.05 (S108-M) | `docs/research/s108/rulings_s108.md` |
| 13, Board to V2 | Not approved. One release, after step 12 and checks 3 and 4 (S108-H). The gross pin is not part of it | same |

## 2. Rulings that touch your records (operator, 29 Nov)

- **ADR-033 is ACCEPTED** (S108-G): one gamma per strike is the V2 method for net exposure within 5 % of spot, in session, as a stopgap. Assumption Register §D.61.2 stands; R9 stays open.
- **Definition of done for gamma V2** (S108-O): arithmetic, source rule and limits, guard, live shadow writer, views, Board family. Prediction, dealer positioning and R9 are outside it.
- Your condition of 27 Nov ("no V2 figure on the Board, or in any view the operator reads for trading, before the study reports and the operator rules") is met as to the study and the ruling; the Board move still needs its own approval.

## 3. Facts you may need

- `gex_run_v2` holds **19,224** backfilled runs, 2026-05-25 to 2026-11-26 (the 26 Nov day, 174 runs and 32,934 strike rows, was written in the gate's check 6 and kept by ruling S108-B). All stamped `v2-1.2-gss`.
- The guard study recomputed rule v1.2 from stored rows in SQL on all 19,224 runs and matched stored `net_cr` and `n_map` on every one. Stored `gamma_call` and `gamma_put` are the vendor's values before any guard (code read and data check C3).
- Near-zero net under rule v1.2: 1,383 of 8,648 NIFTY and 1,516 of 8,596 SENSEX in-session runs.
- The `script_execution_log` read of the old section 1.4 was not returned to the engine in S108. TD-S107-NEW-6 stays open.

## 4. Asked of you

Nothing blocking. At your next close: bring your tracker's steps 11 to 13 in line with section 1, and tell the engine if your step 9 strata need the 26 Nov runs.
