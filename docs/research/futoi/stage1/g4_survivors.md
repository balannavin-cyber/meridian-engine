# G4 (x1) survivors — classification, argument before any fix

17 of 164 mutants survived the first G4 round (`g4_mutants_x1.log`: `147/164 caught, 33/33 controls`,
sentinel caught, worktree sha256 unchanged). Below: the defect as plan section 13 / the live
docstring names it, the original mutant exactly as run, and a verdict reached by reading the code
the mutant touches and the guard that was supposed to catch it — never by re-running a candidate fix
and accepting whichever one happens to get caught (that would make the fix the argument, not the
code). Also resolved at the end: the 165-vs-164 count.

---

## 1. OFF-WRITES (`futoi-off`)

Plan: *"OFF-WRITES (sink built without the flag)"*.
Original: `services/futoi/cli.py`, `sink_factory=sink_factory if db_write else None, out=args.out,` →
`sink_factory=sink_factory, out=args.out,`.

**A) MUTANT-UNFAITHFUL.** `cli.py` only passes `sink_factory` through to `runner.run_day(...)`; the
actual gate that *constructs* the sink is inside `runner.py`: `sink = sink_factory() if (db_write and
sink_factory) else None`. Removing the `db_write` condition at the cli.py call site changes nothing,
because `run_day` re-applies its own `db_write and sink_factory` test one level down regardless of
what cli.py passes. The defect has to live at the line that actually gates construction.

Fix: `services/futoi/runner.py`, `    sink = sink_factory() if (db_write and sink_factory) else None\n`
→ `    sink = sink_factory() if sink_factory else None\n`.

## 2. GATE-FAILS-CLOSED (`futoi-gate`)

Plan: *"GATE-FAILS-CLOSED (a genuine error blocks)"*.
Original: `services/futoi/runner.py`, wrapped the `except SystemExit` block with an added
`except Exception: return 0`.

**C) CODE-CANNOT-HAVE-IT.** `core/trading_calendar_gate.py`'s own contract (cited in the plan, rule
18, and in `g_gate`'s docstring) is that fail-open on a genuine error happens *inside*
`assert_trading_day_or_exit` itself: "non-200, exception... all allow the run" — it swallows the
error and returns normally; it never raises on that path. `g_gate`'s test patches
`gate_mod.requests.get` to return a 500 and asserts the writer still calls Dhan — and it does,
*because nothing escapes the gate call at all* in that scenario. An `except Exception:` wrapped
around `_gate_mod.assert_trading_day_or_exit(ledger)` in `runner.py` is therefore dead code for this
test: there is no exception for it to catch. The defect this mutant names — "the writer
mis-interprets a gate error as closed" — would have to live inside `core/trading_calendar_gate.py`
to be reachable, and that file is out of this harness's scope (and off-limits to edit; `core/` is
read from the worktree, read-only, by design).

Moved to N/A (not counted in the 164).

## 3. LOT-INT-OF-TEXT (`futoi-contracts`)

Plan: *"LOT-INT-OF-TEXT (`int('65.0')`)"*.
Original: `services/futoi/contracts.py`, `"lot_size": int(float(r["LOT_SIZE"])),` →
`"lot_size": float(r["LOT_SIZE"]),`.

**A) MUTANT-UNFAITHFUL.** The guard's check is `resolved_row.get("lot_size") != want_lot` where
`want_lot = int(float(raw["LOT_SIZE"]))`. Python's `==`/`!=` compare `int` and `float` by numeric
value (`65.0 == 65` is `True`), so keeping the correct `float()` conversion and only dropping the
outer `int()` produces a value equal to the expected one under `!=` — invisible to this check not
because the check is weak in general, but because `"65.0"` happens to be integral. The mutant's own
name says what to do instead: skip `float()` entirely and call `int()` directly on the text, which
raises `ValueError` on `"65.0"` (a decimal point `int()` cannot parse).

Fix: `"lot_size": int(float(r["LOT_SIZE"])),` → `"lot_size": int(r["LOT_SIZE"]),`.

## 4. COUNT-HARDCODED-3 (`futoi-contracts`)

Plan: grouped in the test's own message with PAD-TO-THREE/LIMIT-ONE: *"X3 %s: resolved %d contracts,
want 3 (COUNT-HARDCODED-3/PAD-TO-THREE/LIMIT-ONE)"*.
Original: pre-sliced `eligible` to `[:3]` immediately after the filter, before `.sort()`.

