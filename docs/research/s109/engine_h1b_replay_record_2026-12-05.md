<!-- pk: lane=engine; git=meridian-engine:docs/research/s109/engine_h1b_replay_record_2026-12-05.md -->
# H1-B replay acceptance: result record (Sat 2026-12-05, 06:35 to 07:04 IST)

**Spec:** `engine_h1b_build_spec_FROZEN_2026-12-05.md` (v4, frozen 06:32 IST). **Statements:** `h1b_replay.sql` (sha256 `1c1651e9fcc1…`) and `h1b_replay_diag.sql`, both written after the freeze, rehearsed on scratch, run by the operator in the SQL editor on production. Every statement returned counts or summary statistics; none returned a quote, a figure or a wall. **Days:** expiry days from 2026-08-24 to 2026-11-30. Nothing from 2026-12-01 was read.

**Objects under test, as live on production:** `expiry_window_eval` (non-raising version), `v_expiry_move_to_stop`, `v_gex_strike_walls` (md5 `19c976fc…`), `v_gex_strike_rank` (md5 `529d8b8a…`). No `wall.move_to_stop.enabled.*` parameter exists.

## 1. Gates

| Gate | What ran | Result |
|---|---|---|
| A1 | The function against a separate set-based calculation of the forward, the anchor strike and the figure | **PASS.** 2,342 runs on 28 days; 27 post-stop; 2,315 compared; 0 mismatches of any kind (tolerance 1e-6 points); 0 `EVAL_ERROR` |
| A2 | Each status from a purpose-built run | **PASS on scratch only:** 11 of 11 fixture runs equal an independent Python calculation, plus a forced-error run returning `EVAL_ERROR`. Not repeatable on production without writing fixture rows |
| A3 (a) | Existing columns of both changed views hashed before and after, latest run | **PASS.** Hashes equal (256 rows and 2 rows) |
| A3 (b) | Per-run copy of the wall view's body before H1-B against its body now, switch off, `EXCEPT ALL` both ways | **PASS.** 2,342 expiry runs and 1,905 ordinary runs (11 days per index, 9 to 30 Nov): 0 rows differ. The copies equal the live view on the latest run (0, 0, 0, 0) |
| A4 | Downstream readers with null walls | **Open.** A dependent view on scratch shows null and `UNDEFINED`, never a zero. The history writer, Board and Home belong to build steps 4 and 5 |
| A5 | Post-stop runs return no window | **PASS.** 27 runs, 0 violations; 0 runs with a wall and a status other than `OK` |
| A6 | Rollback by the parameter | **PASS on scratch.** On production the parameter does not exist yet |

Both A1 and A3 were shown able to fail on scratch with one mutant each (conversion constant altered on the independent side: 7 mismatches; switch turned on: 10 rows differ each way).

## 2. Reported figures (none gates)

**R1, statuses, 09:20 to 15:24, all 28 days:**

| | NIFTY | SENSEX |
|---|---|---|
| Runs | 1,014 | 1,020 |
| `OK` | 940 | 1,014 |
| `NO_FORWARD` | 73 | 0 |
| `WINDOW_UNSTABLE` | 1 | 6 |
| `ANCHOR_UNSTABLE`, `WINDOW_EMPTY`, `STRIKE_FAR`, `NO_USABLE_QUOTE`, `EVAL_ERROR` | 0 | 0 |

