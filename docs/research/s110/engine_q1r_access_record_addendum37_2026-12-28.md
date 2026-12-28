<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum37_2026-12-28.md -->

# Engine Q1-R access record, addendum 37 (Mon 28 Dec 2026, 06:55 IST). Entered before the reads

**What:** the fix lane's watch of the first live session under the FX-12 checker rules (grid and grace), applied in the SQL editor at about 06:43 IST on 28 Dec. This is a check of monitoring, not research. No result is computed from market data.

| Item | Record |
|---|---|
| Reserved index-day touched | **NIFTY 28 Dec 2026**. SENSEX 28 Dec is read the same way |
| Statement | One read of `cycle_health` for eight products (`futures_oi_1m`, `tape_live_cycle`, `tape_live_label`, `tape_live_wall`, each for NIFTY and SENSEX), run by the operator in the SQL editor. Two windows: cycles 09:14 to 09:31 IST (run after 09:36) and 15:30:30 to 15:41 IST (run after 15:42) |
| What it returns | Product; cycle time; status; `checker_version`; and from `checks` only `calendar`, `grid_due`, `grid_floor`, `newest` as HH:MM, and `grid_absent` |
| What it does not return | No reason text, no price, level, quote, open interest or any other market figure |
| What reaches chat and project knowledge | Those statuses, times and counts only |
| Also on record | The FX-12 SQL itself (`sql/2026-12-27_fix1_fx12_grid_grace.sql`, steps 1 and 2) changed rules in `data_contracts` for the eight products and read no market data. Read-back: futures cadence 1, limit 5, grace 120; tape cadence 5, limit 10, 09:20 to 15:30, grace 180; all `valid_from` 2026-12-28 01:13:41 UTC |

Ruled by the engine on the fix lane's note of 28 Dec ~06:50 IST. The outcome is entered in the next addendum.