**A) MUTANT-UNFAITHFUL.** X3's fixture supplies exactly 3 scripmaster rows per symbol, all of which
pass the `>= today_iso` filter — `eligible` already has length 3 before any slicing. Slicing an
already-3-element list to its first 3 elements is a no-op regardless of whether it happens before or
after `.sort()`; nothing about the output changes. To reproduce "a hardcoded top-3 that ignores the
real selection," the slice has to draw from the *wrong* source — the raw, unsorted, unfiltered `rows`
— which the test's own comment confirms differs from `eligible`'s order ("X3's ids are deliberately
NOT monotonic with expiry").

Fix: `for i, r in enumerate(eligible[:3], start=1):` → `for i, r in enumerate(rows[:3], start=1):`.

## 5. CRED-INTO-ENVIRON (`futoi-dhan-creds`)

Plan: *"CRED-INTO-ENVIRON"* — `os.environ` must never gain the key.
Original: `services/futoi/creds.py`, added `_os.environ["DHAN_API_TOKEN"] = token` before the
`return`.

**A) MUTANT-UNFAITHFUL.** The guard's witness is `after - before` where `before`/`after` are
`set(os.environ)` snapshots taken immediately around the call — it only reports a *new* key, not a
present one. If `DHAN_API_TOKEN` already exists anywhere in the ambient process environment (plausible
on a box used for Dhan work, and not something this guard controls), the key is already a member of
`before`, so writing the identical name again produces an empty set difference even though the write
genuinely executed. The mutation is real; the witness just can't see it under that specific key name.

Fix: use a key no real environment would ever define:
`_os.environ["DHAN_API_TOKEN"]` → `_os.environ["FUTOI_LEAKED_TOKEN_MUTANT_XYZ"]`.

## 6. NO-FSYNC (`futoi-files-first`)

Plan: *"NO-FSYNC"* — `os.fsync` must be called during the CSV write.
Original: patched the `fh.flush()` / `os.fsync(fh.fileno())` pair immediately preceding
`def _write_heartbeat` in `runner.py`.

**A) MUTANT-UNFAITHFUL.** That pair belongs to `_atomic_write_json` (used by the heartbeat/counters
writers), not to `_append_csv` (the CSV writer `futoi-files-first` is actually about). The guard
patches the *global* `os.fsync` name and only requires it be called *somewhere* during the run
(`if not fsync_calls: bad.append(...)`), and the real `_append_csv` has its own, separate
`fh.flush(); os.fsync(fh.fileno())` right after its row-writing loop — untouched by my patch, and
still invoked every grid point via the heartbeat write regardless. Two call sites exist; I removed
the wrong one.

Fix: target `_append_csv`'s own fsync, immediately after its `for row in rows: writer.writerow(...)`
loop, not the one near `_write_heartbeat`'s definition.

## 7. CONFLICT-KEY-SYMBOL-TS (`futoi-upsert-only`)

Plan: grouped with CONFLICT-DO-NOTHING in the guard's message: *"missing 'ON CONFLICT ON CONSTRAINT
futures_oi_1m_pk DO UPDATE' (CONFLICT-DO-NOTHING/CONFLICT-KEY-SYMBOL-TS)"*.
Original: `services/futoi/dbwrite.py`, narrowed `non_key_cols`'s exclusion set from
`ddl.CONFLICT_KEY_COLUMNS` to a hardcoded `("symbol", "ts")` (dropping `expiry_date`).

**A) MUTANT-UNFAITHFUL.** The guard's only assertion over this region is a substring check for the
literal `"ON CONFLICT ON CONSTRAINT futures_oi_1m_pk DO UPDATE"` plus the write-verb scan; it never
inspects the `SET` clause's column list. Narrowing `non_key_cols` only changes which columns end up
in `SET col = EXCLUDED.col` — `expiry_date` becomes a harmless extra assignment — and leaves the
`ON CONFLICT ON CONSTRAINT ... DO UPDATE` text, which is what the guard actually reads, completely
untouched. The named defect (the conflict *target* keyed on the wrong columns) has to corrupt that
target text, not the unrelated `SET` list.

Fix: `"ON CONFLICT ON CONSTRAINT %s DO UPDATE SET %s;\n"` → `"ON CONFLICT (symbol, ts) DO UPDATE SET
%s;\n"` — drops the named-constraint text the guard greps for, and matches the mutant's name with an
explicit, wrong column-list target.

## 8. SKIP-TIER-WIDENED (`futoi-errors-db`)

Plan: *"SKIP-TIER-WIDENED (42501 skipped)"*.
Original: `services/futoi/dbwrite.py`, moved `"42501"` out of `STOP_TIER` and set
`SKIP_TIER["42501"] = "rls_refused"`.

