# FOI Stage 1 — G1 API contract

Every function, class, constant, argument and exception `tests/test_futoi_1m.py` calls on
`services/futoi/*` — none of which exists yet. This is the contract G2 must implement; if the build
diverges from a signature here, the guard that assumes it must be revised in the same change, not
worked around. Compiled by grepping every attribute access, `hasattr`/`getattr` probe, and call-site
keyword argument in the final G1 test file, not transcribed from memory.

Six names here were **not** specified anywhere in `docs/research/futoi/stage1/futoi_stage1_writer_plan.md`
and are inventions of this test file, needed because a black-box guard cannot observe internal
ordering, call counts, or credential-read timing any other way. Each is marked **(test-only
addition)** below, with the reason it had to be invented.

**Updated after the vacuous-pass fix pass at this file's second revision.** Three further additions,
each because a vacuous `except Exception: pass` or a silently-absent value was replaced with a named,
checkable contract:

- `creds.CredentialMissing(Exception)` — the exception `read_dhan_credential` must raise on an absent
  or commented-out key. Previously the guard caught a bare `Exception`, so any refusal of any kind —
  including the wrong kind, such as an accidental `KeyError` from indexing a missing dict key —
  satisfied it. A named class makes "refused for the right reason" checkable.
- `dbwrite.LiteralRefused(Exception)` — the exception `lit` must raise on a NUL byte, for the same
  reason.
- `ledger_factory`'s contract now **requires** an `expected_writes` keyword argument:
  `ledger_factory(expected_writes: dict | None = None) -> <ExecutionLog-like object>`. `run_day` must
  call it as `ledger_factory(expected_writes={"futures_oi_1m": G*C})`, mirroring
  `core.execution_log.ExecutionLog.__init__`'s own `expected_writes` parameter
  (`core/execution_log.py:162`) — the declared figure is a **constructor** argument, computed once at
  start-up from contracts resolved, never recalculated at exit time from what was actually written.
  Previously the guard only checked `exit_with_reason`'s kwargs *if the writer happened to pass
  `expected_writes` that far*, which meant a writer that never threaded the value through anywhere
  passed silently. Routing it through the constructor removes that escape: `run_day` must construct
  the ledger with this argument on every call, so there is exactly one place the value can be observed,
  and its absence there is itself the failure.

---

## `services/futoi/cli.py`

```python
ENABLED_ENV = "MERDIAN_FUTOI_1M_ENABLED"
W_DSN_ENV = "FUTOI_W_DSN"

def main(argv: list[str], env: dict, dhan=None, sink_factory=None) -> int: ...
def write_clear(out: str, note: str, day: str | None = None) -> int: ...
def check(out: str, db_write: bool = True) -> int: ...
```

- `main`'s `env` parameter stands in for `os.environ` — the guards pass a plain dict, never the real
  process environment, so `--db-write`/DSN-popped behaviour is observable without ever touching real
  env vars. Flags consumed from `argv`: `"live"`, `"--day"`, `"--out"`, `"--db-write"`,
  `"--max-grid-points"` (test-only addition, below).
- **`--day` is OPTIONAL and defaults to today in Asia/Kolkata (G2 fix).** `systemd`'s `ExecStart=`
  cannot expand `%Y`/`%m`/`%d` strftime codes — those are literal percent-escapes in a unit file, not
  a shell — so `futoi-1m.service.template`'s `ExecStart=` never passes `--day` at all; the live cron
  invocation always relies on this default. **No guard exercises the default**: every `cli.main(...)`
  call in `tests/test_futoi_1m.py` passes `"--day", "2026-11-28"` explicitly (verified by grep — five
  call sites, all in `g_off`, all explicit). The default is implemented
  (`services/futoi/cli.py`: `day_iso = args.day or datetime.now(ZoneInfo("Asia/Kolkata")).date().isoformat()`)
  but is **asserted, not proven** by G1/G2 — add to the running list in plan section 16 if this file
  is revised again.
- `--max-grid-points N` **(test-only addition)**: the plan's `live` subcommand runs a whole trading
  day (377 grid points); a guard needs to drive exactly 1-7 grid points without waiting out a full
  simulated session every time. Tested at `tests/test_futoi_1m.py:419-421` and throughout.

## `services/futoi/rows.py`

```python
def compute_grid(day_iso: str) -> list[tuple[str, str]]: ...   # [(grid_point "HH:MM", ts_utc_iso), ...] -- 377 entries
GRID_SECOND = 30

def block_to_row(block: dict, symbol: str, expiry_date: str, expiry_rank: int, security_id: str,
                  lot_size: int, day_iso: str, grid_point: str, captured_at_utc_iso: str) -> dict: ...
```

