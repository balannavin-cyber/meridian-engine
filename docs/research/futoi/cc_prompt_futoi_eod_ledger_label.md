<!-- pk: lane=futoi; git=meridian-engine:docs/research/futoi/cc_prompt_futoi_eod_ledger_label.md -->
# CC prompt: FOI E4 ledger label (R5-B) + verdict-heartbeat cosmetic (item 8) (10 Dec 2026)

**Why.** Engine ruling R5-B (`claude/futoi/rulings_mr_foi5.md`): a run that writes rows must not be recorded as skipped. On 9 Dec the 17:45, 18:00 and 18:15 E4 runs wrote 3 rows each (BSE published, NSE not yet) and were closed `SKIPPED_NO_INPUT` / "waiting" (`claude/futoi/futoi_h2_apply_and_e4_first_auto_record_2026-12-10.md` §2). The operator ruled (10 Dec ~16:52) that the live writer's cosmetic fault (`rows_expected_so_far` null in the final verdict heartbeat, MR-FOI4 item 8) rides in the same gated change.

**Where.** Production box, tree `~/meridian-foi`, branch `foi/live-ingest` at `6d83013`. Build outside 08:30–15:45 IST Mon–Fri. Deploy is a separate operator step after 20:00 IST (the E4 timer runs 17:15–20:00 from `~/futoi-1m-code`).

**Out of scope.** The re-upsert of an already-loaded exchange on later runs (run_date re-processes both exchanges until both are in). Harmless (idempotent, `loaded_at` kept); not asked by the engine; unchanged here.

## Paste block

```
FOI R5-B + item 8. Two small changes, one gated build. Branch foi/live-ingest, worktree ~/meridian-foi, from HEAD 6d83013. Stop and report if HEAD is not 6d83013 or the tree is not clean for services/ and tests/.

1 E4 ledger label (services/futoi/cli.py, _close_eod_ledger only).
  Today: no refusal + any not_published + rc 0 -> exit_with_reason("SKIPPED_NO_INPUT", notes="waiting"), even when the other exchange was written in this run.
  Change: define "written" = the symbols whose result has status "ok" and write_rc == "sent" (dry-run "skipped" does NOT count).
    a) no refusal, some not_published, rc == 0, written non-empty  -> ledger.complete(notes="partial: <SYM(s) not_published> waiting; wrote <SYM(s) written>")   (exit_reason SUCCESS)
    b) no refusal, some not_published, rc == 0, written empty      -> unchanged: SKIPPED_NO_INPUT, notes "waiting"
    c) no refusal, some not_published, rc != 0 (final-after)       -> unchanged DEPENDENCY_MISSING, error_message "not_published", exit_code rc; add notes "wrote <SYM(s)>" only when written is non-empty
    d) refusals, all-ok, and results None                          -> unchanged
  The ledger still closes exactly once on every path; a ledger exception still never changes rc. No change to eod.py, run_today, run_date, exit codes, the timer or the unit.

2 Verdict-heartbeat cosmetic (services/futoi/runner.py, _finalize_verdict only).
  The final "verdict" heartbeat passes rows_expected_so_far=None. Pass rows_expected_so_far=rows_expected_final(counters) on that one _write_heartbeat call. Nothing else in runner.py changes (not the cycling heartbeat, not the error heartbeats, not compute_verdict).

3 Tests. tests/test_futoi_1m.py and tests/futoi/fixtures.json are FROZEN: do not edit them.
  - New guards in tests/test_futoi_eod.py (ledger) and tests/test_futoi_1m_live.py (heartbeat), red first against 6d83013:
    eod-ledger-partial: BSE ok+sent, NSE not_published, rc 0 -> exit_reason SUCCESS, notes names NIFTY waiting and SENSEX written; ledger closed once.
    eod-ledger-nothing-written: both not_published, rc 0 -> SKIPPED_NO_INPUT "waiting" (unchanged).
    eod-ledger-dryrun: BSE ok+write_rc "skipped", NSE not_published, rc 0 -> SKIPPED_NO_INPUT (a dry run is not a write).
    eod-ledger-final-partial: BSE ok+sent, NSE not_published, rc 2 -> DEPENDENCY_MISSING, exit_code 2, notes names SENSEX written.
    verdict-hb-expected: a clean-day verdict heartbeat has rows_expected_so_far == rows_expected_final(counters) and == rows_written (use the existing clean-day fixture path; 4 contracts x 392 = 1568 in the fixture world).
  - Mutants added to tests/futoi_1m_mutants.py, each must be CAUGHT on its own guard: EOD-WRITING-RUN-AS-SKIPPED (case a reverted), EOD-DRYRUN-COUNTS-AS-WRITE, EOD-FINAL-PARTIAL-AS-SUCCESS, VERDICT-HB-EXPECTED-NONE (the None restored).
  - State the expected mutant total (existing + 4) BEFORE the run; anchors must occur once on LF bytes (0 bad anchors), as in g2f_anchor_check.log.

Rules as before: no .env, credential, DB or network access in tests; nothing in ~/meridian-engine or ~/meridian-cc; never edit .gitignore or sql/; stage by explicit path; every python run under ( ulimit -v 700000; ... ). Use python3 -B. All work finishes before 08:30 IST tomorrow. Do not deploy, do not touch ~/futoi-1m-code, do not run any eod or live command against the network or the database.

Gate (all must hold, else STOP, commit nothing, report):
  red-first log at docs/research/futoi/stage1/r5b_red_first.log showing the 5 new guards FAIL at 6d83013;
  green: test_futoi_1m.py, selftest, test_futoi_1m_live.py, test_futoi_eod.py all PASS (report each summary line);
  mutants: full run, CAUGHT == stated total, 0 survivors, controls PASS, anchor check 0 bad; log at docs/research/futoi/stage1/r5b_mutants_x1.log;
  git diff --stat touches ONLY services/futoi/cli.py, services/futoi/runner.py, tests/test_futoi_eod.py, tests/test_futoi_1m_live.py, tests/futoi_1m_mutants.py, plus the two logs.
If the gate holds: commit by explicit path with message "FOI R5-B: E4 ledger closes SUCCESS (partial) when a run wrote rows; item 8: verdict heartbeat carries rows_expected_so_far", verify each staged path shows "M " or "A " in git status --porcelain before committing, push to origin foi/live-ingest, and report: the new sha, local == origin, the four suite summary lines, the mutant counts, the diff --stat, and the exact before/after of the two changed functions.
```

## After CC reports (operator, box, after 20:00 IST)

Deploy commands are given in chat once the sha is known (git archive into a new tree, swap with `.prev`, `.code_sha`, both services inactive first). First proof: the next evening's E4 ledger (a partial run, if one occurs, closes `SUCCESS` with "partial" notes) and the next verdict heartbeat (`rows_expected_so_far` 2,352).
