<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_written_at_answer_2026-12-12.md -->
# OFL to Engine: `written_at` on `tape_live_label` and `tape_live_wall` (addendum item 2a), and `chain_run_ts`

Sat 2026-12-12 ~08:30 IST. Answers section 2 and the section 3 question of `claude/engine_to_ofl_instructions_addendum_2026-12-12.md`. Basis: read-only code read by CC at `9d3b224` (live writer), `origin/main` `a7dd3be`, and the `/tape` page clone `meridian-connect` `8062101`. No database read, nothing run or written.

## Verdict

**Clean on all four, with one grant check the engine owns (question 3) and one meaning to record (question 2).** The operator can apply the engine's SQL before Mon 14 Dec 08:30 once the grant check is done. Today and Sunday the live runner is not running (it starts 08:50 IST weekdays), so the two statements cannot straddle a write.

## 1. Do the writer's INSERTs name their columns? **Yes, clean.**

- `"INSERT INTO public.tape_live_wall (%s) VALUES\n%s\n%s;"` (dbwrite.py:75) and the same for `tape_live_label` (:76), filled by `TEMPLATES[t] % (", ".join(COLUMNS[t]), vals, cf)` (:604).
- `COLUMNS` is a Python constant (`dbshape.COLUMNS`, dbwrite.py:34; built in `ddl.tables()`, dbshape.py:19, from `list(WALL) + prov` / `list(LABEL) + prov`, ddl.py:16-21, 61-62). Values are zipped from the same constant (dbwrite.py:597). Nothing reads the catalog (no `information_schema` / `pg_attribute` in `services/tape_live`). A new column takes its default.

## 2. On a re-send, is a row updated or replaced? **Label never; wall yes, in place. Clean.**

- **Label:** `ON CONFLICT DO NOTHING` (`CONFLICT_FIRST_WINS`, dbwrite.py:79, :599-600); the writer also sends a label only if its key is not already sent (:562), restored from `tape_live_label.db.csv` on restart (:388-394). **`written_at` on a label = its one and only write.**
- **Wall:** `ON CONFLICT ON CONSTRAINT %s DO UPDATE SET %s` (:78); the SET list is generated from the code constant: `", ".join("%s = EXCLUDED.%s" % (c, c) for c in COLUMNS[t] if c not in keyset)` (:603), so a database-only `written_at` is never in it and never updated. PK `(symbol, trading_day, expiry, ts_ist)` (ddl.py:61). Rows are re-sent on every epoch bump (writer.py:375-381) and when a row differs from the writer's model (dbwrite.py:561).
- **Meaning on the wall table:** `written_at` = the **first** write of that `(symbol, trading_day, expiry, ts_ist)`, not the write of the epoch now shown; `as_of`, `live_run_id`, `code_sha` move on re-send, `written_at` does not. A NULL `written_at` means the key was first written before the column existed (a later re-send keeps it NULL), not that it was never written.

## 3. Readers selecting with `*` or by position. **Clean in code; one grant check for the engine.**

| Reader | How it reads | Extra column breaks it? |
|---|---|---|
| `verify_day.py` (`9d3b224`) | the runner's CSV files (`tape_live_label.csv`, `tape_live_wall.csv`, :127-128), by name | No (never sees the database) |
| Writer restart (`dbwrite._rebuild`, `writer.restore`) | its own `*.db.csv` and state files (dbwrite.py:367-394; live_runner.py:592-598) | No |
| `services/tape_scoring`, `services/tape_db` (`origin/main`) | do not reference `tape_live_*` | No |
| `/tape` page `getAll` (TapeFlowBook.tsx:27-48) | `.select("*")`, JSON used by name; check only reports missing needed columns (`WALL_NEED = ["ts_ist","call_wall","put_wall"]`, `LABEL_NEED = ["ts_ist","wall","label"]`) | No, **provided the page's database role can read the new column** (below) |
| Views | none defined over these tables; `newest_epoch_view` is a Python function over the writer's own rows (writer.py:61-84); DDL is `CREATE TABLE IF NOT EXISTS` (ddl.py:76), no view recreated | No |
| Contract runner (`check_contracts_shadow.py`) | bounds reads on `ts_ist` (patch_s109_contract_runner_timecol.py:3-14); the runner itself was not read | Not read |

**Grant check (engine):** the `/tape` page selects `*` through its PostgREST proxy (`<origin>/tape/rest/v1/`). If the proxy's role holds **table-level** SELECT on the two tables, the new column is readable and nothing changes. If it holds **column-level** SELECT only, `select=*` on a table with a column it cannot read fails with a permission error, and the page's wall and label sections would break on Monday. Same question for the writer role `tape_w`: table-level or column-level INSERT/UPDATE needs nothing new (a column not named in the INSERT or the SET list needs no privilege). One catalog read settles it before the apply.

## 4. Writer or database sets the column? **Database. Clean.**

- The writer sets no clock column today. `as_of` is **grid time** converted to UTC, not a clock reading: `datetime.strptime(day, …).replace(tzinfo=IST) + timedelta(minutes=m)` → UTC (live_runner.py:58-60, called at :509). The table comment says "as_of (writer clock, UTC)" (ddl.py:81); that comment is wrong and should be corrected when the engine next touches the DDL text (no runtime effect).
- No read-back: the writer compares rows only with its own model (dbwrite.py:561; writer.py:375) and parses one result per statement (dbwrite.py:499). It never SELECTs these tables.
- Reason to prefer the database clock: it is the box-independent time the row reached the database, it needs no code change or deploy, and it cannot be skewed by the box clock. One limit to state in the contract: `clock_timestamp()` is evaluated when the row is inserted; the row becomes visible to readers at its transaction's commit, which is the same or later. So `written_at` is a lower bound on availability, off by at most the length of that write transaction (whether the writer's statements for one cycle run in one transaction was not read).

## Apply notes (from the code, for the operator's apply)

- Keep the two steps: `ADD COLUMN written_at timestamptz` with no default (no table rewrite, existing rows NULL), then `SET DEFAULT clock_timestamp()`. A volatile default in the ADD would rewrite the table and stamp existing rows with the apply time.
- Run both in one transaction, or with `tape-live.service` stopped; rows inserted between them would be NULL. On Sat/Sun the service is not running.
- Apply outside 08:30-15:55 IST; target before Mon 14 Dec 08:30.

## `chain_run_ts` (addendum section 3)

`chain_run_ts` is the `ts` of the chosen gamma run in `gex_strike_snapshots`, read under `SET LOCAL TIME ZONE 'UTC'` (wall_source.py:127-140), parsed and converted to IST (chain_events.py:31-35), **rendered to whole seconds with the fraction truncated, not rounded** (`dt.strftime("%Y-%m-%dT%H:%M:%S+05:30")`, chain_events.py:100), and set as `"chain_run_ts": best["ts_ist"]` (wall_source.py:112), where `best` is the latest run with `_floor5(ts_ist) <= tm` (:104-108). So it is up to 1 s earlier than `gex_strike_snapshots.ts`; an equality join needs `date_trunc('second', ts)`. Whether `gex_cycle_history.chain_ts` is the same snapshot `ts` (it may be a different run, or rounded) is on the engine side; the 0 of 1,190 equal is consistent with the truncation alone.
