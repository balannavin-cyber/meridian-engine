# CC prompt — T0: tape raw-only runner + classification library (Sun 2026-11-01)

Phase **T0** of `claude/tape_design_v0.1.md`. Goal: by Monday 2026-11-02 08:50 IST a runner that records every Kite
packet for NIFTY and SENSEX (index, front future, near-the-money options) to local 5-minute segment files and ships them
to S3, and a tested classification **library** that is NOT wired into the runner. Model routing as standing: plan on Opus,
build on Sonnet, `/clear` between, `/cost` at the end. One CC process, plain shell (no tmux).

**Scope line (binding).** Box: `ubuntu@ip-172-31-30-166` (retail box). Working clone: `~/meridian-tape-dev`.
`origin` = `meridian-engine` over a **read-only** key: pull only, **never push to `origin`**. `staging` =
`balannavin-cyber/meridian-tape-staging`: push **only `tape/*` branches** there. The production box, MERIDIAN's database
and Dhan are never touched; **T0 writes no database rows** (no migrations, no Supabase). No `.env*` reads; credentials live
in `/etc/tape/*.env` readable only by user `tape` — you cannot and must not read them. Never print a token or key.
No `git push --force`. `main` is changed only by the operator.

## Amendments to design v0.1 (this prompt is the authority where it differs)

- **A-1 Segments.** Raw files are **one gzipped ndjson per symbol per 5-minute segment**, not per instrument-hour:
  `<SYMBOL>/<IST date>/seg_<HHMM>.ndjson.gz` (HHMM = segment start; index, future and options of that symbol together;
  every record carries its instrument token). Immutable once uploaded.
- **A-2 No database in T0.** Heartbeat = `/var/lib/tape/heartbeat.json` rewritten each minute (and one log line per minute
  to journald). The daily report is a JSON file uploaded to S3 at the end of the session. Database tables are phase T1.
- **A-3 S3 is write-only** for the runner's key: `HeadObject`/`GetObject` are denied. Upload verification = the `ETag`
  in the `PutObject` response equals the local file's md5 hex (single-part, SSE-S3). Mismatch → keep the file, retry
  with backoff, count it.

## 0. Housekeeping (print each PASS line)

1. `cd ~/meridian-tape-dev && git status --porcelain` — PASS: empty. `git fetch -q origin && git checkout -q main && git merge --ff-only origin/main`; print `git rev-parse --short HEAD` (expected `232a3bc` or later).
2. `git fetch -q staging`. The pre-registration is at `staging/main:docs/tape/tape_preregistration_v0.1.md` (the operator commits it before this session starts). `git show staging/main:docs/tape/tape_preregistration_v0.1.md | sha256sum` — PASS: equals the hash the operator pastes into this session. If the file or hash is absent, report and stop.
3. Inspect the engine repo's existing layout **before designing**: `ls`, `ls tests merdian_compute services 2>/dev/null`, how tests run today (`tests/run_offline.sh`?), Python version on the box. State what you found in the plan; do not assume a layout. Use `ulimit -v 2000000` for every test run.
4. `git worktree add ~/wt-tape-0 -b tape/t0-raw main`. All edits in the worktree. `git stash`, never `git checkout -- .`.

## 1. Plan (Opus) — write `docs/tape/T0_plan.md` before any code

Cover: module layout (`merdian_compute/tape/` pure library; `services/tape_runner/` the only process with a websocket),
packet schema, session timeline, subscription growth, segment/uploader design, failure behaviour, tests, mutants, install
procedure. Pin these decisions:

**Feed.** `kiteconnect.KiteTicker`, `MODE_FULL`, one connection. Packet fields kept verbatim: instrument_token,
last_price, last_traded_quantity, average_traded_price, volume_traded, total_buy_quantity, total_sell_quantity, ohlc,
oi, oi_day_high, oi_day_low, last_trade_time, exchange_timestamp, depth (5 buy + 5 sell: price, quantity, orders).
Add `recv_ns` (box clock, UTC, `time.time_ns()`). Timestamps serialised ISO-8601 **with +05:30**. Kite gives no per-trade
feed: quantity is the delta of `volume_traded` between consecutive packets of an instrument — the library handles
that; the recorder stores packets as received.

