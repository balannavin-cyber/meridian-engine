# CURRENT.md — MERIDIAN Live Session State

> **Living file.** Overwritten at the end of every session to reflect what just happened and what the next session is for.
> Claude reads this immediately after `CLAUDE.md` at session start. It replaces the practice of manually pasting a "session resume block."
> **History.** Every session block before S89 lives in [`docs/registers/CURRENT_history.md`](../registers/CURRENT_history.md) — committed to git, **not** uploaded to project knowledge. Split at the S78 doc-close per **TD-S73-NEW-8**; S78 demoted to history at the S80 doc-close and **S81 at the S83 doc-close**, S82 at the S84 doc-close, **S83 at the S85 doc-close**, **S84 at the S86 doc-close** **S85 at the S87 doc-close** **S86 at the S88 doc-close**, **S87 at the S89 doc-close** and **S88 at the S90 / AM-1 doc-close**, each moved verbatim rather than retyped — the S87 move asserted byte-identical at **19,184 B**, sha256 `52b9364b…` on both sides. **S89 moved at the S91 close**, asserted byte-identical at **8,079 B**, sha256 `e2bec976…` on both sides. **S90 (with the AM-1 post-close block) moved at the S92 close**, asserted byte-identical at **9,482 B**, sha256 `8466bfbb…` on both sides. **S91 / AM-2 moved at the S93 close**, asserted byte-identical at **9,208 B**, sha256 `d5dc4e19…` on both sides. **S92 moved at the S94 close**, asserted byte-identical at **9,049 B**, sha256 `6f45dd8b…` on both sides. **S93 moved at the S95 close**, asserted byte-identical at **8,092 B**, sha256 `c84882be…` on both sides. **S94 moved at the S96 close**, asserted byte-identical at **8,326 B**, sha256 `0537ac73…` on both sides. **S95 moved at the S97 close**, asserted byte-identical at **4,816 B**, sha256 `f63116f5…` on both sides. **S99 (its pointer block, 1,090 B, sha256 `56ab7a26…`) and S100 (7,695 B, sha256 `d11e991b…`) moved at the S101 close (run in S102)**, each asserted byte-identical on both sides. **S100 (its pointer block, 1,738 B, sha256 `e9003302…`) and S101 (5,674 B, sha256 `6a68012f…`) moved at the S102 close (run in S103)**, each asserted byte-identical on both sides. **S101 (its pointer block, 1,116 B, sha256 `7313f892…`) and S102 (7,511 B, sha256 `8c50b1b1…`) moved at the S103 close (run in S104)**, each asserted byte-identical on both sides. **S103 (its pointer block with the S103 rulings, 1968 B, sha256 `771a46c4…`) and S104 (8023 B, sha256 `23ed8d18…`) moved at the S105 close**, each asserted byte-identical on both sides. **S105 (5607 B, sha256 `c0127326…`) moved at the S107 close**, asserted byte-identical on both sides. **S106 (7098 B, sha256 `dcc3961b…`) moved at the S108 close**, asserted byte-identical on both sides. This file carries the current session and one predecessor, and nothing else.

---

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
| Expiry day | MR-EXP / **EXP1** in session (opened 2026-12-01) | none yet; mandate `claude/expiry/expiry_lane_mandate_2026-12-01.md` |

**Project knowledge:** every lane follows `docs/operational/MERDIAN_PK_Protocol_v1.md` — P5 at open, P4 at close, PK delta in its close inputs; the engine runs P6 and records `knowledge_size` here at every close. **At the S108 close: 1,582,883 / 2,000,000 (79.1 %) before the close inputs file, no path twice; about 82 % expected after the Tier A and B refresh**; detail in `docs/research/s108/S108_close_inputs.md`.

## Previous session S107

