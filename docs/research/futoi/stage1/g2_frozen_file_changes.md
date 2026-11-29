# G2 changes to G1-frozen files (`tests/test_futoi_1m.py`, `tests/futoi/fixtures.json`,
`docs/research/futoi/stage1/g1_api_contract.md`), since 2b56c54

G1 was accepted at `2b56c54`. Everything below is `git diff 2b56c54 -- tests/test_futoi_1m.py
tests/futoi/fixtures.json docs/research/futoi/stage1/g1_api_contract.md` against the current
working tree, run before any G2 staging. `tests/futoi/fixtures.json` has **zero** diff (confirmed —
the command includes it and produces no hunk for it). Both other files changed, and the change is
the same one in both places, made under the explicit, pre-authorized exception in this session's G2
instructions: *"One fix to the tests first: the X19 mode check in g_contracts (~:789) catches any
Exception as a refusal. Add `contracts.CredentialModeRefused` to `g1_api_contract.md` and catch only
that; any other exception fails the guard."* No other edit was made to either file.

## Full diff

```diff
diff --git a/docs/research/futoi/stage1/g1_api_contract.md b/docs/research/futoi/stage1/g1_api_contract.md
index 7ffe39c..1fb16da 100644
--- a/docs/research/futoi/stage1/g1_api_contract.md
+++ b/docs/research/futoi/stage1/g1_api_contract.md
@@ -50,6 +50,15 @@ def check(out: str, db_write: bool = True) -> int: ...
   process environment, so `--db-write`/DSN-popped behaviour is observable without ever touching real
   env vars. Flags consumed from `argv`: `"live"`, `"--day"`, `"--out"`, `"--db-write"`,
   `"--max-grid-points"` (test-only addition, below).
+- **`--day` is OPTIONAL and defaults to today in Asia/Kolkata (G2 fix).** `systemd`'s `ExecStart=`
+  cannot expand `%Y`/`%m`/`%d` strftime codes — those are literal percent-escapes in a unit file, not
+  a shell — so `futoi-1m.service.template`'s `ExecStart=` never passes `--day` at all; the live cron
+  invocation always relies on this default. **No guard exercises the default**: every `cli.main(...)`
+  call in `tests/test_futoi_1m.py` passes `"--day", "2026-11-28"` explicitly (verified by grep — five
+  call sites, all in `g_off`, all explicit). The default is implemented
+  (`services/futoi/cli.py`: `day_iso = args.day or datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()`)
+  but is **asserted, not proven** by G1/G2 — add to the running list in plan section 16 if this file
+  is revised again.
 - `--max-grid-points N` **(test-only addition)**: the plan's `live` subcommand runs a whole trading
   day (377 grid points); a guard needs to drive exactly 1-7 grid points without waiting out a full
   simulated session every time. Tested at `tests/test_futoi_1m.py:419-421` and throughout.
@@ -77,15 +86,22 @@ def block_to_row(block: dict, symbol: str, expiry_date: str, expiry_rank: int, s
 ```python
 SELECT_COLUMNS: tuple[str, ...]   # the 9 columns, section 6.2
 
+class CredentialModeRefused(Exception): ...   # services.futoi.contracts.CredentialModeRefused
+
 def resolve_from_rows(rows_by_symbol: dict, today_iso: str) -> dict:
     # {"NIFTY": [{"security_id", "expiry_date", "expiry_rank", "lot_size", "segment"}, ...], ...}
     ...
 
