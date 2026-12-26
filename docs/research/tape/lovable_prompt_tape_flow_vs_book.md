# Lovable prompt: /tape flow-vs-book per wall (MR-OFL4, rev Sat 2026-11-07: 17 vectors embedded)

Paste everything below the line into Lovable (project `meridian-connect`). Spec: `claude/tape_live_flow_vs_book_spec_v0.1.md`. Never click Publish in Lovable; staging build and promote are done on the engine box (`--base=/staging/`, guard scan gates the rsync).

The vectors below are the contents of `services/tape_live/tapeLabels.vectors.json` on branch `tape/live-l0` (commit `0a1c681`, tape-staging), reformatted one case per line with no change of values. If the repo file changes, re-embed it; the repo file is authoritative.

---

Extend the existing `/tape` page. Do not touch any other page, the main data client, routing, auth, or environment variables. Reuse the data client the `/tape` page already uses (the same-origin `tape_ro` base path). Add **no** write calls, **no** new keys, **no** direct database URL, and **no** localStorage for data. All requests are GET.

## What to build

A "Flow vs book" section at the top of `/tape`: for the chosen symbol and trading day, two wall cards (CALL wall, PUT wall) and a full-day strip of labels. A notice sits above it, always visible: **"Display only, not evidence."**

### Data (GET only; filter by symbol and trading_day; order by ts_ist)

For **today**, read `tape_live_cycle`, `tape_live_events`, `tape_live_wall`, `tape_live_label`. For **any past day**, read `tape_strike_cycle`, `tape_events`, `tape_chain_runs` (its `call_wall`, `put_wall` and `ts_ist` give the walls) and, if present, `tape_live_label` for that day. Column names are those of the database; do not rename them. If a table returns no rows, show the named empty state in words, never zeros. Poll every 30 seconds on today's view only.

Columns you may use: cycle rows: `symbol, trading_day, expiry, strike, leg, ts_ist, buy_5, sell_5, uncl_5, balance_5, resting_imb, classified_share_5, buy_cum, sell_cum, oi_last, oi_delta_5, minutes_present_5, trades_5`. Event rows: `symbol, expiry, strike, leg, kind (CONC or THIN), ts_ist, side, magnitude`. Wall rows: `ts_ist, call_wall, put_wall`. Label rows: `ts_ist, wall, strike, leg, label, partial, reason, rule_version`. If a column you need is missing from a response, show a visible "column missing" chip naming it, and do not guess.

### Rules: one pure module `src/lib/tapeLabels.ts`

Export two pure functions with no I/O, no clock and no randomness.

`deriveFlags(rows, wall, T)` returns `{ wall_known, in_window, untraded, conc_evaluable, thin_evaluable, C, N }` for the wall's strike K and leg (CE for the CALL wall, PUT wall uses PE), where the window is `ts_ist` in (T minus 15 minutes, T]:
- `wall_known`: a wall row exists for T (for past days, the latest chain run whose `ts_ist` floored to the 5-minute grid is at or before T).
- `in_window`: a cycle row exists at (K, leg, T).
- `untraded`: the sum of `trades_5` at (K, leg) since the open is 0 and T is at or after 10:00.
- `conc_evaluable`: at least 12 cycle rows at (K, leg) before T that day. `thin_evaluable`: the sum of `minutes_present_5` over the strike-leg's cycle rows with `ts_ist` from T minus 25 minutes up to and including T (six bins, covering the trailing 30 minutes) is at least 20. Use cycle-row columns only; the page has no minute-level depth data.
- `C`: any event with `kind = "CONC"` at (K, leg) in the window. `N`: any event with `kind = "THIN"` and `side = "ask"` at (K, leg) in the window.

`labelWall(flags)` returns `{ label, partial, reason }`. Evaluate in this order and stop at the first match:
1. `wall_known` is false: NO_READ, reason "no chain run".
2. `in_window` is false: NO_READ, "wall outside subscribed window".
3. `untraded`: NO_READ, "untraded wall (vendor OI)".
4. `conc_evaluable` and `thin_evaluable`: C and N is HIT; C and not N is ABSORBED; not C and N is THINNING; neither is QUIET. `partial` is false, reason is the empty string.
5. Only `thin_evaluable`: N gives THINNING with `partial` true and reason "flow n/a"; not N gives NO_READ, "flow not yet evaluable".
6. Otherwise NO_READ, "insufficient history".

Add `src/lib/tapeLabels.vectors.json` containing **exactly the 17 cases below, unchanged**, and a test (vitest if the project has it, otherwise a self-check that logs PASS or FAIL per case at load in development builds only) that runs `labelWall` on each flags object and compares `label`, `partial` and `reason` with `expected`. If any case fails, report which, and do not edit the vectors or the rules to make it pass.

