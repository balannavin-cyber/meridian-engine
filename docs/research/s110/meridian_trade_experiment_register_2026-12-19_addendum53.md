<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/meridian_trade_experiment_register_2026-12-19_addendum53.md -->

# MERIDIAN TRADE experiment register, addendum 53: fix lane opened; SX-DIAG frozen

Engine lane, Sat 19 Dec 2026, written 13:48 IST. Nothing has been run.

## 1. Fix lane

The operator, 13:20 IST, on the engine's request for his word to open the lane: "Proceed". **MR-FIX is open; session FIX1 is the read-only checking pass** of `docs/research/fix/MR_FIX1_brief_and_session_prompt_2026-12-19.md`. On the Supabase invoices and the three old functions (items FX-02, FX-03): "ok" (his to do). PR #80 merged at `8df7de1`.

## 2. SX-DIAG

| Item | Record |
|---|---|
| Consultant | v0.1 reviewed 13:33 IST: seven lines approved, ten amendments. All ten are in v0.2 |
| Frozen text | `docs/research/s110/meridian_trade_SXDIAG_sensex_diagnosis_v0.2_FOR_FREEZE_2026-12-19.md`, sha256 `09dae96b99ab183b997b517c0d7f7d99ac706ed49b2a3d1ee72cc3f4bcd5ec01` |
| Operator | 13:43 IST, quoting the engine's request for "freeze" for v0.2: "freeze". **Recorded as the operator's freeze of SX-DIAG v0.2** |
| State at the freeze | No code written; nothing run. The eight expectations of section 6 stand as written |
| Code, written after the freeze | `run_sx_diag.py` and `tests/test_sx_diag.py`. Sandbox test: 8 of 8 cells, 10 of 10 planted defects. File only |

## 3. Readings of the frozen text made in the code (none changes a line or a threshold)

- "Booked result at a checkpoint" for the best and worst value is the full booked result if the position were closed there: executable quotes, one tick a leg, and charges.
- Times are session minutes: 5 minutes for each stored checkpoint between two points, so a night counts as nothing.
- "Later offered a profitable exit" and "came back to the entry credit" look only at checkpoints after the stop and up to the no-stop arm's exit; a stop with no later usable quote is left out of that share and counted.
- A stop "at a session's first checkpoint" is a stop on a day after the entry day with no earlier usable checkpoint that day. A stop on the entry day is never one.
- Line 1 uses standing leans (taken, or dropped only for a thin premium). All leans are shown beside them.
- Line 7's label is a count of entries, so the 8-position floor does not apply to it and it is not repeated with a week left out.
- "Differs (rests on one week)" is written only where leaving one week out turns the label into "no clear difference".
- Friction is the mid result less the booked result, as a ratio of sums over the credit taken.
- The run checks itself: every position must reconcile to the rupee, and each index's total must equal the recorded total of addendum 33. If not, it says the tables are not to be used and exits 1.
