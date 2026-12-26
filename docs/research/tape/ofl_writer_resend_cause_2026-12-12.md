<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/ofl_writer_resend_cause_2026-12-12.md -->
# OFL to Engine: writer re-sends (hub K7 / H15), cause from the code

Sat 2026-12-12 ~07:40 IST. Answers item 3 of `claude/engine_to_ofl_instructions_2026-12-12.md` (due Tue 15 Dec). Basis: read-only code read by CC at `9d3b224` (git show / git grep only; no data file, no database; nothing written). **No code change proposed or made.**

## Answer

**The keys that vanish are event keys, not cycle keys:** `(symbol, expiry, strike, leg, kind, ts_ist, side)` of `tape_live_events`, at or near the newest grid point, in practice `CONC` and `THIN`. **The re-sent rows are duplicates by content**: only `live_run_id` and `as_of` differ.

## How it happens (file:line at `9d3b224`)

1. **Every cycle recomputes the whole day.** `writer.cycle` takes a provisional `finish()` of a copy of each symbol's replay (writer.py:325; replay.py:324), rebuilds all cycle rows and all event candidates (`cycle.build_cycle`, `events.candidates`, writer.py:326-327), and keeps events stamped up to and including the current grid point T (writer.py:332).
2. **Events at T rest on data not final at cycle T.** A `CONC` at T uses bin T (minutes T-5..T-1) and takes its `side` from that bin's buy vs sell (events.py:51-52); a `THIN` stamped T uses the end-of-minute depth of minute T-1 (events.py:113). Packets for those minutes arriving in a later segment change the condition or the side. A late packet does not cause a rebuild; only a segment sorting earlier than the last one fed does (writer.py:232-233). The plan names the case (L2_live_runner_plan.md:116-117).
3. **The key includes `side`, and events fire on onset only** (events.py:55-57, :88-89). So a changed bin removes the event's key, or moves or removes that strike-leg's next event.
4. **The drop check bumps the epoch.** Ruling Q-1, writer.py:338-340: any key of the symbol in the previous `state_c` / `state_e` missing from the new set, with no rebuild this cycle, gives `_bump(sym, "drop", tm)`. The bump changes only `epoch[sym]` and appends an `epoch_log` entry (:266-269).
5. **The whole symbol is re-sent.** `_db_cycle` re-sends a row when its data changed **or** its stored `live_run_id` differs from the symbol's current id (:375). After a bump every cycle, event and wall row of that symbol differs in id, so all are re-sent with the bump cycle's `as_of`; rows with unchanged data are counted as `reemit[sym]` (:378-379) and written into the bump's `epoch_log` entry as `reemit_rows` (:388-390). The upsert is `ON CONFLICT … DO UPDATE` (dbwrite.py:78), so each re-send overwrites the same database row. The vanished key gets a file-only `D` line; no `DELETE` is issued; the old row is hidden by `newest_epoch_view` (ddl :61-84).

**Why cycle keys cannot vanish:** `build_cycle` emits every T from `first_T` to 15:30, zero-filled (cycle.py:103, :128-129); the set of strike-legs changes only through the token map, which is a rebuild (`late_segment` / `subscriptions`), not a `drop`. `live_run_id` is in no key (cycle PK `symbol, trading_day, instrument_token, ts_ist`, tape_schema.py:60; events unique key `symbol, trading_day, expiry, strike, leg, kind, ts_ist, side`, :70).

## Not settled by the code

- **Example key.** The `epoch_log` entry does not record which key vanished; its fields are `symbol, trigger, at, n, id, reemit_rows` (writer.py:268-269; written by cli.py:227 into `run_manifest.json`). The vanished keys are the `D,` event lines in the live text output at the bump's `at` minute. One example needs one read of a day's live output on the production box, outside market hours. Proposed day: **SENSEX 11 Dec** (free index-day; NIFTY 11 Dec is reserved, so NIFTY rows are not read). The engine enters the Q1-R register line before it is run if it wants one; command on request.
- **Why SENSEX bumps 17-22 times a day and NIFTY 0-6.** Not visible in code. The plan's late-packet rate (0.067 %) looks too low for 17-22 bumps a day; a likelier reading is that bin T is routinely incomplete at cycle T (segment boundaries vs bin boundaries, or the newest segment not yet uploaded), but that is a hypothesis for the same data read, not a finding.

## For the engine's decision (no work until its word)

The behaviour follows the ruled design (Q-1: a deletion without a rebuild bumps the epoch; the newest-epoch view needs every row re-stamped). The cost is volume, not correctness: the rows overwrite in place and the view stays consistent. Any change would alter when events at the newest grid point are emitted or what a `drop` re-sends, which is a rule change (increment), not a keep-alive fix, unless the engine reads Q-1 otherwise.
