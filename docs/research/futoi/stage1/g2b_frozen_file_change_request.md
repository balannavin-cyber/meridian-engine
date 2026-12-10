# G2b frozen-file change request: `FakeWriteSink.count_today()`

**Approved by operator 2026-11-29.**

## Why this is unavoidable

G2b's real write sink (`services/futoi/live.py:PsqlSink`) has no in-memory `.table` object at all
— there is nothing to call `.count()` on, only a real `SELECT count(*)` query against the database.
`runner.py`'s heartbeat and verdict code (two call sites: `persist()`'s `hb_rows_written` and
`_finalize_verdict`'s `rows_written`) called `sink.table.count()` directly — an interface the FAKE
happens to expose (`FakeWriteSink.table` is a `FakeTable`) but the REAL sink cannot, by
construction (Finding #8, this session's G2b review of `b00e124`). Both call sites are now
`sink.count_today()`, matching `PsqlSink.count_today()`'s real method name. This is the ONE sink
method both the fake and the real sink must provide for `runner.py` to work against either without
a branch on sink type.

**Measured, confirmed before writing this file:** with `runner.py` changed and
`tests/test_futoi_1m.py`/`tests/futoi/fixtures.json` untouched, `( ulimit -v 700000; python3
tests/test_futoi_1m.py )` now reports:

```
FUTOI GUARDS FAIL (12/17)
```

exactly 5 guards fail, all with the identical reason:

```
GUARD futoi-files-first    FAIL  AttributeError: 'FakeWriteSink' object has no attribute 'count_today'
GUARD futoi-errors-dhan    FAIL  AttributeError: 'FakeWriteSink' object has no attribute 'count_today'
GUARD futoi-errors-db      FAIL  AttributeError: 'FakeWriteSink' object has no attribute 'count_today'
GUARD futoi-heartbeat      FAIL  AttributeError: 'FakeWriteSink' object has no attribute 'count_today'
GUARD futoi-restart        FAIL  AttributeError: 'FakeWriteSink' object has no attribute 'count_today'
```

The other 12 guards and `SELFTEST` (22/22) are unaffected. No other change to `runner.py` in this
round touches `sink.table.distinct_ltp(...)` (left exactly as-is; it was not named in the G2b
findings, and the real sink still provides `.table.distinct_ltp(...)` itself via a small
compatibility proxy, so no frozen-file change is needed for it).

## The proposed diff

```diff
--- a/tests/test_futoi_1m.py
+++ b/tests/test_futoi_1m.py
@@ class FakeWriteSink:
     def send(self, script_text, rows=None):
         self.scripts.append(script_text)
         for row in rows or []:
             self.table.insert(row, upsert=True)
+
+    def count_today(self):
+        """Mirrors PsqlSink.count_today() (services/futoi/live.py): the real sink issues an
+        unconditional SELECT count(*), relying on the futoi_w_select RLS policy to scope it to
+        today (plan section 7.5) -- the application text never adds its own WHERE clause. The fake
+        has no RLS, so the equivalent is simply "every row this fake table holds," i.e. exactly
+        what every existing caller of the now-removed sink.table.count() already got."""
+        return self.table.count()
```

Six lines added (one blank, a 4-line docstring, one body line) immediately after `FakeWriteSink.send`
in `tests/test_futoi_1m.py`. `tests/futoi/fixtures.json` is untouched — no fixture needs this
method.

## Does it weaken any assertion?

No. `count_today()`'s body, `self.table.count()` with no arguments, is byte-for-byte the same call
every replaced call site used to make directly (`sink.table.count()`). It is a pure rename at the
call boundary: every guard that previously read `sink.table.count()` through `runner.py` now reads
`sink.count_today()`, which returns the identical value for the identical fake state, in every
existing test scenario, including the one that depends on it NOT filtering by day:
**`ROWS-WRITTEN-FROM-COUNTER`** (`futoi-heartbeat`) pre-seeds a row dated `2026-11-27` into
`sink_rc.table` while running a session for day `2026-11-28`, specifically to prove `rows_written`
counts a row an internal tally "would not know about" — i.e. the test's own intent requires an
**unconditional** count, never day-scoped, which is exactly what `self.table.count()` (no
`trading_day` argument) already returns and what the real `PsqlSink.count_today()` also issues (no
`WHERE trading_day = ...` in its SQL — see `services/futoi/live.py`, relying on RLS the same way).
No guard or fixture anywhere constructs a `FakeTable` holding rows from more than one simulated day
in a way where a day-filtered count would differ from an unconditional one; this diff does not
introduce that distinction, it only renames the access path.

## What is blocked until this lands

`runner.py`'s two call sites (`persist()`, `_finalize_verdict()`) already read `sink.count_today()`.
Until this diff is applied to `tests/test_futoi_1m.py`, the 5 guards named above fail against the
FAKE, and this session's `services/futoi/*.py` changes cannot be committed under the stated gate
("17/17 old suite + selftest 22/22 + the new file all pass"). Everything else in this G2b round
(`services/futoi/live.py`, `cli.py`'s `__main__`/`--check`/`--rss-cap-mb` wiring, the new
`tests/test_futoi_1m_live.py`) does not depend on this change and is reported separately.
