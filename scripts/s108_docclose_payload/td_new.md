### TD-S108-NEW-1 (S2 priority) — the production deploy tree was a week behind `main` and nothing reported it

| Field | Value |
|---|---|
| **Filed** | 2026-11-29 (Session 108 doc-close) |
| **Component** | Production box `~/meridian-engine` (deploy tree); CLAUDE.md rule 1 (code reaches the box by `git pull`) |
| **Measured** | 2026-11-28, at the stage-one deploy of the V2 hook: the tree's HEAD was `0b9aa10` (2026-11-21) while `origin/main` was `b24ff39`; the S107 close (`84fbe14`) had never been pulled. The pull was a fast-forward and the only change to running code was the hook. |
| **Proper fix** | A daily read that compares the tree's HEAD with `origin/main` and says so when they differ (the pre-open health check is the natural place), or a pull step in the close checklist with the box sha recorded. |
| **Status** | **OPEN.** |

### TD-S108-NEW-2 (S3 priority) — the box had installed kernels it had never booted; a restart is the first test of them

| Field | Value |
|---|---|
| **Filed** | 2026-11-29 (Session 108 doc-close) |
| **Component** | Production box, unattended upgrades; the reboot at the 2026-11-28 upsize |
| **Measured** | The upsize restart was the first boot on kernel `6.8.0-1070-aws`; a fallback image (`ami-0fdc2f922a5f874e4`) was taken first for that reason. The boot was clean. No reboot cadence is written down. |
| **Proper fix** | A planned reboot on a non-trading day after kernel updates, with the post-boot checks of `docs/research/s108/engine_box_move_plan_stockholm_to_mumbai_2026-11-28.md` §1; delete the fallback image once the Mumbai move is done or dropped. |
| **Status** | **OPEN.** |

### TD-S108-NEW-3 (S3 priority) — vendor IV is outside 1 to 100 on 22 % of NIFTY far-strike legs and on no SENSEX leg

| Field | Value |
|---|---|
| **Filed** | 2026-11-29 (Session 108 doc-close) |
| **Component** | `option_chain_snapshots.iv`; consumers of vendor IV (`v_gex_repriced_flip`, `volatility_snapshots`, any later option pricing) |
| **Measured** | Vendor-greeks study, descriptive count, Sep to Nov 2026, in session, dte 3 and more, legs 5 to 7.5 % from spot with gamma above 5e-5: NIFTY 3,249 of 14,709; SENSEX 0 of 973. Not measured: which side of the range; whether it holds nearer spot; any effect on a consumer. Gamma V2 uses vendor gamma, not IV, so V2 is not affected directly. |
| **Proper fix** | One read giving the IV distribution of those legs by distance and side, then a read of what each IV consumer does with such a leg. **No clamping or replacement of source values** (operator, 2026-11-29). |
| **Status** | **OPEN (VERIFY).** Source: `docs/research/s108/engine_result_vendor_greeks_2026-11-29.md`. |

### TD-S108-NEW-4 (S3 priority) — expiry-day runs after 15:30 are stored and are what "latest run" views return until the next morning

| Field | Value |
|---|---|
| **Filed** | 2026-11-29 (Session 108 doc-close) |
| **Component** | `gex_strike_snapshots`, `gex_strike_v2`, `gex_run_v2`; `v_gex_strike_rank_gross` / `v_gex_pin_gross` (latest run, no session filter); the planned `v_gex2_*` views |
| **Measured** | After the close on expiry day the call gamma is about 1/7 (NIFTY) and 1/11 (SENSEX) of the put gamma (27 Nov read: 29 and 20 runs); the vendor-greeks study's descriptive read agrees (median error against the reference: call 0.74 / 0.59, put 0.17 / 0.07). The leg-averaging audit covered market hours only. The V2 tables hold these runs. Not traced: the Board's own queries and the other views. |
| **Proper fix** | The operator's ruling, as part of the step 12 design: exclude or flag these runs in the V2 views. Before it, a trace of every reader. Intraday expiry-day runs are not in question. |
| **Status** | **OPEN (DECIDE).** |

### TD-S108-NEW-5 (S2 priority) — a table created by `supabase_admin` comes up with ALL for `anon`; `service_role` holds full write on lane tables it only needs to read

| Field | Value |
|---|---|
| **Filed** | 2026-11-29 (Session 108 doc-close; origin: futures-OI lane, its Q-EN-2) |
| **Component** | `pg_default_acl` in schema `public`; `futures_oi_1m`, `tape_live_*` |
| **Measured** | As reported by the futures-OI lane (its measurement M8): the default ACL of `supabase_admin` grants `anon` ALL on new tables. `futures_oi_1m` avoided it by a preflight that refuses any role but `postgres` and an explicit revoke; its post-apply check shows no `anon` or `authenticated` privilege and `service_role=arwdDxtm` from the default ACL of `postgres`. Not re-read by the engine. |
| **Proper fix** | One catalog read of `pg_default_acl`; then `ALTER DEFAULT PRIVILEGES` authored by the engine and applied by the operator, with a read before and after; decide whether `service_role` keeps write on tables where only the contract runner's SELECT is needed. Same family as CASE-2026-09-22 and rule 26. |
| **Status** | **OPEN (VERIFY).** |

### TD-S108-NEW-6 (S3 priority) — no scheduled monitor sees the futures-OI writer

| Field | Value |
|---|---|
| **Filed** | 2026-11-29 (Session 108 doc-close; origin: futures-OI lane, its Q-EN-7, ruling R3-G) |
| **Component** | unit and timer `futoi-1m` on the production box; `data_contracts` rows `futures_oi_1m:NIFTY`, `:SENSEX`; the orchestrator monitor |
| **Measured** | The contract runner scores the two products every 5 minutes into `cycle_health` (both read MISSING at the 09:15 cycle by construction). Whether anything alerts from `cycle_health` for a tier 3 product was not checked. A hung run is not detected by any scheduled job. |
| **Proper fix** | Decide the monitor (the lane's heartbeat file read by the existing monitor, or an alert on `cycle_health`), then build it in the engine's window. Until then the operator watches by hand. |
| **Status** | **OPEN.** |

### TD-S108-NEW-7 (S4 priority) — throwaway clones and a fallback image left from the step 11 work

| Field | Value |
|---|---|
| **Filed** | 2026-11-29 (Session 108 doc-close) |
| **Component** | Box: `~/v2-hook-test` (clone of `engine/v2-hook-timeout` at `cee6654`), `~/v2-backfill` (Topology §S107). Local: `C:\temp\v2hook-repo` (about 190 files show as modified from a line-ending setting), `C:\temp\v2hook-stage1`, `C:\temp\v2hook`. AWS: image `ami-0fdc2f922a5f874e4`. Remote branch `engine/v2-hook-timeout` (merged) |
| **Measured** | None is a deploy tree and nothing is scheduled from any of them. |
| **Proper fix** | The operator deletes them; the image after TD-S108-NEW-2's condition. |
| **Status** | **OPEN.** |

