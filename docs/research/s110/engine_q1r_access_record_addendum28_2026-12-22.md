<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum28_2026-12-22.md -->

# Q1-R access register — addendum 28 (22 Dec 2026)

**Written:** Tue 22 Dec 2026, 05:15 IST, read from the clock (engine lane, S110), **before** the run below.

| Field | Entry |
|---|---|
| Purpose | READ-2 stage 2, version 2: the corrected atlas for the thirteen weeks (register addendum 109) |
| Script | `run_read2_stage2.py`, version `READ2-S2-v2` |
| Index-days read | NIFTY 24 Aug to 26 Nov 2026; SENSEX 24 Aug to 30 Nov 2026 (SENSEX 27 and 30 Nov are free days). **No reserved index-day.** The same scope as addendum 27 |
| How that is enforced | Unchanged from addendum 27: the script refuses a window that passes `run_x1_put_wall.WINDOW_END` and calls `replay_situations.refuse_reserved` on every weekday of the window before any query; every query carries an upper date bound at the window end; both refusals are tested with planted faults. The new strike-reach test reads only index points of a day up to 15:10 of that same day |
| Tables | `market_spot_snapshots` only (the index's one-minute points). Everything else comes from the two stage 1 files on the box, accepted by hash (addendum 106) |
| Tape | Not read |
| What leaves the box | The printed report: shares, counts, D values in units and per cent. No index level, strike or price. The atlas file, which lists each reach with its strike and time, stays in `runtime/read2/` on the box |
