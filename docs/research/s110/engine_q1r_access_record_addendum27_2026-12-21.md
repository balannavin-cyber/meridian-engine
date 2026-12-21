<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum27_2026-12-21.md -->

# Q1-R access register — addendum 27 (21 Dec 2026)

**Written:** Mon 21 Dec 2026, 18:45 IST, read from the clock (engine lane, S110), **before** the run below.

| Field | Entry |
|---|---|
| Purpose | READ-2 stage 2: the atlas for the thirteen weeks (register addendum 107) |
| Script | `run_read2_stage2.py`, version `READ2-S2-v1` |
| Index-days read | NIFTY 24 Aug to 26 Nov 2026; SENSEX 24 Aug to 30 Nov 2026 (SENSEX 27 and 30 Nov are free days). **No reserved index-day** |
| How that is enforced | The script refuses a window that passes `run_x1_put_wall.WINDOW_END` and calls `replay_situations.refuse_reserved` on every weekday of the window before any query. Every query carries an upper date bound at the window end. A row whose next session or expiry lies past the window end gets no outcome at that horizon. Both refusals are tested with planted faults |
| Tables | `market_spot_snapshots` only (the index's one-minute points). Everything else comes from the two stage 1 files on the box, accepted by hash (addendum 106) |
| Tape | Not read |
| What leaves the box | The printed report: D values in units, shares and counts. No index level, strike or price. The atlas file stays in `runtime/read2/` on the box |
