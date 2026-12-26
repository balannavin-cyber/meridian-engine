# Tape live flow-vs-book: spec v0.2 (MR-OFL5, Sat 2026-11-07, morning IST)

**Status: DRAFT for operator review.** Supersedes `tape_live_flow_vs_book_spec_v0.1.md` (sha256 `d9e8222838bcd53c7336109273de1f3cf87972767471d56b34eafa5d9e8493e1`) for **state, findings and the O-5 wording**. v0.1 is not edited; CC's hash check on it still holds. Rules v1 (section 4 of v0.1) are **unchanged in meaning**; the one wording change is O-5 (section 2 below), which v0.1 section 4 stated at minute level and L0/L1 implement at cycle level. Read with `rulings_mr_ofl4.md`, `tape_preregistration_v0.4.md` (binding), `anon_plug_RESULT_S104.md` section 5 (data access), `tape_band_history_2026-11-06.md`.

Display only, not evidence. Nothing in `tape_live_*` or on the `/tape` page is an input to the pre-registered scoring. No tape-vs-outcome figure appears in this file.

## 0. What changed since v0.1, in one paragraph

L0 (writer, replay mode) is built and gated on Local: branch `tape/live-l0` head `0a1c681` on `tape-staging`, replay byte-equal to offline on 2026-11-04/05/06, labels 300/300 per symbol-day. L1 (page) is built in Lovable (`meridian-connect@4ea845f`), staged and **promoted to production on Sat 2026-11-07 06:43 IST** (bundle `index-Cm-VdSba.js`; previous live `c95e62f` / `index-CgD9LbGF.js`; backup `/var/www/marketview.bak-pre-tape-20261107_0113`). The page's label code, run on the real rows of the four confirmatory symbol-days available, produces **exactly** the writer's label counts (section 4). The `tape_live_*` DDL is authored and **not applied**; L2 has not started and needs ruling R-D. Two definitions are restated here as implemented: O-5 (`thin_evaluable` from cycle columns) and the page grid (09:20-15:30 IST, 75 cycles, 150 label slots per symbol-day).

## 1. State at v0.2

| Part | State |
|---|---|
| W, `services/tape_live/` | Built (CC, Local, Opus). `rules.py`, `writer.py`, `wall_source.py`, `verify_day.py`, `cli.py`, `ddl.py`, `tapeLabels.vectors.json`; tests; `docs/tape/L0_plan.md` sections 8-10. Guards 12/12. Mutants 22/22 x5 and controls 12/12 x5 on the pre-final cli; final-code rerun 3 full reps + part of rep 4, 0 misses, **full x5 owed**. `run_offline.sh` 40 -> 42 steps, **full suite owed on Linux**. `services/tape_live/__init__.py` not committed (`.gitignore:107`, O-9). |
| Real-day gate | PASS 11-04, 11-05, 11-06: replay (as written and from deltas) byte-equal to offline, 0 label differences, no `partial_cycle`. Peak working set 425 MB (11-05), 451 MB (11-06), Local. |
| Incremental processing | Option B hybrid chosen (carry `SymbolReplay` per symbol; provisional flush on a deepcopy; re-run T1b on the day so far; full rebuild on a late segment or a new `subscriptions_*.json`). Option A (re-run the day each cycle) measured 144.7 s at 14:00 on Local and rejected. |
| Tables | `sql/2026-11-06_tape_live_tables.sql` authored (PG >= 15 and `tape_ro` role guards), **not applied**. Until applied, the page's `tape_live_label` read returns HTTP 404 on every day; the page names it ("tape_live_label unavailable ... HTTP 404"). Expected, not a defect. |
| Page | `meridian-connect@4ea845f`, change set over `c95e62f`: `src/pages/Tape.tsx`, `src/pages/TapeFlowBook.tsx`, `src/lib/tapeLabels.ts`, `tapeLabels.selfcheck.ts`, `tapeLabels.vectors.json` (17), `.lovable/north-star/north-star.md`. No dependency change. Staging guard (MR-OFL5): URL-shaped `supabase.co` NONE, project ref 0, JWT-shaped 0, `localStorage` substring count 8 -> 8 and `anon` 10 -> 10 against the previously staged bundle (differential, library strings). Live and `/staging/` both at `4ea845f`. |
| Vectors | 17 shared (1-11 spec table, 12-17 added in L0 to separate order from evaluability). Page self-check is **DEV-only** (`Tape.tsx:6`, `import.meta.env.DEV`), so the production console never prints it; the evidence path is `npx tsx` on the box against `src/lib/tapeLabels.selfcheck.ts` (17 of 17 on 2026-11-07, planted-mutant control caught). |
| Pre-registration | v0.4 binding. Confirmatory days from 2026-11-05. No scoring run has happened. |
| Recorder band | SENSEX +-25 from Fri 2026-11-06 (`tape_band_history_2026-11-06.md`); NIFTY +-20. |

