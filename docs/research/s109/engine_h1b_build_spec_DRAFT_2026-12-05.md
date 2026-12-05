<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_h1b_build_spec_DRAFT_2026-12-05.md -->
# H1-B build specification and acceptance rules (DRAFT for the operator's "freeze")

**Written:** Sat 2026-12-05, first draft about 05:30 IST; **v2 at 05:41 IST** (clock read). Engine session S109, before any replay and before any H1-B object exists. The first draft carried a stamp of 05:50, written ahead of the clock; corrected here.
**Rests on:** hand-off H1 FINAL v3 section 5; the consultant's two rulings of 5 Dec (seven answers; four clarifications). **State:** draft v4 (06:00 IST, clock read). Changed from v3, before any replay: a status `EVAL_ERROR` (from step 2 the wall view calls the evaluation, so a runtime error there must become a status and never an error in the corridor or the history writer); the new path is also conditioned on the run being on the contract's last day inside the view itself. **Draft v3 (05:46 IST):** Changed from v2, before any replay: a status `WINDOW_EMPTY` (found while building the fixtures: late in the day the window can hold no strike with open interest on one side, and v2 would have called that `OK` with a null wall); the replay day list is now stated with its count; the three dates the lane left out of its own measurement are handled by a stated rule. **Draft v2:** Changed from v1, all three before any run: A3 says how history is compared (the views are latest-run only); the replay excludes registered contamination ranges; section 4 records that the replay cannot cover the stop regime that is live from 7 Dec. The acceptance rules in section 3 are to be frozen by the operator's word before the replay runs; after that they change only by a dated amendment written before the next run.

## 1. The figure

Per run of the front expiry, from `option_chain_snapshots` rows of that run:

| Item | Rule | Source of the rule |
|---|---|---|
| Usable quote | bid > 0, ask ≥ bid, and (ask − bid ≤ 4 ticks or ask − bid ≤ 5 % of the mid). Tick 0.05 | Q1-R section 4; `expiry_solver.TICK` |
| Mid | (bid + ask) / 2 of a usable quote. A leg without one has no price | the same |
| Forward F | median of (K + call mid − put mid) over strikes with both mids and abs(K / spot − 1) ≤ 0.004 | `expiry_solver.parity_forward`, `FWD_BAND` |
| Anchor strike K* | the strike nearest F among strikes of the run; on a tie the lower strike | H1 section 5; tie rule set here |
| Move to the stop | (call mid + put mid at K*) / 0.798, index points | H1 section 5 |
| Window | strikes with abs(strike − spot) ≤ band × move; band = `wall.band.<symbol>`, default 1.5, unchanged | live view; consultant answer 3 |
| Walls on the new path | largest put OI and largest call OI among eligible strikes with OI > 0; on equal OI the lower strike | consultant answer 7; lane's `m2b.sql` |

Known limit, recorded and not tested: all legs of a run carry one stamp, so the quotes cannot be shown to be simultaneous or fresh.

## 2. When the window is used, and what is returned when it is not

The new path applies only when all hold: the run's dte is 0; the parameter `wall.move_to_stop.enabled.<symbol>` is 1; the run is not `POST_STOP`.

| `move_status` | Meaning | Walls returned |
|---|---|---|
| `OK` | the figure exists and is stable (section 3) | the new-path walls |
| `NO_FORWARD` | no strike within 0.4 % of spot has both mids | null |
| `NO_USABLE_QUOTE` | a leg at K* has no usable quote | null |
| `STRIKE_FAR` | abs(K* − F) is more than one strike step | null |
| `WINDOW_EMPTY` | under the mid figure, no eligible strike has put OI, or none has call OI | null |
| `WINDOW_UNSTABLE` | rule 3.1 fails | null |
| `ANCHOR_UNSTABLE` | rule 3.2 fails | null |
| `POST_STOP` | run at or after the contract's stop | null |
| `EVAL_ERROR` | the evaluation raised a runtime error; caught, never propagated | null |

- With null walls `corridor_state` is `UNDEFINED`, its existing value. No fifth value is added. There is **no fallback** to the full-day window while the parameter is on.
- With the parameter off, or dte above 0, the view returns exactly what it returns today; `move_status` and the figure are still computed and shown in their own columns.
- `window_kind` is `MOVE_TO_STOP` when new-path walls are returned, `UNAVAILABLE` when the new path applied and returned none, `FULL_DAY_SIGMA` otherwise.
- The existing `sigma` column and every sigma-based column keep today's values in all cases.

## 3. Stability rules (zero tolerance; nothing fitted)

**3.1 Price stability.** With F and K* held as computed from mids, compute the move three ways: from both bids at K*, from both mids, from both asks. Compute the walls under each. The window is price-stable only if the put wall and the call wall are the same strikes under the bid figure and under the ask figure. (The eligible set only grows with the figure, so agreement at both ends implies agreement at the mid.)

**3.2 Anchor stability.** Compute the lowest and highest admissible forwards over the same strikes as F: F_low = median of (K + call bid − put ask), F_high = median of (K + call ask − put bid). Let the candidate anchors be the strikes nearest F_low and nearest F_high (ties to the lower strike). For each candidate that is not K*:
- if either of its legs has no usable quote, the run is `ANCHOR_UNSTABLE`;
- otherwise compute its bid, mid and ask figures and the walls under each; if any of them differs from the walls under K*'s mid figure, the run is `ANCHOR_UNSTABLE`.

