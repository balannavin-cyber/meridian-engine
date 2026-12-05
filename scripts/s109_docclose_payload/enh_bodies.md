**ENH-150, update at the S109 close (2026-12-05).** The blocks above are left as written.

| Part | State on 2026-12-05 | Record |
|---|---|---|
| Stage one check | Mon 30 Nov: 87 gamma runs per symbol, 174 status lines, all `DISABLED`, 0 failed; 0 `v2-1.2` rows | operator's reads, 1 Dec about 06:00 IST |
| Stage two | **Flag on, Tue 1 Dec 06:11 IST** (`MERDIAN_GAMMA_V2=1` in the engine `.env`, read back through `dotenv_values`). First V2 rows at the 08:30 cycle | S108-D; S109-B |
| Live days | V2 runs equal V1 runs: 87 / 87 (1 Dec), 87 / 87 (2 Dec), 84 / 84 (3 Dec; three pre-open cycles lost to the token outage, TD-S109-NEW-1); every status `OK` | operator's reads |
| Check 3 (no view changed) | 84 views fingerprinted against the 27 Nov file: 80 unchanged; 4 changed, and they are the four pin views changed for ENH-151 (scratch showed their earlier bodies equal the 27 Nov entries). No view outside `v_gex2_*` depends on a V2 table (0 rows) | run list D3, D4 |
| Check 4 (checkers) | V1 checker flat across the switch (3 Dec: 672 rows = 84 × 8); `p3b2_sweep` over 2 Dec: 174 runs, V0 to V4 `OK`, no `FAIL` | D5–D7 |
| Gamma step time with the hook on (2 Dec, NIFTY / SENSEX) | p50 6.6 / 6.9 s; p99 7.5 / 7.8 s; max 8.0 / 7.8 s. Reference 27 Nov: 5.9 / 6.0; 7.8 / 8.0; 8.9 / 11.1 | D8 |
| Box measurement in a live session (D9) | **Owed**, Mon 2026-12-07, 10:00–15:00 IST; the second ruling under S108-J waits on it | — |
| `data_contracts` | Four rows applied 5 Dec: `gex_run_v2:NIFTY/SENSEX`, `gex_strike_v2:NIFTY/SENSEX` (tier 3) | `sql/2026-12-05_s109_gamma_v2_contracts.sql` |
| History | 2026-05-25 → 2026-11-26 backfilled; **27 Nov and 30 Nov expected missing** | TD-S109-NEW-8 |
| `p3b2` job; `v_gex2_*` views; Board tiles | **Not approved.** Step 12 design waits on the operator's word | — |

**Status.** **LIVE beside V1 from 2026-12-01; gate closed except the box measurement; views and Board tiles NOT APPROVED.**

### ENH-151 — Expiry status on the pin reads (hand-off H1-A; LIVE 2026-12-04, Board 2026-12-05; minted S109 close)

**Origin.** The expiry lane's hand-off H1 (FINAL v3, `docs/research/expiry/`), stage H1-A; ruling S109-F. From
2026-12-07 the expiring contract stops at 15:30 while the runner computes to 15:40, so a pin could be shown for a
contract that has stopped. Minted here (checked free against highest ENH-150).

| Part | State | Record |
|---|---|---|
| `public.expiry_contract_stop` | **APPLIED 2026-12-04.** Six rows: NSE and BSE in three regimes (to 2026-07-31 stop 15:30; 2026-08-03 → 2026-12-04 stop 15:40; from 2026-12-07 stop 15:30, non-expiring close 15:45). A flag per row says whether the exchange's notice was read (true only for NSE from 7 Dec; BSE taken as 15:30 by ruling). RLS on; `merdian_ro`, `service_role` read | `sql/2026-12-04_s109_expiry_contract_stop.sql`, `_ROLLBACK.sql` |
| `public.expiry_run_status(symbol, expiry_date, ts)` | **APPLIED 2026-12-04.** NULL, `LATE_EXPIRY` (stop − 30 min ≤ run < stop), `POST_STOP` (run ≥ stop), `STOP_UNKNOWN`. Post-apply: 20 cases, 0 wrong; no EXECUTE for `anon` or `authenticated`. Parameter `expiry.status.enabled` | `sql/2026-12-04_s109_expiry_run_status.sql` |
| Four pin views carry `expiry_status` as their last column | **APPLIED 2026-12-04**: `v_gex_pin_gross` (16 columns), `v_gex_pin_maxpain` (31), `v_gex_strike_pin_zone` (12), `v_pin_board` (26; `security_invoker = false` restated). Rule-25 hashes in System Map §S109 | `sql/2026-12-04_s109_h1a_expiry_status_views.sql` |
| Board | **LIVE 2026-12-05** (Marketview `206e6e4` on base `dc92eca`, bundle `index-C3ZoLvHe.js`; backup `/var/www/marketview.bak-pre-h1a-20261204`): the diagnostic pins are hidden on `LATE_EXPIRY` and `POST_STOP`; the expiry-day corridor carries its label. Checked on Home and Board, both indices | chat, 5 Dec about 04:16 IST |
| Proof on real data | **Not yet.** First expiry day under the 15:30 stop: NIFTY, Tue 2026-12-08, from 15:00 IST | — |

