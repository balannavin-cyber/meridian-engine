<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_h1b_acceptance_package_2026-12-09.md -->
# H1-B acceptance package, for the operator's SENSEX switch decision (Thu 2026-12-10)

**Written** Wed 2026-12-09, 07:16 to 09:05 IST, by the engine (S110). The production reads are in access record
addendum 3 (§8), pasted by the operator 07:39 to 08:36 IST. The staging look was made by the engine in the operator's
Chrome at about 08:40 IST. The decision is the operator's alone (S109-L). This package recommends; it does not
switch anything.

**Scope:** the frozen spec (`engine_h1b_build_spec_FROZEN_2026-12-05.md`, v4, sha256 `0dffdf60…`) with its two
dated amendments. It covers the consultant's gates (rulings file §2, third ruling) and the S109 close review's four
checks. **ADR-034** is drafted beside it (`docs/decisions/ADR-034-expiry-day-status-and-wall-window.md`, PROPOSED).

## 1. Gates: pass, fail or unverified

| Gate | What it needs | Evidence | Verdict |
|---|---|---|---|
| A1 | View figure = independent formula, every replay run | 2,315 runs on 28 days, 0 mismatches (1e-6 points), 0 `EVAL_ERROR`; a mutant was shown to fail (replay record §1) | **PASS** |
| A2 | Each status from a purpose-built run | 11 of 11 fixtures equal an independent Python calculation, plus a forced error giving `EVAL_ERROR` | **PASS on scratch.** Not repeatable on production without writing fixture rows (by design) |
| A3 (a) | Existing columns unchanged on production | Hashes equal before and after, 5 Dec. **Re-read 9 Dec 08:31:** `md5(pg_get_viewdef(oid, true))` is `529d8b8a…` (rank, 21 columns) and `19c976fc…` (walls, 25 columns), equal to 5 Dec, so the views have not changed since acceptance | **PASS**, still current |
| A3 (b) | Switch off: history unchanged | 2,342 expiry runs + 1,905 ordinary runs, `EXCEPT ALL` both ways: 0 rows differ; a mutant differs | **PASS** |
| A4 view | Null walls give `UNDEFINED`, never a zero | A dependent view on scratch | **PASS on scratch** |
| A4 writer | The history writer stores NULL walls with kind and reason | S110 unit test `tests/test_history_writer_unavailable_walls.py`: 11 no-wall reasons, `OK`, `FULL_DAY_SIGMA` and a missing row, 14 cells; zero-fill and kind-default mutants caught (3/3). **Production, switch off:** SENSEX 7 Dec 87 rows, 8 Dec 88 rows, 9 Dec 1 row (to 08:31), all `FULL_DAY_SIGMA`, 0 with a move status, both walls on every row, 0 zero walls | **PASS** (code, and production with the switch off). A production `UNAVAILABLE` row: first seen when the switch is on |
| A4 Board / Home | No wall and no zero shown; the reason labelled | **Labels:** the live bundle `index-Ddc_JnGt.js` carries every move reason except `NO_DAY_SIGMA` (count 0). The bundle's own self-test maps an unknown reason (and `OK`, `UNKNOWN`, null) to "unavailable", so `NO_DAY_SIGMA` shows "window unavailable: unavailable". **Screen:** looked at on staging (`index-DtGmouKv.js`). That build differs from live, but carries the same no-walls code (7 of 7 marker strings with equal counts in both). The staging test override (`xdte0=1&xw=UNAVAILABLE&xms=…`) runs the same transformation as a real row (walls set to NULL). NIFTY 9 Dec data. Board: the corridor tile and row show "window unavailable: walls change within the quoted spread"; the narrative drops the wall sentence; no wall strike and no 0. Home: the Overview tile shows the same reason; no wall. The "· 0" in the Home OI tile is there without the override too (not H1-B). `NO_DAY_SIGMA`: "window unavailable: unavailable". `MOVE_TO_STOP`: walls shown, labelled "window sized to the move priced to the stop" | **PASS on staging** (same code as live). The first real-data case is Thursday 15:05 (`LATE_EXPIRY`) |
| A5 | `POST_STOP` returns no window | 27 replay runs, 0 violations; 0 runs with a wall and a non-`OK` status | **PASS** |
| A6 | Rollback by the parameter restores A3 | Scratch. Production read 9 Dec 07:39: no `wall.move_to_stop.enabled.*` row exists; `wall.band.NIFTY` and `wall.band.SENSEX` are 1.5 | **PASS on scratch**; production **UNVERIFIED** (the switch has never existed). Drill in §4 step 3 |
| AM1 | Guard fires exactly when figure > independent sigma | Amended replay: 0 mismatches | **PASS** |
| AM2 | `LATE_EXPIRY` exactly when `expiry_run_status` says so; no wall without `OK` | Amended replay: 0 violations, 0 walls without `OK`; 57 late runs per index | **PASS** |
| AM3 | Fixture runs for `LATE_EXPIRY` (×2), `MOVE_ABOVE_FULL_DAY`, `NO_DAY_SIGMA` | Fixtures in `h1b/fixtures.py`. The S109 register records the guard's positive case as resting on a scratch fixture | **PASS on scratch** (record-based; the run output is not in the repo) |

