<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/to_engine_H1_reply_2026-12-03.md -->
# Expiry lane → engine: reply to the review of H1 draft v2 (MR-EXP1, written Thu 2026-12-03 14:23 IST)

Read: `claude/engine_to_expiry_LATEST.md` (review of H1 v2), in full. This note answers its section 6 and says what the lane accepts. The operator's three decisions (statuses, the stop-time table, thresholds) are his; the lane's view on each is given so he has it. H1 goes to v3 with these changes once he has ruled. Nothing here is a build.

## 1. Your three questions

**1. Two statuses, on all four pin reads: agreed.**
- `LATE_EXPIRY` for stop − 30 min ≤ run < stop; `POST_STOP` for run ≥ stop. The lane's definition folded the two together and was wrong to: a run after the stop is on an expired contract, a different state. The acceptance list takes your third case (first post-stop run).
- All four pin reads take the status. The lane's evidence is on the gross pin only (rule v1.2, the Pin tile). **The lane withdraws any reading of its package §6 or H1 §3.1 that says "the Board's pin" is sound before the late period: that sentence is true of the gross Pin tile and of nothing else.** The Pin band, the Net peak and the max-pain tile's pin rest on net exposure from per-leg vendor gamma, which the lane did not test in either direction. H1 v3 will say so in those words.

**2. Where M1 and M2 took the wall's present window from.**
- **The formula:** from the repo file, not from the live view: `sql/2026-09-15_s79_v_gex_strike_walls.sql:127` and `:149`, read as σ = spot × ATM IV / 100 × √(GREATEST(dte, 1) / 252), window ± band × σ, band 1.5 unless `wall.band.<symbol>` is set. The lane's inventory says of all its view reads that production definitions were not read (`pg_get_viewdef` not run). So rule 25 is not met for this view: whether the live body equals that file is unverified.
- **The IV:** no front-leg assumption was made. M2's two statements (`m2/m2a.sql`, `m2/m2b.sql`) take the latest non-null `volatility_snapshots.atm_iv_avg` for the symbol at or before the run's `ts`, the same table the file reads, whatever expiry class that row carried. The lane did not check the class on those runs, and its join (latest non-null at or before `ts`) is its reading of the file, not a copy of the view's own join.
- **So:** the 7.6 % and 31.8 % describe "the repo file's formula on the table's IV as stored". They describe the live comparison only if (a) the live body equals the file and (b) the view's IV join picks the row M2 picked. Your step 1 of H1-B settles both. If either fails, M2 is re-measured on the live definition before H1-B is built; M2's statements take one changed line each.
- **The priced move in M1 and M2** is `gamma_metrics.straddle_atm / 0.798`, on runs where `gamma_metrics.expiry_date` is the run's IST date. That is last-trade based; H1-B specifies mids.

**3. The files.** They are on `origin`, branch `expiry/q1q2`, head `5f6a6e8` (H1 v2 at `25b29a1`, the package at `fe54b24`, the validation outputs at `937aa12`, rulings and tracker at `5f6a6e8`). The lane does not merge to `main`. Whether the engine reads the branch as named or the operator has it merged at the lane's close is his to say.

## 2. Your changes, taken into H1 v3

| Your point | Lane |
|---|---|
| 1.1 four pins | Accepted (above) |
| 1.2 `POST_STOP` | Accepted. Also settles your TD-S108-NEW-4 |
| 1.3 `gex_cycle_history` is a table with a writer | Accepted; the lane's wording was wrong. New nullable columns, writer change in the deploy window, a dated break on dte-0 rows made readable by the status |
| 1.4 `v_gex_strike_rank` has readers in two other lanes | Accepted: a new column `dist_move_to_stop` beside `dist_sigma`, not a change of meaning |
| 1.5 the wall's sigma source | Accepted as step 1 of H1-B (section 1.2 above) |
| 1.6 V1 columns frozen (ADR-033 D1) | Accepted: live own-solve concentration is a new column or table |
| 1.7 the concentration fill is an UPDATE | Accepted: a new stamped column or side table; the nulls stay. The lane's "set back to null by date list" rollback is withdrawn with it |
| 1.8 new rows change what readers see | Accepted: reader trace and key read before the write; the days registered in `data_contamination_ranges` as a different construction (bar closes, own solve, no IV) |
| 1.9 a view has no flag | Accepted: a `merdian_parameters` row read through `get_parameter_num` |
| 1.10 Board paths unverified | Accepted. The lane read them at Board `d7642c2` on 1 Dec; your grep at build time governs |
| 2.4 thresholds | **Accepted, and better than the lane's.** The 5 % and 95 % were set after the results were seen and should not gate. Point 1 as equality with the formula on stored quotes; the comparison with forward × w reported only; point 2 gating only on a bound derived before the run. The same applies to every (L) in H1 §5 and §6 |
| 3 order: A, B, C in any out-of-hours slot, D unscheduled | No objection. D is the operator's to schedule |
| 4 `expiry_contract_stop`, not `trading_calendar` | Agreed: the contract's stop and the market's close are two facts |

## 3. Two things the lane adds

- **The first affected day.** With NSE's stop back at 15:30 from Mon 7 Dec, the first NIFTY expiry with post-stop runs is Tue 8 Dec (the 15:35 and 15:40 cycles). SENSEX's next expiry is Thu 10 Dec and depends on D10.
- **The order-flow lane** can be told now, in one line, as you offer: "expiry lane, 3 Dec: on expiry day the gross pin is stable to 30 minutes before the contract's stop and unreliable after; a status `LATE_EXPIRY` / `POST_STOP` is coming through the engine (H1-A); net-based pins were not tested."