- `compute_grid` must be a **pure function of `day_iso` alone** — tested by calling it twice and
  requiring byte-identical results (`tests/test_futoi_1m.py:528-530`), which is the GRID-FROM-CALL-TIME
  witness.
- `block_to_row` takes `day_iso`+`grid_point` (not a pre-computed `ts`) **deliberately** — it must
  derive `ts` (IST minute start → true UTC) itself, as a code path independent of `compute_grid`'s own
  derivation, so the plan's two separate mutants (TS-IST-AS-UTC here, GRID-IN-UTC in `compute_grid`)
  have two separate witnesses. See `tests/test_futoi_1m.py:897-902`.

## `services/futoi/contracts.py`

```python
SELECT_COLUMNS: tuple[str, ...]   # the 9 columns, section 6.2

class CredentialModeRefused(Exception): ...   # services.futoi.contracts.CredentialModeRefused

def resolve_from_rows(rows_by_symbol: dict, today_iso: str) -> dict:
    # {"NIFTY": [{"security_id", "expiry_date", "expiry_rank", "lot_size", "segment"}, ...], ...}
    ...

def read_ro_credential(path: str) -> str: ...
    # raises contracts.CredentialModeRefused -- NAMED, never a bare Exception -- on a disallowed
    # file mode (not 600/400).
```

- `resolve_from_rows` is a **pure function over already-fetched rows** — the DB fetch itself and the
  "once per session" property are the runner's concern (`row_source`, below), not this function's.
- `CredentialModeRefused` **(test-only addition, named at the G2 vacuous-pass fix)**: the X19 mode
  check previously caught a bare `Exception` as "refused", which would also accept a wrong-kind crash
  on an ALLOWED mode as a legitimate refusal. A named class closes that.

## `services/futoi/creds.py`

```python
class CredentialMissing(Exception): ...   # services.futoi.creds.CredentialMissing

def read_dhan_credential(path: str) -> tuple[str, str]: ...   # (client_id, token)
    # raises creds.CredentialMissing -- NAMED, never a bare Exception -- on an absent key or a
    # key present only as a commented-out line.
def resolve_engine_env_path(env: dict) -> str: ...             # env.get("MERDIAN_FUTOI_ENGINE_ENV", DEFAULT_ENGINE_ENV_PATH)
```

- `read_dhan_credential` must parse the file **fresh on every call** — never cache — tested by
  rewriting the file between two calls and requiring the second read to see the new value
  (`tests/test_futoi_1m.py:816-824`).
- `CredentialMissing` **(test-only addition, named at the vacuous-pass fix pass)**: the guard originally
  caught a bare `Exception` on an absent/commented-out key, which a wrong-kind exception (e.g. an
  accidental `KeyError`) would also satisfy. A named class is required so "refused, and for the right
  reason" is distinguishable from "crashed for an unrelated reason."
- `resolve_engine_env_path` **(test-only addition)**: the plan names `MERDIAN_FUTOI_ENGINE_ENV` as an
  override but does not name the function that resolves it; this name is needed so the guard can test
  CRED-OVERRIDE-IGNORED without ever opening the real engine `.env`.

## `services/futoi/quote_source.py`

```python
def classify(http_status: int, body_text: str | None) -> str: ...
def classify_exception(exc: Exception) -> str: ...
```

- Known classes asserted: `"dhan_throttle"` (429, or a body containing `DH-904`), `"dhan_nonjson"`,
  `"dhan_no_data"`, `"dhan_auth"` (401, 403, or a body containing `DH-901`), `"dhan_timeout"` (via
  `classify_exception`).
- `classify_exception` **(test-only addition)**: the plan's `classify(http_status, body)` signature has
  no slot for an exception with no HTTP status at all (a real timeout); this is the separate pure
  function a `requests.Timeout`-shaped exception is classified through.

## `services/futoi/dbwrite.py`

```python
CHECK_SQL: str                      # one UNION ALL chain, section 8.2

class LiteralRefused(Exception): ...   # services.futoi.dbwrite.LiteralRefused

def lit(value, ty: str, notnull: bool = False) -> str: ...
    # raises dbwrite.LiteralRefused -- NAMED, never a bare Exception -- on a NUL byte in value.
def render_upsert(rows: list[dict]) -> list[str]: ...          # one script per batch
def plan_write(rows: list[dict], model: dict) -> dict: ...     # {"to_send": [...], "dup_keys": [...]}
def classify_sqlstate(rc: int, stderr: bytes) -> str: ...
def parse_check(csv_text: str) -> dict: ...
def startup_verdict(parsed: dict, ro_user: str, run_day: str, local_today: str, redate: bool) -> str | None: ...
def latch_path(out_root: str, redate: bool = False) -> str: ...
def write_latch(out_root: str, reason: str, category: str, at: str, day: str) -> None: ...
def read_latch(out_root: str, redate: bool = False) -> dict | None: ...   # {"reason": "latch_unreadable", ...} on corruption
def w_env(base: dict, parts: dict) -> dict: ...
def write_argv(parts: dict) -> list[str]: ...
```

