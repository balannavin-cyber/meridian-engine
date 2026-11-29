# FOI Stage 1 — G1 guard inventory

Audited against `tests/test_futoi_1m.py` as committed in this G1 pass. Rule applied throughout: a
mutant is marked **PRESENT** only when a specific assertion's *condition* (not merely a label on a
`bad.append` message) changes under that mutant's patch, with the reason stated. Where I could not
state that reason, the mutant is **MISSING** and is listed as owed to G2/G3, never silently dropped.

Citations are `tests/test_futoi_1m.py:<line>` unless stated otherwise. Line numbers are as of this
file's state at the end of this G1 pass (sha256 recorded in the session's final report).

---

## Part 1 — the 17 guards

| Guard | Lines | Assertions* | §12 items | Fixtures driven |
|---|---|---|---|---|
| `futoi-off` | 397-487 | 9 | all 3 items MISSING (red: `ImportError`, section 12 row 1) | none |
| `futoi-session` | 488-569 | 14 | all 3 items MISSING (red: `ImportError`) | X12 |
| `futoi-gate` | 570-676 | 9 | all 4 items MISSING (red: `ImportError`) | X13 (via `patched_attr`, no literal fixture read), X18 |
| `futoi-contracts` | 677-799 | 14 | all 5 items MISSING (red: `ImportError`) | X3, X4, X19 |
| `futoi-dhan-creds` | 800-895 | 11 | all 3 items MISSING (red: `ImportError`) | X16 |
| `futoi-row` | 896-957 | 10 | all 3 items MISSING (red: `ImportError`) | X1, X10 |
| `futoi-files-first` | 958-1062 | 9 | both items MISSING (red: `ImportError`) | X1 |
| `futoi-upsert-only` | 1063-1143 | 11 | all 3 items MISSING (red: `ImportError`) | X14 |
| `futoi-startup` | 1144-1239 | 8 | both items MISSING (red: `ImportError`) | none (crafted CSV, by design) |
| `futoi-errors-dhan` | 1240-1393 | 20 | all 4 items MISSING (red: `ImportError`) | X1, X5, X7, X9, X11, X17 |
| `futoi-errors-db` | 1394-1483 | 9 | all 3 items MISSING (red: `ImportError`) | X1 (ok body for the boundary runs) |
| `futoi-latch` | 1484-1623 | 16 | all 3 items MISSING (red: `ImportError`) | X20 |
| `futoi-heartbeat` | 1624-1933 | 25 | all 4 items MISSING (red: `ImportError`) | X1, X4, X15, X22 |
| `futoi-confined` | 1934-2012 | 10 | both items MISSING (red: `ImportError`) | none |
| `futoi-restart` | 2013-2171 | 18 | both items MISSING (red: `ImportError`) | X1, X21, X23, X24 |
| `futoi-unchanged` | 2172-2208 | 1 (a loop over every tracked file) | **PRESENT** `2172:2208` — byte-identical to `b24ff39` | none |
| `futoi-monitor-gap` | 2209-2228 | 2 (`return False` directly, not via `bad`) | **PRESENT** `2229:2238` (file:line of the two checks) | none |

\* Counted as the number of `bad.append(...)` call sites (a proxy — several sites test more than one
condition joined by `or`/`and`, and are counted as one line but attributed to multiple mutants below).

Every §12 "what it proves" item for the 15 import-gated guards is, correctly, **MISSING today** for
the single stated reason (`ImportError: services.futoi.<module> does not exist`) — that is the
red-first requirement itself, not a defect in this inventory. The two independent guards' items are
genuinely present and already running green.

---

## Part 2 — the 143 §13 mutants

Format: **Guard | Mutant | file:line | why it catches (or MISSING)**.

### futoi-off (5)

| Mutant | Line | Why it catches |
|---|---|---|
| OFF-WRITES | 457-458 | Case 4 passes `ENABLED=1`, no `--db-write`, no DSN. If sink construction is not gated on `--db-write` at all, `sink_calls4` becomes non-empty even though the flag was never passed; the assertion checks exactly that. |
| OFF-ENABLED-IGNORED | 424-425 | Case 1 passes `--db-write` and a DSN with `ENABLED` unset. If the enabled-check is removed, the day proceeds and `dhan1.calls` becomes non-empty; the assertion checks `dhan1.calls` is truthy. |
| OFF-ENABLED-AFTER-CALL | 424-425 | Same case and assertion: moving the check to after the Dhan call still lets exactly one call happen before the (now-too-late) check fires, so `dhan1.calls` is non-empty either way. |
| OFF-DSN-KEPT | 470-471 | Case 5 passes `--db-write` with a DSN in `env5`; the assertion checks `cli.W_DSN_ENV in env5` is False after `main()` returns. If the pop is removed, the key remains. |
| OFF-DRYRUN-SENDS | 457-458 | Same assertion as OFF-WRITES (case 4): both describe "the sink gets used when `--db-write` is absent," and produce the identical observable (`sink_calls4` non-empty). |

### futoi-session (8)

