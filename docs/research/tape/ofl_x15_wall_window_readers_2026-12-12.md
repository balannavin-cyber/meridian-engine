<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_x15_wall_window_readers_2026-12-12.md -->
# OFL to Engine: X15, tape and `/tape` readers of the walls and the pin for the NIFTY wall-window switch (Tue 15 Dec)

Sat 2026-12-12, first written ~07:20 IST, `/tape` page added ~07:30 IST. Answers item 1 of `claude/engine_to_ofl_instructions_2026-12-12.md` (due Sun 13 Dec 18:00). Basis: read-only code reads by CC on Local (git grep, git show, file reads; no database read; nothing written or committed in any repo):
- engine repo at `9d3b224` (production live runner, `tape/live-l2`), `origin/main` `a7dd3be` (2026-12-11 18:36 IST) and `f6c3b7e` (recorder, installed today). Pattern `call_wall|put_wall|wall_|pin_leader|pin_state|v_gex|gex_cycle_history|gex_strike_snapshots|window_kind|move_status|expiry_status|corridor` over `services tests scripts sql docs/tape`, plus `merdian_compute/tape/chain_events.py` and `write_gex_cycle_history_local.py`;
- front-end `github.com/balannavin-cyber1/meridian-connect` (shallow clone in `C:\scratch\meridian-connect`, commit `806210161946f4c3a06d5627b3776e4fd6d7dd6b`, 2026-12-05 01:49 UTC). Whether this commit is the build now served was not checked.

## Answer

**No change is needed in any tape reader, including the `/tape` page, for Tue 15 Dec.**
- The tape runner and the offline scoring compute their own walls from `gex_strike_snapshots` and never read `v_gex_strike_walls`, `expiry_window_eval` or the switch parameter.
- The `/tape` wall cards read the tape runner's own walls (`tape_live_wall`; replay `tape_chain_runs`), so the switch cannot touch them.
- The `/tape` PIN card reads `gex_cycle_history`, whose walls do follow the switch and can be NULL on Tue; but its gate returns `SUPPRESSED_DTE0` before the walls are read, and a NULL wall elsewhere in the gate falls through safely. One database fact holds this up: `gex_cycle_history.dte` must be exactly `0` for NIFTY on 15 Dec (the test is `dte === 0`).

## Readers

| Reader | File (commit) : function | What it reads | Affected by the switch | Why |
|---|---|---|---|---|
| Tape live runner, wall rows | `services/tape_live/wall_source.py` (`9d3b224`): `SNAPSHOT_SQL`, `runs_from_rows`, `wall_row`; walls built in `merdian_compute/tape/chain_events.py:build_runs` | `public.gex_strike_snapshots` (`run_id, symbol, ts, expiry_date, strike, oi_call, oi_put, gex_cr`), read-only, 8 s timeout (:127-140) | **No** | Own computation: front expiry = `min(expiry_date)` at each `ts` (:80); walls = largest OI over every strike of the front expiry, no band (:94-95). If no positive OI, `_argmax` returns None and the row carries `""` (:34, :61-62, :77); nothing raises |
| Tape live runner, labels | `services/tape_live/rules.py`: `derive_flags`, `label_wall`; `writer.py:cycle` (`9d3b224`) | The wall row above, cycle and event rows | **No** | Empty wall gives `NO_READ` "no chain run" (rules.py:56-58, :88-89); writer stores `""` (:413). Labels cover 09:20-15:30 |
| Tape live, day check | `services/tape_live/verify_day.py` (`9d3b224`) :39-40, :74 | Live wall rows against final chain runs | **No** | Same own walls; comparison only |
| Offline scoring | `services/tape_scoring/score.py` (`origin/main` = `f6c3b7e`, no diff) | Stored `tape_chain_runs` walls (same `build_runs`) | **No** | NULL compares false (:361, :447-448, :606-607); offline, operator-run, not before February |
| Recorder | `services/tape_runner` (`f6c3b7e`) | No wall or pin column | **No** | No hit |
| `/tape` CALL and PUT wall cards | `meridian-connect` `src/pages/TapeFlowBook.tsx` (:18-33, :186, :205, :423); labels by `src/lib/tapeLabels.ts` (:43-64, :81) | Live `tape_live_wall` (`ts_ist, call_wall, put_wall`), replay `tape_chain_runs` (+ `chain_run_id, leader_strike`); `.select("*").eq("symbol", …).eq("trading_day", day).order("ts_ist", …)` via `<origin>/tape/rest/v1/` | **No** | The tape runner's own walls, not the view. Null: `if (t > T \|\| k == null) continue;` (tapeLabels.ts:48), then `if (!f.wall_known) return no("no chain run")` (:81); card shows `{cell.K == null ? "no wall" : n(cell.K)}` (:205). No DTE check |
| `/tape` PIN card | `TapeFlowBook.tsx` `usePinSource` (:59-60, :77, :183, :318, :331, :337, :462-468); gate `src/lib/tapePin.ts` (:31-46) | `gex_cycle_history`: `pin_leader_strike, dte, pin_state, call_wall_strike, put_wall_strike, spot, gamma_at_pin, held_for_cycles, expiry_date, run_id, reconciled_at` | **Walls can change; card output does not** | Gate order: `K == null` -> NO_PIN; `dte === 0` -> `SUPPRESSED_DTE0` ("pin label suppressed at 0 DTE"); pin_state not STABLE/LOCKED -> CONTESTED; then the wall-ownership checks. Walls converted by `num()` (finite number else null); a null wall never equals K and falls to `LABEL` (tapePin.ts:35-46). So on Tue (NIFTY DTE 0) the walls are never consulted, **provided `dte` is exactly 0** |

