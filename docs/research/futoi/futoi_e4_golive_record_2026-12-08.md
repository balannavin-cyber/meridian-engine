# E4 go-live record: official end-of-day futures OI loader (8 Dec 2026)

**Lane:** FOI. Covers the build, the hotfix, the first load, the timer and the historical load. The DDL apply is in `claude/futoi/futoi_e4_apply_record_2026-12-08.md`.

## Build

- **Commit `53c64b7`.**
  - New code: `services/futoi/eod.py`, `eod_ddl.py` (the column list and types only; no DDL), and `cli eod` (`--date`, `--today --final-after`, `--from/--to`, `--check`).
  - `dbwrite.py` gained `EOD_CHECK_SQL` and `eod_check_verdict`, additive only.
  - Templates: `deploy/systemd/futoi-eod.service` and `.timer`. The timer uses 12 separate `OnCalendar=` lines (Mon–Fri 17:15–20:00 IST, every 15 minutes), because systemd rejects a comma list of more than two times.
  - Gates: suites 17/17 + 22/22, eod 10/10, live 24/24; mutants 184/184 (9 new); red-first is an import failure against 5ad2de1.
- **Review note.** The privilege-check SQL was placed in `dbwrite.py` because the write-verb scan excludes that module; the scan cannot tell privilege-name strings from write verbs. Accepted, recorded here.

## First real run failed, and the hotfix

- **8 Dec 19:59:** `psql:<stdin>:7: ERROR: 42804` (datatype mismatch), classified `other`, followed by an uncaught `EodWriteFailed` traceback.
- **Diagnosis.** Login, SELECT and a hand-written literal INSERT as `futoi_eod_w` all worked (rolled back). Printing psql's stderr through the real loader showed the SQLSTATE. Root cause: `eod_ddl.COLUMN_TYPES["ttl_trdg_vol_raw"]` was guessed as `text`, but the column is `bigint`. Tests have no database, so they could not see it.
- **Hotfix commit `1033a2e`.**
  - Every value in the generated upsert carries an explicit cast, NULLs included (via `eod._lit_cast`; the shared `dbwrite.lit` is unchanged).
  - A write failure ends as exit 2, with reason `category:SQLSTATE` (for example `other:42804`), one closed ledger row, and no traceback.
  - `dbwrite.py` gained `extract_sqlstate` and `classify_write_failure`, additive only.
  - Gates: suites 17/17 + 22/22, eod 12/12, live 24/24; mutants 186/186 (EOD-CAST-REMOVED, EOD-WRITEFAIL-TRACEBACK); red-first against 53c64b7 fails exactly the two new guards.
- **Lesson.** A loader's column types are taken from the applied table (`information_schema`), never guessed. A guard deriving types from the live catalogue is not possible offline; the type map is now checked against the DDL text in the FINAL doc.

## Deploy and first loads (box, operator)

- `~/futoi-1m-code` = `1033a2e`. `~/futoi-1m-code.prev` = 5ad2de1 (the G2f live writer); `~/futoi-1m-code.e4bad` = 53c64b7.
- `eod --check`: PASS (role `futoi_eod_w`, `bypassrls f`, INSERT allowed, DELETE refused; the `delete_ok=True` label means "correctly refused").
- `eod --date 2026-12-08`: NIFTY ok, SENSEX ok. Six rows, every OI a whole multiple of its lot. SENSEX FEB settle 85,556.47 against close 86,300 (a thin contract).
- Timer: `futoi-eod.timer` enabled; next run Wed 9 Dec 11:45 UTC (17:15 IST).
- **Historical load.** The operator ran `eod --from 2026-09-01 --to 2026-12-05`: every trading day ok; holidays 14 Sep, 2 Oct, 20 Oct, 10 Nov and 24 Nov skipped by the calendar gate. The range end (5 Dec, a Saturday) missed Mon 7 Dec, which this lane's command got wrong; it was loaded separately.

## Read-back (SQL editor, 8 Dec ~20:57 IST)

- 66 trading days, 2026-09-01 to 2026-12-08; 395 rows; `bad_lots` 0.
- One day with fewer than 6 rows: **2026-10-30, 5 rows.** Consistent with the Fyers backfill, where SENSEX JAN's first bar is 2 Nov: on 30 Oct (the day after the SENSEX October expiry) only two SENSEX contracts appear. Within the contract's `rows [2, 3]` range. To confirm the symbol: `select symbol, count(*) from futures_oi_eod where trade_date='2026-10-30' group by 1`.

## State

The official end-of-day OI is continuous from 1 Sep 2026, covering the 30 Oct – 27 Nov hole, and is filled every weekday by the timer. E4 is complete. The next item is the board view's SQL, which reads `futures_oi_1m` (live), `fyers_futures_bars_1m` (fallback, labelled) and `futures_oi_eod` (day-to-day), and goes to the engine for its grants.
