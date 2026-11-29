## Last session

**S108 — Thursday 2026-11-26 ≈ 10:30 IST → Sunday 2026-11-29** (engine lane; documentation prepared on the
operator's request of 29 Nov 21:39 IST).
The session in which gamma V2's rule was settled and its writer was put into the live script with the switch off.
Decision **ADR-033 ACCEPTED with scope** (§10); rulings **S108-A…O** (`docs/research/s108/rulings_s108.md`);
intake **I-004** (no lane closed; four engine-owned items for lanes in session).

**State at close.** Engine `origin/main` is **`b24ff39`** (PR #8, 2026-11-28); the S107 close merged as
**`84fbe14`** (PR #7, 2026-11-26). This close is on branch **`engine/s108-close`** cut from `b24ff39`, for the
operator to merge: 60 new files under `docs/research/s108/`, intake `I004.md`, the patch script with its payload,
and the register edits. **No code changed in this close.** Marketview live = `d7642c2`, unchanged in S108.

**What changed on production in S108.**

1. **The V2 writer hook is in the live gamma script, off** (`compute_gamma_metrics_local.py`, `gamma_v2_writer.py`;
   `cee6654`, `b9ecffa`, PR #8). Deployed to the box 2026-11-28 with `MERDIAN_GAMMA_V2` unset: each run prints
   `gamma_v2_status=DISABLED`. A V2 write is bounded at 10 s. **Mon 30 Nov is the first trading day on the patched
   script.** **ENH-150.**
2. **`gex_run_v2` holds 19,224 runs** to 2026-11-26 (26 Nov written in the gate's check 6 and kept).
3. **The box is t3.medium** (2026-11-28) and its deploy tree is at `b24ff39`; it had been at `0b9aa10`, a week
   behind (TD-S108-NEW-1).
4. **For the futures-OI lane:** table `futures_oi_1m`, role `futoi_w` and two contract rows applied 2026-11-29
   after the engine's review (STREAMS X13). The writer is not yet live.

**What was decided.** ADR-033 accepted: one gamma per strike within 5 % of spot, in session, as a stopgap
(§D.61.2 stands, R9 open). **The guard is unchanged and its question closed; no rule v1.3.** Step 13 stays one
release. The sign of net gamma is not shown as a confident reading near zero. Box work is allowed in market hours
for reads, git and jobs under `ulimit -v`; CPU-heavy jobs stay out until a measured session. The move to Mumbai is
the box only.

**What the two studies found.** Vendor-greeks (frozen 27 Nov, run 29 Nov): the reference gate passed on all four
conventions; **no verdict** on which leg is nearer or on NIFTY far-strike gamma. Guard sensitivity (frozen and run
29 Nov, 19,224 runs, five integrity checks pass): **not material** on either symbol against no guard and two
spot-scaled limits; far-strike gross is 0.71 % / 0.35 % of band gross.

**What was refuted or not met — Assumption Register §D.63 (11 rows).** The deploy tree did not follow `main`
(D.63.1). "The hook catches its exceptions" did not cover a hang; found by reading the caller, fixed before deploy
(D.63.2). The guard removes half of NIFTY's far gross and still does not move a Board figure (D.63.4). Mine: two
percentages written into a record without being computed, corrected within the hour (D.63.7); a database move
answered when the box was asked (D.63.9).

**Filed:** 7 TDs (TD-S108-NEW-1…7) · **AR §D.63** · **ADR-033 §10, status ACCEPTED** (Decision Index annotated;
next-free still `ADR-034+`) · **ENH-150 updated** (next-free ENH-151) · System Map and Topology **§S108** · Data
Inventory **§14** · STREAMS v0.4 (X2, X9, X11, X12 updated; X13 added) · intake **I-004** · tracker **v2.24** ·
reference **v86** · CLAUDE.md **v1.81** (rule 23 annotated by ruling S108-J) · PK Protocol P8 (same ruling).

## NEXT SESSION PICKS UP

1. **Mon 30 Nov, after 15:40 IST: the stage-one check.** In the runner log, every `gamma_v2_status` line of the
   day reads `DISABLED` (about 174: 87 runs per symbol); `gex_run_v2` has no `v2-1.2` row.
2. **Mon 30 Nov, after 16:30 IST (deploy window): stage two**, approved by S108-D. The operator appends
   `MERDIAN_GAMMA_V2=1` to the engine `.env` and reads the value back through `dotenv_values` (never `cat` or
   `grep` the file). First V2 rows: Tue 1 Dec pre-open. Rollback: remove the line.
3. **Tue 1 Dec, after 15:40 IST: checks 3 and 4.** Repeat the per-view fingerprint and compare with
   `docs/research/s108/step11/R2_view_fingerprint_BEFORE_2026-11-27.json`; read the V1 checker rows (R3); run
   `p3b2_sweep` over the day's live rows. Statements are in the gate document. Record the day's `free -m` and CPU
   for the second ruling under S108-J.
4. **Step 12 design, for the operator's approval before anything is built:** the `v_gex2_*` views as one family,
   run and expiry scoping (ADR-021), the near-zero flag (S108-M), expiry day after 15:30 (TD-S108-NEW-4). First
   trace every reader of post-close runs.
5. **`data_contracts` rows** for the V2 tables and the two gross views (TD-S107-NEW-2).
6. **The Mumbai move** (box only): waiting on the operator's four items; then a weekend, by the plan.
7. **Futures-OI lane's first live day:** read the engine's capture logs for 429 or DH-904 beside the writer's
   (shared Dhan quote limit); watch for a refused connection (limit 1 and the pooler).
8. **Carried, untouched in S108:** the `script_execution_log` read (TD-S107-NEW-6); the operator's market-hours look
   at the live Board against `v_gex_pin_gross`; the next Board round (TD-PIN3-NEW-3, TD-S107-NEW-1); the PUBLIC
   grants (TD-S107-NEW-3); the signal builder (TD-PIN2-NEW-10); the E-4 contract INSERTs and the `''` confirmation
   for the order-flow lane (X3); everything in item 8 of the S107 list below.
9. **Project knowledge:** the PK delta is in `docs/research/s108/S108_close_inputs.md`. The engine deletes nothing
   from PK; it lists what can go and the operator deletes.

## OPERATOR RULINGS, S108

**All rulings live in `docs/research/s108/rulings_s108.md`**, the single source.

| # | Topic |
|---|---|
| **S108-A** | Vendor-greeks pre-registration: four amendments before any freeze |
| **S108-B, -C** | Step 11 gate: offline builds; the 26 Nov write kept; D1 only after a scratch rehearsal; a hook timeout required, 10 s |
| **S108-D** | Commit on a branch and test on the box; the hook in two stages; the pre-registration frozen |
| **S108-E, -F** | The operator runs git; the box is upsized; "Mumbai" is the box only |
| **S108-G, -H, -I** | ADR-033 accepted with scope; step 13 one release; no repeat study, a guard study instead |
| **S108-J** | Box work in market hours: reads, git and `ulimit -v` jobs yes; CPU-heavy jobs after a measured session |
| **S108-K, -L** | Guard study frozen; rule v1.2 unchanged, guard closed, no v1.3 |
| **S108-M, -N, -O** | Near-zero caveat; three separate approvals; the definition of done for gamma V2 |

## LANES (Doc Protocol v5.1 Rule 7 — pointers only; the hub register is `docs/registers/STREAMS.md`)

| Lane | Series / open session | Latest close inputs |
|---|---|---|
| Engine (hub) | S / **S109** next | `docs/research/s108/S108_close_inputs.md`; intake `docs/registers/intake/I004.md` |
| Order flow (tape) | MR-OFL / **OFL10** next | `claude/ofl/MR_OFL9_close_inputs.md` (OFL9, 2026-11-24) |
| Retail | MR-S / **S14** in session | `claude/retail/MR_S13_close_inputs.md` (S13, 2026-11-23) |
| Futures OI | MR-FOI / **FOI3** in session | `MR_FOI2_close_inputs.md` (FOI2, 2026-11-19) |
| Board pin | MR-PIN / **PIN4** in session | `docs/research/pin_proof/MR_PIN3_close_inputs.md` (PIN3, 2026-11-25) |
| Parity (reference) | none — build closed 2026-10-09 (ADR-025) | `docs/research/parity_eval/` |

**Project knowledge:** every lane follows `docs/operational/MERDIAN_PK_Protocol_v1.md` — P5 at open, P4 at close, PK delta in its close inputs; the engine runs P6 and records `knowledge_size` here at every close. **At the S108 close: 1,582,883 / 2,000,000 (79.1 %) before the close inputs file, no path twice; about 82 % expected after the Tier A and B refresh**; detail in `docs/research/s108/S108_close_inputs.md`.

