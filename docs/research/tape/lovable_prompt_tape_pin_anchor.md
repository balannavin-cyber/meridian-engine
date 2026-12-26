# Lovable prompt: /tape PIN anchor (MR-OFL5, Sat 2026-11-07)

Paste everything below the line into Lovable (project `meridian-connect`, current `main` = `4ea845f`). Spec: `claude/tape_live_flow_vs_book_spec_v0.3.md` section 11. Never click Publish in Lovable; staging build and promote are done on the engine box (`--base=/staging/`, guard scan gates the rsync). Expected change set: `src/pages/TapeFlowBook.tsx`, new `src/lib/tapePin.ts`, new `src/lib/tapePin.vectors.json`, `src/lib/tapeLabels.selfcheck.ts` (extend), possibly `src/pages/Tape.tsx`. No change to `src/lib/tapeLabels.ts`, `tapeLabels.vectors.json`, `tapeClient.ts`, `App.tsx`, `package.json` or any lock file.

---

Extend the Flow-vs-book section of `/tape` with a third anchor, **PIN**. Do not touch any other page, the data client, routing, auth or environment variables. Reuse the same-origin `tape_ro` client the page already uses; GET only; no new keys, no direct database URL, no localStorage for data. **Do not change `src/lib/tapeLabels.ts` or its vectors**; the label rules are frozen.

## Data

For the selected symbol and trading day D, read one more table through the same client: `gex_cycle_history`, columns `run_id, ts, expiry_date, dte, spot, pin_leader_strike, gamma_at_pin, pin_state, held_for_cycles, call_wall_strike, put_wall_strike, max_pain_strike, is_fresh, reconciled_at`, filter `symbol = D's symbol` and `ts >= D 00:00 IST` and `ts < D+1 00:00 IST` (send the bounds as ISO strings with the `+05:30` offset), order by `ts` ascending, paged like the other tables. If the table is unavailable or empty, show the named state in words ("pin source unavailable · <error>" / "no pin rows for this day") and keep the two wall cards exactly as they are. Column names are the database's; do not rename them; if one is missing show the "column missing" chip naming it.

The pin row for grid point T is the latest row whose `ts` floored to the 5-minute grid is at or before T (the same rule the page uses for walls). Join to the page's wall rows by `tape_chain_runs.chain_run_id = gex_cycle_history.run_id`; if `leader_strike` on that tape row differs from `pin_leader_strike`, show a chip "pin differs from tape record (K_tape)" and use `pin_leader_strike`. If `expiry_date` differs from the page's front expiry for the day, show "pin expiry differs" and treat the pin as unavailable for that cycle.

`step` = the smallest positive difference between distinct `strike` values in the day's cycle rows (front expiry).

## One pure module `src/lib/tapePin.ts` (no I/O, no clock, no randomness)

Export:

`pinGate(g)` where `g = { K, dte, pin_state, call_wall, put_wall, spot, step }` (numbers or null; `pin_state` string or null). Returns `{ mode, legs, primary }` with `mode` in `NO_PIN | SUPPRESSED_DTE0 | CONTESTED | OWNED_BOTH | OWNED_BY_CALL | OWNED_BY_PUT | LABEL`, `legs` an array drawn from `["CE","PE"]`, `primary` in `CE | PE | BOTH | UNKNOWN | null`. Evaluate in this order and stop at the first match:
1. `K` is null → `NO_PIN`, legs `[]`, primary `null`.
2. `dte === 0` → `SUPPRESSED_DTE0`, legs `[]`, primary `null`.
3. `pin_state` is not `"STABLE"` and not `"LOCKED"` → `CONTESTED`, legs `[]`, primary `null`.
4. `K === call_wall && K === put_wall` → `OWNED_BOTH`, legs `[]`, primary `null`.
5. `K === call_wall` → `OWNED_BY_CALL`, legs `["PE"]`, primary `"PE"`.
6. `K === put_wall` → `OWNED_BY_PUT`, legs `["CE"]`, primary `"CE"`.
7. otherwise `LABEL`, legs `["CE","PE"]`, primary: `spot` null or `step` null → `"UNKNOWN"`; `spot < K - step/2` → `"CE"`; `spot > K + step/2` → `"PE"`; else `"BOTH"`.

