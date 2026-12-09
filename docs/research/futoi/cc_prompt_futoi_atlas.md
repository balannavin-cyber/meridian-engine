# CC prompt: chain + futures OI exploration atlas (read-only; MR-FOI2, written Wed 2026-11-18)

**What this is.** Phase 1 of the two-phase plan the operator accepted on 2026-11-18: explore freely on the already-read year (2025-04-01 to 2026-03-30, NIFTY), then pre-register at most two or three candidates and test each once on 2026-04 onward. **The atlas is exploration. It carries no verdict and proves nothing.** It exists because the lane so far tested only its own hedging thesis (Stage 1, M1, M2) and never looked at what a practitioner reads: build-up classes and their transitions, basis against its usual level, large moves on any day, and walls.

Run on the production box in the existing CC session (`~/meridian-cc`), after 15:40 IST. Database only through `bin/roq.sh` as `merdian_ro`. Nothing here needs the `fyers_*` tables.

Prompt to paste:

```
READ-ONLY EXPLORATION RUN ("the atlas"). Same standing rules as the M1/M2 run: files only under docs/research/futoi/atlas/ (new folder); no commit, push or branch; no database write; every query through bin/roq.sh as merdian_ro on stdin, one session per query, 30 s timeout never raised; every Python process under ulimit -v 700000; one heavy job at a time; do not touch ~/meridian-engine. Do not edit or re-hash anything in the closed M1/M2 run (docs/research/futoi/*.md, SHA256SUMS). You may import futoi_lib.py and reuse data/*.csv read-only.

This is EXPLORATION, not a test. No verdicts, no "significant", no thresholds passed or failed. Every table says "exploratory". Window: 2025-04-01 to 2026-03-30, NIFTY only. Nothing after 2026-03-30 is read (keep the date guard). Vendor clock as-is (:59 stamps), no conversion. The 15:30 bar is never used. Futures expiry days and the session after are flagged, not dropped: report every table with and without them.

Definitions (fixed for this run; anything unclear, choose the simplest reading, record it in a READINGS list, do not ask):
- P = series-1 futures close. S = spot close. F = futures OI series 1+2+3 (None if any missing). F1 = series-1 OI alone. Run every OI-based cut on F (primary) and F1 (secondary).
- Class over a window, from sign(dP) and sign(dOI): LB (+,+) long build-up, SC (+,-) short covering, SB (-,+) short build-up, LU (-,-) long unwinding, FLAT if either is zero. "Strong" = |dP| and |dOI| both above that time-slot's median.
- Forward outcomes from the end of a window, on P: return over next 30 min, next 60 min, to 15:29:59, to next session's 15:29:59; forward range (high-low)/P over next 60 min and to the close. Continuation = sign(dP) x forward return, in bp.
- No lookahead: every conditioning value must be known at or before the minute the outcome starts. State the two timestamps for each study.

STUDY A - class anatomy.
A1. Non-overlapping windows of 15, 30 and 60 min from 09:15. Per class (all, and strong only): n windows, n sessions, mean and median of each forward outcome in bp, hit rate of continuation, by time of day (to 11:30 / 11:30-13:30 / after 13:30).
A2. Transitions: for consecutive windows, the 4x4 table of (previous class -> current class) with the next window's continuation. Call out SC -> LB and LU -> SB explicitly.
A3. Day level: class from close-to-close dP and dOI; outcome next session's return, continuation and range. Also runs of the same day class (length 1, 2, 3+).

STUDY B - basis against its usual level.
b = P - S in bp of S, at 10:00:59, 12:00:59, 14:00:59 and 15:29:59. Norm = median b at the same number of trading days to series-1 expiry and the same clock time, computed leaving out the session's own expiry cycle. dev = b - norm. Report dev by quintile against: return from that minute to the close, next-session return, next-session range. Spearman for each. Use the 12 futures expiry dates of the M1/M2 run.

STUDY C - large moves on any day.
C1. Days: top decile of |close-to-close return| and, separately, of intraday range. C2. Windows: top 5 % of |30-min return| among non-overlapping windows.
For each set against all other days/windows: BEFORE - dOI over the prior 60 min and prior session, basis dev (study B), and g (net/gross gamma) from data/m2_windows.csv where the session has it; DURING - the class; AFTER - continuation over 30 min, 60 min, to the close, next session. Report distributions side by side and a rank-biserial effect size for each BEFORE variable (does it separate large moves from the rest).
C3. Moves on build-up vs moves on covering/unwinding: for large windows, continuation by class.

STUDY D - walls from the chain, read with futures OI.
Walls are fixed from the PRIOR session's close, front expiry (nearest expiry_date >= today): call wall = strike with the largest CE OI at or above the prior spot close; put wall = largest PE OI at or below. One small extraction per session if data/ does not already hold it.
Approach = first minute S comes within 0.15 % of a wall from the inside. Outcome: BREAK if S at 15:29:59 is beyond the wall by >= 0.10 %, else HOLD; also the maximum excursion beyond. Condition on: dF and dF1 over the 30 min before the approach (rising / falling, and terciles). D2: the change in OI at the wall strike itself over the same 30 min (one two-instrument extraction per approach session), giving a 2x2 with futures OI. Repeat at approach bands 0.10 % and 0.25 %.

Statistics. Every cell: n, n sessions, effect in bp (or rate), and a session-clustered percentile bootstrap 95 % interval (2,000 resamples, seed 20261118). Intervals are descriptive.

Checks before any table (Rule 0, each must be able to fail):
K1. Planted signal: on a copy of the windows with outcomes shuffled across sessions, the class tables show continuation near zero; with +5 bp added to LB outcomes only, A1 recovers about +5 bp on LB and nothing elsewhere.
K2. Stage 1 cross-check: print A1's 15-min LB minus SB 30-min mean beside the Stage 1 figure (-0.35 bp NIFTY) and explain any difference from definitions; do not tune to match.
K3. Lookahead: for each study print one fully worked example row with every timestamp.
If K1 fails, stop and write atlas/STOPPED.md.

Output, under docs/research/futoi/atlas/:
- futoi_atlas_2026-11-18.md. First line: "Exploration. No verdict. Nothing here is a finding until confirmed once on unseen data." Then per study: what was computed, the tables, units on every figure, denominators on every count.
- A CUTS LEDGER: the total number of cells computed, by study. Then the expected number of intervals excluding zero by chance alone at 5 %, beside the number observed.
- A SHORTLIST: the ten cells with the largest effect whose interval excludes zero and n sessions >= 20, each with its study, definition, n, effect, interval, and whether it holds on both F and F1, in both half-years (Apr-Sep 2025, Oct 2025-Mar 2026), and with expiry days removed. Say plainly that a shortlist drawn from many cuts is biased upward.
- READINGS, NOT VERIFIED, code, SQL, CSVs, and atlas/SHA256SUMS (this folder only).
Do not interpret beyond the tables. Do not propose trades. When done, print the cuts ledger, the shortlist and the path of every file written.
```

## Operator notes

- Phase 2 is not started by this prompt. Candidates are chosen by the operator from the shortlist, pre-registered with a cost threshold and the number of looks, and tested once on 2026-04 to 2026-07 (2026-08 to 2026-10 held in reserve). Futures-only candidates can use `fyers_futures_bars_1m` (validated against the vendor series, `futoi_fyers_oi_validation_2026-11-18.md`); wall candidates need the Fyers chain, which ends 2026-08-28 and is unverified.
- NIFTY only: the vendor SENSEX futures series covers 5 months.
- All band and decile choices in studies C and D are arbitrary starting points; that is acceptable in exploration and is why nothing here is a finding.