**3.3 Order of statuses.** `POST_STOP`, then `NO_FORWARD`, `NO_USABLE_QUOTE`, `STRIKE_FAR`, `WINDOW_EMPTY`, `WINDOW_UNSTABLE`, `ANCHOR_UNSTABLE`, else `OK`. The first that applies is reported. `EVAL_ERROR` replaces any of them when the evaluation raises.

**3.4 What the rules establish.** That the two wall strikes do not depend on where inside the quoted spreads the prices are taken. They do not establish that the corridor bounds future prices.

## 4. Acceptance

Replay days: expiry days present in `option_chain_snapshots` from 2026-08-24 to **2026-11-30**, less any day inside a range registered in `public.data_contamination_ranges` (read before the replay; CLAUDE.md rule 13). No day from 2026-12-01 (reserved for Q1-R).

**The days, read 5 Dec from `gamma_metrics` (run counts only):** 14 NIFTY expiry days (25 Aug to 23 Nov) and 14 SENSEX (27 Aug to 26 Nov), 28 in all, 74 to 87 runs each. A chain run and its gamma run share a `run_id` (78 of 78 on 30 Nov), so the replay joins on it. **None of the 28 falls in a registered contamination range for its symbol** (register read 5 Dec, four rows: the SENSEX OI range of 25 to 29 Sep holds no SENSEX expiry day; the 2 Oct holiday and the 21 Oct ledger row are not expiry days). The expiry lane's M2 statement left out 27 Aug, 29 Sep and 1 Oct; the engine has not found the lane's reason. Rule, set now: the gates run on all 28 days; every reported figure is given twice, on all 28 and without those three dates.

**A limit of this replay, recorded before it runs.** Every replay day falls in the regime of 3 Aug to 4 Dec, when the expiring contract stopped at 15:40 and the index was frozen 15:15 to 15:28. From 7 Dec the stop is 15:30 and settlement is on constituents' prices over 15:00 to 15:30. The replay therefore tests the arithmetic, the statuses and the stability rules; it does not show how quotes behave in the last 30 minutes under the regime the switch will run in. The first evidence of that is live.

| # | Test | Fails when |
|---|---|---|
| A1 (gate) | The view's figure equals the section 1 formula worked independently from the stored rows, on every replayed run | one run differs beyond rounding (1e-6 points) |
| A2 (gate) | Each status of section 2 is produced by a hand-built fixture run that should produce it, and by no fixture that should not | one fixture gives another status |
| A3 (gate) | With the parameter off, existing columns are unchanged. Two parts, because the views return the latest run only. (a) On production, the changed views' existing columns hashed before and after the change, on the latest run. (b) Over history, a run-parameterised copy of the wall logic as it is today against the same copy with the new path present and the parameter off, `EXCEPT ALL` both ways, on 10 ordinary days and on the replayed expiry days. The copy is first shown equal to the live view on the latest run | one row differs in (a) or (b), or the copy differs from the live view |
| A4 (gate) | With the parameter on and any status other than `OK`: both walls null, `corridor_state` `UNDEFINED`; downstream readers (`v_gex_pin_maxpain`, the history writer, Board, Home) show no wall and no zero | a wall or a zero appears |
| A5 (gate) | A `POST_STOP` run returns no window | one does |
| A6 (gate) | Rollback: parameter to 0 restores A3's equality | it does not |
| R1 (reported) | Status counts by index and time band (A to D as Q1-R), with quote coverage | — |
| R2 (reported) | Share of `OK` runs whose walls equal the full-day walls | — |
| R3 (reported) | The same at band 1.0 and 2.0. Reported only; the band is not retuned | — |
| R4 (reported) | Ratio of the figure to forward × w_atm from `expiry_solver` on the same runs | — |
| R5 (reported) | Historical count of exact OI ties at a wall, new path and existing path | — |
| R6 (reported) | Tape cross-check of the at-the-money mid on days from 2 Nov, where the tape's raw files can be read | — |

Nothing in R1 to R6 gates. A threshold on any of them may be added only if derived and written here before the replay.

## 5. Build order

1. New view `v_expiry_move_to_stop` (figure, anchors, statuses), latest run per symbol; and a function of the same body taking a run, for replay. Grants and row-security stance in its DDL.
2. `v_gex_strike_walls`: three added last columns (`window_kind`, `move_to_stop_points`, `move_status`) and the dte-0 path of section 2.
3. `v_gex_strike_rank`: one added last column `dist_move_to_stop`.
4. Board round: corridor label by `window_kind`; the unavailable state with its reason; the three cosmetic fixes; the held commit `dc92eca` resolved.
5. `gex_cycle_history`: nullable `wall_window_kind` and `wall_move_status`, and the writer change, in a deploy window. Last, and before any activation.

Every parameter ships at 0. Steps 1 to 3 are applied with the switch off.

## 6. Before the SENSEX switch (Thu 10 Dec)

- A1 to A6 passed and reported to the operator, with R1 to R5.
- Step 5 applied.
- Who can open the Board is established, and the operator has approved that audience.
- Rollback demonstrated (A6).
- The operator's explicit word.

## 7. Q1-R protection

- 8 Dec (NIFTY, shadow): the engine checks execution only (no error, a row per symbol, duration). It reads no figure, status or wall of that day unless the expiry lane first records the day's treatment.
- Accesses already made are listed in `claude/engine_q1r_access_record_2026-12-05.md`.
