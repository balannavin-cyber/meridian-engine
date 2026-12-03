<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/cc_prompt_expiry_vol_diag.md -->
# CC prompt: final diagnostic on the seen days, volatility response and spreads (MR-EXP1, written Thu 2026-12-03 06:25 IST)

Authorised by the operator 3 Dec 05:59 ("Adopt", ruling R1-23): one bounded diagnostic, four outputs, then stop. Exploratory: no recorded verdict changes. Reads files already on the box (gate b3, own snapshots, to 2026-11-30); opens no database connection; refuses any later day.

- Scripts: `q1q2/vol_diag.py` sha256 `e99fbd16b571643a8066bf93fa58d573b15b8d44e4c075b812bf8913ff138ccc`; `q1q2/test_vol_diag.py` sha256 `677ac902304088b13fa169a531eb7ea65f1217bcc790142c0e4e125b4cb4ecb2` (26 checks, all pass in the chat's workspace under `ulimit -v 700000`).
- Imported, unchanged: `a1_diag.py` `937beb7b483d9acce2736203de024aa01ebed8b9fa410cd81bc0cd8b0cb8abf4`, `run_q.py` `0a5111609333fad289e929f7bcb725c8d2405a2aba70915a1482f6dcbfa70308`, `expiry_solver.py` `620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08`.
- Clock: CPU-heavy (the last diagnostic took about 30 minutes; this reads one of its two sources). Starts before 07:45 IST or after 15:40 IST on a trading day.

## Prompt to paste

```
EXPIRY LANE, FINAL DIAGNOSTIC ON SEEN DAYS. Lane expiry, tree ~/meridian-exp, branch expiry/q1q2. Every condition is binding; if one cannot be met, stop and say which.

Conditions
- You run two scripts and report. You do not edit them and you write no other code. Before anything else, sha256sum must print:
  e99fbd16b571643a8066bf93fa58d573b15b8d44e4c075b812bf8913ff138ccc  docs/research/expiry/q1q2/vol_diag.py
  677ac902304088b13fa169a531eb7ea65f1217bcc790142c0e4e125b4cb4ecb2  docs/research/expiry/q1q2/test_vol_diag.py
  937beb7b483d9acce2736203de024aa01ebed8b9fa410cd81bc0cd8b0cb8abf4  docs/research/expiry/q1q2/a1_diag.py
  0a5111609333fad289e929f7bcb725c8d2405a2aba70915a1482f6dcbfa70308  docs/research/expiry/q1q2/run_q.py
  620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08  docs/research/expiry/q1q2/expiry_solver.py
  If any differs, stop.
- No database connection of any kind. No SQL. Never open, cat, grep, print or copy ~/.merdian_ro_env or any .env file. Never echo an environment variable.
- Do not cd into, edit or run anything in ~/meridian-engine, ~/meridian-cc or ~/meridian-foi.
- Clock: run TZ=Asia/Kolkata date first. On Monday to Friday, start step 3 only before 07:45 or after 15:40 IST. Otherwise stop and say so.
- Every python run is under ulimit -v 700000 and nice -n 10, exactly as written below.
- Data: do not open, cat, head, tail, grep or summarise any .csv file under ~/expiry_data, and compute nothing from the data yourself. You may read only the logs and the vol_diag* files this job writes.
- If a script stops (a line beginning STOP, a traceback, or a non-zero exit), do not retry, do not change anything and do not work around it. Report the last 30 lines of the log and the exit code, and wait.
- No pip install, no branch change. The only commit is step 5.

Steps
1. Print: TZ=Asia/Kolkata date; git log --oneline -1; git status --short; sha256sum docs/research/expiry/q1q2/vol_diag.py docs/research/expiry/q1q2/test_vol_diag.py docs/research/expiry/q1q2/a1_diag.py docs/research/expiry/q1q2/run_q.py docs/research/expiry/q1q2/expiry_solver.py; free -m | sed -n 2p
2. The test (synthetic files only, a few minutes):
   ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/test_vol_diag.py /tmp/vol_diag_test ) > ~/expiry_data/vol_diag_test.log 2>&1; echo "exit $?" >> ~/expiry_data/vol_diag_test.log; tail -3 ~/expiry_data/vol_diag_test.log; grep -c "^PASS" ~/expiry_data/vol_diag_test.log; grep "^FAIL" ~/expiry_data/vol_diag_test.log
   PASS is: "26 checks, 0 failed", "exit 0", a count of 26, no FAIL line. Otherwise stop.
3. The diagnostic, in the background; look at the log's last line every few minutes (it prints one line per day read):
   mkdir -p ~/expiry_data/results_voldiag && ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/vol_diag.py ~/expiry_data/q1q2 ~/expiry_data/results_voldiag ) > ~/expiry_data/vol_diag_run.log 2>&1; echo "exit $?" >> ~/expiry_data/vol_diag_run.log
4. When it has ended, show me verbatim: tail -2 ~/expiry_data/vol_diag_run.log; ls -l ~/expiry_data/results_voldiag
   PASS is: "VOLDIAG DONE" then "exit 0", and two files vol_diag.json and vol_diag_summary.md.
5. Only if step 4 passed, copy the outputs and the two logs into the tree and commit them by explicit path, then push:
   mkdir -p docs/research/expiry/q1q2/voldiag_2026-12-03 && cp ~/expiry_data/results_voldiag/vol_diag.json ~/expiry_data/results_voldiag/vol_diag_summary.md ~/expiry_data/vol_diag_test.log ~/expiry_data/vol_diag_run.log docs/research/expiry/q1q2/voldiag_2026-12-03/ && git add docs/research/expiry/q1q2/voldiag_2026-12-03/vol_diag.json docs/research/expiry/q1q2/voldiag_2026-12-03/vol_diag_summary.md docs/research/expiry/q1q2/voldiag_2026-12-03/vol_diag_test.log docs/research/expiry/q1q2/voldiag_2026-12-03/vol_diag_run.log && git status --porcelain && git commit -m "EXP1: final diagnostic on seen days, outputs (exploratory; no verdict changes)" && git push origin expiry/q1q2
   Report the commit id. Add nothing else.
```

## What comes back to the lane's chat

The commit id. The lane reads the outputs from the branch.