**Rollback.** The parameter `expiry.status.enabled`; the Board backup above.

### ENH-152 — Expiry-day wall window on the priced move to the stop (hand-off H1-B; BUILT, LIVE, SWITCHED OFF 2026-12-05; minted S109 close)

**Origin.** Hand-off H1, stage H1-B; the consultant's three rulings as adopted (S109-I, S109-L); the build spec
frozen by the operator at 06:32 IST on 5 Dec (S109-J), with two dated amendments. Minted here (checked free against
ENH-151). No ADR yet (TD-S109-NEW-14).

**The rule.** On a contract's last day the corridor walls are the largest open-interest strikes inside
`band × move`, where `move` = (call mid + put mid at the strike nearest the parity forward) / 0.798, from the
stored chain quotes; `band` = `wall.band.<symbol>`, default 1.5 (provisional, not calibrated). It fails closed:
when the figure or the window cannot be trusted the walls are NULL, `window_kind` is `UNAVAILABLE` and
`move_status` names the reason. The corridor state gains no new value; `sigma` is never overwritten.

| Part | State | Record |
|---|---|---|
| `expiry_quote_usable`, `expiry_walls_for`, `expiry_window_eval(uuid)`, `v_expiry_move_to_stop` | **APPLIED 2026-12-05** (function at PATCH2: guard, late suppression, `EVAL_ERROR`). EXECUTE / SELECT: `postgres`, `service_role`, `merdian_ro`, `marketview_ro` only | `sql/2026-12-05_s109_h1b_expiry_window_eval.sql`, `_PATCH1.sql`, `_PATCH2.sql` |
| `v_gex_strike_walls` (+ `window_kind`, `move_to_stop_points`, `move_status`; 25 columns), `v_gex_strike_rank` (+ `dist_move_to_stop`; 21 columns) | **APPLIED 2026-12-05.** The new path needs the parameter = 1 **and** the contract's last day **and** a status | `sql/2026-12-05_s109_h1b_walls_rank_views.sql` |
| Switch | `wall.move_to_stop.enabled.<SYMBOL>`. **No row exists.** The new window is used nowhere | — |
| Replay (28 expiry days, 2026-08-24 → 11-30; nothing from 1 Dec) | Figure against an independent calculation: 2,315 runs, 0 mismatches. Switch off: 0 differences on 4,247 runs. 27 post-stop runs, 0 violations. 0 `EVAL_ERROR`. Walls differ from the full-day window on 11.5 % (NIFTY) and 32.6 % (SENSEX) of `OK` runs. The figure broke down at the 15:30 and 15:35 slots (AR §D.64.6) | `docs/research/s109/engine_h1b_replay_record_2026-12-05.md`; `h1b_replay/` |
| Amendments (after the replay, by S109-L) | `MOVE_ABOVE_FULL_DAY`; `LATE_EXPIRY` returns no window. Amended replay: guard mismatches 0, late violations 0, walls without `OK` 0; 57 late runs per index | frozen spec, "Amendments" |
| Board | **LIVE 2026-12-05** (Marketview `8062101`, bundle `index-Ddc_JnGt.js`; backup `/var/www/marketview.bak-pre-h1b-20261205`): labels the new window and each unavailable reason. With no switch it shows what it showed before | chat, 5 Dec 09:59–10:01 IST |
| History | `gex_cycle_history` + `wall_window_kind`, `wall_move_status`, `wall_move_to_stop_points` (40 → 43 columns; 6,753 rows untouched). Writer patched (`14f0d1c`, PR #17 `c5ec3c7`); its read path proved on the box; **its write path not yet** (first cycle Mon 7 Dec) | `sql/2026-12-05_s109_h1b_gex_cycle_history_wall_provenance.sql`; `scripts/patch_s109_h1b_history_writer.py` |

**Open before the switch (the consultant's gates).** The writer's write path; the rollback demonstration on
production; null-wall handling on Board and Home in the live build; the own-solve comparison and the quote-source
cross-check, as diagnostics; one acceptance record; the operator's explicit approval. **Limits the replay could
not remove:** every replay day is from the 15:40-stop regime; on production the guard never tripped (the late rule
takes those runs first), so its positive case rests on a scratch fixture; NIFTY on 2026-08-25 has no stored chain
rows.

**Q1-R.** Nothing from 2026-12-01 was read for acceptance. On Tue 8 Dec (NIFTY, switch off) the engine checks that
the evaluation executes and reads no figure. Access record: `docs/research/s109/engine_q1r_access_record_2026-12-05.md`.

