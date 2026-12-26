<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_review_FX23_repriced_flip_underflow_2026-12-24.md -->

# Engine review of FX-23 (the underflow in `v_gex_repriced_flip`)

Engine lane, Thu 24 Dec 2026, written after the fix lane's note of about 07:00 IST. Reviewed after the merge (PR #110, `main` `5ada0d5`), read from `origin/main`. Not yet in git.

## 1. The incident

Wed 23 Dec, cycles 14:25, 14:35, 14:50, 15:20, 15:25 and 15:35 IST: `write_gex_cycle_history_local.py` ended DATA_ERROR for both indices with `value out of range: underflow`. Six `gex_cycle_history` rows an index were lost; no other step failed. The step failed on no other day from 8 to 22 Dec. Evidence: access addendum 31.

## 2. Commit `58e9cfe` (the writer names the failing source): accepted

`build_row` wraps its source reads; a failure raises `SourceReadError "<relation> [<symbol> <expiry>]: <original text>"`. The engine read the diff. The engine could not run `tests/test_fx23_build_row_names_source.py` in its sandbox (the `supabase` package is absent there); the fix lane reports it passed on the operator's Local. It reaches production at the next pull on the box, in the capture-path window.

## 3. Commit `33b9cab` (the SQL): cause accepted, **the fix as drafted is not to be applied**

The cause is right: the view's one `exp(-0.5 * d1^2)` raises 22003 when its result is exactly zero.

The drafted function returns 0 below -745 and calls `exp` from -745 up. That leaves a band. In PostgreSQL, multiplying or dividing two non-zero doubles also raises 22003 when the result rounds to zero. The view divides the `exp` term by `sqrt(2 pi)` and then by `s * sigma * sqrt(t)` before it multiplies by open interest. A term just above the smallest double is pushed to zero by those divisions.

Measured by the engine on a scratch PostgreSQL 16, with the drafted function inside the view's full expression (s 85,000, sigma 0.10, t one day, open interest 100,000):

| Argument of exp | Result |
|---|---|
| -700, -730, -736, -737, -738 | a value |
| -739, -740, -742, -744, -745 | `ERROR: value out of range: underflow` |

So arguments from about -738.5 to -745 (|d1| about 38.43 to 38.60) still fail. Across the 201-point sweep a far leg's d1 moves by about 0.2 a point when sigma times root-t is 0.005, so a leg that crosses 38.6 will usually land in that band at some point. The drafted fix would leave most of the failures in place.

The fix lane's rehearsal did not catch it because its test leg sits below -745, and its parity cell checks the function alone, not the whole expression.

**Asked:** the cut-off at -700 (`exp(-700)` is about 1e-304). The engine ran the whole expression with that cut-off for arguments 0 to -2000 in steps of 0.1 with harsh factors (s 90,000, sigma 5, t 0.2, open interest 1): 20,001 of 20,001 returned a value. A rehearsal cell for every integer argument from -700 to -760 through the **full** expression. The parity statement reworded: terms between `exp(-745)` and `exp(-700)` now become 0, each under 1e-304, against a sum of ordinary size; and the view's output compared before and after on stored free-day runs (flip and status equal).

## 4. Other points

- Today (SENSEX expiry day): the view takes only legs with `dte > 0`, so SENSEX's expiring legs are not in the sweep. Next exposure by the fix lane's reading: Mon 28 Dec afternoon (NIFTY).
- The rebuild of the twelve rows waits for the view fix. NIFTY 23 Dec is free. SENSEX 23 Dec is reserved: the operator rules whether its six rows are written before the Q1-R look.
- The decision note for the view change is filed by the engine once the corrected SQL is in git.