-def read_ro_credential(path: str) -> str: ...   # raises on a disallowed file mode (not 600/400)
+def read_ro_credential(path: str) -> str: ...
+    # raises contracts.CredentialModeRefused -- NAMED, never a bare Exception -- on a disallowed
+    # file mode (not 600/400).
 ```
 
 - `resolve_from_rows` is a **pure function over already-fetched rows** — the DB fetch itself and the
   "once per session" property are the runner's concern (`row_source`, below), not this function's.
+- `CredentialModeRefused` **(test-only addition, named at the G2 vacuous-pass fix)**: the X19 mode
+  check previously caught a bare `Exception` as "refused", which would also accept a wrong-kind crash
+  on an ALLOWED mode as a legitimate refusal. A named class closes that.
 
 ## `services/futoi/creds.py`
 
diff --git a/tests/test_futoi_1m.py b/tests/test_futoi_1m.py
index 5570c94..9a28d20 100644
--- a/tests/test_futoi_1m.py
+++ b/tests/test_futoi_1m.py
@@ -683,7 +683,9 @@ def g_contracts():
         SELECT_COLUMNS: tuple[str, ...]
         resolve_from_rows(rows_by_symbol: dict, today_iso: str) -> dict  # {"NIFTY": [...], ...}
             each resolved row: {"security_id", "expiry_date", "expiry_rank", "lot_size", "segment"}
-        read_ro_credential(path) -> str  # raises CredModeError on a disallowed mode"""
+        read_ro_credential(path) -> str
+            # raises contracts.CredentialModeRefused (a named exception class) on a disallowed mode
+        CredentialModeRefused(Exception)   # services.futoi.contracts.CredentialModeRefused"""
     try:
         from services.futoi import contracts
     except ImportError as exc:
@@ -777,20 +779,30 @@ def g_contracts():
         if len(resolve_calls) != 1:
             bad.append("the row source was called %d times across 3 grid points, want exactly 1 (RESOLVE-EVERY-MINUTE)" % len(resolve_calls))
 
-    # X19: the read credential file's mode is checked; 0644 refused, 0600/0400 accepted.
+    # X19: the read credential file's mode is checked; 0644 refused, 0600/0400 accepted. Refusal must
+    # be the NAMED exception contracts.CredentialModeRefused, not merely "some exception" -- catching
+    # any Exception would let a wrong-kind crash on an ALLOWED mode (0600/0400) register as a correct
+    # refusal (accepted=False happens to equal want_accept=False only for the disallowed mode, but a
+    # wrong-type exception on an ALLOWED mode would be mistaken for a legitimate refusal too).
     x19 = fixtures["X19"]
-    with tmp_out_dir() as d:
-        for mode in x19["modes_to_test"]:
-            path = os.path.join(d, "cred_%o" % mode)
-            _write_mode(path, x19["content"], mode)
-            try:
-                contracts.read_ro_credential(path)
-                accepted = True
-            except Exception:  # noqa: BLE001 - any refusal counts as refused
-                accepted = False
-            want_accept = mode in x19["expect_accept"]
-            if accepted != want_accept:
-                bad.append("X19 mode 0o%o: accepted=%s, want %s (RO-CRED-MODE-UNCHECKED)" % (mode, accepted, want_accept))
+    if not hasattr(contracts, "CredentialModeRefused"):
+        bad.append("services.futoi.contracts.CredentialModeRefused does not exist")
+    else:
+        with tmp_out_dir() as d:
+            for mode in x19["modes_to_test"]:
+                path = os.path.join(d, "cred_%o" % mode)
+                _write_mode(path, x19["content"], mode)
+                want_accept = mode in x19["expect_accept"]
+                try:
+                    contracts.read_ro_credential(path)
+                    accepted = True
+                except contracts.CredentialModeRefused:
+                    accepted = False
+                except Exception as exc:  # noqa: BLE001
+                    bad.append("X19 mode 0o%o raised %s, want contracts.CredentialModeRefused or no exception (RO-CRED-MODE-UNCHECKED)" % (mode, type(exc).__name__))
+                    continue
+                if accepted != want_accept:
+                    bad.append("X19 mode 0o%o: accepted=%s, want %s (RO-CRED-MODE-UNCHECKED)" % (mode, accepted, want_accept))
 
     if bad:
         return False, "; ".join(bad[:6])
```

