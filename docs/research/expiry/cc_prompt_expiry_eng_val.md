<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/cc_prompt_expiry_eng_val.md -->
# CC prompt: engineering validation on the extracts already on the box (MR-EXP1, written Thu 2026-12-03 08:21 IST)

Authorised by the operator 3 Dec 08:10 ("Go with this", ruling R1-26): one bounded engineering validation on existing data, then the E3 release package. Seen days only (to 2026-11-30); an iterated engineering check, not a prospective test; no recorded research verdict changes. Reads files already on the box; opens no database connection; refuses any later day.

- Scripts (branch `expiry/q1q2`, head `7642fcd`): `q1q2/eng_val.py` sha256 `ef11dc284a2a49cc34c5e56428b2bb84f7d7d712254e162dd0de1fa39b9ba249`; `q1q2/test_eng_val.py` sha256 `9e5292506b8293b1cea68a3d8b0b0a85e4b63909958bca2ef9de8c66e9878b2d` (17 checks, all pass in the chat's workspace under `ulimit -v 700000`).
- Run time: about 2 minutes for the test; the run itself is one Python process on one core, estimated 30 to 60 minutes on the box (126 day-files, 9 solves a run).
- Clock: the prompt as written starts the run only before 08:30 or after 15:40 IST on a trading day, the lane's reading so far for a job of this length. Ruling S108-J allows `ulimit -v` jobs in market hours and bars the fixture suite, backfills and replays; this job is none of those. If the operator rules that it may run in market hours, he adds the line `OPERATOR: MARKET HOURS ALLOWED` at the top of the paste, and the clock condition below then does not apply.

## Prompt to paste

```
EXPIRY LANE, ENGINEERING VALIDATION ON SEEN DAYS. Lane expiry, tree ~/meridian-exp, branch expiry/q1q2. Every condition is binding; if one cannot be met, stop and say which.

Conditions
- You run two scripts and report. You do not edit them and you write no other code.
- No database connection of any kind. No SQL. Never open, cat, grep, print or copy ~/.merdian_ro_env or any .env file. Never echo an environment variable.
- Do not cd into, edit or run anything in ~/meridian-engine, ~/meridian-cc or ~/meridian-foi.
- Clock: run TZ=Asia/Kolkata date first. On Monday to Friday, start step 4 only before 08:30 or after 15:40 IST, unless the first line of this paste reads exactly "OPERATOR: MARKET HOURS ALLOWED". Otherwise stop after step 3 and say so.
- Every python run is under ulimit -v 700000 and nice -n 10, exactly as written below.
- Data: do not open, cat, head, tail, grep or summarise any .csv file under ~/expiry_data, and compute nothing from the data yourself. You may read only the logs and the eng_val* files this job writes.
- If a script stops (a line beginning STOP, a traceback, or a non-zero exit), do not retry, do not change anything and do not work around it. Report the last 30 lines of the log and the exit code, and wait.
- No pip install, no branch change. The only commit is step 6.

Steps
1. git pull --ff-only origin expiry/q1q2 ; git log --oneline -1   (the head must be 7642fcd or later)
2. Print: TZ=Asia/Kolkata date; git status --short; free -m | sed -n 2p; sha256sum docs/research/expiry/q1q2/eng_val.py docs/research/expiry/q1q2/test_eng_val.py docs/research/expiry/q1q2/run_qr.py docs/research/expiry/q1q2/vol_diag.py docs/research/expiry/q1q2/a1_diag.py docs/research/expiry/q1q2/run_q.py docs/research/expiry/q1q2/expiry_solver.py
   It must print exactly these; if any differs, stop:
   ef11dc284a2a49cc34c5e56428b2bb84f7d7d712254e162dd0de1fa39b9ba249  docs/research/expiry/q1q2/eng_val.py
   9e5292506b8293b1cea68a3d8b0b0a85e4b63909958bca2ef9de8c66e9878b2d  docs/research/expiry/q1q2/test_eng_val.py
   185469044a49043884ef629f10f803d826ac8e8155bdbe43ad634689f5670967  docs/research/expiry/q1q2/run_qr.py
   e99fbd16b571643a8066bf93fa58d573b15b8d44e4c075b812bf8913ff138ccc  docs/research/expiry/q1q2/vol_diag.py
   937beb7b483d9acce2736203de024aa01ebed8b9fa410cd81bc0cd8b0cb8abf4  docs/research/expiry/q1q2/a1_diag.py
   0a5111609333fad289e929f7bcb725c8d2405a2aba70915a1482f6dcbfa70308  docs/research/expiry/q1q2/run_q.py
   620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08  docs/research/expiry/q1q2/expiry_solver.py
   Then: ls -d ~/expiry_data/*/ ; ls ~/expiry_data/q1f | head -5   (folder names only). If ~/expiry_data/q1q2 or ~/expiry_data/q1f does not exist, stop and report the folder names.
3. The test (synthetic files only, about 2 minutes):
   ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/test_eng_val.py /tmp/eng_val_test ) > ~/expiry_data/eng_val_test.log 2>&1; echo "exit $?" >> ~/expiry_data/eng_val_test.log; tail -3 ~/expiry_data/eng_val_test.log; grep -c "^PASS" ~/expiry_data/eng_val_test.log; grep "^FAIL" ~/expiry_data/eng_val_test.log
   PASS is: "ALL PASS", "exit 0", a count of 17, no FAIL line. Otherwise stop.
4. The run, in the background; look at the log's last line every few minutes (it prints one line per day read):
   mkdir -p ~/expiry_data/results_engval && ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/eng_val.py ~/expiry_data/q1q2 ~/expiry_data/q1f ~/expiry_data/results_engval ) > ~/expiry_data/eng_val_run.log 2>&1; echo "exit $?" >> ~/expiry_data/eng_val_run.log
5. When it has ended, show me verbatim: tail -2 ~/expiry_data/eng_val_run.log; ls -l ~/expiry_data/results_engval
   PASS is: "ENGVAL DONE" then "exit 0", and two files eng_val.json and eng_val_summary.md.
6. Only if step 5 passed, copy the outputs and the two logs into the tree and commit them by explicit path, then push:
   mkdir -p docs/research/expiry/q1q2/engval_2026-12-03 && cp ~/expiry_data/results_engval/eng_val.json ~/expiry_data/results_engval/eng_val_summary.md ~/expiry_data/eng_val_test.log ~/expiry_data/eng_val_run.log docs/research/expiry/q1q2/engval_2026-12-03/ && git add docs/research/expiry/q1q2/engval_2026-12-03/eng_val.json docs/research/expiry/q1q2/engval_2026-12-03/eng_val_summary.md docs/research/expiry/q1q2/engval_2026-12-03/eng_val_test.log docs/research/expiry/q1q2/engval_2026-12-03/eng_val_run.log && git status --porcelain && git commit -m "EXP1: engineering validation on seen days, outputs (no research verdict changes)" && git push origin expiry/q1q2
   Report the commit id. Add nothing else.
```

## What comes back to the lane's chat

The commit id. The lane reads the outputs from the branch.

## If the Fyers folder is elsewhere

The run takes the Fyers extract's folder as its second argument. If `~/expiry_data/q1f` does not exist the script still runs and reports no Fyers pairs; it does not stop.
