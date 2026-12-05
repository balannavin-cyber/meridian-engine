### TD-S109-NEW-1 (S2 priority) — the 08:20 Dhan token mint can fail with no alert of its own

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `refresh_dhan_token_aws.py` (08:20 IST cron); Telegram alerts |
| **Measured** | Thu 2026-12-03: the scheduled mint failed twice with `Invalid TOTP` (`cron.log` lines 20–36), once at once and once after its 30 s wait, then gave up. The old token expired. The first sign was the 08:34 contract warning. The operator re-minted by hand at about 08:42. Cost: three pre-open cycles (08:30, 08:35, 08:40); 168 of 174 chain run ids that day. The cause of the refused TOTP is not known; the box clock agreed with the operator's to within a minute. |
| **Proper fix** | An alert on a failed mint; a longer retry (a new TOTP window) before giving up. |
| **Status** | **OPEN.** |

### TD-S109-NEW-2 (S4 priority) — the retired Local `refresh_dhan_token.py` still runs, and fails on a missing variable instead of refusing

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `C:\GammaEnginePython\refresh_dhan_token.py` (retired by ADR-006; AWS refresh is canonical) |
| **Measured** | 2026-12-03, during the token outage: run by hand on Local, it failed on a missing variable. |
| **Proper fix** | The script prints that it is retired, names the box command, and exits. |
| **Status** | **OPEN.** |

### TD-S109-NEW-3 (S3 priority) — a contract warning does not say why the data is missing

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `check_contracts_shadow.py`; its Telegram message |
| **Measured** | 2026-12-03 08:34 IST: the warning named the products as missing. The cause (HTTP 401 from the vendor) was visible only in `cron.log`. |
| **Proper fix** | When the upstream product of a missing one is the ingest, attach the ingest's last error line. |
| **Status** | **OPEN.** |