## 2. Diagnostics: true coverage

| | State |
|---|---|
| R1 status counts | Run: 940 of 941 NIFTY runs `OK` (13 usable days), 1,014 of 1,020 SENSEX |
| R2 / R3 walls differ from the full-day window | 11.5 % NIFTY, 32.6 % SENSEX at band 1.5 |
| R4 own-solve ratio | **NOT RUN.** Coverage: none. Not presented as support |
| R5 OI ties | 0 in 2,342 runs |
| R6 tape cross-check | **NOT RUN.** Coverage: none. Not presented as support |

The consultant: an incomplete diagnostic does not by itself delay H1-B; a contradiction it actually shows must be
resolved first. Neither has shown anything, because neither has run.

## 3. What the new market hours change, and what has been seen live

- **Hours from 7 Dec:** expiring index contracts stop at 15:30. `expiry_run_status` makes 15:00–15:29 `LATE_EXPIRY`
  and 15:30 onwards `POST_STOP`. So on Thursday the new window can apply only to runs 09:15–14:59.
- **Seen live on 8 Dec** (NIFTY, switch off, execution only): H1-A returned 78 normal, 6 `LATE_EXPIRY` (15:00–15:25)
  and 4 `POST_STOP` (15:30–15:45). The H1-B evaluation ran with no error.
- **The 7 Dec zero-spot fault:** a run whose spot is 0 is refused at ingest since 7 Dec (F1, PR #20). Such a run would
  not reach H1-B. If one did, the non-raising evaluation is built to return a status, not a wall (not tested with a
  zero spot).

## 4. The proposed switch-day procedure (only if the operator says yes)

All reads on 10 Dec return kinds, statuses and counts only (Q1-R: 10 Dec is the SENSEX expiry sample day).

1. **Before 08:30:**
   - the operator inserts `wall.move_to_stop.enabled.SENSEX` = 1;
   - reads it back.
2. **Pre-open check, after the first Thursday cycle** (the first pre-open cycle if one writes a SENSEX chain run;
   otherwise the 09:15 cycle):
   - read the latest SENSEX `window_kind` and `move_status`;
   - open the Board and Home;
   - if the run is `UNAVAILABLE`, this is the null-wall check (gate A4), before trading.
3. **Rollback drill, pre-open (gate A6 on production):**
   - set the value to 0, then read: `window_kind` should be `FULL_DAY_SIGMA`;
   - set it back to 1, then read again.
4. **15:05 look** (planned with the H1-A look): `LATE_EXPIRY` must show no wall and no zero, with the reason labelled.
   This is the first certain null-wall case.
5. **15:35 look:** `POST_STOP`, the same expectation.
6. **Roll back at once** (value 0) on any of these:
   - a zero or broken wall on Board or Home;
   - any `EVAL_ERROR`;
   - a history writer failure.
7. **After close:** `gex_cycle_history` SENSEX 10 Dec rows by `wall_window_kind` and `wall_move_status`, as counts.

**One thing the preview cannot show.** Under the `MOVE_TO_STOP` override the corridor read "±150 pts". Today is not
an expiry day, so no real figure exists, and where the preview takes that number from has not been checked. Whether
the label carries the real figure is first seen on Thursday's first `OK` run.

## 5. Recommendation (the decision is the operator's)

**Go for SENSEX on Thu 10 Dec, under the procedure in §4.**

| | Count |
|---|---|
| Gates passed | 11 of 12 (4 of them on scratch or staging, by design) |
| Unverified | 1, and only partly: A6 on production, drilled pre-open on Thursday before trading |
| Failed | 0 |

**What makes it safe to try:**
- **It fails closed.** When a check fails it gives no wall, never a doubtful one. A figure that passes the checks is
  not thereby proven right (Amendment 1), and the window is not used at all from 15:00.
- **The undo is one value** that takes effect on the next read.
- **The writer already handles both shapes.** It has stored the new labels for three days, and its no-wall path is
  tested.
- **The Board already handles the no-wall state.** It shows the reason, never a zero.

**What is not known:**
- how the morning figure behaves under the new 15:30 stop (ADR-034 §4.1);
- the two diagnostics, which were not run (R4, R6);
- the band of 1.5, which is not calibrated.

The first and the third can be learned only on live expiry days. R4 and R6 could be run offline from quote
extracts, but the consultant ruled that they are diagnostics, not gates, and the band stays 1.5 until a ruling.

**Hold instead if:**
- the OFL item 7a fix (H1) is not installed and passed by 08:50 Thursday, and you want only one new thing live on
  the expiry; or
- you want R4 or R6 run first. That needs quote extracts and moves the switch to the next SENSEX expiry.
