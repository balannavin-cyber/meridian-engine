<!-- pk: lane=expiry; git=meridian-engine:docs/research/expiry/cc_prompt_expiry_q1q2_extract.md -->
# CC prompt: Q1/Q2 extraction (MR-EXP1, written Tue 2026-12-01 18:40 IST, after the freeze of 17:42)

Read-only. Pulls the frozen samples to CSV files on the box through `bin/roq.sh`. Computes nothing. **Run 1 Dec 23:14 IST: stopped after 140 of 260 at NIFTY 2026-09-14 (holiday; statement timeout), twice. Script amended 2 Dec (amendment 1, sha256 `7c666b04…`); resume by the chat message of 2 Dec 05:10.**

- Script: `q1q2/extract.py`, sha256 `d32893069e611db140a22926d10943fa4e6e4733ebc5e3d77adf31b287eb7090` (190 lines; tested on a local fixture through the real `roq.sh`: plan-check stop, missing-column stop, git-tree stop, market-hours rule, resume, NULL cells, manifest hashes).
- Tree: a new worktree `~/meridian-exp`, branch `expiry/q1q2` from `origin/main`, cut the way `~/meridian-foi` was (FOI ruling B, 2026-11-28). Running step 2 is the operator's ruling that the lane has this tree.
- Data: `~/expiry_data/q1q2/`, outside every git tree. About 260 statements: 116 day-index pulls of `historical_option_chain_snapshots` (2026-03-16 → 06-03), 134 of `option_chain_snapshots` (2026-08-26 → 11-30, the four seen day-index pairs left out), 5 of `hist_option_bars_1m` and 5 of `hist_spot_bars_1m`.

## Box commands (production `ssm-user@ip-172-31-35-90`, plain SSM bash; outside 08:30–15:40 IST)

1. Preflight. PASS: at least 3G available; no `claude` process with cwd `~/meridian-exp`; `600`.

```
TZ=Asia/Kolkata date; df -h ~ | tail -1; free -m | sed -n 2p; for p in $(pgrep -x claude); do echo "pid=$p cwd=$(readlink /proc/$p/cwd)"; done; ls -d ~/meridian-exp 2>/dev/null; stat -c '%a' ~/.merdian_ro_env
```

2. The lane's tree. PASS: one line with a commit id, and nothing after it.

```
cd ~/meridian-cc && git fetch origin && git worktree add -b expiry/q1q2 ~/meridian-exp origin/main && cd ~/meridian-exp && git log --oneline -1 && git status --short | head -5
```

3. The script, by heredoc: `mkdir -p ~/meridian-exp/docs/research/expiry/q1q2 && cat > ~/meridian-exp/docs/research/expiry/q1q2/extract.py <<'EXPIRY_EOF'`, then the file's 190 lines, then `EXPIRY_EOF`, then `sha256sum ~/meridian-exp/docs/research/expiry/q1q2/extract.py`. PASS: the sha256 above. (The chat message of 18:40 carries the block in full.)

4. Start the session.

```
tmux new -s exp
```

```
cd ~/meridian-exp && claude
```

## Prompt to paste

```
EXPIRY LANE, Q1/Q2 EXTRACTION. READ-ONLY. Lane expiry, tree ~/meridian-exp, branch expiry/q1q2. Every condition is binding; if one cannot be met, stop and say which.

Conditions
- You run one script and report. You do not edit it, and you write no other code. Before anything else, sha256sum docs/research/expiry/q1q2/extract.py must print d32893069e611db140a22926d10943fa4e6e4733ebc5e3d77adf31b287eb7090. If it does not, stop.
- No database write. The only database reads are the ones the script makes through ./bin/roq.sh as merdian_ro. You send no SQL of your own. The 30 s statement timeout is never raised.
- Never open, cat, grep, print or copy ~/.merdian_ro_env or any .env file. Never echo an environment variable.
- Do not cd into, edit or run anything in ~/meridian-engine, ~/meridian-cc or ~/meridian-foi.
- Clock: nothing runs Monday to Friday between 08:30 and 15:40 IST. Check with: TZ=Asia/Kolkata date. The script also refuses.
- Every python run is under ulimit -v 700000 and nice -n 10, exactly as written below.
- Data: the output goes to ~/expiry_data/q1q2, outside every git tree. Do not open, cat, head, tail, grep or summarise any .csv file there, and compute nothing from the data. You may read only step0.txt, plan_*.txt, manifest.tsv and the two logs.
- If the script stops (a line beginning STOP, or a non-zero exit), do not retry, do not change anything and do not work around it. Report the exact line and the exit code, and wait.
- No pip install, no new file in the tree, no branch change. The only commit is step 5.

Steps
1. Print the output of: TZ=Asia/Kolkata date; git log --oneline -1; git status --short; sha256sum docs/research/expiry/q1q2/extract.py; df -h ~ | tail -1; free -m | sed -n 2p
2. Step 0 (columns, indexes, plan checks; no data rows):
   mkdir -p ~/expiry_data && ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/extract.py ~/expiry_data/q1q2 --step0 ) 2>&1 | tee ~/expiry_data/q1q2_step0.log
   Show me the whole output. If its last line is not "STEP 0 PASS", stop here.
3. The extraction, about 260 statements, expected 15 to 40 minutes. Run it in the background and look at the log's last lines every few minutes:
   ( ulimit -v 700000; nice -n 10 python3 docs/research/expiry/q1q2/extract.py ~/expiry_data/q1q2 ) > ~/expiry_data/q1q2_run.log 2>&1; echo "exit $?" >> ~/expiry_data/q1q2_run.log
4. When it has ended, show me verbatim:
   tail -3 ~/expiry_data/q1q2_run.log
   grep -c "" ~/expiry_data/q1q2/manifest.tsv; grep "NOTE\|STOP" ~/expiry_data/q1q2_run.log
   awk -F'\t' 'NR>1{n[$1]++; if($5>0)p[$1]++; r[$1]+=$5; if($9+0>m[$1])m[$1]=$9+0} END{for(s in n) printf "%s lines %d with_rows %d rows %d max_seconds %.1f\n", s, n[s], p[s], r[s], m[s]}' ~/expiry_data/q1q2/manifest.tsv
   du -sh ~/expiry_data/q1q2
   PASS is: "exit 0", a line "EXTRACT DONE: 260 manifest lines, manifest sha256 ...", 261 lines in the manifest, no STOP line.
5. Only if step 4 passed, commit the script alone, by explicit path, and push the branch:
   git add docs/research/expiry/q1q2/extract.py && git commit -m "EXP1: Q1/Q2 extraction script (read-only, through roq.sh)" && git push -u origin expiry/q1q2
   Report the commit id. Add nothing else.
```

## What comes back to the lane's chat

The step 0 output (whole), the step 4 output, and the first eight columns of the manifest: `cut -f1-8 ~/expiry_data/q1q2/manifest.tsv` (counts and first and last stamps per day; no prices).