All 73 `NO_FORWARD` runs are NIFTY on 2026-08-25, whose runs have no chain rows stored (the chain table's first row is 2026-08-24 15:30 IST). It is a gap at the start of the table, not a quote failure. NIFTY therefore has 13 usable replay days: 940 of 941 runs `OK`.

**R2 and R3, share of `OK` runs where a wall differs from the full-day window's, 09:20 to 15:24:**

| | NIFTY, all days | NIFTY, without the lane's 3 dates | SENSEX, all days | SENSEX, without |
|---|---|---|---|---|
| Band 1.5 (as live) | 11.5 % (108 of 940) | 10.5 % (91 of 867) | 32.6 % (331 of 1,014) | 32.7 % (284 of 869) |
| Band 1.0 | 32.0 % | 33.7 % | 68.3 % | 67.8 % |
| Band 2.0 | 6.5 % | 5.4 % | 11.4 % | 11.5 % |

The expiry lane's M2 gave 7.6 % and 31.8 % on last-traded prices. The band is reported, not retuned.

**R5, exact open-interest ties at a wall:** 0 of 1,164 NIFTY runs and 0 of 1,178 SENSEX runs, under the full-day window; 0 of 992 and 0 of 1,039 `OK` runs under the new window.

**R4 (ratio to the lane's own solve) and R6 (tape cross-check):** not run. Both need quotes extracted to files.

## 3. Findings not anticipated by the spec

**3.1 The figure is close to a rescaled full-day sigma.** Figure divided by the wall view's sigma, `OK` runs (min / median / max):

| Band | NIFTY | SENSEX |
|---|---|---|
| 09:20–11:59 | 0.504 / 0.554 / 0.588 | 0.499 / 0.551 / 0.596 |
| 12:00–13:59 | 0.437 / 0.489 / 0.528 | 0.426 / 0.485 / 0.517 |
| 14:00–14:59 | 0.384 / 0.442 / 0.468 | 0.385 / 0.439 / 0.467 |
| 15:00–15:24 | 0.246 / 0.420 / 0.453 | 0.350 / 0.417 / 0.430 |

The straddle and the stored ATM volatility are two readings of the same option prices, so the new window is roughly the present one at 55 % of its width in the morning and about 42 % by 15:00. It is not independent evidence about the day.

**3.2 The figure breaks down from the 15:30 slot, the old regime's closing session.** By 5-minute slot, `OK` runs:

| Slot | NIFTY: OK / runs, ratio median, ratio max, runs above 1 | SENSEX |
|---|---|---|
| 15:00 to 15:20 | 13 of 14 each; 0.36 to 0.42; max 0.453; 0 | 13 or 14 of 14; 0.41 to 0.42; max 0.430; 0 |
| 15:25 | 5 of 5; 0.410; 0.441; 0 | 5 of 5; 0.412; 0.462; 0 |
| 15:30 | 4 of 5; 0.463; **1.794**; 1 | 5 of 5; **1.326**; **1.807**; 4 |
| 15:35 | 2 of 5; 0.367; 0.523; 0 | 2 of 5; **1.522**; 1.652; 2 |
| 15:40 | 0 (all `POST_STOP`) | 0 (all `POST_STOP`) |

(15:25 to 15:35 exist on 5 days per index only; before 27 Oct the last run was 15:20.) A figure above the full-day sigma cannot be a move over the minutes that remain. The function reported these runs `OK`: the stability rules test whether walls move inside the quoted spread, and on SENSEX the quotes were tight (width under 1 % of the figure) and the forward rested on 5 strikes. So neither rule, nor a minimum strike count, would have caught them.

Under the timings live from 2026-12-07 the stop is 15:30, so the 15:30 and later slots are `POST_STOP` and return no window. Up to and including 15:25 the replay shows no breakdown. Whether the breakdown moves earlier under the new timings cannot be learned from these days (the limit recorded in the frozen spec).

## 4. Proposed amendment, for the operator's ruling (set after results were seen)

A status `MOVE_ABOVE_FULL_DAY`, with no window, when the figure exceeds the wall view's full-day sigma. Derivation, independent of the results: a move over part of the day cannot exceed a one-sigma move over a whole day at the same volatility. On the replay days it withholds 7 of the 13 `OK` runs in the 15:30 and 15:35 slots and none before 15:30 (highest ratio 0.60). It does not catch a bad figure that stays below the sigma. Because it is proposed after the replay, it enters only as a dated amendment to the frozen spec, by the operator's word, and is to be described as such.

A minimum of three forward strikes was considered and is **not** proposed: the SENSEX breakdown runs had five.

## 5. Cleanup

The throwaway schema `s109_replay` (two per-run copies of the wall view) is to be dropped by the operator after the last read.
