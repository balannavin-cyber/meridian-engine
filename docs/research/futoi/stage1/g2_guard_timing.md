# Per-guard timing, measured (no code change)

Measured by importing `tests.test_futoi_1m.GUARDS` in one interpreter and timing each `fn()` call
with `time.perf_counter()`, under `( ulimit -v 700000; python3 <probe> )`. Probe script: a throwaway
file under `/tmp`, never committed, never adding `--only` or any other flag to the tracked test file.

```
futoi-off               0.214s  PASS
futoi-session           2.713s  PASS
futoi-gate              5.370s  PASS
futoi-contracts         0.033s  PASS
futoi-dhan-creds        0.008s  PASS
futoi-monitor-gap       0.000s  PASS
futoi-row               0.001s  PASS
futoi-files-first       0.067s  PASS
futoi-upsert-only       0.001s  PASS
futoi-startup           0.000s  PASS
futoi-errors-dhan       0.234s  PASS
futoi-errors-db         0.115s  PASS
futoi-latch             0.013s  PASS
futoi-heartbeat         0.159s  PASS
futoi-confined          0.019s  PASS
futoi-restart           3.276s  PASS
futoi-unchanged        19.471s  PASS
TOTAL 31.692s across 17 guards
```

**The sum (31.7 s) is well under a third of the full suite's measured 90 s.** The difference is the
fixed costs `main()` pays once per PROCESS, not per guard: Python/`import` start-up, the two
`redcheck_*` functions (each of which does its own `git archive`/temp-tree build), and
`_futoi_selftest` (22 cases, two of which also build a scratch tree via `_scratch_copy_tree`). Those
fixed costs do not multiply with guard count and are irrelevant to a per-mutant projection, which is
why they are excluded below.

**`futoi-unchanged` (19.5 s) and `futoi-restart` (3.3 s) dominate.** `futoi-unchanged` shells out to
`git ls-tree`/`git show` once per tracked file at `BASE_SHA` (hundreds of files in this repo) — a
cost that is per-CALL, not per-line-of-guard-logic, so it does not shrink no matter how the harness
is organised. `futoi-gate` (5.4 s) and `futoi-restart` (3.3 s) both drive several real `run_day`
sessions (some to full 377-point exhaustion) through the per-grid-point persist/heartbeat-write path
added in G2.

## G4 (×1) and G7 (×5) projection, IF each mutant runs only its own named guard(s)

Per the plan's own mutant counts (section 13, 143 total across 17 guards) and the measured per-guard
time above: `projected_seconds(guard) = (mutant_count + 1 control) × measured_time(guard)`.

| Guard | Mutants | Measured (s) | ×(mutants+1 control) (s) |
|---|---|---|---|
| futoi-off | 5 | 0.214 | 1.28 |
| futoi-session | 8 | 2.713 | 24.42 |
| futoi-gate | 6 | 5.370 | 37.59 |
| futoi-contracts | 10 | 0.033 | 0.36 |
| futoi-dhan-creds | 7 | 0.008 | 0.06 |
| futoi-row | 8 | 0.001 | 0.01 |
| futoi-files-first | 6 | 0.067 | 0.47 |
| futoi-upsert-only | 8 | 0.001 | 0.01 |
| futoi-startup | 13 | 0.000 | 0.00 |
| futoi-errors-dhan | 15 | 0.234 | 3.74 |
| futoi-errors-db | 6 | 0.115 | 0.81 |
| futoi-latch | 8 | 0.013 | 0.12 |
| futoi-heartbeat | 21 | 0.159 | 3.50 |
| futoi-confined | 6 | 0.019 | 0.13 |
| futoi-restart | 12 | 3.276 | 42.59 |
| futoi-unchanged | 2 | 19.471 | 58.41 |
| futoi-monitor-gap | 2 | 0.000 | 0.00 |
| **Total** | **143** | — | **≈ 173.5 s** |

**G4 (×1) projected ≈ 173.5 s (≈ 2.9 min). G7 (×5, mutants AND controls both repeated 5×) projected
≈ 867.5 s (≈ 14.5 min).**

**This is a lower bound, not the real G4/G7 figure, and the gap is named, not hidden.** It times only
the guard FUNCTION CALL in an already-imported, already-running interpreter. The real
`tests/futoi_1m_mutants.py` harness (not yet built) additionally pays, per mutant: a fresh tree copy
(the plan names `git archive` into a temp dir — `futoi-unchanged`'s OWN 19.5 s already shows what one
`git` round-trip through this repo costs, and the harness needs a full tree copy, not a single-file
read), one exact-string patch application with its own match-count check, and — for guards that
import `services.futoi.*` — a fresh Python process or fresh import of the mutated copy (this table's
numbers come from ONE interpreter importing the UNMODIFIED package ONCE; a real mutant run must load
the MUTATED package, which the current in-process `GUARDS` list cannot do without `--root`-style
re-exec, exactly the gap `futoi-unchanged`/`futoi-monitor-gap`'s own `root=`/`path=` parameters exist
to close for those two guards specifically). The plan's own section 19 estimate (3–8 s/run, scaled
from tape 2b's measured fixture-load-heavy workload) was pricing in exactly this per-mutant
scaffolding cost, which this measurement deliberately excludes. **Read this table as "the guard
logic itself is cheap, under 2.9 minutes total for every mutant once" and the plan's 40–107 min figure
as "scaffolding dominates, not guard logic" — not as two estimates of the same thing.**