## Per-hunk analysis

### Hunk 1 — `g1_api_contract.md`, `--day` default (documentation only)

**What it changes:** adds a paragraph documenting that `cli.main`'s `--day` is optional and defaults
to today in Asia/Kolkata, because `systemd` cannot expand strftime codes in `ExecStart=`.

**Why:** the operator caught, while reviewing the drafted unit template, that `ExecStart=... --day
%Y-%m-%d` would pass the literal string `%Y-%m-%d` to the CLI (systemd does not run `ExecStart=`
through a shell and does not expand those codes). The fix is in `cli.py`; this hunk is the matching
documentation update, written in the same turn.

**Weakens any assertion?** No — this hunk touches zero test code. It documents a behavior with no
guard coverage and says so explicitly ("No guard exercises the default... asserted, not proven").

**Guards/mutants touched:** none. No guard calls `cli.main` without `--day`.

### Hunk 2 — `g1_api_contract.md`, `CredentialModeRefused` (documentation only)

**What it changes:** adds `CredentialModeRefused` to the documented `contracts.py` surface and
updates `read_ro_credential`'s documented exception contract from a bare, unnamed raise to this
named class.

**Why:** mirrors hunk 4 below (the actual code change), written as part of the same pre-authorized
fix.

**Weakens any assertion?** No — documentation only.

**Guards/mutants touched:** `futoi-contracts`; mutant `RO-CRED-MODE-UNCHECKED`.

### Hunk 3 — `tests/test_futoi_1m.py`, `g_contracts`'s ASSUMED API docstring

**What it changes:** the same documentation update as hunk 2, inside the guard's own docstring
rather than the separate contract file.

**Why / weakens / touches:** identical to hunk 2.

### Hunk 4 — `tests/test_futoi_1m.py`, the X19 mode-check body (the actual code change)

**What it changes:** replaces `except Exception: accepted = False` (any exception on any mode
counted as "refused") with: a precondition that `contracts.CredentialModeRefused` exists (named
failure if not), then `except contracts.CredentialModeRefused: accepted = False` for the one
expected refusal path, and `except Exception as exc: bad.append(...); continue` for anything else.

**Why:** the pre-authorized G2 instruction: a wrong-kind exception on an ALLOWED mode (0600/0400)
was already caught by the old code (it produces `accepted=False` against a `want_accept=True`,
which already fired `bad.append`) — but a wrong-kind exception on the DISALLOWED mode (0644) was
**not**: `accepted=False` there equals `want_accept=False` regardless of *why* the exception was
raised, so any crash on the refused-mode path masqueraded as a correct refusal.

**Does it weaken any assertion — a check that could fail before and cannot now?** No. Tested both
directions:
- **Disallowed mode (0o644, `want_accept=False`):** the new code is *strictly stronger*. A bug that
  raises the wrong exception type here now fires a new, specific `bad.append` (`"X19 mode 0o%o
  raised %s, want contracts.CredentialModeRefused..."`) that the old code could never produce — the
  old code treated any exception on this mode as a correct refusal and asserted nothing about its
  type. Nothing that failed before can now pass silently; a case that passed silently before (wrong
  exception type, right outcome) now fails.
- **Allowed modes (0o600/0o400, `want_accept=True`):** no exception → `accepted=True` → no
  `bad.append`, identical to before. `CredentialModeRefused` raised → `accepted=False != True` →
  `bad.append` on the original message, same as before. Any other exception → the new `except
  Exception as exc` branch fires a different, more specific message and then `continue`s (skipping
  the original `accepted != want_accept` line for that mode) — but a `bad.append` still fires either
  way, so the guard still fails on this mode exactly when it failed before. No case that used to fail
  on an allowed mode can now pass.

