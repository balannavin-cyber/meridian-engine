# Tape T0.2 plan: the recorder captures to 15:45 IST and stops at 15:55

Status: **PLAN, awaiting operator go.** Nothing in this plan has been built or run. No code changed, nothing committed.
Worktree `C:\wt-tape-rec`, branch `tape/recorder-1545`, base `origin/main` `bedced5`. Written 2026-12-10 (Thu, a SENSEX weekly expiry).
Live runner code read read-only from branch `tape/live-l2` @ `9d3b224` (2026-12-09) by `git show`. It is **not on main**. Which commit
the retail box actually runs is **UNVERIFIED** (open question O-1).

Ruling (operator): regular profile `close 15:30 -> 15:45`, `stop 15:40 -> 15:55` (stop = close + 10, the rule the Muhurat entry already
follows), watchdog window 09:15-15:45; start, open and closed_check unchanged. Expiring contracts (weekly option, or a monthly future on
its own expiry day) and the spot index stop at 15:30. Silence from them after 15:30 is expected, not a fault. No calendar table: use the
front_expiry the recorder already resolves.

**Out of scope, not touched:** the live writer grid (09:20-15:30), the 75 label marks per wall, `rule_version`, `tape_live_*`, the hashed
scoring code (`services/tape_scoring/`), pre-registration v0.4, the offline processor (`services/tape_offline`, `merdian_compute/tape`),
`tests/run_offline.sh`, `services/kite_callback` (see O-4).

---

## 0. What the code does today (read first, items 1-6)

### 0.1 Session profiles (item 1)

