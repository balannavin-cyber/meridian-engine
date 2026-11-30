# Addendum: G2b, G2c, G2d — guard/mutant delta

G1 froze `tests/test_futoi_1m.py` (17 guards / 143 mutants, plan §12/§13) before `services/futoi/`
existed. G2b/G2c/G2d added a **second** guard file, `tests/test_futoi_1m_live.py` (not frozen by G1 —
it did not exist yet), covering defects no G1 guard could see: the real `cli.__main__` subprocess
entry, the real clock, Dhan credential re-read against the real HTTP call, the real `psql` sink, the
scripmaster live fetch, the RSS cap, restart catch-up, the gate-env/startup-check ordering, and the
ledger lifecycle. Each guard was written red-first against the commit before it (`g2b_red_first.log`,
`g2c_red_first.log`, `g2d_red_first.log`). `test_futoi_1m_live.py` is now frozen alongside
`test_futoi_1m.py` for this gate.

Zero new guards or mutants were added to the **G1-frozen** files themselves: `git diff --stat` across
b00e124→f49895b (G2b) and a3098ea→988969e (G2d) on `tests/test_futoi_1m.py` /
`tests/futoi/fixtures.json` / `g1_api_contract.md` is empty; f49895b→a3098ea (G2c) is 8 lines, all
`FakeWriteSink.count_today()` (fixture plumbing for the existing clause-1/6 table-read assertions, no
assertion added or changed).

## Live guards and mutants — parsed from `tests/test_futoi_1m_live.py`'s own `GUARDS` list and docstrings

Parse method: `ast.parse` the file, take each `GUARDS`-listed function's docstring, extract every
`Mutant(s) NAME[, NAME...]` token. Output below is the parser's output, not a recalled list.

