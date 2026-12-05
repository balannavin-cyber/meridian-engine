
## §S109 — Session 109: gamma V2 writes live beside V1; an expiry status on every pin read; an expiry-day wall window built and switched off; India VIX from Dhan; the market's new timings (2026-11-30 → 12-05)

Additive. Nothing above is edited. Rulings `docs/research/s109/rulings_s109.md`; ENH-150 (update), ENH-151, ENH-152.

**§A — code on `main` (merge commits in brackets).**

| Component | Kind | What changed | State |
|---|---|---|---|
| `compute_gamma_metrics_local.py` + `gamma_v2_writer.py` | compute hook | No code change. `MERDIAN_GAMMA_V2=1` set in the engine `.env` on 2026-12-01 06:11 IST | **V2 rows written every cycle from the 08:30 run of 1 Dec**, stamp `v2-1.2` |
| `capture_spot_1m_v2.py` | capture | The close guard is chosen by date: last kept bar 15:14 before 2026-12-07, 15:29 from it (`de9ca68`, PR #11 `3722841`) | deployed 4 Dec 07:21 IST |
| `compute_volatility_metrics_local.py` | compute | Fallback read uses a filter the client passes through; the VIX fetch tries twice, not fifteen times (`f6ab41a`, PR #12 `30b6b71`). VIX source is Dhan first, then the last stored value (`34809e8`, PR #13 `6e6d266`; reverted `dbe0396`, restored `f32463b`) | live; the box's code did not change during the revert and restore |
| `fetch_india_vix_dhan.py` | new module | India VIX from Dhan, exchange `NSE`, segment `I`, security id `21` (read from `dhan_scripmaster` on 4 Dec) | live |
| `check_contracts_shadow.py` | monitor | An intraday product is bounded by timestamp whatever its time column is called (`7c58cbc`, PR #16 `a5ad99d`). Output before and after identical on 4 Dec | live |
| `write_gex_cycle_history_local.py` | writer | `fetch_walls` also selects `window_kind`, `move_status`, `move_to_stop_points`; `build_row` stores them (`14f0d1c`, PR #17 `c5ec3c7`). `WRITER_VERSION` unchanged (`ENH133_V1`) | on the box 5 Dec; read path proved; first write Mon 7 Dec |
| `scripts/patch_s109_*.py` (six) | patch scripts | One per change above, plus the expiry-lane registration (`da049bd`, PR #10 `0d6b64b`) | applied once each |

**§B — tables, functions, views (all applied by the operator; files under `sql/`, prefix `2026-12-04_s109_` or `2026-12-05_s109_`).**

| Component | Kind | State |
|---|---|---|
| `public.expiry_contract_stop` | table, RLS on | **NEW 2026-12-04.** Six rows (two exchanges, three regimes). Readers `merdian_ro`, `service_role`. `service_role` holds full rights from default privileges (TD-S109-NEW-9) |
| `public.expiry_run_status(text, date, timestamptz)` | function | **NEW 2026-12-04.** Returns NULL, `LATE_EXPIRY`, `POST_STOP` or `STOP_UNKNOWN`. Parameter `expiry.status.enabled` |
| `v_gex_pin_gross`, `v_gex_pin_maxpain`, `v_gex_strike_pin_zone`, `v_pin_board` | views | **CHANGED 2026-12-04:** `expiry_status` appended as the last column. md5 of the pretty definition: `2ab5fc51ac8751995fc5ed5a036bc890` (16 columns), `5db1506ebe62b24e4be4c933e207b962` (31), `4706496f9cf1528358f89c5b7240afbf` (12), `bdfc95ace754f4070a5a737f2fe10f7a` (26; `security_invoker = false`) |
| `public.expiry_quote_usable(numeric, numeric)`, `expiry_walls_for(uuid, numeric, numeric)`, `expiry_window_eval(uuid)` | functions | **NEW 2026-12-05.** `expiry_window_eval` is SECURITY DEFINER, plpgsql, never raises (returns `EVAL_ERROR`). EXECUTE: `postgres`, `service_role`, `merdian_ro`, `marketview_ro` |
| `public.v_expiry_move_to_stop` | view | **NEW 2026-12-05.** Same four roles |
| `v_gex_strike_walls` | view | **CHANGED 2026-12-05:** 25 columns (+ `window_kind`, `move_to_stop_points`, `move_status`), md5 `19c976fc0eeb5a29dca0a3e002cd0c97`. Its only dependant is `v_gex_pin_maxpain`. Before the change the live body read 4,664 characters, md5 `8135c42b4fe3613a676ec7e05af7ee9d` (operator's read, 4 Dec) |
| `v_gex_strike_rank` | view | **CHANGED 2026-12-05:** 21 columns (+ `dist_move_to_stop`), md5 `529d8b8a1c50cd0e220e5bd87fb5c707` |
| `public.gex_cycle_history` | table | **+3 nullable columns 2026-12-05:** `wall_window_kind`, `wall_move_status`, `wall_move_to_stop_points` (40 → 43 columns). When the window is `UNAVAILABLE`, `call_wall_strike` and `put_wall_strike` are NULL and the status says why |
| `data_contracts` | rows | **+12:** eight `tape_live_*` rows (4 Dec; cycle, wall and label intraday on `ts_ist`; events daily) and four V2 rows (5 Dec) |
| parameters | rows | `expiry.status.enabled` exists. **No `wall.move_to_stop.enabled.*` row exists**: the new wall window is off |

**§C — Board (Marketview, `meridian-connect`).** `d7642c2` → `206e6e4` on base `dc92eca` (live 5 Dec about 04:16 IST,
bundle `index-C3ZoLvHe.js`) → `8062101` (live 5 Dec 09:59 IST, bundle `index-Ddc_JnGt.js`). The Board reads
`expiry_status` from `v_pin_board` and the three new columns of `v_gex_strike_walls`. Staging-only test overrides
(`xs`, `xdte0`, `xw`, `xms`) are ignored on live (checked). Backups: `/var/www/marketview.bak-pre-h1a-20261204`,
`/var/www/marketview.bak-pre-h1b-20261205`.

**Not changed by this section.** No V1 arithmetic. No `v_gex2_*` view exists. The `p3b2` checker has no job.