- `lit(None, "numeric")` and `lit("", "text")` must both return the literal string `"NULL"`;
  `lit(None, "text", notnull=True)` must return `"''::text"` (plan section 8.1's NOT-NULL rule).
  Tested directly, not via a script-text scan, at `tests/test_futoi_1m.py:1099-1105`.
- `write_argv(parts)` **(test-only addition, and a fix within this G1 pass)**: an earlier version of
  this guard called `write_argv()` with no arguments, disconnected from any password — a vacuous
  check, since a password that was never passed in cannot leak. `write_argv` now takes the same
  `parts` dict as `w_env`, so PW-IN-ARGV has a real witness.
- `CHECK_SQL` must be exactly **one** top-level statement built as a single `UNION ALL` chain (not
  split across two psql invocations) — the real witness for CHECK-TWO-RUNS,
  `tests/test_futoi_1m.py:1219-1227`.

## `services/futoi/runner.py` — the large one

```python
def run_day(day_iso: str, dhan, sink_factory=None, out: str | None = None, clock: str = "sim",
            max_grid_points: int | None = None, db_write: bool = False,
            env: dict | None = None,
            kill_after: str | None = None, resume_from: str | None = None,
            row_source=None, cred_reader=None, ledger_factory=None, on_event=None) -> int: ...

def preflight_gate_credential(env: dict) -> bool: ...
def compute_verdict(counters: dict, rows_written: int, distinct_ltp: dict,
                     latch_present: bool, sentinel_present: bool,
                     contracts_resolved: dict) -> tuple[bool, str | None, int]: ...
def rows_expected_final(counters: dict) -> int: ...
def union_counters(counters: dict) -> dict: ...   # {"A": int, "M": int, "S_dhan": int, "B": int, "L": int}
def check_invariants(counters: dict) -> tuple[bool, str]: ...
def model_matches_table(out: str, day_iso: str, table) -> bool: ...
def scan_carry_forward(out_root: str, today_iso: str, lookback_days: int = 30,
                        max_reported: int = 10) -> list[dict]: ...
```

Five of `run_day`'s keyword arguments are **test-only additions**, each because a black-box guard has
no other way to observe the property named:

| Argument | Why it had to be invented | First used |
|---|---|---|
| `kill_after` | Simulates a process death at a named grid point, leaving its counters-file entry as whatever was persisted up to that point — the plan's restart scenario has no other hook. | `tests/test_futoi_1m.py:2039-2040` |
| `resume_from` | The companion to `kill_after`: starts a second `run_day` call for the SAME day at a later grid point, simulating the restart. | `tests/test_futoi_1m.py:2051-2052` |
| `row_source` | A counting wrapper around the scripmaster-row fetch, to prove it is called exactly once per session (RESOLVE-EVERY-MINUTE) — `resolve_from_rows` itself is pure and has no session concept. | `tests/test_futoi_1m.py:789-793` |
| `cred_reader` | A counting wrapper around the Dhan credential read, to prove it is called once per Dhan attempt INCLUDING the auth retry (AUTH-NO-REREAD) — `dhan.calls` count alone cannot distinguish "re-read between attempts" from "didn't." | `tests/test_futoi_1m.py:1350-1351` |
| `ledger_factory` | A substitute `ExecutionLog`-shaped object, to count ledger CONSTRUCTIONS across a session (LEDGER-ROW-PER-MINUTE) and to capture the `expected_writes` value passed to `exit_with_reason` (CONTRACT-ADJUSTED-TO-OBSERVED). | `tests/test_futoi_1m.py:1773, 1803` |
| `on_event` | A callback fired with named events (`"csv_written"`, `"db_sent"` at a grid point; also used as a generic per-grid-point hook for heartbeat snapshots) — the only way a guard can observe write-path ORDER rather than end-state alone (DB-BEFORE-FILE), or observe the heartbeat file changing between grid points (HB-NOT-UPDATED). | `tests/test_futoi_1m.py:966-968, 1775` |

Three further additions to `compute_verdict`/the counters shape, beyond the plan's own section 10.1
wording:

- `contracts_resolved: dict` — the plan's verdict clause 5 ("one symbol resolving nothing fails the
  day") needs this as an explicit input; the plan's own pseudocode for `compute_verdict` did not list
  it as a parameter. Added this session for VERDICT-ONE-SYMBOL-PASSES.
- `check_invariants(counters) -> (bool, str)` — the plan describes three invariants in prose
  (section 10.1); this is the function name chosen to make them independently testable against
  planted counter files (X23) without going through a full session.
- `model_matches_table(out, day_iso, table) -> bool` — needed so `futoi-restart`'s MODEL-FROM-FILES
  witness can compare the rebuilt in-memory model directly against the fake table's rows, rather than
  inferring agreement indirectly.

### `ledger_factory(expected_writes=None)` and the object it must return

**Fixed at the vacuous-pass fix pass — no longer speculative.** `run_day` must call
`ledger_factory(expected_writes={"futures_oi_1m": G*C})` — the `expected_writes` figure is a
**constructor argument**, mirroring `core.execution_log.ExecutionLog.__init__`'s own
`expected_writes` parameter (`core/execution_log.py:162`) exactly, rather than a kwarg threaded
speculatively through `exit_with_reason`. This closes the earlier escape, where a writer that never
passed `expected_writes` to `exit_with_reason` made the CONTRACT-ADJUSTED-TO-OBSERVED assertion a
no-op instead of a failure: now there is exactly one call (the factory call itself) where the value
must appear, and its absence there — not merely at exit — is the failure.

```python
def ledger_factory(expected_writes: dict | None = None): ...   # -> an ExecutionLog-like object

ledger.record_write(table: str, n_rows: int) -> None
ledger.set_symbol(symbol: str | None) -> None
ledger.set_run_id(run_id: str | None) -> None
ledger.exit_with_reason(reason: str, exit_code: int = 0, notes=None, error_message=None,
                         **kw) -> int
ledger.complete(notes=None) -> int
```

The five methods mirror `core/execution_log.py`'s real `ExecutionLog` public surface (verified against
that file this session: `record_write`, `set_symbol`, `set_run_id`, `exit_with_reason`, `complete` are
its only public methods, `core/execution_log.py:200-282`); `expected_writes` is the one constructor
argument added to the fake, matching the real class's own constructor signature
(`core/execution_log.py:159-171`).

