<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/stage1/cc_prompt_futoi_e4_eod_loader.md -->
# CC prompt: FOI E4, official end-of-day futures OI loader (8 Dec 2026)

The table, role and contracts are applied and read back (`claude/futoi/futoi_e4_apply_record_2026-12-08.md`). This builds the loader, its tests and its unit/timer templates. Branch `foi/live-ingest`, worktree `~/meridian-foi`.

**Volume units, established 8 Dec** from the 2 Dec files (traded value ÷ price): **NSE `TtlTradgVol` is in contracts** (NIFTY FEB 1,804 ≈ ₹3,058,074,584.50 / 26,059.2 / 65); **BSE `TtlTradgVol` is in index units** (SENSEX FEB 50 ≈ ₹4,259,095 / 85,000 = 50 units = 2 contracts). Stored raw; the column comment is to be corrected by the engine.

## Paste block

```
E4. Build the end-of-day OI loader for public.futures_oi_eod (table, role futoi_eod_w and two data_contracts rows are already applied by the operator; do not touch the database schema). Branch foi/live-ingest, worktree ~/meridian-foi, from HEAD (5ad2de1).

1 Module services/futoi/eod.py.
  - SOURCES: NSE  https://nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_{YYYYMMDD}_F_0000.csv.zip  (zip, one CSV member; use zipfile, NOT the unzip command, which is absent on the box); symbol NIFTY, exchange NSE.
           BSE  https://www.bseindia.com/download/BhavCopy/Derivative/BhavCopy_BSE_FO_0_0_0_{YYYYMMDD}_F_0000.CSV ; symbol SENSEX only (the file also has SENSEX50, BANKEX, FOCIT index futures: exclude), exchange BSE.
    Both verified from the box 8 Dec (HTTP 200). Fetch with urllib, a browser User-Agent ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"), BSE also with Referer https://www.bseindia.com/, timeout 30 s. The fetch function is injected so tests never touch the network.
  - EXPECTED HEADER (both exchanges, exact column set, order not assumed): TradDt,BizDt,Sgmt,Src,FinInstrmTp,FinInstrmId,ISIN,TckrSymb,SctySrs,XpryDt,FininstrmActlXpryDt,StrkPric,OptnTp,FinInstrmNm,OpnPric,HghPric,LwPric,ClsPric,LastPric,PrvsClsgPric,UndrlygPric,SttlmPric,OpnIntrst,ChngInOpnIntrst,TtlTradgVol,TtlTrfVal,TtlNbOfTxsExctd,SsnId,NewBrdLotQty,Rmks,Rsvd1,Rsvd2,Rsvd3,Rsvd4 . Strip \r and a BOM.
  - ROWS: FinInstrmTp == "IDF" and TckrSymb == the symbol. Map: trade_date=TradDt, expiry_date=XpryDt, actual_expiry=FininstrmActlXpryDt, instrument_id=FinInstrmId, lot_size=NewBrdLotQty, oi_units=OpnIntrst, oi_change_units=ChngInOpnIntrst, close_price=ClsPric, last_price=LastPric, settle_price=SttlmPric, underlying_price=UndrlygPric, ttl_trdg_vol_raw=TtlTradgVol, source_file=<file name>, source_sha256=<sha256 of the downloaded bytes>, exchange, symbol.
  - REFUSALS (named reasons, exit 2, no write): header_mismatch; trade_date_mismatch (any TradDt != the requested date); no_rows_<SYMBOL>; too_many_rows_<SYMBOL> (> 3); oi_not_multiple_of_lot (OpnIntrst % NewBrdLotQty != 0 on any kept row); bad_number (a kept field that is not a number). A response that is not a zip (NSE) or not the CSV header (BSE), or HTTP 404, is NOT a refusal: it is "not_published".
  - WRITE: psql as futoi_eod_w, DSN from ~/.futoi_eod_w_env (FUTOI_EOD_W_DSN), parsed and URL-decoded exactly as the live sink does (hotfix 1); password only in the child env (PGPASSWORD), never argv, never printed; error text never logged raw (classify like dbwrite). One transaction per exchange: INSERT ... ON CONFLICT (trade_date, symbol, expiry_date) DO UPDATE SET every non-key column. No DELETE anywhere.
  - Keep the downloaded file under /home/ssm-user/futoi-eod/<YYYY-MM-DD>/ for audit (it is small).

2 CLI: services.futoi.cli eod ...
  - eod --date YYYY-MM-DD [--dry-run]           one day, both exchanges.
  - eod --today [--final-after HH:MM]           for the timer: if both exchanges already have rows for today with the same sha256, exit 0 at once (no download); not_published before --final-after exits 0 with a ledger row "waiting"; at or after --final-after it exits 2 not_published (the engine's same-evening signal).
  - eod --from D1 --to D2 [--pace S]            range (historical load), one day at a time, default pace 3 s, trading days only; prints one line per day and exchange.
  - eod --check                                 login as futoi_eod_w, report current_user, rolbypassrls, and that INSERT is allowed and DELETE is not (has_table_privilege), with no row written.
  Non-trading days (holiday/weekend) are a no-op exit 0 via the same trading-calendar gate the live writer uses (same env handling as live: Supabase env set before core.* import).
  Every run writes exactly one script_execution_log row, closed on every exit path, as the live writer does.

3 Unit and timer TEMPLATES in deploy/ (do not install; report the text):
  futoi-eod.service: Type=oneshot, User=ssm-user, WorkingDirectory=/home/ssm-user/futoi-1m-code, ExecStart=/usr/bin/python3 -m services.futoi.cli eod --today --final-after 20:00, ProtectHome=read-only, ReadWritePaths=/home/ssm-user/futoi-eod, MemoryMax=256M, CPUQuota=50%, TimeoutStartSec=300.
  futoi-eod.timer: OnCalendar=Mon..Fri 17:15,17:30,17:45,18:00,18:15,18:30,18:45,19:00,19:15,19:30,19:45,20:00 Asia/Kolkata (or the equivalent valid systemd syntax; check it with systemd-analyze calendar and report the next 3 elapses), Persistent=false.

4 sql/: NOT in this build. The applied DDL text is committed separately (operator step at the lane close). Do not create or edit anything under sql/.

5 Tests: tests/test_futoi_eod.py (new file; nothing in tests/test_futoi_1m.py changes). Fixtures built in the test from the header above and these real rows (2 Dec 2026), plus synthetic variants:
  NSE: NIFTY 2026-12-29 OpnIntrst 12039365 lot 65; 2027-01-25 1110720; 2027-02-23 205465 (ClsPric 26059.20, TtlTradgVol 1804).
  BSE: SENSEX 2026-12-31 37640 lot 20; 2027-01-28 3675 lot 25; 2027-02-25 100 lot 25; plus one SENSEX50 and one BANKEX IDF row that must be excluded.
  Guards (red-first against 5ad2de1, where eod.py does not exist = crash = red): exact parsed values for all six rows; SENSEX50/BANKEX/FOCIT excluded; each refusal reason; not_published for a 404, an HTML body and a non-zip NSE body; --today no-op when already loaded with the same sha; --final-after turns not_published into exit 2; the DSN password never appears in argv or any captured log line; the upsert SQL contains ON CONFLICT ... DO UPDATE and no DELETE; the ledger closes exactly once on every exit path; a holiday is exit 0 with no fetch.
  Mutants added to tests/futoi_1m_mutants.py (each CAUGHT): EOD-LOT-CHECK-REMOVED, EOD-SENSEX50-ADMITTED, EOD-DATE-CHECK-REMOVED, EOD-HEADER-CHECK-REMOVED, EOD-NOTPUB-AS-REFUSAL (404 becomes exit 2 before final-after), EOD-FINAL-NEVER (final-after ignored), EOD-PW-IN-ARGV, EOD-DELETE-ADDED, EOD-NOOP-IGNORES-SHA.

Rules as before: no .env, credential, DB or network access in tests; nothing in ~/meridian-engine or ~/meridian-cc; never edit .gitignore or sql/; stage by explicit path; every python run under ( ulimit -v 700000; ... ). The market-hours rule applies: all work finishes before 08:30 IST tomorrow.

Gate: old suite + selftest + live file + the new eod file all PASS; mutants all CAUGHT (full run, report counts); red-first log committed. Commit by explicit path: "FOI E4: end-of-day OI loader (NSE/BSE UDiFF -> futures_oi_eod), cli eod, unit/timer templates". Push. Report the sha, summary lines, the unit and timer text with the systemd-analyze output, and the red-first log path. Do NOT run any eod command against the network or the database; the operator does the first real run.
```

## After CC reports (operator, box)

1. Deploy as for G2f: `git archive <sha>` into a new tree, swap, `.code_sha`.
2. `mkdir -p ~/futoi-eod`, then `python3 -m services.futoi.cli eod --check`. This proves the `futoi_eod_w` login and privileges.
3. First real load: `python3 -m services.futoi.cli eod --date 2026-12-08`. Read back the six rows.
4. Install the unit and timer from the templates, then `systemctl list-timers futoi-eod.timer`.
5. The historical load (`eod --from 2026-09-01 --to 2026-12-05`) runs **only on the operator's go-ahead**.