| Fact | Source |
|---|---|
| Regular profile is a set of constants: `T_START 08:50`, `T_RESOLVE 08:55`, `T_RESOLVE_GIVEUP 09:10`, `T_OPTIONS 09:00`, `T_CLOSED_CHECK 09:20`, `T_SESSION_START 09:15`, `T_SESSION_END 15:30`, `T_STOP 15:40`, `DRAIN_SECONDS = 15*60` | `services/tape_runner/config.py:40-49` |
| `session.window(day)` returns those constants read **at call time** on an ordinary day (so the rehearsal's overwrite still moves them), or `derive(entry)` on a date in `special_sessions.json` | `session.py:82-101` |
| Special-day derivation: `start = open-25`, `resolve = open-20`, `options = open-15`, `closed_check = open+5`, `stop = close+10`, `resolve_giveup = resolve+15` | `session.py:20-21` (offsets), `:73-79` (`derive`) |
| The one special entry: Muhurat 2026-11-08, open 14:20, close 15:40 | `special_sessions.json:2` |
| **The regular constants already satisfy the derive rule** with open 09:15 / close 15:30 (08:50 = 09:15-25, 08:55, 09:00, 09:20 = 09:15+5, 15:40 = 15:30+10, 09:10 = 08:55+15). With close 15:45 the rule gives stop 15:55, as ruled. Nothing today asserts this parity | computed from the two sources above |
| Recorder takes `win` once at construction, logs `SESSION kind=... open= close= start= closed_check= stop=`, and derives `_open_ns` / `_close_ns` from `session_start` / `session_end` | `recorder.py:64-69` |
| Stop: `step()` calls `_stop` when `clk.at(now, win["stop"])` | `recorder.py:219-220` |
| Drain after stop: `deadline = max(now, stop) + DRAIN_SECONDS` -> today 15:55, after the change 16:10 (15:55 + 15 min = 970 min = 16:10, computed) | `recorder.py:764`, `config.py:49` |

### 0.2 Watchdog (item 2)

| Fact | Source |
|---|---|
| Armed only while connected, ticker present and `_open_ns <= now <= _close_ns` | `recorder.py:703` |
| Liveness = **any websocket frame, global, not per symbol**: `on_frame` stamps `last_frame_ns` for every frame (tick packets and 1-byte heartbeats); `on_ticks` stamps it too | `recorder.py:665-679`, `:633` |
| Reference = `max(last_frame_ns, connected_since, _open_ns)`; trips when `now - ref >= max(SILENCE_MIN_S, SILENCE_S)` = 15 s; backoff 1, 2, 4, 8, 15 s | `recorder.py:705-711`, `config.py:59-61` |
| On a trip: counts `watchdog_trips`, writes a `watchdog` ctl line in each symbol's segment, calls `ticker.force_reconnect()`; never raises, never ends the process | `recorder.py:713-731` |

Consequences:
- **Silence of one symbol's options after 15:30 cannot trip it.** It needs the whole socket silent for 15 s. Any frame keeps it quiet, whether a tick from the other symbol, a non-expiring future or a 1-byte heartbeat. That heartbeats keep arriving when no subscribed instrument ticks is **UNVERIFIED** in code. The T0.1 plan reports that heartbeats exist and are counted (`frames_hb`). On every case date at least one symbol keeps a non-expiring future (table §2.2), so the socket also carries real ticks.
- **Today a real stall between 15:30 and 15:45 is not caught**: `now > _close_ns` (15:30) disarms it (`recorder.py:703`). After the change `_close_ns` = 15:45, so a stall starting at time *s* trips at *s* + 15 s for every *s* + 15 s <= 15:45:00. A stall starting after 15:44:45 is not caught before close. That is the same edge the 15:30 close has today.

### 0.3 Daily report (item 3)

| Fact | Source |
|---|---|
| Gap window per day = `[session_start, session_end]` from `session.window(day)`, in ns, not persisted | `stats.py:48-50` |
| **Gaps are per symbol, across all of that symbol's packets (IDX, FUT, OPT pooled)**: `_gap` compares the packet's receive time with `last_ns[sym]`, clipped to the window; > `GAP_SHORT_S` (10 s) -> `gaps10`, > `GAP_LONG_S` (60 s) -> `gaps60` | `stats.py:53-63`, `:76-92`, `config.py:77-78` |
| At stop, `close_gaps` adds each symbol's trailing gap to the window end (`open_at_end`); docstring says "silent until 15:30" | `stats.py:94-97` |
| Report per symbol: `packets`, `packets_per_minute` (`ALL/IDX/FUT/ATM3` by receive minute), `feed_gaps_gt10s`, `feed_gaps_gt60s`, `last_packet_ist`, `clock_skew`; top level: `session {kind,label,open,close}`, `close_at_stop`, watchdog counters | `recorder.py:794-832` |
| `close_at_stop` counts `on_close` after our own shutdown began; time-independent | `recorder.py:600-603` |
| **The "99 % of minutes" gate and the "no gap > 60 s" gate are not in this repository.** The report carries `feed_gaps_gt60s` (the input to a 60 s gate) and `packets_per_minute` (the input to a minutes gate), but no code computes a 99 % figure. The nearest is the hashed scorer's quarantine, `completeness_min_pct 95` over `completeness_minutes 375` = minutes 555 <= m < 930 (09:15-15:30). That is out of scope and unchanged | `score.py:67-68`, `:237-239`. **UNVERIFIED** where the 99 % gate lives: O-2 |
| The rehearsal verifier recomputes the gap lists independently from the kept segments and requires equality with the report | `tests/rehearsal/verify_rehearsal.py:178-196` |
| No 15:30 constant in `recorder.py` or `stats.py` code; the only 15:30 is `config.T_SESSION_END` (and the `stats.py:95` docstring) | grep over `services/tape_runner` |

### 0.4 closed_check, install guards (item 4)

| Fact | Source |
|---|---|
| `closed_check` runs at `win["closed_check"]` (09:20), after `CLOSED_CHECK_SETTLE_S`; nothing in it is keyed to the close | `recorder.py:259-263`, `:493-556` |
| `install.sh` weekday guard: refuses Mon-Fri **08:30-15:45** (`hhmm -lt 1545`); 15:45 = old stop 15:40 + 5 | `install.sh:16-21` |
| `--in-window` guard covers **special dates only**: `[open-60 min, close+30 min)`; exit 0 inside, 10 outside | `session.py:135-140`, `install.sh:30-40` |
| Rehearsal refuses Mon-Fri 08:30-15:45 and overwrites `config.T_STOP` and `config.T_SESSION_END` with its own stop | `tests/rehearsal/run_rehearsal.py:149`, `:191-192`; `tests/rehearsal/stage.sh:12` |
| Weekday timer fires 08:50 Mon-Fri, `Persistent=true`, `OnBootSec=60`; its comment says "08:50-15:40 it records, after 15:40 it only re-ships" | `tape-runner.timer:1-12` |

After the change, the 15:45 install bound sits inside the recording window, which runs to 15:55 with drain to 16:10. An install at 15:50 would swap `current`
and re-enable the timer under a live recorder. It must move (§1.4).

### 0.5 Offline processing (item 5, read-only, NOT changed by this plan)

| Fact | Source |
|---|---|
| Hour bucket of a minute on a regular day (`win=None`): `>= "15:30"` -> `post_1530`. On a special day the window close is used instead | `merdian_compute/tape/minute.py:42-67` |
| G3 verdict windows: `EARLY = 0915_1000`, `LATE = 1000_1100 .. 1500_1530`; `post_1530` is in neither | `minute.py:12-17`, `:232-245` |
| `process_day` refuses a **special** window whose close is after 15:40 (the Muhurat fix); regular days pass `win=None` | `services/tape_offline/process_day.py:197-208` |
| Minute = the **exchange-timestamp** minute (`exts[11:16]`), not the receive minute | `merdian_compute/tape/replay.py:153-156` |
| `MinuteBook.rows` writes every minute that has a packet, `post_1530` included, so the 15:30-15:54 minutes **are kept** in `tape_minute.csv` | `minute.py:125-143` |
| Cycle aggregation drops minute rows with `m >= 930` (15:30) as out of session; `cycle_day.raw_sums` uses `"09:15" <= minute < "15:30"` | `merdian_compute/tape/cycle.py:11-15`, `:64-70`; `services/tape_offline/cycle_day.py:112` |

So with this plan, 15:30-15:54 minutes fall in **`post_1530`**. They are written to `tape_minute.csv` and counted in the G3 discards
table under that bucket. They are outside the G3 verdict, outside every cycle, and outside the scorer's completeness. Representing 15:30-15:45 as session time
would need a new bucket (`1530_1545`) in `BUCKETS` (this changes the `g3_report` shape, the T1-db load and the golden fixtures), a ruling on whether
`LATE` includes it (G3's 70 % threshold was set on 10:00-15:30), a cycle `SESSION_END` change, and the scoring window, which is hashed. **Recommendation: a later, separate lane.** This plan changes none of it and
adds a guard that proves it stayed unchanged (§3, `offline-unchanged`).

### 0.6 The live runner and post-15:30 segments (item 6, read-only)

Code at `tape/live-l2` `9d3b224`:

| Fact | Source |
|---|---|
| Loop runs `T` from the start grid point to `END_T = 15:45` in 5-minute steps, then `_finalize()`; it never lists the bucket after the 15:45 cycle | `services/tape_live/live_runner.py:36`, `:661-668`, `:609-634` |
| Wake at `T + lag`, default lag **20 s** | `live_runner.py:662`, `cli.py:532` |
| Labels and walls only for `GRID_FIRST <= T <= GRID_LAST` (09:20..15:30); cycles at 15:35, 15:40, 15:45 emit cycle and event deltas but no labels or walls | `live_runner.py:505-517`; `writer.py:343`; `cycle.py:13-14` |
| `add_segment(sym, name, at)`: **late** iff `at > hhmm + 5` (minutes); a **rebuild + epoch bump** only if the segment sorts *before* the last one fed for that symbol | `writer.py:221-235`, `:271-285` |
| A cycle that drops a previously emitted row bumps the epoch ("drop") | `writer.py:333-338` |
| `bad_files`: gzip read errors during feed | `writer.py:254-256` |
| `missed_grid_points`: grid points between the last committed one and a restart's first; nothing to do with segment names | `live_runner.py:602-607`, `:655-659` |
| A special day is refused outright (`special_session_unsupported`) | `live_runner.py:645-647` |

What happens to each post-15:30 segment (`hhmm` = segment label; the recorder closes it at `hhmm + 5`):

| Segment | Exists today? | Reaches the live runner | late? | epoch / rebuild? | Effect on rows <= 15:30 |
|---|---|---|---|---|---|
| `1530` (15:30-15:35) | yes (recorder stops 15:40) | at the 15:35 cycle if uploaded within 20 s; else 15:40 (`at` 940 > 935 -> **late**) | only if upload > 20 s | no (sorts after `1525`) | only through packets whose **exchange minute** is < 15:30 (replay keys by exchange time), and those are discarded if older than the token's last key (`replay.py:276-287`) |
| `1535` (15:35-15:40) | yes | 15:40 cycle; else 15:45 (`at` 945 > 940 -> **late**) | only if upload > 20 s | no | as above |
| `1540` (15:40-15:45) | **new** | 15:45 cycle only (`at` 945 = 940+5 -> **not late**); if not uploaded by 15:45:20 it is **never seen** (loop ends) | never | no | as above |
| `1545`, `1550` (15:45-15:55) | **new** | **never listed** (finalize after the 15:45 cycle) | never | no | none |

So the live runner keeps ending at 15:45 and does not wait for anything after it. What changes for the runner is that `1540` exists and may be fed
at 15:45, and that `1530`/`1535` now close by **rotation while recording continues**. Today they close by `close_all` at the 15:40 stop. Whether
their upload still lands inside the 20 s lag is a **real-timing question, box-only** (§5). It is also today's exposure for `1535`.

---

## 1. Changes

### 1.1 Files

| File | Change |
|---|---|
| `services/tape_runner/config.py` | `T_SESSION_END "15:30" -> "15:45"`, `T_STOP "15:40" -> "15:55"`; **new** `T_EXPIRING_END = "15:30"`; `DRAIN_SECONDS` comment `15:55 -> 16:10`. Nothing else |
| `services/tape_runner/session.py` | **new pure functions** (stdlib, no I/O): `core_end(win)` -> `T_EXPIRING_END` on a regular day, `win["session_end"]` on a special day; `instrument_end(role, expiry, day, win)` -> `"HH:MM"`; `symbol_end(ends)` -> the latest end among a symbol's subscribed instruments. `window()` adds key `"expiring_end"`. `derive()` unchanged (Muhurat unchanged) |
| `services/tape_runner/recorder.py` | after `resolve`: compute per-token ends, log `EXPECTED_END sym=.. idx=.. fut=.. opt=.. symbol=..`, hand them to `stats`; `_record` passes `ext_live` (the token's end is after `core_end`); `SESSION` line adds `expiring_end=`; report adds the fields in §1.3. **The watchdog code is not edited** (its window follows `win`) |
| `services/tape_runner/stats.py` | gap liveness split at `core_end` (§1.3); new persisted fields `expected_end`, `ext_live_count`, `after_end_packets`; docstring `:95` corrected |
| `services/tape_runner/install.sh` | weekday guard `1545 -> 1600` (= new stop 15:55 + 5, the rule 15:45 follows today) and its two messages |
| `services/tape_runner/tape-runner.timer` | comment only: `15:40 -> 15:55` (no directive changes) |
| `tests/rehearsal/run_rehearsal.py`, `tests/rehearsal/stage.sh` | refusal bound `1545 -> 1600`; rehearsal also overwrites `config.T_EXPIRING_END = hm(stop)` so a rehearsal has no extension window, and `verify_rehearsal.py`'s independent gap recompute stays exact |
| `tests/test_tape_t0.py` | `run_to_stop` (`:252-254`) and the stop at `:253`: `15:40 -> 15:55`. Literal, not read from config |
| `tests/test_tape_t0_1.py` | `normal-day` expected dict (`:512-513`) -> `15:45 / 15:55`; `wd-window` part B (`:230-250`) moved to the 15:45 edge; `counters` stop (`:589`) `15:40 -> 15:55` |
| **new** `tests/test_tape_t0_2.py` | 8 guards (§3) |
| **new** `tests/tape_t0_2_mutants.py` | 10 mutants (8 required, 2 extra) (§4) |
| **new** `tests/tape_t0_2/gen_tail.py` | synthetic 15:40-15:55 segment generator, output labelled (§6) |
| **new** `tests/tape_t0_2_live_replay.py` | live-runner replay gate, run against a `--live-root` checkout (§7) |
| `docs/tape/T0_install.md`, `docs/tape/T0_plan.md` | timeline lines `15:30/15:40 -> 15:45/15:55`, expiry rule paragraph |
| **new** `docs/tape/T0_2_build_record.md` | build record (§10) |

No new dependency. No change to `__main__.py`, `segments.py`, `uploader.py`, `instruments.py`, `tape-runner.service`, `special_sessions.json`.

### 1.2 Constants and the expiry rule

```
T_SESSION_START = "09:15"   # unchanged
T_EXPIRING_END  = "15:30"   # NEW: end of continuous trading for the spot index and for a contract expiring today
T_SESSION_END   = "15:45"   # was 15:30: close for non-expiring index contracts (from 2026-12-07)
T_STOP          = "15:55"   # was 15:40: = T_SESSION_END + OFF_STOP (10), the derive() rule
```

The rule lives in **one place**, `session.instrument_end(role, expiry, day, win)`:

- special day (`win["special"]`): every instrument -> `win["session_end"]` (Muhurat unchanged; the expiry rule is not applied there).
- `role == "IDX"` -> `T_EXPIRING_END` (spot stops continuous trading at 15:30; closing-auction packets 15:30-15:40 may arrive and are counted
  as `after_end_packets`, never as liveness).
- `role in ("OPT", "FUT")` and `expiry == day` -> `T_EXPIRING_END`.
- otherwise -> `win["session_end"]` (15:45).

`expiry` is the ISO date `instruments.resolve` already stores on every `Inst` (`instruments.py:122-126`); options carry `front`
(`:110`), the future carries `fut_exp` (`:111`). No calendar table, no new Kite call.

Computed for the four case dates. The future is the nearest one, `min expiry >= today` (`instruments.py:111`). The DEC monthlies are 2026-12-29 (NIFTY)
and 2026-12-31 (SENSEX), as stated in the ruling:

| Date (weekday, computed) | Symbol | front option expiry -> end | future expiry -> end | index | **symbol end** |
|---|---|---|---|---|---|
| 2026-12-10 Thu | SENSEX | 12-10 -> 15:30 | 12-31 -> 15:45 | 15:30 | **15:45** (FUT only) |
| 2026-12-10 Thu | NIFTY | 12-15 -> 15:45 | 12-29 -> 15:45 | 15:30 | 15:45 |
| 2026-12-15 Tue | NIFTY | 12-15 -> 15:30 | 12-29 -> 15:45 | 15:30 | **15:45** (FUT only) |
| 2026-12-15 Tue | SENSEX | 12-17 -> 15:45 | 12-31 -> 15:45 | 15:30 | 15:45 |
| 2026-12-29 Tue | NIFTY | 12-29 -> 15:30 | 12-29 -> 15:30 | 15:30 | **15:30** (nothing trades after 15:30) |
| 2026-12-29 Tue | SENSEX | 12-31 -> 15:45 | 12-31 -> 15:45 | 15:30 | 15:45 |
| 2026-12-31 Thu | SENSEX | 12-31 -> 15:30 | 12-31 -> 15:30 | 15:30 | **15:30** |
| 2026-12-31 Thu | NIFTY | 2027-01-05 -> 15:45 (UNVERIFIED: next NIFTY weekly) | 2027-01-26 or later -> 15:45 | 15:30 | 15:45 |

On every case date at least one symbol keeps a 15:45 instrument, so the socket keeps real ticks after 15:30.
On 12-29 (NIFTY) and 12-31 (SENSEX) the expiring symbol records nothing tradeable after 15:30, because the resolver picks the expiring month's
future. Rolling to the next future is a resolver change and outside the ruling: **O-3**.

### 1.3 How the watchdog and the daily report use the expected ends

**Watchdog: does not use per-instrument ends, by design.** Its liveness is the socket (any frame), not an instrument (§0.2). Its
window becomes 09:15-15:45 because `_close_ns` follows `win["session_end"]` (`recorder.py:69`, `:703`); the code is not edited. Silence of
expiring contracts cannot trip it. A real stall at any *s* with *s* + 15 s <= 15:45:00 trips at *s* + 15 s. Per-symbol stall detection (a live
socket where a symbol's non-expiring instruments go quiet) is a new behaviour and is not proposed.

**Daily report: gap liveness is split at `core_end`.** For each symbol:

- before `core_end` (15:30 regular): liveness = **any** packet of the symbol, **exactly as today** (`stats.py:76-92`).
- from `core_end` to the symbol end: liveness = packets from **`ext_live`** instruments only (end after `core_end`). Packets from
  expiring contracts and the index after 15:30 are counted in `after_end_packets[sym]` and do not reset the gap clock.
- the gap window for a symbol is `[09:15, symbol_end]`. A symbol whose end is 15:30 (12-29 NIFTY, 12-31 SENSEX) has no extension and no
  trailing gap after 15:30.
- on a special day `core_end == session_end`: behaviour identical to today (Muhurat guards unchanged).

`feed_gaps_gt10s` / `feed_gaps_gt60s` keep their name, units (seconds) and shape (the T1-db loader counts them: `docs/tape/T1_db_plan.md:117`).
The rehearsal sets `T_EXPIRING_END = stop`, so `core_end` = window end and the rehearsal verifier's independent recompute
(`verify_rehearsal.py:178-196`) stays exact without edits.

New per-symbol report fields:
`expected_end` ("15:30" / "15:45"), `expected_end_by_role` ({IDX, FUT, OPT}), `ext_live_tokens` (count), `after_end_packets` (count, info only),
`minutes_expected` and `minutes_live` (minutes in `[09:15, symbol_end)` with >= 1 liveness packet under the rule above).
Top level: `session.expiring_end`.

Inputs for the operator's minutes gate, computed: a 15:45 symbol has 390 minutes (09:15-15:45), and 99 % of 390 = 386.1, so >= **387**.
A 15:30 symbol has 375 minutes, and 99 % = 371.25, so >= **372**. The report carries both numbers; the gate itself stays wherever it lives today (O-2).

### 1.4 Guards keyed to the close

- `install.sh` weekday bound `1545 -> 1600`. Same for `run_rehearsal.py:149` and `stage.sh:12`. The bound is **T_STOP + 5 min**, the rule today's 15:45
  follows (15:40 + 5). The drain runs to 16:10, and installing during the drain swaps `current` under a process that already has its code loaded and
  re-enables a timer that has already fired (`Persistent=true` does not re-fire). Whether to extend to 16:10 is **O-5**.
- `--in-window`, `closed_check`, the special timers, `derive()`: unchanged (special-only, or not keyed to the close).

---

## 2. Red-first protocol

Every new guard is written, run against the **unchanged** tree, and its FAIL line is captured in the build record before any production
edit. A guard that is a "hold" guard (it asserts something must *not* change) cannot be red before the change. For those, the red is
shown by its mutant only, and the plan says so.

### 2.1 Guards in `tests/test_tape_t0_2.py` (8)

| # | Guard | Asserts (beliefs written before running) | Fails if | Red before the code exists, and why |
|---|---|---|---|---|
| G1 | `profile-1545` | `session.window(regular day)` = {start 08:50, resolve 08:55, options 09:00, closed_check 09:20, session_start 09:15, session_end **15:45**, stop **15:55**, resolve_giveup 09:10, expiring_end **15:30**}; the regular window equals `derive({"open":"09:15","close":"15:45"})` on every timing key (a parity test, Rule 0 clause 4); Muhurat window still {14:20, 15:40, 15:50, 14:25}; recorder `SESSION` log line reads `close=15:45 ... stop=15:55` | close/stop revert, stop stops being close+10, or a special day moves | **RED**: `session_end` is 15:30, `expiring_end` key absent |
| G2 | `stop-1555` | fake clock: `step()` returns None at 15:40:00, 15:45:00, 15:54:59; a NIFTY FUT packet received at 15:50:10 lands in a segment labelled `1550`; `step()` at 15:55:00 returns 0, writes `daily_report` and `MANIFEST.sha256`; drain deadline = 16:10:00 IST (ns computed from the literal) | recorder stops before 15:55 or misses post-15:45 packets | **RED**: today `step()` at 15:40 returns 0 |
| G3 | `wd-window-1545` | (a) all frames stop at 15:35:00 -> first trip at 15:35:15, `force_reconnect` called once; (b) silence from 15:44:40 -> trip at 15:44:55 (control); (c) silence from 15:44:50 -> 0 trips through 15:54:59; (d) 12-10 fixture: SENSEX options and index silent from 15:30, SENSEX FUT silent too, NIFTY ticking, 1-byte heartbeats every 1 s -> 0 trips 15:30-15:45 | watchdog window end is not 15:45, or expected silence trips it | **RED** on (a) and (b): today `now > _close_ns` (15:30) disarms it |
| G4 | `expected-end` | `instrument_end` table of §1.2, the 24 instrument cases (8 symbol-date rows x IDX/FUT/OPT, computed) from the four dates (rows written as literals from the ruling, not computed by the code under test) + the Muhurat case (all 15:40); and from a fake `kite.instruments` dump for 12-10 the recorder logs `EXPECTED_END sym=SENSEX idx=15:30 fut=15:45 opt=15:30 symbol=15:45` and `sym=NIFTY ... opt=15:45 symbol=15:45` | the rule reads the wrong expiry, compares with `<`, ignores the role, or applies on a special day | **RED**: `ImportError` (`instrument_end` absent), so FAIL |
| G5 | `report-expected-silence` | synthetic 12-29: NIFTY all-expiring, silent from 15:30:00 -> NIFTY `feed_gaps_gt60s == []`, `expected_end == "15:30"`, `minutes_expected == 375`; SENSEX FUT ticking every 5 s to 15:45 -> SENSEX gaps `[]`, `minutes_expected == 390`. **Control 1:** SENSEX FUT silent 15:35:00-15:40:00 -> exactly one SENSEX `gt60s` gap, 300 s, 15:35:00 -> 15:40:00. **Control 2** (12-10): SENSEX index keeps ticking 15:30-15:40 while FUT is silent from 15:31:00 -> one gap 15:31:00 -> 15:45:00, 840 s, `open_at_end` (index ticks are not liveness after 15:30). **Control 3:** expiring NIFTY option packets after 15:30 -> `after_end_packets["NIFTY"]` equals the number sent (planted: 7) | expected silence is counted as a gap, or a real extension gap is not | **RED** on Control 1: today the window ends 15:30, so the 15:35-15:40 gap is not reported |
| G6 | `restart-1545` | a state file from 15:41 and a new process at 15:42:00 -> no early exit, no stop, re-resolves, `EXPECTED_END` logged again, recording continues, `restarts` has 1 entry; a new process at 15:56:00 -> stops at once, writes the report (`report_written` true) | a restart in the extension ends the day or loses the ends | **RED**: today 15:42 is after stop 15:40, so the process stops at once |
| G7 | `guard-bounds` | the numeric weekday bound in `install.sh`, `stage.sh`, `run_rehearsal.py` == `T_STOP + 5 min` = **1600** (each read from its file by regex; T_STOP read from `config.py`'s literal, not imported); `install.sh` guard block run under a fake `date` at 15:59 Mon refuses, at 16:00 Mon proceeds (to the next check) | a bound drifts from the stop | **RED**: bounds are 1545 |
| G8 | `offline-unchanged` | `process_day` on a synthetic regular day with segments to 15:55 vs the same day cut at 15:40: `tape_minute.csv` rows with `minute < "15:30"` identical as parsed rows (csv.reader lists); `g3_report` verdict and `verdict_detail` identical; every minute 15:30-15:54 has bucket `post_1530`; `minute.BUCKETS` equal to the 10-tuple literal | the offline processor starts treating 15:30-15:45 as session | **NOT red** (hold guard; must pass before and after). Its red is shown only by mutant X10 |

### 2.2 Existing guards whose expected values move by ruling

These are not new beliefs. The ruling changes the belief, and each one goes red after the config change and green after its literal is updated, in that order.
The build record shows that red.

| Guard | Change |
|---|---|
| T0.1 `normal-day` (`test_tape_t0_1.py:509-534`) | `session_end 15:30 -> 15:45`, `stop 15:40 -> 15:55` |
| T0.1 `wd-window` part B (`:230-250`) | control silence 15:44:40 -> trip 15:44:55; no trip on silence from 15:44:50 through 15:54:59 |
| T0.1 `counters` (`:589`) | stop at 15:55 |
| T0 `run_to_stop` (`test_tape_t0.py:252-254`, used by 6 call sites) | stop at 15:55 |

Counts after the build (computed): T0 **22** guards (`test_tape_t0.py:1306-1315`, unchanged), T0.1 **11** (`test_tape_t0_1.py:893-896`, unchanged),
T0.2 **8** new. Recorder guards total 22 + 11 + 8 = **41**.

---

## 3. Mutants (`tests/tape_t0_2_mutants.py`, same discipline as `tape_t0_1_mutants.py:1-10`)

Each is ONE exact-string patch that must match exactly once (otherwise "MUTANT NOT APPLIED" = FAIL), on a temp copy of the tree, running the named guard. The guard must FAIL;
the unpatched control must PASS.

| ID | Req. | Patch | Guard that must catch it | Assertion that catches it |
|---|---|---|---|---|
| N1-CLOSE-BACK-1530 | yes | `config.py`: `T_SESSION_END = "15:45"` -> `"15:30"` | `profile-1545` | `session_end == "15:45"` and `stop == close + 10` (15:55 != 15:30+10) |
| N2-EXPIRING-END-1545 | yes | `config.py`: `T_EXPIRING_END = "15:30"` -> `"15:45"` | `report-expected-silence` | 12-29 NIFTY `feed_gaps_gt60s == []` fails (15:30 -> 15:45 gap appears), `expected_end == "15:30"` fails |
| N3-WD-WINDOW-END-UNCHANGED | yes | `recorder.py:69`: `self._close_ns = clk.ist_ns(self.day, self.win["session_end"])` -> `... self.win["expiring_end"])` (the watchdog keeps a 15:30 end while everything else moves) | `wd-window-1545` | (a) trip at 15:35:15 missing |
| N4-REPORT-COUNTS-EXPECTED-SILENCE | yes | `stats.py`: the symbol gap window end `symbol_end` replaced by `session_end` for every symbol | `report-expected-silence` | 12-29 NIFTY gets an 840-900 s `open_at_end` gap; `== []` fails |
| N5-INDEX-IS-LIVE | yes | `session.instrument_end`: the `role == "IDX"` branch removed (index falls through to 15:45) | `report-expected-silence` | Control 2: index ticks hide the FUT gap; "one gap, 840 s" fails |
| N6-EXPIRY-COMPARE | yes | `session.instrument_end`: `expiry == day` -> `expiry < day` (never true for a resolved contract) | `expected-end` | 12-10 SENSEX `opt=15:30` reads 15:45 |
| N7-STOP-OLD | yes | `config.py`: `T_STOP = "15:55"` -> `"15:40"` | `stop-1555` | `step()` at 15:40 returns 0, not None |
| N8-INSTALL-BOUND-OLD | yes | `install.sh`: `-lt 1600` -> `-lt 1545` | `guard-bounds` | bound 1545 != 1600; fake-date 15:50 Mon proceeds |
| X9-SPECIAL-EXPIRY-APPLIED | extra | `session.instrument_end`: the special-day early return removed | `expected-end` | Muhurat case "all 15:40" fails for an instrument with `expiry == day` |
| X10-OFFLINE-BUCKET-1545 | extra | `minute.py:62`: `if hhmm >= "15:30":` -> `if hhmm >= "15:45":` | `offline-unchanged` | minutes 15:30-15:44 bucket != `post_1530` |

Counts (computed): new **10** (8 required + 2 extra), **8** distinct guards each run as a control. Existing harnesses are re-run unchanged:
`tape_mutants.py` **39** (`:10`), `tape_t0_1_mutants.py` **20** (8 required + 12 extra, `:22-72`). None of the 59 existing patch strings
contains a line this plan edits. I checked this by grep: the only overlap candidate, M3's `now > self._close_ns` (`tape_t0_1_mutants.py:29`), is on `recorder.py:703`, which is not edited.
Recorder mutants total 39 + 20 + 10 = **69**.

---

## 4. Gate order

1. **Guards red** (§2): new guards G1-G7 FAIL on the unchanged tree; G8 PASS. FAIL lines go into the build record.
2. Production edits (§1.1).
3. **Guards green**: `test_tape_t0.py` 22/22, `test_tape_t0_1.py` 11/11, `test_tape_t0_2.py` 8/8, all unit checks. Local, with
   `TAPE_RULE23_OVERRIDE_R1=1` where a suite asks for it, under an explicit `ulimit -v` where `resource` exists, `| Tee-Object` to a dated log.
4. **Mutants x1** (CC, Local): 39/39, 20/20 (8 required + 12 extra), 10/10 (8 required + 2 extra), every control PASS.
5. **Offline/live replay gates** (§6, §7), Local, one heavy job at a time.
6. **LF export check**: `git archive HEAD services/__init__.py services/tape_runner` (exactly the paths `install.sh:69` ships) -> sha256 of the
   tar stream and of each member. No member contains `\r\n`. The same command on the box after `git pull` must produce the same member hashes.
7. Commit on `tape/recorder-1545` and push to `tape-staging` **only on the operator's word**.
8. **x5 matrix by the operator, outside CC**: all three guard suites and all three mutant harnesses with `--repeat 5`.
9. **Retail box, outside 08:30-15:55 IST on a weekday** (proposal: after 16:10, once the drain ends): the same suites under `ulimit -v`, then
   the fenced rehearsal (`stage.sh` + `run_rehearsal.py` with its `_rehearsal/` prefix; the rehearsal moves `T_EXPIRING_END` with its stop).
10. Install (§8), outside the new bound.
11. First live day: §9 observations.

---

## 5. What Local can and cannot prove

**Local proves:** the profile constants and their parity with `derive()`; the expiry rule table; the stop, drain deadline and restart
behaviour on a fake clock; the watchdog window and trip timing on a fake ticker; the report's gap and minutes accounting on planted
packet streams; that the offline processor's rows below 15:30 are unchanged (identical parsed rows); that the live runner, on modelled arrival times, gives identical parsed rows at
or before 15:30 with 0 late segments, 0 missed grid points and no epoch change; the LF export hashes.

**Local cannot prove (box-only):**
- live Kite behaviour after 15:30 from 2026-12-07: whether expiring contracts send any packets after 15:30, whether the index ticks during
  the 15:30-15:40 closing auction, and whether 1-byte heartbeats arrive while one symbol is silent;
- real upload latency of the `1530`, `1535` and `1540` segments against the live runner's 20 s lag (late-segment exposure);
- memory, CPU and spool over the extra 25 minutes of recording (15:30-15:55) and 30 minutes of process life (to 16:10) under `MemoryMax=400M`;
- systemd behaviour of the install on the retail box, and contention with anything else that runs there 15:40-16:10 (O-6);
- that a non-expiring future gives enough packets to keep a symbol's extension free of > 60 s gaps on a quiet day.

---

## 6. Fixtures

- **Real days** 2026-12-01 to 2026-12-04 from `C:\tape_data`, **read-only**: copied by a script into a scratch directory, never written in
  place. They hold segments to `1535` (recorder stop 15:40). These are **pre-2026-12-07** days: after 15:30 the F&O market was closed, so
  their 15:30-15:40 data is post-close and shows **no** extension trading. They prove "unchanged at or before 15:30", not the extension.
- **Synthetic tail**: `tests/tape_t0_2/gen_tail.py` writes segments `1540`, `1545`, `1550` per symbol into the scratch copy, built from the
  day's own token map. Non-expiring FUT packets every 5 s with exchange timestamps 15:40-15:54. No packets from expiring contracts after
  15:30. One planted adversarial packet per symbol in `1540` with exchange time 15:29:58, older than the token's last key, so the replay must discard it.
  **Labelling:** the scratch directory name ends `_SYNTH_TAIL`, a `SYNTHETIC_TAIL.json` beside it lists every synthetic file with its
  sha256 and generator commit, and every synthetic segment's first `rotate` ctl record carries `"synthetic": true`. Nothing synthetic is
  ever written under `C:\tape_data` or uploaded.
- **Planted recorder fixtures** (G2-G6): fake clock, fake ticker and fake `kite.instruments` dumps for 12-10, 12-15, 12-29 and 12-31, with the
  expiries of §1.2, written as literals.
- If the operator wants a real post-12-07 day (e.g. 2026-12-08, NIFTY weekly expiry, recorded to 15:40, with real 15:30-15:40 extension trading),
  it can be added the same read-only way: **O-7**.

---

## 7. Live-runner replay gate (`tests/tape_t0_2_live_replay.py --live-root <checkout> --day <d>`)

Runs the live runner **as deployed** (O-1), read-only from a separate checkout, with `--clock sim`, a file object source and a fixture chain
source, on each real day twice:

- **A (baseline):** segments as recorded (to `1535`), arrivals at `hhmm + 5 min + 5 s`.
- **B (extended):** the same plus the synthetic tail (`1540`, `1545`, `1550`), the same arrival rule.

Pass iff, for each day:
1. every `tape_live_cycle`, `tape_live_events`, `tape_live_wall`, `tape_live_label` row with `ts_ist <= <day>T15:30:00+05:30` is
   **identical as parsed rows** (csv.reader lists, in file order) between A and B, and the per-cycle delta files `cycles/0920..1530` are byte-identical;
2. `run_manifest.late_segments == []` in B;
3. `run_manifest.missed_grid_points == []` in B;
4. `run_manifest.epoch_log` identical between A and B (no epoch bump), and `rebuilds == []` in B;
5. label count per wall per symbol = **75** in both (09:20..15:30 in 5 min steps: (930 - 560) / 5 + 1 = 75, computed);
6. `bad_files == []` in B.

A second B run with arrivals at `hhmm + 5 min + 25 s` (more than the 20 s lag) is **reported, not gated**. Expected from the code, written
before running: `1535` is counted late (945 > 940), `1540` is never seen, and rows at or before 15:30 are still identical. That exposure exists today for `1535`.

The build record states: **the live runner still ends at 15:45 and does not read segments `1545`/`1550`.**

---

## 8. Install and rollback (retail box, operator)

Install (outside Mon-Fri 08:30-16:00 IST):
1. `cd ~/meridian-tape-dev && git fetch && git checkout <reviewed sha>`; LF export check (§4 step 6) against the Local hashes.
2. Record the current target: `readlink /var/lib/tape/app/current` -> `<prev sha>` (write it in the build record).
3. `sudo bash services/tape_runner/install.sh` -> `/var/lib/tape/app/<new sha>`, `current -> <new sha>`, unit and timer reinstalled
   (only the timer's comment changed), timer enabled, service **not** started.
4. Read back: `readlink /var/lib/tape/app/current`; `systemctl list-timers tape-runner.timer`; `systemd-analyze verify` printed clean by install.sh.
5. Next trading day: journal `SESSION kind=regular ... close=15:45 ... stop=15:55 expiring_end=15:30` and the two `EXPECTED_END` lines.

Rollback (outside the window; the previous app directory is never deleted by `install.sh:67-72`):
- Fast: `sudo ln -sfn /var/lib/tape/app/<prev sha> /var/lib/tape/app/current.new && sudo mv -T /var/lib/tape/app/current.new /var/lib/tape/app/current`.
  This is enough because the unit and timer directives are unchanged.
- Full: `git checkout <prev sha>` in the clone and re-run `install.sh` (the `<prev sha>` directory exists, so it is re-pointed, not re-copied, and
  the old timer comment is restored).
- A state file `/var/lib/tape/state/<day>.json` written by the new build carries the extra `stats` keys. The old `DayStats.from_dict` sets
  only attributes it knows (`stats.py:131-137`), so a same-day rollback loads it. Rolling back **during** a session is not proposed.

---

## 9. Build record outline (`docs/tape/T0_2_build_record.md`)

1. Ruling text and base commits (engine `origin/main`, live runner commit read).
2. Red log: the G1-G7 FAIL lines and the G8 PASS on the unchanged tree; the 4 existing guards' red-then-green after the config change.
3. Diff summary per file (§1.1).
4. Green: 22/22, 11/11, 8/8 guards; mutants 39/39, 20/20, 10/10, all controls.
5. Offline gate result per day (12-01..12-04): rows < 15:30 identical, verdict identical.
6. Live replay gate per day: items 1-6 of §7, and the 25 s arrival report.
7. LF export hashes.
8. **Statement: the live runner still ends its last cycle at 15:45 (`live_runner.py:36`) and does not wait for segments after it. Segments
   `1545` and `1550` are never read by it. `1540` is read only if uploaded before 15:45:20.**
9. Operator steps: x5 matrix, box suite, fenced rehearsal, install (prev and new sha), first-day observations.
10. Not tested (§10), open questions and their answers.

---

## 10. Not tested

- Live Kite after 15:30 (packets from expiring contracts, the index during the closing auction, heartbeat cadence while one symbol is quiet).
- Real upload latency vs the live runner's lag.
- Memory and spool over 15:30-16:10 on the box.
- A full stall starting after 15:44:45 (not caught by design, the same edge as today's 15:30).
- The offline G3 / cycle / scoring treatment of 15:30-15:45 (out of scope; only that it is unchanged).
- `kite_callback`'s 15:45 login guard against a recorder that now runs to 15:55 (O-4).
- A future special session with a close after 15:40 (still refused by `process_day.py:203`; unchanged).
- Rollback during a live session.

## 11. Open questions

**Operator**
- **O-1** Which `services/tape_live` commit runs on the box (`tape/live-l2` `9d3b224`, or another)? The replay gate runs that commit.
- **O-2** Where does the "99 % of minutes / no gap > 60 s" gate live? It is not in this repo. The report will carry `minutes_expected`
  (390 or 375) and `minutes_live`, and the gate's denominator should become `minutes_expected`. Confirm, or name the checker to update.
- **O-3** On 2026-12-29 (NIFTY) and 2026-12-31 (SENSEX) the expiring symbol has nothing that trades after 15:30, because the resolver picks the expiring
  future. Accept that (no extension for that symbol that day), or open a resolver change to also subscribe the next future? That is outside this ruling.
- **O-5** Install / rehearsal weekday bound: 16:00 (stop + 5, today's rule) as planned, or 16:10 (end of drain)?
- **O-6** Does anything on the retail box run 15:40-16:10, or wait for `daily_report` / `MANIFEST.sha256` by a fixed time? Both now land
  about 15 minutes later (stop 15:55, drain to 16:10).
- **O-7** Add a real post-12-07 day (e.g. 2026-12-08) to the fixtures?
- **O-8** On a weekly-expiry day the extension of that symbol rests on one future. Should a > 60 s gap in the extension be a FAIL or a
  WARN for the gate?

**Engine**
- **O-4** `services/kite_callback/server.py:48` guards logins 08:45-**15:45** ("a new login ends the recorder's ... session",
  `:18`, `:137-142`). With the recorder recording to 15:55, a login at 15:45-15:55 ends its last 10 minutes. Extend `GUARD_TO` to 15:55 (or
  16:00) in a separate engine change? Not touched here.
- **O-9** Should `test_tape_t0_1.py` and the new `test_tape_t0_2.py` be added to `tests/run_offline.sh` (today only T0 is there, steps
  31-32)? That is an engine file, not touched here.

## 12. Time estimate

| Step | Estimate |
|---|---|
| Red guards G1-G8 + fixtures (fake dumps, gen_tail) | 2.0 h |
| Production edits + the 4 existing guards | 1.0 h |
| Green suites + mutants x1 (69 mutant runs; the T0 harness is the long one) | 1.0 h |
| Offline + live replay gates, 4 days x (A, B, B-25 s), one at a time | 1.0-1.5 h |
| Build record, docs | 0.5 h |
| **CC total** | **5.5-6 h** |
| Operator: x5 matrix | ~1.5 h wall |
| Operator: box suite + fenced rehearsal + install (after 16:10) | ~1 h |
