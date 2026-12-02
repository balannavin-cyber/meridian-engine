<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/cc_prompt_expiry_a1_diag.md -->
# CC prompt: diagnostic on the seen days (MR-EXP1, written Thu 2026-12-03 04:55 IST)

Approved by the operator 3 Dec 04:22 ("go ahead", ruling R1-20) for the A1 part. The P3-noise part (`--p3noise`) is an addition; the operator allows it by leaving the flag in. Descriptive only: no recorded verdict changes. Reads files already on the box; opens no database connection; refuses any day after 2026-11-30.

- Scripts: `q1q2/a1_diag.py` sha256 `937beb7b483d9acce2736203de024aa01ebed8b9fa410cd81bc0cd8b0cb8abf4`; `q1q2/test_a1_diag.py` sha256 `b54086ec057ed669bbc656d8383da975e14ffecaaa9af9f00d92a46502282827` (30 checks, all pass in the chat's workspace under `ulimit -v 700000`).
- Unchanged and imported: `run_q.py` `0a5111609333fad289e929f7bcb725c8d2405a2aba70915a1482f6dcbfa70308`, `expiry_solver.py` `620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08`.
- Clock: one core for an unmeasured time (the full run of 2 Dec took 68 minutes; this reads two of its four sources). STREAMS X9 keeps CPU-heavy jobs outside 08:30–15:40 IST on trading days, so it starts before 07:00 IST or after 15:40 IST.

## Prompt to paste

```
EXPIRY LANE, DIAGNOSTIC ON SEEN DAYS. Lane expiry, tree ~/meridian-exp, branch expiry/q1q2. Every condition is binding; if one cannot be met, stop and say which.

Conditions
- You run two scripts and report. You do not edit them and you write no other code. Before anything else, sha256sum must print:
  937beb7b483d9acce2736203de024aa01ebed8b9fa410cd81bc0cd8b0cb8abf4  docs/research/expiry/q1q2/a1_diag.py
  b54086ec057ed669bbc656d8383da975e14ffecaaa9af9f00d92a46502282827  docs/research/expiry/q1q2/test_a1_diag.py
  0a5111609333fad289e929f7bcb725c8d2405a2aba70915a1482f6dcbfa70308  docs/research/expiry/q1q2/run_q.py
  620c4756d5d2778c2cb1d6b3fb95c43abd311d64775401ac8385f042d93a3e08  docs/research/expiry/q1q2/expiry_solver.py
  If any differs, stop.
- No database connection of any kind. No SQL. Never open, cat, grep, print or copy ~/.merdian_ro_env or any .env file. Never echo an environment variable.
- Do not cd into, edit or run anything in ~/meridian-engine, ~/meridian-cc or ~/meridian-foi.
- Clock: run TZ=Asia/Kolkata date first. On Monday to Friday, start step 3 only before 07:00 or after 15:40 IST. Otherwise stop and say so.
- Every python run is under ulimit -v 700000 and nice -n 10, exactly as written below.
- Data: do not open, cat, head, tail, grep or summarise any .csv file under ~/expiry_data, and compute nothing from the data yourself. You may read only the logs and the diag_* files this job writes.
- If a script stops (a line beginning STOP, a traceback, or a non-zero exit), do not retry, do not change anything and do not work around it. Report the last 30 lines of the log and the exit code, and wait.
- No pip install, no branch change. The only commit is step 5.

Steps
1. Print: TZ=Asia/Kolkata date; git log --oneline -1; git status --short; sha256sum docs/research/expiry/q1q2/a1_diag.py docs/research/expiry/q1q2/test_a1_diag.py docs/research/expiry/q1q2/run_q.py docs/research/expiry/q1q2/expiry_solver.py; free -m | sed -n 2p
2. The test (synthetic files only, a few minutes):
   ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/test_a1_diag.py /tmp/a1_diag_test ) > ~/expiry_data/a1_diag_test.log 2>&1; echo "exit $?" >> ~/expiry_data/a1_diag_test.log; tail -3 ~/expiry_data/a1_diag_test.log; grep -c "^PASS" ~/expiry_data/a1_diag_test.log; grep "^FAIL" ~/expiry_data/a1_diag_test.log
   PASS is: "30 checks, 0 failed", "exit 0", a count of 30, no FAIL line. Otherwise stop.
3. The diagnostic, in the background; look at the log's last line every few minutes (it prints one line per day read):
   mkdir -p ~/expiry_data/results_diag && ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/a1_diag.py ~/expiry_data/q1q2 ~/expiry_data/results_diag --p3noise ) > ~/expiry_data/a1_diag_run.log 2>&1; echo "exit $?" >> ~/expiry_data/a1_diag_run.log
4. When it has ended, show me verbatim: tail -2 ~/expiry_data/a1_diag_run.log; ls -l ~/expiry_data/results_diag; then the whole of ~/expiry_data/results_diag/diag_summary.md
   PASS is: "DIAG DONE" then "exit 0", and three files diag_a1.json, diag_p3noise.json, diag_summary.md.
5. Only if step 4 passed, copy the outputs and the two logs into the tree and commit them by explicit path, then push:
   mkdir -p docs/research/expiry/q1q2/diag_2026-12-03 && cp ~/expiry_data/results_diag/diag_a1.json ~/expiry_data/results_diag/diag_p3noise.json ~/expiry_data/results_diag/diag_summary.md ~/expiry_data/a1_diag_test.log ~/expiry_data/a1_diag_run.log docs/research/expiry/q1q2/diag_2026-12-03/ && git add docs/research/expiry/q1q2/diag_2026-12-03/diag_a1.json docs/research/expiry/q1q2/diag_2026-12-03/diag_p3noise.json docs/research/expiry/q1q2/diag_2026-12-03/diag_summary.md docs/research/expiry/q1q2/diag_2026-12-03/a1_diag_test.log docs/research/expiry/q1q2/diag_2026-12-03/a1_diag_run.log && git status --porcelain && git commit -m "EXP1: diagnostic on seen days, outputs (descriptive; no verdict changes)" && git push origin expiry/q1q2
   Report the commit id. Add nothing else.
```

## What comes back to the lane's chat

The commit id. The lane reads the outputs from the branch.