### TD-S109-NEW-4 (S2 priority) — the shared database client turns a filter it does not recognise into an equality

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `core/supabase_client.py` (`select`, `_normalize_filter_value`); every script that passes an operator filter through it |
| **Measured** | Fri 2026-12-04: `compute_volatility_metrics_local.py:444` passed `not.is.null`; the client sent `eq.not.is.null`, so the fallback read for the last stored VIX returned nothing. Found while the volatility step was timing out on every cycle (08:30 to 09:00 IST). The hotfix (`f6ab41a`, PR #12) uses a filter the client passes through; the client itself was not changed, because too many scripts use it. |
| **Proper fix** | A sweep of callers for filters the client rewrites; then make the client pass PostgREST operators through, with a test. |
| **Status** | **OPEN.** The sweep has not been run. |

### TD-S109-NEW-5 (S3 priority) — India VIX is fetched from Dhan once per symbol per cycle, on a quote limit with no slack

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `fetch_india_vix_dhan.py`, `compute_volatility_metrics_local.py` (`34809e8`); the Dhan quote limit shared with the futures-OI writer |
| **Measured** | Fri 2026-12-04 09:25 IST: a hand run of the fetch landed within seconds of the cycle's own calls; both symbols got HTTP 429 (`/v2/marketfeed/ohlc`). The 09:30 cycle was clean. |
| **Proper fix** | Fetch the VIX once per cycle, not once per symbol, and time it away from the futures-OI writer's second. Standing meanwhile (ruling S109-E): no hand calls to Dhan quote APIs in market hours. |
| **Status** | **OPEN.** |

### TD-S109-NEW-6 (S3 priority) — the EOD health check expects the wrong cadence for `index_futures_snapshots`, and a WARN is sent as FAILED

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `scripts/eod_health_check.py`; its 06:15 IST Telegram message |
| **Measured** | The check labels the table "~1/min capture". The table held **152 rows on each of nine trading days**, 2026-11-20 to 2026-12-03 (operator's read, 4 Dec 07:23 IST), which fits a capture every 5 minutes; the writer's schedule was not read. The check warns every day on a normal count and the message calls the warning FAILED. The log tail for the 2 Dec message was asked for and not returned. |
| **Proper fix** | Read the writer's cron line; set the threshold from it; send WARN as WARN. |
| **Status** | **OPEN.** |

### TD-S109-NEW-7 (S2 priority) — the market's timings are constants in several files; the settled-close writer is on hold from 2026-12-07

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `capture_spot_1m_v2.py` (guard, now keyed by date, `de9ca68`); `capture_cas_close.py:107–117` (window 15:25–15:35, slots 15:29 and 15:34); crontab lines 35 and 37; `check_contracts_shadow.py:43` (session 09:15–15:30); the runner's last cycle at 15:40; ADR-022 |
| **Measured** | From Mon 2026-12-07 the index trades to 15:30, the closing auction runs 15:30–15:40 and index derivatives trade to 15:45 (the regulator's circular of 2026-10-15, as read by the expiry lane for NSE). Installed 2026-12-04 17:11 IST: line 35 held (`# S109 HOLD`), line 37 without `--auto-correct`, a spot capture run at 15:30 IST for the 15:29 bar. Until the writer is rebuilt the stored close is the last traded bar; on Fri 4 Dec the auction moved the close by −42.60 (NIFTY) and −96.12 (SENSEX) points from the 15:29 open. |
| **Proper fix** | After Monday's read of the vendor's 15:25–15:45 bars: rebuild the settled-close writer (window, slot, storage key) as an amendment to ADR-022, with the times read from one reference table (`expiry_contract_stop` already holds the regimes). Correct the rows written in between. Decide whether the runner gets a 15:45 cycle. Move the spot contract row's session end. |
| **Status** | **OPEN.** Rollback of the hold: `~/crontab_backup_20261204T013932Z.txt`. |

### TD-S109-NEW-8 (S3 priority) — two days are expected to be missing from the V2 history

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `gex_run_v2`, `gex_strike_v2` |
| **Measured** | Not read. By the records: the backfill covers 2026-05-25 to 2026-11-26 (19,224 runs, `v2-1.2-gss`); the hook was not deployed on Fri 27 Nov; on Mon 30 Nov all 174 status lines read `DISABLED` and `gex_run_v2` held 0 `v2-1.2` rows on 1 Dec before the first cycle; live rows start Tue 1 Dec. So 27 Nov and 30 Nov are expected to have no V2 rows. |
| **Proper fix** | One count of runs per day in `gex_run_v2` for 23 Nov to 1 Dec; then `backfill_gamma_v2_from_gss.py` for the missing days, outside market hours. Until then a test on V2 must not assume an unbroken series. |
| **Status** | **OPEN.** |

### TD-S109-NEW-9 (S2 priority) — a new function, view or table is reachable by `anon` and `authenticated` unless both are revoked by name

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | The platform's default privileges on schema `public`; every `sql/` file that creates an object; the scratch database |
| **Measured** | Sat 2026-12-05: after `REVOKE … FROM PUBLIC` on the new `expiry_window_eval` family, the read-back showed EXECUTE for `anon` and `authenticated` and SELECT on `v_expiry_move_to_stop` for `authenticated`. Closed in the same sitting by two REVOKEs naming both roles; the repo file was corrected. A wider read of `expiry_run_status` and `expiry_contract_stop` was clean, except that `service_role` holds full rights on the table from the same defaults. Scratch has no such default grants, so the rehearsal could not show it. Same family as TD-S108-NEW-5. |
| **Proper fix** | CLAUDE.md rule 26 to say "revoke from `PUBLIC`, `anon`, `authenticated` by name" (proposed, not yet a rule); give scratch the platform's default grants; a periodic read of `anon` / `authenticated` privileges on `public`. |
| **Status** | **OPEN** (the leak itself is closed). |

### TD-S109-NEW-10 (S3 priority) — the Board repo's base now carries an unasked commit that changed its package files

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `meridian-connect` (`dc92eca`, "Added pin display-only guard"); `package.json`, `bun.lock`, `package-lock.json` |
| **Measured** | 2026-12-04: Lovable added `dc92eca` on top of the asked commit `206e6e4`; the range changed `package.json` (3 lines, devDependencies) and `bun.lock` (287 lines) and left `package-lock.json` as it was. Read line by line, then accepted as the new base. The box builds with `npx vite build`. |
| **Proper fix** | Bring `package-lock.json` in step or remove it; add the package files to the guard's frozen list with an explicit exception path. |
| **Status** | **OPEN.** |

### TD-S109-NEW-11 (S4 priority) — wording faults on the Board left from the two H1 rounds

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | Marketview `8062101` (bundle `index-Ddc_JnGt.js`) |
| **Measured** | Seen on staging 5 Dec: the Pin-tab chart note reads "Net gamma ranking not shown: late expiry: not shown"; "window unavailable: …" sits in sentences as a lowercase fragment. The engine's staging note recorded the self-check as 38 of 38 and live prints 45 of 45 from the same commit; staging was not re-opened. |
| **Proper fix** | The next Lovable round (with TD-PIN3-NEW-3). |
| **Status** | **OPEN.** |

### TD-S109-NEW-12 (S3 priority) — `authenticated` cannot read six views (to be re-read)

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | View grants in `public` |
| **Measured** | Noted during the H1-A grant reads of 4 Dec as a finding for the close. **The list of the six views was not re-read at this close** and is not in any file; the chat holds it. Nothing depends on it today: the Board reads as `marketview_ro` through the proxy. |
| **Proper fix** | Re-read the grants; record the six; decide per view. |
| **Status** | **OPEN, VERIFY.** |

### TD-S109-NEW-13 (S3 priority) — a script file pasted into the box shell is not a dependable way to stage the Board

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `docs/lovable_prompts/s109/mv_stage_s109_h1a.sh`; the box copy `~/mv_stage_s109_h1a.sh` |
| **Measured** | 2026-12-04/05: the first script killed the shell (`set -euo pipefail` with a `grep` count that matched nothing); the corrected one (sha256 `c077df0c…`) arrived on the box with a different hash after a paste. Both rounds were staged and promoted by short hand-run lines instead. The box copy is a broken paste. See TD-S107-NEW-1. |
| **Proper fix** | The script reaches the box by git, not by paste; or the hand-run lines become the documented method. The operator removes the box copy. |
| **Status** | **OPEN.** |

### TD-S109-NEW-14 (S2 priority) — H1-A and H1-B changed production views without an ADR

| Field | Value |
|---|---|
| **Filed** | 2026-12-05 (Session 109 doc-close) |
| **Component** | `expiry_contract_stop`, `expiry_run_status`, the four pin views, `expiry_window_eval`, `v_gex_strike_walls`, `v_gex_strike_rank`, `gex_cycle_history`; the ADR-before-code rule |
| **Measured** | The decision record is the expiry lane's hand-off H1 (FINAL v3), the operator's rulings S109-F, -I, -J, -L, and the frozen build spec with its two dated amendments. No ADR was filed. H1-B is live and switched off. |
| **Proper fix** | ADR-034 with the final acceptance package, before the SENSEX switch: the status rule, the figure, fail-closed, the two amendments, the limits the replay could not test. |
| **Status** | **OPEN.** |