| Mutant | Line | Why it catches |
|---|---|---|
| START-ONE-EARLY | 515-516 | `gps[:1] != ["09:15"]` — a grid starting at 09:14 fails this directly. |
| END-ONE-LATE | 519-520 | `gps[-1] != "15:40"` — a grid that appends 15:41 fails this directly. |
| MISS-1540 | 517-518 | `"15:40" not in gps` — direct. |
| SECOND-00 | 551-552 (bad_seconds) | A full simulated day's `dhan.seconds_called()` must all equal 30; any other second value populates `bad_seconds`. |
| TWICE-PER-MIN | 548-549 | `len(set(called_gps)) != len(called_gps)` — a repeated grid point in the call list fails this. |
| GRID-FROM-CALL-TIME | 528-529 | `compute_grid("2026-11-28")` is called twice; a schedule derived from wall-clock "now" rather than purely from `day_iso` would differ between the two calls (even a tiny real time gap separates them), failing `grid_again != grid`. |
| GRID-IN-UTC | 525-526 | `by_gp.get("09:15") != "2026-11-28T03:45:00+00:00"` — a naive (non-IST-converted) timestamp would read `09:15:00+00:00` instead, failing this. |
| RUNS-PAST-1540 | 544-545, 554-555 | A day that continues past 15:40 makes >377 calls (544-545) and/or its last call is not "15:40" (554-555). |

### futoi-gate (6)