```json
{"note":"Rules v1 label vectors. Ids 1-11 are the spec table; 12-17 were added in L0 to separate the order and evaluability checks.","rule_version":"v1","schema":"tape_live_label_vectors_v1","vectors":[
{"id":1,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":true,"thin_evaluable":true,"C":true,"N":true},"expected":{"label":"HIT","partial":false,"reason":""}},
{"id":2,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":true,"thin_evaluable":true,"C":true,"N":false},"expected":{"label":"ABSORBED","partial":false,"reason":""}},
{"id":3,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":true,"thin_evaluable":true,"C":false,"N":true},"expected":{"label":"THINNING","partial":false,"reason":""}},
{"id":4,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":true,"thin_evaluable":true,"C":false,"N":false},"expected":{"label":"QUIET","partial":false,"reason":""}},
{"id":5,"source":"spec","flags":{"wall_known":false,"in_window":true,"untraded":false,"conc_evaluable":true,"thin_evaluable":true,"C":true,"N":true},"expected":{"label":"NO_READ","partial":false,"reason":"no chain run"}},
{"id":6,"source":"spec","flags":{"wall_known":true,"in_window":false,"untraded":false,"conc_evaluable":true,"thin_evaluable":true,"C":true,"N":true},"expected":{"label":"NO_READ","partial":false,"reason":"wall outside subscribed window"}},
{"id":7,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":true,"conc_evaluable":true,"thin_evaluable":true,"C":true,"N":true},"expected":{"label":"NO_READ","partial":false,"reason":"untraded wall (vendor OI)"}},
{"id":8,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":false,"thin_evaluable":true,"C":false,"N":true},"expected":{"label":"THINNING","partial":true,"reason":"flow n/a"}},
{"id":9,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":false,"thin_evaluable":true,"C":false,"N":false},"expected":{"label":"NO_READ","partial":false,"reason":"flow not yet evaluable"}},
{"id":10,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":true,"thin_evaluable":false,"C":true,"N":false},"expected":{"label":"NO_READ","partial":false,"reason":"insufficient history"}},
{"id":11,"source":"spec","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":false,"thin_evaluable":false,"C":false,"N":false},"expected":{"label":"NO_READ","partial":false,"reason":"insufficient history"}},
{"id":12,"source":"L0","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":false,"thin_evaluable":true,"C":true,"N":false},"expected":{"label":"NO_READ","partial":false,"reason":"flow not yet evaluable"}},
{"id":13,"source":"L0","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":false,"thin_evaluable":true,"C":true,"N":true},"expected":{"label":"THINNING","partial":true,"reason":"flow n/a"}},
{"id":14,"source":"L0","flags":{"wall_known":true,"in_window":true,"untraded":false,"conc_evaluable":false,"thin_evaluable":false,"C":true,"N":true},"expected":{"label":"NO_READ","partial":false,"reason":"insufficient history"}},
{"id":15,"source":"L0","flags":{"wall_known":true,"in_window":true,"untraded":true,"conc_evaluable":false,"thin_evaluable":false,"C":false,"N":false},"expected":{"label":"NO_READ","partial":false,"reason":"untraded wall (vendor OI)"}},
{"id":16,"source":"L0","flags":{"wall_known":true,"in_window":false,"untraded":true,"conc_evaluable":true,"thin_evaluable":true,"C":true,"N":true},"expected":{"label":"NO_READ","partial":false,"reason":"wall outside subscribed window"}},
{"id":17,"source":"L0","flags":{"wall_known":false,"in_window":false,"untraded":true,"conc_evaluable":true,"thin_evaluable":true,"C":true,"N":true},"expected":{"label":"NO_READ","partial":false,"reason":"no chain run"}}
]}
```

### Display

- **Wall card** (one per wall): label chip, strike, the leg (CE or PE); small raw flags "T1 flow burst" (C) and "T3 offers thinning" (N), shown as present or absent; then the values: `oi_last`, OI build (sum of `oi_delta_5` over the window), `resting_imb`, `balance_5`, `classified_share_5` (as a percentage, one decimal), `buy_5`, `sell_5`. If the wall strike changed since the previous cycle, show "wall moved from K0". Label colours are neutral and distinct, never red or green: HIT, ABSORBED, THINNING, QUIET each get a different neutral tone; NO_READ is hatched. If `partial` is true, add the reason in small text.
- **Day strip**: one tick per 5-minute cycle from 09:20 to 15:30 for each wall, coloured by label. NO_READ is drawn as a gap, never as QUIET and never as zero. Hover shows time, label, reason and the flags.
- **Stored vs recomputed** (when `tape_live_label` has rows for the day): show a small marker on any cycle where the stored label differs from the label recomputed in the page, with both names on hover. If there are no stored rows, show "no as-seen record for this day".
- **Freshness**: on today's view, a LIVE badge only when the newest `as_of` among live rows is under 7 minutes old and the time is within the session; otherwise a banner "No new cycle since hh:mm". Past days show "Replay" and no badge.
- Every figure carries its unit. Time is IST, 24-hour. Show the symbol and day selectors the page already has.

### Do not

No outcome, spot-price or chain overlays. No trade-recommendation wording ("signal", "buy now", "sell now"); the aggressor buy and sell quantities are data and may be shown as such. No red or green. No predictions. No writes. No third-party scripts. No analytics.

### Done when

The vector test passes 17 of 17; the page renders for a past day from the final tables and for today from the live tables; empty and error states are named in words; `grep` for `anon`, `supabase.co` and `localStorage` in the new files finds nothing.
