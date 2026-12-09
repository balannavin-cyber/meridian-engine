# CC prompt: live futures OI Stage 0 — read-only Dhan quote probe (MR-FOI3, written Thu 2026-11-19)

**What it answers (design draft v2, Stage 0):** does `POST /v2/marketfeed/quote` return `oi` and `volume` for one NIFTY and one SENSEX index future, and how often does OI change within a minute.

**Why market hours:** the update-frequency part can only be measured while the exchange is publishing. Pasting this prompt before 15:40 IST is the operator's one-off exception to the 08:30–15:40 rule (S91) for this bounded job: 15 minutes, at most 110 requests, no database write, memory-capped. The fields-only part could run after 15:40; the frequency part cannot.

**Shared limit:** Dhan allows 1 quote request a second per account (https://dhanhq.co/docs/v2/), shared with the live engine. The probe sends one request per 5 s and stays out of the first two minutes of every 5-minute cycle. It stops on the first 429.

**Credential use:** the script reads `DHAN_CLIENT_ID` and `DHAN_API_TOKEN` from the engine `.env` inside its own process. CC never opens the file.

Start command (production box `ssm-user@ip-172-31-35-90`, plain SSM shell):

```
cd ~/meridian-cc && claude
```

Prompt to paste:

```
STAGE 0 PROBE. READ-ONLY. The operator has approved this one bounded job inside market hours. Every condition below is binding; if one cannot be met, stop and say which.

Conditions
- Create files only under docs/research/futoi/stage0/ (new folder). No commit, push or branch. No database write. Do not cd into, edit or run anything in ~/meridian-engine.
- Credentials: never open, cat, grep, head, print or copy ~/meridian-engine/.env or any value in it, and never echo an environment variable. The probe script itself reads the two names DHAN_CLIENT_ID and DHAN_API_TOKEN from that file at run time (parse KEY=VALUE lines inside the process), keeps them in memory only, and never prints, logs or writes them or any request header. On an HTTP error it prints the status code and at most the first 200 characters of the body.
- Rate: ONE request per 5 seconds, both instruments in the same request, and only while (IST minute mod 5) is 2, 3 or 4. Wall time 15 minutes, hard cap 110 requests. On HTTP 429, 401 or 403, or a body containing DH-904 or DH-901: stop at once, no retry, write stage0/STOPPED.md with the status and time, and print it.
- Run as: ulimit -v 700000; nice -n 10 python3 <script>. Standard library only (urllib, json, csv, time, datetime).
- The script refuses to send anything if the IST clock is outside 09:20 to 15:25 on a weekday.
- Database reads only through bin/roq.sh as merdian_ro on stdin, 30 s timeout, never raised.
- Anything unclear: take the simplest reading, record it under READINGS, do not ask.

Step 1 - contracts (no Dhan call yet)
a. Read capture_index_futures_snapshot_local.py in this tree (~/meridian-cc). Print, with line numbers: the Dhan endpoint it calls, the exchange-segment strings it sends for the NIFTY and the SENSEX future, and the exact dhan_scripmaster columns and filter its resolver uses.
b. With the same columns and filter, through bin/roq.sh, find the nearest non-expired FUTIDX contract for NIFTY and for SENSEX. Print security id, trading symbol, expiry date, and lot size if a column holds it.
c. If merdian_ro cannot read dhan_scripmaster: try the newest row of index_futures_snapshots per symbol (contract_symbol, expiry_date, raw) for the security id. If that does not give it either, stop and print the exact error. Do not look for any other route.

Step 2 - write docs/research/futoi/stage0/futoi_dhan_quote_probe.py
- POST https://api.dhan.co/v2/marketfeed/quote, headers access-token and client-id, body {"NSE_FNO":[<NIFTY id as integer>],"BSE_FNO":[<SENSEX id as integer>]} unless Step 1a shows different segment strings, in which case use those and say so.
- Save the FIRST full response body to stage0/sample_response.json, after checking that no key name in it contains "token" or "client".
- For every response append one row per instrument to stage0/probe_samples.csv: receive time (UTC, ISO, milliseconds), IST HH:MM:SS, symbol, security id, last_price, oi, volume, last_trade_time, oi_day_high, oi_day_low, average_price. A key that is absent is written as an empty cell, never as 0.
- Print one progress line per minute (requests so far, last HTTP status), nothing else.

Step 3 - run it once, as specified under Conditions. Do not run it a second time, whatever the result.

Step 4 - write stage0/futoi_stage0_probe_2026-11-19.md (under 70 lines) and print it in full. Tables only, no interpretation, units on every figure, denominators on every count:
a. Requests sent; responses by HTTP status (counts); first and last request time IST.
b. The exact key names present per instrument in the response (from sample_response.json). For oi and for volume: present or absent, and non-zero on how many of n samples, per instrument.
c. Per instrument, for oi: n samples; number of consecutive-sample pairs where oi changed, of n-1; seconds between successive oi changes (min, median, max, n gaps); distinct oi values per IST minute (min, median, max, over n minutes). The same block for volume and for last_price.
d. Per instrument: oi mod (lot size from Step 1b) = 0 on how many of n samples. If no lot size was found say so, and print the counts for oi mod 65 and mod 75 (NIFTY) and oi mod 20 and mod 10 (SENSEX) as plain facts.
e. last_trade_time: present or absent; its raw format (one example); median seconds between it and the receive time if it parses.
f. First 5 and last 5 CSV rows per instrument.
g. READINGS, NOT VERIFIED, and the path of every file written with its size.
If fewer than 60 responses with status 200 came back, say so in the first line of the report and still print everything above.
```

## After the run

- Stage 1 (`futoi_stage1_writer_and_table_DRAFT_2026-11-19.md`) takes three things from this report: the field names, whether OI is in contracts or index units (item d), and how stale a once-a-minute read can be (item c).
- If the run stops on a 429, nothing is retried the same day; the engine's own quote timing is read from the runner first (Stage 1 plan, item 1).
