<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_q1r_access_record_addendum_2026-12-05.md -->
# Engine lane: accesses to Q1-R sample days, addendum to `claude/engine_q1r_access_record_2026-12-05.md`

**Written:** Sat 2026-12-05 10:15 IST, engine session S109. The first record ends at section 4; this continues its numbering. The first record is unchanged.

## 5. Reads made after the first record was written

Each was checked against section 7 first. None touches a day and symbol that is in the sample, except the one row count in 5.4.

**5.1 About 07:30 IST. Board on staging, SENSEX only** (bundle `index-DtGmouKv.js`, with the staging-only test overrides). Seen: the SENSEX 4 Dec 15:40 run's corridor 81,000 to 84,000 and pin 83,500, as on live. SENSEX on 4 Dec is not in the sample. NIFTY was deliberately not opened.

**5.2 10:00 IST. Board on live, SENSEX only**, after the round 2 promote (bundle `index-Ddc_JnGt.js`): Home, Board Overview, Board Pin tab. Seen for SENSEX 4 Dec 15:40: spot 83,796.9, corridor 81,000 to 84,000, pin 83,500 at 9.6 % of band gross, runner-up 84,000, flip 84,274, max pain 83,800, net gamma, front IV 14.7, straddle ±1,288. Vendor-gamma Board figures, of the kind in section 3. NIFTY was not opened.

**5.3 10:14 to 10:15 IST. The history writer's own `fetch_walls`, on the production box, read only.**
- First attempt: the latest SENSEX run before 2026-11-26 09:00 UTC and before 2026-11-30 18:30 UTC in `v_gex_strike_walls`. Both look-ups returned no rows; nothing was read.
- Second attempt: the latest SENSEX run of 4 Dec. Returned, in full: `2026-12-04T10:10:05.103545+00:00 2026-12-10 {'call_wall': 84000.0, 'put_wall': 81000.0, 'window_kind': 'FULL_DAY_SIGMA', 'move_status': None, 'move_to_stop_points': None}`. Not a sample day for SENSEX; the same two walls the Board shows.

**5.4 10:05 IST. `gex_cycle_history`, row count only**, in the read-back of the three new columns: `rows_total 6753, non_null 0`. The count spans every stored day, sample days included. No row content was returned.

**5.5 Still to come, listed in advance.** On Mon 7 Dec the engine will ask for a count of that day's **SENSEX** `gex_cycle_history` rows by `wall_window_kind`, to prove the writer's upsert. SENSEX on 7 Dec is not in the sample (its controls for 10 Dec are 8 and 9 Dec). NIFTY rows of 7 Dec will not be read: by section 3 of the frozen text 4 Dec and 7 Dec are the two sessions before the NIFTY expiry of 8 Dec.
