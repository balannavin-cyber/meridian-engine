# CC prompt: tape live, rebuild scoped to the symbol whose token map changed (R-F step one), Sat 2026-11-07

Worktree `C:\wt-tape-live` (PowerShell, Windows, Python 3.12, branch `tape/live-l0`). The timestamp-width fix is committed (276e221) and reported, so this task may start. Model routing: plan on Opus, write the plan to a file, **STOP**; the operator switches `/model` to Sonnet himself, then you build. **Do not `/clear` between plan and build.**

**Ruling R-F (operator, 2026-11-07 16:05 IST), on your own analysis `docs/tape/L2_rebuild_options.md`:** (1) **step one is approved**: when a `subscriptions_*.json` changes the token map, rebuild **only the symbols whose own filtered map changed**; (2) step two (in-place extension, `SymbolReplay.extend_meta`) is **held** until market-hours data shows the S3 arrival order of subscription files against segments; do not build it and do not ask the engine stream for the method yet; (3) option C (background rebuild) is **rejected**; (4) option B ("label first, rebuild after") stays on file as the fallback design, not built. The late/out-of-order segment trigger (`add_segment`, per symbol) is unchanged.

**Why (measured, production box, 11-06 recorded-day replay).** `subscriptions_143300.json` added 26 SENSEX tokens and none for NIFTY; the writer rebuilt both symbols and the 14:35 cycle took 235.55 s of a 300 s cycle. `SymbolReplay` keeps only its own symbol's tokens (`replay.py:170`), so the NIFTY rebuild produced a state equal to the one it replaced. Your estimate with one symbol rebuilt: about 109 s at 14:35 and 130 s at 15:30 (file size as a stand-in for rebuild time; a measurement is owed from the box).

**Scope line (binding).** Same as the timestamp-width prompt: worktree `C:\wt-tape-live`, branch `tape/live-l0`; **never push to `origin`**; push only `tape/*` to `tape-staging`; add files by explicit path; no network, no S3, no database, no production or retail box; write only under `services/tape_live/`, `tests/`, `docs/tape/` (the git-excluded `_l0_logs/` for logs is fine). **Do not modify anything under `merdian_compute/`, `services/tape_offline/`, `services/tape_scoring/`, `services/tape_runner/`.** Standard library only, Windows-safe. Pre-registration v0.4: no outcomes, no change to any label rule or threshold.

## 0. Housekeeping (print each PASS line)

1. `git status --porcelain` empty; `git log --oneline -3` quoted (commit 276e221 must be there; if it is not, **stop**).
2. Re-read `writer.py` `add_subscriptions`, `_rebuild_all`, `_rebuild_sym`, `add_segment`, `cycle`, `merdian_compute/tape/replay.py` `build_token_map` and `SymbolReplay.__init__`, `cli.py` (where `rebuilds` enters `run_manifest.json`), and the existing `live-equal-offline` guard and generator `tests/tape_live/gen_live.py`.

## 1. Plan (Opus): write `docs/tape/L2_rebuild_scope_plan.md`, then STOP

Decide and justify:

1. **How the per-symbol filtered map is derived** in the writer, using exactly what `SymbolReplay` uses (`replay.py:170`), so "unchanged for this symbol" means "a rebuild would give an identical replay". Quote the lines. Include the case where a token's metadata changes (then that symbol is rebuilt) and where a token is removed.
2. **What `dirty` becomes**: a set of symbols, not a flag. Show how `_rebuild_all` and its two call sites (`add_segment`, start of `cycle`) change; the late-segment trigger must keep rebuilding its own symbol only, and the two triggers must compose (a symbol dirty from both rebuilds once).
3. **The manifest**: `rebuilds` records trigger and symbol per rebuild; confirm the entry stays one per symbol rebuilt and say whether the manifest schema changes (it should not).
4. **Guards and mutants**: a new guard `live-rebuild-scope` in `tests/test_tape_live.py` (the suite stays 42 steps; guards go from 13 to 14; state the numbers you find). Planted cases, each with the expected `rebuilds` list written by hand in the test: (a) a subscription file adds tokens for SENSEX only after segments exist → `rebuilds` = SENSEX only; (b) adds NIFTY only → NIFTY only; (c) adds both → both, once each; (d) a file that changes nothing → none; (e) a file that changes one existing token's metadata → that symbol only; (f) the late-segment trigger and a subscription change in the same cycle for the same symbol → that symbol rebuilt once. In every case the final cycle and event state must still equal the batch run **byte for byte** (this is what shows the skipped rebuild was truly redundant). Mutants (each caught ×5 with a control): M-L-REBUILD-BOTH (rebuild every symbol, as today), M-L-REBUILD-NONE (never rebuild on a map change, so the SENSEX case diverges from batch), M-L-FILTER-FULL-MAP (compare the unfiltered map, so NIFTY is rebuilt for a SENSEX-only change). Show each fail where it should.
5. **The real-day check**: replay 2026-11-06 from `C:\tape_data` before and after the change. Expected: `rebuilds` shrinks from `[NIFTY, SENSEX] at 875` to `[SENSEX] at 875`; `tape_live_cycle.csv`, `tape_live_events.csv`, `tape_live_wall.csv` and `tape_live_label.csv` are **identical** before and after, except the `live_run_id` and `code_sha` columns, which change with the code version (compare with those two columns excluded, and say so). Also run the existing three-day gate `tests/tape_live_equal_offline.py --data C:\tape_data` and report it.
6. Anything this prompt could not settle, with your default.

Write the plan, **STOP**.

## 2. Build (Sonnet), tests first

Add the guard and the three mutants; show the guard FAIL against the unchanged tree (cases a and b fail: the other symbol is rebuilt too); then the change; then `python tests/test_tape_live.py`, `python tests/tape_live_mutants.py --repeat 5`, every other Python step of `run_offline.sh` that runs on Windows, in order, with exit codes (steps that need bash or Linux are reported as not run, with the reason; steps 2, 8, 10 are known to fail identically on the unmodified code on this machine). Update the counts in the `run_offline.sh` comments and labels. Commit by explicit path. Push `tape/live-l0` to `tape-staging` only.

## 3. Evidence to report, then stop

- Housekeeping PASS lines, the plan file, the commit list, and `git diff --stat`; one line confirming nothing outside `services/tape_live/`, `tests/` and `docs/tape/` changed.
- The guard failing before and passing after; mutant results (caught of planned ×5 with controls); the new totals.
- The 11-06 before/after: `rebuilds` before and after, the four sha256 pairs, and the three-day gate lines.
- Per-cycle seconds for the 14:35 cycle before and after **on this machine** (state plainly that it is not the production box).
- Anything not settled, with your proposed default.

Do not build step two, option B or option C, the page, the S3 poller, the Supabase client, or anything that runs during market hours.