`pinSign(gamma_at_pin)` returns `+1` if `> 0`, `-1` if `< 0`, `0` if `=== 0`, `null` if null.

`pinReadout(sign, label, partial)` returns one string: sign `+1` & ABSORBED → `"flow hit, book held — with the Board's sign"`; `+1` & HIT → `"book gave way — against the Board's sign"`; `-1` & HIT → `"flow hit, book gave way — with the Board's sign"`; `-1` & ABSORBED → `"book held — against the Board's sign"`; any sign & THINNING → `"offers thinning, no concentrated flow"` with `" · flow n/a"` appended when `partial`; any & QUIET → `"both measured, nothing at the pin"`; any & NO_READ → `""` (the card shows the label's reason instead); sign `0` or null with HIT or ABSORBED → `"sign unavailable"`.

Labels for the legs in `legs` come from the existing `deriveFlags` and `labelWall` with `(K, leg)` in place of the wall's strike-leg. Do not reimplement them.

Add `src/lib/tapePin.vectors.json` with **exactly the cases below, unchanged**, and extend the existing development-only self-check to run `pinGate` and `pinReadout` on them, logging PASS/FAIL per id. If a case fails, report which; do not edit the vectors or the functions to make it pass.

```json
{"note":"PIN anchor gate and read-out vectors, v0.3 (MR-OFL5). step 50 = NIFTY, 100 = SENSEX, illustrative.","schema":"tape_pin_vectors_v1","gate":[
{"id":1,"in":{"K":null,"dte":3,"pin_state":"STABLE","call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"NO_PIN","legs":[],"primary":null}},
{"id":2,"in":{"K":24800,"dte":0,"pin_state":"LOCKED","call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"SUPPRESSED_DTE0","legs":[],"primary":null}},
{"id":3,"in":{"K":25000,"dte":0,"pin_state":"STABLE","call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"SUPPRESSED_DTE0","legs":[],"primary":null}},
{"id":4,"in":{"K":24800,"dte":2,"pin_state":"SHIFTING","call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"CONTESTED","legs":[],"primary":null}},
{"id":5,"in":{"K":24800,"dte":2,"pin_state":null,"call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"CONTESTED","legs":[],"primary":null}},
{"id":6,"in":{"K":24800,"dte":2,"pin_state":"STABLE","call_wall":24800,"put_wall":24800,"spot":24700,"step":50},"expected":{"mode":"OWNED_BOTH","legs":[],"primary":null}},
{"id":7,"in":{"K":25000,"dte":2,"pin_state":"STABLE","call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"OWNED_BY_CALL","legs":["PE"],"primary":"PE"}},
{"id":8,"in":{"K":24500,"dte":2,"pin_state":"LOCKED","call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"OWNED_BY_PUT","legs":["CE"],"primary":"CE"}},
{"id":9,"in":{"K":24800,"dte":2,"pin_state":"STABLE","call_wall":25000,"put_wall":24500,"spot":24700,"step":50},"expected":{"mode":"LABEL","legs":["CE","PE"],"primary":"CE"}},
{"id":10,"in":{"K":24800,"dte":2,"pin_state":"STABLE","call_wall":25000,"put_wall":24500,"spot":24900,"step":50},"expected":{"mode":"LABEL","legs":["CE","PE"],"primary":"PE"}},
{"id":11,"in":{"K":24800,"dte":2,"pin_state":"LOCKED","call_wall":25000,"put_wall":24500,"spot":24820,"step":50},"expected":{"mode":"LABEL","legs":["CE","PE"],"primary":"BOTH"}},
{"id":12,"in":{"K":24800,"dte":2,"pin_state":"STABLE","call_wall":25000,"put_wall":24500,"spot":null,"step":50},"expected":{"mode":"LABEL","legs":["CE","PE"],"primary":"UNKNOWN"}},
{"id":13,"in":{"K":78000,"dte":1,"pin_state":"STABLE","call_wall":79000,"put_wall":77000,"spot":77949,"step":100},"expected":{"mode":"LABEL","legs":["CE","PE"],"primary":"CE"}},
{"id":14,"in":{"K":78000,"dte":1,"pin_state":"STABLE","call_wall":79000,"put_wall":77000,"spot":77950,"step":100},"expected":{"mode":"LABEL","legs":["CE","PE"],"primary":"BOTH"}}
],"readout":[
{"id":1,"in":{"sign":1,"label":"ABSORBED","partial":false},"expected":"flow hit, book held — with the Board's sign"},
{"id":2,"in":{"sign":1,"label":"HIT","partial":false},"expected":"book gave way — against the Board's sign"},
{"id":3,"in":{"sign":-1,"label":"HIT","partial":false},"expected":"flow hit, book gave way — with the Board's sign"},
{"id":4,"in":{"sign":-1,"label":"ABSORBED","partial":false},"expected":"book held — against the Board's sign"},
{"id":5,"in":{"sign":1,"label":"THINNING","partial":false},"expected":"offers thinning, no concentrated flow"},
{"id":6,"in":{"sign":-1,"label":"THINNING","partial":true},"expected":"offers thinning, no concentrated flow · flow n/a"},
{"id":7,"in":{"sign":1,"label":"QUIET","partial":false},"expected":"both measured, nothing at the pin"},
{"id":8,"in":{"sign":-1,"label":"NO_READ","partial":false},"expected":""},
{"id":9,"in":{"sign":0,"label":"HIT","partial":false},"expected":"sign unavailable"},
{"id":10,"in":{"sign":null,"label":"ABSORBED","partial":false},"expected":"sign unavailable"}
]}
```

## Display

- **PIN card**, third beside CALL wall and PUT wall: header "PIN" · strike · sign word (`+` → "dampening", `−` → "amplifying", else "sign n/a") · `pin_state` · "held n cycles" · "live" or "reconciled" (by `reconciled_at`) · "DTE n". When owned, the pill "≡ CALL OI WALL" / "≡ PUT OI WALL" / both. The approach line: "CE faces price" / "PE faces price" / "at the pin" / "approach unknown". Then, for each leg in `legs`: the label chip, the T1/T3 flags, the same display values the wall cards show (`oi_last`, OI build, `resting_imb`, `balance_5`, `classified_share_5`, `buy_5`, `sell_5`), and the read-out line from `pinReadout`. For modes other than LABEL / OWNED_*, show the mode's text instead of labels: "no pin on this run", "pin label suppressed at 0 DTE", "pin contested" (with state and held n).
- **Strip "PIN"** under the two wall strips: one tick per cycle 09:20–15:30 showing the primary leg's label (BOTH → top half CE, bottom half PE). Gated cycles (NO_PIN, SUPPRESSED_DTE0, CONTESTED, OWNED_BOTH) are gaps with a **different hatch** from NO_READ, mode on hover. Hover shows both legs' labels, sign, state and the read-out.
- "pin moved from K0" when `pin_leader_strike` changes between consecutive grid points.
- Chips: "pin differs from tape record (K)", "pin expiry differs", "column missing: <name>", "pin source unavailable · <error>".
- Neutral colours only, never red or green; every figure with its unit; IST 24-hour.

## Do not

- No tally, count, percentage or summary of with/against across cycles or days, anywhere on the page or in hover text. Per-cycle only.
- No max-pain or pin-band line called "pin"; `max_pain_strike` is read only to assert it is never shown as the pin.
- No outcome, spot-price or chain overlays; `spot` is used for the approach leg only and is not drawn.
- No trade-recommendation wording, no predictions, no writes, no third-party scripts, no analytics.

## Done when

The existing 17 label vectors still pass; the 14 gate and 10 read-out vectors pass; the PIN card and strip render for a past day; every empty/error state is named in words; `grep` for `anon`, `supabase.co`, `localStorage` in the new files finds nothing; `src/lib/tapeLabels.ts` and `tapeLabels.vectors.json` are byte-identical to `4ea845f`.