**Control records** in the same ndjson stream: `{"ctl":"connect|disconnect|reconnect|subscribe|error|rotate","recv_ns":…,…}`
so replay knows exactly where gaps are.

**Session timeline (IST).** A systemd timer starts the unit at 08:50 on weekdays. 08:50 `kite.profile()` — failure ⇒ log
`TOKEN_FAIL`, exit **78** (no restart). 08:55 resolve instruments from `kite.instruments("NFO")` / `("BFO")`: NIFTY and
SENSEX, front weekly expiry, plus the front monthly future and the index tokens (`NSE:NIFTY 50`, `BSE:SENSEX`). Subscribe
index and future at once; options at 09:00 around ATM from `kite.ltp`. Window at open: ATM ± 20 strikes (NIFTY),
ATM ± 15 (SENSEX), CE and PE. **Grow-only:** when ATM moves more than 12 strikes from the window centre, add
centre'-window around the new ATM; never unsubscribe. 09:16 closed-day check: if the index `last_trade_time` is not today,
write a `CLOSED` marker, upload it, exit 0. Stop at 15:40, flush, upload the last segment, write and upload the daily
report and `MANIFEST.sha256`, exit 0. Every subscribe change uploads `subscriptions_<HHMMSS>.json` (instrument list with
the minute each was added).

**Segments and upload.** Segment closes on the 5-minute boundary by the **exchange-aligned IST clock** (injected clock in
tests). Upload thread: close → gzip → md5 → `PutObject` to `s3://meridian-tape-raw/<key>` → compare ETag → only then
delete the local file. Failures retry with exponential backoff; the spool is `/var/lib/tape/spool`. **Hard cap 2 GB:** if
exceeded, exit **75** (runner stops, nothing else on the box is touched). Record every upload (key, bytes, md5, attempts)
in a local manifest; at session end upload `MANIFEST.sha256`.

**Daily report** (`daily_report_<date>.json`): per symbol — packets, packets per minute for index/future/ATM±3, feed gaps
(> 10 s without any packet for the symbol during 09:15–15:30; > 60 s listed separately), reconnects, uploads (ok / retried
/ failed), spool high-water, subscribed-instrument count over time, last packet time.

**Fencing (unit file).** `User=tape`, `EnvironmentFile=/etc/tape/kite_api.env /etc/tape/kite_token.env /etc/tape/aws.env`,
`MemoryMax=400M`, `CPUWeight=20`, `Nice=10`, `LimitAS=2000000000`, `WorkingDirectory=/var/lib/tape`,
`Restart=on-failure`, `RestartSec=10`, `RestartPreventExitStatus=78 75`, `ReadWritePaths=/var/lib/tape`,
`ProtectSystem=strict`, `NoNewPrivileges=true`, timer-driven. `install.sh` (operator runs it with sudo) installs the
unit and timer, creates `/var/lib/tape/spool`, and starts nothing during market hours.

**Classification library** (`merdian_compute/tape/classify.py`; NOT imported by the runner in T0): pure
`(prev_packet, packet) → (qty, side)` per design §2.3: qty = Δ`volume_traded`; side by quote at the previous packet —
price ≥ ask ⇒ BUY, ≤ bid ⇒ SELL; inside the spread above mid ⇒ BUY, below ⇒ SELL; at mid ⇒ tick test against the previous
trade price; otherwise UNCLASSIFIED (counted, never dropped); a negative or zero delta ⇒ no trade; the first packet of
an instrument is a baseline, not a trade. Also a minute accumulator producing buy/sell/uncl quantities, trades, vwap.