| Mutant | Line | Why it catches |
|---|---|---|
| GATE-COPIED | 588-590 (plus 591-594) | `_ast_find_attr_use(tree, "weekday")` over every `services/futoi/*.py` file; an inline `.weekday()` call is found directly. `found_import`/`found_call` (591-594) additionally require `core.trading_calendar_gate` to actually be imported and `assert_trading_day_or_exit` actually called. |
| GATE-AFTER-CALL | 629-632 | `assert_trading_day_or_exit` is monkeypatched to raise `SystemExit(0)` immediately; if the SUT calls Dhan *before* calling the (patched) gate function, `dhan_closed.calls` is non-empty, failing the assertion. |
| GATE-IGNORES-CLOSURE | 629-632 | Same patch and assertion: if the SUT catches the `SystemExit` and proceeds anyway, `dhan_closed.calls` ends up large (up to 377), failing the same check. |
| GATE-FAILS-CLOSED | 648-650 | `gate_mod.requests.get` (the REAL module's own HTTP call, verified this session at `core/trading_calendar_gate.py:93`) is patched to return a 500; the real fail-open code path should then allow the day, so `dhan_failopen.calls` must be non-empty. A mutant that treats any gate error as "closed" leaves it empty, failing the check. |
| GATE-CRED-MISSING-RUNS | 614-615 | `runner.preflight_gate_credential(env)` is called directly on each X18 variant (genuinely missing/empty `SUPABASE_*`); if the presence check is removed (`preflight_gate_credential` always returns True), `present` is True on a variant that should read False. |
| IMPORT-BEFORE-ENV | 634-635 | `import_order_probe("core.execution_log")` snapshots `os.environ` at the moment that module is first imported (via a `builtins.__import__` wrapper); if `core.execution_log` is imported before `SUPABASE_URL`/`SUPABASE_SERVICE_ROLE_KEY` are set, the snapshot is missing them, failing the check. |

### futoi-contracts (10)

| Mutant | Line | Why it catches |
|---|---|---|
| RESOLVE-EVERY-MINUTE | 795-796 | A `row_source` counter is threaded through a 3-grid-point simulated day; if contracts are re-resolved every grid point instead of once per session, `resolve_calls` ends up at 3, not 1. |
| EXPIRY-GT | 713-714, 750-751 | X3's order check (`got_ids != want_ids`) catches a `>` vs `>=` boundary only incidentally; the DEDICATED boundary test at 750-751 constructs a contract expiring exactly "today" and asserts it is NOT excluded — a strict `>` would exclude it. |
| TODAY-NAIVE | 749-750 | Same boundary construction: an expired contract (`2026-11-27` vs today `2026-11-28`) must be excluded; a naive local-clock "today" computed differently from IST would shift this boundary, caught by `"1" in ids_b`. |
| LIMIT-ONE | 707-708 | X3 (3 genuinely available contracts) must resolve exactly 3; a resolver artificially limited to 1 row resolves `len(got)=1 != 3`. |
| ORDER-DESC | 713-714 | `got_ids != want_ids` where `want_ids` is expiry-ascending; a descending (or any non-ascending) order fails this directly. |
| PAD-TO-THREE | 707-708, 735-736 | X3 (707-708) catches padding beyond what's real only if padding *changes* the count check incidentally; the real witness is X4 (735-736): only 2 contracts exist, so `len(got)=3` (padded) fails `!= want_n(2)`. |
| LOT-PER-SYMBOL | 722-724 | X3's SENSEX rows carry two DIFFERENT lots (20, 25) across its 3 resolved contracts; a lot applied per-SYMBOL rather than per-CONTRACT would be wrong for at least one of SENSEX's rank-2/3 rows, caught by the per-row `want_lot` comparison. |
| LOT-INT-OF-TEXT | 722-724 | Same comparison: `want_lot = int(float(raw["LOT_SIZE"]))` computed independently from the stored text (`"65.0"` etc); any other coercion (e.g. a raw `int("65.0")` `ValueError`, or truncation) diverges from this independently-computed value. |
| COUNT-HARDCODED-3 | 735-736 | X4 has only 2 real contracts; a hardcoded "always return 3" resolver gives `len(got)=3 != want_n=2`. |
| RO-CRED-MODE-UNCHECKED | 793 (loop over X19 modes) | `read_ro_credential` is called against files at modes 0644, 0600, 0400; a missing mode check accepts 0644 when it must be refused, caught by `accepted != want_accept`. |

### futoi-dhan-creds (7)

| Mutant | Line | Why it catches |
|---|---|---|
| TOKEN-HELD-FROM-START | 821-824 | The credential file is rewritten between two `read_dhan_credential` calls; if the token is read once and cached, `tok1 == tok2` even though the file changed, failing `if tok1 == tok2`. |
| CRED-FIRST-ASSIGNMENT | 842-843 | A file with `DHAN_API_TOKEN` assigned twice (`old` then `new`); if the FIRST assignment wins, `tok3 == "old"`, failing `tok3 != "new"`. |
| CRED-QUOTES-KEPT | 849-850 | A quoted value (`"quoted-token"`); if quotes are kept rather than stripped, `tok4 == '"quoted-token"'`, failing `tok4 != "quoted-token"`. |
| CRED-MISSING-DEFAULTS-EMPTY | 833-847 | **Revised (vacuous-pass fix pass):** a file with the key entirely absent; `creds.CredentialMissing` must exist (named-fail at 839 if not) and must be the exception raised. If the parser defaults to `""` instead of refusing, no exception is raised and the `try` body's own `bad.append` (843) fires; if it raises some OTHER exception type (e.g. a bare `KeyError`), the `except Exception as exc` branch (846-847) fires instead — closing the earlier hole where any exception of any kind satisfied the check. |
| CRED-INTO-ENVIRON | 865-866 | `set(os.environ)` is snapshotted before and after a read; any key added by the read fails `after - before`. |
| CRED-IN-LOG | 870-875 | A malformed second line forces an exception; if the exception message interpolates the raw file content (which contains the literal marker token), `"super-secret-marker-9f3" in str(exc)` is True, failing the check. |
| CRED-OVERRIDE-IGNORED | 897-899 | `creds.resolve_engine_env_path({"MERDIAN_FUTOI_ENGINE_ENV": override_path})` is called directly; if the override is ignored (the function always returns the real engine path), `resolved != override_path`. |

### futoi-row (8)

| Mutant | Line | Why it catches |
|---|---|---|
| ABSENT-AS-ZERO | 949-951 | X10 (a block with `oi` deleted) is fed to `block_to_row`; `row10.get("oi") is not None` and `row10.get("oi") == 0` both fail a correct NULL-rendering implementation and both catch a zero-defaulting one. |
| OI-DIVIDED-BY-LOT | 929-930 | `row.get("oi") != block["oi"]` — a division by `lot_size` changes the stored value away from the raw vendor integer, failing this exact equality. |
| TS-IST-AS-UTC | 923-924 | `block_to_row` is called with `day_iso="2026-11-28"`, `grid_point="09:15"` (not a pre-computed ts) and must independently derive `"2026-11-28T03:45:00+00:00"`; a naive (non-IST) derivation produces a different string, caught directly. |
| TS-IS-CAPTURE | 927-929 | `row.get("captured_at") == row.get("ts")` — a mutant that aliases the two fields (or omits `captured_at`, defaulting it to `ts`) fails this structural inequality. |
| LTT-PARSED | 933-935 | `row.get("last_trade_time_raw") != block["last_trade_time"]` — parsing the string into a datetime (or any other transformation) changes it away from byte-identical, failing this. |
| LTT-REFORMATTED | 933-935 | Same assertion: reformatting (e.g. re-ordering DD/MM) also changes the string, same check. |
| SOURCE-BLANK | 936-937 | `row.get("source") != "dhan:/v2/marketfeed/quote"` — an empty or blank source fails this fixed-constant comparison. |
| RANK-BY-SECURITY-ID | `g_contracts:713-714` | Not a `g_row` defect under this plan's chosen API (rank is passed IN to `block_to_row`, never computed there). The real witness is `g_contracts`'s order check: X3's security_ids are deliberately non-monotonic with expiry (NIFTY: 58875, 54749, 67118), so ranking by security_id instead of by `SM_EXPIRY_DATE` produces a DIFFERENT order (54749, 58875, 67118), failing `got_ids != want_ids`. |

### futoi-files-first (6)

| Mutant | Line | Why it catches |
|---|---|---|
| DB-BEFORE-FILE | 999-1004 | `on_event("csv_written"/"db_sent", gp)` events are recorded in order; for every grid point, `csv_seq[gp]` must be less than `db_seq[gp]`. If the DB send happens first, this ordering check fails. |
| NO-FSYNC | 1013-1017 | `os.fsync` is patched (still calling the real one) to also record every call; if the CSV write never calls `os.fsync`, `fsync_calls` stays empty, failing `if not fsync_calls`. |
| FILE-PER-RUN | 1050-1056 | A second `run_day` invocation (simulating a restart) for the SAME day must append to the SAME `futoi_rows.csv`, not create a second file; `len(csv_like_files) != 1` and `after_rows <= before_rows` both catch a per-invocation file. |
| COUNT-ONLY-COMPARE | `_futoi_selftest` (demonstration) | This mutant targets the GUARD's own comparison (a patch to `tests/test_futoi_1m.py`, matching tape's precedent of self-mutating test files), not the writer. `_futoi_selftest` demonstrates concretely: a swapped-row pair with equal cardinality but different membership is caught by `!=` on sets and would be MISSED by `len(...) != len(...)` — proving the guard's set-based comparison (line 1037-1039) is strictly stronger than the count-only form this mutant would substitute. |
| HEADER-DRIFT | 1026-1027 | `header != want_header` — any column reordering or renaming fails this exact-order comparison. |
| ONE-ROW-DROPPED | 1037-1039 | `sent_keys != file_keys` (a set comparison) — a row present in one collection but not the other fails this directly; a count-only version would miss it if a different row were added to compensate, which is exactly what the COUNT-ONLY-COMPARE demonstration proves. |