## 2. Rules v1 as implemented (binding wording; same meaning as v0.1 section 4 except O-5)

Per wall (CALL wall: largest `oi_call`, leg CE; PUT wall: largest `oi_put`, leg PE) at grid point T, window (T - 15 min, T] = cycle rows stamped T-10, T-5, T.

- `wall_known`: a wall row exists whose `ts_ist` floored to the 5-minute grid is <= T (latest such row wins).
- `in_window`: a cycle row exists at (K, leg, T).
- `untraded`: sum of `trades_5` at (K, leg) over rows with `ts_ist` <= T is 0 and T >= 10:00 IST.
- `conc_evaluable`: >= 12 cycle rows at (K, leg) with `ts_ist` < T that day.
- **O-5.** `thin_evaluable`: sum of `minutes_present_5` over the (K, leg) cycle rows with `ts_ist` in [T - 25 min, T] (six bins, trailing 30 minutes) >= 20. **Cycle-table columns only.** v0.1 wrote ">= 20 minutes present in the trailing 30" without naming the source; the page has no minute-level depth, so the cycle column is the only admissible source for both implementations.
- `C`: any `CONC` event at (K, leg) with `ts_ist` in the window. `N`: any `THIN` event with `side = ask` at (K, leg) in the window.
- Label, first match: not `wall_known` -> NO_READ "no chain run"; not `in_window` -> NO_READ "wall outside subscribed window"; `untraded` -> NO_READ "untraded wall (vendor OI)"; both evaluable -> HIT (C and N) / ABSORBED (C, not N) / THINNING (N, not C) / QUIET (neither); only `thin_evaluable` -> THINNING `partial` "flow n/a" if N, else NO_READ "flow not yet evaluable"; otherwise NO_READ "insufficient history".
- Counting convention: THINNING-partial counts as THINNING in every count table (writer and page agree).

**Front expiry.** The writer labels the front expiry. The page keeps the cycle rows whose `expiry` is the lexicographically smallest expiry string present for that symbol-day, and the events with that expiry or none. On the four days checked, including the SENSEX expiry day 2026-11-05 (expiries present `2026-11-05`, `2026-11-26`), the two choices coincide. They can differ only if a day's cycle rows carry an expiry earlier than the front (not observed; recorder subscribes the front). Recorded as a known difference in mechanism, not in result.

**Grid.** The page evaluates T = 09:20, 09:25, ..., 15:30 IST (75 points) per wall = **150 label slots per symbol-day**. `ts_ist` is `timestamptz` (returned as `...T03:50:00+00:00` = 09:20 IST), so parsing is zone-unambiguous.

## 3. Tables (unchanged from v0.1 section 3; one note)

PKs, RLS, grants and provenance columns as v0.1. One note from L1 on real data: the page requests `tape_live_label` for **past** days too (the as-seen record for replay), so after DDL apply an empty result there must render "no as-seen record for this day", and before apply it renders the 404 state. Neither is a label input.

## 4. Real-data acceptance (MR-OFL5, Sat 2026-11-07; counts only, no outcomes)

Method: `/tmp/count_tape_labels.ts` on the production box imports the page's `deriveFlags` and `labelWall` from `src/lib/tapeLabels.ts` unchanged, pulls `tape_strike_cycle`, `tape_events`, `tape_chain_runs` for one symbol-day as `merdian_ro` through `bin/roq.sh`, applies the page's front-expiry filter and grid, and tallies. Run under `TZ=Asia/Kolkata`.