### Required behavioural properties, not just signatures

- **Exit codes** (plan section 3.3, verified against `core/execution_log.py` this session):
  0 = session completed, verdict passed. 1 = unhandled exception (restarted by systemd). 2 = refused
  before any work. 3 = memory/disk cap. **4 = session completed, verdict FAILED** — never reached via
  `ledger.complete()` (which can only return 0, `core/execution_log.py:274`), always via
  `ledger.exit_with_reason(reason, exit_code=4)`.
- **The verdict's two inputs that must come from queries, not tallies** (operator-ruled this session):
  `rows_written` must be `SELECT count(*)` against the real table (`ROWS-WRITTEN-FROM-COUNTER`);
  `distinct_ltp` must be a per-symbol `count(DISTINCT ltp)` against the table on `expiry_rank=1`
  (`DISTINCT-LTP-FROM-TALLY`) — never a count over what THIS session itself sent.
- **The counters file** (`<out>/<day>/counters.json`) must be written atomically (temp file + rename)
  on **every grid point**, not just at session end — a killed process's progress must survive it.
- **Three invariants** survive from the plan's original four (the fourth,
  `popcount(A) + M == G`, was removed as a tautology by the operator this session — `M` is *defined*
  as `G - popcount(A)`): (1) every instance's `attempted` bitmap pairwise disjoint; (2) `no_response`
  a subset of `attempted`, per instance; (3) at most one instance has `l != 0`.

---

## Summary: test-only additions, by name

`--max-grid-points` (cli flag), `resolve_engine_env_path` (creds.py function),
`classify_exception` (quote_source.py function), `write_argv` taking `parts`
(dbwrite.py — a fix, not purely new), and `run_day`'s `kill_after`/`resume_from`/`row_source`/
`cred_reader`/`ledger_factory`/`on_event` keyword arguments (six more, all on one function). None of
these appear in `docs/research/futoi/stage1/futoi_stage1_writer_plan.md`'s own text.

**Added at the vacuous-pass fix pass:** `creds.CredentialMissing` and `dbwrite.LiteralRefused` (two
named exception classes, replacing bare `except Exception` catches), and `ledger_factory`'s
`expected_writes` keyword argument (making the constructor, not `exit_with_reason`, the one place the
declared write count must appear). G2 must either implement all of them as named here, or this file
and the guards that depend on each one must be revised together, in the same change — never one
without the other.
