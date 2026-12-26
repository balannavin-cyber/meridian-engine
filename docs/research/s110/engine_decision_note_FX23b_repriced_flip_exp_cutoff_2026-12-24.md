<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_decision_note_FX23b_repriced_flip_exp_cutoff_2026-12-24.md -->

# Decision note: `v_gex_repriced_flip` takes a guarded `exp` (FX-23b)

Engine lane, Thu 24 Dec 2026, written about 07:45 IST after reading `origin/main` at `9572138`. Not yet in git. **The view is not changed until the condition in section 5 is met and the operator applies the file.**

## 1. Decision

Apply `sql/2026-12-24_fix1_fx23b_repriced_flip_exp_cutoff700.sql` (commit `e011027`, PR #111): a function `public.exp_or_zero(x)` that is `exp(x)` for x at or above -700 and 0 below, and the one `exp(` in `v_gex_repriced_flip` replaced by it. Nothing else in the view changes.

The earlier file with the cut-off at -745 (`33b9cab`) is superseded and is never applied.

## 2. Why

On Wed 23 Dec six cycles lost their `gex_cycle_history` rows for both indices (14:25, 14:35, 14:50, 15:20, 15:25, 15:35 IST) because the view raised `value out of range: underflow`. The view prices every leg at 201 index points; for a far strike with little time left the Gaussian term is too small for a double, and PostgreSQL raises an error where the answer should be 0. The view computes every index before the index filter, so one such leg fails both indices. It is expected again on an afternoon before an expiry; the next is NIFTY, Mon 28 Dec.

## 3. Standing of the change

Ruling S95-D (11 Oct 2026): a break in a built layer is maintenance, fixed under the Change Protocol; parity reopens only if the layer's definition changes. This change does not alter the definition: every term at or above -700 is bit for bit what `exp` gives, and a term below -700 (under 1e-304, against sums of ordinary size) becomes 0 where it was either a negligible value or an error. No ADR amendment is needed. This note is the decision record that the Change Protocol asks for before a production view changes.

## 4. Evidence the engine checked itself

| Check | Result |
|---|---|
| The first draft (cut-off -745) inside the full expression, scratch PostgreSQL 16 | Still raises for arguments -739 to -745; rejected (engine review of 24 Dec) |
| `tests/fx23b_exp_cutoff700_rehearsal.sql`, run by the engine on scratch PostgreSQL 16 | E1 61 of 61 return; E2 20,001 of 20,001; E3 the -745 version raises; E4 0 mismatches against `exp` from 0 to -700; V1 raises before; V2 returns both indices after; V3 the other index identical |
| The SQL file read | One function, grants to the view's four reader roles, PUBLIC and anon revoked; one DO block that refuses unless the live view is the F2 result (length 10301, md5 `aa75c0a9a5fd07043fa4f09171cb5440`) and holds `exp(` exactly once, and checks its own result; a read-back; a rollback file that restores the F2 text and checks its md5 |
| `tests/test_fx23b_parity_tool.py` | Passes in the engine's sandbox (the cell that needs a database is skipped there) |

One cosmetic fault: line 14 of the rehearsal file has an unbalanced quote in an echo line; psql reports it and carries on. No cell is affected.

## 5. Condition before the apply

The fix lane's parity run (`scripts/fx23_parity_repriced_flip.py`, NIFTY free days 3, 12, 17, 21 and 26 Nov, counts only) reports: every run compared has flip and status equal before and after; no error after the change. If any run differs, the apply waits and the engine reads the count.

## 6. Apply

By the operator, as `postgres`, in the Supabase SQL editor, out of market hours and outside a running cycle, one numbered statement a run: statement 1 (function and grants), statement 2 (the DO block), statement 3 (read-back: length 10309, one `exp_or_zero(`, options and ACL as before). Target: before Mon 28 Dec 12:00 IST; Fri 25 Dec is a closed day and the cleanest window.

Rollback: `sql/2026-12-24_fix1_fx23b_repriced_flip_exp_cutoff700_ROLLBACK.sql`.

## 6a. Applied

Condition met: the fix lane's parity run (tool at `05c0bac`, read-only, NIFTY 3, 12, 17 and 26 Nov; 21 Nov is a Saturday and gave no runs) reported runs 339, equal 339, mismatched 0, errors before 0, errors after 0.

Applied by the operator in the Supabase SQL editor on Thu 24 Dec 2026, reported at 07:59 IST, before the 08:30 pre-open readings: statement 1 "Success", statement 2 "Success", statement 3 read-back: length 10309, md5 `e3b0a6c261ca69a9494fee143ed5595c`, `exp_or_zero(` once, options null, ACL `{postgres=arwdDxtm/postgres,authenticated=rm/postgres,service_role=arwdDxtm/postgres,merdian_ro=r/postgres,marketview_ro=r/postgres}` (as expected), 2 rows. The engine had recommended the evening or the closed day; the operator applied in the morning window before any cycle.

The new md5 is the precondition for the next change to this view.

## 7. After the apply

- The six NIFTY rows of 23 Dec are rebuilt with `backfill_cycle.py` (a free day).
- The six SENSEX rows of 23 Dec: a reserved day. **Operator's ruling, 07:46 IST 24 Dec ("lets do this"): rebuilt, after the view is fixed.** Conditions, entered here before the run as the Q1-R access entry: the rebuild is run by the operator with `backfill_cycle.py`; it writes the six `gex_cycle_history` rows for cycles 14:25, 14:35, 14:50, 15:20, 15:25 and 15:35 IST of SENSEX 23 Dec, the same rows the live writer would have written; what is pasted back is counts and cycle times only (rows written, rows refused), no value from any row; nobody reads those rows before the Q1-R look.
- Tech-debt lines owed at the close: the view computes all indices before the filter (one bad leg fails both); a failing optional source costs the whole history row.

## 8. Also reviewed in the same pass

- PR #110 `58e9cfe` (the writer names its failing source): accepted on the diff; live on the box since 07:10 IST 24 Dec.
- PR #112 `d1ce39c` (FX-12, `session_start_ist`): accepted. The engine ran `tests/test_fx12_session_start.py`: PASS. The checker change is live and has no effect until the column exists. Step 1 (the column) may be applied out of hours; step 2 (the values) waits for the FOI and OFL lanes to confirm their intended first grid point.
- FX-11 floor: the halving came from commit `99560c5` (30 Oct, S102: the futures writer captures only the index its cron line names; before, each line wrote both). Deliberate. The 150 floor stands.