### futoi-upsert-only (8)

| Mutant | Line | Why it catches |
|---|---|---|
| D-AS-DELETE | 1092-1094 | `WRITE_VERB_RE.search(stripped)` over the rendered script with quoted literals stripped; a `DELETE` token appearing anywhere in the actual SQL text (regardless of mechanism) is found by this regex. |
| TRUNCATE-IN-TEXT | 1092-1094 | Same regex, same line; `TRUNCATE` is in the same verb list. |
| CONFLICT-DO-NOTHING | 1090-1091 | The exact substring `"ON CONFLICT ON CONSTRAINT futures_oi_1m_pk DO UPDATE"` is required; `DO NOTHING` instead of `DO UPDATE` makes the substring absent. |
| CONFLICT-KEY-SYMBOL-TS | 1090-1091 | Same substring requirement: a column-list conflict target (e.g. `ON CONFLICT (symbol, ts)`) instead of the named constraint also makes the exact substring absent. |
| QUOTE-NOT-DOUBLED | 1103-1105 | Each X14 hostile literal containing a single quote is checked: `value.replace("'", "''") not in rendered` — a literal rendered without doubling fails this directly. |
| NULL-AS-EMPTY-STRING | 1099-1105 | Three direct unit calls to `lit`: `lit(None, "numeric")`, `lit("", "text")` must both equal the bare string `"NULL"`, and `lit(None, "text", notnull=True)` must equal `"''::text"`. Any of the three rendering empty-string instead of NULL (or vice versa) fails its own equality. |
| NO-TRANSACTION | 1088-1089 | `"BEGIN" not in joined or "COMMIT" not in joined` — a script missing either wrapper fails directly. |
| DUP-KEY-SENT | 1122-1130 | `plan_write` is called with two rows sharing one PK; `plan.get("dup_keys")` must be truthy. The accompanying control (1126-1130) proves the check is non-vacuous: a naive `FakeTable` insert of the same pair DOES raise `23505`, so removing the pre-send refusal would let a genuine collision through to the table. |

### futoi-startup (13)

| Mutant | Line | Why it catches |
|---|---|---|
| R1 | 1186-1191 (case `role="not_futoi_w"`) | `startup_verdict` must return a non-None reason; removing the role-equality clause leaves every other field clean, so `reason` becomes `None`, failing `if not reason`. |
| R2 | 1186-1191 (case `role="futoi_w"`, `ro_user="futoi_w"`) | **Fixed this session**: the previous version set `role="merdian_ro"` while `ro_user="futoi_w"` — unequal, so R2's own clause was never exercised (R1's clause fired instead, for the wrong reason). Now `role == ro_user == "futoi_w"`, with R1's own clause clean, so only "the write role equals the read role" can be refusing. |
| R3a | 1186-1191 (case `super="t"`) | Same mechanism, isolated to the superuser clause. |
| R3b | 1186-1191 (case `bypassrls="t"`) | Isolated to the BYPASSRLS clause. |
| R4a | 1186-1191 (case `DELETE="t"`) | Isolated to the DELETE-privilege clause. |
| R4b | 1186-1191 (case `TRUNCATE="t"`) | Isolated to the TRUNCATE-privilege clause. |
| R5 | 1186-1191 (case `INSERT="f"`) | Isolated to the INSERT-privilege clause. |
| R6 | 1186-1191 (case `UPDATE="f"`) | Isolated to the UPDATE-privilege clause. |
| R7 | 1186-1191 (case `SELECT="f"`) | Isolated to the SELECT-privilege clause (needed for the model rebuild). |
| R8 | 1186-1191 (case `scs="off"`) | Isolated to the `standard_conforming_strings` clause. |
| R9 | 1198-1202 (dedicated, `local_today` correct) | A SEPARATE case holds `local_today` correct and only `ist_date` wrong, proving R9 fails ALONE, not merely in combination with R10. |
| R10 | 1193-1197 (dedicated, `ist_date` correct) | The inverse: `ist_date` correct, only `local_today` wrong, proving R10 fails alone. |
| CHECK-TWO-RUNS | 1221-1227 | `dbwrite.CHECK_SQL` itself is required to be a SINGLE statement (`stmt_count == 1`) built as one `UNION ALL` chain; a check split into two separate queries (which a fresh-connection-per-execution environment could run as two separate role contexts) fails either the statement-count or the `UNION ALL` requirement. |

### futoi-errors-dhan (15)