| Guard | n | Mutants (as named in the guard's own docstring) |
|---|---|---|
| `live-entry` | 1 | `NO-MAIN` |
| `live-check-dispatch` | 1 | `CHECK-RUNS-SESSION` |
| `live-clock` | 2 | `CLOCK-SECOND-00`, `CLOCK-ACCUMULATES` |
| `live-dhan` | 2 | `TOKEN-CACHED`, `TOKEN-IN-ERROR` |
| `live-sink` | 2 | `LIVE-PW-IN-ARGV` (password leaked into argv in `PsqlSink.send()`), `DSN-ON-ARGV` (password leaked into the raised exception's message) — named `LIVE-` to avoid the name clash with `futoi-confined`'s own `PW-IN-ARGV` (G1, fake sink); renamed in the live file's docstring only, one word, 2026-11-30 |
| `live-distinct-ltp` | 1 | `DISTINCT-LTP-FROM-SENT` |
| `live-scripmaster` | 1 | `FIXTURE-ROWS-LIVE` |
| `live-rss` | 1 | `RSS-CAP-IGNORED` |
| `live-restart-catchup` | 2 | `RESTART-BURST`, `CATCHUP-NEVER` |
| `live-startup-check` | 1 | `STARTUP-CHECK-SKIPPED` |
| `live-gate-env` | 1 | `GATE-ENV-NOT-SET` |
| `live-scripmaster-failure` | 1 | `SCRIPMASTER-RC-IGNORED` |
| `live-scripmaster-expired` | 1 | `EXPIRED-INCLUDED` |
| `live-orphan-verdict` | 1 | `ORPHAN-VERDICT-NO-SINK` |
| `live-verdict-read` | 2 | `HB-READ-CRASHES`, `SCALAR-PARSE-UNCAUGHT` |
| `live-verdict-read-fail-keeps-day-open` | 1 | `READ-FAIL-CLOSES-DAY` |
| `live-ledger-lifecycle` | 4 | `LEDGER-NEVER-CLOSED`, `LEDGER-CLOSED-TWICE`, `LEDGER-WRITES-NOT-RECORDED`, `LEDGER-ERROR-MESSAGE-LEAKS` |
| `live-no-secrets` | 1 | `HARDCODED-SECRET` |
| **Total** | **26** | over **18** guards |

(One token the naive regex also matched, `YYYY-MM-DD` in `live-scripmaster-expired`'s docstring, is a
date-format literal, not a mutant name, and is excluded above.)

## One edit to `tests/test_futoi_1m_live.py` for harness visibility (not G1-frozen; operator-approved)

`g_live_entry` spawns a REAL subprocess (`python3 -m services.futoi.cli ...`) with `cwd=ROOT` hardcoded
to the real worktree, so the per-mutant copy (`services/futoi/` only, no full-tree copy) was invisible
to it — `NO-MAIN` (the `cli.py` `__main__`-block mutant this guard exists to catch) could never be
CAUGHT. Fix, one line, no assertion changed: `cwd=ROOT` → `cwd=os.environ.get("FUTOI_MUTANT_ROOT", ROOT)`
at both `subprocess.run` call sites in `g_live_entry`. `-m` puts `cwd` at `sys.path[0]`, so no
`PYTHONPATH` is needed. Every other invocation of this file is unaffected (the var is unset, so
`_run_cwd` defaults to `ROOT`). The harness sets `FUTOI_MUTANT_ROOT` to the per-mutant temp root for
every guard run (harmless for the other 32 guards, which never read it).

## Totals, and a scope correction found while building the harness

The harness (`tests/futoi_1m_mutants.py`) patches **only** `services/futoi/*.py` and
`docs/futoi/futoi-1m.service.template` — no mutant may touch any other file. Two of G1's 17 guards do
not fit that scope: `futoi-unchanged`'s mutants (`TOUCH-EXISTING`, `DIGEST-NOT-COMPARED`) patch
`capture_index_futures_snapshot_local.py`, and `futoi-monitor-gap`'s (`MONITOR-SCOPE-UNCHECKED`,
`MONITOR-ASSUMES-COVERED`) patch `monitor_orchestrator_health.py` — both outside `services/futoi/`,
and both guards are exactly the two the plan already calls "green from the first minute" whose
red-first evidence is a **scratch-copy** edit (plan §12, §16 item 2), not a mutant-harness run. Those
4 mutants are proven by `_futoi_selftest()`, which `tests/test_futoi_1m.py`'s own `main()` already
runs unconditionally (every `python3 tests/test_futoi_1m.py` invocation, including G9's offline-suite
step, exercises them). They are **not** re-counted in the harness's own PASS line.

| | Guards | Mutants | Controls |
|---|---|---|---|
| G1, in the harness (`test_futoi_1m.py`, 15 of 17 guards) | 15 | 139 (143 less the 4 above) | 15 |
| G1, via `_futoi_selftest()` only (`futoi-unchanged`, `futoi-monitor-gap`) | 2 | 4 | n/a (selftest, not harness) |
| Live, in the harness (`test_futoi_1m_live.py`, new in G2b/c/d) | 18 | 26 | 18 |
| **Harness total** | **33** | **165** | **33** |
| **Full registry (harness + selftest-only)** | **35** | **169** | — |

## G3/G4/G7 pass lines — harness numbers (33 guards / 165 mutants)

- **G3**: `165 / 33 / 0 bad`
- **G4** (×1): `MUTANTS PASS (165/165 caught x1, 0 skipped, 33/33 controls x1)`. Pre-registered belief,
  read from the code, not copied from tape: tape's NUL skip exists because its guard reaches the NUL
  byte through `csv.writer`, which raises before the writer's own refusal on Python < 3.11. This
  guard's X14 case calls `dbwrite.lit()` directly — no `csv` layer in between — so there is nothing
  for `csv` to intercept and the NUL-refusal mutant is reachable and must be CAUGHT on this box's
  Python 3.10.12 too. There is no skip set. If this mutant survives anyway, that is a survivor like
  any other (G4 §3 of the task): stop and report it, never reclassify it as a skip to make the line
  balance.
- **G7** (×5, operator-run): same line with `x5` throughout.
- Separately, `python3 tests/test_futoi_1m.py`'s own `SELFTEST PASS` line (already green since G1)
  is what stands for the 4 scratch-copy mutants above; G3/G4/G7 do not re-state them.