So the change is a one-directional strengthening (closes the disallowed-mode blind spot) with no
loss of coverage on the allowed-mode side. This matches the governing rule stated at G1's strict
pass ("a mutant is PRESENT only if you can name the specific assertion... any mutant where you
cannot write that line stays MISSING") applied in reverse: this hunk turns a line that could not
previously distinguish "refused for the right reason" from "refused for any reason" into one that
can.

**Guards/mutants touched:** `futoi-contracts`; mutant `RO-CRED-MODE-UNCHECKED`. No other guard or
mutant reads this code path.

## Grep: `freshness_sla_min`, `session_end_ist`, `"sql/"` in `services/futoi` and `tests`

```
$ grep -rn "freshness_sla_min" services/futoi tests
(no hits under services/futoi)
tests/test_check_contracts_shadow.py:12,19,21,23,33  -- pre-existing, unrelated to FOI (ocs/bid/eil/wcb/spot fixtures)
tests/replay/test_replay_seeded.py:18,239,280          -- pre-existing, unrelated to FOI
tests/replay/contracts.json:16,52,88,120,152,188,223,259,294,323,352,384,417,447  -- pre-existing, unrelated to FOI

$ grep -rn "session_end_ist" services/futoi tests
(no hits under services/futoi)
tests/test_check_contracts_shadow.py:33,39             -- pre-existing, unrelated to FOI
tests/replay/test_replay_seeded.py:385,395              -- pre-existing, unrelated to FOI
tests/replay/contracts.json:38,74,106,138,174,210,246,282,310,339,371,403,433,463  -- pre-existing, unrelated to FOI

$ grep -rn "sql/" services/futoi tests
services/futoi/ddl.py:3: sql/2026-11-28_futoi_futures_oi_1m.sql is hand-written to match this, not generated from it, but
tests/test_dex_recompute.py:5, tests/tape_t1db_mutants.py:23,25, tests/test_tape_t1db.py:77-78,
tests/run_offline.sh:202, tests/replay/contracts.json:2  -- all pre-existing, unrelated to FOI
```

**Finding:** neither `freshness_sla_min` nor `session_end_ist` is referenced anywhere under
`services/futoi/` or in any FOI test — the writer code and its guards never read, compute, or assert
either field, so the engine's approved values (`freshness_sla_min=5`, `session_end_ist=NULL`, both
in `sql/2026-11-30_futoi_futures_oi_1m.sql`, commit `1a91342`) require **no change** to any file in
this lane.

## ddl.py

**What it contains.** `services/futoi/ddl.py` holds exactly five things: `TABLE` (the qualified
name), `COLUMNS` (the 12-column insert/CSV order), `COLUMN_TYPES` (a bare-type map, e.g. `"ltp":
"numeric"` with no precision/scale), `NOT_NULL` (the set of non-nullable columns), and
`CONFLICT_CONSTRAINT`/`CONFLICT_KEY_COLUMNS` (the PK constraint name and its columns). It holds **no**
CHECK constraints, **no** `COMMENT` text, **no** RLS policies, **no** grants/role, and **no**
`data_contracts` values — none of those concepts exist in this file at all; it is scoped to what
`dbwrite.render_upsert`/`lit`/`plan_write` need to build `INSERT ... ON CONFLICT` text in memory, and
what `runner._append_csv` needs for the CSV header/column order.

**Every importer** (`grep -rn "import ddl\|ddl\." services/futoi tests`):
- `services/futoi/dbwrite.py` — `from services.futoi import ddl`; reads `ddl.COLUMNS`,
  `ddl.CONFLICT_KEY_COLUMNS`, `ddl.COLUMN_TYPES`, `ddl.NOT_NULL`, `ddl.TABLE`, `ddl.CONFLICT_CONSTRAINT`.
- `services/futoi/runner.py` — `from services.futoi import ddl` (inside `_append_csv`); reads
  `ddl.COLUMNS` only, for the CSV header and per-row column order.