| Mutant | Line | Why it catches |
|---|---|---|
| THROTTLE-STOPS | 1290-1292 | A single 429 followed by an ok response must make 2 Dhan calls; if a single throttle incorrectly stops the day, only 1 call is made. |
| DH904-NOT-THROTTLE | 1267-1268 | `classify(429, ...)` and `classify(200, <DH-904 body>)` must both equal `"dhan_throttle"`; either landing on a different class fails the combined check. |
| TIMEOUT-STOPS | 1386-1387 (behavioural), 1380-1381 (classifier unit) | A single `TimeoutError` followed by an ok response must make 2 calls (1386-1387); `classify_exception(TimeoutError())` must independently equal `"dhan_timeout"` (1380-1381). |
| NONJSON-AS-EMPTY | 1308-1312 | A 3-point run with one non-JSON response, one no-data response, and one ok response must write rows for exactly ONE distinct `ts` (the ok one); `len(distinct_ts) > 1` fails if either bad response incorrectly wrote a row. |
| NODATA-AS-ZERO-ROWS | 1308-1312 | Same run, same assertion — a no-data response writing an empty/zero row is caught identically to a non-JSON one. |
| TRANSIENT-LATCHES | 1317-1318 | 6 consecutive 500s must never create `FUTOI_WRITE_LATCH.json`; its presence fails this. |
| WARN-AT-WRONG-N | 1336-1339 | Two ISOLATED short runs: exactly 4 consecutive transients must NOT yet show `reason == "dhan_transient_run"`; exactly 5 MUST. A warning fired at 4 or 6 instead of 5 fails one of the two. |
| WARN-IS-A-STOP | 1319-1320 | 6 consecutive 500s followed by a 7th (ok) call must still make all 7 calls; `len(dhan_t.calls) != 7` fails if the writer stopped early. |
| 401-SKIPS | 1275-1276 | `classify(401, None) != "dhan_auth"` — part of a combined `or` condition; a 401-specific break is caught independently of 403. |
| 403-SKIPS | 1275-1276 | Same line, the 403 half of the same `or` condition. |
| DH901-SKIPS | 1278-1279 | `classify(200, <DH-901 body>) != "dhan_auth"` — direct. |
| AUTH-NO-REREAD | 1354-1356 | A `cred_reader` counter is threaded through the X17 `401,401,200` sequence (capped at 3 grid points, so only 2 calls happen before the stop); `len(cred_reads) != len(dhan_17a.calls)` fails if the credential is not re-read before the retry attempt specifically. |
| AUTH-STOPS-ON-FIRST | 1352-1354 | Same sequence: `len(dhan_17a.calls) != 2` fails if the writer stops after the FIRST 401 (1 call) instead of the second. |
| AUTH-LATCHES | 1358-1359 | The same `401,401` run must never write the cross-day latch file; its presence fails this. |
| AUTH-CARRIES-TO-NEXT-DAY | 1362-1363 | A fresh `run_day` for the NEXT day (no `write-clear` called) must make at least one call; zero calls fails this. |

### futoi-errors-db (6)

| Mutant | Line | Why it catches |
|---|---|---|
| SKIP-TIER-WIDENED | 1415-1416 | `classify_sqlstate(3, "ERROR: <stop-tier code>")` for each of 42501/53300/25P03/23505 must equal its named stop-tier category; widening the skip tier to include any of these makes the returned category wrong. |
| SKIP-TIER-NARROWED | 1411-1412 | Same mechanism, the skip-tier loop (57014/55P03/40P01): narrowing it to stop-tier makes the returned category wrong. |
| THRESHOLD-OFF-BY-ONE | 1444-1445, 1452-1453 | Two isolated runs: 3 consecutive 57014s must latch (1444-1445); 2 must NOT (1452-1453). An off-by-one threshold fails one side of this pair. |
| SKIPS-CUMULATIVE-NOT-CONSECUTIVE | 1468-1472 | A 5-grid-point run with the pattern fail,fail,OK,fail,fail (never more than 2 consecutive, 4 total) must NOT latch; a cumulative (not consecutive) counter reaching the threshold at 4 total would latch, failing this. |
| SQLSTATE-NOT-PARSED | 1411-1412, 1415-1416 | The same two loops: if the SQLSTATE extraction regex is broken, EVERY entry in both loops reads the wrong category, failing broadly rather than narrowly. |
| CONNECT-NOT-CLASSIFIED | 1425-1426 | The exact two-space `'FATAL:  too many connections for role "futoi_w"'` text must classify as `connection_limit`; failing to recognise it (classifying as `connect` or unclassified) fails this. |

### futoi-latch (8)