**A) MUTANT-UNFAITHFUL.** The guard checks `got = dbwrite.classify_sqlstate(3, ...42501...); if got !=
want_cat: bad.append(...)` where `want_cat` is literally the string `"rls_refused"` (the stop tier's
own category name for that code). `classify_sqlstate_code` consults `SKIP_TIER` before `STOP_TIER`,
so after the move, `"42501"` resolves via `SKIP_TIER`, but I set that entry's *value* to the exact
same string the stop tier would have produced — the guard only compares the returned category
string, never which dict produced it, so a tier change is only observable if the reassigned value
differs from the original.

Fix: `SKIP_TIER["42501"] = "rls_refused"` → `SKIP_TIER["42501"] = "lock"`.

## 9. CHECK-DURING-SESSION (`futoi-latch`)

Plan: *"CHECK-DURING-SESSION (the `--check` refusal removed)"*.
Original: `services/futoi/cli.py`, `check()`'s `if _any_day_heartbeat_alive(out): return 2` → `pass`.

**A) MUTANT-UNFAITHFUL.** `check()` has a second, independent refusal right after the one I removed:
`if dbwrite.read_latch(out) is not None: return 3`. By the point `g_latch` reaches this assertion, it
has already executed "restore a valid latch for the clear tests below" earlier in the same `out`
directory — so a latch is present regardless of my mutation, and `check()` returns `3` (not `0`) via
the *second* clause. The guard only checks `if rc_check == 0: bad.append(...)`; `3 != 0`, so it reads
as a (different, coincidental) refusal and the removed clause's absence never shows.

Fix: replace the whole function body rather than just its first clause, so no later clause can mask
the removal: `check()`'s three lines → `return 0` unconditionally.

## 10. HB-NOT-UPDATED (`futoi-heartbeat`)

Plan: *"HB-NOT-UPDATED"* — heartbeat content must change across grid points.
Original: `services/futoi/runner.py`, froze `"grid_point"` and `"updated_utc"` in
`_write_heartbeat`'s payload to constants.

**A) MUTANT-UNFAITHFUL.** The guard's check is holistic — `len(set(hb_snapshots)) < 2` over the whole
JSON text — not specific to `grid_point`. In this guard's own scenario (no `sink_factory`/`db_write`,
so `rows_written`/`reason`/`write_state` all stay constant throughout), the payload's `attempted_n`
and `no_response_n` keys are the fields that actually grow every grid point (`len(attempted)`,
`len(no_response)`); I froze two unrelated-to-those fields and left the two that genuinely vary
untouched, so the overall JSON still differs across snapshots and the check still passes.

Fix: also freeze `attempted_n`/`no_response_n` to constants in the same payload dict, so the entire
written JSON becomes identical across every grid point of this specific test.

## 11. STOP-CLAUSE-MEMORY-ONLY (`futoi-heartbeat`)