## 2. Build (Sonnet), tester-first: must-fail tests and mutants before the code

Tests run offline, no network, no credentials (a **fake ticker** replays synthetic packets; a **fake S3 client** returns
ETags). Each guard needs a named mutant that must be CAUGHT; each browser-free row run 5× with the mutant: control = pass,
mutant = fail 5/5.

| Guard | PASS | Mutant |
|---|---|---|
| `classify-synthetic` | seeded synthetic streams with planted sides: ≥ 80 % of volume classified correctly; buy+sell+uncl = Σ volume deltas exactly; first packet never a trade | M-T0-MID-RULE-FLIPPED, M-T0-UNCL-DROPPED |
| `classify-purity` | no `time`/`datetime.now`/`random`/network import in `merdian_compute/tape/` (AST scan) | M-T0-WALLCLOCK |
| `segments-rotate` | with an injected clock, a packet at 09:19:59.9 lands in `seg_0915`, 09:20:00.0 in `seg_0920`; no packet lost or duplicated across 10,000 synthetic packets | M-T0-NO-ROTATE |
| `upload-verify` | file deleted only after ETag == md5; a corrupted ETag keeps the file and retries | M-T0-DELETE-BEFORE-UPLOAD, M-T0-ETAG-IGNORED |
| `subs-grow-only` | after the window shifts, the earlier strikes are still subscribed; `subscriptions_*.json` lists add-minutes | M-T0-SHRINK-SUBS |
| `ctl-records` | a forced disconnect and reconnect produce `disconnect` and `reconnect` control records and recording continues | M-T0-DROP-CTL |
| `spool-cap` | with a 50 MB cap and a failing uploader the runner exits 75 and deletes nothing | M-T0-CAP-DISABLED |
| `token-fail` | a failing `profile()` exits 78 and the unit file's `RestartPreventExitStatus` contains 78 (text check) | M-T0-RESTART-ON-78 |
| `closed-day` | a fake feed with a stale `last_trade_time` writes the CLOSED marker and exits 0 without subscribing options | M-T0-NO-CLOSED-CHECK |
| `fence` | the unit file contains every directive listed above | M-T0-NO-MEMORYMAX |
| `no-db-no-dhan` | grep shows no `supabase`, `psycopg`, `dhan`, `requests` import in `services/tape_runner/` and no DB URL | M-T0-IMPORTS-DHAN |

Wire the new tests into the engine's existing offline runner if there is one; otherwise add `tests/run_tape_offline.sh`.
Report the engine suite's step count before → after and name the steps added.

**Live smoke test** (the operator does this after install; give him the commands in `docs/tape/T0_install.md`):
as user `tape`, `python -m services.tape_runner --smoke`: profile check, instrument resolution, subscription list size,
and one 60-second connection with a printed packet count (zero packets on a weekend is expected and is a PASS if connect +
subscribe succeed).

## 3. Evidence to report, then stop (the operator merges)

- Housekeeping PASS lines (§0), including the pre-registration hash line.
- `docs/tape/T0_plan.md`, `docs/tape/T0_install.md`, `services/tape_runner/install.sh`, the unit and timer files.
- Branch `tape/t0-raw` pushed to `staging` only: PR-style summary (head SHA, files, test counts).
- The guard table with each row's result and the 5/5 lines.
- The offline suite's final line; guard counts before → after.
- The exact operator commands to: fetch the branch into Local and merge to `meridian-engine` `main`; pull `main` on the retail box (`git merge --ff-only origin/main` in `~/meridian-tape-dev`); run `install.sh` with sudo; run the smoke test; read the heartbeat file as `tape`.
- Slips, in their own section.

## Rules (binding)

One CC process; worktree only; no `.env*` reads; never push to `origin`; push only `tape/*` to `staging`; no force push;
no database, no Dhan, no production box; no code that places an order, ever; `/cost` pasted at the close.