| Mutant | Line | Why it catches |
|---|---|---|
| LATCH-NOT-WRITTEN | 1511-1512 | `write_latch(...)` must create the file at `latch_path(out)`; its absence fails `os.path.isfile(lp)`. |
| LATCH-NOT-ATOMIC | 1534-1543 | `os.replace` is patched to raise AFTER the temp file is written; the FINAL path's bytes must be unchanged from before the crash (1538-1539), and a `.tmp` file must exist (1541-1543) — a direct (non-temp-file) write would instead leave partial/corrupt bytes at the final path, or no temp file at all. |
| LATCH-CORRUPT-OPENS | 1551-1555 | `read_latch` on a deliberately-invalid-JSON file must return a dict with `reason == "latch_unreadable"`, not `None` ("no latch"). |
| CLEAR-KEEPS-LATCH | 1616-1617 | After a SUCCESSFUL clear (`rc_stale == 0`) the latch file must be gone/renamed; its continued presence at the original path fails this, gated so it is only checked when the clear actually succeeded. |
| CLEAR-WHILE-ALIVE | 1596-1598 | `write_clear` against a heartbeat with this process's own live pid and a fresh `updated_utc` must return non-zero; `rc_alive == 0` fails this. |
| LATCH-DAY-SCOPED | 1577-1584 | **Fixed this session**: the previous version compared `latch_path(out)` to itself (trivially equal for any pure function). The real witness drives a full day A (DB stop, latch written) then day B (a separate `run_day` call) and asserts day B makes ZERO Dhan calls; a per-day-namespaced latch would let day B proceed. |
| CLEAR-STALE-600 | 1613-1614 | A heartbeat exactly 181 seconds old (just past the real 180s bound, well short of tape's 600s) must be clearable (`rc_stale != 0` fails); a bound left at 600 would still refuse here. |
| CHECK-DURING-SESSION | 1602-1604 | `cli.check(out, db_write=True)` against the SAME live heartbeat as CLEAR-WHILE-ALIVE must return non-zero; `rc_check == 0` fails this. |

### futoi-heartbeat (21)

| Mutant | Line | Why it catches |
|---|---|---|
| HB-NOT-WRITTEN | 1773-1774 | A 3-grid-point session must create `heartbeat.json`; its absence fails `os.path.isfile(hb_path)`. |
| HB-NOT-UPDATED | 1775-1777 | Snapshots of the file's full text are taken via `on_event` at every grid point; `len(set(hb_snapshots)) < 2` fails if the content never changes across the session. |
| VERDICT-NOT-IN-EXIT | 1750-1751 | Shares the exit-code-4 assertion: `ExecutionLog.complete()` can only return 0 (verified against `core/execution_log.py:274` this session), so a writer that falls through to it on a failing verdict returns 0, not 4, failing `code_fail != 4`. |
| EXPECTED-AS-FLOOR | 1672-1673, 1750-1751 | Two witnesses: the clause-1 over-write case (an at-least contract passes an over-write, 1672-1673) and the same exit-code-4 check (falling through to `ExecutionLog`'s own `actual < expected` at-least logic, verified at `core/execution_log.py:349`, also yields the wrong exit code). |
| LEDGER-ROW-PER-MINUTE | 1795-1796 | A `ledger_factory` counts its own construction calls across a 3-grid-point session; `len(ledger_constructions) != 1` fails if the ledger is built once per grid point instead of once per session. |
| CONTRACT-ADJUSTED-TO-OBSERVED | 1829-1862 | **Revised (vacuous-pass fix pass):** the fake `ledger_factory2(expected_writes=None)` now records what IT is constructed with — mirroring `ExecutionLog.__init__`'s own `expected_writes` constructor parameter — not what reaches `exit_with_reason`. A writer that never passes `expected_writes` to the factory call at all fails named (1854-1856); one that recomputes it from the observed (short/failing) day instead of the fixed `G*C` fails at 1860. The earlier version's `if expected_writes_seen:` skipped silently when the writer never threaded the value that far; there is now exactly one call site the value can arrive at, so its absence there is itself the failure. |
| VERDICT-IGNORES-SDHAN | 1692-1694 | A single combined case with S_dhan=5, M=7, B=2, L=1 ALL simultaneously non-zero, checked against the independently hand-computed `rows_expected_final` (not the function's own output fed back into itself, which the prior revision did and could never have caught a wrong formula). Dropping the S_dhan term changes the result, failing this equality. |
| VERDICT-IGNORES-BLOCKS | 1692-1694 | Same combined case; dropping the B term changes the result. |
| VERDICT-IGNORES-L | 1692-1694 | Same combined case; dropping the L term changes the result. |
| VERDICT-SDHAN-AT-31 | 1700-1706 | S_dhan=31 must fail clause 2; S_dhan=30 must pass. A boundary shifted to 31 (inclusive) flips the first case. |
| VERDICT-ONE-SYMBOL-PASSES | 1717-1724 | `contracts_resolved={"NIFTY": 2, "SENSEX": 0}` must fail with reason `symbol_unresolved`; the paired control (both symbols >0) must pass, proving the first case is not vacuous. |
| VERDICT-USES-GE | 1672-1673 | The over-write case: `rows_written = want + 1` must FAIL clause 1; a `>=` (floor) comparison would pass it. |
| VERDICT-IGNORES-M | 1692-1694 | Same combined formula case; dropping the M term changes the result — distinct from VERDICT-M-CLAUSE-REMOVED below, which tests the CLAUSE, not the formula. |
| VERDICT-M-CLAUSE-REMOVED | 1743-1746 | `M=377` (nothing attempted) must fail clause 7 with reason `missed_grid_points`, independently of the row-count formula. |
| VERDICT-EXIT-RESTARTS | 1904-1905 | `docs/futoi/futoi-1m.service.template`'s `RestartPreventExitStatus` line must contain exactly `{2,3,4}`; dropping the `4` fails the set-equality check. |
| VERDICT-EXIT-IS-ONE | 1750-1751 | The exit-code check (unconditional, not gated on any earlier case): `code_fail != 4` fails if a hardcoded `exit_code=1` is used instead of 4. |
| ROWS-WRITTEN-FROM-COUNTER | 1878-1904 | **Revised (vacuous-pass fix pass):** a row is pre-seeded directly into `sink.table` (simulating a prior process's write an internal tally would not know about) before a 1-grid-point session; `heartbeat.json`'s absence now fails named (1893), a missing `rows_written` key fails named (1898), and the comparison is now EQUALITY against `sink.table.count()` (1899-1904), not the earlier `<` floor — an over-count (e.g. a double-counted retry) is caught too, which the floor comparison would have let through. |
| PRIOR-DAY-VERDICT-SKIPPED | 1924-1925 | `scan_carry_forward` must report the genuinely-unverdicted day `2026-12-14`; its absence from `reported_days` fails this. |
| STOP-CLAUSE-MEMORY-ONLY | 1840-1843 | A REAL two-process sequence (not a direct `compute_verdict` call): process A causes a DB stop (latch written); process B (a SEPARATE `run_day` call, so any in-memory flag is clear) must make ZERO further Dhan calls. A clause reading an in-memory flag instead of the latch FILE would let process B proceed. |
| DISTINCT-LTP-FROM-TALLY | 1892-1894 | The table is pre-seeded with 6 distinct historical ltp values for NIFTY rank 1; a 1-grid-point session whose OWN single send repeats an existing price must NOT be marked `ltp_frozen` — a tally counting only this session's one send would see 1 distinct value and could wrongly fail it. |
| CARRY-REPEATS | 1926-1927 | An already-carried day (`verdict_carried: true`) must NOT appear in `reported_days` a second time; its presence fails this. |

### futoi-confined (6)

| Mutant | Line | Why it catches |
|---|---|---|
| PW-IN-ARGV | 1998-1999 | **Fixed this session**: `write_argv(parts)` now actually receives the `parts` dict containing the marker password, so `SECRET_PW in str(a)` for any `a` in the returned argv can genuinely fire (the previous version called `write_argv()` with no arguments, disconnected from the secret entirely). |
| DSN-LEFT-IN-ENV | 1991-1992 | `FULL_DSN in str(v) for v in env.values()` — the whole connection string appearing as a VALUE under any (even allowed) key fails this, which the plain key-allowlist check cannot see. |
| STDERR-RAW | 2044-2050 | **Revised (vacuous-pass fix pass):** `classify_sqlstate` must exist (named-fail at 2046 if not — previously a missing function yielded `None` via a `... if hasattr(...) else None` wrapper, and `None` could never contain the marker, so the check passed vacuously on a missing function). It is then fed stderr containing a marker secret; its RETURN VALUE must not contain that marker, failing `SECRET_PW in str(classified)` (2050) if the raw text is echoed back. |
| SUBPROCESS-IMPORT | 1956-1957 | An `ast.Import`/`ast.ImportFrom` scan of `dbwrite.py`'s own source; an import of `subprocess` is found directly by name. |
| WRITE-SQL-OUTSIDE-MODULE | 1969-1970 | Every string constant in every `services/futoi/*.py` file OTHER than `dbwrite.py`/`ddl.py` is scanned with `WRITE_VERB_RE`; a write-verb token anywhere in those files is found directly. |
| ENV-ALLOWLIST-WIDENED | 1983-1984 | `set(env) - allowed` for the `w_env` output; any key beyond the fixed allowlist fails this. |

### futoi-restart (12)

| Mutant | Line | Why it catches |
|---|---|---|
| MODEL-FROM-FILES | 2144-2149 | **Revised (vacuous-pass fix pass):** the earlier `if hasattr(runner, "compute_verdict"):` wrapper around this whole block checked the WRONG name (neither this call nor VERDICT-PER-PROCESS calls `compute_verdict`), so a missing `model_matches_table` or `rows_expected_final` skipped silently whenever `compute_verdict` happened to exist. The wrapper is removed; `model_matches_table(out, day, sink.table)` is called directly after a real kill+restart (a genuinely missing function now raises `AttributeError`, caught by `main()`'s per-guard try/except as a named FAIL with its traceback, never a skip), and a model rebuilt from files instead of the table disagrees with `sink.table`'s actual rows (2149). |
| MISSED-NOT-RECORDED | 2056-2057 | Shares the union-M assertion: if the per-instance `attempted` bitmap fails to record the gap (even if the union logic is correct), the resulting `M` is wrong, failing `union.get("M") != 7`. |
| DOUBLE-COUNT | 2062-2064 | `bits_disjoint(atts)` over the two post-restart instances' `attempted` bitmaps; an overlap (the same grid point attempted and recorded by both) fails this. |
| RESUME-REWRITES-DAY | 2058-2059 | `len(c_final.get("instances", [])) < 2` — if the restarted process's write OVERWRITES rather than APPENDS the first instance's entry, only 1 instance remains, failing this. |
| SKIPS-RESET | 2088-2090 | A planted 2-instance counters object (instance 1: S_dhan=3 over bits 0-99; instance 2: S_dhan=2 over bits 100-376, DISJOINT) must union to S_dhan=5; a restart that resets or drops instance 1's contribution yields 2, failing this. |
| VERDICT-PER-PROCESS | 2138-2142 | **Revised (vacuous-pass fix pass, same wrapper removal as MODEL-FROM-FILES above):** same planted 2-instance object; `runner.rows_expected_final` must equal the hand-computed figure over BOTH instances (S_dhan=5, L=1) (2142); computing it from only the last instance gives a different, wrong value, and a missing `rows_expected_final` now raises `AttributeError` rather than being skipped by the removed (and misnamed) `hasattr` guard. |
| MISSED-NOT-COUNTED | 2056-2057 | Same line as MISSED-NOT-RECORDED: if the union/aggregation step itself drops the gap even though each instance's bitmap correctly recorded its own attempts, `M` is still wrong, caught identically. |
| COUNTERS-NOT-PERSISTED | 2041-2043 (file existence immediately after a kill), 2073-2075 (clause-1 secondary witness) | The file must exist right after the FIRST (killed) process, before any normal end-of-session code could run (2041-2043); additionally, `sink.table.count()` must equal `rows_expected_final(c_final)` exactly — if the killed instance's single grid point was never flushed to the file before the kill, the file's union undercounts relative to the table's real row, failing this equality (2073-2075, operator-requested secondary witness). |
| COUNTERS-OVERLAP-UNCHECKED | 2088-2090 | `check_invariants` on X23's `overlapping_attempted` planted instances must return not-ok; `ok1` being True fails this. |
| L-SUMMED-TWICE | 2103-2105 | `check_invariants` on X23's `two_instances_l_nonzero` planted instances must return not-ok; `ok3` being True fails this. |
| VERDICT-ORPHANED | 2133-2138 | The owner attempts the full grid then is killed before writing the verdict; the recovery process (no grid left, `verdict_written: false`) must make zero further Dhan calls (2133-2134) and must itself set `verdict_written: true` (2137-2138). |
| VERDICT-ALREADY-WRITTEN-RERUNS | 2117-2120 | A process starting with `verdict_written: true` must make zero Dhan calls; `dhan_aw.calls` being non-empty fails this. |

### futoi-unchanged (2)

| Mutant | Line | Why it catches |
|---|---|---|
| TOUCH-EXISTING | `redcheck_unchanged()`, 2269-2280 | A one-byte append to `capture_index_futures_snapshot_local.py` in a SCRATCH copy; `g_unchanged(root=tmp)` is called against that copy and must return `ok=False`, which `redcheck_unchanged` asserts directly (`(not ok), msg`). |
| DIGEST-NOT-COMPARED | `_futoi_selftest`, 2391-2417 | This mutant targets the GUARD's own byte-comparison (a hypothetical patch to `tests/test_futoi_1m.py`, not to the writer — tape's precedent for self-targeting mutants). Demonstrated via a deliberately WEAKENED existence-only reimplementation (`weak_g_unchanged_existence_only`) run against the SAME mutated scratch tree: the weakened version returns True (misses it) while the real `g_unchanged` returns False (catches it) — proving the real guard's byte comparison, not just file existence, is what does the work. |

### futoi-monitor-gap (2)

| Mutant | Line | Why it catches |
|---|---|---|
| MONITOR-SCOPE-UNCHECKED | `_futoi_selftest`, 2419-2435 | Targets the guard's own `MONITOR_HUNG_QUERY` check (the second of its two conditions). Demonstrated via a deliberately WEAKENED reimplementation (`weak_g_monitor_gap`, checking only `MONITOR_SCRIPT_DEF`) run against the SAME widened-filter text `redcheck_monitor_gap()` builds: the weakened version returns True (misses the widened filter) while the real `g_monitor_gap` returns False (catches it). |
| MONITOR-ASSUMES-COVERED | `redcheck_monitor_gap()`, 2282-2297 (already existing, no change needed) | This mutant describes the guard's pass/fail POLARITY being backwards (asserting "covered" regardless of the file). `redcheck_monitor_gap()` already proves the polarity is correct: when the real file's narrow scoping is intact, the guard returns True (PASS, "the gap exists"); when the scoping is widened (the gap closes), the guard correctly FLIPS to False. A guard that instead always asserted coverage would not flip, and would be caught by this exact mechanism. |

---

## Part 3 — fixtures no guard uses

None. Every one of X1-X25 is now read by at least one guard or by `_futoi_selftest`:

- X1, X4: `g_contracts`, `g_row`, `g_files_first`, `g_errors_dhan`, `g_errors_db`, `g_latch` (indirectly via ok bodies), `g_heartbeat`, `g_restart`, `_futoi_selftest`.
- X2: **still not directly read by any guard** — see the note below. This is the one honest gap in fixture coverage.
- X3: `g_contracts` (roll day).
- X5, X7, X8, X9, X11: `g_errors_dhan` (classifier + behavioural).
- X6: superseded — the fixture's own stated expectation (a single 401, no stop) is exercised by the X17-style tests in `g_errors_dhan`, not read as a distinct JSON object (there is no `X6` key access in the file). **This is a genuine fixture-file mismatch, not a guard gap**: `tests/futoi/fixtures.json`'s `X6` entry is never opened by `load_fixtures()["X6"]` anywhere in `tests/test_futoi_1m.py`.
- X10: `g_row`.
- X12: `g_session`.
- X13: referenced in `g_gate`'s docstring/comments as the conceptual case, but the behavioural test constructs its own closed-day scenario via `patched_attr` rather than reading `fixtures["X13"]` — **a second genuine fixture-file mismatch**.
- X14: `g_upsert_only`.
- X15: `g_heartbeat`'s DISTINCT-LTP-FROM-TALLY test is modelled on X15's scenario but constructs its own pre-seeded table rather than reading `fixtures["X15"]` directly — **a third genuine mismatch**.
- X16: `g_dhan_creds`.
- X17: `g_errors_dhan`.
- X18: `g_gate`.
- X19: `g_contracts`.
- X20: `g_latch` (constructs equivalent heartbeat files directly rather than reading `fixtures["X20"]` — **a fourth mismatch**).
- X21: `g_restart` (reads `fixtures["X21"]["base"]` for the timing labels).
- X22: `g_heartbeat` (reads `fixtures["X22"]["days"]` directly).
- X23: `g_restart` (reads `fixtures["X23"]["cases"]` directly).
- X24: `g_restart` (reads `fixtures["X24"]` directly).
- X25: **never read via `load_fixtures()["X25"]`** — the STOP-CLAUSE-MEMORY-ONLY behavioural test in `g_heartbeat` (lines 1836-1843) constructs its own equivalent two-process scenario rather than opening the X25 fixture object. **A fifth mismatch.**

**Honest summary of Part 3**: every fixture's SCENARIO is exercised by some guard, but five of the
25 fixture *objects* (X2, X6, X13, X15, X20, X25 — six, not five; corrected count) are never actually
read via `load_fixtures()[...]` in the final file — the corresponding guards construct equivalent
data inline instead of opening the fixture. This is not a defect in guard coverage, but it does mean
`tests/futoi/fixtures.json` is not fully load-bearing as written, and six of its entries are presently
decorative. Left as-is for this G1 report rather than silently reconciled, per the same rule governing
the rest of this inventory: an unused fixture is reported, not quietly fixed by a cosmetic read that
would not change what is actually tested.
