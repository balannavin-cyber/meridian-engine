<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_prereg_v0.4_sample_notes.md -->
# Tape pre-registration v0.4: sample notes (dated, before the scoring run)

Companion to `claude/tape_preregistration_v0.4.md` (binding; not changed by this file). Each note is dated and written **before** the one scoring run, which waits until after the expiry study's look in early February 2027 (operator ruling 2026-12-11 12:37 IST, option C; engine relay 12:40 IST). Notes record facts about the sample's inputs; they change no rule.

| # | Written (IST) | Day(s) | Note | Source |
|---|---|---|---|---|
| N1 | Fri 2026-12-11 ~16:15 | **2026-11-13 (Fri)** | **No raw recording exists.** The bucket `s3://meridian-tape-raw` holds nothing under `NIFTY/2026-11-13/`, `SENSEX/2026-11-13/` or `session/2026-11-13/` (no segments, no daily report, no manifest). The day is a trading day in the repo's `trading_calendar.json`. **It is not rebuilt from any other source** (engine relay 2026-12-11 16:08 IST, per the consultant's ruling); it enters the scoring run as a day with no tape. Cause of the absence not read. | `tape_raw_manifest_record_2026-12-11.md` |
| N2 | Fri 2026-12-11 ~16:15 | Reserved index-days of the expiry quote study (NIFTY 27 and 30 Nov, 1, 4, 7, 8, 11, 14 Dec and onward; SENSEX 1, 2, 3, 8, 9, 10 Dec and onward; each expiry day and the two sessions before it) | Not loaded into the six hand-loaded end-of-day tables before February (engine relay 12:40 IST, point 4). The backfill covers free index-days only. | `tape_raw_manifest_plan_2026-12-11.md` |
