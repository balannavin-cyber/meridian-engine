<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/stage1/cc_prompt_futoi_g3_g6a.md -->
# CC prompt: FOI3 G3 → G6a (written 29 Nov 2026, for use after the G2d push)

## Lane notes

- **Mutant count.** The plan §13 count was 143 (on 17 guards). G2b, G2c and G2d add live guards and
  their mutants, about 24 more, so the run is roughly **167 mutants**, plus a control for each of the
  ~17 + 18 guards.
- **The time budget, measured 29 Nov.** The full old suite takes 88 s. Per guard: `futoi-unchanged`
  19.5 s, `futoi-gate` 5.4 s, `futoi-restart` 3.3 s, `futoi-session` 2.7 s; every other guard is under
  0.3 s. The live file takes 1.9 s in total. Guard logic for one round of every mutant comes to about
  3 min. The harness has to keep its overhead per mutant around 1 s, or G7 (×5) will not fit tonight.
- **No harness exists yet.** `tests/futoi_1m_mutants.py` is named in the test file's selftest, but has
  not been written.

## Paste block

```
G3 to G6a. Start only after G2d is pushed. Gates in order; stop and report at any failure.

0. Plan addendum first, docs/research/futoi/stage1/plan_addendum_g2bcd.md. List every guard and mutant added in G2b, G2c and G2d (name, guard, the one-line "why it catches"), the new totals (guards, mutants, controls), and the changed gate pass lines for G3/G4/G7. The plan body is not edited; the addendum supersedes §12/§13/§15 counts and §19's per-run estimate (measured: g2_guard_timing.md).

1. Harness: tests/futoi_1m_mutants.py (a NEW file; the frozen test files stay frozen).
   - Mutants: one table, each row (name, target file, exact old text, new text, guard name(s)). It covers every mutant in plan §13 plus the addendum. Targets are services/futoi/*.py and docs/futoi/futoi-1m.service.template (e.g. VERDICT-EXIT-RESTARTS), and nothing else.
   - --anchor-check (G3): every old text occurs EXACTLY once in its target; every named guard exists in GUARDS or the live file's guard list; no mutant name repeats. Print "ANCHORS <n_mutants> / <n_guards> / <n_bad> bad" and exit non-zero if n_bad > 0.
   - A run (G4): for each mutant, build an isolated copy, apply the one substitution, then run ONLY its named guard(s) in a fresh `python3` subprocess under ulimit -v 700000, with a timeout of 120 s per mutant. CAUGHT means at least one named guard returns FAIL; record that guard's message. A timeout or crash counts as caught, but list those separately. Then one control per guard on an unmutated copy: every control must PASS. Never mutate the worktree itself.
   - Keep overhead per mutant low. Do not copy the repo per mutant: copy services/futoi/ and docs/futoi/ into a per-mutant temp root, and make that root importable ahead of the worktree, so that `services.futoi` resolves to the mutated copy while core/, tests/ and the rest come from the worktree read-only. Prove isolation with one sentinel mutant (a deliberate syntax error) that must be CAUGHT, while the worktree's services/futoi stays byte-identical (sha256 before and after, printed). Guards that read repo files by path (futoi-unchanged, futoi-monitor-gap, futoi-confined's source scan) must scan the MUTATED copy when the mutant targets their files: show how, or name any mutant whose guard cannot see the copy as UNSEEABLE and stop.
   - --repeat N (for G7, run by the operator): N full rounds; every mutant must be caught in every round and every control must pass in every round. Print "MUTANTS PASS (<c>/<n> caught x<N>, <k> skipped (<names>), <g>/<g> controls x<N>)". A skip is allowed only for the plan's Python-3.10 NUL case; name it.
   - -j 2 is allowed (the box has 2 vCPU), outside 08:30-15:40 IST on weekdays only. Default -j 1.
   - Write per-mutant results (name, guard, caught?, seconds, message head) to docs/research/futoi/stage1/g4_mutants_x1.tsv.

2. G3: run --anchor-check and save the output to docs/research/futoi/stage1/g3_anchor_check.log.

3. G4: one round, -j 2, under ( ulimit -v 700000; /usr/bin/time -v python3 tests/futoi_1m_mutants.py -j 2 ). Save to g4_mutants_x1.log, with wall time and peak RSS. Any SURVIVOR (a mutant not caught): stop and report it with the guard's output, and a proposal that is either a code fix or a new assertion in the live file. Never weaken or remove a mutant to get a pass. A guard in the frozen file that needs strengthening goes through the change-request route.

4. G5, the LF export: `git -c core.autocrlf=false archive <HEAD sha>` into a clean temp dir. Re-run the old suite, the live file and G4 (-j 2) there; the results must be identical. Record CODE_SHA = sha256 over the sorted (path, sha256) list of services/futoi/*.py, tests/test_futoi_1m.py, tests/test_futoi_1m_live.py and tests/futoi_1m_mutants.py at HEAD, together with the method. Save to g5_lf_export.log.

5. G6, the replay: a whole simulated day of 377 grid points, clock sim, db-write against the fake table. Each grid point gets the recorded Stage 0a quote response (docs/research/futoi/stage0/sample_response_fields.json), re-dated, with the contract set from X4's shape: 2 contracts per symbol, lots 65/65 and 20/25. Report rows in the CSV, rows in the fake table and rows_expected_final: all three equal and stated (expected 377 x 4 = 1508, computed, not assumed). Run it under ( ulimit -v 700000; /usr/bin/time -v ... ) and report Maximum resident set size. Save to g6_replay.log.

6. G6a: set the two memory numbers from G6's measured peak P (in MB): MemoryMax = max(2 x P, 256) MB, and --rss-cap-mb = ceil(1.5 x P). Write both into docs/futoi/futoi-1m.service.template, replacing SET-AT-G6A, each with a comment showing the arithmetic on P. Re-run --anchor-check afterwards, in case a template mutant's anchor moved.

Then commit by explicit path (the harness, the addendum, the logs, the tsv, the template) with message "FOI3 G3-G6a: mutant harness, anchors <n>/<g>/0, mutants x1 <c>/<n>, LF export identical, replay 1508/1508/1508 peak <P> MB, MemoryMax/rss-cap set", push, and report the sha plus the exact G7 command for the operator.

Rules: frozen files frozen; every python run under ulimit -v 700000; no network, DB, Dhan or .env access; nothing in ~/meridian-engine or ~/meridian-cc; stage by explicit path, no sql/, no .gitignore.
```