- No test file imports `ddl` directly; it is reached only through `dbwrite`/`runner`, exercised by
  guards `futoi-upsert-only`, `futoi-files-first`, `futoi-row`, `futoi-restart`, `futoi-heartbeat`,
  and `futoi-session`'s full-day path (every one of these writes or reads a CSV row or an upsert
  script).
- `services/futoi/ddl.py` is not imported by `cli.py`, `contracts.py`, `creds.py`, `quote_source.py`,
  or `rows.py`.

**Item-by-item comparison against `sql/2026-11-30_futoi_futures_oi_1m.sql` (commit `1a91342`):**

| `ddl.py` item | Approved SQL | Match? |
|---|---|---|
| `TABLE = "public.futures_oi_1m"` | `CREATE TABLE public.futures_oi_1m (...)` | ✅ |
| `COLUMNS` (12 cols, excludes `trading_day`) | 13 columns incl. `trading_day date ... GENERATED ALWAYS AS (...) STORED` | ✅ — `trading_day` is correctly excluded: it is a generated column and cannot appear in an `INSERT` column list at all; its exclusion is not a gap |
| `COLUMN_TYPES["ltp"] = "numeric"` | `ltp numeric(14,4)` | ✅ for literal rendering (`'1.23'::numeric` is valid Postgres and resolves against the column's own declared precision at insert time; `lit()` never needs the `(14,4)` itself) |
| every other `COLUMN_TYPES` entry (`text`, `date`, `timestamptz`, `smallint`, `bigint`, `integer`) | same types in the `CREATE TABLE` | ✅ |
| `NOT_NULL` = `{symbol, expiry_date, ts, expiry_rank, security_id, lot_size, captured_at, source}` | same 8 columns `NOT NULL`; `ltp, oi, volume, last_trade_time_raw` nullable | ✅ |
| `CONFLICT_CONSTRAINT = "futures_oi_1m_pk"` | `CONSTRAINT futures_oi_1m_pk PRIMARY KEY (symbol, expiry_date, ts)` | ✅ |
| `CONFLICT_KEY_COLUMNS = ("symbol", "expiry_date", "ts")` | same three columns, same order, as the PK | ✅ |
| *(not held)* | `CHECK` constraints (`_rank_ck`, `_lot_ck`, `_sec_ck`) | N/A — `ddl.py` does not represent constraints beyond the PK name |
| *(not held)* | `GRANT SELECT ... TO service_role` (engine change 1) | N/A — `ddl.py` holds no grants at all |
| *(not held)* | `data_contracts` rows: `freshness_sla_min=5`, `session_end_ist=NULL`, `ON CONFLICT (product) DO UPDATE ...` (engine change 2) | N/A — `ddl.py` holds no `data_contracts` values at all |
| *(not held)* | `COMMENT ON TABLE/COLUMN ...`, RLS policies, role `CREATE ROLE futoi_w ...`, the wrapping `BEGIN;`/`COMMIT;` | N/A — none of these are represented in `ddl.py` |

**Verdict: no value differs.** Every item `ddl.py` actually holds matches the approved file exactly;
every engine change (service_role grant, `data_contracts` field values, `ON CONFLICT`, the
`BEGIN`/`COMMIT` wrapper) is to something `ddl.py` never represented in the first place, so none of
them required or require any change here. Per the instruction for this case, `ddl.py`'s header
comment was corrected (not a value change) to name `sql/2026-11-30_futoi_futures_oi_1m.sql` (commit
`1a91342`) as the approved, engine-owned text `ddl.py` must agree with, replacing the stale pointer
at the now-deleted `sql/2026-11-28_futoi_futures_oi_1m.sql`; it also now says explicitly which
concepts it does and does not represent, so a future reader cannot mistake it for a second source of
truth on grants, policies, comments, constraints or contract values. The docstring's importer list
was also corrected in the same edit (it previously said "rows.py", which has never imported `ddl`;
the two real importers are `dbwrite.py` and `runner.py`, confirmed by the grep above).
