<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/cc_prompt_futoi_stage0a_fields.md -->
# CC prompt: live futures OI Stage 0a — fields-only Dhan quote probe (MR-FOI3, Sat 2026-11-28)

Rulings 2026-11-28 ~16:27 IST: (A) this lane writes code and DDL on its own branch; DDL, grant, cron and `data_contracts` row go to the engine (STREAMS §3) for the operator to apply. (B) The lane's tree is a new worktree `~/meridian-foi`, branch `foi/live-ingest` from `origin/main`. (C) Stage 1 deploys on the current production box.

Stage 0 is split. **0a (this prompt):** fields, OI unit and contract resolution, run on a non-market day (3 requests). **0b:** OI update frequency, market hours Mon 2026-11-30, from `cc_prompt_futoi_stage0_probe.md` revised after 0a.

Changes from the 11-19 Stage 0 prompt: the tree is `~/meridian-foi`, not `~/meridian-cc` (pin lane's tree, STREAMS X9); the Dhan credentials are loaded the same way `capture_index_futures_snapshot_local.py` loads them, not by assumed variable names (one-login mint since 2026-11-21); all six contracts go in one request; the engine's Dhan quote/LTP call sites are read (Stage 1 plan item 1).

## Box commands (production `ssm-user@ip-172-31-35-90`, plain SSM bash)

```
cd ~/meridian-cc && git fetch origin && git worktree add -b foi/live-ingest ~/meridian-foi origin/main && cd ~/meridian-foi && git log --oneline -1 && git status --short | head -5
```

```
cd ~/meridian-foi && claude
```

## Prompt to paste

```
STAGE 0a PROBE, FIELDS ONLY. READ-ONLY. Lane futoi, tree ~/meridian-foi, branch foi/live-ingest. Every condition is binding; if one cannot be met, stop and say which.

Conditions
- Create files only under docs/research/futoi/stage0/ in this tree. No commit, push or branch change. No database write. Do not cd into, edit or run anything in ~/meridian-engine or ~/meridian-cc.
- Credentials: never open, cat, grep, head, print or copy any .env file, and never echo an environment variable. To learn HOW the Dhan client id and access token are loaded, read capture_index_futures_snapshot_local.py (and any module it imports for that) in this tree and print only the file:line of the loading code and the NAMES it uses, never a value. The probe script loads them the same way at run time, in its own process, keeps them in memory, and never prints, logs or writes them or any request header. On an HTTP error print the status and at most the first 200 characters of the body.
- Clock: the script refuses to send anything Mon-Fri between 08:30 and 15:40 IST. Today is Saturday.
- Rate: exactly 3 requests, 10 seconds apart, all contracts in each request. On HTTP 429, 401 or 403, or a body containing DH-904 or DH-901: stop at once, no retry, write stage0/STOPPED.md with status and time, print it.
- Run as: ulimit -v 700000; nice -n 10 python3 <script>. Standard library only.
- Database reads only through ./bin/roq.sh as merdian_ro on stdin, 30 s timeout, never raised. If ./bin/roq.sh fails in this tree for a missing config or credential file, run ~/meridian-cc/bin/roq.sh by absolute path without cd, read-only, and record that under READINGS.
- Anything unclear: take the simplest reading, record it under READINGS, do not ask.

Step 1 - contracts (no Dhan call)
a. From capture_index_futures_snapshot_local.py print, with line numbers: the Dhan endpoint, the exchange-segment strings for the NIFTY and SENSEX futures, and the exact dhan_scripmaster columns and filter its resolver uses.
b. With the same columns and filter, through roq.sh, list the first THREE non-expired FUTIDX contracts for NIFTY and for SENSEX (expiry on or after today): security id, trading symbol, expiry date, lot size if a column holds it.
c. If merdian_ro cannot read dhan_scripmaster: stop Step 1 and print the exact error. Do not look for another route.

Step 2 - read the engine's Dhan quote and LTP call sites (code reading only)
List every place in this tree that calls a Dhan marketfeed endpoint (quote, ltp, ohlc) or opens the Dhan websocket: file:line, endpoint, which cron line or runner step invokes it (read crontab -l for the ssm-user and the runner code; do not edit), the IST second or cycle offset at which it fires if fixed, and calls per run. Mark any timing you could not establish as NOT ESTABLISHED.

Step 3 - write docs/research/futoi/stage0/futoi_dhan_quote_probe_fields.py
- POST https://api.dhan.co/v2/marketfeed/quote with the headers capture_index_futures_snapshot_local.py uses; body carries all contracts from Step 1b by segment, ids as integers.
- Save the FIRST full response body to stage0/sample_response_fields.json, after checking that no key name contains "token" or "client".
- One CSV row per instrument per response to stage0/probe_fields_samples.csv: receive time (UTC ISO ms), symbol, rank (1-3), expiry, security id, last_price, oi, volume, last_trade_time, oi_day_high, oi_day_low, average_price. An absent key is an empty cell, never 0.

Step 4 - run it once. Do not run it a second time, whatever the result.

Step 5 - write stage0/futoi_stage0a_fields_2026-11-28.md (under 80 lines) and print it in full. Tables only, no interpretation, units on every figure, denominators on every count:
a. Requests sent; responses by HTTP status.
b. Exact key names present per instrument. For oi, volume, last_trade_time: present or absent, non-zero on how many of n samples, per instrument.
c. Per instrument: oi mod lot size (Step 1b) = 0 on how many of n. If no lot size was found, print oi mod 65 and mod 75 (NIFTY), mod 20 and mod 10 (SENSEX) as plain facts.
d. last_trade_time raw format (one example) and its value per instrument.
e. Whether oi, volume and last_price were identical across the 3 samples, per instrument (plain fact).
f. Step 1a, 1b and Step 2 tables, and the credential-loading file:line and variable NAMES.
g. READINGS, NOT VERIFIED, and every file written with its size.
```

## After the run

0a gives Stage 1 the field names, the OI unit, the six-contract resolver and the engine's quote timing. 0b (market hours) gives how stale a once-a-minute read is.
