<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/tape_raw_manifest_plan_2026-12-11.md -->
# Tape raw-recording manifest (M8 / D-Archive): plan and scope (OFL, Fri 2026-12-11 ~12:35 IST; revised ~12:50 IST on the engine relay of 12:40; register confirmed by the engine 12:47 IST)

**Asked:** engine relay via the operator, Fri 2026-12-11 12:25 IST: one per-day manifest of the raw recordings from 2 Nov (files present, completeness, strikes covered). It serves both the hand-loaded backfill (engine note 2026-12-11 section 3.4) and the archived-depth question (design v0.3 amendment, section 4.7, cohort D-Archive, measurement M8).

## Rulings relayed 12:40 IST (engine, with the operator's 12:37 ruling on the scoring run)

1. Manifest covers every day from 2 Nov, both indices. The advisor's hold on 27 Nov, 30 Nov and December is lifted for the manifest.
2. On a **reserved index-day** the manifest carries: object counts, bytes, segment labels, the `CLOSED` marker, checksum (manifest) line count, minutes live, restarts, gaps, watchdog trips, upload failures, the number of strikes and the front expiry date. It **leaves out the lowest and highest strike.** Free index-days as planned (strike range included).
3. **Reserved index-days** (each expiry day and the two sessions before it, per index):
   - NIFTY: 27 Nov, 30 Nov, 1, 4, 7, 8, 11, 14 Dec, and onward by the same rule.
   - SENSEX: 1, 2, 3, 8, 9, 10 Dec, and onward by the same rule.
   - Before any later day is treated as free, check it against the data's front expiry; a holiday shifts the pattern.
4. **Backfill load** into the six end-of-day tables: free index-days only. No reserved index-day before February.
5. **Scoring run** (tape pre-registration): waits until after the expiry study's look in early February (operator 12:37, option C). The study's sample and rules are unchanged; only the date moves.
6. 27 and 30 Nov are NIFTY controls (the engine's records had missed them).
7. **Before any reserved index-day is listed, the OFL lane sends the list of prefixes to the engine, so each read is entered in the access register first.**

## Engine confirmation, relayed 12:47 IST

1. The register holds all three prefix groups exactly as listed below (six NIFTY days, six SENSEX days, ten `session/` days). They may be listed **after** the free-only prefixes.
2. A read of `session/<day>/` is recorded as a read of whichever index is reserved that day, and of both on 1 and 8 Dec.
3. Subscriptions files of reserved index-days: downloading them to count strikes is accepted on the stated terms (the script prints the count and the front expiry only; the files stay in one named folder that nothing else opens). **That folder's path goes in the manifest record.** Folder: `C:\tape_manifest\session\` on Local (operator to confirm it is new and empty before the first download).
4. 11 Dec: after its close. The three prefixes for that day go to the engine first; it gets its own line in the register.
5. **Stop rule:** if any listing or report field shows anything outside the allowed list (a strike range on a reserved index-day, a price, anything from a segment), stop and report what was seen, so it is entered as a disclosed exposure.

## Days and their status (trading days 2 Nov to 10 Dec; 11 Dec after its close, separately)

Holiday 24 Nov; 8 Nov Muhurat special session (Sunday). From the relay's list; nothing here is derived from data.

| Day | NIFTY | SENSEX |
|---|---|---|
| 2 Nov to 26 Nov (all) | free | free |
| 27 Nov, 30 Nov | **reserved** | free |
| 1 Dec | **reserved** | **reserved** |
| 2 Dec, 3 Dec | free | **reserved** |
| 4 Dec, 7 Dec | **reserved** | free |
| 8 Dec | **reserved** | **reserved** |
| 9 Dec, 10 Dec | free | **reserved** |
| 11 Dec (today) | **reserved** | free by the rule (next SENSEX expiry Thu 17 Dec, controls 15 and 16 Dec); to be checked against the data's front expiry |

## Prefixes that touch a reserved index-day (in the engine's access register, 12:47 IST)

Bucket `s3://meridian-tape-raw`. The `session/<day>/` prefix holds files for **both** indices (daily report, `MANIFEST.sha256`, subscriptions), so it is a read of the reserved index on any day where either index is reserved.

- `NIFTY/2026-11-27/`, `NIFTY/2026-11-30/`, `NIFTY/2026-12-01/`, `NIFTY/2026-12-04/`, `NIFTY/2026-12-07/`, `NIFTY/2026-12-08/`
- `SENSEX/2026-12-01/`, `SENSEX/2026-12-02/`, `SENSEX/2026-12-03/`, `SENSEX/2026-12-08/`, `SENSEX/2026-12-09/`, `SENSEX/2026-12-10/`
- `session/2026-11-27/`, `session/2026-11-30/`, `session/2026-12-01/`, `session/2026-12-02/`, `session/2026-12-03/`, `session/2026-12-04/`, `session/2026-12-07/`, `session/2026-12-08/`, `session/2026-12-09/`, `session/2026-12-10/`
- 11 Dec, to be sent after its close for its own register line: `NIFTY/2026-12-11/`, `SENSEX/2026-12-11/`, `session/2026-12-11/`.

Per prefix: one non-recursive listing (`aws s3 ls`), and downloads of the `session/` small files only. No segment is opened.

## What the manifest reads (no market values)

Per day and symbol, one day prefix at a time (never a bucket-wide recursive listing):
- **Files present:** segment object count and total bytes; expected count from that day's session line (5-minute segments from start to stop); segment labels; `CLOSED` marker if any; `MANIFEST.sha256` present and its line count; objects in S3 not in the manifest and the reverse.
- **Completeness:** from `daily_report_<day>.json`, **named fields only** (an allow-list in the script): minutes live against minutes expected, restarts, feed gaps over 10 s and over 60 s, watchdog trips, uploads failed or retried. The report is never printed whole (it may hold fields outside the list); the operator does not open it.
- **Strikes covered:** from the day's subscriptions file: front expiry resolved, number of option strikes; lowest and highest strike on free index-days only.

Nothing reads segment contents (no ticks, no depth, no prices).

## Who runs it

A read-only script (written by CC on Local after the recorder build reaches its STOP; CC itself touches no network) takes the downloaded `session/` files and saved per-prefix listings, applies the reserved table above as a fixed input (it never infers reservation from data), writes one CSV row per day and symbol and a summary, and **stops with a named message** if a field outside the allow-list would be printed for a reserved index-day. The operator runs the S3 commands from Local (MERIDIAN CLI) with the day list fixed in each command: free-only prefixes first; reserved prefixes after (register confirmed 12:47). Output: `tape_raw_manifest_2026-11-02_to_2026-12-10.csv` and a short record in this folder, naming `C:\tape_manifest\session\`; sent to the engine through the operator.

## Not in this manifest

Whether a day was hand-loaded into the six end-of-day tables (database counts; a separate read). The live tables from 2026-11-30 (cohort D-Live, already known).
