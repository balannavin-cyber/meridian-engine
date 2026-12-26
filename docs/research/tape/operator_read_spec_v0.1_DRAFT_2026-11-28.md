<!-- pk: lane=ofl; git=meridian-engine:docs/research/tape/operator_read_spec_v0.1_DRAFT_2026-11-28.md -->
# Operator reads on `/tape`: spec v0.1 (MR-OFL, Sat 2026-11-28 ~10:35 IST)

**Status: DRAFT for the operator's ruling (task R2 in `operator_reads_task_order_2026-11-28.md`). Nothing is built.** Advisor's proposal throughout; section 6 lists what needs a ruling.

## 1. Principles

- **Operator-only.** Reads may be predictive and prescriptive (operator, 2026-10-31 and 2026-11-28). No subscriber view.
- **Templated.** A read is a pure function of rows the page already shows at cycle T. Same inputs, same sentence. Tested with vectors, like `labelWall`.
- **As-seen record.** Each read is stored once, insert-only, with its inputs and version. Never updated.
- **Scoring wall unchanged.** The v0.4 scorer never reads reads. No read-vs-outcome comparison on days from 2026-11-05 before the December run, and none before the read pre-registration (R9) is hashed. Each read names its outcome rule now, so the rule exists before any outcome is looked at.
- **No new threshold from outcomes.** The three constants below (one strike step, two strike steps, 14:00) are fixed here from the exploration prompt's definitions and the expiry read in it, before any comparison.

## 2. Inputs at cycle T (per symbol)

From the live rows: both wall strikes and labels (`tape_live_wall`, `tape_live_label`), each label's run length in cycles, `resting_imb`, `balance_5`, `classified_share_5`, THIN and CONC events in (T-15, T]. From the Board's pin row for the same grid point (`gex_cycle_history`): `spot`, `pin_leader_strike`, `sign(gamma_at_pin)`, `pin_state`, `held_for_cycles`, `dte`. `step` = smallest positive difference between distinct strikes in the day's cycle rows (as `pinGate`).

**Open (Q-R1):** the writer reads `gex_strike_snapshots` today. I have not confirmed it reads `gex_cycle_history` or spot. If it does not, `wall_test`, `expiry_afternoon` and `risk` need one more read-only query per cycle.

## 3. Read types

| Type | Fires when | Sentence (template) | Outcome rule (for later scoring) |
|---|---|---|---|
| `summary` | every cycle with a chain run, 09:30-15:25 | "{SYM} {T}: call wall {Kc} {label_c} for {n_c} cycles; put wall {Kp} {label_p} for {n_p} cycles. Lean: {lean}." | none (context) |
| `wall_test` | `abs(spot - K) <= step` for a wall K | "Spot {spot} is testing the {call/put} wall {K}: {label}. Expect it to {hold / give}." | OR-WT1: held = a pivot within 30 min; gave = a sustained move through (exploration Part C rules) |
| `expiry_afternoon` | `dte = 0` and T >= 14:00 | "Expiry: pin {K}, {dampening/amplifying}, {pin_state} for {n} cycles; spot {d} points away. Expect the close within one step of {K}." or "No pin call: {reason}." | OR-EX1: `abs(close - K) <= step` |
| `risk` | a wall's label is HIT or THINNING and `abs(spot - K) <= 2 * step` | "Avoid or cut shorts at {K} {leg}: {label}, spot {d} points away." | OR-RK1: a sustained move through K within 60 min |
| `between_runs` | not live in v0.1 (section 5) | | |

**`wall_test` call by label:** ABSORBED -> hold. HIT -> give. THINNING -> give (lower confidence; text says "offers thinning"). QUIET -> hold, low conviction (Q-R3). NO_READ -> "no call: {reason}".

**`expiry_afternoon` call:** a pin call only when the sign is + and `pin_state` is STABLE or LOCKED; otherwise "no pin call" with the reason. This read is separate from the page's pin label, which stays suppressed at 0 DTE.

**`summary` lean (call label, put label):**

| Call wall | Put wall | Lean |
|---|---|---|
| ABSORBED or QUIET | ABSORBED or QUIET | range between the walls |
| HIT or THINNING | ABSORBED or QUIET | upside open above {Kc} |
| ABSORBED or QUIET | HIT or THINNING | downside open below {Kp} |
| HIT or THINNING | HIT or THINNING | both walls giving; expect expansion, no direction |
| NO_READ on either | any | no lean |

## 4. Storage (for R3; the engine stream authors the SQL)

`tape_live_read`: `symbol`, `trading_day`, `ts_ist`, `read_type`, `read_version`, `text`, `inputs` jsonb, `outcome_rule`, `as_of`, `live_run_id`. PK `(symbol, trading_day, ts_ist, read_type, read_version)`. `tape_w`: INSERT only, today-only RLS. `ON CONFLICT DO NOTHING`, first wins. `tape_ro` SELECT for the page. A `data_contracts` row on the first write day.

## 5. Not in v0.1

- **`between_runs`.** The live runner works on 5-minute segments, the same cadence as the chain, so there is no live tape inside a cycle. It can be computed at end of day from the 1-minute table. Deferred (Q-R4).
- **Free-text commentary** on top of the templates.
- **Any tally** of reads against outcomes (R-E.6 and the scoring wall).
- **The paper book** (R10).

## 6. Rulings needed (R2)

- **Q-R1.** If the writer lacks spot and the pin row: allow one more read-only query per cycle?
- **Q-R2.** The lean table and sentence wording in section 3: accept or change.
- **Q-R3.** QUIET at a wall test: "hold, low conviction", or no call.
- **Q-R4.** `between_runs` deferred to an end-of-day computation: accept.
- **Q-R5.** `summary` every cycle, or only when a label or wall changes.
- **Q-R6.** The table shape in section 4.
