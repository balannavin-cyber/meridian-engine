# Tape live flow-vs-book: spec v0.3 — the PIN anchor (MR-OFL5, Sat 2026-11-07, morning IST)

**Status: DRAFT for operator review.** Adds one anchor to v0.2 (sha256 `1d4e5acae2961a3d21fac8b287f0c9fa360a1972a41b7417c866b78e94f6dea6`, approved 2026-11-07 07:04 IST). Everything in v0.2 stands; this file is v0.2 plus section 11. Reasoning: `claude/engine_note_tape_pin_anchor_2026-11-07.md` (engine stream, S105). Rulings: `rulings_mr_ofl5.md` R-E.1-R-E.7, G-1. Display only, never scored; rules v1 and the 17 vectors unchanged; no threshold added.

## 11. The PIN anchor

### 11.1 What it is

The Board pin: `v_gex_strike_rank` rank 1 = `gex_cycle_history.pin_leader_strike` = T1b `leader_strike`, on the same `run_id`. A strike, not a side, so both legs are read. It is the only Board level with a sign (`sign(gamma_at_pin)`: + dampening, − amplifying), and that sign is what the tape label at the pin is compared with. Max pain and the pin band are different objects and are never called "the pin" on `/tape`.

### 11.2 Source and clock

- Table `gex_cycle_history` (engine), `SELECT` granted to `tape_ro` 2026-11-07 (G-1; RLS off). Columns used: `run_id, ts, expiry_date, dte, spot, pin_leader_strike, gamma_at_pin, pin_state, held_for_cycles, call_wall_strike, put_wall_strike, max_pain_strike, is_fresh, reconciled_at`.
- Day filter: `ts` in [D 00:00 IST, D+1 00:00 IST) for trading day D. Grid rule as for the walls: the pin row for grid point T is the latest row whose `ts` floored to the 5-minute grid is ≤ T.
- Join to the tape record: `tape_chain_runs.chain_run_id = gex_cycle_history.run_id`. If `leader_strike` ≠ `pin_leader_strike` on the same run, the card shows "pin differs from tape record (K_tape)" and uses `gex_cycle_history`.
- Rows are live until `reconciled_at` is set (the reconciler finalises the previous trading day at 16:25 IST); the card prints "live" or "reconciled".
- `expiry_date` must equal the page's front expiry for the day; otherwise a "pin expiry differs" chip and no pin label.

### 11.3 Gate (pure function `pinGate`, page logic; vectors in the Lovable prompt)

Inputs: `K` (pin strike or null), `dte`, `pin_state`, `call_wall`, `put_wall` (same run row), `spot` (same row, may be null), `step` (smallest positive difference between distinct strikes in the day's cycle rows).

First match:
1. `K` null → `NO_PIN` (card: "no pin on this run").
2. `dte = 0` → `SUPPRESSED_DTE0` (card: strike, sign, "pin label suppressed at 0 DTE").
3. `pin_state` not in {STABLE, LOCKED} → `CONTESTED` (card: strike, sign, state, held n; no label; runner-up strike is not available to the page, see owed).
4. `K = call_wall` and `K = put_wall` → `OWNED_BOTH` (card: "≡ CALL OI WALL ≡ PUT OI WALL", sign only, no label).
5. `K = call_wall` → `OWNED_BY_CALL`: legs to label = [PE]; card "≡ CALL OI WALL".
6. `K = put_wall` → `OWNED_BY_PUT`: legs = [CE]; card "≡ PUT OI WALL".
7. otherwise `LABEL`: legs = [CE, PE]; primary leg by approach: `spot < K − step/2` → CE; `spot > K + step/2` → PE; within `step/2` → BOTH ("at the pin"); `spot` null → UNKNOWN (both shown, no primary).

Labels for the legs to label come from `deriveFlags` + `labelWall` unchanged, with the wall argument replaced by (K, leg).

### 11.4 Read-out (pure function `pinReadout(sign, label, partial)`; no trade words, no prediction)

| sign | label | text |
|---|---|---|
| + | ABSORBED | flow hit, book held — with the Board's sign |
| + | HIT | book gave way — against the Board's sign |
| − | HIT | flow hit, book gave way — with the Board's sign |
| − | ABSORBED | book held — against the Board's sign |
| any | THINNING | offers thinning, no concentrated flow (partial: "flow n/a") |
| any | QUIET | both measured, nothing at the pin |
| any | NO_READ | the reason |
| 0 or null | any | sign unavailable |

The with/against comparison is per cycle, on the card and on hover. **No tally of with/against across cycles or days is drawn** (R-E.6): that tally is the H-C 2x2 and is not computed before H-C is hashed.

### 11.5 Display

- Third card "PIN" beside the two wall cards: strike, sign word, `pin_state` and `held_for_cycles`, live/reconciled, DTE stratum, the ≡ pill when owned, the approach ("CE faces price" / "PE faces price" / "at the pin"), then per leg to label: label chip, T1/T3 flags, the same display values as the wall cards, and the read-out line. Gate modes other than LABEL show their text instead of a label.
- Strip: one "PIN" strip showing the primary leg's label (BOTH → CE on top half, PE on bottom half of the tick); gated cycles drawn as a gap with a distinct hatch and the gate mode on hover; hover shows both legs, sign and read-out.
- Marker "pin moved from K0" when `pin_leader_strike` changes between consecutive grid points (same rule as "wall moved").
- Colours neutral, never red/green. "Display only, not evidence." unchanged.

### 11.6 Acceptance (staging, counts only)

The box counter (`/tmp/count_tape_labels.ts`) extended with the PIN anchor: per symbol-day, gate-mode counts (NO_PIN / SUPPRESSED_DTE0 / CONTESTED / OWNED_BOTH / OWNED_BY_CALL / OWNED_BY_PUT / LABEL), and for LABEL cycles the label counts per leg. Expected values are computed by the counter from the same rows, never recalled; the page's tallies must equal them. SENSEX 2026-11-05 must show 150 SUPPRESSED_DTE0 (all 87 runs at DTE 0). Promote only on the operator's GO.

### 11.7 Owed / unverified

1. Runner-up strike for the CONTESTED case (engine column or a grant on `v_gex_strike_rank`).
2. `data_contracts` read-back after G-1.
3. Live mode (today): the same `gex_cycle_history` live rows; `tape_live_wall` at L2 does not carry the pin — W writes `leader_strike` into `tape_live_wall` at L2 (DDL addendum), or the page keeps reading `gex_cycle_history` for the pin on live days. Decide at L2.
4. Whether `spot` on the `gex_cycle_history` row is the run's spot or the cycle's; both are ≤ 5 min from T and the approach rule tolerates either.
