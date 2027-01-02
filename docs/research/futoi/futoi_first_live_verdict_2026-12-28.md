<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/futoi_first_live_verdict_2026-12-28.md -->
# FOI: first live verdict with the no-response fields, Mon 28 Dec 2026

The operator read this on the production box (`ip-172-31-35-90`) and in the SQL editor on Tue 29 Dec at about 09:05 IST. NIFTY 28 Dec is a reserved day, so this record holds counts, times and states only.

## 1-minute writer (`futoi-1m`)
- **Code it ran from:** `~/futoi-1m-code/.code_sha` = **`6428a97`**, the merge of PR #120. It does not include #170 or #172.
- **Verdict heartbeat:**
  - `state` `verdict`, `reason` `pass`, `exit_code` 0
  - `rows_written` **2352** = `rows_expected_so_far` 2352
  - `no_response_n` **0**, `no_response_ist` **`[]`**
  - no write latch
- **Table:** 2,352 rows over 392 distinct minutes, so every point of the 392-point grid was written for all 6 contracts.
- **Unanswered minutes:** none. **Nothing was refused at or before the open:**
  - On 28 Dec the Dhan data subscription lapsed from 08:30 to 09:10 IST, and chain capture got `401`.
  - The writer started at 03:40:01 UTC (09:10:01 IST), with 0 restarts and exit status 0. A read at about 09:22 IST showed 48 rows and `no_response_n` 0, so every minute from 09:15 was answered.
  - Its first grid call, at 09:15, was answered. Its startup at 09:10 went through; a startup refusal would have ended the process.
- This was the first day the heartbeat named unanswered minutes. The tally is now 6 of 11 days checked with one unanswered minute each (7, 14, 15, 18, 21 and 23 Dec), and 28 Dec with none.

## End-of-day loader (`futures_oi_eod`)
- The first day on the 21:00 window (PR #120, installed 26 Dec). All 16 slots ran, from 17:15:02 to 21:00:03 IST, and every one ended in `SUCCESS`. The loader's last start was 15:30:01 UTC (21:00:01 IST), with exit status 0.
- **BSE:** 3 rows, first loaded at 17:15:10 IST, by the first run.
- **NSE:** 3 rows, first loaded at **19:30:11 IST**, by the 19:30 run. Runs from 17:15 to 19:15 found NIFTY still waiting. From 19:45 onward the runs had nothing left to load.
- **No load used a slot after 20:00 on 28 Dec.** The four new slots fired and succeeded with nothing to load. The first evening one of them loads data is still to come.

## Install owed: PR #170 (and #172)
- Between `6428a97` and `main` (`19d7787` at the time of reading), the only FOI runtime file changed is `services/futoi/runner.py`, the #170 change: no stand-in date in `no_response_points`. #172 changes tests only.
- The units are unchanged, so only the code tree is replaced, not the units.
- One shared file the writer reads also changed: `trading_calendar.json` (+11 −1, the 2027 Muhurat guard, #197). The writer reads it through `core.trading_calendar_gate`.
- **Window:** outside 08:30–15:55 IST, after the engine's word. Tonight the end-of-day timer runs 17:15–21:00 from the same tree, so the install goes **after 21:00**, or before 08:30.
- **Steps (production box):**
  1. `cd ~/meridian-foi && git fetch -q origin main && git log --oneline -1 origin/main` — note the SHA.
  2. `rm -rf ~/futoi-1m-code.new && mkdir ~/futoi-1m-code.new && git archive origin/main | tar -x -C ~/futoi-1m-code.new && git rev-parse --short origin/main > ~/futoi-1m-code.new/.code_sha && grep -c 'if not day:' ~/futoi-1m-code.new/services/futoi/runner.py` → `1`
  3. `systemctl is-active futoi-1m.service futoi-eod.service` → both `inactive`. If either is active, stop and report.
  4. `cd ~ && rm -rf ~/futoi-1m-code.prev && mv ~/futoi-1m-code ~/futoi-1m-code.prev && mv ~/futoi-1m-code.new ~/futoi-1m-code && cat ~/futoi-1m-code/.code_sha ~/futoi-1m-code.prev/.code_sha` → the new SHA, then `6428a97`.
  5. Read-back: `systemctl list-timers futoi-1m.timer futoi-eod.timer --no-pager` (next runs unchanged).
- **Rollback:** `rm -rf ~/futoi-1m-code && mv ~/futoi-1m-code.prev ~/futoi-1m-code`.

## Today, Tue 29 Dec
NIFTY's December contract expires today, so its grid ends at 15:30, with the post-close point at 15:40. The day's expected rows are **2,337**, not 2,352.