The pin itself: ADR-034 changes walls only; no tape-lane code and no `/tape` element reads a switched pin column.

## What the switch does change, seen from the tape side (for the engine's steps; no OFL action)

1. **The tape walls and the Board walls are different quantities already.** Tape: largest OI over the whole front chain, no band. `v_gex_strike_walls`: largest OI within `band × sigma` today, within `band × move` (or NULL) on the expiry day with the switch on. On Tue the two can name different strikes for a second reason. By design (tape labels are observations at the tape's own walls).
2. **With the switch on, any status other than `OK` gives NULL walls** (`window_kind = 'UNAVAILABLE'`, `corridor_state = 'UNDEFINED'`; `v_gex_strike_walls` :144, :175, :181-185; `expiry_window_eval` :102-103). The NULL reaches `gex_cycle_history` (writer :336, :398-402), `v_pin_board` (passes through), `v_gex_pin_maxpain` (`max_pain_in_corridor` NULL, :252) and the `/tape` PIN card's inputs (suppressed at DTE 0, see above). From 15:00 NULL is certain (`LATE_EXPIRY`).
3. **Observations on engine code, outside X15 (engine to judge):**
   - `expiry_run_status` returns `STOP_UNKNOWN` when `expiry_contract_stop` has no row (:22); `expiry_window_eval` has no branch for it, so the evaluation continues and can return `OK` with walls. Database facts to check before Tue: an NSE stop row covering 2026-12-15, and the row `wall.move_to_stop.enabled.NIFTY`.
   - `expiry_window_eval` loads its run with `GROUP BY g.symbol, g.expiry_date` and no `ORDER BY` (:27-28); `expiry_walls_for` and the quote reads filter on `run_id` only. Sound if every `run_id` is single-expiry (`patch_s81_front_expiry_runid.py` says so); the history writer's `fetch_legs` comment ("one per (symbol, expiry_date) leg") suggests a run may hold more than one. One database read settles it.
   - Live view bodies were not compared to the files (rule 25 md5 check needs the database).
4. **Database fact for the PIN card:** `gex_cycle_history.dte` for NIFTY on 15 Dec must be the integer 0; a NULL or non-integer value skips the suppression and the card would run the ownership checks on NULL walls (which fall to `LABEL`, no crash). One read on Tue morning, or from the history writer's code.

## Found in passing, not caused by the switch (no change without the engine's word)

- **The page and the Python rules treat a null tape wall differently.** Page `wallAt` skips rows whose wall is null and keeps the last non-null strike (tapeLabels.ts:48); `rules.py:56-58` (`9d3b224`) takes the latest row and returns `NO_READ` "no chain run". After a run with no positive OI on one side, the page labels a stale wall while `tape_live_label` for the same minute reads `NO_READ`. The page computes its own labels and does not display `tape_live_label` for the wall cards. Rare (needs a front-chain side with no positive OI); not checked whether `tapeLabels.vectors.json` has this case. A fix would restore agreement with `rules.py` (KA) and is the front-end owner's change.

## Not read

- Whether `meridian-connect` `8062101` is the build now served at `/tape`.
- Root-level Python files in the engine repo other than the two named, and anything outside `services`, `scripts`, `sql`.
