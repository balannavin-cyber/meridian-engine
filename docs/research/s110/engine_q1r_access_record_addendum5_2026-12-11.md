<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_q1r_access_record_addendum5_2026-12-11.md -->
# Engine lane: accesses to Q1-R reserved days, fifth addendum (S110, Fri 11 Dec)

**Written** Fri 2026-12-11 12:44 IST (clock read 12:43:31), **before** the reads in section 15 were made. Sections 17
and 18 were added at 16:07 IST (clock read 16:06:33): 17 records what was done under 15; 18 was entered before its
reads. It continues the access record of 5 Dec and its four addenda, which are unchanged. The engine lane owns the
register.

**Reserved index-days in scope** (frozen pre-registration, section 3; table in
`engine_q1r_reserved_days_and_tape_2026-12-11.md`, adopted by the operator 12:37 IST):
- NIFTY: 27 Nov, 30 Nov (controls of the 1 Dec expiry; **missing from the earlier addenda, added here**), 1, 4, 7,
  8 Dec, and today 11 Dec (control of the 15 Dec expiry).
- SENSEX: 1, 2, 3, 8, 9, 10 Dec.

**Rule applied:** a read of a reserved index-day returns counts, times, statuses and classifications only. It returns
no price, gamma, pin, wall strike, quote, or anything that gives the index level.

## 15. Planned: the tape raw-recording manifest (OFL lane; the operator runs the commands from Local)

- **Asked by** the OFL lane through the operator, 12:43 IST. **Purpose:** the per-day manifest M8 (files present,
  completeness, strikes covered), for the hand-loaded backfill and the archived-depth question.
- **Bucket:** `s3://meridian-tape-raw`. **Method:** one non-recursive `aws s3 ls` per prefix; only the small
  `session/` files are downloaded; no segment object is opened.

| Prefix | Days | Reserved index on those days |
|---|---|---|
| `NIFTY/<day>/` | 2026-11-27, 11-30, 12-01, 12-04, 12-07, 12-08 | NIFTY |
| `SENSEX/<day>/` | 2026-12-01, 12-02, 12-03, 12-08, 12-09, 12-10 | SENSEX |
| `session/<day>/` | 2026-11-27, 11-30, 12-01, 12-02, 12-03, 12-04, 12-07, 12-08, 12-09, 12-10 | Whichever index is reserved that day (both on 1 and 8 Dec). The prefix holds the daily report, the checksum manifest and the subscriptions file for both indices |

- **What is returned for a reserved index-day:** object counts and bytes, first and last segment label, the `CLOSED`
  marker, the checksum file's line count, objects in one list and not the other; from the daily report: minutes live
  against expected, restarts, feed gaps, watchdog trips, uploads failed or retried; from the subscriptions file: the
  **number** of strikes and the front expiry date.
- **What is not returned:** the lowest and highest strike, the strike list, or any content of a segment.
- **A file that holds more than is returned:** the subscriptions file of a reserved index-day holds that day's strike
  list, and must be downloaded to Local to be counted. The script prints the count and the front expiry only. The
  downloaded files stay in one named folder and nothing else opens them. The OFL lane records the folder's path in
  its manifest record.
- **Segment labels and byte counts** are times and sizes. They are not market values.
- **Order:** the free-only prefixes (2 to 26 Nov) first. The prefixes above only after this entry exists.
- **Later:** 11 Dec (NIFTY reserved) is added after its close by the same method, under a new line in this register.

## 16. A gap in the earlier addenda, found today

The earlier addenda list NIFTY sample days from 1 Dec. NIFTY 27 and 30 Nov are controls of the 1 Dec expiry and were
not listed. Engine reads that touched them, as far as found so far, returned counts only:
- `gex_run_v2` distinct runs per day and rule version, 23 to 30 Nov (addendum 2, read 6.2);
- `gex_cycle_history` span, day count and null counts (10 Dec);
- `tape_live_label` counts by label and reason from 30 Nov (10 Dec).

No read of a price, gamma or pin of NIFTY 27 or 30 Nov has been found. **The check of the S109 and S110 records for
those two days is not complete;** its result is added here when it is.

Measurements M1 and M2 of increment 2 exclude both days for NIFTY (M2 specification, frozen 12:37 IST).

## 17. What was done under section 15 (the OFL lane's report, relayed by the operator 16:05 IST)

- The 22 reserved prefixes (6 + 6 + 10) were listed between 15:59 and 16:02 IST, as registered. Their 45 files were
  downloaded and opened only by the script. Folder: `C:\tape_manifest\session\` on Local.
- Output: `C:\tape_manifest\tape_raw_manifest_2026-11-02_to_2026-12-10.csv`, 60 rows, sha256 beginning `413c6910`
  and ending `cba3` (as relayed; the engine has not seen the file). Record:
  `claude/ofl/tape_raw_manifest_record_2026-12-11.md`.
- **Exposure reported: none.** No stop fired. Every row that touches a reserved prefix shows `withheld` for the
  strike range (24 rows by the lane's count; the engine has asked how 24 is made up, since 10 reserved days give 20
  rows).
- **Extra fields on reserved rows, accepted by the engine at 16:07:** count of segment labels outside the session
  window, count of `_rN` segments, count of manifest-key differences, whether the report is present, and the day
  kind. All are counts or statuses.
- **Relayed to the engine in summary form:** NIFTY subscribes 41 strikes every day; SENSEX 31 to 76. These are
  counts over all days, reserved ones included.

## 18. Planned (entered 16:07 IST, before the reads): the same manifest for Fri 11 Dec

| Prefix | Reserved index |
|---|---|
| `NIFTY/2026-12-11/` | NIFTY (control of the 15 Dec expiry) |
| `SENSEX/2026-12-11/` | none (free by the rule) |
| `session/2026-12-11/` | NIFTY |

Same method and the same returned fields as section 15. The strike range is withheld on the NIFTY row.
