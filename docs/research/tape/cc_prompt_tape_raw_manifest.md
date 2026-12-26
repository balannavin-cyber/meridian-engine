<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/cc_prompt_tape_raw_manifest.md -->
# CC prompt: tape raw-recording manifest M8 (written Fri 2026-12-11 ~12:55 IST, MR-OFL11)

Authority: engine relays 12:25, 12:40 and 12:47 IST and the operator's word at 12:50 ("prepare CC to fetch this with least inputs"). Plan: `claude/ofl/tape_raw_manifest_plan_2026-12-11.md`. Open CC from PowerShell with `Set-Location C:\wt-tape-rec; claude --continue`; footer must show manual mode. Single-use prompt: leaves PK at the lane's close.

```
TAPE RAW MANIFEST (M8). Separate task from the recorder build; the build stays as it is, uncommitted. This task MAY use the AWS CLI already configured on this machine, READ-ONLY on s3://meridian-tape-raw (region eu-north-1). Allowed AWS commands, nothing else: `aws s3 ls <one day prefix>/` (non-recursive) and `aws s3 cp` FROM the bucket TO C:\tape_manifest\ for files under session/<day>/ only, each under 5 MB (check the size in the listing first). Never rm, mv, sync, put, or any recursive listing of the bucket or of a symbol prefix. Never read ~/.aws or any credential or env file. No commit, no push. Tee-Object or tee every run to a log in C:\tape_manifest\logs\.

RESERVED INDEX-DAYS (fixed input; never infer from data):
NIFTY: 2026-11-27, 2026-11-30, 2026-12-01, 2026-12-04, 2026-12-07, 2026-12-08.
SENSEX: 2026-12-01, 2026-12-02, 2026-12-03, 2026-12-08, 2026-12-09, 2026-12-10.
session/<day>/ counts as reserved on any day where either index is reserved.
Days in scope: every trading day 2026-11-02 to 2026-12-10, plus 2026-11-08 (Muhurat, Sunday); 2026-11-24 was a holiday (list it if the bucket has it). 2026-12-11 is OUT of scope.

EXPOSURE RULE (binding): you, CC, must never see the contents of a file from a reserved index-day. Learn every file format from the repo code (services/tape_runner, read-only) and from FREE days only. Never cat, head, Read or print a session/ file of a reserved day; only the script reads them, and the script prints only the allowed fields. For a reserved index-day the allowed fields are: object counts, bytes, segment labels, CLOSED marker, MANIFEST.sha256 line count, minutes live / expected, restarts, gaps over 10 s and over 60 s, watchdog trips, upload failures and retries, number of option strikes, front expiry date. NOT the lowest or highest strike, nothing else. If anything outside that list would be printed or has been seen (a strike range or price for a reserved index-day, anything from a segment), STOP at once and tell me exactly what was seen.

STEPS (run straight through; ask me only at permission prompts or if a stop condition fires):
1. Create C:\tape_manifest\ (refuse if it exists and is not empty; print its listing). Subfolders: session\, listings\, logs\.
2. From repo code only: the names and shapes of the session/ files (daily report fields, MANIFEST.sha256, subscriptions file, CLOSED marker), the session line or rule that gives the expected segment labels per day, and where restarts, gaps, watchdog trips and upload counts sit in the daily report. Print a short table of what you will read and from where.
3. Free day 2026-11-02 only: the three non-recursive listings and the session/ downloads; check your format reading against it. You may look at this free day's files.
4. Write C:\tape_manifest\tape_raw_manifest.py (standard library; reads only C:\tape_manifest\listings and C:\tape_manifest\session; allow-list per field; reserved table as a constant; raises and prints "STOP: field <name> outside allow-list on reserved <symbol> <day>" rather than print anything else). Output C:\tape_manifest\tape_raw_manifest_2026-11-02_to_2026-12-10.csv, one row per (day, symbol), plus a summary: days with every expected segment, days missing segments (which labels), manifest mismatches, days with a gap over 60 s, restarts, strike counts.
5. FREE prefixes, all days: one command looping over the fixed list, saving each `aws s3 ls` output to listings\<symbol>_<day>.txt and downloading free session/ files. Then run the script on free days.
6. RESERVED prefixes (the 22 above, already in the engine's access register): the same, downloading reserved session/ files without opening them. Then run the script on all days.
7. Print the summary and the CSV path, the sha256 of the CSV and of the script, and the exact list of prefixes listed and files downloaded, with times. STOP. Nothing committed.
```
