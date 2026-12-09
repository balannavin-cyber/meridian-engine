# CC prompt — T1a: offline processor (raw segments → classified minutes → G3 report), Mon 2026-11-02

Phase **T1a** of `claude/tape_design_v0.1.md`. The recorder (T0, engine `main` `a269408`) has produced its first real day,
2026-11-02, in `s3://meridian-tape-raw`. This phase builds the **offline processor** that turns a day of raw segments into
classified minute rows and a **G3 report**, so the classification library is finally exercised on real data. It runs
**offline on a local directory** (the operator downloads a day from S3 to his Windows machine and runs it there); it
never touches S3, the network, a database or the live runner. Model routing as standing: plan on Opus, then `/model`
Sonnet to build. **Do not `/clear` between plan and build** (the prompt would be lost); write the plan to a file and
continue in the same session. One Claude Code process, plain shell.

**Scope line (binding).** Box `ubuntu@ip-172-31-30-166` (retail box), clone `~/meridian-tape-dev`, worktree
`~/wt-tape-2` (branch `tape/t1a-offline` from `main`). `origin` = engine over a **read-only** key: pull only, **never
push to `origin`**. `staging` = `meridian-tape-staging`: push **only `tape/*` branches**. No `.env*` reads; `/etc/tape`
and `/var/lib/tape` are not yours (private to user `tape`). No production box, no Dhan, no Supabase, no S3, no network.
No `git push --force`. Never commit `.claude/settings.json`; add your own files by explicit path. No test runs on the
box Mon–Fri 08:30–15:45 IST, and every run under `ulimit -v 2000000`. The recorder timer fires at 08:50 IST on weekdays:
do not touch `tape-runner` or `/var/lib/tape/app`.

**Pre-registration discipline (v0.2, hash `71950f92…4800`, binding).** This tool does data-quality work only:
completeness, classified share, rule mix, invariants. It must **not** join tape rows with chain data
(`gex_strike_snapshots`), spot outcomes, or compute agreement, lead time or range-by-group. Forbidden until the scoring SQL
is hashed. Add a guard that fails if the tool imports or references those.

## 0. Housekeeping (print each PASS line)

1. `cd ~/meridian-tape-dev && git status --porcelain` — PASS: only ` M .claude/settings.json` or empty. `git fetch -q origin && git merge --ff-only origin/main` — print `git rev-parse --short HEAD` (expected `a269408` or later).
2. `git worktree add ~/wt-tape-2 -b tape/t1a-offline main`. All edits there.
3. Read before designing (quote what you found in the plan): `services/tape_runner/serialize.py`, `segments.py`, `recorder.py` (record shapes, `ctl` records, `rehearsal_*` hooks), `merdian_compute/tape/classify.py`, `tests/test_tape_t0.py` (fixtures and helpers), `tests/rehearsal/feed.py` (the synthetic packet shapes), `docs/tape/T0_plan.md`.

## 1. Plan (Opus) — write `docs/tape/T1a_plan.md` before any code

Pin these decisions (overrule only with a reason in the plan):

**Inputs (a day directory, read-only).** `NIFTY/<day>/seg_<HHMM>.ndjson.gz`, `SENSEX/<day>/seg_<HHMM>.ndjson.gz` (also `_rN` and `_cN` variants; a segment name collision rule exists, read it), `session/<day>/subscriptions_<HHMMSS>.json`, `MANIFEST.sha256` and `daily_report_<day>.json`. Optional `--verify-manifest` checks every file's sha256 against the manifest.

**Stream rebuild.** For each instrument token, order packets by (`exchange_timestamp`, `recv_ns`, file order) and process each token's stream independently. A `ctl` record of kind disconnect / reconnect splits a stream: the first packet after a reconnect is a **baseline** (cumulative `volume_traded` continues, so the volume delta across the gap is real volume with an unknown side — count it as `GAP_VOLUME`, never as classified and never dropped). Token → instrument map comes from `subscriptions_*.json` (symbol, strike, CE/PE/FUT/IDX, expiry).

**Classification.** Use `merdian_compute.tape.classify` unchanged (extend only through new modules, not edits to `classify.py`, unless a failing real-shape test proves a defect, which you report). Every volume delta ends in exactly one of BUY / SELL / UNCLASSIFIED / GAP_VOLUME. Also record **which rule** classified it (above-ask, below-bid, above-mid, below-mid, tick-test, none). Kite packets are ≈ 1-second snapshots, so several trades can fall in one delta: record the delta size distribution (p50, p99, max) per instrument group, because it bounds how coarse the signs are.

