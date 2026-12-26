<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_raw_manifest_record_2026-12-11.md -->
# Tape raw-recording manifest (M8 / D-Archive): record, 2026-11-02 to 2026-12-11 (OFL, Fri 2026-12-11 ~16:10 IST; updated ~16:20 IST: engine acceptance, the 20-row correction, 2026-12-11)

Plan and rulings: `tape_raw_manifest_plan_2026-12-11.md`. Prompt: `cc_prompt_tape_raw_manifest.md`. Run by CC on Local, 12:54 to 16:15 IST, read-only on `s3://meridian-tape-raw`; every figure below is from CC's output as pasted by the operator. Nothing committed or pushed. **Accepted by the engine (relay 16:08 IST):** no exposure; the extra counts on reserved rows kept.

## Output
- CSV `C:\tape_manifest\tape_raw_manifest_2026-11-02_to_2026-12-10.csv`, 60 rows (30 day entries x 2 symbols), sha256 `413c69100bf94d8d2a0f3c3fbb85b30a772d3541f02432f38d56b1691b89cba3` (unchanged at 16:13 IST).
- Script `C:\tape_manifest\tape_raw_manifest.py`, sha256 `ed0d527efafe96469385fb4f9f89d4c3170cc4e5d76391abac3d4ac3792cadff`. Allow-list self-test 8/8 PASS before any real data (a number in a reserved row's strike column raises STOP).
- 2026-12-11: CSV `C:\tape_manifest\tape_raw_manifest_2026-12-11.csv`, 2 rows, sha256 `fb9d055555db14901ccb5abc6319c7e169562f94f93ee35db59d5c94113395fc`; script copy `tape_raw_manifest_1211.py`, sha256 `ceb54e526f74d17a5299a90974a8554b9ec518b8166a9cef769f1ab94ef0b10d` (five changes: `LAST` 2026-12-11; 2026-12-11 added to `RESERVED["NIFTY"]`; own CSV; docstring; `ONLY_DAY` so prefixes and CSV cover that day alone). Self-test 8/8 PASS.
- **Folder holding the reserved index-days' downloaded `session/` files (engine condition 3): `C:\tape_manifest\session\`** (subfolders per day). Nothing but the script opened them.
- Logs: `C:\tape_manifest\logs\` (per-call list with times in `step3_*`, `step5_free_20261211_1543.log`, `step6_reserved_20261211_1559.log`, `step1211_*.log`).

## Exposure
No STOP fired in either run. CC reports nothing outside the allow-list was seen for a reserved index-day (no strike range, no price, no segment or session-file content). **Rows touching a reserved prefix: 20 in the first CSV** (12 `both`, 8 `session`, 0 `symbol`; counted from the CSV at 16:13 IST), each with `withheld` strike range: NIFTY `both` and SENSEX `session` on 27 Nov, 30 Nov, 4 Dec, 7 Dec; both indices `both` on 1 and 8 Dec; NIFTY `session` and SENSEX `both` on 2, 3, 9, 10 Dec. **Correction:** an earlier version of this record (and CC's summary) gave 24; that figure was never counted. Plus 2 rows for 2026-12-11 (NIFTY `both`, SENSEX `session`). Reserved-day log lines give only the file kind, bytes and time.

## AWS calls
- Listings, all non-recursive, one day prefix each: 96 good (3 free at 12:57 for 2026-11-02; 68 free 15:43 to 15:50, repeating the 2026-11-02 three; **22 reserved 15:59 to 16:02**, the register's list; **3 for 2026-12-11 at 16:14:31 to 16:14:36**, registered 16:08: NIFTY 81 objects, SENSEX 81, session 4).
- One failed pass 15:37:20 to 15:40:06: 68 listing calls went to prefixes ending in a carriage return (Python's Windows line endings), returned nothing and downloaded nothing; it left 68 empty files and 20 empty folders, named and confirmed empty before removal (`logs\cleanup_cr_names_*.log`). The rerun strips the CR and closes stdin on every call.
- Downloads: 131 `aws s3 cp`, all from `session/<day>/`, all under 5 MB, all rc 0: 82 free, **45 reserved (2 Nov to 10 Dec) plus 4 for 2026-12-11 (16:14:38 to 16:14:48: manifest 16,941 bytes, daily report 42,999 bytes, two subscriptions files 771 and 34,751 bytes), not opened**.

## Findings
- **Segments:** 54 of 56 non-holiday rows (2 Nov to 10 Dec) have every required 5-minute label (75 for 09:15 to 15:30; 16 for the Muhurat session 14:20 to 15:40). 2026-12-11: 75 of 75 on both symbols.
- **2026-11-13 (Fri): nothing in the bucket** under `NIFTY/`, `SENSEX/` or `session/` (no segments, no report, no manifest). Not a holiday in the repo's `trading_calendar.json`. Cause not read. **No raw data exists for that day.** Recorded in the study's sample notes before scoring (`tape_prereg_v0.4_sample_notes.md` N1); not rebuilt from any other source (engine relay 16:08, consultant's ruling).
- **Holidays:** 2026-11-10 (Diwali-Balipratipada, from `trading_calendar.json`; not on the operator's list) and 2026-11-24: one segment per symbol and a `CLOSED` marker each (the recorder's closed-day check).
- **Manifest vs listing:** 0 key-set mismatches (also on 2026-12-11). Hashes not checked (would need segment downloads, outside the task).
- **Gaps over 60 s:** only 2026-11-02 (one gap; three over 10 s), both symbols; 374 of 375 live minutes that day. Every other trading day 375 of 375 (2026-12-11 included); Muhurat 80 of 80.
- **Restarts:** 11-26 (1), 12-02 (2), 12-03 (1), 12-09 (2): these match the six `needrestart` restarts already recorded (`rulings_mr_ofl10.md`, R10-F condition 3). **11-20 (1): not in the `needrestart` list; cause not read** (engine: read when convenient, not urgent). 11-20 also has 79 objects (labels before 09:15 missing; every required label present). `_rN` segments on 11-26, 12-02, 12-03, 12-09. 2026-12-11: 0.
- **Watchdog trips:** 1 each on 11-16, 11-30, 12-07; `absent` on 11-02 and 11-03 (T0 code had no counter); 0 otherwise (2026-12-11: 0).
- **Uploads:** retried, failed attempts, failed: 0 every day.
- **Strikes:** NIFTY 41 option strikes every day; SENSEX 31 to 76 (window ruling and growth), 51 on 2026-12-11; one front expiry per symbol per day. 2026-12-11 front expiries: NIFTY 2026-12-15, SENSEX 2026-12-17 (consistent with SENSEX 11 Dec being free by the rule). Strike range on free rows only.

## For the two uses
- **Hand-loaded backfill (free index-days only; engine 16:08):** raw is complete for every free index-day from 2026-11-02 to 2026-12-10 **except 2026-11-13**, which has none and cannot be loaded from the tape bucket. A per-day load manifest goes to the engine as the load proceeds.
- **D-Archive (engine 16:08, point 7):** files are present and complete by label for 2026-11-02 to 2026-11-26 except 11-13, and for SENSEX 27 and 30 Nov. Whether the depth content is usable is **not yet read**; the next check (free index-days only: levels present, strikes covered, share of the session covered; counts and shares only) is to be run with the backfill's per-day download. The engine makes no claim about archived depth until it is in.

## Open
- Depth check and backfill on free index-days (one pass, one download per day), after the recorder build reaches its STOP.
- Causes of the 11-13 absence and the 11-20 restart (retail box journal / daily report; not read).