> *The `NEXT SESSION PICKS UP` list inside this block is as written at the S107 close and is superseded by the S108 list above. Its item 3 is done (step 9 ran 2026-11-26; the eight-check gate was shown; the hook is deployed with its flag off) and the first of item 7's decisions is made (ADR-033 ACCEPTED 2026-11-29); the box-memory decision of item 7 is made too (resized 2026-11-28). Items 1, 2, 4, 5, 6 and 8 and the rest of item 7 are carried in the S108 list, items 5 and 8. This close's merge was `84fbe14` (PR #7).*

**S107 — Saturday 2026-11-21 ≈ 10:00 IST → Thursday 2026-11-26 ≈ 10:30 IST** (engine lane; operator-called close).
The session in which the Board's "Pin" stopped being a net quantity, and in which the engine built a second gamma
calculation beside the first instead of correcting the first. Decision **ADR-033** (PROPOSED, carried out in part);
rulings **S107-A…Q** (`docs/research/s107/rulings_s107.md`); intakes **I-002** (bodies written this close) and
**I-003** (MR-OFL9, MR-S13, MR-PIN3).

**State at close.** Engine `origin/main` was **`6a69dbe`** when this close opened. This close is on branch
**`engine/s107-close`** for the operator to merge: it brings the engine's S107 package from `pin/v2-check`
(`2574709`) to `main` by path (18 files; the pin lane's check files stay on that branch) and the register edits.
**No V1 engine code changed.** Marketview live = **`d7642c2`** (bundle `index-CHOS8H-T.js`), since 2026-11-25
about 18:08 IST; the build it replaced is at `/var/www/marketview.bak-90cb618`.

**What is live that was not before.**

1. **The Board Pin is the gross pin** (`v_gex_pin_gross` over `v_gex_strike_rank_gross`). The earlier pin is
   shown as "Net peak" with its state and conviction. Regime, expansion probability, pin score and the dealer-flow
   simulation are labelled "legacy, unvalidated"; the Flip "experimental". Manual v0.6. **ENH-149.**
2. **`tape_w` can log in** (2026-11-24): password set on the box, login proved, V1–V5 read, E-1 probe passed, E-6
   comments applied. This unblocked the order-flow lane's writer; its first live 2b day is earliest Mon 2026-11-30.

**What is built and not switched on.** Gamma V2 (**ENH-150**): `merdian_compute/gamma_v2.py` (rule v1.2, one gamma
per strike), tables `gex_strike_v2` and `gex_run_v2`, the `p3b2` checker. The stored history is backfilled —
**19,050 runs, 2,679,771 strike rows, 2026-05-25 → 2026-11-25, 0 input errors** — and checked: no failure on any
run; the per-strike recompute from the chain is possible on 10,067 runs and not on the 8,983 whose chain rows are
not stored. The pin lane's independent implementation agrees on 486 chain runs and 313 stored-row runs, and with
the backfilled rows on 156 of 156 fixture runs. **Not approved:** the live writer hook, the `p3b2` job, the
`v_gex2_*` views, any Board tile on V2.

**What was refuted or not met — Assumption Register §D.61 (3 rows) and §D.62 (8 rows).** One gamma per strike is
closer to an own solve than production's per-leg rule on both symbols, and the vendor's gamma is never missing, it
is `0.0` (§D.61.1). The regime gate is computed and stored and nothing found acts on it (§D.61.3). Mine: two
expected values written from belief and given to others to check against (§D.62.1, §D.62.2); a deploy script
without the build settings, caught on staging (§D.62.3); the order-flow note that was to precede a Board pin change
was written after it (§D.62.4); a package committed on another lane's branch (§D.62.5).

**Filed:** 31 TDs (TD-PIN2-NEW-1…13, TD-PIN3-NEW-1…3, TD-OFL9-NEW-1…8, TD-S107-NEW-1…7; one closed at filing) ·
**AR §D.61, §D.62** · **ADR-033** (Decision Index row; next-free `ADR-034+`) · **ENH-149, ENH-150** (next-free
ENH-151) · System Map and Topology **§S107** · Data Inventory **§13** (hand-written) · STREAMS (X1, X3, X10 updated;
X11, X12, R9 added) · tracker **v2.23** · reference **v85** · CLAUDE.md **v1.80** (no rule changed).

## NEXT SESSION PICKS UP

1. **The `script_execution_log` read** (TD-S107-NEW-6; statement in `docs/research/s107/engine_to_pin_LATEST.md`
   §1.4). The pin lane's step 9 uses it. Asked of the operator 2026-11-26; not returned at this close.
2. **The operator's look at the live Board in market hours** with the comparison read of `v_gex_pin_gross`
   (four checks; rollback line in ENH-149). Owed from Thu 2026-11-26 after 09:20 IST; not reported at this close.
3. **Wait for the pin lane's step 9** (V1 against V2 on history), then the operator's decision. Until then build
   nothing on V2. If the decision is to go on: the **eight-check gate** for the writer hook (ENH-150), then the
   `v_gex2_*` views as **one family** (ruling S107-O).
4. **Order-flow lane:** the note on the Board Pin switch is written (`docs/research/s107/`); OFL10 decides the
   `/tape` anchor (STREAMS X1). Still owed by the engine: the E-4 contract INSERTs on the writer-start day and the
   `''` confirmation (X3).
5. **Next Board round** (authored, not run): the Pin detail panel caveat, the "#2" label, manual v0.7
   (TD-PIN3-NEW-3). It needs its own guard and promote with the proxy build settings (TD-S107-NEW-1).
6. **`data_contracts` rows** for the V2 tables and the two gross views (TD-S107-NEW-2): two reads, then the INSERTs.
7. **Operator decisions waiting:** ADR-033 PROPOSED → ACCEPTED or not; the PUBLIC grants on `cron` / `net`
   (TD-S107-NEW-3); whether the signal builder keeps running (TD-PIN2-NEW-10); the production box's memory
   (TD-PIN2-NEW-12).
8. **Carried from S106, untouched in S107:** the Sunday 2026-11-22 08:20 data point on the retail drop and the Dhan
   mint (TD-S106-NEW-7) — not read; rotate `fyers_loader` (TD-FOI1-NEW-1, S1); the MALPHA host-key fix
   (TD-S106-NEW-3); the bucket-scoped S3 policy (TD-S106-NEW-4); the greeks / forward study (ruling R9), now with
   §D.61.1 and §D.61.2 as inputs; the operator's deletion of old `.env` backups and "include administrators" on
   `main` (R6, R7); the Topology L414 second 09:05 schedule, now joined by the Windows refresh failure
   (TD-S107-NEW-4).
9. **Project knowledge:** the PK delta of this close is in `docs/research/s107/S107_close_inputs.md`. PK was at
   85.1 % when the close opened, above the 85 % prune line.

## OPERATOR RULINGS, S107

**All rulings live in `docs/research/s107/rulings_s107.md`**, the single source.

| # | Topic |
|---|---|
| **S107-A** | The regime gate (`trade_allowed`) is a leftover; registers corrected (AR §D.61.3) |
| **S107-B, -D** | The gross rule is the preferred pin; the ten-day shadow is dropped for a daily monitor |
| **S107-C** | Root `.gitignore`: one negation block for `docs/research/` |
| **S107-E** | Fix gamma at the source, one gamma per strike; the gross pin keeps the name "Pin"; no box resize |
| **S107-F…J** (R1–R6) | Versioned isolation (ADR-033); the Board Pin switches now; legacy labels now; dealer wording unchanged; no V2 flip |
| **S107-K, -L, -M, -N** | Backfill yes; the independent check; the order of work; every stored run kept |
| **S107-O, -P, -Q** | Board to V2 by family in one release; an eight-check gate for the writer hook; no Pin Band rebuild, no label changes |