Plan: *"STOP-CLAUSE-MEMORY-ONLY (clause 3 reads the in-memory flag instead of the files)"*, witnessed
by X25.
Original: `services/futoi/runner.py`, `_finalize_verdict`'s `latch_present = dbwrite.read_latch(out)
is not None` → `latch_present = False`.

**A) MUTANT-UNFAITHFUL.** X25's restarted process (`dhan_x25b`, a fresh `run_day` call with
`resume_from="09:19"`) never reaches `_finalize_verdict` at all for this assertion — the actual check
the test makes is "zero Dhan calls," and the gate that would stop a restarted process from calling
Dhan is the one at the *top* of `run_day`: `if dbwrite.read_latch(out) is not None: return 4`, which
runs before contracts are even resolved, long before `_finalize_verdict` could ever be reached.
Patching a local variable inside a function that this code path never executes cannot be observed by
any assertion.

Fix: target the top-of-`run_day` latch check instead: `if dbwrite.read_latch(out) is not None:\n
return 4\n` → `if False:\n        return 4\n`.

## 12. DISTINCT-LTP-FROM-TALLY (`futoi-heartbeat`, G1-frozen)

Plan: *"DISTINCT-LTP-FROM-TALLY (clause 6 counts what the writer sent)"*, witnessed by X15 extended.
Original: `services/futoi/runner.py`, `_finalize_verdict`'s sink branch hardcoded
`distinct_ltp = {sym: 1 for sym, n in contracts_resolved.items() if n > 0}`.

**B) GUARD-WEAK.** `_finalize_verdict` is reached from exactly two places: the `exhausted_already`
orphan path, and the end of `_run_grid`'s loop *only when* `now_max_idx >= G - 1` (the grid is fully
attempted, `G=377`). The test's call is `runner.run_day(..., max_grid_points=1, db_write=True)` on a
fresh day with no `resume_from` — after one grid point, `now_max_idx` is nowhere near `376`, so the
function returns `0` directly without ever calling `_finalize_verdict`. `heartbeat.json`'s `reason`
key is only ever set from the per-grid-point `persist()` path (which never computes `ltp_frozen`) or
from `_finalize_verdict` itself (never reached). No mutation anywhere inside `_finalize_verdict` can
be observed by this specific call shape — the check is structurally vacuous as written, independent
of what the production code does.

Change request (frozen file — `tests/test_futoi_1m.py`, `g_heartbeat`), for operator approval:

```diff
@@ in g_heartbeat, the DISTINCT-LTP-FROM-TALLY block @@
-        dhan_dl = FakeDhanTransport([{"http_status": 200, "body": json.dumps(x1_repeat)}])
-        with tmp_out_dir() as out_dl:
-            rc_dl = runner.run_day("2026-11-28", dhan=dhan_dl, sink_factory=lambda: sink_dl, out=out_dl,
-                                    clock="sim", max_grid_points=1, db_write=True)
-            hb_dl_path = os.path.join(out_dl, "2026-11-28", "heartbeat.json")
+        dhan_dl = FakeDhanTransport([{"http_status": 200, "body": json.dumps(x1_repeat)}])
+        with tmp_out_dir() as out_dl:
+            runner.run_day("2026-11-28", dhan=dhan_dl, sink_factory=lambda: sink_dl, out=out_dl,
+                            clock="sim", max_grid_points=1, db_write=True)
+            # force the day exhausted so this run reaches _finalize_verdict (plan section 10.1's
+            # orphan path), the only place distinct_ltp is ever computed.
+            day_dir_dl = os.path.join(out_dl, "2026-11-28")
+            counters_dl_path = os.path.join(day_dir_dl, "counters.json")
+            with open(counters_dl_path, encoding="utf-8") as fh:
+                counters_dl = json.load(fh)
+            full = "%095x" % ((1 << G_GRID_POINTS) - 1)
+            counters_dl["instances"][0]["attempted"] = full
+            with open(counters_dl_path, "w", encoding="utf-8") as fh:
+                fh.write(json.dumps(counters_dl))
+            rc_dl = runner.run_day("2026-11-28", dhan=FakeDhanTransport([]), sink_factory=lambda: sink_dl,
+                                    out=out_dl, clock="sim", db_write=True)
+            hb_dl_path = os.path.join(out_dl, "2026-11-28", "heartbeat.json")
```

Shown to be non-vacuous against the corrected flow: a second `run_day` call on an all-attempted
counters file takes the `exhausted_already` branch, which (per G2c item M, already in the code)
constructs the real sink and calls `_finalize_verdict(..., sink=orphan_sink)` with zero further Dhan
calls — exactly the path the mutant above can corrupt.

## 13. CARRY-REPEATS (`futoi-heartbeat`, G1-frozen)

Plan: *"CARRY-REPEATS (the marker not written, or written before the read-back)"*, witnessed by X22
("an already-carried day... reported AGAIN").
Original: `services/futoi/runner.py`, `scan_carry_forward`'s marking step (`data["verdict_carried"] =
True; ...; _atomic_write_json(...)`) → `pass`.

**B) GUARD-WEAK.** The guard calls `runner.scan_carry_forward(out, "2026-12-15", ...)` exactly **once**
and checks that `"2026-12-13"` (pre-marked `verdict_carried: true` by the *fixture itself*, before any
code runs) is excluded, and that `"2026-12-14"` (genuinely unverdicted) is included. Both of those
facts are already true on the very first call and are determined entirely by the *input* file
contents, not by whether `scan_carry_forward` successfully writes the marker *afterward*. The mutant
only prevents `"2026-12-14"`'s marker from being written after it is reported — a defect that is, by
construction, invisible to a test that never scans a second time to see if `"2026-12-14"` comes back.
The plan's own text for this mutant ("the mutant reports it a second time") already says the witness
needs a second scan; the guard body doesn't have one.

Change request (frozen file — `tests/test_futoi_1m.py`, `g_heartbeat`'s X22 block), for operator
approval: add, immediately after the existing `reported`/`reported_days` assertions —

```diff
+        reported_again = runner.scan_carry_forward(out, "2026-12-15", lookback_days=30, max_reported=10)
+        if "2026-12-14" in {r["day"] for r in reported_again}:
+            bad.append("2026-12-14 was reported a SECOND time after already being carried (CARRY-REPEATS)")
```

## 14. MODEL-FROM-FILES (`futoi-restart`, G1-frozen)

Plan: *"MODEL-FROM-FILES"* — the restarted model must equal the fake table, not a file re-derivation.
Original: `services/futoi/runner.py`, `_append_csv` skipped the CSV write for the restart's first
grid point (`idx == start_idx`).

**B) GUARD-WEAK.** `runner.model_matches_table(out, "2026-11-28", sink.table)` is called **after** the
`with tmp_out_dir() as out:` block that created `out` has already exited and deleted the directory.
`model_matches_table`'s own first lines are `if not os.path.isdir(day_dir) or not os.path.isfile(
csv_path): return True` — its docstring says exactly why: "If the day's directory no longer exists...
there is nothing left to contradict `table`." So this assertion returns `True` unconditionally, for
every run, regardless of anything any mutant does to `_append_csv`, `_send_rows`, or any restart
logic — it is vacuous by construction, not by my specific mutation.

Change request (frozen file — `tests/test_futoi_1m.py`, `g_restart`), for operator approval: move the
`model_matches_table` call to inside the `with tmp_out_dir() as out:` block, immediately after the
second `run_day` call that currently precedes the block's closing dedent, so the directory still
exists when the comparison runs.

## 15. CLOCK-ACCUMULATES (`live-clock`, not G1-frozen)

Plan: *"CLOCK-ACCUMULATES (an accumulating implementation would compute the next delta relative to
where the PREVIOUS wait left off)"*.
Original: `services/futoi/live.py`, `RealClock.wait_until` lazily cached `self._last_target =
self._now()` on first use and computed delta from that cache instead of fresh `self._now()`.

**B) GUARD-WEAK.** The mutant is faithful: `self._last_target`, lazily seeded from `self._now()` on
first use and then reused for every later call, genuinely implements "compute the next delta relative
to where the previous wait left off" — the defect the plan names. But `g_live_clock` calls
`fake_clock.wait_until(day_iso, "09:16")` exactly **once**, on a freshly constructed `RealClock`. On a
first-and-only call, the lazy cache initializes to `self._now()` = `late_now`, which is identical to
what a correct, non-accumulating implementation computes directly from `self._now()` — not because
this particular mutant is worded wrong, but because an accumulation defect can only diverge from the
correct answer on a **second or later** call relative to a prior one, and there is no prior call for
*any* accumulating implementation to diverge from here. The guard's single-call shape cannot observe
this class of defect at all, faithfully constructed or not.

**RULED (operator): approved as a guard strengthening.** This file is not G1-frozen (G2b/c/d; one
line already changed this session with operator approval for `live-entry`), so the fix is a direct
guard edit, not a change request. Strengthen `g_live_clock` to make **two** sequential `wait_until`
calls on the same clock instance (e.g. `"09:15"` then `"09:16"`), checking the second delta is
`target_for("09:16") - now()` and NOT `target_for("09:15") - now() + 60s` or any function of the
first call's own target. Red-first required before committing: the strengthened guard must FAIL
against the original (unmodified) mutant above, and PASS against the clean copy. Not yet implemented.

## 16. LIVE-PW-IN-ARGV (`live-sink`)

Plan (renamed this session to avoid the G1 `PW-IN-ARGV` clash): *the real counterpart of
`futoi-confined`'s `PW-IN-ARGV`, for the real sink*.
Original: `services/futoi/live.py`, `PsqlSink.send`'s `argv = dbwrite.write_argv(self._parts)` →
`+ [self._parts.get("PGPASSWORD", "")]`.

**B) GUARD-WEAK — RULED (operator), overriding my own first pass.** I had classified this A and
proposed re-targeting the mutant onto `_query_scalar`. Operator rejected that: the mutant on `send()`
is faithful (it does put the password in `send()`'s own argv) and correctly named — the guard is what's
narrow. `g_live_sink`'s witness is `argv, child_env = captured[-1]`, the **last** of potentially
several captured `_run_psql` calls (`send()` first, then `count_today()`→`_query_scalar` second, each
building its own argv independently). Checking only the last call structurally cannot see a leak in
any *earlier* call — not specific to `send()` vs. `_query_scalar`; the same blind spot would hide a
leak in whichever call site isn't last. Narrowing the mutant to whichever site the guard happens to
look at would fix this one case while leaving the general gap in place.

Fix (approved direction, not yet implemented): strengthen `g_live_sink` to check the secret against
**every** entry in `captured`, not just `captured[-1]` — `if any(secret in str(a) for c in captured
for a in c[0])` in place of indexing the last one. Red-first required: the strengthened guard must
FAIL against the original `send()`-argv mutant, and PASS against the clean copy, before committing.

## 17. HARDCODED-SECRET (`live-no-secrets`)

Plan: *"HARDCODED-SECRET: a literal credential value written into the source"*.
Original: `services/futoi/live.py`, added `_DEBUG_TOKEN = "access-token: abcd-1234-hardcoded-secret"`.

**B) GUARD-WEAK — RULED (operator), overriding my own first pass.** I had classified this A and
proposed reshaping the mutant into one string containing both a quoted key and a quoted value, to
fit the existing regex. Operator rejected that: the real, dangerous shape this guard needs to catch
is `headers={"access-token": "abcd-1234"}` — a genuine Python dict literal, where the key
`"access-token"` and the value `"abcd-1234"` are **two separate string constant AST nodes**, each
individually unremarkable (a header name; an opaque short string), and the leak only exists in their
*juxtaposition* in the source text. `g_live_no_secrets` currently calls `_source_constants(tree)` and
regexes each returned constant **in isolation** — so it can never see this two-constant shape no
matter what single string literal a mutant plants, because the check never looks at the raw text
connecting two adjacent constants at all. My original mutant (one constant, no embedded quotes) was
one way to miss this; a mutant shaped as `_DEBUG_HEADERS = {"access-token": "abcd-1234-leaked"}`
(two constants) would be missed for the *structural* reason above regardless of quoting.

Fix (approved direction, not yet implemented): `g_live_no_secrets` must scan the **raw source text**
of `services/futoi/*.py` (not per-constant) for the two-constant shape, and its own `planted_positive`
corpus must include a case shaped exactly like `headers={"access-token": "abcd-1234"}` (two separate
string literals) alongside the existing single-constant case. Red-first required: the strengthened
guard must FAIL against a planted `_DEBUG_HEADERS = {"access-token": "abcd-1234-leaked"}`-shaped
mutant in `live.py`, and PASS against the clean copy, before committing.

---

## The missing mutant: 165 (139+26) pre-registered vs. 164 anchored

Absent: **COUNT-ONLY-COMPARE** (`futoi-files-first`, named 6th under that guard's docstring:
`DB-BEFORE-FILE, NO-FSYNC, FILE-PER-RUN, COUNT-ONLY-COMPARE, HEADER-DRIFT, ONE-ROW-DROPPED`).

**C) CODE-CANNOT-HAVE-IT.** COUNT-ONLY-COMPARE names a property of a *weaker guard* ("a count-only
comparison passes when two rows are swapped"), not a defect in any `services/futoi/*.py` file. The
guard's own comment says so directly: *"this is a SET comparison, never reducible to a count: see
_futoi_selftest's 'count-only vs set' case for a concrete swapped-row demonstration that a length-only
version of this same line would MISS (COUNT-ONLY-COMPARE)"* (`tests/test_futoi_1m.py`, inside
`g_files_first`). There is no line in `services/futoi/runner.py` that performs "a count-only
comparison" — the comparison logic that would need to be count-only or set-based lives entirely in
the TEST file's own assertion, which this harness is not permitted to touch (and which already has a
working demonstration via `_futoi_selftest`'s dedicated case, exercised every time `python3
tests/test_futoi_1m.py` runs). There is no `old`/`new` patch to production code that expresses "the
guard now compares by count instead of by set," because the guard decides how it compares, not the
code under test.

**139 (pre-registered G1-in-harness) − 1 (COUNT-ONLY-COMPARE, moved to N/A here) = 138. 138 + 26 live
= 164 — matching ANCHORS exactly.** No mutant is missing; one was already, correctly, never written,
and this is the first time that arithmetic was shown rather than asserted.

---

## Summary — final rulings (operator-approved, recorded here from `claude/futoi/g4_survivor_rulings_2026-11-30.md`)

| # | Name | Final verdict | Disposition |
|---|---|---|---|
| 1 | OFF-WRITES | A — accepted, TWO-GATE construction | `cli.py`'s `sink_factory if db_write else None` and `runner.py`'s own `if (db_write and sink_factory)` are independent, redundant checks of the same condition; removing either alone leaves the other intact (measured: both single-gate variants MISS, in isolation and under `-j 2`). Mutant is now a two-file, two-substitution patch (`OFF-WRITES`'s target is a list of `(path, old, new)` triples; both anchors exact-once). Applied, caught. |
| 2 | GATE-FAILS-CLOSED | C | N/A — defect lives in `core/`, out of scope. Mutant removed from harness. |
| 3 | LOT-INT-OF-TEXT | A — accepted | `contracts.py`: `int(r["LOT_SIZE"])` (drop `float()` entirely). Applied. |
| 4 | COUNT-HARDCODED-3 | A — accepted (rows[:3] construction REJECTED) | `contracts.py`: force `resolved` to length 3 with a data-independent placeholder row at `out[symbol] = resolved`, not `rows[:3]`. Caught on X4 (2 eligible/symbol) without any guard change. Applied. |
| 5 | CRED-INTO-ENVIRON | B — ORIGINAL mutant kept, guard strengthened | `creds.py` mutant unchanged (`_os.environ["DHAN_API_TOKEN"] = token`). Guard (`g_dhan_creds`) now diffs `dict(os.environ)` before/after by key AND value, not just the key set. Applied, red-first confirmed. |
| 6 | NO-FSYNC | B — re-targeted to `_append_csv`, pre-registered as a change request | `runner.py` mutant re-targeted to `_append_csv`'s own `os.fsync`. Guard (`g_files_first`) now resolves the fsync'd fd via `/proc/self/fd` and requires it name `futoi_rows.csv` specifically (distinguishing it from `_atomic_write_json`'s own fsync, which fires every grid point regardless). Applied, red-first confirmed. |
| 7 | CONFLICT-KEY-SYMBOL-TS | A — accepted | `dbwrite.py`: `"ON CONFLICT (symbol, ts) DO UPDATE SET %s;\n"` (corrupts the named-constraint target text itself). Applied. |
| 8 | SKIP-TIER-WIDENED | B — ORIGINAL mutant kept, guard strengthened | `dbwrite.py` mutant unchanged (`SKIP_TIER["42501"] = "rls_refused"`). Guard (`g_errors_db`) now runs a single 42501 send and asserts the cross-day latch is written on the FIRST occurrence (STOP-tier behaviour), not just the classifier's returned string. Applied, red-first confirmed. |
| 9 | CHECK-DURING-SESSION | B — ORIGINAL mutant kept, guard strengthened | `cli.py` mutant unchanged. Guard (`g_latch`) now runs `--check` against a FRESH out-dir holding only a live heartbeat (no latch) and asserts `rc_check == 2` exactly, instead of the shared `out` dir (which already carries a restored latch for the clear tests, so a bare `!= 0` could pass via the latch clause alone). Applied, red-first confirmed. |
| 10 | HB-NOT-UPDATED | A — accepted, construction changed | `runner.py`: `persist()` writes the heartbeat only at the first grid point (`if not getattr(persist, "_called", False): ...`), not the earlier two-field freeze (which left `attempted_n`/`no_response_n` still varying, so the overall JSON still differed across snapshots). Applied. |
| 11 | STOP-CLAUSE-MEMORY-ONLY | B — ORIGINAL mutant kept, guard strengthened | `runner.py` mutant unchanged (`_finalize_verdict`'s `latch_present = False`). Guard (`g_heartbeat`) now drives X25 through `_finalize_verdict` DIRECTLY — cold, no prior process, no in-memory state at all — against a counters file with a fully-attempted grid and an ON-DISK latch, since `run_day`'s own top-of-function latch check intercepts the original restart-based X25 case before `_finalize_verdict` is ever reached. Applied, red-first confirmed. |
| 12 | DISTINCT-LTP-FROM-TALLY | **OPEN — time-boxed, deferred** | Reverted to the 988969e guard text; mutant kept in the harness but added to `SKIP` with reason "OPEN/deferred — futoi-heartbeat's X15 case never reaches `_finalize_verdict` (one grid point of 377); see g4_survivors.md row 12." The guard-fix path (driving the day to exhaustion via a direct `_finalize_verdict` call with `C = sink.table.count()`) was built and got clause 1 to pass, but ran out of time budget before a clean, fully-verified construction landed by the 07:15 IST cutoff. Deferred to the first post-live gate; the writer's clause 6 reading the table (not a tally) is independently proven today by `live-distinct-ltp`, which asserts the real sink issues a genuine `count(DISTINCT ltp)` query. |
| 13 | CARRY-REPEATS | B — approved | `runner.py` mutant unchanged. Guard (`g_heartbeat`) now scans `scan_carry_forward` a SECOND time with the same `(out, today_iso)` and asserts `2026-12-14` (reported on the first scan) is NOT reported again. Applied, red-first confirmed. |
| 14 | MODEL-FROM-FILES | B — approved | `runner.py` mutant unchanged. Guard (`g_restart`) now calls `model_matches_table` INSIDE the `with tmp_out_dir() as out:` block (it was being called after the directory was already deleted, where the function's own fail-open for a missing directory made it vacuous for every run). Applied, red-first confirmed. |
| 15 | CLOCK-ACCUMULATES | B — approved | `test_futoi_1m_live.py` (not G1-frozen). Guard (`g_live_clock`) now makes two sequential `wait_until` calls on one instance and asserts the second delta is computed from the current `now()`, not 60s relative to the first call's own target. Applied, red-first confirmed. |
| 16 | LIVE-PW-IN-ARGV | B — ruled, overriding my proposed A | `test_futoi_1m_live.py`. Guard (`g_live_sink`) now checks the secret against EVERY captured `_run_psql` call's argv, not just `captured[-1]` (which was always `_query_scalar`'s call, never `send()`'s). Mutant stays on `send()`. Applied, red-first confirmed. |
| 17 | HARDCODED-SECRET | B — ruled, overriding my proposed A | `test_futoi_1m_live.py`. Guard (`g_live_no_secrets`) now additionally scans the RAW source text for a quoted-key/quoted-value pair (`_SECRET_PAIR_RE`), catching the two-separate-constant dict-literal shape a per-constant scan structurally cannot see. Mutant changed to that shape (`_DEBUG_HEADERS = {"access-token": "abcd-1234-leaked-secret"}`). Applied, red-first confirmed. |
| — | COUNT-ONLY-COMPARE (the 165th) | C — accepted | N/A — already proven by `_futoi_selftest`. |

**Disposition count:** 5 pure mutant-table corrections (A: 1, 3, 4, 7, 10), 2 N/A (C: 2, and
COUNT-ONLY-COMPARE), 1 time-boxed OPEN/deferred (12, excluded from this G4 via `SKIP`), and 9 guard
strengthenings (B: 5, 6, 8, 9, 11, 13, 14 against the frozen `test_futoi_1m.py` — all applied as
their own minimal diff — plus 15, 16, 17 against the non-frozen `test_futoi_1m_live.py`). All B and
A fixes are applied; `python3 tests/test_futoi_1m.py` reads `FUTOI GUARDS PASS (17/17)` and `python3
tests/test_futoi_1m_live.py` reads `FUTOI LIVE GUARDS PASS (18/18)` on the corrected tree, confirmed
before re-running the mutant harness.

---

## G2e round: SKIP-TIER-WIDENED re-survived after hotfix 2, re-targeted

G2e (2026-11-30, after the two live hotfixes) added `services/futoi/dbwrite.py`'s
`SKIP_CATEGORIES = frozenset(SKIP_TIER.values()) | {"connect"}` (hotfix 2, commit `ce237d9`) and
re-pointed `runner.py`'s tier check at it. The existing `SKIP-TIER-WIDENED` mutant (which edits
`STOP_TIER`'s definition, further down the file, to drop `"42501"` and then runs
`SKIP_TIER["42501"] = "rls_refused"` as a trailing statement) survived the next full G4 run.

**A) MUTANT-UNFAITHFUL, caused by the hotfix itself.** `SKIP_CATEGORIES` is computed ONCE, as a
`frozenset`, immediately after `SKIP_TIER`'s own definition — which is BEFORE `STOP_TIER` (and
this mutant's edit, which lives on `STOP_TIER`'s line) is even reached in file order. Mutating the
`SKIP_TIER` dict afterward cannot retroactively change an already-built, immutable `frozenset`
snapshot, so the mutant's real-world effect on `SKIP_CATEGORIES` — the only thing `runner.py` now
reads — is nothing at all. The mutant was faithful to the file as it stood before hotfix 2; hotfix
2 changed the code underneath it without the mutant being re-examined against the new control flow.

Fix: re-target directly onto the `SKIP_CATEGORIES` literal itself, keeping `42501` in `STOP_TIER`
unchanged: `SKIP_CATEGORIES = frozenset(SKIP_TIER.values()) | {"connect"}` →
`frozenset(SKIP_TIER.values()) | {"connect", "rls_refused"}`. This reproduces the named defect (a
single `42501`/`rls_refused` failure treated as skip-tier) through the actual code path the guard
exercises. The guard itself needed no change — it already drove a single `42501` through `run_day`
and asserted the cross-day latch; it was always capable of catching this, the mutant just stopped
reaching it.

**Lesson, stated because it will recur:** any mutant that edits a NAME a later top-level statement
(`frozenset(...)`, a tuple, any value computed once from a mutable source) has already consumed
must be re-verified whenever that later statement is added or moved — a correct mutant against
yesterday's control flow can become a silent no-op against today's without any error, warning, or
anchor-check failure (the anchor still matches the text; the text just no longer has the effect it
used to).