| symbol-day | page HIT/ABSORBED/THINNING/QUIET | writer (L0 table) | page NO_READ | NO_READ by reason (page) |
|---|---|---|---|---|
| 2026-11-05 SENSEX | 7/5/27/87 | 7/5/27/87 | 24 | insufficient history 6, flow not yet evaluable 18 |
| 2026-11-05 NIFTY | 0/0/1/62 | 0/0/1/62 | 87 | outside window 75 (CALL wall, all cycles), insufficient history 3, flow n.y.e. 9 |
| 2026-11-06 SENSEX | 0/0/30/72 | 0/0/30/72 | 48 | outside window 25, insufficient history 10, flow n.y.e. 13 |
| 2026-11-06 NIFTY | 0/0/4/77 | 0/0/4/77 | 69 | outside window 55 (PUT wall), insufficient history 3, flow n.y.e. 11 |

Every page row sums to 150. **The L0 table's "NO_READ the rest of 300" is a different denominator** (150 x 2); what L0 counted as the other 150 is to be read from `writer.py` on `tape/live-l0` before "300" is cited again (owed, section 8). No NO_READ for "no chain run" or "untraded wall" on any of the four days (page and writer). Wall-outside-window share is the band's evidence (NIFTY +-20): recorded, not acted on here.

Promote evidence: `~/mv_promote_ofl5_tape.sh GO` (copy of `~/mv_promote_s105_tape.sh`, `WANT=4ea845f`): same-origin URL 1, project ref 0, JWT 0; backup proven identical to live by `diff -rq` before the rsync.

## 5. Rebuild cost, memory and the L2 decision (from MR-OFL4; Local Windows figures, not the production box)

- A full rebuild (late segment or new `subscriptions_*.json`) took **239 s at 14:35 on 2026-11-06** on Local. The t3.small production box is slower; a rebuild may exceed one 300 s cycle.
- Peak working set 425 MB (11-05) and 451 MB (11-06) on Local; the box has about 1.4-1.5 GB available after the engine (S90 reading), so W must run under a `MemoryMax` and niced.
- Options for L2 (from `rulings_mr_ofl4.md`): (a) extend the token map in place via a `replay.py` change so a new subscription file does not force a rebuild; (b) label from the pre-rebuild state while the rebuild runs; (c) background rebuild while the old state serves. **Decision owed at L2 planning**, with one measurement on the box outside market hours.

## 6. Verify step and page (unchanged from v0.1 sections 5 and 7)

No change. The page's "stored vs recomputed" marker needs `tape_live_label` rows, i.e. L2.

## 7. Build order and gates

1. L0: **done** (gate PASS on three days; closures owed: mutant x5 on final code, full `run_offline.sh` on Linux, O-9).
2. L1: **done and promoted** (this file, section 4).
3. L2, production box: DDL apply + access check on the four tables; S3 read from the instance role (`aws s3 ls s3://meridian-tape-raw/...`, UNVERIFIED); W on a recorded day outside market hours with measured CPU and memory under `nice` and `MemoryMax`; engine cycle latency unchanged; chain-run readability lag measured; rebuild-cost option chosen. **R-D before anything runs 08:30-15:40 IST on a trading day.** Earliest shadow day: Mon 2026-11-09 only if every gate above passes before it; Muhurat Sun 2026-11-08 is untouched.
4. L3: live mode on the page; verify step after each `load_day`.

## 8. Unverified / owed (carried and new)

1. What the L0 count table's denominator of 300 is (two walls x 150; which 150). Read `writer.py`/`L0_plan.md` on `tape/live-l0`.
2. S3 read from the production box instance role (bucket policy).
3. Production-box headroom 09:15-15:30 with the engine running; chain-run readability lag.
4. `ls-remote` line for `tape-staging refs/heads/tape/live-l0` (head `0a1c681` per CC, not yet seen).
5. Page data-load time: values arrive 10-15 s after labels on `/staging/tape`; candidate cause is sequential 1,000-row paging of `tape_strike_cycle` (6-8k rows per symbol-day) through the proxy on HTTP/1.1. Not measured; belongs with ENH-148, not with the rules.
6. Production `/tape` browser read after promote (owed as the last line of MR-OFL5 task 2).

## 9. Rulings (status)

R-A, R-B, R-C: defaults applied, unchanged. **R-D: open, needed before L2.** O-5: wording fixed here. O-9: operator rules later.
