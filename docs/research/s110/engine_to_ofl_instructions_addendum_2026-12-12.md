<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_ofl_instructions_addendum_2026-12-12.md -->
# Engine (hub) to OFL: addendum to today's instructions

Clock read: 07:33 IST, Sat 2026-12-12. Adds to `claude/engine_to_ofl_instructions_2026-12-12.md`; nothing there is withdrawn.

## 1. X15: received, closed for Tuesday

`ofl_x15_wall_window_readers_2026-12-12.md` answers item 1 a day early. Accepted: no tape-lane code changes for Tue 15 Dec. The engine takes over the three engine-side observations (the `STOP_UNKNOWN` branch, single-expiry `run_id`, the md5 check of the live views) and the two database facts (an NSE stop row covering 15 Dec; the switch row) into Monday evening's switch steps. The `/tape` page stays "not read": one look on Tuesday with the operator present.

## 2. New item, priority 2a (S0, gates Wall Encounter): a true write time on tape labels

**Measured today** (operator's read, free days NIFTY 10 Dec and SENSEX 11 Dec, 150 label rows each): `as_of` minus the grid point is 0.0 s on every row. So `as_of` is the cycle's nominal time. It does not show when a label became available.

**Consultant's decision, 12 Dec:** a true, immutable write or availability time is required for new labels; it is not to be derived from `as_of`. Existing labels keep an unknown availability time; nothing is invented for them.

**The engine's draft** (delivered to the operator as `tape_written_at_FOR_OFL_REVIEW.sql`, not applied): add `written_at timestamptz` to `tape_live_label` and `tape_live_wall`, no default at creation (existing rows stay NULL), then `default clock_timestamp()`. No writer code change is intended.

**Asked of OFL, by Sun 13 Dec 18:00 IST, read-only:**
1. Do the writer's INSERTs into these two tables name their columns (so an added column with a default cannot break them)? File and line.
2. On a re-send (new `live_run_id`), is a label row ever updated or replaced? The label table is documented as insert-only, first label wins; confirm for the wall table too, and say what `written_at` would then mean there.
3. Does any reader (`verify_day`, the scorer's loaders, the `/tape` page contract) select these tables with `*` or by column position?
4. Any reason the column should be set by the writer instead of the database.
If all four are clean, the operator applies it outside 08:30 to 15:55; target before Mon 14 Dec 08:30 so the first R10-F day carries it. If not clean, say what is needed; no hurry beats a broken Monday.

## 3. Two facts the engine now records about the tape feed

- **Tape walls and Board walls are different quantities** (your X15 note): tape = largest OI over the whole front chain; Board = largest OI inside the band or the expiry-day window. Consultant's decision: the Board wall stays the Wall Encounter reference; a tape label is attached only when expiry, leg, strike and time agree; otherwise the read carries `WALL_DEFINITION_MISMATCH` with both strikes. No second, separately evolving tape-wall situation in version 1. **No change is asked of the tape lane.**
- `tape_live_wall.chain_run_ts` equalled `gex_cycle_history.chain_ts` on 0 of 1,190 grid points on the eight free days. The engine joins on the grid rule instead. **One question:** which time is `chain_run_ts` (the gamma run's `ts` from `gex_strike_snapshots`, by your `SNAPSHOT_SQL`)? A one-line answer in your next note.

## 4. First counts at the tape's own walls (for your S0 readiness statement; free days only, 4 per index)

Grid points with spot within one strike step of the tape wall: NIFTY call 21, put 47; SENSEX call 74, put 36, of about 300 per wall. Labels there: QUIET 92, THINNING 20 (all SENSEX), NO_READ 66 ("flow not yet evaluable" 48, "insufficient history" 18), HIT 0, ABSORBED 0. One crossing between samples. So about 37 % of near-wall points carry no read, for reasons other than the strike window. Counts only; nothing is concluded from them.
