<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_wall_window_switch_steps_2026-12-12.md -->
# Expiry-day wall window: switch steps for NIFTY Tue 15 Dec and SENSEX Thu 17 Dec

Written Sat 2026-12-12 17:17 IST (clock read) by the engine lane. Tag: T1 (capability ruled by the operator; ADR-034 H1-B, built and off since 5 Dec). Files named here were delivered to the operator in chat on 12 Dec.

## 1. Pre-check, run by the operator 12 Dec 17:15 IST (read-only)

| Check | Result |
|---|---|
| Switch rows | None exists. `get_parameter_num('wall.move_to_stop.enabled.NIFTY')` and `.SENSEX` both NULL: the window is off for both |
| Stop rule covering the two days | NSE and BSE rows valid from 2026-12-07, open-ended: stop 15:30, other contracts close 15:45. **BSE's own notice is not read** (operator decision D10 applies the circular to all exchanges) |
| Status function at Tuesday's clock times (evaluated now; no market data) | NIFTY 15 Dec: 10:00 and 14:59 NULL (ordinary); 15:00 and 15:29 `LATE_EXPIRY`; 15:30 `POST_STOP`. SENSEX 17 Dec: 10:00 NULL; 15:00 `LATE_EXPIRY`; 15:30 `POST_STOP`. No `STOP_UNKNOWN` |
| Gamma runs holding more than one expiry | 0 of 82 (NIFTY 10 Dec), 0 of 82 (SENSEX 11 Dec). The tape lane's question is answered on those two days |
| Live view fingerprints | `v_gex_strike_walls` 7,280 chars, md5 `19c976fc…0c97`; `v_gex_pin_gross` 873, `2ab5fc51…c890`; `v_pin_board` 2,993, `bdfc95ac…0f7a`: **equal to the System Map's record of the 4 and 5 Dec applies.** `v_gex_strike_rank_gross` 5,281, `aa494606…a858` (found in the repository's own records) |
| Parameter table shape | Versioned rows (`valid_from`, `valid_to`), one active row per key; `value_type` numeric |

**One discrepancy found, not blocking:** the System Map says the parameter `expiry.status.enabled` exists. No such row exists, active or closed; the function treats a missing row as enabled. The map is wrong on that line, or the row was never applied. To be filed as a documentation debt at the close.

**Not checked:** the `/tape` page (its front-end source was not read by either lane); the Board's behaviour with a real `MOVE_TO_STOP` row (seen on staging with a test override only).

## 2. NIFTY, Tue 15 Dec

**Mon 14 Dec, after 16:30 IST** (no run is in progress; the switch acts only on runs of the contract's last day, so nothing changes on Monday):
1. Run `switch_on_NIFTY.sql` in the SQL editor as postgres. Expect one row: value 1, `valid_to` null, read by the views as 1.
2. Rollback drill (production has never held this row): run `switch_off_NIFTY.sql`, expect the row closed and the views' read NULL; then run `switch_on_NIFTY.sql` again, expect two rows, one closed and one open, read as 1.
3. Paste the three results.

**Tue 15 Dec** (a reserved NIFTY day; reads return classifications and counts only, entered in the access register, addendum 7):
4. About 09:30: run `switch_day_read_NIFTY.sql`. Expect the morning cycles under one window kind, `MOVE_TO_STOP`, with a status. If it shows `FULL_DAY_SIGMA`, the switch is not acting: tell the engine. If it shows `UNAVAILABLE`, the reason is the status column; that is a legitimate reading, reported as itself.
5. 15:05: look at the Board. Report the corridor tile's label text only. Expected: window unavailable, reason late expiry; no wall and no zero shown.
6. 15:35: look again. Expected: no window (after the stop).
7. After 16:30: run `switch_day_read_NIFTY.sql` again and paste it.

**Rollback at any time:** `switch_off_NIFTY.sql`. The views return to the full-day band on the next cycle.

## 3. SENSEX, Thu 17 Dec

The same, with the SENSEX files: switch on Wed 16 Dec after 16:30 IST (no drill needed if the NIFTY drill passed; the mechanism is the same row shape); reads and looks on Thursday.

## 4. What would make this fail, and what is done then

| Sign | Action |
|---|---|
| Step 4 shows `FULL_DAY_SIGMA` on the expiry day | The switch is not being read. Do not retry; paste the read. The Board stays on the old behaviour, which is safe |
| A wall of 0, or a wall shown beside an unavailable status | Switch off (rollback), paste the read |
| The Board shows an error or a blank corridor tile | Switch off, paste the label or a description; no strike |
| The `/tape` page shows a wrong or empty wall card | Not a switch failure by itself (the tape computes its own walls). Note what is seen; the tape lane reads it |
