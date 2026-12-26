<!-- pk: lane=engine; git=meridian-engine:docs/decisions/ADR-034-expiry-day-status-and-wall-window.md -->
# ADR-034 — Expiry-day run status and the expiry-day wall window (hand-off H1-A and H1-B)

| | |
|---|---|
| Status | **ACCEPTED** Thu 2026-12-10 08:27 IST by the operator's word "accept" (drafted 9 Dec 07:16 IST, engine session S110). H1-A is live (ENH-151). H1-B is built and applied; **switch ruled the same minute: NIFTY on Tue 2026-12-15, SENSEX on Thu 2026-12-17** ("Go NIFTY 15, SENSEX 17"), each under the procedure in the acceptance package §4 (`docs/research/s110/engine_h1b_acceptance_package_2026-12-09.md`). |
| Decided by | Rulings S109-F (H1 review, "yes to all 5"), S109-I (the consultant's first two rulings adopted; Board audience operator-only), S109-J (spec frozen 5 Dec 06:32 IST), S109-L (post-replay amendments adopted 5 Dec 07:21 IST) |
| Lanes | Expiry lane (author of hand-off H1 and of Q1-R); engine (build); consultant (rulings on H1-B) |
| Evidence | `docs/research/s109/engine_h1b_build_spec_FROZEN_2026-12-05.md` (with two dated amendments); `engine_h1b_replay_record_2026-12-05.md`; `h1b_replay/`; `h1b/fixtures.py`; the S110 acceptance package |
| Supersedes | Nothing. It narrows TD-S108-NEW-4 (expiry-day runs after the stop) and closes TD-S109-NEW-14 (no ADR for H1-B) when accepted |

## 1. Context

On a contract's last day the full-day sigma window overstates how far the index can still move. So the corridor
walls it picks can sit far outside anything reachable before the stop. In the last 30 minutes before the stop, and
after it, the expiring chain stops describing a tradeable book, yet the pipeline keeps writing runs. The latest-run
views return them as if they were ordinary.

The exchanges' closing-auction change (SEBI circular of 15 Oct 2026, in force 7 Dec) sets the stop for expiring index
contracts at 15:30 on expiry day. Other index contracts trade to 15:45. The cash market's continuous session also
ends at 15:30.

## 2. Decision

**D1 — Run status (H1-A).** Every pin read carries `expiry_status` from `expiry_run_status`, with three values:
- `LATE_EXPIRY`: the run is on the contract's last day and within 30 minutes before the stop;
- `POST_STOP`: the run is at or after the stop, inclusive of the stop minute;
- normal: any other run.

The stop comes from `expiry_contract_stop`: 15:30 for NSE and BSE index contracts from 2026-12-07; it was 15:40 in
the regime of 3 Aug to 4 Dec. The Board hides the diagnostic pins on `LATE_EXPIRY` and `POST_STOP`. Runs are still stored.

**D2 — The window (H1-B).** On the contract's last day, when `wall.move_to_stop.enabled.<SYMBOL>` = 1, the walls are
the largest put and call OI strikes inside `band × move`. The terms:
- `move` = (call mid + put mid at the strike nearest the parity forward) / 0.798, from the stored chain quotes;
- `band` = `wall.band.<SYMBOL>`, default 1.5. It is provisional and not calibrated.

Equal OI goes to the lower strike on this path only. The rules are those of the frozen spec, section 1.

**D3 — Fail closed.** When the figure or the window cannot be trusted, the walls are NULL, `window_kind` is
`UNAVAILABLE`, `move_status` names the reason, and `corridor_state` is `UNDEFINED`, its existing value. Four
consequences follow:
- There is no fallback to the full-day window while the switch is on.
- There is no fifth corridor state.
- `sigma` and every sigma-based column keep the full-day values in all cases.
- A runtime error in the evaluation becomes the status `EVAL_ERROR` and never propagates.

**D4 — Statuses, in order:**
1. `POST_STOP`;
2. then the first of `NO_FORWARD`, `NO_USABLE_QUOTE`, `STRIKE_FAR`, `NO_DAY_SIGMA`, `MOVE_ABOVE_FULL_DAY`,
   `WINDOW_EMPTY`, `WINDOW_UNSTABLE`, `ANCHOR_UNSTABLE`, else `OK`;
3. that result is replaced by `LATE_EXPIRY` when D1 says so;
4. `EVAL_ERROR` replaces any of them.

`MOVE_ABOVE_FULL_DAY`, `NO_DAY_SIGMA` and the `LATE_EXPIRY` suppression are **post-replay amendments**
(S109-L, 5 Dec 07:21 IST). They are recorded as such and are not part of the rules frozen at 06:32.

**D5 — The switch.** It is one parameter per symbol, absent or 0 by default. With it off, or on any day that is not
the contract's last day, every existing column returns exactly what it returned before H1-B (gate A3: 0 rows differ
on 4,247 runs). Rollback is the parameter set to 0. The views are latest-run scoped and read the parameter at
query time, so rollback takes effect on the next read.

**D6 — Provenance in history.** `gex_cycle_history` stores `wall_window_kind`, `wall_move_status` and
`wall_move_to_stop_points` beside the walls. A row written while the switch was on keeps its label after a rollback.
Rows before 2026-12-05 are NULL in all three, which means the full-day window.

**D7 — Release scope.** The switch is per symbol and only on the operator's explicit word. Ruled 2026-12-10 08:27
IST: NIFTY on Tue 2026-12-15 and SENSEX on Thu 2026-12-17. This replaces the S109 plan of SENSEX first with NIFTY by
a separate ruling. The operator's reasons: the calculation was checked on 28 expiry days and does not depend on the
market-hours change, and the one part that could (the last 30 minutes before the stop) is already withheld by D4.
The Board audience for the changed corridor is the operator only (S109-I).

## 3. Consequences

- On an expiry day with the switch on, the corridor can be narrower (replay: about 55 % of the full-day width in the
  morning and about 42 % by 15:00) or absent with a reason. From 15:00 it is always absent (`LATE_EXPIRY`), and from
  15:30 likewise (`POST_STOP`).
- Readers must accept NULL walls. That covers the history writer, the Board and Home. The writer copies the view's
  fields with no expiry branch of its own (S110 test: 14 cells, 3 mutants).
- The figure is close to a rescaled full-day sigma: the straddle and the stored ATM volatility read the same option
  prices. It is not independent evidence about the day (replay record §3.1).

## 4. Limits stated at acceptance (not removed by this ADR)

1. Every replay day is from the 15:40-stop regime. The figure broke down in that regime's 15:30–15:35 slots. Under
   the 15:30 stop those slots are `POST_STOP`, and 15:00 onwards is `LATE_EXPIRY`. Whether the morning figure behaves
   the same under the new regime is first seen live.
2. The quotes of one run carry one stamp, so they cannot be shown to be simultaneous or fresh.
3. On production the `MOVE_ABOVE_FULL_DAY` guard never tripped, because the late rule takes those runs first. Its
   positive case rests on a scratch fixture.
4. Two diagnostics were not run: the ratio to the expiry lane's own solve (R4) and the tape cross-check (R6). Neither
   is presented as support (consultant, S109 close review).
5. The band of 1.5 is not calibrated.

## 5. Lifting or changing

- **The `LATE_EXPIRY` suppression:** lifted only by an explicit ruling on evidence. The reserved Q1-R days are not
  read for that purpose.
- **The band:** a change is a ruling with its own derivation, not a retune on replay results.
- **Removing H1-B:** set the parameters to 0, then revert in the order the build spec's rollback files give.