**Outputs (deterministic: byte-identical across runs; sorted keys, fixed float format, LF, UTF-8).**
- `tape_minute.csv`: instrument × minute — `buy_qty, sell_qty, uncl_qty, gap_qty, trades, vwap, bid_qty_5, ask_qty_5, oi, oi_delta, exch_ts_max` (design §2.4).
- `g3_report.json` and `g3_report.txt`: per symbol and per hour: volume-weighted **classified share** (BUY+SELL over BUY+SELL+UNCL, GAP_VOLUME reported separately and excluded from the denominator, and shown with it included), by instrument group (ATM±3 CE, ATM±3 PE, other CE, other PE, FUT), rule mix, delta-size distribution, invariant checks (Σ BUY+SELL+UNCL+GAP == Σ volume deltas exactly; per token and in total), tokens with no packets, gaps from the `ctl` records, and a **G3 verdict** per symbol: PASS if classified share ≥ 50 % in 09:15–10:00 AND ≥ 70 % after 10:00 (option volume only, volume-weighted); FAIL otherwise; NOT EVALUATED if there is too little volume.
- `run_manifest.json`: input file list with sha256, code `git` sha, output file sha256s.

**Where it lives.** Pure logic in new modules under `merdian_compute/tape/` (`minute.py`, `replay.py`; keep them pure: no clock, no randomness, no network, no I/O except through the CLI wrapper); CLI `services/tape_offline/process_day.py`. **Standard library only** (no boto3, kiteconnect, numpy, pandas), **Windows-safe** (path handling, no `resource`, no POSIX-only calls, explicit UTF-8 and `newline="\n"`), streaming (never hold a whole day in memory: target < 300 MB RSS for a 4-million-packet day), progress line every 100k packets. It is **not** installed by `install.sh` and never imported by the runner (add a guard).

## 2. Build (Sonnet), tester-first: must-fail guards and mutants before the code

Fixtures: write a **synthetic segment-day generator** (reuse `tests/rehearsal/feed.py` packet shapes and the real file layout) with **planted answers**: known sides at known times, including a segment boundary inside a burst, a reconnect gap with a volume jump, a stale-timestamp packet, a segment collision file (`_r1`), a duplicate token record, and both rule branches. Ground truth is computed by the generator, not by the code under test.

| Guard | PASS | Mutant (caught 5/5) |
|---|---|---|
| `proc-planted-sides` | recovered BUY/SELL/UNCL quantities equal the planted truth, per minute and per instrument | M-T1A-SIDES-SWAPPED, M-T1A-UNCL-DROPPED |
| `proc-invariant` | BUY+SELL+UNCL+GAP == Σ volume deltas exactly, per token and total | M-T1A-GAP-AS-CLASSIFIED |
| `proc-gap` | volume across a reconnect becomes `GAP_VOLUME`, never BUY/SELL; baseline packet is not a trade | M-T1A-NO-GAP-SPLIT |
| `proc-boundary` | a burst spanning two segments is classified identically to the same burst in one segment | M-T1A-SEGMENT-RESET |
| `proc-order` | shuffled file order and shuffled packet order inside a segment give identical output | M-T1A-ORDER-BY-FILE |
| `proc-deterministic` | two runs produce byte-identical outputs; `run_manifest` hashes match | M-T1A-NONDETERMINISTIC (dict order or timestamp in the output) |
| `proc-g3-verdict` | planted 80 % / 40 % / empty days give PASS / FAIL / NOT EVALUATED | M-T1A-G3-THRESHOLD-OFF |
| `proc-manifest` | `--verify-manifest` fails on a flipped byte | M-T1A-MANIFEST-IGNORED |
| `proc-pure` | AST scan: no `time`/`datetime.now`/`random`/network/boto3/kiteconnect import in the new `merdian_compute/tape/` modules | M-T1A-WALLCLOCK |
| `proc-no-outcomes` | the tool references no `gex_strike_snapshots`, spot-outcome, agreement or lead-time code (text scan) | M-T1A-JOINS-CHAIN |
| `proc-isolated` | not imported by `services/tape_runner/`; not shipped by `install.sh`; stdlib-only imports (AST) | M-T1A-RUNNER-IMPORTS |

Wire into `tests/run_offline.sh` (report step count before → after). Run everything under `ulimit -v 2000000`, each mutant ×5 with its control. Add a **performance check** on a generated 4-million-packet day: wall time and peak RSS (report both; no gate).

## 3. Evidence to report, then stop

- Housekeeping PASS lines; `docs/tape/T1a_plan.md`; files and commit list; branch `tape/t1a-offline` pushed to `staging` only.
- The guard table with results and the 5/5 lines; counts before → after; the performance check.
- **Exact operator commands, PowerShell, for Local** (Windows): fetch the branch and merge to `main`; download the day with `aws s3 sync` to `C:\tape_data\2026-11-02` (NIFTY, SENSEX and session prefixes only); run the processor with `--verify-manifest`; where the outputs land; how to read `g3_report.txt`. The operator's Local Python is 3.12; the engine repo is `C:\GammaEnginePython`.
- Slips in their own section. `/cost` is pasted by the operator.

## Rules (binding)

One CC process; worktree only; no `.env*` reads; never push to `origin`; push only `tape/*` to `staging`; no force push; no database, S3, Dhan, network or production box; no code that places an order, ever; no joins with chain or outcome data; do not touch the running recorder.
