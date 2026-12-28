# MERIDIAN Enhancement Register

**Market Structure Intelligence & Options Decision Engine**

---

| Field | Value |
|---|---|
| Document | `docs/registers/MERDIAN_Enhancement_Register.md` |
| Scope | Living register of all proposed and delivered MERIDIAN enhancements, ENH-01 through ENH-150 (ENH-149 allocated in intake I-002 and ENH-150 minted at the S107 close, both written 2026-11-26: the gross pin, LIVE, and gamma V2 beside V1, built and backfilled with its live writer not approved; ENH-148 minted at the S104 close for the Marketview data-path latency, PROPOSED; ENH-146 / ENH-147 minted at the S103 close for the S89 post-parity Candidates A / B, PROPOSED; ENH-118 vol-regime lens and ENH-119 momentum layer are cited by ID in backlog prose but were never filed - Rule 5 residual recorded S79; skip-and-document per the ENH-99 precedent) (with reserved/unused slots ENH-82/94 per ADR-002 v2 build sequence; ENH-97/98 filed Session 28 P2 renumbered from verbally-NEW S27 "ENH-84/85" due to slot collision; **ENH-80 + ENH-81 SHIPPED Session 37** per-strike GEX writer + Positioning Landscape views; **ENH-83 SHIPPED Session 39** calibration console + temporal-immutable `merdian_parameters` table (graduated from PROPOSED-build-deferred S37 → required-by-ENH-110-Phase-1 S38 → SHIPPED S39 via Lovable scaffold + trimmed ALTER); **ENH-110 Phase 1 SHIPPED Session 39** Consolidated Marketview Build frontend live at http://13.63.27.85/marketview (backend RLS triplets + RPCs + view live; ENH-110 Phase 2 + Phase 3 still PROPOSED); ENH-111 + ENH-112 PROPOSED Session 38 (M5 BEAR_FVG anti-edge gate + H FVG retest exit-window decay study); ENH-99 SHIPPED Session 36 — Dhan 429 retry predicate (Component 1) + orphan_run_janitor (Component 2) + RETRY_BURN_DOWN telemetry (Component 3); Mode B token expiry dropped from scope as upstream-resolved S29 via `pull_token_from_supabase.py` atomic write + readback + `dhan_token_probe_log`; Component 4 audit thresholds deferred S37+ pending `merdian_daily_audit.py` config schema visibility; ENH-100/101/102 filed Session 31-B 2026-05-21 — outcomes magnitude extension + stop-loss optimization + H-FVG-retest signal isolation; ENH-100/101 skip ENH-99 reservation explicitly). |
| Lineage | Unified from v1 (2026-03-31) through v7 (2026-04-19 v8-appended). Prior versioned files archived at `docs/registers/archive/`. |
| Last updated | 2026-07-04→07 (Session 65 — **ENH-117 security fold: Google OAuth `client_secret` rotation APPLIED** (new client → changes both `client_id`+`client_secret`; `/etc/oauth2-proxy.cfg` updated; `oauth2-proxy` `active (running)` @ 07-04 08:05 UTC; old-client delete + non-allow-list denial test pending; branded sign-in page stays P3). **ENH-116 intraday-drift (live-vs-settled) banner prompt ready** — deploy pending; the S64-carried console anon-grants SQL + Lovable prompt docs staged (count corrected 3→5: `enh116_ambient_console`/`marketview_v5_restructure`/`marketview_v5_home_refinement`/`marketview_v5_intraday_drift`/`health_add_ambient_writers`, homed `docs/lovable_prompts/`). No new ENH filed; no new ADR (Rule 10 bar not met). Scope unchanged ENH-01..ENH-117.) 2026-07-04 (Session 64 — **ENH-116 Ambient Environment Intelligence PROPOSED (S62) → BUILT + DEPLOYED end-to-end (backend)**: schemas `market_environment_snapshots` + `expiry_outcomes` (65-row seed 29 NIFTY / 36 SENSEX, forward-accruing) + view `v_expiry_base_rates`; writers `compile_market_environment_local.py` (L1 gamma-persistence / L2 price-vs-breadth / L3 participant tilt with ADR-018 D2 recency guard / L4 macro NULL; reconcile v2; Phase-B receipt into `regime_conditional_note`) + `relate_ambient_to_open_local.py` (idempotent pre-market reconciler) + `backfill_expiry_outcomes.py` (seed) + `accrue_expiry_outcomes.py` (forward labeler); three MERDIAN-AWS crons `0 16` / `15 16` / `55 3`; Marketview v5 ambient console is the visibility layer. **ENH-117 NEW filed PROPOSED P3** (Marketview-branded oauth2-proxy sign-in page — `custom_templates_dir` → branded `sign_in.html`, provider button / `{{.SignInMessage}}` preserved; folds in the exposed-`client_secret` rotation + non-allow-listed denial test). **ENH-115 P2** subsumed into the Marketview v5 restructure (participant tilt surfaced on Home + Positioning) + Lens 3 wired into ENH-116. No new ADR (ENH build/deploy + frontend + infra + carry-in bug-fix; Rule 10 bar not met). Scope bumped ENH-01..ENH-112 → ENH-01..ENH-117). 2026-07-02 (Session 63 — **ENH-115 PROPOSED → P1 BUILT**: FII/DII participant-positioning source live end-to-end (participant-OI NSE-only writer live + 270-day backfill + consolidated FII/DII cash leg + daily AWS cron; BSE participant stub dropped; new tables `participant_oi_daily`/`fii_dii_cash_daily`/`v_participant_oi_latest`); **ENH-07 A CLOSED (no-op, S62) / B SHIPPED-Measure (S61)** Part-1 status reconciled + three Phase-2 `measure_rate_sensitivity.py` commits documented in Part 4). 2026-06-19 (Session 57 — ENH-02 +ΔPCR/strike-PCR and ENH-07 +CoC/basis-velocity refinements folded in (both corrected COMPLETE→IN PROGRESS — the v7=COMPLETE flag was a stale bulk-flip: ENH-02 writer built-but-orphaned, ENH-07 unbuilt); +ENH-115 FII/DII participant positioning PROPOSED; +ENH-SDM structural-divergence monitor PROPOSED per ADR-018 D4; register Part-1-vs-legacy-table dual-structure inconsistency filed as TD-S57-NEW-3). 2026-05-27 (Session 39 — **ENH-110 Phase 1 PROPOSED → SHIPPED** end-to-end via Lovable→GitHub→AWS pipeline; **ENH-83 PROPOSED build-deferred → SHIPPED** via Lovable-scaffolded `merdian_parameters` table + S39 trimmed ALTER. **Backend `merdian_parameters` shipped** — Lovable auto-scaffolded the table mid-session with typed-column schema (4 typed value cols `value_text/num/bool/jsonb` + `value_type` discriminator + `change_reason` + `valid_from/valid_to` + `changed_by` + audit columns) NOT operator's planned single `value jsonb` design; verified via `information_schema.columns` paste; 11 active param rows pre-seeded by Lovable (`pin.tau.NIFTY=0.30`, `pin.tau.SENSEX=0.30`, `accel.tau.NIFTY=0.30`, `accel.tau.SENSEX=0.30`, `sl.buffer_pct=0.005`, `retest.tolerance_pct=0.001`, `capital.default_inr=25000`, `capital.kelly_multiplier=1.0`, `capital.max_position_inr=50000`, `ict.zone.h_valid_days=7`, `ict.zone.dwm_breach_only=true`). **Trimmed ALTER script applied** via Supabase SQL editor: 4 CHECK constraints (`chk_change_reason_nonempty` enforces ADR-016 mandatory non-empty change reason at DB layer + `chk_value_type_valid` over closed set ('num','text','bool','jsonb') + `chk_value_present` XOR enforcement (exactly one typed-value column populated per row) + `chk_valid_from_to` temporal correctness) + unique partial index `uniq_merdian_parameters_active_key (key) WHERE valid_to IS NULL` (enforces "exactly one active row per key" invariant — multiple closed rows OK, multiple open rows REJECTED) + 2 secondary indexes + 3 STABLE SQL read RPCs (`get_parameter_num(p_key text)` returning numeric + `get_parameter_text(p_key text)` returning text + `get_parameter_bool(p_key text)` returning bool — all SECURITY INVOKER, return typed column directly to avoid jsonb cast overhead per call site) + 1 SECURITY DEFINER write RPC `update_parameter(p_key, p_change_reason, p_value_num/text/bool/jsonb default NULL, p_changed_by default 'operator')` enforcing ADR-016 contract end-to-end: (a) mandatory non-empty `p_change_reason` validated before any write (RAISES EXCEPTION early on empty/null), (b) `FOR UPDATE` row lock on current-active row prevents lost-write race against concurrent calibration commits, (c) numeric range-check against `min_value`/`max_value` columns when present and `p_value_num` provided (RAISES on out-of-range), (d) atomic CLOSE-old (sets `valid_to=now()` on prior row) + INSERT-new (active row with `valid_to=NULL`) in same transaction — no window where 0 active rows or 2 active rows possible, (e) `GRANT EXECUTE TO anon` so Marketview Settings tab can write via the JWT-scoped function rather than direct table write (table-level INSERT/UPDATE remains REVOKED from anon — only the SECURITY DEFINER RPC has write capability) + `v_merdian_parameter_audit` reverse-chronological view exposes full change history. **ENH-110 RLS triplets shipped** to 8 base tables (`gex_strike_snapshots` 44,953 rows / `gamma_metrics` 39,317 / `signal_snapshots` 9,695 / `ict_zones` 439 / `market_breadth_intraday` 2,790 / `po3_session_state` 42 / `market_spot_session_markers` 96 / `merdian_parameters` 11) — each `ALTER TABLE ENABLE ROW LEVEL SECURITY` + `CREATE POLICY ... FOR SELECT USING (true)` + `GRANT SELECT ... TO anon`; 5 SQL views (`v_gex_strike_pin_zone` + `v_gex_strike_accel_zone` + `v_dealer_flow_sim` + `v_oi_prev_close_snapshots` + `v_merdian_parameter_audit`) granted SELECT to anon. **CRITICAL FINDING — Lovable auto-scaffold granted anon role FULL privileges (DELETE/INSERT/UPDATE/TRUNCATE/REFERENCES/TRIGGER/SELECT) on every consumed table+view rather than SELECT-only.** Discovered post-RLS-triplet application via 13-row anon-grants audit returning 91 rows = 7 privilege types × 13 surfaces. Threat model: anon JWT inlines into Vite bundle at build time via `import.meta.env.VITE_SUPABASE_URL/ANON_KEY` — publicly visible via DevTools on any deployed dashboard; with full grants, anyone holding the site URL could `TRUNCATE signal_snapshots` via PostgREST regardless of RLS (RLS filters rows but GRANT lets role attempt the operation). Remediated same-session via PL/pgSQL DO block iterating 13-surface array with `EXECUTE format('REVOKE ALL ON public.%I FROM anon', t)` + `EXECUTE format('GRANT SELECT ON public.%I TO anon', t)`. Post-remediation audit returned 13 rows, all `privilege_type=SELECT`. No exploitation observed pre-remediation (sole consumer was operator-controlled Marketview build during S39 window). Filed as TD-S39-NEW-1 S2 REMEDIATED. **AWS Marketview hosting pipeline shipped** — `setup_marketview_aws_host.sh` bootstrap ran on EC2 `i-0878c118835386ec2` EIP `13.63.27.85` (eu-north-1, t3.small Ubuntu 22.04): installed nginx 1.18.0 + Node 20.20.2 (replaced Node 12) + git; cloned `https://github.com/balannavin-cyber1/meridian-connect.git` to `/home/ssm-user/merdian-marketview/`; `npm install` + `npm run build` (vite); published `dist/` → `/var/www/marketview/`; nginx site config with SPA fallback `try_files $uri $uri/ /index.html` + 30d cache on hashed assets + no-cache on `index.html` + `/_health` endpoint; `/home/ssm-user/redeploy_marketview.sh` orchestrator for subsequent deploys (git pull + npm install + npm build + rsync to `/var/www/marketview/`). Browser served at `http://13.63.27.85/marketview` (port 80, no TLS, no domain). **AWS networking debug arc** resolved via IMDSv2 token query — `curl -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/security-groups` returned `launch-wizard-1`; operator had been editing orphan `launch-wizard-2` SG (unattached) for hours; adding TCP 80 from 0.0.0.0/0 to `launch-wizard-1` produced instant connectivity. Filed as TD-S39-NEW-4 S4 (orphan SG cleanup). **6 Lovable iteration turns** at `lovable.dev/projects/5988f9ff-50e5-483d-8947-c30528ec8960` (operator upgraded Lovable paid tier mid-session): Turn 1 wrong-template (Lovable defaulted to `tanstack_start_ts_2026-05-12` SSR + Cloudflare Workers — incompatible with nginx static-host target); Turn 2 SPA conversion via explicit prompt to `vite_react_shadcn_ts`, commit `72dc296`; Turn 3 Supabase client installed at `src/lib/supabase.ts` + `.env` committed to PUBLIC repo (anon key exposed but acceptable trust model per RLS boundary), commit `6b95ded`; Turn 4 data wiring with 3 schema adaptations Lovable surfaced (`v_gex_strike_pin_zone` uses `pin_lower`/`pin_upper`/`peak_pin_strike`/`tau_used` columns + `ict_zones` has NO `valid_to` column → order by `detected_at_ts` + `signal_snapshots` has NO standalone `tier` column → use `entry_quality NOT IN ('SKIP','NO_TRADE')`); created `src/lib/queries.ts` (307 lines), commit `2998819 Wired Marketview & Settings` 742 insertions / 455 deletions; Turn 5 polish 6 fixes (label stagger 16px + chart x-axis clip to spot ±2%/5% + stale threshold 60→300s using `signal_snapshots.ts` + ICT zones sort by `abs(zone_midpoint-spot)` ascending + `entry_quality` color chip A=green/B=blue/C=amber/D=red/SKIP=muted + SENSEX GEX bars fallback); Turn 6 final polish (NIFTY 50pt / SENSEX 100pt strike-grid x-axis ticks + interactive chart scroll-zoom + drag-pan + `r` to reset + ATM straddle VRD-style panel today line + 5d avg dashed orange + 09:15→15:30 IST time axis). **Browser verification post-redeploy**: bundle env-var inline check `grep -o 'kilmcowcikwdhvdxwofi' /var/www/marketview/assets/*.js | wc -l = 1` confirmed Supabase URL baked at build time; live data rendering at `http://13.63.27.85/marketview` — NIFTY 23,922.6 + ACCEL [23,600-23,900] + PIN [24,200] + ICT zones nearest-10 panel + today's signals D-quality stream + ATM straddle ₹308·5d avg ₹299; SENSEX 75,922.22 + 100pt ticks + dealer flow ±195,839 Cr + ATM straddle ₹43·5d avg ₹621 (today dramatically below 5d avg — interesting market color not bug, confirmed legit data). **`stale 612s` badge fires post-15:30 IST close** = genuine signal_snapshots staleness 10+min stamp from last live cycle, not display bug (TD-S39-NEW-5 S3 filed to confirm via live-day verification). 5 new TDs filed S39: **TD-S39-NEW-1 S2 REMEDIATED** Lovable auto-grant exposure (proper-fix patch script `audit_anon_grants.sql` queued for repo, runs as Supabase SQL editor block pre-deploy on any future Lovable iteration); **TD-S39-NEW-2 S3** Marketview ICT zone label collision cosmetic (TIER2 BULL_FVG / TIER2 BEAR_FVG labels stack vertically in dense band near spot); **TD-S39-NEW-3 S3** `.env` in public GitHub repo hygiene — pending operator local `git rm --cached .env` + push (Lovable can't push removal commits from its side); **TD-S39-NEW-4 S4** launch-wizard-2 orphan SG cleanup (verify zero attached resources via IMDSv2 audit then delete); **TD-S39-NEW-5 S3** Marketview stale-badge threshold verification — current 300s threshold needs live-day confirmation that 600s+ values reflect genuine staleness rather than display bug. **0 TDs CLOSED S39** (TD-S37-01 closure via `patch_s39_enh83_view_tau_rewrite.py` PENDING operator run against `sql/2026-05-25_enh81_v_gex_strike_pin_zone.sql` + `..._accel_zone.sql` swapping hardcoded `tau_used := 0.3` for `get_parameter_num('pin.tau.{symbol}')` lookup — patch script staged at `/home/claude/patch_s39_enh83_view_tau_rewrite.py`). **§D.21 added to Assumption Register** (4 rows D.21.1-D.21.4: D.21.1 Lovable auto-grant safety REFUTED + D.21.2 anon-key-in-public-repo trust model VALIDATED + D.21.3 IMDSv2 attached-SG check mandatory REFUTED + D.21.4 Lovable framework default SPA-conversion REFUTED). **0 new ADRs S39** (execution against ADR-016 parameter calibration pattern via `merdian_parameters` ALTER + ADR-017 Operator Console Design Principles via Marketview ship). **0 production code patches S39** (all changes were backend DDL via Supabase SQL editor + frontend Lovable iterations + AWS hosting infra; no local Python writer patches). **Cross-doc files modified this session**: Enhancement Register (this entry + Scope row bumped to ENH-01..ENH-112 + Part 4 detail blocks for ENH-110 Phase 1 SHIPPED and ENH-83 SHIPPED + Part 5 Change Log row), session_log.md (S39 prepended), CURRENT.md (S39 Last session block prepended, S38 demoted to Previous per no-crunch), tech_debt.md (5 new TDs TD-S39-NEW-1/2/3/4/5 prepended above TD-S38-NEW-1 Active section), MERDIAN_Assumption_Register.md (§D.21 added with 4 rows D.21.1-D.21.4 + cross-refs + 6 open follow-ups; footer S38 → S39), merdian_reference.json v29 → v30 (S39 change_log + session_log entries + new artifact inventory + AWS Marketview infrastructure entry), MERDIAN_Decision_Index.md (footer maintenance note Session 38 → Session 39 — no new ADRs S39), CLAUDE.md v1.28 → v1.29 (S39 engineering discoveries section + 5 settled-decisions added preserving full v1.28 → v1.1 history verbatim). Total 8 canonical files updated per Doc Protocol v4 Rule 3 + Rule 9 session-end checklist; full-file downloads no-crunch discipline maintained throughout. Project knowledge upload pending S40.) 2026-05-25 (Session 36 — **ENH-99 PROPOSED → SHIPPED** capture-layer resilience (TD-080 CLOSED). Three components shipped via 3-iteration patch history (`patch_s36_enh99.py` abandoned at v1 dry-run RETRY_UTILS anchor failure CRLF/LF straddle; v2 INGEST+JANITOR APPLIED live, RETRY_UTILS still failed deep mismatch; v3 RETRY_UTILS APPLIED via regex-anchor `def retry_call\(.*?raise RuntimeError\([^)]*\)` with re.DOTALL, 947 matched chars). **Component 1 — `gamma_engine_retry_utils.py` patched** (+996 bytes, backup `_PRE_S36.py`, AST validated pre+post): new kwarg `retry_predicate: Callable[[Exception], bool] | None = None` added to `retry_call` signature; per-attempt predicate evaluation (non-predicate exceptions raise immediately without consuming retry budget); `[RETRY_BURN_DOWN]` stderr telemetry tag on final failure carrying script identity + last exception class + attempt count; backwards-compatible — all existing call sites without `retry_predicate` continue exception-blind behavior unchanged. **`ingest_option_chain_local.py` patched** (+504 bytes, backup `_PRE_S36.py`): 2 Dhan retry sites at lines 316 + 346 bumped from `attempts=3, delay=5.0, x1.5` to `attempts=6, delay=15.0, x1.5, retry_predicate=is_dhan_429`; ~24s → ~96s retry budget vs ~60s Dhan quota window; local `is_dhan_429(exc)` predicate checks `getattr(exc, 'status', None) == 429` OR string-match on `'too many requests'` / `'805'` in exception repr; Dhan 401 tokens intentionally NOT matched (Mode B is solved upstream and 401 retry would mask re-regression). Supabase INSERT retry site at line 417 NOT touched (different exception class, no quota semantics). **Component 2 — `orphan_run_janitor.py` NEW file** (Local): env-aware raw HTTP per house convention (3-iteration discovery — v1 supabase-py KeyError, v2 `Prefer: return=representation` 400 from PostgREST per D.18.3 RLS interaction, v3 dropped Prefer header + per-row error tolerance + body printing); int4 duration clamp `min(int(age_ms), 2_147_483_647)` per D.18.4 (`script_execution_log.duration_ms` is int4; orphan ages > ~24 days overflow `2^31 - 1`); PATCHes RUNNING rows aged > 5min to `exit_reason='DATA_ERROR'` + `notes='ORPHAN_RECOVERED: age_min=N'` prefix + `finished_at=now()` + clamped `duration_ms`; operates within `script_execution_log` CHECK constraint `chk_exit_reason_valid` closed set (does NOT propose 'ORPHANED' literal extension); daily audit greps `notes LIKE 'ORPHAN_RECOVERED%'` for visibility. **`MERDIAN_Orphan_Janitor` Task Scheduler task registered** weekly Mon-Fri 09:14 IST (Hidden + IgnoreNew + 5min execution limit + battery flags + Interactive Limited principal — same conventions as 19 other MERDIAN_* tasks established S29). Smoke-fire test 2026-05-25 17:26:26 closed 22/24 orphans + 2 REPL stragglers (after int4 clamp fix). Final state: 0 RUNNING > 5min. Task count 19 → 20. **Component 3 — telemetry**: `[RETRY_BURN_DOWN]` stderr tag visible to Task Scheduler log output + Telegram alert path on supervisor pipe. **Component 4 DEFERRED to S37+** — `merdian_daily_audit.py` config schema visibility needed before threshold additions for `[RETRY_BURN_DOWN]` rate + `notes LIKE 'ORPHAN_RECOVERED%'` rate. **Mode B (token 401) DROPPED from S36 scope** as upstream-resolved S29 — zero post-S29 401s in 11 instrumented days (`dhan_token_probe_log` from 2026-05-10). **Failure-shape diagnosis** against `script_execution_log` codified as engineering pattern in §D.18.2 — instrument the failure log before extending the retry layer. Multi-modal failure-shape taxonomy (Mode A 429 quota / Mode B 401 token / Mode C orphan RUNNING) generalizes to every capture/ingest service. **TD-080 CLOSED via ENH-99 SHIPPED.** **TD-S30-CANDIDATE-1 CLOSED-MISDIAGNOSIS** (writer never regressed — historical raw-rupees window from pre-S27 mis-labeled at S29 close; 7 sessions wasted on the inverted diagnosis order; foundational diagnosis-ordering lesson codified §D.18.1). **No new ENH numbering this session — ENH-99 consumed the reservation; ENH-103-109 occupied per S33-S35; next free is ENH-110.** Cross-doc files modified this session: Enhancement Register (this entry + Part 1 status table ENH-99 SHIPPED row insertion + Part 4 ENH-99 detail block appended after S35 closing marker + Part 5 Change Log row), session_log.md (S36 prepended), CURRENT.md (S36 Last session block prepended, S35 demoted to Previous per no-crunch), tech_debt.md (TD-S30-CANDIDATE-1 + TD-080 closure rows + 4 new TDs TD-S36-NEW-1/2/3/4 prepended Active), MERDIAN_Assumption_Register.md (§D.18 added with 4 rows D.18.1-D.18.4 + cross-refs + open follow-ups; footer S35 → S36), merdian_reference.json v26 → v27, MERDIAN_System_Map.md (§A.S36 + §B.S36 sections + Update log row + footer S35 → S36), MERDIAN_Deployment_Topology.md (§7.2 19 → 20 task table + MERDIAN_Orphan_Janitor row + §1 task count + S36 counts addendum + Update log row + footer S35 → S36), CLAUDE.md v1.25 → v1.26 (S36 engineering discoveries section + 6 settled-decisions added preserving full v1.25 → v1.1 history verbatim). MERDIAN_Decision_Index.md UNCHANGED (no new ADR accepted S36). Total 9 canonical files updated per Doc Protocol v4 Rule 3 + Rule 9 session-end checklist; full file downloads no-crunch discipline maintained. Project knowledge upload pending S37.) 2026-05-24 (Session 35 — **ENH-109 NEW filed PROPOSED P3** (next session) graduate ICICI Breeze API as canonical historical options backfill source — Phase 3 GEX time-series prerequisite per ADR-002 v2 P7/P8; full-chain capability with no ATM±N cap, 3-year lookback, 5000 calls/day / 100/min throttle, SEBI static-IP whitelist post-2026-04-01 (operator already whitelisted via MERIDIAN AWS Elastic IP 13.63.27.85), SENSEX symbology `stock_code='BSESEN'` empirically discovered via 6-variant probe; replaces vendor renewal cycle dependency + S22 broken Kite backfill + Dhan rollingoption ATM±10 cap; demonstrated capability via S35 2026-04-16 surgical fill writing 107,630 HOCS rows (NIFTY 61,899 + SENSEX 45,731) `source='breeze_backfill_s35'` in 4-5min wallclock from MERIDIAN AWS; full-build gating decision linked to ADR-013 PROPOSED. **ENH-106 status update v7 → v8/v8.1/v8.2 IMPLEMENTED** (dual-source chain reader: v8 per-tuple split routing at boundary 2026-04-01 UTC + `option_pnl_source TEXT` audit column; v8.1 expiry calendar UNION vendor + HOCS; v8.2 swap HOCS pagination for RPC `get_hocs_distinct_expiries(text)` STABLE function + `(symbol, expiry_date)` covering `idx_hocs_symbol_expiry` index; TRUNCATE + full re-backfill 19,571 outcomes in 2,107s — NIFTY 8,925 + SENSEX 10,646; 81% post-Apr-2026 retest recovery on zone-primitive denominator; structural residual 75 attributed to TD-S35-NEW-1 HOCS strike-coverage limit). **No new closures; no rejections; ENH numbering unchanged ENH-109 placed at next monotonic slot** (ENH-99 reservation for TD-080 Dhan 429 retry layer preserved per Doc Protocol v2 Rule 5; ENH-103-108 occupied per S33-S34). **Cross-references new this session:** TD-S35-NEW-1 S2 (HOCS strike-coverage structural limit — `ingest_option_chain_local` captures ATM±N per cycle, retests with large spot drift miss held-strike at retest moment) — recovery via ADR-013 Breeze canonical adoption decision; TD-S35-NEW-2 S1 (pre-Apr-2026 vendor uncatalogued in System Map — bus-factor-of-one institutional knowledge at risk); TD-S35-NEW-3 S4 (SENSEX `stock_code='BSESEN'` on Breeze not in public docs); TD-S35-NEW-4 S3 (`build_ict_primitives.py upsert_outcomes` INSERT-only — schema column adds require TRUNCATE+recompute or per-cohort DELETE). **ADR-012 status update ACCEPTED S34 → IMPLEMENTED S35** via writer v9 — 5 sl_* columns + SL evaluation block in `compute_retest_atm_pnl` (BULL: close < zone_low × (1−X); BEAR: close > zone_high × (1+X); X = `SL_BUFFER_PCT_DEFAULT = 0.005`); reuses v8 chain cache for SL exit premium lookups with no new DB round-trips; level primitives skip SL by design; `pnl_with_sl_pct` falls back to `option_pnl_eod` on no-trigger; single-cell n=5 verified on 2026-05-14 NIFTY M5 cohort showing BEAR SL exits 13-14pp better than held-to-EOD; full validation cohort gated on S36 TRUNCATE + full recompute. Cross-doc files modified this session: Enhancement Register (this entry + ENH-109 detail block in Part 4 + Change Log row in Part 5), session_log.md (S35 prepended), CURRENT.md (S35 Last session prepended, S34 demoted to Previous per no-crunch), tech_debt.md (4 new TDs prepended TD-S35-NEW-1/2/3/4 + TD-S34-NEW-4 Resolution row appended), merdian_reference.json v25→v26, MERDIAN_Decision_Index.md (ADR-012 IMPLEMENTED annotation + ADR-013 PROPOSED row + Pending ADRs ADR-012 status update body), MERDIAN_Assumption_Register.md (§D.17 added with 4 rows D.17.1-D.17.4 + footer update Session 34 → Session 35), CLAUDE.md v1.24→v1.25 (S35 engineering discoveries section + 5 settled-decisions added preserving full v1.24→v1.1 history verbatim). Total 10 canonical files updated per Doc Protocol v4 Rule 3 + Rule 9 session-end checklist; full file downloads no-crunch discipline maintained. Project knowledge upload pending S36.) 2026-05-21 (Session 31-B — **ENH-100 NEW filed PROPOSED P0** outcomes-magnitude profiling + ATM PnL + DTE: 13 additive columns on `ict_primitive_outcomes` (forward_5/15/60/120m_pct + forward_eod_pct + mfe_pct + mae_pct + time_to_mfe_min + atm_pnl_5/15/30/60m_pct + dte_at_formation) re-compute ~30s/symbol; gates ENH-101 stop-loss optimization and answers operator's six S31-B Q2 follow-up questions (magnitude profiling, "how far did the move go", ATM PnL + DTE, sweep reversal magnitude, optimum stop loss, optimum entry technique, D/H FVG retest distance); falsification: post-build column agreement to within 1bp of locally-computed forward returns + 5% of `hist_option_bars_1m` premium-percent change on 100-sample audit. **ENH-101 NEW filed PROPOSED P1 BLOCKED-BY-ENH-100** stop-loss optimization from MAE distribution: 90th percentile of `mae_pct` among trades profitable at canonical exit horizon per (symbol, TF, primitive_type, direction, retest_or_formation) cell with N≥30; per-cell `stop_distance_pct` table + Pine overlay annotation + live routing wire via `enrich_signal_with_ict()`; `MERDIAN_ENH101_ENABLED` env flag default OFF; falsification: 30-day audit on false-positive stops >25% relaxes threshold to 95th-pct, sub-5% drawdown-beyond-stop tightens to 85th-pct. **ENH-102 NEW filed PROPOSED P1** H-FVG-retest signal isolation: codify S31-B ADR-009 Phase-1 holdout split four-bucket finding (NIFTY H BEAR_FVG retest 75.0→85.2 +10.2; NIFTY H BULL_FVG retest 64.3→90.0 +25.7; SENSEX H BEAR_FVG retest 76.6→92.0 +15.4; SENSEX H BULL_FVG retest 70.2→80.8 +10.6 — all four hold AND strengthen on holdout) into live signal routing rule; `MERDIAN_ENH102_ENABLED` env flag default OFF pending D.13.1 cohort-translation re-validation on `signal_snapshots` runtime cohort at N≥30 per (symbol, direction) with 10pp transfer tolerance per D.8.2; integration target S31-C consumer rewire scope; live deployment additionally gated on ENH-100 (sizing/stop calibration prerequisite). **ENH numbering note:** ENH-99 reservation for TD-080 Dhan 429 retry layer + circuit breaker (S29/S30 carry-forward, P0_SECONDARY S31+) explicitly preserved — ENH-100/101/102 skip the reserved slot per Doc Protocol v2 Rule 5 monotonic-no-reuse discipline. **Source context:** S31-B Wave 1 ADR-004 ICT primitive canon backfill produced NIFTY 8838 + SENSEX 10561 primitives + outcomes rows (1:1) over 2025-04-01 → 2026-05-19 window in 156.3s total (Task 4 baseline); ADR-009 Phase-1 holdout split executed on resulting cohort produced the headline H-FVG-retest validation that justifies the entire S31-B effort; Pine v6 visual overlay Task 5 was descoped from S31-B by operator decision after multi-iteration ergonomic walls (descending for-loop `by -1` requirement, if/else type-compat CE10235, `var int` global mutation CE10088 wrapping in array.from(0), `close[1] + lookahead_off` double-shift bug on per-TF close fetches, `max_boxes_count=500` hard cap GC silently swallowing 1428 of 1928 zones); ADR-004 status **IMPLEMENTED** for Wave 1 (5 of 15 primitives — OB §5.1, FVG §5.2, PDH/PDL §6.1, Sweep §7.1, Displacement §7.2). **No ENH closures this session.** **No ENH status updates this session beyond NEW filings.** Cross-doc files modified: Enhancement Register (this entry + Part 1 status table 3 rows + Part 4 detail blocks 3 entries), session_log.md (S31-B prepended), CURRENT.md (S31-B Last session block prepended, S30 demoted to Previous session per no-crunch), tech_debt.md (TD-S31B-NEW-1 Pine visual MTF-breach with Pine v6 ergonomic catalog deferred), merdian_reference.json v22→v23, MERDIAN_Decision_Index.md (ADR-004 IMPLEMENTED row prepended above ADR-002 v2 + Pending ADRs table ADR-004 status updated), MERDIAN_Assumption_Register.md (new §D.14 added with 5 rows D.14.1-D.14.5 + cross-refs + open follow-ups), CLAUDE.md v1.21→v1.22 (S31-B engineering discoveries section + 4 settled-decisions added preserving full v1.21→v1.1 history verbatim). Total 8 canonical files updated per Doc Protocol v4 Rule 3 + Rule 9 session-end checklist; full file downloads no-crunch discipline maintained. Project knowledge upload pending S32.) 2026-05-17 (Session 30 — **ENH-97 RE-EVALUATE-on-live-cohort queue added** (S29 SHIPPED-AS-LOGGING disposition preserved on 5m-batch cohort; live cohort re-evaluation gated on `vol_analytics` accumulation to N≥30 per ICT-pattern × RR-regime bucket, ~3 calendar months). **ENH-76 + ENH-77 + ENH-88 + tier multiplier ENV-DISABLED** via commit `2604fc2` (4 env-flag patches deployed Local + AWS via `apply_s30_patches.py`; defaults OFF; reversible per S31 per-pattern N≥30 live-cohort validation per D.13.1 cohort-translation general principle codified in Assumption Register §D.13). **ENH-99+ slot reservation preserved** for TD-080 Dhan 429 retry layer + circuit breaker (S29 carry-forward; P0_SECONDARY S31 spec). **Cross-refs new this session:** TD-S30-NEW-3 S1 (OB attachment broken at signal-builder layer — `enrich_signal_with_ict()` or callers; investigation S31 P0) blocks per-OB-pattern live-cohort re-validation including ENH-76/77 re-evaluation. TD-S30-NEW-6 S3 (replay_build_trade_signal.py lacks ENH-88; ~30 min patch) — affects ADR-008 what-if experiment validity on cohorts intersecting ENH-88 decisions. No new ENH entries this session; ENH numbering unchanged.) 2026-05-16 (Session 29 — **ENH-97 status update PROPOSED → SHIPPED-AS-LOGGING.** Stage 1 + Stage 2 vol_analytics backfill complete (19,520 + 24,758 rows full year). Phase 0b verdict on ADR-002 v2 P7 4-way regime gate = **FAIL** (χ²=1.56 p≈0.30 on 1,968 regime-tagged signals; overall WR 46.2%; RR-conditional WR not statistically distinguishable from baseline). Phase 0b salvage test on COMPRESSED veto binary = **FAIL on power** (bootstrap CI [-3.36, +17.69]pp INCLUDES ZERO; median P&L negative both buckets). Per ADR-002 v2 falsification commitment (recorded in this entry below), ENH-97 PIVOTS from signal-time gating to logging-only — `vol_analytics` regime column written for future analysis, no signal-time gate. Verdict implication: ICT cohort itself median-negative across all regimes; variance dominates the signal at this cohort size; more parameter tweaks ≠ statistical power. Codified as candidate for ADR-009 calibration-discipline content (Phase 0b FAIL means abandon dimension, not retry). **ENH-80 UNBLOCKED** by S29 TD-094 RECLASSIFIED-STALE (vendor data populated `hist_option_bars_1m.oi` 99.9% across 12 months; per-strike GEX implementable now); ENH-80 P5 S30 carry-forward. ENH-98 unchanged (PROPOSED — Phase 3 prep deferred). ENH-99+ slot reserved for TD-080 Dhan 429 retry layer + circuit breaker ENH spec (P0_SECONDARY S30 carry-forward; TD-080 PROMOTED to S1 RECURRING this session, 3rd documented occurrence). Same session also resolved 8 TDs (TD-061 + TD-063 + TD-083 + TD-NEW-A/E/F/I/J — five same-session NEW+RESOLVED setting new MERIDIAN record after S28's six) and filed 4 new TDs pending S30+ (TD-NEW-B/C/D/H) + 1 S30 candidate (TD-S30-CANDIDATE-1 live writer Cr unit regression).) 2026-05-13 (Session 28 — **ENH-97 + ENH-98 NEW filed as PROPOSED** per ADR-002 v2 carry-forward from S27. P2 deferred from S27 by operator consent now closed. Renumbered from verbally-NEW "ENH-84"/"ENH-85" at formal-filing-time due to slot collision: ENH-84 slot was already occupied by SHIPPED REFRESH ZONES dashboard button (S14, 2026-04-30) and ENH-85 slot by PROPOSED-DEFERRED PO3 Session Direction Lock (S13, design space reduced via Exp 47b S15); per Doc Protocol v2 Rule 5 (monotonic, no ID reuse, REJECTED IDs keep their slot), new entries filed at next available monotonic IDs — **ENH-97 (vol_analytics + RR ratio writer, ADR-002 v2 P7, Tier 1)** and **ENH-98 (vanna/charm second-order Greeks, ADR-002 v2 P8, Tier 2)**. Cross-document rename propagation (S27/S28 references to "ENH-84"/"ENH-85" in NEW-context lines across `CURRENT.md`, `CLAUDE.md` settled-decisions S27+S28 blocks + v1.18/v1.19 footers, `MERDIAN_Assumption_Register.md` §D.10/§D.11.4, `session_log.md` S27 entry, `tech_debt.md` B21 cross-ref, `merdian_reference.json` S27 change_log entry, `MERDIAN_Deployment_Topology.md` §Update-log S28 row, and `ADR-002 v2` §P7/§P8/build-sequence) queued as **TD-NEW-15** in `tech_debt.md` — known-stale-window risk codified there; OLD-context references (S13/S14/S15 historical) preserved unchanged. Cross-linked to Assumption Register §D.10.1 (RR ratio independent edge LIVE pending Phase 0b validation = pending ENH-97) and §D.10.8 (vanna/charm Phase 1/2 consumption deferred LIVE pending Phase 3 backtest). ENH-97 build is the gating prerequisite for Phase 0b overlay calibration study (P3 carry-forward); ENH-98 build deferred until Phase 2 deployment plan committed. Same session also closed P1 broken-window `gamma_metrics` backfill (587/587 rows clean across 2026-05-08 + 2026-05-11) and resolved TD-NEW-4, TD-NEW-5, TD-NEW-6, TD-NEW-8, TD-NEW-12, TD-NEW-13.) |
| Purpose | Forward-looking and historical register of all enhancement proposals, their status, evidence, and delivery. |
| Authority | Current operational state of each ENH. Session appendices win on session-specific rationale; this register wins on current status. |
| Update rule | Update in-place (append or edit). Do NOT create a new versioned file. |
| Numbering | Per Documentation Protocol v2 Rule 5 (2026-04-19): monotonic integers, REJECTED IDs keep their slot as rejection record. |

---

## Conventions

- **Status values:** COMPLETE, PROPOSED, IN PROGRESS, DOCUMENTED, PARTIAL, DEFERRED, STUBBED, PRODUCTION, RESEARCH TRACK, SUPERSEDED, REJECTED, PIVOTED.
- **History field** in each entry shows status progression across register versions.
- **Rejected IDs** retain their number as a rejection record. Do NOT reuse.
- **Sub-items** (e.g. ENH-51a through ENH-51f) belong to their parent ID's block.
- Today's session commits are cross-referenced where relevant.

---

## Part 1 -- Status Summary

Sortable table of all 122 IDs. For full detail see Part 4.

| ID | Title | Priority Tier | Status |
|---|---|---|---|
| ENH-01 | ret_session — Session Return to Momentum Engine | 1 | **COMPLETE** |
| ENH-02 | Put/Call Ratio (PCR) Signal | 1 | **IN PROGRESS** |
| ENH-03 | Volume/OI Ratio Signal | 1 | **COMPLETE** |
| ENH-04 | Chain-Wide IV Skew Signal | 1 | **COMPLETE** |
| ENH-05 | CONFLICT Resolution Logic | 1 | **SUPERSEDED by ENH-35** |
| ENH-06 | Pre-Trade Cost Filter (Almgren-Chriss Bid-Ask Model) | 1 | **COMPLETE** |
| ENH-07 | Basis-Implied Risk-Free Rate | 1 | **A: CLOSED (no-op, S62) · B: SHIPPED-Measure (S61)** |
| ENH-08 | Vega Bucketing by Expiry | 1 | **DEFERRED** |
| ENH-09 | Heston Calibration Layer | 2 | **PROPOSED** |
| ENH-10 | Theoretical Option Pricing (Monte Carlo) | 2 | **PROPOSED** |
| ENH-11 | Calibrated Strike Selection for Vertical Spreads | 2 | **PROPOSED** |
| ENH-12 | Calendar Spreads (Vol Term Structure Expression) | 2 | **PROPOSED** |
| ENH-13 | Straddles and Strangles (Pure Vol Direction) | 2 | **PROPOSED** |
| ENH-14 | Skew Trades / Risk Reversals | 2 | **PROPOSED** |
| ENH-15 | Expected Value Computation for Position Sizing | 2 | **PROPOSED** |
| ENH-16 | Greeks-Aware Position Sizing | 2 | **PROPOSED** |
| ENH-17 | Vol-Uncertainty Scaling (xi-Based Position Sizing) | 2 | **PROPOSED** |
| ENH-18 | Model-State Stops (Exit on Thesis Break, Not Price) | 2 | **PROPOSED** |
| ENH-19 | Profit-Taking on Mispricing Convergence | 2 | **PROPOSED** |
| ENH-20 | Delta Hedging Cadence (Gamma/Vanna Driven) | 2 | **PROPOSED** |
| ENH-21 | Calibration Quality Guard | 2 | **PROPOSED** |
| ENH-22 | Calibrated Vol Surface as Standalone Data Product | 3 | **PROPOSED** |
| ENH-23 | REST API — Stage 1 (Signal Polling) | 3 | **PROPOSED** |
| ENH-24 | REST API — Stage 2 (Real-Time WebSocket + Historical) | 3 | **PROPOSED** |
| ENH-25 | Strategy Proposal API — Stage 3 | 3 | **PROPOSED** |
| ENH-26 | Quantum Annealing for Heston Calibration | 4 | **RESEARCH TRACK** |
| ENH-27 | Quantum Amplitude Estimation for Monte Carlo | 4 | **RESEARCH TRACK** |
| ENH-28 | Historical Data Ingest Pipeline | 1 | **COMPLETE** |
| ENH-29 | Signal Premium Outcome Measurement | 1 | **PIVOTED** |
| ENH-30 | SMDM Infrastructure (Track 2) | 1 | **PARTIAL** |
| ENH-31 | Expiry Calendar Utility | 1 | **COMPLETE** |
| ENH-32 | S3 Warm Tier Archiver | 1 | **STUBBED (see ENH-52b)** |
| ENH-33 | Pure-Python Black-Scholes IV Engine (NEW) | 1 | **PRODUCTION** |
| ENH-34 | Live Monitoring Dashboard (NEW) | 1 | **PRODUCTION** |
| ENH-35 | Historical Signal Validation | 1 | **COMPLETE** |
| ENH-36 | hist_* to live 1-min spot promotion | 1 | **COMPLETE** |
| ENH-37 | ICT Pattern Detection Layer | 1 | **COMPLETE** |
| ENH-38 | Live Kelly Tiered Sizing | 1 | **COMPLETE** |
| ENH-39 | Capital Ceiling Enforcement | 1 | **COMPLETE** |
| ENH-40 | Signal Rule Book v1.1 | 1 | **COMPLETE** |
| ENH-41 | BEAR_OB DTE Gate — Combined Structure | 1 | **DOCUMENTED -- code pending execution layer** |
| ENH-42 | Session Pyramid — Deferred | 2 | **DEFERRED** |
| ENH-43 | Signal Dashboard | 1 | **COMPLETE** |
| ENH-44 | Capital Management | 1 | **COMPLETE** |
| ENH-45 | hist_spot_bars_1m Zerodha Backfill | 1 | **COMPLETE** |
| ENH-46 | Process Manager | 1 | **COMPLETE** |
| ENH-47 | MERDIAN_PreOpen Task (C-07b permanent fix) | 1 | **COMPLETE** |
| ENH-48 | Phase 4A Execution Layer | 1 | **COMPLETE** |
| ENH-49 | Phase 4B — Semi-Auto Order Placement | 1 | **COMPLETE** |
| ENH-50 | Phase 4C — Full Auto | 1 | **PROPOSED** |
| ENH-51 | WebSocket Feed + AWS Cloud Migration | 1 | **IN PROGRESS (51a COMPLETE)** |
| ENH-51a | (no title -- see None) | 1 | **COMPLETE** |
| ENH-51b | (no title -- see None) | 1 | **PROPOSED** |
| ENH-51c | (no title -- see None) | 1 | **PROPOSED** |
| ENH-51d | (no title -- see None) | 1 | **PROPOSED** |
| ENH-51e | (no title -- see None) | 1 | **DEFERRED** |
| ENH-51f | (no title -- see None) | 1 | **DEFERRED** |
| ENH-52 | Dhan Expired Options 5-Year Backfill | 1 | **PROPOSED** |
| ENH-52b | S3 Warm Tier Archiver (was HIST-02) | 1 | **DEFERRED (Phase 5)** |
| ENH-53 | Remove breadth regime as hard gate | 1 | **COMPLETE (PROMOTED)** |
| ENH-54 | HTF Sweep Reversal Trade Mode | 1 | **REJECTED** |
| ENH-55 | Momentum opposition hard block | 1 | **COMPLETE (PROMOTED, ENV-DISABLED 2026-05-10 Session 26)** — runtime disabled by env flag default OFF after 24-day production data N=44 OPPOSED at 79.5% WR directionally falsified Exp 20 hypothesis; reversible via `MERDIAN_ENH55_ENABLED=1`; see Assumption Register §D.9 |
| ENH-56 | Premium sweep detector (monitor phase) | 1 | **PROPOSED (MONITOR ONLY)** |
| ENH-57 | MTF OHLCV infrastructure | 1 | **COMPLETE** |
| ENH-58 | hist_pattern_signals table | 1 | **COMPLETE** |
| ENH-59 | Patch script syntax validation rule | 1 | **COMPLETE** |
| ENH-60 | UnboundLocalError in build_trade_signal_local flow-modifier block | 1 | **COMPLETE** |
| ENH-61 | V3 trade_allowed=True unconditional reset at DTE block | 1 | **COMPLETE** |
| ENH-62 | Shadow runner dead since 2026-04-15 | 1 | **COMPLETE** |
| ENH-63 | IV-scaled lot sizing multiplier | 1 | **REJECTED** |
| ENH-64 | Pre-pattern sequence features + afternoon skip + FVG low-IV downgrade | 1 | **COMPLETE** |
| ENH-65 | Remove duplicate Kelly-write block + cache expiry index | 1 | **COMPLETE** |
| ENH-66 | Trading calendar auto-insert must populate open_time/close_time | 1 | **COMPLETE** |
| ENH-67 | latest_market_breadth_intraday is a VIEW — dashboard shows stale counter (was C-08) | 1 | **PROPOSED** |
| ENH-68 | Runner re-reads .env per cycle (tactical stopgap for stale-memory bug class) | 1 | **COMPLETE (tactical, replaced by ENH-74)** |
| ENH-69 | Supervisor staleness threshold shorter than cycle duration (false-restart loop) | 1 | **PROPOSED** |
| ENH-70 | Preflight rewrite — dry-run write-contract enforcement, not probe theater | 1 | **PROPOSED** |
| ENH-71 | Write-contract layer — script_execution_log + ExecutionLog helper (foundation) | 1 | **COMPLETE** |
| ENH-72 | Propagate ExecutionLog to 9 remaining critical scripts | 1 | **CLOSED 2026-04-21** |
| ENH-73 | Dashboard truth + alert daemon contract-violation rules (Session 6) | 1 | **PROPOSED** |
| ENH-74 | Live config layer — core/live_config.py (Session 5, strategic replacement of ENH-68) | 1 | **PROPOSED** |
| ENH-73a | Tradable signal alerts via existing pipeline alert daemon (Session 9 wave 2) | 1 | **SHIPPED 2026-04-26** |
| ENH-73b | Dashboard latched-signal panel (Session 9 wave 2, deferred) | 1 | **PROPOSED-DEFERRED** |

| ENH-84 | Dashboard "Refresh Zones + Pine" Button (intraday) | 1 | **SHIPPED 2026-04-30** |
| ENH-85 | PO3 Session Direction Lock (anti-flip-flop) | 1 | **PROPOSED-DEFERRED — design space reduced Session 15 via Exp 47b (slower-anchor falsified); remaining paths: hard PO3 lock OR persistence filter** |
| ENH-86 | Dashboard WIN RATE Section Redesign | 1 | **SHIPPED v1 2026-04-30 (v2 BLOCKED/ALLOWED prominence DEFERRED)** |
| ENH-87 | hist_pattern_signals deprecation review | 2 | **PROPOSED-DEFERRED** (Session 16) |
| ENH-88 | BULL_FVG production routing requires recent BULL_OB context (90 min lookback) | 1 | **COMPLETE (SHIPPED 2026-05-10 Session 26)** — `build_trade_signal_local.py` ENH88_LOOKBACK_MIN=90; commit `8407169`; +12.8pp lift evidence Session 16 Exp 15 Section 18; BEAR-side asymmetry preserved (anti-cluster -16.5pp per ENH-90 — do not mirror) |
| ENH-89 | ENH-37 MTF context hierarchy redesign or removal (LOW outperforms HIGH) | 2 | **PROPOSED-DEFERRED** (Session 16) — Option C shadow A/B test recommended |
| ENH-90 | BEAR_FVG anti-cluster gate (-16.5pp anti-edge with recent BEAR_OB at 90min) | 2 | **CANDIDATE — DEFERRED for N expansion** (Session 17, N=22 currently) |
| ENH-78 | DTE<3 PDH sweep → current-week PE rule | 1 | **SHIPPED 2026-04-30** |
| ENH-79 | PWL weekly sweep detection + signal entry rules | 1 | **PROPOSED** |
| ENH-96 | Dashboard "Gap (vs prev close)" card (prelim 09:08 + final 09:15 vs prev close 16:00) | 1 | **SHIPPED 2026-05-10** |
| ENH-97 | vol_analytics table + RR ratio writer (ADR-002 v2 P7) | 1 | **SHIPPED-AS-LOGGING** (S29 — Phase 0b FAIL on P7 4-way regime gate + COMPRESSED salvage; pivoted from signal-time gating to logging-only; backfill 19,520 + 24,758 rows complete; **see falsification criterion realized in this entry below**) |
| ENH-98 | Vanna/charm second-order Greeks (ADR-002 v2 P8 — Phase 3 prep) | 2 | **IN BUILD (S81)** — deferral LIFTED by operator decision; Hedgewall parity **L7/L8** is the Phase-1 consumer the original block required. Build not started: the go/no-go measurement was **INCONCLUSIVE on a self-contaminated sample** and must be re-run. (S28 P2 — renumbered from S27 verbally-NEW "ENH-85" due to slot collision) **RULED 2026-10-03 (D-4): today's-flow-vs-standing-book ΔOI classification (long/short buildup, covering, unwinding; since prev close; delta-summed; SAME/OPPOSITE vs L13) is IN L7/L8 parity scope — prerequisite, not §2.5 extension (#596). No D3 deviation. L7/L8 disposition still gated on 10-07 A4.** **S92: views applied 2026-10-08 with the S92-C badge; rendered on the Flows tab (`e3fc3d3`, presentation pass `5563bb7`), read as anon 192 ms — L7/L8 BUILT (ADR-025 C7/C8).** **D3 deviation:** D-4 flow-vs-book is not built and stays in PPC-1, post-parity (S92-E). Never labelled "vanna"/"charm" (L78-1). |
| ENH-99 | Dhan 429 retry layer + orphan-run janitor + RETRY_BURN_DOWN telemetry (capture-layer resilience — TD-080 closure) | 1 | **SHIPPED Session 36 — 2026-05-25** — three components shipped via 3-iteration patch history; Component 1: `retry_predicate` kwarg added to `gamma_engine_retry_utils.retry_call` + 2 Dhan sites in `ingest_option_chain_local.py` bumped to attempts=6/delay=15.0/x1.5 predicate-gated (~96s budget vs ~60s quota window); Component 2: NEW `orphan_run_janitor.py` + `MERDIAN_Orphan_Janitor` Task Scheduler task weekly Mon-Fri 09:14 IST (task count 19 → 20); int4 duration clamp at `2^31-1` per D.18.4; Component 3: `[RETRY_BURN_DOWN]` stderr telemetry tag on final retry failure. Component 4 audit thresholds DEFERRED. Mode B (token 401) DROPPED from scope as upstream-resolved S29 (zero post-S29 401s in 11 instrumented days). TD-080 CLOSED. |
| ENH-100 | Outcomes-magnitude profiling + ATM PnL + DTE (extend `ict_primitive_outcomes` schema 8 cols) | 1 | **PROPOSED** (S31-B P0 — gates ENH-101; answers operator's six magnitude questions; ~30s/symbol re-compute; **filed 2026-05-21**) |
| ENH-101 | Stop-loss optimization from MAE distribution (90th pct of profitable trades per TF×type×direction) | 1 | **PROPOSED — blocked by ENH-100** (S31-B; MAE column must exist on outcomes table first) |
| ENH-102 | H-FVG-retest signal isolation — codify ADR-009 holdout-validated edge into live routing rule | 1 | **PROPOSED** (S31-B P1 — NIFTY/SENSEX H BEAR_FVG + BULL_FVG retest all four buckets HOLD + STRENGTHEN on holdout per S31-B ADR-009 Phase-1 split; consumer-rewire integration target S31-C) |
---

| ENH-115 | FII/DII Participant Positioning + Cash Flow | context | **P1 BUILT (S63); P2 (S64) — participant tilt surfaced on Marketview v5 Home + Positioning; Lens 3 wired into ENH-116 compiler from `participant_oi_daily`** |
| ENH-116 | Ambient Environment Intelligence (nightly four-lens verdict + expiry memory) | context | **BUILT + DEPLOYED end-to-end (S64) — `market_environment_snapshots` + `expiry_outcomes` + `v_expiry_base_rates`; compiler L1+L2+L3 + reconcile v2 + Phase-B receipt; forward-accrual labeler; three AWS crons; Marketview v5 ambient console live. Lens 4 macro feed-blocked; Phase-C deferred; **S65: intraday-drift banner (live-vs-settled) prompt ready — deploy pending; 5 Lovable prompt docs reproduced+homed `docs/lovable_prompts/`, anon-grants SQL staged** |
| ENH-117 | Marketview-branded oauth2-proxy sign-in page | infra | **PROPOSED P3 (S64) — `custom_templates_dir` → branded `sign_in.html`; must preserve provider button / `{{.SignInMessage}}`; folds in Google `client_secret` rotation + non-allow-listed denial test; **S65: rotation APPLIED** — new OAuth client (changes id+secret) → `/etc/oauth2-proxy.cfg` updated, `oauth2-proxy` `active (running)` PID 710516 @ 07-04 08:05 UTC; login-verify + old-client delete + denial test pending; branded page stays P3** |
| ENH-120 | OI wall layer - `v_gex_strike_walls` (put/call wall as raw-OI argmax within a ±band·σ moneyness window) | 1 | **SHIPPED 2026-09-15 (S79)** - view live, equivalence gate passed, `wall.band.NIFTY` / `wall.band.SENSEX` / `wall.iv_floor_min` seeded; band parameter **proven wired** by liveness probe (not merely seeded). Gamma-weighted argmax tested and **REJECTED** (collapses to ATM). SQL `sql/2026-09-15_s79_v_gex_strike_walls.sql`, commit `10a7ae5`. **S92 (ADR-025 C3): D2 clause 3 MET** — rendered on the live Marketview board (`255cca0`, re-read on `1deeb87` 2026-10-09). Layer **BUILT**. |
| ENH-121 | Absolute GEX layer - `v_gex_abs_exposure` (sum of abs(gex_cr) beside the signed sum) | 1 | **SHIPPED 2026-09-15 (S79)** - SQL `sql/2026-09-15_s79_v_gex_abs_exposure.sql`, commit `6f4beee`. A `net`-over-`abs` ratio was specced, measured and **DROPPED** - it restates PCR and is the ENH-97 mistake. `net_gex_cr` is a restatement of `gamma_metrics.net_gex` for query convenience and is **NOT** an independent check (ADR-014 §2.5). **APPLIED 2026-09-15** - Section 1 run, verification 3a-3c clean, Section 2 grants applied and `anon` confirmed SELECT-only (D.21.1). **3d EXPLAIN outstanding - TD-S79-NEW-14.** **CORRECTION S80: TD-S79-NEW-14 is RESOLVED** (S79, transcript-only evidence) - `Index Only Scan using ix_gex_strike_snap_sym_ts`, no base-table scan, execution 1.077 ms against planning 2.925 ms. The as-filed clause is kept because it records what was believed; see TD-S80-NEW-14. **S92 (ADR-025 C3): D2 clause 3 MET** — rendered on the live Marketview board (`255cca0`, re-read on `1deeb87` 2026-10-09). Layer **BUILT**. |
| ENH-122 | Gamma concentration layer - `v_gex_concentration` (Herfindahl net/call/put + stored `dte_bucket`) | 1 | **SHIPPED 2026-09-15 (S79)** - SQL `sql/2026-09-15_s79_v_gex_concentration.sql`, commit `dca1116`. First-light 3a/3d/3e PASS both symbols. `hhi_net` **IS** `gamma_metrics.gamma_concentration` by construction - not a second number. Split legs bypass the deep-ITM guard by a **measured** <=0.0021 effect against a 0.01 criterion fixed before the query. Verification split **CAN FIRE / CANNOT FIRE**, now the house pattern. **APPLIED 2026-09-15** - Section 1 run, 3a/3d/3e clean both symbols, Section 2 grants applied and `anon` confirmed SELECT-only (D.21.1). **3f EXPLAIN outstanding - TD-S79-NEW-14.** **CORRECTION S80: TD-S79-NEW-14 is RESOLVED** (S79, transcript-only evidence) - `Index Only Scan using ix_gex_strike_snap_sym_ts`, no base-table scan, execution 1.943 ms against planning 3.197 ms. The as-filed clause is kept because it records what was believed; see TD-S80-NEW-14. **RULED 2026-10-03 (D-5c): conviction = D3 deviation, two-stage. Stage 1: (leader−runnerup margin)·boost(T), boost(T)=2.53·T^−0.5 (cap 3.70, floor T=0.47; D-5b). Stage 2: ×30-session HHI percentile once ENH-133 lands.** **S92 (ADR-025 C3): D2 clause 3 MET** — rendered on the live Marketview board (`255cca0`, re-read on `1deeb87` 2026-10-09). Layer **BUILT**. The true Σs² HHI is shown on the Pin tab from `gex_cycle_history.conc_hhi` (ENH-133). |
| ENH-123 | Max pain over `gex_strike_snapshots` - `v_gex_max_pain`, scoped per `(symbol, run_id, expiry_date)`, emitting `ts` / `dte` / OI coverage / freshness | 1 | **SHIPPED 2026-09-22 (S80)** - SQL `sql/2026-09-22_s80_v_gex_max_pain.sql`, commit `85dfad2`. **NOT a parity layer** - max pain appears nowhere in the fourteen layers or the build order of the Hedgewall parity spec; **ADR-025 D5** files it as **L19**, an extension under spec section 2.5: applied, unrendered, **not counted toward parity**. Equivalence gate PASSED - agreed with the S40 `v_max_pain_by_strike` on both symbols at first light (NIFTY **23,300** / SENSEX **74,400**) from a different base table, a different pivot and snapshots 20 minutes apart, so a real cross-check rather than a tautology. Freshness floor `maxpain.stale_floor_min` probed **CAN FIRE** under `BEGIN`/`ROLLBACK`: `stale_floor_min_used` tracked **30 -> 20 -> 99999** and `is_fresh` flipped **false -> true at an unchanged age**, so the parameter drives the comparison. That closes the **TD-S79-NEW-2** ambiguity for this view. The parameter is deliberately **left unseeded** - the COALESCE default of 30 differs from any value we would seed, keeping a successful read distinguishable from a NULL read. |
| ENH-124 | Pin <-> max-pain distance - `v_gex_pin_maxpain`, in points, strike steps and sigma, with band and corridor tests | 1 | **SHIPPED 2026-09-22 (S80)** - SQL `sql/2026-09-22_s80_v_gex_pin_maxpain.sql`, commit `85dfad2`. **NOT a parity layer** - **ADR-025 D5**, L19, parked. **Emits a DISTANCE, never a verdict**: no tolerance constant appears in the view and none may be added until the history supports one, per **TD-S79-NEW-21**'s measure-then-parameterise ruling. History over **11,795 runs** (`gex_pin_maxpain_history`, S80 backfill): the gap is a **stable -0.4 sigma** - medians -0.32 to -0.66 across **both symbols, every DTE and every session hour**, never changing sign. Max pain sits systematically **below** peak gamma; close to a constant of this market rather than a varying relationship. Exact strike coincidence is **1.2-5.4 %** everywhere **except NIFTY at 0 DTE, which runs 13.9 %** (164/1,182) - ~3x the next cell and ~13x a random landing; **SENSEX at 0 DTE is NOT elevated (3.4 %)**, so this is NIFTY expiry day, not expiry day generically. `max_pain_in_pin_band` is **non-selective** at 20.8-42.1 % regardless of DTE - **TD-S80-NEW-3**. Sigma is the unit: first light gave NIFTY **-4 strikes / -0.587 sigma** against SENSEX **-1 strike / -0.128 sigma** - near-equal in strikes, **4.6x apart in sigma**. `sigma_overstated_expiry_day` carries **TD-S79-NEW-1** in the row rather than in a footnote. |
| ENH-125 | L12 ranked leg - `v_gex_strike_rank` (strikes ordered by abs(gex_cr) within the latest run, signed value carried) | 1 | **SHIPPED 2026-09-22 (S81)** - commit `4fcd740`, SQL `sql/2026-09-22_s81_v_gex_strike_rank.sql`. D2 clauses 1/2/4 MET; **clause 3 PENDING BY DECISION** under ADR-025 Amendment B. First object for which `sql/` == database including COMMENT and GRANT. **RULED 2026-10-03 (D-5a): ranked-pressure leg DECLINED-ON-EVIDENCE. Undisclosed (#558); proximity-|netΓ| and OI-magnet proxies tested over 12 NIFTY γ-runs — top-5 inversion at chance (ρ̄≈−0.04, range −0.70..+0.80, 6/12 neg), OI-magnet undefined at dte=0. Do NOT re-propose a proximity-weighted-gamma pressure key. Ship net-Γ LONG/SHORT sign tag only; pin location via E-D2 max-pain. Evidence: `docs/research/s89_rulings/pressure_leg_decline_S89.md`.** **Correction 2026-10-03: strictly-negative ρ_top5 is 6/12 at c=1.0 and 5/12 at c=0.75 (the 6th at c=0.75 is a float-zero, ρ=−1.4×10⁻¹⁷ on 09-21). The decline stands — mean ρ≈0 at both c (−0.0083 / −0.0833); 5/12 strengthens it. Detail: `docs/research/s89_rulings/pressure_leg_decline_S89.md` §4.** **S92: D2 clause 3 MET** — the rank leg renders as the share-of-gross ladder on the Pin tab (`5563bb7`). **L12 BUILT (ADR-025 C7/C8, S92-F).** **D3 deviation:** the ranked-pressure leg stays DECLINED-ON-EVIDENCE (D-5a). |
| ENH-126 | L14 net-gamma river - `v_gex_net_gamma_river` (one daily net-gamma value per symbol over 90 days, with `dte` and `session_complete`) | 1 | **SHIPPED 2026-09-22 (S81)** - SQL `sql/2026-09-22_s81_v_gex_net_gamma_river.sql`. D2 clauses 1/2/4 MET; **clause 3 PENDING BY DECISION** under ADR-025 Amendment B. **S92 (ADR-025 C3): D2 clause 3 MET** — rendered on the live Marketview board (`255cca0`, re-read on `1deeb87` 2026-10-09). Layer **BUILT**. |
| ENH-127 | L13 live leg - `v_oi_rotation_since_open` (per-strike OI change from the session open, with `is_fresh`) | 1 | **SHIPPED 2026-09-22 (S81)** - SQL `sql/2026-09-22_s81_v_oi_rotation_since_open.sql`. D2 clauses 1/2/4 MET; **clause 3 PENDING BY DECISION** under ADR-025 Amendment B. **S92: D2 clause 3 MET — the OI tab reads this view (`1deeb87`, live 2026-10-09 07:47 IST; ruling S92-G) and the client recompute is deleted.** Read as anon **19.1 ms**, index scans only. **L13 BUILT (ADR-025 C7/C8).** **D3 deviation (S92-H):** SENSEX is withheld (`ΔOI · n/a (SENSEX · TD-S84-NEW-4)`) because its 09:15 anchor can come from a stale vendor row; the guard is post-parity under TD-S84-NEW-4. |
| ENH-128 | `v_max_pain_by_strike` - **retroactive registration** of an object live on Marketview since S40 with no register entry and, until S81, **no DDL in `sql/` at all** | 1 | **BUILT S40 - REGISTERED 2026-09-23 (S81).** Baseline `cebcc03`, fix `b1bb829`. Expiry filter, `ts` + freshness columns and the `latest_ts` cost shape fixed; tie-break and the no-op CTE carried unchanged by instruction. |
| ENH-129 | Depth-aware `eod_health_check` - seven per-symbol checks, a crontab-derived expected set, the two standing S81 assertions and an RLS control | 1 | **PROPOSED 2026-09-24 (S82)** - design only, no code. The script is **manual-only** (no cron line, no unit, no timer) while its own docstring asserts a 00:45 UTC run - ADR-025 D2 clause 2. Implements TD-S82-NEW-3. |
| ENH-130 | L9 IV term structure - `v_iv_term_structure`: ATM IV per listed expiry at the latest cycle, spread vs front, forward vol, term slope | 1 | **SHIPPED 2026-09-24 (S83)** - `sql/2026-09-24_s83_v_iv_term_structure.sql`, 17 cols, grain (symbol, leg). ADR-025 D2 clauses 1/2/4 MET; **clause 3 PENDING BY DECISION** under Amendment B1. **S92 (ADR-025 C3): D2 clause 3 MET** — rendered on the live Marketview board (`255cca0`, re-read on `1deeb87` 2026-10-09). Layer **BUILT**. |
| ENH-131 | L3 repriced zero-gamma level - `v_gex_repriced_flip`: Black-Scholes repricing of the front chain, swept across spot, crossing nearest spot | 1 | **SHIPPED 2026-09-25 (S83)** - `sql/2026-09-25_s83_v_gex_repriced_flip.sql`, 18 cols, grain (symbol). Independent of `gamma_metrics.flip_level` per ADR-025 B7. Clauses 1/2/4 MET; **clause 3 PENDING BY DECISION**. **S92 (ADR-025 C3): D2 clause 3 MET** — rendered on the live Marketview board (`255cca0`, re-read on `1deeb87` 2026-10-09). Layer **BUILT**. |
| ENH-132 | L10 IV surface - `v_iv_surface`: strike x expiry IV mesh at the latest cycle, OTM convention, with a per-leg skew | 1 | **SHIPPED 2026-09-25 (S83)** - `sql/2026-09-25_s83_v_iv_surface.sql`, 21 cols, grain (symbol, ts, expiry_date, strike). Clauses 1/2/4 MET; **clause 3 PENDING BY DECISION**. **S92 (ADR-025 C3): D2 clause 3 MET** — rendered on the live Marketview board (`255cca0`, re-read on `1deeb87` 2026-10-09). Layer **BUILT**. |
| ENH-133 | Per-run layer history table - persist each parity layer scalar output per run, so the layers have history instead of one `ts` | — | **LIVE S90 (AM-1): table applied 2026-10-05 ~17:05 IST (S90-A), writer wired into the runner after gamma+vol (`5ac0ed0`, off switch `ENH133_WRITER_ENABLED`, S90-F), reconciler `55 10 * * 1-5` (`be36d48`); FRONT LEG ONLY by ruling S90-B; first live cycle 2026-10-06 09:15; acceptance on live rows owed (roadmap R0.4).** **PROPOSED (S88 — tier not assigned, operator to rule)** **SCOPE RULED 2026-10-03 (rulings_s89.md — ENH-133 scope ruling): grain (symbol, expiry_date, ts) at the 5-min γ cadence, both legs; session gate `distinct_spot > 1` write-and-flag; retention keep-indefinitely OUTSIDE pg_cron jobid 19; pin_state/held_for_cycles stored carry-forward. Bound spec: `docs/research/s89_rulings/ENH-133_schema_spec_S89.md`; authored-not-applied DDL: `sql/2026-10-03_s89_gex_cycle_history.sql`. **SCHEMA ADR FILED S89: ADR-030** (`docs/decisions/ADR-030-per-cycle-layer-history.md`, ACCEPTED at the S89 close) — the DDL applies **Mon 2026-10-05 ≥ 16:00 IST** against it; the TD-S80-NEW-7 precedent is satisfied in the order it intends (spec bound + DDL committed BEFORE the apply). **TIER STILL OPERATOR-TO-ASSIGN** — note for assignment: **all thirteen sibling parity ENHs (ENH-120…ENH-132) carry Priority Tier 1** (derived from the Part-1 table, S89).**** **S92: the Pin tab reads one session of this table through `v_pin_board` (S92-D, `sql/2026-10-08_s92_v_pin_board.sql`, anon 1.1 ms; anon denied on the table) — pin state, held-for and conviction stage 1 render live (`5563bb7`). L12 BUILT (ADR-025 C7/C8).** |
| ENH-134 | As-of functions for the latest-only views - promote the one-line `AND ts <= :AS_OF` parameterisation into supported functions, parity+control gate as acceptance test | — | **PROPOSED (S88 — tier not assigned, operator to rule)** **COMPLEMENT to ENH-133 (133 forward, 134 for the already-stored window), per the ENH-133 scope ruling 2026-10-03 — supersedes the 'alternatives' framing.** |
| ENH-135 | A dte-0 mode for L3 `v_gex_repriced_flip` and L10 `v_iv_surface` - decide what each publishes on an expiry day rather than refusing | — | **PROPOSED (S88 — tier not assigned, operator to rule)** |
| ENH-136 | `sql_guard.sh` - pre-flight for ad-hoc SQL: write-verb scan, quote-pair balance, wall-clock-function scan, day-bound check on correlated laterals | — | **PROPOSED (S88 — tier not assigned, operator to rule)** |
| ENH-137 | `sql-reviewer` subagent, SHADOW ONLY per ADR-029 - review generated SQL for the sql_guard classes plus unbounded laterals and position-indexed column refs | — | **PROPOSED (S88 — tier not assigned, operator to rule)** |
| ENH-138 | Move-forensics skill - package the S88 cohort/bucket/as-of/leave-one-out pipeline with both confound exclusions as defaults | — | **PROPOSED (S88 — tier not assigned, operator to rule)** |
| ENH-139 | Optional 3D view read surface - `v_gex_strike_terrain`: settled run per session x strike for the 14 newest sessions, with ENH-123 writer pain, for Marketview `/board/3d` | display | **LIVE 2026-10-09 (S92, ruling S92-J)** - consumer Marketview `/board/3d`, `meridian-connect` `417e966`. 14 sessions per symbol as anon; full pain curve equal to ENH-123 on the same run (NIFTY 54 / SENSEX 85 strikes, 0 mismatches). `sql/2026-10-09_s92_v_gex_strike_terrain.sql`. Not a parity layer. Fixture: max pain 28/28 vs `gex_pin_maxpain_history`, ACL anon=r/merdian_ro=r, 90 ms. Consumer: `docs/lovable_prompts/s92/lovable_prompt_lab3d_optional.md` under `mv_lovable_guard_lab3d.sh`. Closed TD-S92-NEW-2. |
| ENH-140 | P6 DEX standing book - `v_dex_standing_book`: per-strike call/put/net delta exposure of the open interest, in ₹ crore, for the settled run of each leg of the newest session | display | **LIVE 2026-10-10 (S94, rulings S94-G / S94-H / S94-I)** - applied and verified by Section 4 of `sql/2026-10-09_s93_v_dex_standing_book.sql` (4a–4d, 4f–4i PASS; 4e withdrawn); 862 rows, both symbols, both legs; view = independent Python recompute on 862 strikes, max abs diff 3.6e-12 Cr. Not a parity layer; display-only. **No dealer column** (P2 REGIME-DEPENDENT); **no zero-Δ column** (S\* ships as its own view, S94-H); vendor delta (S94-I). **Board read OWED** (Lovable pass, P6 row). **Board read DONE S95** (`meridian-connect` `392256a`, live `858cb46`). |
| ENH-141 | S\* the re-priced zero-Δ level - `v_dex_repriced_zero`: spot at which the front book, re-priced by Black–Scholes at each leg's iv, carries zero net delta (ENH-131 with Φ(d1) and one power of S) | display | **LIVE 2026-10-11 (S95, ruling S94-H)** - pre-registered `7bfafb49` (`90c8c50`), scored APPLY (G1 11 arms; G3/G4/G5 7 of 10; widest G5 0.239 σ₁d on 1-dte SENSEX), `sql/2026-10-11_s95_v_dex_repriced_zero.sql` (`7566e8c`). Board tile + dotted ladder rule, `858cb46`. |
| ENH-142 | Open interest since the pre-open row - `v_oi_since_preopen`: L13 with the anchor moved to the session's pre-open row (the previous-close baseline, PPC-1) | display | **LIVE 2026-10-11 (S95, ruling S95-B)** - `sql/2026-10-11_s95_v_oi_since_preopen.sql` (`21d3142`, 4b `47989ed`); Section 4 PASS, 4d = probe-1 values (NIFTY 472/0/0, SENSEX 390/102/8,420). No consumer yet (P7). |
| ENH-143 | DEX flow since the pre-open beside the book - `v_dex_flow_vs_book`: delta x (OI settled - OI pre-open) x spot / 1e7 at the book's settled run, front leg, per strike and per leg; untraded-leg guard; SAME / OPPOSITE badge | display | **LIVE 2026-10-11/12 (S96, rulings S96-A / C / D / E)** - `sql/2026-10-11_s96_v_dex_flow_vs_book.sql` (P7a `36af1e9` / `fb3efb0` / `eb8f1d6`; guard applied `f044116`; badge applied `9321c57`). Board: bricks `62f5c55`, badge `c81b700`. |
| ENH-144 | Δ-pair flow since the pre-open beside the L7/L8 book - `v_delta_drift_flow_vs_book`: ∂Δ/∂σ and ∂Δ/∂t per contract x ΔOI at the L7/L8 latest ts, front leg; reads `v_gex_greeks_l2_leg` (S96-F) | display | **LIVE 2026-10-12 (S96, rulings S96-F / S96-G)** - `sql/2026-10-12_s96_v_delta_drift_flow_vs_book.sql` (`2fa5bab`, applied `334ba38`); K1–K3 to 1e-12. Board: bricks on the two Δ tiles `804d684`. |
| ENH-145 | P3b per-cycle invariant sidecar - `p3b_invariant_checks` + `p3b_sweep()` under `pg_cron`: P3a's I1–I6 on every γ run, shadow only | integrity | **LIVE 2026-10-12 (applied S97; ruling S96-H)** - `sql/2026-10-12_s96_p3b_invariant_checks.sql` (`324f85c`); Section A exact, Section B exact on T4c's window, sweeps 10-13 → 10-19 0 `SWEEP_ERROR`, 0 check FAIL. Roadmap P3 DONE. |
| ENH-146 | Post-parity Candidate A — the 1-minute re-pricing pass between chain runs (S89 track Q2) | compute | **PROPOSED (minted S103 close, 2026-11-01; owed since the S89 close)** — gate "post-parity", after Q1 has a stamped rule; preconditions: runner selector race, TD-081 freshness gate, TD-080 call spacing, `gex_strike_snapshots` retention; overlap check ENH-51 owed. The S89 detail doc was lost in the S104 PK prune (§D.57.16); block written from the dovetail plan's summary. |
| ENH-147 | Post-parity Candidate B — multi-timeframe leverage context (S89 track Q3) | context | **PROPOSED (minted S103 close, 2026-11-01; owed since the S89 close)** — gate "post-parity"; research only in parallel with Q1, display-only until a holdout passes; ADR-018 scrape governance; H1–H3 pre-registered; overlap check ENH-115 / ENH-116 owed. Same record limit as ENH-146. |
| ENH-148 | Marketview data-path latency — HTTP/2, then the Supabase project in Mumbai (`ap-south-1`) | infrastructure | **PROPOSED (minted S104 close, 2026-11-04);** step 1 (HTTP/2) ready, step 2 (region migration) needs a ruling and a plan |
| ENH-149 | Gross pin — `v_gex_strike_rank_gross` (revision 3) and the Board Pin on it through `v_gex_pin_gross`; the earlier pin shown as "Net peak" | 1 | **LIVE** — view applied 2026-11-23, wrapper applied and Board Pin switched 2026-11-25 (Marketview `d7642c2`); id allocated in intake I-002, body written at the S107 close |
| ENH-150 | Gamma V2 beside V1 (ADR-033) — `merdian_compute/gamma_v2.py`, `gex_strike_v2`, `gex_run_v2`, `p3b2` checker | compute | **LIVE beside V1 from 2026-12-01** (stage two: flag on 1 Dec 06:11 IST; live rows carry `v2-1.2`); backfilled 2026-05-25 → 2026-11-26 (19,224 runs); **gate checks 3 and 4 closed 2026-12-05**; four `data_contracts` rows; 27 Nov and 30 Nov expected missing (TD-S109-NEW-8); `p3b2` job, `v_gex2_*` views and Board tiles NOT APPROVED |
| ENH-151 | Expiry status (hand-off H1-A) — `expiry_contract_stop`, `expiry_run_status`, `expiry_status` on the four pin views, Board hides diagnostic pins | compute + Board | **LIVE 2026-12-04** (Board 2026-12-05, Marketview `206e6e4`); first real expiry day Tue 2026-12-08 (NIFTY) |
| ENH-152 | Expiry-day wall window on the priced move to the stop (hand-off H1-B) — `expiry_window_eval`, `v_expiry_move_to_stop`, `v_gex_strike_walls` / `v_gex_strike_rank` extended, `gex_cycle_history` provenance | compute + Board | **BUILT, LIVE and SWITCHED OFF** (2026-12-05; no `wall.move_to_stop.enabled.*` row exists); replayed on 28 expiry days; two post-replay amendments; SENSEX switch targeted Thu 2026-12-10 on the operator's approval of a final acceptance package |
| ENH-153 | Futures open interest as a third dimension: live one-minute writer `futoi-1m` (`futures_oi_1m`), official end-of-day loader (`futures_oi_eod`), Fyers backfill, Board views `v_futoi_board_minute` / `v_futoi_board_day` (futures lane) | capture + Board | **LIVE** (writer from 2026-11-30; loader from 2026-12-09; code on `main` from PR #120, 2026-12-26); minted at intake I-006 |
| ENH-154 | The `/tape` operator view on Marketview, and the operator-first release rule | Board | **LIVE** for the operator (2026-12-20, `eb18dd7`, bundle `index-D32kmIPM.js`); retail stance unchanged |
| ENH-155 | Capture the index to the 15:30 close and backfill 15:15 to 15:30 | capture | **PROPOSED** (operator, 2026-12-20: "Remember we need to backfill this"); TD-S110-NEW-3 |
| ENH-156 | A standing backfill tool: `backfill_cycle.py` (rebuild a day's cycles with proof against stored rows; point-in-time ticks) | ops | **BUILT and used** (23 Dec rebuild proven 2026-12-26); replace mode not designed (FX-13) |
| ENH-157 | A daily "situation read" writer: the read recorded each morning, results joined later; forward test bed for the Market Situation Engine | research | **PROPOSED** (2026-12-21) |
| ENH-158 | Gamma on MERIDIAN's own forward, with a banded sign (no sign under about 8 % of gross); the Board moved to it | compute + Board | **PROPOSED** (2026-12-27; evidence: data lane G3, N1, N2); the Board step is FX-30 / FX-36 |
| ENH-SDM | Structural Divergence Monitor (ADR-018 D4) | context | **PROPOSED** |

## Part 2 -- Active Work (not yet delivered or under monitoring)

| ID | Title | Status |
|---|---|---|
| ENH-09 | Heston Calibration Layer | **PROPOSED** |
| ENH-10 | Theoretical Option Pricing (Monte Carlo) | **PROPOSED** |
| ENH-11 | Calibrated Strike Selection for Vertical Spreads | **PROPOSED** |
| ENH-12 | Calendar Spreads (Vol Term Structure Expression) | **PROPOSED** |
| ENH-13 | Straddles and Strangles (Pure Vol Direction) | **PROPOSED** |
| ENH-14 | Skew Trades / Risk Reversals | **PROPOSED** |
| ENH-15 | Expected Value Computation for Position Sizing | **PROPOSED** |
| ENH-16 | Greeks-Aware Position Sizing | **PROPOSED** |
| ENH-17 | Vol-Uncertainty Scaling (xi-Based Position Sizing) | **PROPOSED** |
| ENH-18 | Model-State Stops (Exit on Thesis Break, Not Price) | **PROPOSED** |
| ENH-19 | Profit-Taking on Mispricing Convergence | **PROPOSED** |
| ENH-20 | Delta Hedging Cadence (Gamma/Vanna Driven) | **PROPOSED** |
| ENH-21 | Calibration Quality Guard | **PROPOSED** |
| ENH-22 | Calibrated Vol Surface as Standalone Data Product | **PROPOSED** |
| ENH-23 | REST API — Stage 1 (Signal Polling) | **PROPOSED** |
| ENH-24 | REST API — Stage 2 (Real-Time WebSocket + Historical) | **PROPOSED** |
| ENH-25 | Strategy Proposal API — Stage 3 | **PROPOSED** |
| ENH-30 | SMDM Infrastructure (Track 2) | **PARTIAL** |
| ENH-41 | BEAR_OB DTE Gate — Combined Structure | **DOCUMENTED -- code pending execution layer** |
| ENH-50 | Phase 4C — Full Auto | **PROPOSED** |
| ENH-51b |  | **PROPOSED** |
| ENH-51c |  | **PROPOSED** |
| ENH-51d |  | **PROPOSED** |
| ENH-52 | Dhan Expired Options 5-Year Backfill | **PROPOSED** |
| ENH-56 | Premium sweep detector (monitor phase) | **PROPOSED (MONITOR ONLY)** |
| ENH-67 | latest_market_breadth_intraday is a VIEW — dashboard shows stale counter | **PROPOSED** |
| ENH-69 | Supervisor staleness threshold — false restart loop | **PROPOSED** |
| ENH-70 | Preflight rewrite — dry-run contract enforcement | **PROPOSED** |
| ENH-72 | Propagate ExecutionLog to 9 critical scripts | **CLOSED 2026-04-21** |
| ENH-73 | Dashboard truth + alert daemon | **PROPOSED** |
| ENH-74 | Live config layer (core/live_config.py) | **PROPOSED** |
| ENH-73a | Tradable signal alerts (extends ENH-73) | **SHIPPED 2026-04-26** |
| ENH-73b | Dashboard latched-signal panel | **PROPOSED-DEFERRED** |


---

## Part 3 -- Rejected & Redefined

Per Documentation Protocol v2 Rule 5: rejected IDs keep their slot as rejection records and are never reused.

### ENH-05 -- SUPERSEDED by ENH-35

- Original proposal (v1-v3): standalone CONFLICT resolution logic in signal engine.
- v4 (2026-04-11): ENH-35 empirically confirmed CONFLICT is asymmetric. CONFLICT BUY_CE now trades (58.7%/55.4% WR). ENH-05's logic was subsumed into ENH-35's Six Signal Engine Changes.
- No separate ENH-05 implementation needed.

### ENH-42 -- REDEFINED (v4 -> v5)

- **Original ENH-42 (v4, 2026-04-11):** WebSocket ATM Option Feed. Proposed as replacement for failed `MERDIAN_Market_Tape_1M`.
- **Redefined ENH-42 (v5, 2026-04-12):** Session Pyramid. Deferred based on Experiments 14/14b.
- **Original WebSocket concept re-filed as ENH-51** (2026-04-13), now split into sub-items ENH-51a through ENH-51f.
- The ENH-42 ID was reused because the WebSocket concept migrated to a larger scope (ENH-51). No data loss; traceable through this note.

### ENH-54 -- REJECTED (2026-04-19)

- Proposed: HTF Sweep Reversal Trade Mode (Experiment series 17).
- Evidence: Experiment 23/23b/23c showed 17-19% WR on sweep reversals. Edge requires discretionary judgment on wick quality and zone mitigation -- cannot mechanise.
- Rejection rationale: pursuing this signal class as an automated MERIDIAN mode creates systematic capital loss.

### ENH-63 -- REJECTED (2026-04-19)

- Proposed: IV-scaled lot sizing multiplier helper in merdian_utils.py.
- Rejection rationale: `compute_kelly_lots()` in merdian_utils.py (ENH-38v2, commit c78b6ea 2026-04-13) already applies IV scaling via `estimate_lot_cost(spot, atm_iv_pct, dte_days)`. Higher IV -> higher per-lot premium estimate -> fewer lots. ENH-63's proposed layered multiplier would double-count IV.
- Today's commit b2e8078 was a silent-bug repair (duplicate V1 Kelly block clobbering V2 output for 6 days) -- filed as ENH-65. Not ENH-63.


---

## Part 4 -- Individual Entry Blocks

Chronological by ID. Each entry shows current status, evidence, and history.

### ENH-96 — Dashboard "Gap (vs prev close)" card showing prelim and final morning gap (SHIPPED 2026-05-10)

| Field | Detail |
|---|---|
| Status | **SHIPPED** (filed and delivered same-session) |
| Filed | 2026-05-10 (Session 25) |
| Priority | MEDIUM — operator-facing visibility for pattern context per Phase α Q3 framing |
| Area | OPERATIONS — operator dashboard (`merdian_live_dashboard.py`) |
| Session | 25 (filed and shipped) |

**Context.** Operator's pattern-context discipline requires knowing the gap-vs-prev-close at session start to interpret subsequent ICT pattern formations correctly (gap-and-go vs gap-and-fill have very different OB/FVG behavior). Pre-S25 dashboard had no gap surface — operator had to manually query `market_spot_snapshots` for prev close + 09:08 prelim + 09:15 final or eyeball it from TradingView. Discovered as side-effect of TD-097 investigation: the data was already captured (PreOpen 09:08 row exists in `market_spot_snapshots`), just not surfaced.

**Proposal.** Add a "Gap (vs prev close)" card to the live dashboard between the Token card and the Pre-open card. The card shows three values per index (NIFTY, SENSEX): `prev close → prelim gap (16:00 vs 09:08) → final gap (16:00 vs 09:15)`. Color-code based on absolute gap magnitude (small / medium / large) per operator-defined thresholds.

**Pre-requisites.**
- TD-097 fix shipped (URL-encoding bug fixed first, otherwise the same broken-fetch pattern would have prevented gap card data fetch from working). Both TD-097 fix and ENH-96 wiring went into the same `patch_s25_dashboard_preopen_gap.py` patch script.
- `market_spot_snapshots` schema has 16:00 IST and 09:08 IST and 09:15 IST anchors reliably populated. Confirmed live for 5 trading days 2026-05-04 → 2026-05-08 during S25 §9 Q1 audit.

**Implementation (shipped S25):**
1. **`get_gap_status()` function** added to `merdian_live_dashboard.py`. Reads three timestamps per symbol: prev session close (16:00 IST of last trading day), prelim gap row (09:08 IST today), final gap row (09:15 IST today). Returns dict with raw values and computed deltas + percent gaps.
2. **`collect_data()` wired** to invoke `get_gap_status()` alongside existing status getters; results pass into the HTML render path.
3. **`gap_html` builder** added — produces the per-symbol gap card markup.
4. **Card placement** — inserted between Token card (existing) and Pre-open card (existing) in dashboard layout. Two cosmetic post-patch repositions converged on operator-preferred location.

**Validation (S25):** Dashboard rendered correctly post-patch on 2026-05-10 evening. Gap card displays three reading triplet per index. Diagnostic scripts retained: `diag_preopen_render.py`, `diag_preopen_render_v2.py`, `diag_preopen_render_v3.py`. Pre-S25 backup `merdian_live_dashboard_PRE_S25.py` (before patch) and `merdian_live_dashboard_PRE_S25b.py` (post FIX1, before cosmetic reposition) preserved.

**Use cases.**
- Operator pattern-context discipline at session start (gap-and-go vs gap-and-fill).
- Quick visual check that AWS 09:08 capture worked for the morning.
- Aligns with Phase α Q3 emphasis on operator-facing tooling staying Local and surfacing capture-stage results clearly.

**Cost shipped.** ~1 session for combined TD-097 fix + ENH-96 wiring (single patch script, single set of validations).

**Blocked by.** Nothing — shipped same-session.

**Related.** TD-097 (URL-encoding bug; fixed in same patch), TD-099 (5 other scripts with same URL-encoding pattern; filed separately), Phase α Q3 (operator-facing tooling stays Local; gap card is operator-facing).

**History:**
- 2026-05-10 (S25): Filed during TD-097 investigation when operator noted dashboard gap-data absence; SHIPPED same-session via `patch_s25_dashboard_preopen_gap.py` (5 substitutions applied to `merdian_live_dashboard.py`); validated end-of-S25.

---

### ENH-95 — Replay orchestrator in-process invocation (CANDIDATE 2026-05-09)

| Field | Detail |
|---|---|
| Status | **CANDIDATE** |
| Filed | 2026-05-09 (Session 24) |
| Priority | LOW — optimization only; current replay runtime usable but slow |
| Area | INFRASTRUCTURE — testing/simulation layer (replay) |
| Session | 24 (filed) |

**Context.** ENH-93 replay orchestrator (`replay/replay_runner_for_date.py`) currently invokes each of 7 replay scripts via `subprocess.run` per boundary per symbol. Phase 4b 2026-05-07 full-day run took 5008.7s (~83 min) for 76 boundaries × 2 symbols × 7 scripts = 1064 invocations. Per-invocation overhead ~4.7s, dominated by Python startup + `dotenv` load + `supabase.create_client` init + module imports. Pure compute work per invocation is sub-second. The ratio is poor: ~95% of wall time is process startup overhead, ~5% is actual replay logic.

**Proposal.** Refactor orchestrator to import each replay script's `main()` directly and call it in-process. Share a single supabase client across all calls in the run. Estimated runtime reduction: 65min → 10-15min for full-day replay (assuming compute is currently <1s per call and overhead drops to single-init-per-run).

**Pre-requisites.**
- Each replay script must expose `main(args)` (or equivalent) callable that takes parsed argparse namespace and returns exit code, separately from the `if __name__ == "__main__": sys.exit(main())` entry. Most replay scripts already structure this way; minor refactors needed for any that don't.
- Single shared `supabase.Client` instance threaded through; replay scripts currently each call `_load_env() / create_client(...)` independently.
- ExecutionLog isolation — each script's invocation needs its own ExecutionLog row in `script_execution_log_replay`. The current pattern (each script creates `ExecutionLog(...)` at main() entry) works in-process unchanged.

**Trade-offs.**
- **Tighter coupling** between orchestrator and script internals. Currently orchestrator only knows the CLI surface (`--replay-ts`, `--run-id`, `--symbol`); after refactor it knows the import surface. Refactoring any replay script requires checking the orchestrator.
- **Diagnostic blast radius increases.** A crash in one script now lives in the same Python process as the orchestrator. Currently subprocess crashes are isolated and logged independently.
- **Per-invocation contract logging may need adjustment.** Currently each subprocess gets a clean process state for ExecutionLog atexit hook; in-process invocation shares the parent atexit which may conflict.

**Use cases.**
- Faster what-if experiment cycles. Operator iterating on signal-logic changes can run baseline + modified replay in ~30 min instead of ~2.5 hours.
- More replays per session. Multi-day what-if campaigns (e.g., test a gate change against 10 days) become tractable in a single session instead of overnight.

**Cost.** ~1-2 sessions: (1) audit each replay script's `main()` surface; (2) refactor orchestrator to in-process invocation pattern with shared supabase client; (3) verify ExecutionLog atexit + per-invocation contract still works correctly; (4) measure runtime improvement; (5) document in ADR-008 § Open follow-ups.

**Blocked by.** Operator decision — not pursued unless first what-if experiment campaign demonstrates a need for faster cycle time. Current 85-min full-day replay is operationally fine for occasional use.

**Open questions.**
- Does `subprocess.run` isolation buy us anything besides clean process state? (E.g., one script's import-time error doesn't kill the orchestrator. In-process refactor needs equivalent error handling.)
- Should the in-process orchestrator be a separate file (`replay_runner_for_date_inproc.py`) preserving the subprocess version, or replace it? Likely replace — maintaining two orchestrator modes is documentation debt.
- Does shared supabase client introduce any state leakage between invocations? (Likely no, but needs verification — the supabase Python client is documented thread-safe but in-process serial use is the question.)

**Related.** ENH-93 (this is a follow-up optimization). ADR-008 § Open follow-ups (canonical home for the deferral decision).

**History:** 2026-05-09 = CANDIDATE (filed during S24 ENH-93 closeout; deferred until first what-if experiment campaign demonstrates need).

---

### ENH-93 — Replay/simulation harness: exact mimic of live runner cycle for outside-market-hours testing (CLOSED 2026-05-09 via ADR-008)

| Field | Detail |
|---|---|
| Status | **CLOSED** (Session 24, 2026-05-09 — superseded by ADR-008 which governs replay architecture going forward) |
| Filed | 2026-05-07 (Session 22) |
| Closed | 2026-05-09 (Session 24) — built end-to-end across 5 phases in single session; ADR-008 Accepted |
| Priority | MEDIUM (at filing) — operator-facing testing tool; promoted from S22 architecture conversation |
| Area | INFRASTRUCTURE — testing/simulation layer |
| Session | 22 (filed) → 24 (closed) |

> **NOTE.** Original CANDIDATE content from S22 filing is preserved verbatim below as historical record. Closure section follows at end of block ("Closure (2026-05-09, Session 24)" — that section is the authoritative summary of what was built and how it differs from the S22 proposal).

**Context.** Per V18G § 7.2, the live AWS shadow runner cycle is 6 ordered scripts: `compute_gamma_metrics_local.py` → `compute_volatility_metrics_local.py` → `build_momentum_features_local.py` → `build_market_state_snapshot_local.py` → `build_trade_signal_local.py` → `compute_options_flow_local.py`. There is no equivalent replay path that exercises this exact cycle outside market hours against historical data into the live tables (or shadow-namespaced equivalents). Existing reconstruction tooling — `replay_shadow_for_date_local.py`, `reconstruct_shadow_for_date_local_v3.py`, `backfill_gamma_metrics.py`, `backfill_volatility_metrics.py`, `backfill_market_state.py` — all write to `hist_*` tables, not the live `gamma_metrics` / `volatility_snapshots` / `market_state_snapshots` / `signal_snapshots` chain that today's signal builder reads. This means: (a) replay can produce historical analysis but not live-table verification; (b) Session 22's outage gap (64 missing 5-min option_chain_snapshots windows) cannot be closed in the live derived layer using existing tooling; (c) any new derived-layer feature must be tested in production market hours, increasing risk.

**Proposal.** Build `replay_runner_for_date_local.py` orchestrator:
1. Takes `--date 2026-05-07` (or arbitrary historical date) as input.
2. **Reconstructs missing `option_chain_snapshots` rows** from backfilled `hist_option_bars_1m` (per-strike OHLC × ATM±5 × 5-min snapshots × 2 expiries × 2 symbols). Greeks computed via Black-Scholes from spot, strike, expiry, OHLC.
3. For each 5-min boundary from 09:15 → 15:30 IST on the target date:
   - Set `MERDIAN_REPLAY_TS` env var to that timestamp (or pass via CLI to each subprocess).
   - Run scripts 1-6 in order via `subprocess.run` (exact mimic of `run_merdian_shadow_runner.py` cycle structure).
   - Each script reads the reconstructed `option_chain_snapshots` rows.
   - Each script writes derived rows with proper `created_at = MERDIAN_REPLAY_TS`.
4. Writes go to live tables OR a `_replay` namespaced shadow table (config flag).
5. Each cycle writes `script_execution_log` rows with `host='replay'` for audit.

**Pre-requisites.**
- Each of the 6 live scripts must accept (or be modified to accept) a replay timestamp injection — either env var `MERDIAN_REPLAY_TS` overriding `now_ist()`, or `--ts <iso>` CLI arg. Most likely needs minor patches to each script to read from env-var with fallback to `datetime.now()`.
- Black-Scholes greeks reconstruction logic — backfill_gamma_metrics.py already does this for `hist_gamma_metrics`; reuse the IV/greeks per-strike compute path.
- Consider whether to write to live or shadow namespace — operator call.

**Use cases.**
- Close Session 22's gap: replay 2026-05-07 09:30-13:30 IST and 14:45-15:25 IST outage windows to populate missing derived rows.
- Pre-deploy testing: any change to signal builder, gamma compute, etc. can be replayed against last 30 days to compare new vs old output before promoting.
- Backfill new derived columns: when adding a new column to signal_snapshots or market_state_snapshots, replay-populates historical rows.
- Outside-market-hours operator validation: run replay during weekends to verify pipeline behavior on selected days.

**Cost.** ~3-5 sessions: (1) reconstructor for option_chain_snapshots from hist_option_bars_1m + Black-Scholes; (2) env-var injection patches across 6 scripts; (3) orchestrator build; (4) validation against a clean day where live + replay should match exactly; (5) wire shadow namespace if chosen.

**Blocked by.** Operator decision in S23 architecture conversation Phase α — the replay harness is one of three priorities (Token reliability TD-080, AWS migration scope, replay harness) and ordering matters.

**Open questions.**
- Live tables vs shadow namespace? (Live = simpler but pollutes prod; shadow = cleaner but requires schema mirror.)
- Black-Scholes assumptions: which IV reconstruction (newton-raphson on per-strike OHLC midpoint vs ATM-anchored smile)?
- Time injection mechanism: env-var (simplest, fewest patches) vs CLI arg (cleaner contract, more script surface).
- How to handle ws_feed_zerodha-derived breadth and market_ticks during replay — those are real-time only; either skip those reads in replay or use a static snapshot.

**Related.** TD-080 (Dhan outage — replay would close today's option_chain_snapshots gap). TD-079 (zone validity rewrite — replay can validate new zone-expiry logic against historical data).

---

**Closure (2026-05-09, Session 24).** Built end-to-end in one session, much faster than the 3-5 sessions originally estimated. All 5 phases complete:

- **Phase 1 — Tables + clock.** 10 `*_replay` Supabase tables created via SQL migration `replay/migrations/001_create_replay_tables.sql` using `CREATE TABLE LIKE INCLUDING ALL` for schema parity with live (option_chain_snapshots_replay, market_spot_snapshots_replay, gamma_metrics_replay, volatility_snapshots_replay, momentum_snapshots_replay, market_state_snapshots_replay, ict_zones_replay, signal_snapshots_replay, options_flow_snapshots_replay, script_execution_log_replay). `replay/replay_clock.py` built (~6KB, 12/12 self-tests) with `parse_replay_ts()`, `replay_today_ist()`, `to_iso_utc()`, `assert_outside_market_hours()` — out-of-hours hard guard blocks 08:00-16:30 IST weekdays. Weekends + Indian-market holidays open.

- **Phase 2 — Chain reconstructor.** `replay/replay_chain_reconstructor.py` (~600 lines) reconstructs `option_chain_snapshots_replay` + `market_spot_snapshots_replay` from `hist_spot_bars_1m` + `hist_option_bars_1m`. Two data-layer defects discovered + permanent compensations: **TD-087** (`hist_option_bars_1m.bar_ts` IST-as-UTC defect, 5h30m phantom offset; reconstructor subtracts 5h30m on read for option bars only — `hist_spot_bars_1m` stores correct UTC); **TD-094** (`hist_option_bars_1m.oi=0` from S22 Kite backfill because Kite `historical_data` API does not return OI for index option minute bars; reconstructor lifts OI from live `option_chain_snapshots` per (boundary, strike, option_type) within ±150s tolerance window). Two additional bugs fixed during build: ISODOW vs Python weekday convention (NIFTY=2 Tuesday, SENSEX=4 Thursday weekly_expiry_dow); PostgREST timestamp space-separator + `+00` short-offset normalization (`_parse_pg_timestamp`). Validated on 2026-05-07: 75/76 boundaries reconstructed, 150 spot rows + 3,300 chain rows. One boundary skipped: 15:30 because last hist bar is at 15:29 (filed as TD-096 cosmetic).

- **Phase 3 — Seven replay scripts.** 7 scripts at `C:\GammaEnginePython\replay\` mirror live counterparts with mechanical changes (argparse named args, `_replay` table reads/writes, `replay_clock` for time, `replay_execution_log` for audit). Live scripts physically untouched per ADR-008 zero-touch constraint. ALL gates preserved exactly: ENH-53 (breadth), ENH-55 (momentum opposition), ENH-76 (BEAR_OB MIDDAY PO3 gate), ENH-77 (BULL_OB AFTERNOON SENSEX PO3), ENH-78 (DTE PDH sweep), DTE gate, VIX-elevated gate, power-hour gate (uses `replay_ts.astimezone(IST).hour` not wall-clock), LONG_GAMMA gate, NO_FLIP gate, signal_v4 logic. Specific design decisions per script:
  - `replay_compute_volatility_metrics.py`: replaces live `fetch_india_vix()` network call with `india_vix_daily` historical close lookup (`fetch_replay_date_vix()`).
  - `replay_build_momentum_features.py`: cycle_ts derived from `--replay-ts` not "latest gamma_metrics"; reads `market_breadth_intraday` LIVE filtered by replay_date (immutable past — permitted live read per ADR-008).
  - `replay_build_market_state_snapshot.py`: consolidator; upstream reads use `ts <= replay_ts ORDER BY ts DESC LIMIT 1` mirroring live "latest" semantics; reads `market_breadth_intraday` and `weighted_constituent_breadth_snapshots` LIVE.
  - `replay_detect_ict_patterns_runner.py`: most complex; reads `hist_spot_bars_1m` LIVE filtered by `bar_ts < replay_ts` (strict less-than excludes in-progress boundary bar); `should_rebuild_1h_zones` returns False always (skip hourly rebuild for replay; HTF zones already in live `ict_htf_zones` for replay_date); capital from live `capital_tracker` (current state, accepted per ADR-008 — replay tests pattern logic, not historical capital state).
  - `replay_compute_options_flow.py`: CLI changed to `--replay-ts --symbol --run-id` per orchestrator pattern.
  - `replay_build_trade_signal.py`: ICT enrichment reads `ict_zones_replay`; PO3 from live `po3_session_state` (immutable past); `enrich_signal_with_ict` from `detect_ict_patterns` reused as-is (pure function).

- **Phase 4 — Orchestrator.** `replay/replay_runner_for_date.py` — file lock at `replay/runtime/replay.lock` (refuses to run if held); out-of-hours guard at entry; TRUNCATE 9 `_replay` tables (preserves `script_execution_log_replay` audit); reconstruct chain + spot via `replay_chain_reconstructor.reconstruct()`; **for each of 76 boundaries iterate `gamma → volatility → momentum → market_state → ICT → options_flow → signal` PER BOUNDARY (critical contract — not script-by-script across boundaries; confirmed by S24 momentum-at-03:50 finding stale gamma at 03:45 when sequence wrong)**. subprocess.run per script; per-script success counters; final per-script success-rate matrix. Validated 4a smoke on 3 boundaries (42/42 succeeded in 156.8s); validated 4b full-day on 2026-05-07: **1056/1064 invocations succeeded (99.2%) in 5009s (~83 min)**. Per-script: gamma 144/152 (95%), volatility 147/152 (97%), momentum 152/152, market_state 152/152, ICT 152/152, options_flow 150/152 (99%), signal 152/152. 8 failures all explainable: boundary 15:30 reconstruction-skipped (TD-096), 6 SENSEX boundaries during 2026-05-07 OI-gap windows where live `option_chain_snapshots` had no data to lift (cascading TD-094 limitation), 1 collateral cascade. No logic bug.

- **Phase 5 — Validation.** Replay-vs-live for NIFTY at 03:45 boundary: action=BUY_PE matches, trade_allowed=False matches, direction_bias=BEARISH matches, gamma_regime=LONG_GAMMA matches, entry_quality=D matches, confidence_score 46 vs 40 (+6 diff traces to vix_regime HIGH_IV vs NORMAL_IV penalty). Direction-of-edge match perfect on first sample. Full-day: NIFTY 76 paired signals — **100% gamma_regime match, 68% direction_bias / action match** (32% divergence traces to documented 5-min-vs-1-min spot-granularity property), avg_conf_diff=4.7. SENSEX 76 signals — 91% action match (mostly DO_NOTHING-on-DO_NOTHING tautology) but 28% gamma_regime match (structural narrow-strike-base divergence: 11 strikes × 100-pt SENSEX step covers ±500pts, frequently fails to bracket flip level that live's full chain ~482 strikes does bracket). Both `trade_allowed=true` count: 0 — 2026-05-07 was a LONG_GAMMA / NO_FLIP day across the session per ENH-35 gating, so executable signals could not be cross-validated against live on this date.

**Decision crystallized in ADR-008.** Replay's actual value is **replay-vs-replay comparison with one variable changed**, NOT replay-vs-live. Live cannot be re-run with modified code; replay can. Three architectural divergences from live are documented properties not bugs: (1) **strike-base** — replay 11 strikes vs live ~482; (2) **spot granularity** — 5-min boundary vs 1-min ticks; (3) **VIX source** — `india_vix_daily` historical close vs intraday tick. ADR-008 contains canonical "What 'what-if experiment' means" methodology section (5-step mechanic: baseline replay → snapshot → modify one signal-logic file → re-run → SQL diff; what you learn = sensitivity, direction, spatial clustering; what replay does NOT validate = production logic correctness via replay-vs-live, live's quantitative metrics, executed trades; discipline = always baseline first, single-variable changes only, replicate across multiple days).

**Use-case revisions vs original ENH-93 proposal (S22 filing).**
- (a) Close Session 22's outage gap — **NOT pursued.** The gap is now visible and intentionally documented as a replay-vs-live divergence source, not patched in live tables.
- (b) Pre-deploy testing of signal logic changes — **VALIDATED, ready for first what-if experiment.**
- (c) Outside-market-hours operator validation — **VALIDATED via Phase 4b on 2026-05-07.**
- (d) Backfill new derived columns — **out of scope** for ENH-93 closure; if needed in future, the replay infrastructure provides the substrate.

**Open questions resolved.**
- "Live tables vs shadow namespace?" — `_replay` shadow tables (10 of them via CREATE TABLE LIKE INCLUDING ALL).
- "Black-Scholes IV reconstruction?" — Newton-Raphson per-strike on close, fallback to historical IV from `india_vix_daily` for VIX context.
- "Time injection mechanism?" — argparse `--replay-ts` named arg (no env-var override, no monkey-patch). Failed parse produces non-zero exit; ambiguity is impossible.
- "ws_feed_zerodha-derived breadth?" — read live `market_breadth_intraday` for replay_date (immutable past, permitted READ per ADR-008).

**Net deliverables.** 11 new files in `C:\GammaEnginePython\replay\` (`__init__.py`, `replay_clock.py`, `replay_chain_reconstructor.py`, `replay_execution_log.py`, `replay_compute_gamma_metrics.py`, `replay_compute_volatility_metrics.py`, `replay_build_momentum_features.py`, `replay_build_market_state_snapshot.py`, `replay_detect_ict_patterns_runner.py`, `replay_compute_options_flow.py`, `replay_build_trade_signal.py`, `replay_runner_for_date.py`) + 1 SQL migration (10 mirror tables) + ADR-008 (~250 lines) + 4 TDs filed (TD-087, TD-094, TD-095, TD-096) + ENH-95 candidate filed (in-process orchestrator optimization). Net new code ~3,500 lines. Net new schema 10 tables. **Zero live-table writes; zero live-script edits.** Live scripts physically untouched per ADR-008 zero-touch constraint.

**Follow-ups (not blocking ENH-93 closure).**
- ENH-95 in-process orchestrator (CANDIDATE; deferred until first what-if experiment campaign demands faster cycle time).
- Patchy-day stress test (deferred; run replay on a known-bad-data day to confirm failure modes stay bounded).
- First real what-if experiment (pending operator selection of production-candidate signal-logic change).
- AWS replay capability (deferred; Local-only by design per ADR-008).
- Granularity widening (defer-class; if quantitative replay-vs-live fidelity ever required, two paths: re-backfill `hist_option_bars_1m` at full-chain width, OR widen reconstructor to lift chain rows from live `option_chain_snapshots` not just OI).
- TD-087 backfill correction (UPDATE hist_option_bars_1m to subtract 5h30m once verified all rows uniformly affected).
- TD-094 OI backfill via Zerodha `quote()` snapshot capture (separate per-strike script).
- TD-095 atm_iv_avg unit canonicalization audit.

**History:**
- 2026-05-07 = CANDIDATE (filed during S22 architecture conversation; awaiting operator priority assignment).
- 2026-05-09 = CLOSED (Session 24, ADR-008 Accepted; built end-to-end in single session across 5 phases; replay infrastructure idles awaiting operator selection of first what-if experiment).

### ENH-92 — Pine generator: intraday `ict_zones` rendered as M5 timeframe alongside HTF zones (SHIPPED 2026-05-03)

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Completed | 2026-05-03 (Session 17) |
| Commit | `pending` (Session 17 batch) |
| Priority | MEDIUM — operator-facing visibility for live-detected intraday OB/FVG zones |
| Area | RESEARCH/Pine — visualization layer |
| Session | 17 |

**Context.** Post-TD-060 fix, the live patched detector populates `ict_zones` with all four pattern types (BULL_OB, BEAR_OB, BULL_FVG, BEAR_FVG) during market hours. The Pine overlay generated by `generate_pine_overlay.py` only read `ict_htf_zones` (W/D structural levels), so the operator's TradingView chart could not see intraday detector signals from this morning's session — only HTF context.

**Fix.** `generate_pine_overlay.py` modified to fetch from `ict_zones` for the most recent trading day with ACTIVE rows, shape them to match `render_symbol_block` expectations (`timeframe='M5'`), and merge into the per-symbol zone list. Cap of 20 intraday zones per symbol (`INTRADAY_CAP_PER_SYMBOL = 20`) to stay safely under Pine v6's 250 box/line/label limit when combined with ~24 HTF zones per symbol. M5 intraday zones get `tier=1` always (close to spot by definition since formed during today's session). Reuses existing color families (bull_ob/bear_ob/bull_fvg/bear_fvg) — no new Pine color vars needed. Reuses `show_h` toggle (was placeholder for hourly which doesn't exist) — toggle text updated to "Show Intraday zones".

**Validation.** Sunday 2026-05-03 generation: NIFTY 20 HTF + 2 intraday = 22 zones; SENSEX 24 HTF + 4 intraday = 28 zones. Total 55 zones rendered (Pine output: `merdian_ict_htf_zones.pine`). Pasted into TradingView, confirmed working with show_h toggle controllable. Note: Sunday's intraday zones came from Apr-30 last trading session (Friday May-1 = Labour Day holiday, May-2 Sat, May-3 Sun = zero trading days elapsed); not stale per breach-recheck logic.

**Future iteration.** Once ENH-88 deploys (post-Mon live data), intraday zones will include OB types alongside FVG, providing high-conviction (BULL_OB 84% / BEAR_OB 92% WR) live signals visible on the chart. Mon ~10:30 IST: re-run `generate_pine_overlay.py` to refresh with morning's intraday OB/FVG zones formed during the session.

---

### ENH-91 — Pine generator: WR labels embedded in zone labels per pattern_type from Exp 15 cohort (SHIPPED 2026-05-03)

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Completed | 2026-05-03 (Session 17) |
| Commit | `pending` (Session 17 batch) |
| Priority | MEDIUM — operator-facing decision support for manual trade selection |
| Area | RESEARCH/Pine — visualization layer |
| Session | 17 |

**Context.** Pre-Session-17, Pine zone labels showed only timeframe + pattern + date (e.g. `"W BEAR_OB jul-14"`). Operator had no at-a-glance way to distinguish high-conviction zones (BEAR_OB 92% WR, BULL_OB 84% WR) from coin-flip zones (BULL_FVG 50%, BEAR_FVG 46%). All zones rendered with same visual weight, leading to potential over-trading of low-edge BULL_FVG zones.

**Fix.** `generate_pine_overlay.py` modified to embed Wilson 95% CI point estimates from Exp 15 cohort (analyze_exp15_trades.py Section 9, full year cohort post-TD-058 fix) directly in the rendered Pine label. New `WR_BY_PATTERN` dict and `label_with_wr()` helper added at module scope. Each PROPER pattern label gains a `(WR XX%)` suffix; PDH/PDL labels unchanged (Exp 15 cohort doesn't isolate PDH/PDL signals).

```python
WR_BY_PATTERN = {
    "BULL_OB":  84,   # 83.7% [71.0, 91.5], N=49
    "BEAR_OB":  92,   # 92.0% [75.0, 97.8], N=25
    "BULL_FVG": 50,   # 50.3% [42.5, 58.1], N=155 — coin flip
    "BEAR_FVG": 46,   # 45.7% [37.6, 54.0], N=138 — coin flip
}
```

**Validation.** Sunday 2026-05-03 Pine output: zone labels render as `"W BEAR_OB jul-14 (WR 92%)"`, `"W BEAR_FVG mar-09 (WR 46%)"`, etc. Operator confirmed visual distinction now clear during chart prep for Mon open. High-conviction BEAR_OB stack at NIFTY 24,401-25,020 (WR 92%) flagged as primary short zone if NIFTY rallies into it.

**Update cadence.** WR values are HARDCODED — do not auto-update. Refresh requires editing the `WR_BY_PATTERN` dict. Recommended: refresh after each major Exp 15 dump regeneration (typically when significant detector changes ship). Next planned refresh: post-ENH-88 deploy + 1 month of live data.

**Future iteration.** Section 10 per-cell WR values (e.g. `BEAR_OB|LOW`: 100% N=17; `BULL_OB|MEDIUM`: 81.8% N=11) could be embedded conditionally per zone's MTF context tag. Deferred — current global per-pattern WR is sufficient signal for v1.

---

### ENH-90 — BEAR_FVG anti-cluster gate: skip BEAR_FVG signals when recent BEAR_OB present (CANDIDATE — needs N expansion before shipping)

| Field | Detail |
|---|---|
| Status | **CANDIDATE** |
| Filed | 2026-05-03 (Session 17) |
| Priority | LOW (deferred for N expansion) |
| Area | Signal engine — direction-asymmetric clustering filter |
| Session | 17 |

**Context.** Session 16 Section 18 of `analyze_exp15_trades.py` found that BULL_FVG signals clustered with a recent BULL_OB (within 90-min lookback) showed +12.8pp WR lift over standalone BULL_FVG (57.8% N=64 vs 45.1% N=91). Filed as ENH-88 (BULL_FVG production routing requires recent BULL_OB context). Session 17 ran the parallel analysis on BEAR_FVG cohort — opposite direction, expecting symmetric +12pp lift.

**Finding.** Direction-OPPOSITE result. BEAR_FVG with recent BEAR_OB at 90-min lookback: 31.8% WR (N=22) vs standalone 48.3% (N=116) = -16.5pp **anti-edge**. Cluster effect reverses sign for BEAR-side. The 90-min BULL window helps BULL_FVG; it hurts BEAR_FVG.

**Hypothesis (preliminary, not validated).** ICT framework predicts directional clustering should be symmetric — institutional accumulation/distribution leaves the same footprint regardless of direction. Asymmetric finding suggests either: (a) measurement artifact from Exp 15's option-side outcome metric (BEAR option premium captures different dynamics than BULL option premium for similarly-clustered patterns); (b) regime overlap with TD-056 bull-skew (during DOWN regimes when BEAR signals concentrate, BEAR_OB → BEAR_FVG cascade often coincides with terminal capitulation rather than continuation); (c) genuine market structural asymmetry in current cohort that may not generalize.

**Proposed gate.** `signal_snapshots` writer in `build_trade_signal_local.py` skips BEAR_FVG signals when a BEAR_OB has fired within the last 90 minutes for the same symbol. Mirror of ENH-88 logic but with BLOCK rather than ALLOW semantics.

**Why deferred.** N=22 in the cluster bucket is too small for confident production deployment. Wilson CI on 31.8% with N=22 is wide [16.4, 52.8] — the 50% mid-line is within the CI envelope, so the effect could disappear with more data. Need either: (a) extended Exp 15 cohort with more BEAR_FVG cluster instances (likely requires another year of data), (b) ADR-style controlled experiment that synthesizes BEAR_FVG cluster cells from intraday data over multiple cohorts.

**Carry-forward.** Re-evaluate after ENH-88 lives in production for 1 month — actual BULL_FVG cluster outcomes will recalibrate confidence in the asymmetry; if BULL cluster fails to deliver predicted +12.8pp lift live, ENH-90's anti-edge finding gains evidence weight.

---

### ENH-01: ret_session — Session Return to Momentum Engine

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |

**Fix:** `build_momentum_features_local.py` session open threshold changed from 03:45 UTC (09:15 IST) to 03:35 UTC (09:05 IST). `MERDIAN_PreOpen` task captures spot at 09:05 IST — this row is now accepted as the session open price. `ret_session` will be non-null from tomorrow's first cycle. Feeds into `momentum_regime` with 2.5× weight.


**History:** v1=IN PROGRESS — compute_momentum_features_v2_local.py built. Shadow Step 5a. Wiring to runner pending. | v2=IN PROGRESS — compute_momentum_features_v2_local.py built. Shadow Step 5a. Wiring pending. | v3=IN PROGRESS — compute_momentum_features_v2_local.py built. Shadow Step 5a. Wiring pending. | v5=IN PROGRESS | v6=IN PROGRESS | v7=COMPLETE

---

### ENH-02: Put/Call Ratio (PCR) Signal

| Field | Detail |
|---|---|
| Source | MERIDIAN Enhancement Plan Phase 2 |
| Status | IN PROGRESS — `compute_options_flow_local.py` built (Shadow Step 3a) but never wired to the runner, and `options_flow_snapshots` is one of the signal subsystems **orphaned by the S49 Local-disable** (ADR-018). "Wiring pending" now means re-home to AWS. **S57 scope add:** ΔPCR (5/15-min rate-of-change) + strike-specific PCR (ATM±3). |
| Dependency | None |
| Priority Tier | 1 |
| Commercial Relevance | Internal — improves signal quality |

**What it does:** Computes Put/Call OI ratio from the full option chain snapshot. PCR > 1.5 combined with SHORT gamma = high-conviction bearish structural condition.

**S57 refinement (context-not-gate per S37):** the absolute PCR is lagging and noisy intraday; add (a) **ΔPCR** — the rate of change of PCR over 5- and 15-min windows from `option_chain_snapshots` (sharply rising ΔPCR in a sideways tape = aggressive real-time put-writing, an early bullish-build read), and (b) **strike-specific PCR at ATM±3** to strip dead OTM noise and isolate the battleground. Surfaced as operator context scalars, NOT routing gates. Falsification: does ΔPCR lead breakouts beyond what per-strike GEX already shows? If not, redundant — drop.


**History:** v1=IN PROGRESS — compute_options_flow_local.py built. Shadow Step 3a. Wiring to runner pending. | v2=IN PROGRESS — compute_options_flow_local.py built. Shadow Step 3a. Wiring pending. | v3=IN PROGRESS — compute_options_flow_local.py built. Shadow Step 3a. Wiring pending. | v5=IN PROGRESS | v6=IN PROGRESS | v7=COMPLETE | v8=IN PROGRESS (S57 — v7=COMPLETE was a stale bulk-flip; writer is built-but-orphaned, not live; corrected. +ΔPCR/strike-PCR refinement scope added)

---

### ENH-03: Volume/OI Ratio Signal

| Field | Detail |
|---|---|
| Source | MERIDIAN Enhancement Plan Phase 2 |
| Status | IN PROGRESS — part of compute_options_flow_local.py |
| Dependency | None |
| Priority Tier | 1 |
| Commercial Relevance | Internal |

**What it does:** Computes volume-to-OI ratio per strike. High volume/OI signals active institutional buying rather than stale OI accumulation. Volume/OI > 20 at a specific strike = fresh directional flow in current session.


**History:** v1=IN PROGRESS — part of compute_options_flow_local.py | v2=IN PROGRESS — part of compute_options_flow_local.py | v3=IN PROGRESS — part of compute_options_flow_local.py | v5=IN PROGRESS | v6=IN PROGRESS | v7=COMPLETE

---

### ENH-04: Chain-Wide IV Skew Signal

| Field | Detail |
|---|---|
| Source | MERIDIAN Enhancement Plan Phase 2 |
| Status | IN PROGRESS — part of compute_options_flow_local.py |
| Dependency | None |
| Priority Tier | 1 |
| Commercial Relevance | Internal |

**What it does:** Computes IV skew across the full option chain (put IV − call IV at equidistant strikes from ATM). Chain-wide skew reveals directional fear vs complacency — stronger signal than single ATM IV point.


**History:** v1=IN PROGRESS — part of compute_options_flow_local.py | v2=IN PROGRESS — part of compute_options_flow_local.py | v3=IN PROGRESS — part of compute_options_flow_local.py | v5=IN PROGRESS | v6=IN PROGRESS | v7=COMPLETE

---

### ENH-05: CONFLICT Resolution Logic

| Field | Detail |
|---|---|
| Status | **COMPLETE** — 2026-04-11 |
| Dependency | ENH-35 (done) |

ENH-35 confirmed CONFLICT is asymmetric. breadth BULLISH + momentum BEARISH → BUY_CE now trades: 58.7% SENSEX, 55.4% NIFTY at N=3,575. breadth BEARISH + momentum BULLISH → DO_NOTHING retained (47-49%, protects capital). `infer_direction_bias()` updated in `build_trade_signal_local.py`.


**History:** v1=NOT BUILT — requires ENH-01 (ret_session) first | v2=NOT BUILT — requires ENH-01 first. Now also benefits from ENH-35 accuracy data. | v3=NOT BUILT — requires ENH-01 first. Now also benefits from ENH-35 accuracy data. | v4=COMPLETE — 2026-04-11 | v5=NOT BUILT | v6=NOT BUILT | v7=SUPERSEDED by SE-01 (ENH-35) | 2026-04-19=SUPERSEDED by ENH-35

---

### ENH-06: Pre-Trade Cost Filter (Almgren-Chriss Bid-Ask Model)

| Field | Detail |
|---|---|
| Source | Bloomberg function mapping session 2026-03-31 (TRA equivalent) |
| Status | PROPOSED |
| Dependency | None — bid/ask data already in option_chain_snapshots |
| Priority Tier | 1 |
| Commercial Relevance | Internal quality improvement |

**What it does:** Before any strategy proposal is emitted, computes net debit/credit at bid-ask (not mid-price), computes round-trip cost including exit spread, and suppresses proposals where model edge does not exceed 2× round-trip cost.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED | v5=PROPOSED | v6=PROPOSED | v7=COMPLETE

---

### ENH-07: Basis-Implied Risk-Free Rate

| Field | Detail |
|---|---|
| Source | Bloomberg function mapping session 2026-03-31 (BTMM equivalent) |
| Status | **A (basis-implied rate): CLOSED (no-op, S62)** — flat r=6.5% BS reconstruction validated vs live `gamma_metrics` (sign 99% / mag 0.96× / sign-regime 95%); the live engine reads vendor (Dhan) Greeks with no rate injection, so there is no live rate parameter to correct. **B (basis-velocity context): SHIPPED-Measure (S61, `141386d`)** — display-only. **S57 scope add (delivered as B):** cost-of-carry / basis-velocity sign-read. |
| Dependency | hist_future_bars_1m confirmed populated with 247 days of data |
| Priority Tier | 1 |
| Commercial Relevance | Internal — improves BS pricing accuracy |

**What it does:** Derives the implied risk-free rate from the futures basis (futures price − spot price) rather than using the constant 6.5% assumption. The current BS IV solver uses a hardcoded 6.5% — the basis-implied rate is more accurate and will vary by DTE and market conditions.

**Update V2:** `hist_future_bars_1m` was confirmed as populated during the V18D backfill work. The basis can be computed at every bar_ts from `hist_future_bars_1m.close − hist_spot_bars_1m.close`. This is now buildable immediately — no new data required. The BS IV solver in `backfill_gamma_metrics.py` and `backfill_volatility_metrics.py` both use hardcoded 6.5% — these would benefit from dynamic rate computation.

**S57 refinement (context-not-gate per S37):** beyond the rate itself, read the **basis velocity** intraday — premium expanding while spot rises = leveraged long build (buy-side fuel); premium shrinking / backwardation while spot rises = weak short-covering (fade context). Computable today from `index_futures_snapshots` + `market_spot_snapshots` (S57 audit already reported live basis 0.017–0.299%). Cheapest of the S57 positioning refinements to measure. Operator context scalar, not a gate.


**S61 Phase-2 rate-sensitivity probe (documented S63).** Three `main` commits omitted from BOTH the S61 and S62 doc-closes, surfaced + documented at S63 — all three are iterations of ONE read-only research script `measure_rate_sensitivity.py` (S61-authored, 2026-06-27):
- `894332a` — initial rate-sensitivity probe (+328).
- `cd7078d` — perf rework: dropped a million-row `sample_dates` query for pure-python candidate generation + early-stop (SSM-timeout-proof; +98/−78).
- `0f997c7` — 1-line fix: removed a nonexistent `basis_pct` column from the `hist_future_bars_1m` SELECT.

It measures IV/GEX sensitivity to the risk-free rate across the historical window; its **"rate immaterial" finding is the empirical basis of the S62 ENH-07 A no-op close.** Read-only — no table writes, no production path — so it is fully consistent with ENH-07 A CLOSED (no-op): the measurement that *justified* the ruling, not functionality against it. The three sat in the `3f1fe4e`→`483a033` S61 window but were never tallied. NOTE: a working-copy `M measure_rate_sensitivity.py` edit remains uncommitted on top of `0f997c7` (main↔Local diverge on this file) — banked Local-drift cleanup.

**History:** v1=PROPOSED | v2=IN PROGRESS (was PROPOSED — infrastructure now exists) | v3=IN PROGRESS (was PROPOSED — infrastructure now exists) | v4=IN PROGRESS | v5=IN PROGRESS | v6=IN PROGRESS | v7=COMPLETE | v8=IN PROGRESS (S57 — v7=COMPLETE was a stale bulk-flip; still unbuilt, corrected. +CoC/basis-velocity refinement scope added) | v9=A CLOSED (no-op, S62) · B SHIPPED-Measure (S61); S61 Phase-2 rate-sensitivity probe documented (S63 — 894332a→cd7078d→0f997c7)

---

### ENH-08: Vega Bucketing by Expiry

| Field | Detail |
|---|---|
| Source | Bloomberg function mapping session 2026-03-31 (PORT equivalent) |
| Status | PROPOSED |
| Dependency | None |
| Priority Tier | 1 |
| Commercial Relevance | Internal |

**What it does:** Groups total vega exposure by expiry bucket (weekly vs monthly). Reveals whether the system's implied volatility sensitivity is concentrated in near-term or far-term expiries — useful for calendar spread strategy generation.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED | v5=PROPOSED | v6=PROPOSED | v7=DEFERRED

---

### ENH-09: Heston Calibration Layer

| Status | PROPOSED |
|---|---|
| Dependency | ENH-33 (done) + Phase 4 gate |

*(Unchanged from v3)*


**History:** v1=PROPOSED — foundation for all Tier 2 enhancements | v2=PROPOSED | v3=PROPOSED | v4=PROPOSED | v5=PROPOSED | v6=PROPOSED | v7=PROPOSED

---

### ENH-10: Theoretical Option Pricing (Monte Carlo)

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-09 (Heston calibration layer) |
| Priority Tier | 2 |
| Commercial Relevance | Core of mispricing signal — enables strategy proposals |

**What it does:** Uses calibrated Heston parameters to compute theoretical fair value for every strike in the option chain via Monte Carlo path simulation (or semi-analytical Heston for European options, which is faster). Computes mispricing gap: theoretical_price − market_ltp. Writes to `theoretical_option_prices`.

**Why it matters:** This converts MERIDIAN from a market-structure reader to a mispricing detector. The system no longer just asks "given the market structure, which direction?" It asks "is this option mispriced relative to what the calibrated model says it should be worth?"

**New table required:** `theoretical_option_prices` — per-strike per-cycle: ts, symbol, strike, option_type, expiry, model_price, market_ltp, mispricing_gap, model_delta, model_gamma, model_vega, model_vanna.


**History:** v1=PROPOSED | v2=`position_monitor` | v3=`position_monitor` | 2026-04-19=PROPOSED

---

### ENH-11: Calibrated Strike Selection for Vertical Spreads

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-10 (theoretical option prices) |
| Priority Tier | 2 |
| Commercial Relevance | Customer-facing in Stage 3 API |

**What it does:** When a directional signal fires, selects the specific strikes for a vertical spread by identifying: (a) the overpriced strike to sell, (b) the underpriced strike to buy, using the mispricing gaps from ENH-10. Produces a structured proposal: strategy_type=PUT_SPREAD, long_leg=<strike>, short_leg=<strike>, net_debit_mid, net_debit_market, model_edge.

**Why it matters:** Replaces "BUY_PE" (naked direction) with a spread structure that captures mispricing on both legs. Directional view is expressed at the cheapest possible price given the current vol surface shape.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-12: Calendar Spreads (Vol Term Structure Expression)

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-09 (Heston calibration — kappa and theta parameters) |
| Priority Tier | 2 |
| Commercial Relevance | Customer-facing in Stage 3 API |

**What it does:** Uses Heston kappa (mean reversion speed) and theta (long-run vol) to identify when near-term vol is expensive relative to medium-term vol. Proposes calendar spreads: sell near-dated option (rich premium), buy further-dated option (cheap vol). Pure vol term structure bet, not directional.

**Why it matters:** If calibrated vol is significantly above theta with high kappa (fast mean reversion), the model says near-term vol will compress before expiry. This is tradeable without any directional view on spot.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-13: Straddles and Strangles (Pure Vol Direction)

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-09 (xi and theta parameters) |
| Priority Tier | 2 |
| Commercial Relevance | Customer-facing in Stage 3 API |

**What it does:** Uses xi (vol of vol) and current vol vs theta to generate vol direction signals independent of spot direction. Current vol >> theta, low xi → short straddle (vol expected to compress, mean revert). Current vol << theta, high xi → long straddle (vol expected to expand, large move in either direction).

**Why it matters:** These are market-neutral trades. They do not require a view on spot direction. They require only a calibrated view on vol dynamics — which Heston provides directly.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-14: Skew Trades / Risk Reversals

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-09 (rho parameter) |
| Priority Tier | 2 |
| Commercial Relevance | Customer-facing in Stage 3 API |

**What it does:** Uses Heston rho (spot-vol correlation) to identify when market skew pricing is anomalous relative to the structural spot-vol relationship. Proposes risk reversals: sell overpriced puts, buy underpriced calls (or vice versa) in same notional. Near-zero directional delta, expressing a view that current skew is anomalous.

**Why it matters:** Skew tends to overshoot in both directions around events then normalise. Heston provides a model-consistent anchor for what "normal" skew is — something the current system has no concept of.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-15: Expected Value Computation for Position Sizing

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-10 (Monte Carlo paths) |
| Priority Tier | 2 |
| Commercial Relevance | Internal — improves position sizing quality |

**What it does:** For any proposed strategy, runs the simulated Monte Carlo paths through the payoff function and averages the discounted results. Computes: model_fair_value, market_price, edge = model_fair_value − market_price. Sizes position proportional to edge / variance_of_outcomes. Kelly-adjacent sizing grounded in actual model output.

**Why it matters:** Current MERIDIAN confidence scores are not connected to a probability distribution. This provides explicit EV-based sizing — if edge is ₹20 and variance is ₹100, size accordingly. If edge is ₹5, size minimally.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-16: Greeks-Aware Position Sizing

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-10 (model Greeks from Monte Carlo) |
| Priority Tier | 2 |
| Commercial Relevance | Internal |

**What it does:** Sizes positions to a target risk metric rather than a target notional. Target delta exposure → size the spread. Target vega per vol point → size the straddle. Target gamma limit → cap spread size. All driven by model Greeks from ENH-10.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-17: Vol-Uncertainty Scaling (xi-Based Position Sizing)

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-09 (xi parameter from Heston calibration) |
| Priority Tier | 2 |
| Commercial Relevance | Internal |

**What it does:** Scales position size inversely with xi (vol of vol). High xi = the vol model's prediction is less reliable = wider distribution of outcomes = smaller position. This is a second-order risk control that Black-Scholes cannot provide.

**Why it matters:** Current MERIDIAN has no mechanism to shrink position size when the vol environment itself is uncertain. xi provides exactly this signal.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-18: Model-State Stops (Exit on Thesis Break, Not Price)

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-09 (calibrated parameters updated each cycle) |
| Priority Tier | 2 |
| Commercial Relevance | Internal — fundamental improvement to position management |

**What it does:** Exits positions not when price hits a level but when the calibrated parameters cross a threshold that invalidates the original thesis. Example: entered short straddle because vol was above theta with low xi. If subsequent calibration shows xi has spiked, the mean reversion that was relied upon is now unpredictable → exit on model state.

**New table required:** `position_monitor` — per open position: entry_ts, strategy_type, legs, entry_params (kappa/theta/xi/rho at entry), current_params, delta, gamma, vega, model_state_exit_condition, days_to_expiry.


**History:** v1=PROPOSED | v2=`calibration_quality_log` | v3=`calibration_quality_log` | 2026-04-19=PROPOSED

---

### ENH-19: Profit-Taking on Mispricing Convergence

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-10 (theoretical prices updated each cycle) |
| Priority Tier | 2 |
| Commercial Relevance | Internal |

**What it does:** Closes positions when market price converges to model fair value — the mispricing that justified entry has been captured. Does not require holding to expiry. Each 5-minute cycle re-evaluates mispricing gap. When gap falls below exit threshold → close.

**Why it matters:** Current MERIDIAN has no mid-trade guidance. This provides a model-driven exit that is independent of price level or P&L — based purely on whether the original edge still exists.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-20: Delta Hedging Cadence (Gamma/Vanna Driven)

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-10 (gamma and vanna from Monte Carlo) |
| Priority Tier | 2 |
| Commercial Relevance | Internal |

**What it does:** For vol-long positions where direction-neutrality is required, determines when to delta-hedge based on gamma and vanna levels. High gamma + high vanna → hedge every 5-minute cycle. Low gamma + low vanna → hedge less frequently. MERIDIAN's existing 5-minute cycle is the natural hedging cadence.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-21: Calibration Quality Guard

| Field | Detail |
|---|---|
| Source | Architectural session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-09 |
| Priority Tier | 2 |
| Commercial Relevance | Internal — system integrity |

**What it does:** Before any Tier 2 signal is emitted, checks calibration RMSE against a quality threshold. If calibration could not fit the current smile within tolerance, suppresses all model-dependent signals for that cycle. Logs: "CALIBRATION_QUALITY_INSUFFICIENT — model signals suppressed for this cycle."

**New table required:** `calibration_quality_log` — per-cycle: ts, symbol, rmse, n_strikes_used, calibration_passed, suppression_reason.

---

## Tier 3 — After Signal Validation

These require MERIDIAN's signals to have demonstrated genuine positive expected value over a statistically meaningful sample. Signal validation is the gate — not a technical gate but a commercial one.


**History:** v1=PROPOSED | v2=`strategy_proposals` | v3=`strategy_proposals` | 2026-04-19=PROPOSED

---

### ENH-22: Calibrated Vol Surface as Standalone Data Product

| Field | Detail |
|---|---|
| Source | Bloomberg function mapping session 2026-03-31 (BVOL equivalent) |
| Status | PROPOSED |
| Dependency | ENH-09 (Heston calibration layer live and proven) |
| Priority Tier | 3 |
| Commercial Relevance | STANDALONE DATA PRODUCT — separate from signal service |

**What it does:** Packages the calibrated Heston surface (kappa, theta, xi, rho, v0 + theoretical price at every strike) as a queryable data product updated every 5 minutes. This is the Indian-market equivalent of Bloomberg BVOL.

**Why it matters commercially:** Bloomberg charges for BVOL as a standalone service. MERIDIAN would produce an equivalent NSE/BSE index options vol surface as a byproduct of its own calibration pipeline. Target customers: options market makers, risk managers at brokers, academic researchers, prop desks — many of whom need the surface but cannot or will not build the calibration pipeline themselves.

**Commercial note:** This is a data product, not a signal service. Different customer, different pricing model, different sales motion. It is separable from the signal API.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-23: REST API — Stage 1 (Signal Polling)

| Field | Detail |
|---|---|
| Source | Commercial viability session 2026-03-31 |
| Status | PROPOSED |
| Dependency | Signal validation (30+ sessions, positive EV demonstrated) + multi-tenancy design |
| Priority Tier | 3 |
| Commercial Relevance | PRIMARY COMMERCIAL PATH — Stage 1 |

**What it does:** Read-only REST API over signal_snapshots and market_state_snapshots. Customers poll for the latest signal. Authentication via Supabase API key scoped to specific tables. Rate-limited. Per-customer keys.

**What customers receive:** action (BUY_PE / BUY_CE / DO_NOTHING), confidence_score, trade_allowed, gamma_regime, breadth_regime, momentum_alignment, reasons array.

**Infrastructure required:** Supabase Row Level Security (RLS) policies per customer. Per-customer API keys. Rate limiting on Supabase connection pool. Audit logging.

**Target customer:** Systematic retail traders, small prop desks wanting a signal feed to plug into their own execution logic.

**Pricing model:** Per-symbol subscription (NIFTY only / SENSEX only / both). Monthly recurring.


**History:** v1=PROPOSED | v2=Strategy Proposal API Stage 3 | v3=Strategy Proposal API Stage 3 | 2026-04-19=PROPOSED

---

### ENH-24: REST API — Stage 2 (Real-Time WebSocket + Historical)

| Field | Detail |
|---|---|
| Source | Commercial viability session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-23 (Stage 1) validated with paying customers |
| Priority Tier | 3 |
| Commercial Relevance | Commercial — improves retention |

**What it does:** Adds Supabase real-time subscription (WebSocket) so customers receive signals the moment they are written, not on next poll. Also adds historical signal endpoint: query by date range with performance statistics (win rate by regime, average confidence at signal time).

**Why it matters:** A signal that fires at 11:35 IST and is only seen by a polling customer at 11:35:28 may be 28 seconds behind a fast-moving option. WebSocket delivery eliminates that gap. Infrastructure change is one Supabase configuration flag + client reconnection design.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-25: Strategy Proposal API — Stage 3

| Field | Detail |
|---|---|
| Source | Commercial viability session 2026-03-31 |
| Status | PROPOSED |
| Dependency | ENH-10 (Monte Carlo pricing live) + ENH-23 + ENH-24 |
| Priority Tier | 3 |
| Commercial Relevance | HIGH-VALUE commercial path — qualitatively different product |

**What it does:** Replaces directional signal with a complete structured trade brief: strategy_type, specific strikes, legs, theoretical edge, suggested sizing, Greeks of full position, entry conditions, exit conditions, market structure gate status.

**Target customer:** Sophisticated retail traders, family offices, small institutional desks. Price point significantly higher than Stage 1/2. This is a trade brief, not a signal.

---

## Tier 4 — Long-Term (Post-Classical Validation)

These require the classical Monte Carlo system to be built and proven before quantum acceleration makes sense.


**History:** v1=PROPOSED | v2=PROPOSED | v3=PROPOSED

---

### ENH-26: Quantum Annealing for Heston Calibration


**History:** v1=RESEARCH TRACK — not actionable at current stage | v2=RESEARCH TRACK | v3=RESEARCH TRACK

---

### ENH-27: Quantum Amplitude Estimation for Monte Carlo

*(Unchanged from v1. Realistic window: 2028–2032.)*

---

## Summary Table

| ID | Title | Tier | Status | Key Dependency |
|---|---|---|---|---|
| ENH-01 | ret_session momentum | 1 | IN PROGRESS | None |
| ENH-02 | Put/Call Ratio signal | 1 | IN PROGRESS | None |
| ENH-03 | Volume/OI ratio signal | 1 | IN PROGRESS | None |
| ENH-04 | Chain-wide IV skew signal | 1 | IN PROGRESS | None |
| ENH-05 | CONFLICT resolution logic | 1 | NOT BUILT | ENH-01 + ENH-35 |
| ENH-06 | Pre-trade cost filter (Almgren-Chriss) | 1 | PROPOSED | None |
| ENH-07 | Basis-implied risk-free rate | 1 | **IN PROGRESS** | hist_future_bars_1m confirmed |
| ENH-08 | Vega bucketing by expiry | 1 | PROPOSED | None |
| ENH-28 | Historical data ingest pipeline | 1 | **SUBSTANTIALLY COMPLETE** | ENH-31 (expiry calendar) |
| ENH-29 | Signal premium outcome measurement | 1 | **PIVOTED** | hist_market_state + ENH-35 |
| ENH-30 | SMDM infrastructure (Track 2) | 1 | PARTIAL | ENH-29 stable |
| ENH-31 | Expiry calendar utility | 1 | NOT BUILT | Must precede ENH-28 production |
| ENH-32 | S3 warm tier archiver | 1 | STUBBED | AWS credentials |
| ENH-33 | Pure-Python BS IV engine | 1 | **PRODUCTION** | None |
| ENH-34 | Live monitoring dashboard | 1 | **PRODUCTION — v2 deployed, 4 sessions validated** | None |
| ENH-35 | Historical signal validation | 1 | NOT BUILT — next priority | hist_market_state + hist_spot_bars_1m |
| ENH-36 | hist_* to live promotion pipeline | 1 | NOT BUILT | ENH-35 validation pass |
| ENH-09 | Heston calibration layer | 2 | PROPOSED | ENH-33 (done) + Phase 4 gate |
| ENH-10 | Monte Carlo theoretical pricing | 2 | PROPOSED | ENH-09 |
| ENH-11 | Calibrated strike selection (vertical spreads) | 2 | PROPOSED | ENH-10 |
| ENH-12 | Calendar spreads (vol term structure) | 2 | PROPOSED | ENH-09 |
| ENH-13 | Straddles/strangles (pure vol direction) | 2 | PROPOSED | ENH-09 |
| ENH-14 | Skew trades / risk reversals | 2 | PROPOSED | ENH-09 |
| ENH-15 | EV computation for position sizing | 2 | PROPOSED | ENH-10 |
| ENH-16 | Greeks-aware position sizing | 2 | PROPOSED | ENH-10 |
| ENH-17 | Vol-uncertainty scaling (xi-based sizing) | 2 | PROPOSED | ENH-09 |
| ENH-18 | Model-state stops | 2 | PROPOSED | ENH-09 |
| ENH-19 | Profit-taking on mispricing convergence | 2 | PROPOSED | ENH-10 |
| ENH-20 | Delta hedging cadence (gamma/vanna driven) | 2 | PROPOSED | ENH-10 |
| ENH-21 | Calibration quality guard | 2 | PROPOSED | ENH-09 |
| ENH-22 | Calibrated vol surface — standalone data product | 3 | PROPOSED | ENH-09 proven |
| ENH-23 | REST API Stage 1 (signal polling) | 3 | PROPOSED | Signal validation |
| ENH-24 | REST API Stage 2 (WebSocket + historical) | 3 | PROPOSED | ENH-23 |
| ENH-25 | Strategy Proposal API Stage 3 | 3 | PROPOSED | ENH-10 + ENH-23/24 |
| ENH-26 | Quantum annealing for Heston calibration | 4 | RESEARCH TRACK | ENH-09 proven |
| ENH-27 | Quantum amplitude estimation for Monte Carlo | 4 | RESEARCH TRACK | ENH-10 proven |

---

## Bloomberg Function Mapping (unchanged from v1)

| Bloomberg Function | MERIDIAN Status | Gap / Action |
|---|---|---|
| BVOL (vol surface) | Raw material exists — per-strike IV in option_chain_snapshots + BS engine (ENH-33) | ENH-09 Heston converts raw IV to coherent surface |
| OVME (options pricing) | Not built | ENH-10 Monte Carlo pricing layer |
| MARS (derivatives risk / Greeks) | Partial — gamma_metrics exist, BS gamma available (ENH-33) | ENH-10/16/20 for full Greeks per position |
| TRA (pre-trade cost analysis) | Not built | ENH-06 Almgren-Chriss filter — actionable now |
| PORT (factor risk / vega bucketing) | Not built | ENH-08 vega bucketing — actionable now |
| BTMM (rate environment) | Partial — hist_future_bars_1m populated, basis computable | ENH-07 basis-implied rate — now IN PROGRESS |

---

## New Tables Required (updated)

| Table | Required By | Status |
|---|---|---|
| `hist_option_bars_1m` | ENH-28 | ✅ BUILT — 247d NIFTY, 247d SENSEX |
| `hist_spot_bars_1m` | ENH-28 | ✅ BUILT — 247d both |
| `hist_future_bars_1m` | ENH-28 / ENH-07 | ✅ BUILT |
| `hist_ingest_log` | ENH-28 | ✅ BUILT |
| `hist_ingest_rejects` | ENH-28 | ✅ BUILT |
| `hist_completeness_checks` | ENH-28 | ✅ BUILT |
| `hist_gamma_metrics` | ENH-28 / ENH-33 | ✅ BUILT — 244 dates x 2 symbols |
| `hist_volatility_snapshots` | ENH-28 / ENH-33 | ✅ BUILT — 488 pairs |
| `hist_market_state` | ENH-28 / ENH-29 | ✅ BUILT — 487 pairs |
| `hist_signal_evaluations` | ENH-35 | NOT BUILT — next session |
| `hist_accuracy_summary` | ENH-35 | NOT BUILT — next session |
| `aging_policy` | ENH-28 | Not built |
| `hist_iv_surface_daily` | ENH-09 | Not built |
| `signal_premium_outcomes` | ENH-29 (post-Phase 4) | Deferred |
| `structural_alerts` | ENH-30 | Not built |
| `vol_model_snapshots` | ENH-09 | Not built |
| `theoretical_option_prices` | ENH-10 | Not built |
| `position_monitor` | ENH-18 | Not built |
| `calibration_quality_log` | ENH-21 | Not built |
| `strategy_proposals` | ENH-11–14 | Not built |

---

## Critical Path to Phase 4 Promotion

```
ENH-33 BS IV engine ✅ DONE
        │
        ▼
ENH-28 Historical ingest ✅ SUBSTANTIALLY COMPLETE
        │
        ▼
ENH-35 Historical validation (run_validation_analysis.py) ← NEXT BUILD (shadow gate 7/10)
        │
        ▼
ENH-05 CONFLICT resolution (informed by accuracy matrix)
        │
        ▼
Phase 4 Gate: shadow sessions + accuracy threshold both met
        │
        ▼
ENH-36 hist_* promotion + Phase 4 live promotion
        │
        ▼
ENH-09 Heston calibration (Tier 2 begins)
```

---

*MERIDIAN Enhancement Register v3 — 2026-04-09 — Living document, commit to Git after every update*
*Supersedes v2 (2026-04-06). Commit alongside V18E appendix.*


**History:** v1=RESEARCH TRACK — not actionable at current stage | v2=Key Dependency | v3=Key Dependency | 2026-04-19=RESEARCH TRACK

---

### ENH-28: Historical Data Ingest Pipeline

| Field | Detail |
|---|---|
| Status | **PRODUCTION** |

NIFTY + SENSEX 247 days Apr 2025–Mar 2026 confirmed. The apparent Aug 2025 coverage gap was a false alarm — caused by hardcoded EXPIRY_WD in experiment scripts, fixed by ENH-31.


**History:** v1=IN PROGRESS — hist_ingest_controller.py built (commit b420d4b), vendor delivery pending EOD 2026-04-01 | v2=SUBSTANTIALLY COMPLETE (was IN PROGRESS) | v3=SUBSTANTIALLY COMPLETE (was IN PROGRESS) | v4=PRODUCTION | v5=SUBSTANTIALLY COMPLETE | v6=SUBSTANTIALLY COMPLETE | v7=COMPLETE

---

### ENH-29: Signal Premium Outcome Measurement

| Field | Detail |
|---|---|
| Source | V18B session — outcome measurement layer |
| Status | **PIVOTED** (was IN PROGRESS) |
| Dependency | hist_market_state (now built) + run_validation_analysis.py (ENH-35) |
| Priority Tier | 1 |
| Commercial Relevance | Internal — gates Phase 4 promotion |

**What it does:** Measures whether signals were directionally correct in historical data. Originally planned as live premium tracking in `signal_premium_outcomes` table.

**Update V2 (V18D session):** Architecture pivoted. Original approach (measure live signal premiums from 17 days of market_state_snapshots data) was blocked by data limitations — all 17 days were one-directional bearish. New approach: measure directional accuracy from `hist_market_state` (487 date/symbol pairs, full year of varied conditions) against `hist_spot_bars_1m` (T+15m/T+30m/T+60m spot moves). The `run_validation_analysis.py` script (ENH-35) implements this. The `signal_premium_outcomes` table architecture may still be relevant for real-time premium tracking once Phase 4 is live — defer to post-validation.


**History:** v1=IN PROGRESS — signal_premium_outcomes table live, premium_outcome_writer.py built (commit b420d4b). Signal 615 written (entry=233.4). Path metrics pending hist bar data (ENH-28). | v2=PIVOTED (was IN PROGRESS) | v3=PIVOTED (was IN PROGRESS) | v4=PIVOTED | v5=PIVOTED | v6=PIVOTED | v7=PIVOTED

---

### ENH-30: SMDM Infrastructure (Track 2)

| Field | Detail |
|---|---|
| Source | V18B session |
| Status | PARTIAL |
| Dependency | ENH-29 stable + live canary |
| Priority Tier | 1 |
| Commercial Relevance | Internal |

**What it does:** Structural Market Distortion Monitor. Squeeze score computation, pattern flags, cautions output to `structural_alerts` table. Already has defensive logic in signal engine (squeeze_score ≥ 4/5 → DO_NOTHING, trade_allowed=FALSE on expiry day). Full early-warning buy signal conversion is an architectural change requiring validation.


**History:** v1=PARTIALLY BUILT — all read inputs exist and are richer than spec. structural_alerts table not built. straddle_velocity/otm_oi_velocity absent from gamma_metrics. detect_structural_manipulation.py not built. | v2=PARTIAL | v3=PARTIAL | v4=PARTIAL | v5=PARTIAL | v6=PARTIAL | v7=PARTIAL — non-blocking shadow steps running | 2026-04-19=PARTIAL

---

### ENH-31: Expiry Calendar Utility

| Field | Detail |
|---|---|
| Status | **COMPLETE** — 2026-04-11 |

`merdian_utils.py` built: `build_expiry_index_simple()` + `nearest_expiry_db()`. Replaces hardcoded `EXPIRY_WD = {"NIFTY": 3}` which broke when NIFTY switched Thursday→Tuesday expiry in September 2025. All 11 experiment scripts patched via `patch_expiry_fix.py`. Unlocks Sep 2025–Mar 2026 option data across all experiments.


**History:** v1=NOT BUILT — flagged as open item HIST-01 | v2=NOT BUILT | v3=NOT BUILT | v4=COMPLETE — 2026-04-11 | v5=COMPLETE (merdian_utils.py) | v6=COMPLETE (merdian_utils.py) | v7=COMPLETE — merdian_utils.py | 2026-04-19=COMPLETE

---

### ENH-32: S3 Warm Tier Archiver

| Field | Detail |
|---|---|
| Source | V18B session |
| Status | STUBBED |
| Dependency | AWS credentials |
| Priority Tier | 1 |
| Commercial Relevance | Internal infrastructure |

**What it does:** Archives hist_option_bars_1m and hist_spot_bars_1m to S3 Parquet warm tier. `LocalParquetArchiver` already in hist_ingest_controller.py — swap for `S3ParquetArchiver` when AWS credentials configured. Interface is identical.


**History:** v1=STUBBED — LocalParquetArchiver interface ready in hist_ingest_controller.py | v2=STUBBED | v3=STUBBED | v4=STUBBED | v5=STUBBED | v6=STUBBED | v7=STUBBED — see ENH-52b | 2026-04-19=STUBBED (see ENH-52b)

---

### ENH-33: Pure-Python Black-Scholes IV Engine (NEW)

| Field | Detail |
|---|---|
| Source | V18D session — built as part of backfill pipeline |
| Status | **PRODUCTION** — built, validated, deployed |
| Dependency | None — uses only Python standard library (math module) |
| Priority Tier | 1 |
| Commercial Relevance | Internal foundation — enables ENH-09 Heston calibration |

**What it does:** Computes Black-Scholes implied volatility (bisection solver), BS gamma, and signed GEX from option price, strike, spot, expiry, and risk-free rate. No external dependencies — uses only `math.erfc`, `math.log`, `math.sqrt`, `math.exp`.

**Validated values (2025-10-15 NIFTY 24000 PE):**
- Input: S=25218, K=24000, P=18, T=8d, r=6.5%
- Output: IV=21.46%, gamma=0.000134, GEX contribution=6.94bn
- Convergence: |price diff| < Rs 0.001 in ≤100 bisection iterations

**Architecture significance:**
1. Foundation for the Heston calibration layer (ENH-09) — Heston fits to market IVs, which this engine provides
2. Real-time IV cross-validation against Dhan-provided IV values
3. Fallback IV computation if Dhan IV feed is unavailable
4. Enables IV computation on any option bar wherever open/high/low/close data exists

**Location:** `backfill_gamma_metrics.py` (functions: `implied_vol`, `bs_gamma_greek`, `bs_price`, `norm_cdf`, `norm_pdf`). Should be extracted to a shared `core/bs_engine.py` module in a future session to enable reuse across scripts.

**Known limitation:** Uses constant 6.5% risk-free rate. ENH-07 (basis-implied rate) would improve accuracy.


**History:** v2=PRODUCTION — built, validated, deployed | v3=PRODUCTION — built, validated, deployed | v4=PRODUCTION | v5=PRODUCTION | v6=PRODUCTION | v7=PRODUCTION

---

### ENH-34: Live Monitoring Dashboard (NEW)

| Field | Detail |
|---|---|
| Source | V18D session — built in response to operational blindness during market hours |
| Status | **PRODUCTION** — built and deployed |
| Dependency | None |
| Priority Tier | 1 |
| Commercial Relevance | Internal operational infrastructure · Pattern reusable for customer-facing status page |

**What it does:** Python HTTP server at `localhost:8765`. Auto-refreshes every 30 seconds. Shows:
- Pipeline stages per symbol (NIFTY/SENSEX): options → gamma → volatility → momentum → market_state → signal — each with status, last timestamp, age
- Component heartbeats: supervisor, runner, telemetry, alert daemon — alive/dead + last beat age
- Supabase table freshness: 5 core tables with last row timestamp and lag
- Latest signals: action, confidence, trade_allowed per symbol
- Action buttons: start supervisor, run preflight, refresh token, run health check, start tape — all triggerable without terminal access

**Architectural significance:**
- Eliminates operational blindness during 6-hour market window
- Action buttons enable intervention without terminal — critical for distracted-operator scenarios
- Architecture (HTTP server + collect_data + build_html) is reusable pattern for a customer-facing signal status page (ENH-23/24)
- No JavaScript required — uses HTML meta refresh for reliability in all browser environments

**Task Scheduler:** `MERDIAN_Live_Dashboard` — AtLogOn trigger, `--no-browser` flag. Opens at `http://localhost:8765`.

**Enhancement path:** Future improvements could include WebSocket push updates (eliminate 30s polling lag), mobile-responsive layout, Telegram alert integration for off-screen alerts, and a password-protected version for remote access.


**History:** v2=PRODUCTION — built and deployed | v3=PRODUCTION — built and deployed | v4=PRODUCTION | v5=PRODUCTION | v6=PRODUCTION | v7=PRODUCTION

---

### ENH-35: Historical Signal Validation

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-11 |

Full year results: NIFTY 244 signals, 58.6% T+30m accuracy. 6 signal engine changes applied. Do not re-run.


**History:** v2=NOT BUILT — next priority | v3=NOT BUILT — next priority | v4=COMPLETE — three validation runs 2026-04-11 | v5=COMPLETE | v6=COMPLETE | v7=COMPLETE

---

### ENH-36: hist_* to live 1-min spot promotion

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |
| Files | capture_spot_1m.py, MERDIAN_Spot_1M Task Scheduler task |

**What was built:** `capture_spot_1m.py` calls Dhan IDX_I every minute, writes to `market_spot_snapshots` (live spot for dashboard) and `hist_spot_bars_1m` (synthetic 1-min bar O=H=L=C=spot for ICT detector). `MERDIAN_Spot_1M` Task Scheduler task fires every minute 09:14–15:31 IST Mon–Fri. Dashboard refresh lowered to 60s. ICT detector will have live bars from 09:14 onwards — first zones expected ~09:30.


**History:** v2=NOT BUILT | v3=NOT BUILT | v4=NOT BUILT | v5=NOT BUILT | v6=NOT BUILT | v7=COMPLETE

---

### ENH-37: ICT Pattern Detection Layer

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-11 |

All components live. MTF hierarchy confirmed. 1H zones (MEDIUM) confirmed adds edge.


**History:** v4=COMPLETE — 2026-04-11 | v5=COMPLETE | v6=COMPLETE | v7=COMPLETE

---

### ENH-38: Live Kelly Tiered Sizing

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |

End-to-end: runner → ict_zones → signal_snapshots. Strategy C (Half Kelly). See v6 for full detail.


**History:** v4=PARTIAL — multiplier logic in ENH-37 ICT tier assignment | v5=PROPOSED — next live build | v6=COMPLETE | v7=COMPLETE

---

### ENH-39: Capital Ceiling Enforcement

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |

Floor ₹10K (lowered for trial). Freeze ₹25L. Hard cap ₹50L.


**History:** v5=PROPOSED — implement with ENH-38 | v6=COMPLETE | v7=COMPLETE

---

### ENH-40: Signal Rule Book v1.1

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |
| File | docs/research/MERDIAN_Signal_RuleBook_v1.1.md |

13 rule changes. See v6 for full detail.


**History:** v5=PROPOSED — document update required | v6=COMPLETE | v7=COMPLETE

---

### ENH-41: BEAR_OB DTE Gate — Combined Structure

| Field | Detail |
|---|---|
| Status | **DOCUMENTED — code pending execution layer** |
| Updated | 2026-04-13 |

Rule in Signal Rule Book v1.1 Section 2.2. Code pending Phase 4 execution layer.


**History:** v5=PROPOSED | v6=DOCUMENTED — code pending execution layer | v7=DOCUMENTED — code pending execution layer | 2026-04-19=DOCUMENTED -- code pending execution layer

---

### ENH-42: Session Pyramid — Deferred

| Field | Detail |
|---|---|
| Status | **DEFERRED** |
| Priority Tier | 2 |

Post-Phase 4 with WebSocket real-time prices.


**History:** v4=PROPOSED | v5=DEFERRED — post ENH-38 stable | v6=DEFERRED — post ENH-42 WebSocket | v7=DEFERRED

---

### ENH-43: Signal Dashboard

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |
| File | C:\GammaEnginePython\merdian_signal_dashboard.py (port 8766) |

Signal timestamp UTC→IST fixed. Spot reads from signal_snapshots. 60s auto-refresh.


**History:** v6=COMPLETE | v7=COMPLETE

---

### ENH-44: Capital Management

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |

set_capital.py + dashboard SET input. Floor ₹10K.


**History:** v6=COMPLETE | v7=COMPLETE

---

### ENH-45: hist_spot_bars_1m Zerodha Backfill

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |

Apr 7–10 + Apr 13: 3,750 rows total. ICT detector has full backtest coverage.


**History:** v6=COMPLETE | v7=COMPLETE

---

### ENH-46: Process Manager

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |
| Files | merdian_pm.py, merdian_start.py, merdian_stop.py, merdian_status.py |

**What was built:**
- `merdian_pm.py` — core: start background (no terminal), PID registry `runtime/merdian_pids.json`, stop, status, duplicate detection, port conflict check
- `merdian_start.py` — morning startup: Step 0 auto-inserts trading_calendar row (permanent V18A-03 fix), Step 1 kills all, Step 2 starts all 3 processes in background
- `merdian_stop.py` — kills all registered + unregistered instances of all MERIDIAN scripts
- `merdian_status.py` — shows PIDs, uptime, port, alive/stopped, duplicate warnings. `--watch` mode.
- Health monitor: MERIDIAN Processes panel added (PID/status/port per process, duplicate warning)

**Zero terminal windows needed.** All logs in `logs/pm_<name>.log`. Morning startup is one command: `python merdian_start.py`.


**History:** v7=COMPLETE

---

### ENH-47: MERDIAN_PreOpen Task (C-07b permanent fix)

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |
| Closes | C-07b (pre-open capture gap — open since 2026-04-06) |

`MERDIAN_PreOpen` Task Scheduler task fires at 09:05 IST Mon–Fri, runs `capture_spot_1m.py` once. Captures NIFTY + SENSEX spot before supervisor starts at 09:14. This row becomes the session open price for `ret_session` computation. C-07b permanently closed.

---

## Summary Table — Full Register

| ID | Title | Tier | Status |
|---|---|---|---|
| ENH-01 | ret_session momentum | 1 | **COMPLETE** |
| ENH-02 | Put/Call Ratio signal | 1 | IN PROGRESS |
| ENH-03 | Volume/OI ratio signal | 1 | IN PROGRESS |
| ENH-04 | Chain-wide IV skew signal | 1 | IN PROGRESS |
| ENH-05 | CONFLICT resolution logic | 1 | NOT BUILT |
| ENH-06 | Pre-trade cost filter | 1 | PROPOSED |
| ENH-07 | Basis-implied risk-free rate | 1 | IN PROGRESS |
| ENH-08 | Vega bucketing by expiry | 1 | PROPOSED |
| ENH-28 | Historical data ingest pipeline | 1 | SUBSTANTIALLY COMPLETE |
| ENH-29 | Signal premium outcome measurement | 1 | PIVOTED |
| ENH-30 | SMDM infrastructure | 1 | PARTIAL |
| ENH-31 | Expiry calendar utility | 1 | COMPLETE (merdian_utils.py) |
| ENH-32 | S3 warm tier archiver | 1 | STUBBED |
| ENH-33 | Pure-Python BS IV engine | 1 | PRODUCTION |
| ENH-34 | Live monitoring dashboard | 1 | PRODUCTION |
| ENH-35 | Historical signal validation | 1 | **COMPLETE** |
| ENH-36 | hist_* to live 1-min spot | 1 | **COMPLETE** |
| ENH-37 | ICT pattern detection layer | 1 | **COMPLETE** |
| ENH-38 | Live Kelly tiered sizing | 1 | **COMPLETE** |
| ENH-39 | Capital ceiling enforcement | 1 | **COMPLETE** |
| ENH-40 | Signal Rule Book v1.1 | 1 | **COMPLETE** |
| ENH-41 | BEAR_OB DTE gate — combined structure | 1 | DOCUMENTED — code pending |
| ENH-42 | Session pyramid | 2 | DEFERRED |
| ENH-43 | Signal dashboard | 1 | **COMPLETE** |
| ENH-44 | Capital management | 1 | **COMPLETE** |
| ENH-45 | hist_spot_bars_1m Zerodha backfill | 1 | **COMPLETE** |
| ENH-46 | Process Manager | 1 | **COMPLETE** |
| ENH-47 | MERDIAN_PreOpen task | 1 | **COMPLETE** |
| ENH-09 | Heston calibration layer | 2 | PROPOSED |
| ENH-10 to ENH-27 | Downstream of Heston | 2-4 | PROPOSED |

---

*MERIDIAN Enhancement Register v7 — 2026-04-13 (evening) — Living document, commit to Git after every update*
*Supersedes v6 (2026-04-13 morning). Commit alongside Open Items Register v8 and session log update.*


**History:** v7=COMPLETE

---

### ENH-48: Phase 4A Execution Layer

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-13 |
| Files | merdian_trade_logger.py · merdian_exit_monitor.py |

Manual execution layer. Signal fires → operator clicks LOG TRADE on dashboard → enters premium → trade_log + exit_alerts written. Exit monitor polls every 30s, fires Telegram at T+30m. CLOSE TRADE updates PnL and capital_tracker.


**History:** v7=COMPLETE

---

### ENH-49: Phase 4B — Semi-Auto Order Placement

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Updated | 2026-04-15 |
| Files | merdian_order_placer.py (AWS port 8767) |
| Dhan IP | 13.63.27.85 (Elastic IP, permanent, whitelisted in Dhan) |

merdian_order_placer.py on MERIDIAN AWS. Endpoints: POST /place_order, POST /square_off, GET /margin, GET /health. Downloads Dhan scrip master (streaming, no OOM). Finds security_id by streaming CSV match on exchange=NSE/BSE, segment=D, OPTIDX, trading_symbol prefix, expiry_date, strike, option_type. Places MARKET INTRADAY order. Polls fill. Writes trade_log + exit_alerts. Updates capital_tracker on square off. Dashboard PLACE ORDER button (yellow) routes to AWS order placer via AWS_ORDER_PLACER_URL. Dashboard SQUARE OFF button routes to /square_off. Scrip master refreshed daily (delete runtime/dhan_scrip_master.csv before market open).


**History:** v7=COMPLETE

---

### ENH-50: Phase 4C — Full Auto

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Gate | Phase 4B stable + 2–4 weeks real fill data + slippage analysis |

Full automated execution without operator confirmation. Signal fires → order placed → exit at T+30m automatically.


**History:** v7=PROPOSED

---

### ENH-51: WebSocket Feed + AWS Cloud Migration
**Status: PROPOSED**
**Added: 2026-04-13**

#### Architecture Decision

Dhan WebSocket (`wss://api-feed.dhan.co`) replaces 5-min REST option chain polling.
AWS becomes primary compute. Local becomes dashboard-only.
Zerodha evaluated and rejected — no SENSEX F&O coverage.

#### Why Dhan WebSocket over Zerodha KiteTicker

| Dimension | Dhan | Zerodha |
|---|---|---|
| Subscription limit | 100 instruments | 3,000 instruments |
| NIFTY options | ✅ | ✅ |
| SENSEX options | ✅ | ❌ Not available |
| Authentication | Existing token (no change) | Separate API subscription INR 2K/month |
| Integration effort | Low (already integrated) | High (new broker API) |

SENSEX is non-negotiable for MERIDIAN. Dhan is the only option.

#### Instrument Subscription Strategy

Subscribe at session open via one REST call to get security_ids, then maintain WebSocket connection:

| Instrument | Count |
|---|---|
| NIFTY spot (security_id 13) | 1 |
| SENSEX spot (security_id 51) | 1 |
| NIFTY ATM ±15 strikes CE+PE | 30 |
| SENSEX ATM ±15 strikes CE+PE | 30 |
| Buffer | 38 |
| **Total** | **62 of 100 limit** |

±15 strikes covers ~750 NIFTY points intraday — handles 99% of sessions without resubscription.
GEX accuracy: ~75-80% vs 100% with full chain. Acceptable for directional signals.
Flip_level computation: slightly less precise but directionally correct.

#### Migration Phases

**ENH-51a — ws_feed.py on AWS (1 session)**
- `ws_feed.py`: connects to Dhan WebSocket at 09:14 IST
- Startup: one REST call to get current expiry security_ids for ATM ±15 strikes
- Subscribes 62 instruments
- Writes ticks to `atm_option_ticks` Supabase table (new)
- Reconnects automatically on drop (exponential backoff)
- Replaces `capture_spot_1m.py` for spot (writes hist_spot_bars_1m from ticks)

**ENH-51b — Promote AWS runner to full pipeline (1 session)**
- Modify `run_merdian_shadow_runner.py` to read from `atm_option_ticks` instead of REST option chain
- AWS runs full pipeline: ingest → gamma → vol → momentum → signal
- Local still runs in parallel (validation phase)
- Gate: 5 sessions where AWS signal matches local within 2 confidence points

**ENH-51c — AWS as primary, local as shadow (2 weeks validation)**
- Flip: AWS writes to live tables, local writes to shadow tables
- Monitor divergence daily
- Gate: 10 clean sessions as primary

**ENH-51d — Local cutover (1 session)**
- Turn off local runner, local breadth ingest, local capture tasks
- Local machine: dashboards only (reads Supabase — already works)
- AWS: full pipeline + WebSocket feed

#### New Table Required

```sql
CREATE TABLE atm_option_ticks (
  id           uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  ts           timestamptz NOT NULL DEFAULT now(),
  symbol       text NOT NULL,
  security_id  int NOT NULL,
  instrument   text NOT NULL,   -- SPOT / CE / PE
  strike       int,
  expiry_date  date,
  ltp          numeric NOT NULL,
  volume       bigint,
  oi           bigint,
  bid          numeric,
  ask          numeric
);
CREATE INDEX idx_atm_ticks_symbol_ts ON atm_option_ticks (symbol, ts DESC);
```

#### TOTP / Token Impact

No change. WebSocket authenticates with the same daily Dhan token.
Token refresh: existing cron at 08:15 IST (Local) + 08:35 IST (AWS pull) unchanged.
One WebSocket connection per session — no per-call token overhead.

#### Benefits vs Current Architecture

| Metric | Current (REST) | With WebSocket |
|---|---|---|
| Data freshness | 5-min snapshots | Real-time ticks |
| Spot update | 5-min (capture_spot_1m) | Every tick |
| Premium at signal time | Estimated or 5-min stale | Live |
| ICT detector input | 1-min synthetic bars | Real 1-min bars from ticks |
| 429 rate limit risk | Yes | No |
| AWS dependency on Local | Full (all data comes from Local) | None |
| Local machine required | Yes (runner + data) | Dashboards only |

#### Dependencies

- ENH-48 Phase 4A stable (live trade data to validate signal quality)
- Phase 4B (ENH-49) ideally live before cutover (need live fills to validate)
- Estimated start: after 2-4 weeks of Phase 4A data

---

*ENH-51 added 2026-04-13 — WebSocket + AWS migration*


**History:** v7=PROPOSED | 2026-04-19=IN PROGRESS (51a COMPLETE)

---

### ENH-51a -- ws_feed_zerodha.py on AWS — NIFTY full chain

Sub-item of ENH-51 (WebSocket Feed + AWS Cloud Migration). See ENH-51 block for context.

### ENH-51b -- Dhan REST stays for SENSEX — no change

Sub-item of ENH-51 (WebSocket Feed + AWS Cloud Migration). See ENH-51 block for context.

### ENH-51c -- AWS runner reads from Zerodha ticks (NIFTY)

Sub-item of ENH-51 (WebSocket Feed + AWS Cloud Migration). See ENH-51 block for context.

### ENH-51d -- AWS primary, local dashboards-only

Sub-item of ENH-51 (WebSocket Feed + AWS Cloud Migration). See ENH-51 block for context.

### ENH-51e -- MeridianAlpha intraday WebSocket

Sub-item of ENH-51 (WebSocket Feed + AWS Cloud Migration). See ENH-51 block for context.

### ENH-51f -- Unified portfolio management layer

Sub-item of ENH-51 (WebSocket Feed + AWS Cloud Migration). See ENH-51 block for context.

### ENH-52: Dhan Expired Options 5-Year Backfill

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Added | 2026-04-14 |
| Gate | Phase 4B stable |

Use Dhan Data API expired options endpoint to extend hist_option_bars_1m back to 2021. Provides 1-min OHLCV + IV + OI for NIFTY/SENSEX expired contracts. Constraint: ATM-relative strikes (ATM±10 for indices). Requires mapping ATM-relative → absolute strike using hist_spot_bars_1m spot prices. 30-day chunks. Current dataset is 1 year (Apr 2025–Mar 2026). 5-year extension adds COVID recovery, rate cycle, and multiple volatility regime data.


**History:** v7=PROPOSED

---

### ENH-52b: S3 Warm Tier Archiver (was HIST-02)

| Field | Detail |
|---|---|
| Status | **DEFERRED — Phase 5** |
| Added | 2026-04-15 (moved from OI register HIST-02) |

LocalParquetArchiver stubbed at C:\GammaEnginePython\data\warm_tier\. S3ParquetArchiver pending AWS credentials and bucket setup. Not blocking any current pipeline. DuckDB backtest harness on S3 Parquet also deferred. Build after Phase 4C stable.


**History:** v7=DEFERRED — Phase 5 | 2026-04-19=DEFERRED (Phase 5)

---

### ENH-53: Remove breadth regime as hard gate

| Field | Detail |
|---|---|
| Status | **COMPLETE (PROMOTED)** — 2026-04-19 |
| Promoted | 2026-04-19 |
| Commits | 8f70822 (build, flag default off), e986cbb (flag default on) |
| Evidence | Experiment 25 (5m): WR spread = 1.0pp across BULLISH/BEARISH/NEUTRAL regimes. Pure noise. BEAR_OB on BULLISH days: 51.0% (better than BEARISH 45.0%). Gate directionally backwards. |
| Validation | 2026-04-19 historical replay on 2026-03-16/20/24/25: SENSEX 25/169 (14.8%) V4_OPENED rows, all BEARISH breadth + BULLISH momentum + SHORT_GAMMA. NIFTY 1/171 V4_OPENED (LONG_GAMMA-dominated window). 0 errors, 0 OTHER, trade_allowed-flip check empty. |
| Build | `build_trade_signal_local.py`: (1) new helper `infer_direction_bias_v4(momentum_direction)` replaces `infer_direction_bias(breadth, momentum)` under V4; (2) old +20 implicit alignment bonus skipped under V4; (3) post-action V4-only block adds +5 confidence when breadth aligns with action, 0 otherwise. |
| Flag | MERDIAN_SIGNAL_V4 — kept as hot-rollback escape hatch. Default "1". Override to "0" for V3 legacy. |
| Depends on | ENH-55 (implemented in same session) |


**History:** v7=COMPLETE (PROMOTED) — 2026-04-19 | 2026-04-19=COMPLETE (PROMOTED)

---

### ENH-54: HTF Sweep Reversal Trade Mode

| Field | Detail |
|---|---|
| Status | **REJECTED** — 2026-04-19 |
| Rejected | 2026-04-19 (closing this session; decided 2026-04-17/18 per V18H_v2) |
| Added | 2026-04-15 |
| Priority | Tier 2 — was post Phase 4B stable |
| Original gate | Experiment 17 (backtest) must validate edge before any build |
| Reason for rejection | Experiments 23 / 23b / 23c (2026-04-17/18 V18H_v2 session) tested sweep reversal across the full year. Baseline 17-19% WR. 23b HTF confluence filter: no lift. 23c quality filter: no lift. Hypothesis rejected. Discretionary trades remain possible (the 2026-04-17 live NIFTY BUY_CE sweep reversal was a manual call), but the pattern does not generalize into an automated signal. |
| Do not revisit without | New evidence and a distinct experimental setup; simple variants already tested. |
| Depends on | ENH-49 (Phase 4B live), hist_ict_htf_zones (breach-filtered, live) |

**Observation:**
The Apr 7-8 2026 tariff shock produced a textbook weekly JUDAS_BEAR — price swept below W BULL_OB at 71,948 (SENSEX) to ~71,500, grabbed sell-side liquidity, reversed sharply and rallied 6,600 points to 78,111 over 5 sessions. MERIDIAN's T+30m exit would have captured only the first 30 minutes of a multi-session expansion. Current-week options at DTE≤2 are inappropriate for multi-session holds due to theta acceleration.

**What changes:**

1. **Weekly sweep detection** — new logic in detect_ict_patterns_runner.py:
   - If today's session low < W BULL_OB zone_low AND session close > zone midpoint → flag WEEKLY_SWEEP_REVERSAL (bullish)
   - If today's session high > W BEAR_OB zone_high AND session close < zone midpoint → flag WEEKLY_SWEEP_REVERSAL (bearish)
   - Requires hist_ict_htf_zones (already live) for zone lookup

2. **DTE-aware option selection** — modify option selection in order placer:
   - DTE ≥ 4: current week expiry (current behaviour)
   - DTE < 4 OR WEEKLY_SWEEP_REVERSAL: next week expiry (DTE ~8-10)
   - Scrip master streaming already supports next-week lookup

3. **Zone-based exit** — replace T+30m for sweep reversal entries:
   - Primary exit: first opposing HTF zone (BEAR_OB/PDH above for longs)
   - Secondary exit: T+2 sessions if no zone reached
   - Hard stop: if price re-enters the sweep zone (reversal failed)

4. **Sizing** — TIER1 (highest conviction) for confirmed weekly sweeps

**Confirmation hierarchy (all preferred, minimum 2 of 4):**
1. Price closes back inside W BULL_OB/BEAR_OB (primary — required)
2. JUDAS_BEAR/BULL confirmed at T+15m intraday (secondary)
3. WCB transitioning BEARISH→TRANSITION or NEUTRAL→BULLISH (tertiary)
4. VIX declining intraday after sweep (context)

**Experiment 17 required before build:**
- Dataset: full year hist_spot_bars_1m + hist_ict_htf_zones
- Identify all sessions where price swept a W BULL_OB or BEAR_OB and closed back inside
- Score with next-week ATM CE/PE using hist_option_bars_1m
- Exit rules: first opposing HTF zone OR T+2 sessions
- Compare vs current T+30m same-week option
- Hypothesis: HTF sweep reversals with zone-based exit significantly outperform T+30m

**What we are NOT doing until Experiment 17 validates:**
- No code changes to detect_ict_patterns_runner.py
- No changes to option selection logic
- No changes to exit monitor
- No execution layer changes

**Expected edge (hypothesis only — unvalidated):**
The Apr 7-8 move suggests sweep reversals from W zones are high-conviction multi-session trades. If Experiment 17 confirms this across the full year, the edge could be substantially larger than standard ICT pattern trades (+58-107% validated in Experiments 2-16).

---

## v8 Appended 2026-04-19 -- V18H_v2 ENH + OI migration

V18H_v2 (2026-04-17/18) proposed ENH-43..47 and OI-11..15. These collided
with existing COMPLETE items in v7 and with the permanently-closed
OpenItems Register (closed 2026-04-15). Per new numbering convention
(Documentation Protocol v2): ENH IDs are monotonic in this register; no
new OI-* series may be created. V18H_v2 items are renumbered and OI
content is folded into the matching ENH entries below.

| V18H_v2 label | Canonical | Disposition |
|---|---|---|
| ENH-43 + OI-11 | **ENH-53** | folded; OI-11 content is ENH-53 Build field |
| ENH-44 + OI-12 | **ENH-55** | folded; OI-12 content is ENH-55 Build field |
| ENH-45 + OI-15 | **ENH-56** | folded; OI-15 content is ENH-56 Monitoring field |
| ENH-46 | **ENH-57** | COMPLETE record only |
| ENH-47 | **ENH-58** | COMPLETE record only |
| OI-13 | **ENH-59** | promoted to full ENH (patch script syntax rule) |
| OI-14 | (none) | session task, tracked in session_log only |

Errata: `docs/appendices/V18H_v2_RENUMBERING_NOTE.md`. V18H_v2.docx is
NOT modified.


**History:** v7=REJECTED — 2026-04-19 | 2026-04-19=REJECTED

---

### ENH-55: Momentum opposition hard block

| Field | Detail |
|---|---|
| Status | **COMPLETE (PROMOTED, ENV-DISABLED 2026-05-10 Session 26)** — original promotion 2026-04-19; runtime disabled by env flag default OFF Session 26 after 24-day production data falsified Exp 20 hypothesis. Code paths preserved; reversible via `MERDIAN_ENH55_ENABLED=1` in `.env`. |
| Promoted | 2026-04-19 |
| Disabled (runtime) | 2026-05-10 Session 26 commit `5b94c78` |
| Commits | 8f70822 (build, flag default off), e986cbb (flag default on), `5b94c78` (env-flag wrap, default OFF Session 26) |
| Original evidence (Exp 20, 5m-batch `hist_pattern_signals`) | ALIGNED 60.9% WR (N=2,138) vs OPPOSED 38.3% WR (N=2,275). Lift +22.6pp. Consistent across BEAR_OB (63.1/40.4), BULL_OB (59.3/35.9), BULL_FVG (58.6/36.9). |
| Definition | BUY_PE + ret_session < -0.05% = ALIGNED. BUY_CE + ret_session > +0.05% = ALIGNED. \|ret_session\| < 0.05% = NEUTRAL (allow). Mismatch = OPPOSED → block. |
| Validation (original) | 2026-04-19 historical replay on 2026-03-16/20/24/25: V4_BLOCKED = 0 on both symbols. SQL audit of 60-day history: 0 rows where momentum_regime field explicitly opposes ret_session. Opposition block in place as safety rail with no practical fire cases in historical data. Aligned +10 bonus fires on V4_OPENED and aligned-SAME paths. |
| Build | `build_trade_signal_local.py`: (1) if `ENH55_ENABLED and abs(ret_session) > 0.0005` and action opposes sign of ret_session → action=DO_NOTHING, trade_allowed=False, direction_bias=NEUTRAL; (2) else if aligned → +10 confidence; (3) re-clamp confidence to [0, 100]. **`ENH55_ENABLED` env-flag gate added Session 26.** Both opposition block AND alignment +10 bonus are gated together (same evidence base — symmetric claims falsified together). |
| Flag (original) | MERDIAN_SIGNAL_V4 — shared with ENH-53. Default "1". |
| Flag (Session 26) | `MERDIAN_ENH55_ENABLED` — independent of MERDIAN_SIGNAL_V4. Default "0" (OFF). Set to "1" to re-enable. ENH-53 breadth modifier remains active under MERDIAN_SIGNAL_V4 unaffected. |
| Depends on | TD-101 ret_session writer fix (commit `3cb84e2`) — unambiguously correct, kept active. ENH-55 runtime disablement is orthogonal to writer correctness. |

**ENV-DISABLED rationale (Session 26):**

TD-101 ret_session writer bug fix (commit `3cb84e2`) restored `momentum_snapshots.ret_session` population after 3+ trading weeks of NULL values (2026-04-17 → 2026-05-10, ~5,000 signals, OI-18 class anti-pattern in `get_session_open_spot()` unbounded query). Because ENH-55's inner condition gates on `ret_session is not None and abs(ret_session) > 0.0005`, the gate had been a silent no-op for the entire window. Once the writer fix surfaced, retrospective audit on the silent-failure period partitioned actionable signals (action ∈ {BUY_CE, BUY_PE} ∧ `trade_allowed=TRUE`) into ENH-55-decision buckets:

| Bucket | N | Wins | Losses | T+30m spot-side WR |
|---|---|---|---|---|
| WOULD_HAVE_BLOCKED (opposed) | 44 | 35 | 9 | **79.5%** |
| WOULD_HAVE_ALIGNED_BONUS | 35 | 19 | 16 | 54.3% |
| NEUTRAL_BAND (`abs(ret_session) ≤ 0.0005`) | 1 | 0 | 1 | 0.0% |

Decomposition: All 44 OPPOSED-but-winning trades are BUY_PE in up-sessions; 43/44 have `ict_pattern=NONE` — pure momentum-driven signals where 15m/30m turn down despite session running up. Signature: intraday-rollover-of-up-session-strength = exhaustion / mean-reversion edge. Zero ENH-76/77/78 PO3-confirmed contributions.

Production data on the live cohort over 24 trading days **directionally falsifies the Exp 20 gate hypothesis**: opposed bucket outperforms aligned bucket. Sign of the lift is opposite to Exp 20's claim; magnitude (gap of 25pp between WOULD_BLOCK 79.5% and WOULD_ALIGN 54.3%) clears the §D.8.3 prospective-parity flag-drift criterion (>15pp). The 5m-batch evidence base (`hist_pattern_signals`) does not survive translation to the live signal cohort under current selection logic (post-DTE, post-power-hour, post-ENH-76/77/78 filters).

Operator decision: keep TD-101 fix (writer bug unambiguously correct, orthogonal to gating decision) + disable ENH-55 by env flag (the calibration question). Reversibility preserved for re-validation when proper option-P&L outcome metric is available + cohort-matched re-derivation completes. Filed as Assumption Register §D.9 (5 rows D.9.1–D.9.5 + 4 open follow-ups + ADR-009 first-case-study material).

**Re-enablement conditions (S27+):**

1. **Proper option-P&L outcome metric** replacing spot-direction T+30m proxy. The 79.5% WR figure is on spot-side proxy; option premium WR may differ but magnitude of disagreement is too large to attribute to proxy-noise alone.
2. **Cohort-matched re-derivation** on the live signal cohort (post-DTE, post-power-hour, post-ENH-76/77/78 filters), not 5m-batch `hist_pattern_signals`. Per §D.9.3, cohort-translation hypothesis is REFUTED.
3. **Re-derived alignment threshold.** Current threshold `abs(ret_session) > 0.0005` (0.05%) was Exp 20-derived; new threshold needed if direction of relationship is preserved (e.g., aligned-block / opposed-allow inversion of original gate).
4. **Walk-forward validation** per §D.8 graduated-strictness holdout (N≥60 → 67/33 split, 10pp tolerance) — Session 26 cohort is N=44 across both buckets, below the 67/33 formal-split threshold; falls into 30≤N<60 bucket → 75/25 split, 15pp tolerance.

Until conditions met: `MERDIAN_ENH55_ENABLED` stays "0" (default OFF). Status remains COMPLETE (PROMOTED, ENV-DISABLED) — code is in production, gate is dormant.

**History:** v7=COMPLETE (PROMOTED) — 2026-04-19 | 2026-04-19=COMPLETE (PROMOTED) | **Session 26 (2026-05-10)=COMPLETE (PROMOTED, ENV-DISABLED) — runtime disabled by env flag default OFF after 24-day production data (N=44 OPPOSED at 79.5% WR vs Exp 20's 38.3% claim) directionally falsified Exp 20 hypothesis (commit `5b94c78`); reversible via `MERDIAN_ENH55_ENABLED=1`; filed as Assumption Register §D.9**

---

### ENH-56: Premium sweep detector (monitor phase)

| Field | Detail |
|---|---|
| Status | **PROPOSED -- MONITOR ONLY, DO NOT BUILD** (was V18H_v2 ENH-45) |
| Added | 2026-04-18 |
| Priority | MEDIUM |
| Evidence | Experiment 27b: PE sweep 0.2-1.0% = 64.5% WR (N=107). Size boundary is critical: large sweeps (>3%) = 49.1% (coin flip); small (<1%) = 64.5%. Momentum-independent (aligned vs opposed: 56.4% vs 57.5% -- no difference). |
| Key insight | Premium sweeps behave differently from spot ICT patterns -- momentum-independent. A separate signal class. |
| Monitoring (was OI-15) | Log live morning PE/CE sweeps <1% from hist_atm_option_bars_5m. Target: 50 live occurrences. Review threshold: build if 60%+ WR sustained. |
| Build gate | 50 live occurrences + 60%+ WR. Not before. |


**History:** v7=PROPOSED -- MONITOR ONLY, DO NOT BUILD (was V18H_v2 ENH-45) | 2026-04-19=PROPOSED (MONITOR ONLY)

---

### ENH-57: MTF OHLCV infrastructure

| Field | Detail |
|---|---|
| Status | **COMPLETE** (was V18H_v2 ENH-46) |
| Completed | 2026-04-17 |
| Tables | hist_spot_bars_5m (41,248 rows), hist_spot_bars_15m (14,072), hist_atm_option_bars_5m (27,082 with pre-computed wick metrics), hist_atm_option_bars_15m (9,601) |
| Scripts | build_spot_bars_mtf.py, build_atm_option_bars_mtf.py, fix_atm_option_build.py, fix_expiry_lookup.py |
| Runtime | ~50 minutes total for full year backfill |
| Key decision | 1m bars are execution-granularity only. All ICT pattern detection uses 5m bars going forward. Evidence: Experiment 23 sweep detection found 0 events on 1m vs 52 on 5m. |


**History:** v7=COMPLETE (was V18H_v2 ENH-46) | 2026-04-19=COMPLETE

---

### ENH-58: hist_pattern_signals table

| Field | Detail |
|---|---|
| Status | **COMPLETE** (was V18H_v2 ENH-47) |
| Completed | 2026-04-17 |
| Table | hist_pattern_signals (6,318 rows, source=backfill_5m) |
| Script | build_hist_pattern_signals_5m.py |
| Key outcome | 52 sweep reversals detected on 5m vs 0 on 1m -- validates timeframe architectural decision. |
| Downstream impact | All future experiments run in <2 minutes vs hours. Experiment 20 ran in 90s vs prior 3.5h baseline (Exp 18 OI wall rebuild). |


**History:** v7=COMPLETE (was V18H_v2 ENH-47) | 2026-04-19=COMPLETE

---

### ENH-59: Patch script syntax validation rule

| Field | Detail |
|---|---|
| Status | **COMPLETE** — 2026-04-19 |
| Completed | 2026-04-19 |
| Added | 2026-04-17 |
| Priority | MEDIUM |
| Trigger | force_wire_breadth.py (2026-04-16 session) inserted a code block at wrong indent depth in run_option_snapshot_intraday_runner.py. Script exited cleanly at market close; IndentationError only surfaced at next session restart, would have disabled the entire pipeline. |
| Rule | Every `fix_*.py` / `patch_*.py` / `update_*.py` script MUST call `ast.parse(patched_text)` on the in-memory result before writing the target file. If SyntaxError: print error to stderr and `sys.exit(non-zero)`. Script must also validate its own AST on startup. |
| Resolution | Added to MERDIAN_Change_Protocol_v1.md as STEP 1.6 (Patch Script Syntax Gate). Enforced for all patch scripts from 2026-04-19 forward. |
| Reference implementations | fix_enh6061.py, update_registers_enh5355.py, fix_runner_indent.py, fix_atm_option_build.py, fix_expiry_lookup.py. |


**History:** v7=COMPLETE — 2026-04-19 | 2026-04-19=COMPLETE

---

### ENH-60: UnboundLocalError in build_trade_signal_local flow-modifier block

| Field | Detail |
|---|---|
| Status | **OPEN** |
| Opened | 2026-04-19 |
| Priority | MEDIUM |
| Origin | Pre-existing latent bug in `build_trade_signal_local.py`. Exposed during ENH-53/55 backtest — fired on ~0.3% of rows (1/313 NIFTY, varies on SENSEX). Not introduced by V4. |
| Symptom | `UnboundLocalError: cannot access local variable 'action' where it is not associated with a value` — raised in the options-flow confidence-modifier block when pcr_regime/skew_regime/flow_regime is populated AND gamma_regime is not LONG_GAMMA/NO_FLIP. `action` is referenced there before it is assigned in the action-decision block below. |
| Fix | Pre-initialise `action = "DO_NOTHING"` at the top of `build_signal()`, before the gamma-treatment block. Single-line change. Safe default. Track A, not BREAKING. |
| Impact if deferred | Rare signal build failures during live cycles. At ~0.3% error rate: ~1-3 signal drops per trading day. Affected rows never write to signal_snapshots. |
| Build when | Next session — trivial fix |


**History:** v7=OPEN | 2026-04-19=COMPLETE

---

### ENH-61: V3 trade_allowed=True unconditional reset at DTE block

| Field | Detail |
|---|---|
| Status | **OPEN** |
| Opened | 2026-04-19 |
| Priority | LOW |
| Origin | V3 legacy behaviour preserved bit-identical through ENH-53/55 promotion. In `build_signal()`, DTE block sets `trade_allowed = True` unconditionally, overriding the `False` set by LONG_GAMMA/NO_FLIP gamma gate. |
| Symptom | On LONG_GAMMA / NO_FLIP gated rows, `signal_snapshots.trade_allowed` is written as `True` even though `action = DO_NOTHING`. Cosmetically wrong; no trading impact since `action` gates downstream execution. |
| Fix | Initialise `trade_allowed = True` once at function top, then only ever transition it to `False` downward. Remove the unconditional `trade_allowed = True` inside the DTE block. |
| Impact if deferred | None on execution (action is the effective gate). Pollutes signal_snapshots analytics — any filter on `trade_allowed=True` will include gate-blocked DO_NOTHING rows. |
| Build when | Bundle with ENH-60 or next time touching build_trade_signal_local.py |


**History:** v7=OPEN | 2026-04-19=COMPLETE

---

### ENH-62: Shadow runner dead since 2026-04-15

| Field | Detail |
|---|---|
| Status | **OPEN** |
| Opened | 2026-04-19 |
| Priority | MEDIUM |
| Origin | AWS shadow runner last heartbeat 2026-04-15 (per session resume header). Unrelated to ENH-53/55 but blocks the "5 shadow sessions" validation pattern. Historical replay substituted for this session. |
| Symptom | AWS preflight FAILED state; no shadow signal_snapshots rows emitted since 2026-04-15. |
| Fix | Diagnose shadow runner process status on AWS (systemd / supervisor logs), restart if crashed, investigate crash cause if recurring. |
| Impact if deferred | Next build that wants shadow validation must fall back to historical replay (acceptable, proven this session) or live canary (riskier). No immediate blocker. |
| Build when | Before next shadow-required validation, or opportunistically. |

---


**History:** v7=OPEN | 2026-04-19=COMPLETE

---

### ENH-63: IV-scaled lot sizing multiplier

| Field | Detail |
|---|---|
| Status | **REJECTED** -- 2026-04-19 |
| Rejection rationale | `compute_kelly_lots()` in `merdian_utils.py` (ENH-38v2, 2026-04-13) already applies IV scaling via `estimate_lot_cost(spot, atm_iv_pct, dte_days)`. Higher IV -> higher per-lot premium estimate -> fewer lots. Proposed layered multiplier would double-count IV. Today's commit `b2e8078` was a silent-bug repair (duplicate V1 block clobbering V2 output for 6 days) -- filed separately as ENH-65. |
| Added | 2026-04-19 |
| Priority | HIGH — direct execution-layer edge |
| Evidence | Experiment 5 (full year options P&L): BEAR_OB\|HIGH_IV +174.6% exp 86% WR (N=22) vs BEAR_OB\|MED_IV +84.8% exp 100% WR (N=11). BULL_FVG\|LOW_IV -14.3% exp 0% WR (N=23). BULL_OB\|HIGH +67.3% vs BULL_OB\|MED +49.3%. HIGH_IV environments carry MORE edge, not less. |
| Prior context | VIX>20 binary gate was removed (build_trade_signal_local.py line annotation "ENH-35 + Experiment 5"). Intended replacement — IV-scaled lot sizing — is documented in Signal Rule Book v1.1 and session_log R-01 but never built. |
| Build | New helper in `merdian_utils.py`: `iv_size_multiplier(atm_iv: float, pattern: str) -> float`. Returns: atm_iv < 12 → 0.5; 12 ≤ atm_iv < 18 → 1.0; atm_iv ≥ 18 → 1.5. Exception: pattern == 'JUDAS_BULL' → always 1.0 (HIGH_IV degrades Judas edge per Exp 5). Apply in `detect_ict_patterns_runner.py` where `ict_lots_t1/t2/t3` are computed: multiply Kelly lot output by `iv_size_multiplier` then floor to int, min 1. |
| Schema change | None. atm_iv already in market_state_snapshots.volatility_features and signal_snapshots. |
| Flag gate | New env var `MERDIAN_IV_SIZING_V1` (default "0"). Flip to "1" after historical replay validates no regression in ict_zones.ict_lots_* distribution. |
| Validation | Historical replay against ict_zones rows written in last 4 weeks. Compare pre-/post-multiplier lot counts. Expected: 40-50% rows get 1.5× boost (HIGH_IV weeks), 10-15% get 0.5× reduction (LOW_IV periods — rare in current dataset). |
| Risk | If atm_iv is null or zero-ish, multiplier must default to 1.0 (no change). Guard in helper. |
| Depends on | ENH-38 (Kelly tiered sizing — live). |
| Blocks | Live promotion of Candidate A in session 2026-04-19 research handoff. |


**History:** v7=REJECTED -- 2026-04-19 | 2026-04-19=REJECTED

---

### ENH-64: Pre-pattern sequence features + afternoon skip + FVG low-IV downgrade

| Field | Detail |
|---|---|
| Status | **COMPLETE** — 2026-04-19 |
| Completed | 2026-04-19 (commit 3362b8f, code); sub-rule 1 pre-existing |
| Sub-rule 1 | COMPLETE — compute_sequence_features + assign_tier already live in detect_ict_patterns.py before this session. |
| Sub-rule 2 | COMPLETE — BEAR_OB AFTNOON -> SKIP (commit 3362b8f). |
| Sub-rule 3 | COMPLETE — BULL_FVG + atm_iv < LOW_IV_THRESHOLD -> SKIP (commit 3362b8f). Register said TIER3 downgrade; adjusted to SKIP at build time (tier vocabulary is TIER1/TIER2/SKIP; 0% WR N=23 warrants hard skip). |
| Added | 2026-04-19 |
| Priority | MEDIUM-HIGH — tier classifier becomes evidence-driven |
| Scope | Three composable refinements to the ICT tier-classification pipeline. Bundled because all feed `ict_zones.ict_tier` / `ict_size_mult` in `detect_ict_patterns_runner.py`. |
| Sub-rule 1 — Sequence features | Add 3-bar lookback computation in detector. New fields in ict_zones: `seq_mom_yes` (2+ counter-direction bars before OB), `seq_imp_wek` (cumulative preceding impulse < 0.3%), `seq_no_sweep` (no liquidity grab in prior 5 bars). |
| Sub-rule 1 — Evidence | Exp 8: BEAR_OB\|NO_SWEEP\|MOM_YES\|IMP_WEK = +298% exp 100% WR (N=6). BEAR_OB\|MOM_YES alone +187% (N=10) vs MOM_NO +59% (N=19). BEAR_OB\|IMP_WEK +132% (N=23) vs IMP_STR -7.4% (N=6). Momentum alignment is the single strongest filter for BEAR_OB (+83.6pp lift). |
| Sub-rule 1 — Tier promotion | If pattern ∈ {BEAR_OB, BULL_OB} AND seq_mom_yes AND seq_imp_wek AND seq_no_sweep → promote to TIER1 regardless of MTF context. If any single sub-feature missing → default MTF tier logic. |
| Sub-rule 1 — Inversion | BULL_FVG: MOM_NO better than MOM_YES (+30% vs +9%). For FVG patterns, INVERT momentum filter. Flag `seq_mom_inverted = True` for FVG. |
| Sub-rule 2 — BEAR_OB afternoon skip | If pattern == BEAR_OB AND detect_ts IST hour ∈ [13, 14] → `ict_tier = SKIP`, `ict_size_mult = 0`. Evidence: BEAR_OB\|AFTERNOON (13:00-14:30) -24.7% exp 17% WR. Signal Rule Book v1.1 Rule 1 (NEW). |
| Sub-rule 3 — BULL_FVG low-IV downgrade | If pattern == BULL_FVG AND atm_iv < 12 → force `ict_tier = TIER3` (min sizing). Evidence: BULL_FVG\|LOW 0% WR N=23, -14.3% exp. Compose with ENH-63 multiplier (0.5× TIER3 → effectively minimum viable lot). |
| Schema change | ict_zones +3 nullable columns: seq_mom_yes BOOLEAN, seq_imp_wek BOOLEAN, seq_no_sweep BOOLEAN. Backfill NULL for historical rows — only forward-applied. |
| Flag gate | New env var `MERDIAN_SEQ_TIER_V1` (default "0"). |
| Validation | Historical replay against hist_pattern_signals.signal_v4 = true rows. Compare tier distribution pre-/post-change. Expected: 5-10% of BEAR_OB/BULL_OB rows promote to TIER1 (+300% sizing). 100% of afternoon BEAR_OB rows get SKIP (was TIER3 min). BULL_FVG LOW_IV rows — sparse in live data, cosmetic for now. |
| Depends on | ENH-37 (ICT detector — live), ENH-38 (Kelly sizing — live). |
| Could unblock | Refined Signal Rule Book v2.0 once this and ENH-63 ship. |


**History:** v7=COMPLETE — 2026-04-19 | 2026-04-19=COMPLETE

---

### ENH-65: Remove duplicate Kelly-write block + cache expiry index

| Field | Detail |
|---|---|
| Status | **COMPLETE** -- 2026-04-19 |
| Completed | 2026-04-19 (commit `b2e8078`) |
| Priority | HIGH -- silent bug in production signal path |
| Discovery | Session 2026-04-19 investigation of ENH-63 scope. `detect_ict_patterns_runner.py` (436 lines) contained two Kelly-write blocks back-to-back. V2 block (ENH-38v2, commit `c78b6ea` 2026-04-13): IV-aware, calls `compute_kelly_lots(capital, tier, symbol, spot, atm_iv_pct, dte_days)`. V1 block (ENH-38, commit `26c5e72` 2026-04-11): IV-blind, calls `compute_kelly_lots(capital, tier)` positional -- triggers `CAPITAL_PER_LOT=100000` fallback. Both executed each cycle; V1 ran second and overwrote V2's lot counts. IV-scaled sizing had been dead code for 6 days. |
| Root cause | Commit `c78b6ea` (2026-04-13 session) added the V2 block by prepending without deleting V1. Dual-block layout went unnoticed because both executed without error -- result always round-number lots from V1's `CAPITAL_PER_LOT` fallback. |
| Secondary finding | V2 block called `build_expiry_index_simple(sb, inst_id)` every 5-min cycle. That helper issues 12 paginated Supabase queries per call. Runtime impact: ~1,728 queries/day/symbol for a near-static dataset (expiry calendar changes weekly, not every 5 minutes). |
| Build | Single patch `fix_enh63.py` applied to `detect_ict_patterns_runner.py`: (1) delete 85-line duplicate region (2nd Session-start block through V1 end marker); (2) add `_EXPIRY_INDEX_CACHE: dict = {}` at module scope; (3) wrap `build_expiry_index_simple` call with cache lookup keyed by `inst_id`. |
| File delta | 436 -> 370 lines (-75), 18,361 -> 15,262 bytes (-3,099). |
| Schema change | None. |
| Flag gate | None -- straight bug fix, not a toggleable feature. |
| Validation | Pre-commit: `ast.parse()` on patched file passes. Post-commit structural: 1 Session-start block (was 2), 1 V2 end marker, 0 V1 Kelly header, 3 `_EXPIRY_INDEX_CACHE` references (decl + get + set). Runtime verification: Monday 2026-04-21 09:15+ IST -- confirm `ict_zones.ict_lots_t1/t2/t3` values vary with `atm_iv_at_detection` across cycles (was constant under V1 fallback). |
| Environment | Local only. AWS shadow runner has been FAILED since 2026-04-15 -- not DEGRADED gate because AWS never ran this file in the affected window. AWS `git pull` needed before AWS shadow recovery. |
| Depends on | None. |
| Supersedes | ENH-63 (REJECTED -- the IV-scaled multiplier it proposed would have double-counted IV given ENH-38v2's existing IV-aware cost model). |

---

*End of v8 section.*


**History:** v7=COMPLETE -- 2026-04-19 | 2026-04-19=COMPLETE

---


### ENH-66: Trading calendar auto-insert must populate open_time/close_time

| Field | Detail |
|---|---|
| Status | **COMPLETE** |
| Completed | 2026-04-20 |
| Commit | `8f83859` |
| Priority | HIGHEST — root cause of 2026-04-20 3-hour outage |
| Area | ENV / Operations |
| Session | 1 of re-engineering programme |

**Context.** 2026-04-20 09:15 IST — seven production scripts silently exited "Market holiday" despite it being a trading day. Root cause: V18G holiday-gate logic treats `open_time IS NULL` as "market closed." The `trading_calendar` row auto-inserted by `merdian_start.py` only carried `{trade_date, is_open=True}` — leaving `open_time` and `close_time` NULL. Scripts interpreted the missing times as a holiday signal and exited cleanly with code 0. Windows Task Scheduler, supervisor, and dashboard all showed green. Pipeline bled out from 09:15 until 11:39 IST when the row was patched live via direct Supabase PATCH.

**Fix.** `ensure_calendar_row()` in `merdian_start.py` patched at two points: (1) INSERT path for new weekday rows — include `open_time='09:15:00'` and `close_time='15:30:00'` in the payload when `is_open=True`; (2) Existing-row branch — if `open_time` or `close_time` is NULL on an `is_open=True` row, PATCH the missing columns before returning success (covers any pre-existing bad rows on subsequent runs). Single authoritative source. Seven downstream gate-reading scripts (`capture_spot_1m.py`, `capture_market_spot_snapshot_local.py`, `compute_iv_context_local.py`, `build_market_spot_session_markers.py`, `ingest_breadth_intraday_local.py`, `run_equity_eod_until_done.py`, `merdian_start.py` itself) left unchanged — their gate logic is correct; they were receiving incomplete data. Also strips a pre-existing UTF-8 BOM from `merdian_start.py` that had been silently blocking `ast.parse()`.

**Validation (live against Supabase).**
- DELETE today's calendar row → `ensure_calendar_row()` re-creates it with both times populated.
- `capture_spot_1m.py` writes NIFTY + SENSEX rows instead of "Market holiday exiting".
- Regression check: `is_open=False` → script correctly exits as holiday (gate logic intact).
- Backfill branch fired on stack restart at 19:44 IST (msg `open_time/close_time backfilled (ENH-66)`).

**History:** 2026-04-20=COMPLETE

---


### ENH-67: latest_market_breadth_intraday is a VIEW — dashboard shows stale counter

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Added | 2026-04-20 |
| Priority | MEDIUM (cosmetic — signal engine uses `wcb_regime` which is correct) |
| Area | DASHBOARD |
| Was tracked as | C-08 in permanently-closed OpenItems Register |
| Targets | Session 6 of programme |

**Context.** Dashboard card "Market Breadth — NSE Universe" shows `▲ 1,265 ADV ▼ 54 DEC BULLISH` for multiple hours on 2026-04-20 despite VRD Nation advance-decline chart and WCB weighted aggregate both showing BEARISH. Diagnosis: `latest_market_breadth_intraday` is a PostgreSQL VIEW, not a TABLE. `ingest_breadth_intraday_local.py` upserts appear to fail silently. The view returns whatever was last successfully written elsewhere (stale pre-market seeded row).

**Proposed fix options.**
- A. Convert view → table; migrate ingest writes to match.
- B. Repoint `ingest_breadth_intraday_local.py` to write to a new proper table; leave view for legacy consumers.
- C. Dashboard reads `wcb_regime` rollup instead of `latest_market_breadth_intraday` universe counter.

Recommend B + C. Not fixing immediately because signal engine already uses `wcb_regime` for gating decisions (per ENH-53 breadth removal from hard gate), so the inversion is display-only and did not contribute to today's outage.

**History:** 2026-04-20=PROPOSED

---


### ENH-68: Runner re-reads .env per cycle (tactical stopgap)

| Field | Detail |
|---|---|
| Status | **COMPLETE (tactical)** — strategic replacement at ENH-74 |
| Completed | 2026-04-20 |
| Commit | `b195499` |
| Priority | HIGH — root cause of 2026-04-20 60-minute outage from 11:26 to 12:26 IST |
| Area | SIGNAL / Runner |
| Session | 1 of re-engineering programme |

**Context.** Runner process started at 09:15:34 loads `.env` once at startup via `load_dotenv()`. When `refresh_dhan_token.py` rewrote `.env` at 11:00 IST, the runner continued using its stale in-memory `DHAN_API_TOKEN`. Every subsequent cycle's option-chain ingest failed Dhan 401, which the V18A-02 circuit-breaker correctly halted. Only `merdian_stop.py` + `merdian_start.py` picked up the new token. 60 minutes of cycles lost.

**Fix (tactical, Option B of four considered).** Add guarded `load_dotenv(override=True, dotenv_path=BASE_DIR / ".env")` call at top of `run_full_cycle()` in `run_option_snapshot_intraday_runner.py`. One reload per 5-minute cycle. Log line `ENH-68: .env reloaded for this cycle (override=True)` written every cycle for audit trail. Graceful degradation with `_load_dotenv = None` if python-dotenv unavailable.

**Options considered and rejected.**
- A (flag file): adds coordination surface between two scripts; Windows file-race risk; rejected.
- C (per-use helper `get_dhan_token_live()`): fixes token instance, not class of bug; rejected.
- D (proper fix — `core/live_config.py`): 1-day refactor touching 50-80 call sites. Worth doing properly; separated as ENH-74 (Session 5).

**Validation.**
- 6 ENH-68 markers at expected line numbers (import at line 16, reload block lines 495-509).
- `ast.parse()` OK, module import OK, python-dotenv available.
- Stack restarted at 19:44 IST — runner picks up patched code.
- Live validation awaits Tuesday 09:15 IST: expect `ENH-68: .env reloaded` log line on every cycle. Any .env rotation (token, flags, caps, credentials) picked up within ≤5 minutes with no runner restart.

**Strategic replacement.** ENH-74 (Session 5) introduces `core/live_config.py` with 30s TTL-cached accessors. When that lands, this patch is removed.

**History:** 2026-04-20=COMPLETE (tactical)

---


### ENH-69: Supervisor staleness threshold shorter than cycle duration

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Added | 2026-04-20 |
| Priority | LOW — cosmetic, runner survives, children exit cleanly |
| Area | OPS / Supervisor |
| Targets | Session 6 of programme |

**Context.** Supervisor health check runs every 60s; observed cycle duration 146.6s (logged `CYCLE END — duration=146.6s`). When the runner's work extends past supervisor's heartbeat-age threshold, supervisor considers runner dead and spawns a replacement. The new process detects the real runner holds the lock and exits cleanly with `Another runner appears active (pid=..., stale=False, heartbeat_age=...). Exiting.` Pattern fills `pm_supervisor.log` with "Runner not healthy: Runner lock missing pid" every minute despite runner being perfectly alive.

**Proposed fix options.**
1. Widen supervisor heartbeat threshold to `max(180s, 2 × longest_observed_cycle_duration)`.
2. Richer liveness signal (process running AND lock file present AND lock mtime within N seconds), not heartbeat_age alone.
3. Runner writes more frequent heartbeats during long steps (every 15s during ingest, per-child-process finish).

Recommend option 3 — aligns with per-step visibility that `script_execution_log` (ENH-71) already provides.

**Depends on:** ENH-71.

**History:** 2026-04-20=PROPOSED

---


### ENH-70: Preflight is theater — rewrite as dry-run contract enforcement

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Added | 2026-04-20 |
| Priority | HIGH — allowed today's bugs to ship undetected |
| Area | OPS / Preflight |
| Targets | Session 4 of programme |

**Context.** Preflight PASSED at 08:53 IST on 2026-04-20 while the holiday-gate bug was already latent in `trading_calendar` and about to break 7 production scripts. Preflight checks: Python imports succeed, Supabase REST responds, Dhan IDX_I returns one probe, file presence on disk. None of these caught a script that silently exits 0 on a trading day.

**Proposed fix (Session 4).** Add `--dry-run` flag to each critical script. Invoked with dry-run, script writes to a shadow schema (`_preflight_market_spot_snapshots`, etc.) with 1-hour TTL, but still exercises all gate logic, all API calls, all decision paths. `ExecutionLog` (ENH-71) records the invocation with `exit_reason='DRY_RUN'` and computes `contract_met` against actual writes to shadow tables. Preflight stage:

1. Generates one `invocation_id` per script.
2. Spawns `python <script> --dry-run --invocation-id <uuid>` per script.
3. Polls `script_execution_log` for the matching `invocation_id`.
4. FAILs preflight if `contract_met=FALSE` for any critical script.

Today's bug replayed under new preflight: `capture_spot_1m.py --dry-run` would hit the holiday gate, return `exit_reason='HOLIDAY_GATE'` with `contract_met=False` (expected writes declared but not delivered), and fail preflight with the explicit reason. 08:53 IST crash, not 09:15 IST silent outage.

**Depends on:** ENH-71 + ENH-72.

**History:** 2026-04-20=PROPOSED

---


### ENH-71: Write-contract layer (foundation)

| Field | Detail |
|---|---|
| Status | **COMPLETE** (layer + reference implementation); propagation at ENH-72 |
| Completed | 2026-04-20 |
| Commit | `260c7d0` |
| Priority | FOUNDATIONAL — unblocks ENH-70, ENH-72, ENH-73 |
| Area | OPS / Observability |
| Session | 2 of re-engineering programme |

**Context.** Today's 3-hour silent outage was possible because MERIDIAN has no write-contract enforcement. Scripts declare success by exit code 0; nothing verifies they wrote the rows they were supposed to. "Script succeeded" and "script did nothing and claimed success" are indistinguishable to every observer — dashboard, supervisor, Task Scheduler, alert daemon.

**What shipped.**

1. **Table** `public.script_execution_log` with closed-set `exit_reason` CHECK constraint. Columns: `id`, `script_name`, `invocation_id` (unique), `host`, `symbol`, `trade_date`, `started_at`, `finished_at`, `duration_ms`, `exit_code`, `exit_reason`, `contract_met`, `expected_writes jsonb`, `actual_writes jsonb`, `notes`, `error_message`, `git_sha`. Valid `exit_reason` values: `SUCCESS`, `HOLIDAY_GATE`, `OFF_HOURS`, `TOKEN_EXPIRED`, `DATA_ERROR`, `SKIPPED_NO_INPUT`, `DEPENDENCY_MISSING`, `CRASH`, `TIMEOUT`, `RUNNING`, `DRY_RUN`. Adding a new value requires explicit migration. Partial indexes on `contract_met=false` and `exit_reason <> 'SUCCESS'` keep them tiny at scale.

2. **View** `public.v_script_execution_health_30m` for dashboard/alert consumption. Per-script rollup: `invocations`, `successful`, `failed`, `in_flight`, `success_pct`, `last_run`, `last_exit_reason` over last 30 min.

3. **Helper class** `core.execution_log.ExecutionLog`. API: `record_write(table, n)`, `exit_with_reason(reason, exit_code, notes, error_message)`, `complete(notes)`. Opening row INSERTed at construction (`exit_reason='RUNNING'`, `contract_met=NULL`). `complete()` / `exit_with_reason()` PATCH with final fields and compute `contract_met`. `atexit` hook catches unhandled crashes and writes `exit_reason='CRASH'` with captured traceback. Invalid exit_reasons coerced to CRASH with error_message — developer bugs become visible, not suppressed. Best-effort Supabase writes (warn to stderr on failure); ExecutionLog must never break the calling script.

4. **Reference implementation:** `capture_spot_1m.py` converted. Declares `expected_writes={market_spot_snapshots: 2, hist_spot_bars_1m: 2}`. Env-var check → `DEPENDENCY_MISSING`. Holiday gate → `HOLIDAY_GATE` (today's silent exit now loud; `contract_met=False` because writes expected but not delivered). Dhan fetch exception classified as `TOKEN_EXPIRED` (401/auth hints) or `DATA_ERROR`. `record_write()` after each successful INSERT/UPSERT. Final return via `log.complete()`.

**Validation (live against Supabase, 2026-04-20 session).**
- Empty table, accessible view, CHECK constraint rejected `INVALID_REASON` (status 400, error code 23514).
- Smoke test: SUCCESS row with `contract_met=True`.
- Contract violation test: expected 3 writes, wrote 1 → `met=False`, `exit_reason=SUCCESS`.
- Crash test: no finalise call → atexit hook → `exit_reason=CRASH`.
- `HOLIDAY_GATE` test: expected writes + zero actual → `met=False`.
- Live run of converted `capture_spot_1m.py`: `SUCCESS met=True`, 2+2 writes, 1114ms, `git_sha='b195499'`.
- Replay of today's exact outage: flipped `is_open=False`, ran script. Row recorded: `reason=HOLIDAY_GATE met=False expected={market_spot_snapshots: 2, hist_spot_bars_1m: 2} actual={} notes='trading_calendar says closed for 2026-04-20'`. **Today's silent exit is now a dashboard-visible, alertable row.**

**Blocks:** ENH-70, ENH-72, ENH-73.

**History:** 2026-04-20=COMPLETE (foundation)

---


### ENH-72: Propagate ExecutionLog to 9 remaining critical scripts — CLOSED 2026-04-21

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Added | 2026-04-20 |
| Priority | HIGH |
| Area | OPS / Observability |
| Depends on | ENH-71 |
| Targets | Session 3 of programme |

**Scope (priority order).**
1. `ingest_option_chain_local.py` — highest write volume; today's Dhan 401 failures become `TOKEN_EXPIRED`-classified rows instead of just log spam and V18A-02 alerts.
2. `ingest_breadth_intraday_local.py` — breadth inversion / stale writes; enables ENH-67 investigation.
3. `capture_market_spot_snapshot_local.py`.
4. `compute_iv_context_local.py`.
5. `build_market_spot_session_markers.py`.
6. `run_equity_eod_until_done.py`.
7. `refresh_dhan_token.py` — records token rotation events (enables ENH-74 validation).
8. `build_ict_htf_zones.py`.
9. `detect_ict_patterns_runner.py` — the "Insufficient bars (0)" silent degrade from this morning becomes `SKIPPED_NO_INPUT`.
10. `build_trade_signal_local.py` — signal producer.

Estimated 20 min per conversion once the ENH-71 pattern is established. Total ~3–4 hours.

**History:** 2026-04-20=PROPOSED

---



**Closure note (appended 2026-04-22):**

| Field | Value |
|---|---|
| Status | CLOSED 2026-04-21 |
| Closed commit chain | `3a22735` → `d676a73` → `2173002` → `74e15a0` → `70df409` → `b3d88fa` → `1e75a74` → `dd66076` → `f121fca` |
| Scripts instrumented (9 of 9) | `ingest_option_chain_local.py`, `compute_gamma_metrics_local.py`, `compute_volatility_metrics_local.py`, `build_momentum_features_local.py`, `build_market_state_snapshot_local.py`, `build_trade_signal_local.py`, `compute_options_flow_local.py`, `ingest_breadth_intraday_local.py`, `detect_ict_patterns_runner.py` |
| Live production validation (2026-04-21 trading day) | 1,891 invocations recorded in `script_execution_log`. 12 non-success events; distribution non-uniform. Per-script contract-met rates: `ingest_option_chain_local.py` 100% (303/303); `compute_gamma_metrics_local.py` 99.3% (301/303, both failures on null-symbol batch); `compute_volatility_metrics_local.py` 99.7% (299/300); `build_momentum_features_local.py` 100% (299/299); `build_market_state_snapshot_local.py` 100% (287/287); `build_trade_signal_local.py` 100% (2/2, low invocation count expected — signal engine gates heavily); `compute_options_flow_local.py` 100% (2/2); `ingest_breadth_intraday_local.py` 0% (0/2, both invocations failed contract — tracked separately, likely related to C-08 underlying write-path already resolved); `detect_ict_patterns_runner.py` 67% (12/12 contract-met, 4/12 exit_reason!=SUCCESS — ICT detection has `non_blocking exit 0` semantics for missing zones). |
| Pattern established | `capture_spot_1m.py` (ENH-71 reference impl) → 9 scripts above. All follow `ExecutionLog` context manager with `expected_writes` declared at construction and `record_write(table, count)` after each insert. |
| Follow-on | ENH-73 (dashboard alert daemon) depends on this propagation being complete. No further ENH-72 scope — this ID is permanently closed. |


### ENH-73: Dashboard truth + alert daemon contract-violation rules

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Added | 2026-04-20 |
| Priority | MEDIUM |
| Area | DASHBOARD / Alerting |
| Depends on | ENH-71 + ENH-72 |
| Targets | Session 6 of programme |

**Scope.**

Dashboard: new card "Pipeline Data Integrity (last 30 min)" driven by `v_script_execution_health_30m`. Per-stage RED/AMBER/GREEN traffic light based on `success_pct`. Click-through reveals last failure row with `exit_reason`, `expected_writes`, `actual_writes`, `error_message`. Closes the gap where dashboard said "LIVE · 3m 53s ago" today while pipeline was silently broken.

Alert daemon rules (each is a 60s polling query against `script_execution_log`):
- `contract_met=FALSE` during market hours (immediate alert).
- `HOLIDAY_GATE` during market hours rolling count >1 in last N cycles (catches today's exact bug class).
- Cascade detection: script A fails → scripts B, C, D consecutively emit `DEPENDENCY_MISSING`. Alert names the root cause, not the symptoms.
- Freshness: specific table X hasn't received a row in >15 min during market hours.

Also folds in ENH-67 (breadth counter fix) and ENH-69 (supervisor heartbeat richness) as related dashboard-truth improvements.

**History:** 2026-04-20=PROPOSED

---


### ENH-74: Live config layer — core/live_config.py (strategic replacement of ENH-68)

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Added | 2026-04-20 |
| Priority | HIGH — eliminates stale-in-memory bug class |
| Area | CORE |
| Depends on | — |
| Replaces | ENH-68 (tactical) |
| Targets | Session 5 of programme |

**Context.** ENH-68 fixes the Dhan token instance of the stale-in-memory bug. But the bug class is broader: any `os.environ[...]` / `os.getenv(...)` read at module import becomes a frozen snapshot. Tokens, feature flags, capital caps, Supabase keys, Telegram credentials — all vulnerable. The runner has ~40 env reads; the repo has 50–80 in total.

**Proposed fix.** Build `core/live_config.py` with function-based accessors backed by 30s TTL-cached `load_dotenv(override=True)`:

```python
def dhan_token() -> str: ...
def dhan_client_id() -> str: ...
def supabase_url() -> str: ...
def supabase_service_key() -> str: ...
def feature_flag(name: str, default: bool = False) -> bool: ...
def capital_per_lot() -> int: ...
```

All config reads go through these functions. 30s TTL — token rotations picked up within one cycle, no perf concern. Thread-safe via `Lock`.

**Migration.** Repo-wide audit of `os.environ[...]` and `os.getenv(...)`. Estimated 50–80 call sites. Replace each with the corresponding `live_config.XXX()` call. Remove ENH-68's per-cycle `load_dotenv` in runner (superseded).

**Validation.**
- Replay 2026-04-20 scenario: runner up, edit `.env` to rotate token, wait 30s, next cycle uses new token.
- Flag-flip test: change `MERDIAN_SIGNAL_V4` in `.env`, flag takes effect within 30s with no restart.
- ExecutionLog records of `refresh_dhan_token.py` events serve as audit trail for token rotations.

Estimated effort: 4–6 hours, repo-wide.

**History:** 2026-04-20=PROPOSED

---


## MERIDIAN Re-engineering Programme — triggered 2026-04-20

2026-04-20 outage post-mortem exposed architectural gaps: preflight theater, no write-contract enforcement, stale-in-memory bug class. Six sessions across ~3 weeks. Total ~20–25 hours focused engineering.

| Session | ENH | Status | Duration |
|---|---|---|---|
| 1 — Stop the bleeding | ENH-66, ENH-68 (tactical) | COMPLETE 2026-04-20 | 2h |
| 2 — Write-contract layer | ENH-71 + capture_spot_1m reference | COMPLETE 2026-04-20 | 3h |
| 3 — Propagate to 9 scripts | ENH-72 | CLOSED 2026-04-21 | commit chain 3a22735..f121fca |
| 4 — Preflight rewrite | ENH-70 | PROPOSED | 3h |
| 5 — Live config layer | ENH-74 | PROPOSED | 4–6h |
| 6 — Dashboard truth + alerts | ENH-67, ENH-69, ENH-73 | PROPOSED | 3h |

**Governance.** Every session produces its own commit chain, its own register entry, and live replay-validation against Supabase. No merges without validation paste in chat transcript and register update.

**Governing principle.** MERIDIAN stops being a system where "looked green but was broken" is possible. Silent failures → visible failures → alertable failures.

---




---

### ENH-115 — FII/DII Participant Positioning + Cash Flow (P1 BUILT — S63; PROPOSED — S57)

**S63 — P1 BUILT + LIVE + BACKFILLED + CRON'D.** The participant/cash **source** is now live end-to-end (the positioning *magnitude* remains ADR-002 v2 `v_dealer_flow_sim`; ENH-115 adds only the source). **Scope resolved:** participant-wise OI is **NSE(NSCCL)-only** — there is no BSE participant-OI equivalent, so the BSE participant stub was dropped in-code; FII/DII cash is **ONE consolidated NSE+BSE+MSEI** report (`fiidiiTradeReact` JSON), so no separate BSE fetch for either metric. **Files:** `parse_participant_oi.py` (NSE archive `fao_participant_oi_<DDMMYYYY>.csv` parser), `ingest_participant_positioning.py` (EOD writer — trading-day gate, participant-leg upsert under the `core.execution_log.ExecutionLog` contract `participant_oi_daily:5`, plus a best-effort **non-fatal** consolidated cash leg), `backfill_participant_oi.py` (≥1yr resumable weekday-filtered backfill). **Schema:** `participant_oi_daily` + `fii_dii_cash_daily` + freshness view `v_participant_oi_latest` (`sql/2026-07-02_enh115_participant_positioning.sql`). **Live-proven:** single-day writer wrote 5 rows for 2026-07-01 with TOTAL long==short==18,953,033. **Backfill:** 269 filled + 1 present = **270 trading days** 2025-05-28→2026-07-01, 0 failures, 17 weekday-holiday MISSes (all cross-checked against the NSE-2026 holiday list) — this seeds the **ENH-116 expiry-memory cohort** and Lens 3. **Cash leg:** `fiidiiTradeReact` dry-run confirmed live keys (`category`/`date`/`buyValue`/`sellValue`/`netValue`; categories `FII/FPI` + `DII`); `parse_cash` reproduces StockMojo (FII net −1140.5 / DII net +3159.24 for 2026-07-01). **Cron:** two Mon–Fri lines on MERIDIAN AWS (14:00 UTC/19:30 IST primary + 15:30 UTC/21:00 IST expiry re-fire), snapshot-first, `SHELL=/bin/bash` line 1, idempotent. **Backfill discipline (Rule 18 corollary):** dropped the DB `trading_calendar` gate (fail-opens on historical dates the days-220-reseeded table doesn't cover → 382-day plan inflation + 400 slow lookups) for a local Mon–Fri weekday filter + NSE 404 as holiday ground truth (MISS≠FAIL); PostgREST params use list-of-tuples (Python drops duplicate dict keys silently). **Commits:** `48e25c4` (ingest+schema) → `afa273a` (backfill v1) → `31713c7` (backfill weekday-filter fix) → `f00eca9` (cash leg). **Remaining (P2, S64):** Marketview participant-tilt card + ENH-116 Lens 3 wiring. Display-not-gate throughout.
**Date proposed:** 2026-06-19 (S57)  
**Status:** PROPOSED  
**Tier:** context layer (display, not gate per S37 GEX-as-context-not-gate)  
**Source (NEW — MERIDIAN does not yet have it):** NSE EOD Participant-Wise OI report (FII/DII/Pro/Client × index futures/calls/puts) + cash-market net FII/DII flow.  
**Derived:** FII long-short ratio (index futures); Pro-vs-FII options imbalance; multi-day cash-flow regime tag.  
**Cadence:** EOD/daily — slow regime *context*, explicitly NOT intraday. Must not be wired as an intraday trigger.  
**Governance:** new unsupervised NSE scrape → inherits **ADR-018** (systemd-supervised + recency-floor guard, or it rots silently like the breadth feed). M→V→S→P; ADR-009 holdout net-of-costs before any weight.  
**Origin / scope note:** operator-supplied "smart-money filter" doc (S57). The deterministic positioning *magnitude* that doc gestures at is already shipped via ADR-002 v2 dealer-flow sim (`v_dealer_flow_sim`, ±0.5/1/2% Cr grid) — ENH-115 adds only the participant/cash-flow **source**, not the magnitude logic. The doc's PCR and cost-of-carry ideas were folded into ENH-02 and ENH-07 respectively, not duplicated here.

### ENH-SDM — Structural Divergence Monitor (PROPOSED — S57, per ADR-018 D4)
**Date proposed:** 2026-06-19 (S57)  
**Status:** P1 DEPLOYED — OBSERVABILITY-FIRST (display-not-gate); signal/modes gated on forward cohort N (S58)  
**S58 update:** ADR-018 D1+D2 verified live. Primitives CORRECTED to gamma-centric (pin-risk rate / straddle-collapse velocity / gamma-concentration / net_gex-regime-flip + three-wick trigger) per CASE-2026-06-02 — not the breadth/OI/VWAP set D4 first listed. P0a verdict: single case justifies measuring not acting; N~8; backward study blocked (purchased chain 0% Greeks, TD-S58-NEW-1). P1 schema `structural_divergence_snapshots` + `_replay` DEPLOYED (`sql/2026-06-22_enh_sdm_structural_divergence_snapshots.sql`). P2 compute writer -> S59.  
**Tier:** derived/signal layer  
**Origin:** ADR-018 D3/D4 — rebuild of the retired SMDM's two defensible primitives (manipulation-footprint + flow-velocity); supersedes SMDM (retired ADR-018 D3, evidence-based vs ENH-30 Exp 9 NEUTRAL).  
**Writer / table:** `compute_structural_divergence_local.py` → `structural_divergence_snapshots`; placed **AWS orchestrator-integrated per ADR-006** (kept subsystem, not a Local orphan).  
**Primitives (4):** breadth-divergence; OI-displacement vs drift; straddle velocity; settlement-window VWAP pressure. + phase classifier + direction.  
**Modes:** operator-selectable offensive (fade the engineered settlement reversal aligned with the smart-money options book) / defensive (stand-aside).  
**Governance:** every reader applies ADR-018 D2 recency-floor guard. M→V→S→P; ADR-009 out-of-sample net-of-costs on post-ban data before any capital.  
**Spec:** `ENH-SDM_structural_divergence_monitor_spec.md` (S57).

### ENH-114 — Strategy Reference Library (PROPOSED — S42)
**Date proposed:** 2026-06-02 (S42)  
**Status:** PROPOSED  
**Phase:** 1 (Collar backtest; Phases 2-5 deferred S43+)  
**Objective:** 151 active ICT formation-based strategies + Entry Criteria + Position Management + Exit Triggers; Phase 1 Collar backtest (50-window, 12-month, ~40-60h compute).

### ENH-113 — AWS Capture Writer Migration (PHASE 2.c ACTIVE — S42)
**Date proposed:** S41  
**Status:** PHASE 2.c PARALLEL TEST ACTIVE (S42)
**Phase:** 2.c Parallel Test — both Local + AWS firing since 2026-06-01 18:02 IST
**Next checkpoint:** S43 post-2026-06-10 (Phase 2.d go/no-go decision)


## Part 4 — ENH-116 + ENH-117 detail blocks (Session 64)

### ENH-116 — Ambient Environment Intelligence — **BUILT + DEPLOYED end-to-end (backend), S64**

**Status.** PROPOSED/specced S62 (`docs/decisions/ENH-116-ambient-environment-intelligence.md`) → built end-to-end this session as the once-nightly “what kind of day is it” verdict layer plus a forward-accruing expiry memory, deployed on cron, and surfaced on Marketview v5.

**Schema.** `market_environment_snapshots` (per-symbol nightly row: L1 gamma-regime persistence, L2 price-vs-breadth divergence, L3 participant tilt [`cycle_oi_call_put_asym` / `fii_index_fut_ls_delta_5d` / `pro_options_imbalance` from `participant_oi_daily`, ADR-018 D2 recency-guarded — STALE board → NULL, never a fabricated tilt], L4 macro columns present but NULL until a feed exists; reconcile v2 verdict `ambient_regime` + `lens_alignment`; `regime_conditional_note` Phase-B receipt; `session_prior` relate-line; `source`). `expiry_outcomes` (retroactive 65-row seed, 29 NIFTY / 36 SENSEX, forward-accruing; every seed row `ambient_regime=RANGE` — a seed degeneracy forward accrual varies as expiries resolve). View `v_expiry_base_rates` (grouped (ambient_regime, lens_alignment, expiry_type) → pinned/broke rates + N + dominant break direction, N raw at read for the consumer to floor). Anon RLS quadruplet (REVOKE ALL → ENABLE RLS → policy SELECT → GRANT SELECT to anon) on the two tables for the Lovable console.

**Writers.** `compile_market_environment_local.py` (post-market compiler — computes L1–L3, `reconcile()` v2 folds L3 into the verdict [breadth-vs-participant = divergence pair, gamma = amplification modifier; NIFTY UNSTABLE / SENSEX TREND_UP vs v1’s flat-UNSTABLE], and writes the N-floored base-rate note read back from `v_expiry_base_rates` for the next expiry_type into `regime_conditional_note`); `relate_ambient_to_open_local.py` (pre-market reconciler, idempotent — strips the prior OPEN relate-segment from `session_prior` before appending so a manual run + the cron replace rather than stack); `backfill_expiry_outcomes.py` (the 65-row seed); `accrue_expiry_outcomes.py` (forward-accrual labeler — labels each expiry under the live v2 verdict, refuses to label without an ambient row, `source=expiry_memory_live`). All three loop scripts are `ExecutionLog`-instrumented to `script_execution_log` / `v_script_execution_health_30m`.

**Commits.** `43176b8` Phase-1 (schemas + compiler L1+L2 + seed + reconciler) → `0ff8c04` Lens 3 wired → `7250b11` reconcile v2 → `185c48e` reconciler idempotent → `dae1799` forward-accrual labeler → `1da0af6` Phase-B view → `1be5239` Phase-B receipt → `61df758` restore `def compile_symbol` header eaten by the Phase-B insertion (`ast.parse` passed on the orphan; `py_compile` + defs-check caught it) → `61ab702` observability. Engine HEAD `61ab702`, AWS ff-synced.

**Crons (MERIDIAN AWS, Mon–Fri, `SHELL=/bin/bash` line 1, flock+timeout, `crontab -l` verified).** compile `0 16` (16:00 UTC/21:30 IST, after the ENH-115 participant ingest so L3 is fresh); accrue `15 16` (16:15 UTC, expiry-days only); relate `55 3` (03:55 UTC/09:25 IST, at open). AWS-only (Local would double-write the row — the S28 `gamma_metrics` race class).

**Visibility.** Marketview v5 Home surfaces the ambient verdict + four-lens strip (muted on ALIGNED, lights the diverging cell on DIVERGENT) + expiry-memory base rates + the open-shift callout; verdicts render matching the backend exactly (NIFTY UNSTABLE/ALIGNED, SENSEX ACCUMULATION/ALIGNED; four-lens live values asym −0.1057 / FII −27,847 / Pro 0.19).

**Remaining.** Lens 4 macro (feed-blocked); the intraday-drift banner (live-vs-settled, prompt produced, deploy pending); Phase-C analog retrieval (deferred — “maybe-never”). Uncommitted carry (S65): the console anon-grants SQL + 3 Lovable prompt `.md` docs need a repo home.

### ENH-117 — Marketview-branded oauth2-proxy sign-in page — **PROPOSED, P3 (S64)**

**Scope.** Replace the default oauth2-proxy sign-in template with a MERDIAN-branded `sign_in.html` via `custom_templates_dir = "/etc/oauth2-proxy/templates"`. Constraint: the provider-button block / `{{.SignInMessage}}` Go-template variable must be preserved or the Google button breaks. Open input for later: full dark-terminal look (mirroring Marketview) vs a standalone MERIDIAN splash. **Folds in two auth carry-forwards surfaced during the S64 domain work:** rotate the Google OAuth `client_secret` (exposed plaintext in an nginx-config dump during debugging) and run the non-allow-listed-account denial test (a Google account not in `/etc/oauth2-proxy-emails.txt` must be refused after sign-in). P3 — parked; the gate itself is live and correct.

## Part 5 -- Change Log

Append-only. Record every meaningful register edit.

| Date | Version | Action | Commit | Summary |
|---|---|---|---|---|
| 2026-03-31 | v1 | Initial register | (pre-git) | ENH-01 through ENH-32 established |
| 2026-04-03 | v2 | +ENH-33..36 | -- | Pure-Python BS, Live dashboard, Signal validation, hist->live promotion |
| 2026-04-09 | v3 | Refinements | -- | Status updates |
| 2026-04-11 | v4 | ENH-37 COMPLETE, ENH-35 COMPLETE | 26c5e72 | ICT layer live; full-year signal validation |
| 2026-04-12 | v5 | +ENH-38..42 | -- | Kelly sizing proposal; ENH-42 redefined (WebSocket -> Session pyramid) |
| 2026-04-13 | v6 | ENH-38..40 COMPLETE; +ENH-43..45 | -- | Kelly sizing live; dashboard; capital; spot backfill |
| 2026-04-13 | v7 | +ENH-46..51 | -- | Process manager, pre-open, Phase 4A/4B, WebSocket |
| 2026-04-14/15 | v7 (v8 section) | +ENH-52, ENH-52b | -- | 5-year backfill; S3 warm tier deferred |
| 2026-04-17/18 | v7 (v8 section) | +ENH-53..58 (V18H_v2 renumbered) | -- | Breadth gate removal, momentum block, sweep monitor, MTF OHLCV, hist_pattern_signals |
| 2026-04-19 | v7 | ENH-53, 55, 59 COMPLETE; +ENH-60..65 | 8f70822..b2dcc4e | V4 signal engine live; ENH-54/63 rejected; duplicate Kelly block removed (ENH-65) |
| 2026-04-19 | **unified** | Merged v1-v7 into single file | (this commit) | Canonical register going forward |
| 2026-04-20 | **unified** | 2026-04-20 outage + re-engineering programme Sessions 1+2 | 8f83859, b195499, 260c7d0 | ENH-66 COMPLETE (holiday-gate root cause); ENH-67..70 PROPOSED (view/supervisor/preflight/dashboard); ENH-68 COMPLETE tactical (runner .env reload); ENH-71 COMPLETE (write-contract layer + capture_spot_1m reference); ENH-72..74 PROPOSED (propagation, alerts, live config). Six-session re-engineering programme approved post-outage. |
| 2026-05-13 | **unified** | +ENH-97, +ENH-98 (S28 P2 — formal Enhancement Register filing of S27 verbally-NEW entries; renumbered from "ENH-84"/"ENH-85" due to slot collision per Doc Protocol v2 Rule 5; cross-document rename propagation queued as TD-NEW-15) | (S28 close — commit pending) | ENH-97 vol_analytics + RR ratio writer (ADR-002 v2 P7, Tier 1, PROPOSED) + ENH-98 vanna/charm Phase 3 prep (ADR-002 v2 P8, Tier 2, PROPOSED). Cross-linked to Assumption Register §D.10.1 + §D.10.8. ENH-97 build gating prerequisite for Phase 0b overlay calibration study (P3 carry-forward); ENH-98 build deferred until Phase 2 deployment plan committed. Scope row bumped ENH-01..ENH-86 → ENH-01..ENH-98 (reserved/unused slots ENH-80/81/82/83/94 per ADR-002 v2 build sequence). |
| 2026-05-17 | **unified** | ENH-97 RE-EVALUATE-on-live-cohort queue added (S29 SHIPPED-AS-LOGGING disposition preserved); ENH-76 + ENH-77 + ENH-88 + tier multiplier ENV-DISABLED via commit 2604fc2 | `2604fc2` (S30 — single-file patch deploy) | ENH-97 entry receives 2026-05-17 (S30) annotation: 5m-batch verdict stands; live cohort N=211 WR 58.3% +3.38% median POSITIVE (D.13.1 cohort-translation discipline); RE-EVALUATE on live cohort calendar-gated on `vol_analytics` N≥30 per regime × pattern (~3 months) as P1 S31 carry-forward. ENH-76 + ENH-77 + ENH-88 env-disabled via `apply_s30_patches.py` deploying 4 env-flag gates + tier mult force to `build_trade_signal_local.py` (mirror of S26 ENH-55 env-flag pattern); commit `2604fc2` 35 lines diff +30/-5; AWS sync via git pull canonical (SCP + heredoc paste failed as vectors). Status column on ENH-76/77/88 changes: was "COMPLETE SHIPPED" → now "**ENV-DISABLED (S30 — defaults OFF; reversible via `.env` flag per S31 live-cohort N≥30 per-pattern validation per D.13.1)**". ENH-99+ slot reservation preserved for TD-080 Dhan 429 retry layer (S29 carry-forward → S31 P0_SECONDARY). Cross-refs: TD-S30-NEW-3 S1 (OB attachment broken at signal-builder layer) blocks per-OB-pattern RE-EVALUATE for ENH-76/77 live-cohort validation; TD-S30-NEW-6 S3 (replay ENH-88 parity) is parallel patch ~30 min. No new ENH entries this session; ENH numbering unchanged. Scope row unchanged (still ENH-01..ENH-98). |
| 2026-05-24 | **unified** | +ENH-109 PROPOSED (Breeze graduation); ENH-106 status v7 → v8/v8.1/v8.2 IMPLEMENTED (dual-source chain reader); ADR-012 status ACCEPTED → IMPLEMENTED via writer v9 (5 sl_* columns) | (S35 close — commit pending) | ENH-109 NEW filed PROPOSED P3 graduate ICICI Breeze API as canonical historical options backfill source (full-chain no ATM±N cap; 3-year lookback; 5000/day / 100/min throttle; SEBI static-IP whitelist via MERIDIAN AWS Elastic IP 13.63.27.85; SENSEX `stock_code='BSESEN'` symbology empirically discovered via 6-variant probe per TD-S35-NEW-3; demonstrated capability via S35 2026-04-16 surgical fill writing 107,630 HOCS rows `source='breeze_backfill_s35'` in 4-5min from MERIDIAN AWS). ENH-106 status update v7 → v8/v8.1/v8.2 IMPLEMENTED via dual-source chain reader: v8 per-tuple split routing at `CHAIN_TIER_BOUNDARY_UTC = 2026-04-01` + `option_pnl_source TEXT` audit column; v8.1 expiry calendar UNION vendor + HOCS via `get_hocs_distinct_expiries(text)` RPC STABLE function; v8.2 `idx_hocs_symbol_expiry` covering index (built with `SET statement_timeout=0` on direct DB connection bypassing PostgREST 8s limit; EXPLAIN ANALYZE 325ms Index Only Scan); TRUNCATE + full re-backfill 19,571 outcomes in 2,107s — NIFTY 8,925 + SENSEX 10,646; 81% post-Apr-2026 retest recovery on zone-primitive denominator with structural residual 75 attributed to TD-S35-NEW-1 HOCS strike-coverage limit. **ADR-012 status update ACCEPTED → IMPLEMENTED** via writer v9 patch (`patch_s35_adr012_v9_sl_writer.py`): 5 schema columns added (`sl_level`, `sl_buffer_pct`, `sl_triggered_ts`, `sl_exit_prem`, `pnl_with_sl_pct`); SL evaluation block in `compute_retest_atm_pnl` walks 5m clock-aligned spot bars from `first_retest_ts + 5min` through 15:25 IST EOD; BULL: close < zone_low × (1 − X); BEAR: close > zone_high × (1 + X); X = `SL_BUFFER_PCT_DEFAULT = 0.005` per ADR-012 §3; reuses v8 chain cache for SL exit premium lookups with no new DB round-trips; level primitives skip SL by design (no zone bounds); `pnl_with_sl_pct` falls back to `option_pnl_eod` on no-trigger; single-cell n=5 verified on 2026-05-14 NIFTY M5 cohort showing BEAR SL exits 13-14pp better than held-to-EOD (sl_level 23680.61 / 23637.00 verified by hand); full validation cohort gated on S36 TRUNCATE + full recompute. 4 new TDs filed: TD-S35-NEW-1 S2 (HOCS strike-coverage structural limit on MERDIAN-ingest tier), TD-S35-NEW-2 S1 (pre-Apr-2026 vendor uncatalogued in System Map), TD-S35-NEW-3 S4 (SENSEX Breeze symbology), TD-S35-NEW-4 S3 (`upsert_outcomes` INSERT-only behavior). TD-S34-NEW-4 CLOSED-MECHANICAL (post-Apr-2026 chain coverage gap; 81% recovery via v8 routing + 14 days via S35 Breeze surgical fill). Scope row bumped ENH-01..ENH-98 → ENH-01..ENH-109 (reserved/unused slots ENH-80/81/82/83/94/99 per ADR-002 v2 build sequence + TD-080 reservation; ENH-104/105/107 skipped or held per monotonic-no-reuse discipline). |
| 2026-05-25 | **unified** | +ENH-99 PROPOSED → SHIPPED capture-layer resilience (TD-080 CLOSED); TD-S30-CANDIDATE-1 CLOSED-MISDIAGNOSIS (writer never regressed — historical data unit-mix repair on `gamma_metrics` via overwrite-recompute + DELETE of confirmed gaps; 7-session carry-forward closed); no new ENH filings; no ADR acceptances | (S36 close — commit pending) | **ENH-99 SHIPPED via 3-iteration patch history** (`patch_s36_enh99.py` v1 abandoned at dry-run; `_v2.py` INGEST+JANITOR live; `_v3.py` RETRY_UTILS via regex-anchor re.DOTALL match 947 chars). **Component 1**: `retry_call` extended with `retry_predicate: Callable[[Exception], bool] | None = None` kwarg + `[RETRY_BURN_DOWN]` stderr telemetry; 2 Dhan retry sites in `ingest_option_chain_local.py` bumped to `attempts=6, delay=15.0, backoff_multiplier=1.5, retry_predicate=is_dhan_429`. **Component 2**: NEW `orphan_run_janitor.py` (Local, env-aware raw HTTP per house convention, int4 duration clamp at `2^31-1`, per-row error-tolerant) + `MERDIAN_Orphan_Janitor` Task Scheduler task weekly Mon-Fri 09:14 IST (Hidden+IgnoreNew+5min limit); smoke-fire 2026-05-25 17:26:26 closed 22/24 orphans + 2 REPL stragglers; task count 19 → 20. **Component 3**: telemetry visible to Task Scheduler log + supervisor pipe. **Component 4 DEFERRED to S37+** (`merdian_daily_audit.py` config schema visibility needed). **Mode B (token 401) DROPPED from S36 scope** as upstream-resolved S29 — zero post-S29 401s in 11 instrumented days (`dhan_token_probe_log` from 2026-05-10). **TD-S30-CANDIDATE-1 CLOSED-MISDIAGNOSIS** — direct read of writer function body in S36 first turn confirmed `/1e7` Cr conversion intact at S27 commit `241f943`; three-epoch unit-mix (pre-2026-03 Cr-correct backfill / 2026-03-02→2026-05-04 raw-rupees from pre-S27 live writer / post-2026-05-11 Cr-correct post-/1e7 patch) was historical contamination not live regression. March epoch recovered via `backfill_gamma_metrics_to_main.py --mode overwrite` (2,850 cycles); April-early-May ~4,300 rows DELETEd as confirmed gaps under TD-S35-NEW-1 chain coverage residual; 1 outlier 2026-05-19 NIFTY DELETEd. Post-cleanup `gamma_metrics` single-unit Cr globally. **4 new TDs filed pending S37+**: TD-S36-NEW-1 S3 (gamma_metrics Apr-early-May row gap — architecturally bounded by ADR-013 Breeze fallback at n≥3 backfills); TD-S36-NEW-2 S3 (`MERDIAN_Dhan_Token_Refresh` not instrumented to `script_execution_log`); TD-S36-NEW-3 S4 (`dhan_token_probe_log` forward-only from 2026-05-10); TD-S36-NEW-4 S3 (`script_execution_log.duration_ms` int4 schema constraint). **4 D-rows added §D.18 Assumption Register**: D.18.1 writer-state-vs-data-state diagnosis ordering; D.18.2 capture-layer Mode A/B/C taxonomy with Mode B SOLVED upstream; D.18.3 PostgREST `Prefer: return=representation` interacts with RLS on write path; D.18.4 int4 `duration_ms` clamp at write time. **Scope row unchanged** ENH-01..ENH-109 (ENH-99 consumed reservation; ENH-110 next free). |
| 2026-05-25 | **unified** | +ENH-80 PROPOSED → SHIPPED per-strike GEX writer + ENH-81 PROPOSED → SHIPPED Positioning Landscape; ADR-014 ACCEPTED then SUPERSEDED same session by ADR-015; ADR-016 PROPOSED build-deferred (parameter calibration pattern) | (S37 close — commit pending) | ENH-80 per-strike GEX writer SHIPPED via `patch_s37_enh80_writer_v2.py` (ADR-015 12-col minimum-sufficient-statistic schema with `gamma_call`/`gamma_put` IV-skew preservation; v1 ADR-014 16-col schema briefly accepted then superseded same-session post quant-review of derived booleans 39%/20% fire rates noise — derivations belong in views not write layer). ENH-81 Positioning Landscape SHIPPED via 3 SQL views (`v_gex_strike_pin_zone` + `v_gex_strike_accel_zone` + `v_dealer_flow_sim`) + Pine overlay v1/v2 + Lovable dashboard live at `lovable.dev/projects/e8fde6f9-58d0-4444-860d-508b3635b014`. Cross-symbol smoke-fire: NIFTY 144 strikes abs_diff 9.8e-11 Cr / SENSEX 261 strikes abs_diff 1.2e-14 Cr. 4 falsification gates PASS (prominence math + zone bounds + dealer flow 12/12 directional). ADR-016 PROPOSED build-deferred for parameter calibration pattern — temporal-immutable `merdian_parameters` table design surfaced 9 magic-number clusters needing same treatment; ENH-83 build deferred per operator until N grows for cohort-driven recalibration to be useful. 3 new TDs filed: TD-S37-01 S3 (hardcoded τ in ENH-81 views — closed via ENH-83 build); TD-S37-02 S3 (§F1 dealer-vs-positioning split scaffolded); TD-S37-03 S3 (Lovable anon-key brittleness). 0 TDs CLOSED. GEX-as-context-not-gate decision codified — MERIDIAN's 5-gating-layer capacity is saturated; ENH-80/81 ship as display layer not routing input to `build_trade_signal_local.py`. §D.19 added to Assumption Register (3 rows: D.19.1 minimum-sufficient-statistic at write layer / D.19.2 IV skew preservation / D.19.3 GEX-as-context-not-gate framing). Scope row bumped ENH-01..ENH-109 → ENH-01..ENH-109 (ENH-80/81 SHIPPED — slots no longer reserved). |
| 2026-05-26 | **unified** | +ADR-017 ACCEPTED Operator Console Design Principles (6 principles + keyboard corollary); +ENH-110 PROPOSED Consolidated Marketview Build (Phase 1+2+3 spec with embedded Lovable prompts as Appendix A+B); +ENH-111 PROPOSED M5 BEAR_FVG flip-proximity anti-edge gate (holdout-validated); +ENH-112 PROPOSED H FVG retest 30m-vs-EOD exit-window decay study; ENH-83 PROPOSED build-deferred → required by ENH-110 Phase 1 Settings tab (no longer indefinitely deferred); ENH-99 SHIPPED preserved; TD-061 final long-tail CLOSED | (S38 close — commit pending) | S38 P0 LIVE INTEGRATION CHECK 10:18-14:51 IST validated S37 substrate against live structure — NIFTY morning prediction *"NIFTY stalls sub-24,100 in 60min"* HIT (-37pts off 60-min high) + afternoon extended read; SENSEX confirmed PIN-inactive + ICT solo carries day. Two distinct confluence regimes documented same session. **ADR-017 ACCEPTED** — 6 Operator Console Design Principles + keyboard corollary codifying lessons from live walking 3 parallel surfaces (localhost:8765 Live + localhost:8766 SIGNAL + Lovable): P1 three-filter rule (cut implicit + redundant + systemic content) + P2 role contract (Marketview=decisions / Health=diagnostics / Settings=config) + P3 asymmetric surfacing (silence=healthy, errors=visible) + P4 confluence-as-headline AMENDED post-Exp 53 to *"confluence is bidirectional context — can confirm OR invalidate"* + P5 motion replaces timestamps + P6 distance×time salience for PIN/ACCEL surfacing + P7 keyboard-first ergonomics. **ENH-110 PROPOSED** — Consolidated Marketview Build 3-phase spec with Lovable prompts embedded as Appendix A+B verbatim for direct paste at build time (Phase 1 Marketview + Settings consolidation; Phase 2 confluence detection primitive writer + IV skew + journal hooks; Phase 3 salience signals + intelligence layers); ENH-83 graduated from PROPOSED build-deferred → required by Phase 1 Settings tab. **ENH-111 PROPOSED** — M5 BEAR_FVG flip_proximity_pct<0.25% anti-edge gate (Exp 53 v2 holdout-validated: NIFTY train p1 N=85 WR 35.3% mean PnL_EOD -10.22; SENSEX train p1 N=91 WR 35.2% mean -9.71; NIFTY holdout p1 N=12 mean -38.24; SENSEX holdout p1 N=12 WR 16.7% mean -37.71 — destroyer-class loss not modest filter); deployable as `MERDIAN_ENH111_ENABLED` env flag default OFF pending live N≥30 per D.13.1 cohort-translation; ~30 min env-flag wiring. **ENH-112 PROPOSED** — H FVG retest 30m-vs-EOD exit-window decay study from Exp 53c surprise finding (BEAR_FVG holdout p0_no_data N=30 WR_30m 96.7% WR_EOD 50.0%; BULL_FVG holdout N=24 WR_30m 100% WR_EOD 20.8%); ~30 min SQL extension. 3 new TDs filed S38: TD-S38-NEW-1 S4 (Intraday_Supervisor_Start XML quirk); TD-S38-NEW-2 S4 (dead TIMEOUT constants); TD-S38-NEW-3 S3 (LATERAL helper view canonical). TD-061 FINAL closure — 0 live window-flash sources (16/20 pythonw + 19/20 hardened). §D.20 Assumption Register added (4 rows D.20.1-D.20.4: confluence-as-bidirectional-context VALIDATED + canonical join discipline VALIDATED + H FVG retest exit-window decay OPEN + PnL-framing rule re-instanced). 0 production code patches (operational hygiene + experimentation + documentation only). 8 canonical files updated per Doc Protocol v4 Rule 3 + Rule 9 + Rule 10 + Rule 11 — full-file no-crunch maintained throughout. Scope row preserved ENH-01..ENH-112. |
| 2026-05-27 | **unified** | +ENH-110 Phase 1 PROPOSED → SHIPPED (backend merdian_parameters constraints + RPCs + view + RLS triplet live; frontend Marketview + Settings live at http://13.63.27.85/marketview); ENH-83 calibration console PROPOSED build-deferred → SHIPPED (via Lovable-scaffolded merdian_parameters table + S39 trimmed ALTER); ENH-111/112 untouched per operator redirect | (S39 close — commit pending) | **ENH-110 Phase 1 SHIPPED end-to-end via Lovable→GitHub→AWS pipeline** + Lovable auto-grant security exposure DISCOVERED + REMEDIATED same-session. Backend: Lovable auto-scaffolded `merdian_parameters` mid-session with typed-column schema (4 typed value cols `value_text/num/bool/jsonb + value_type discriminator`) NOT operator's planned single `value jsonb`; verified via `information_schema.columns` paste; 11 active param rows pre-seeded by Lovable. **Trimmed ALTER script applied** via Supabase SQL editor: 4 CHECK constraints (chk_change_reason_nonempty + chk_value_type_valid + chk_value_present XOR + chk_valid_from_to) + unique partial index `uniq_merdian_parameters_active_key (key) WHERE valid_to IS NULL` + 2 secondary indexes + 3 STABLE SQL read RPCs `get_parameter_num/text/bool` returning typed col directly INVOKER + 1 SECURITY DEFINER write RPC `update_parameter(p_key, p_change_reason, p_value_num/text/bool/jsonb default NULL, p_changed_by default 'operator')` with mandatory non-empty change_reason ADR-016 contract enforcement + FOR UPDATE lock + numeric range-check + atomic close-old + insert-new + GRANT EXECUTE TO anon + `v_merdian_parameter_audit` reverse-chronological view. **ENH-110 RLS triplets shipped** to 8 tables (`gex_strike_snapshots` 44953 / `gamma_metrics` 39317 / `signal_snapshots` 9695 / `ict_zones` 439 / `market_breadth_intraday` 2790 / `po3_session_state` 42 / `market_spot_session_markers` 96 / `merdian_parameters` 11) + 5 views grant SELECT (`v_gex_strike_pin_zone` + `v_gex_strike_accel_zone` + `v_dealer_flow_sim` + `v_oi_prev_close_snapshots` + `v_merdian_parameter_audit`). **CRITICAL FINDING — Lovable auto-scaffold granted anon role FULL privileges (DELETE/INSERT/UPDATE/TRUNCATE/REFERENCES/TRIGGER/SELECT) on every consumed table+view rather than SELECT-only.** Discovered post-RLS-triplet via 13-row anon-grants audit returning 91 rows = 7 privilege types × 13 surfaces. Remediated same-session via PL/pgSQL `REVOKE ALL + GRANT SELECT` DO block across 13 surfaces; post-remediation audit returned 13 rows all SELECT. Filed as TD-S39-NEW-1 S2 REMEDIATED. **AWS Marketview hosting pipeline** — `setup_marketview_aws_host.sh` on EC2 i-0878c118835386ec2 EIP 13.63.27.85 installed nginx 1.18.0 + Node 20.20.2 + git; cloned `balannavin-cyber1/meridian-connect`; npm install + vite build; published `dist/` → `/var/www/marketview/`; nginx site config SPA fallback + 30d cache + /_health endpoint; redeploy script orchestrator. AWS networking debug arc resolved via IMDSv2 token query confirming attached SG `launch-wizard-1` (operator was editing orphan `launch-wizard-2` for hours — TD-S39-NEW-4 S4 cleanup). **6 Lovable iteration turns** at `lovable.dev/projects/5988f9ff-50e5-483d-8947-c30528ec8960` (operator upgraded paid tier mid-session): Turn 1 wrong-template (`tanstack_start_ts_2026-05-12` SSR+Cloudflare Workers); Turn 2 SPA conversion `72dc296`; Turn 3 Supabase client `6b95ded` (committed `.env` to public repo — TD-S39-NEW-3 S3 hygiene); Turn 4 data wiring with 3 schema adaptations Lovable surfaced (pin_lower/upper + ict_zones no valid_to → order by detected_at_ts + signal_snapshots no tier → entry_quality NOT IN SKIP/NO_TRADE) commit `2998819 Wired Marketview & Settings`; Turn 5 polish 6 fixes (label stagger 16px + chart x-clip + stale 60s→300s + ICT zones nearest-10 by abs(midpoint-spot) + entry_quality A/B/C/D/SKIP chip + SENSEX GEX fallback); Turn 6 final polish (NIFTY 50pt / SENSEX 100pt strike-grid ticks + scroll-zoom/drag-pan/r-reset + ATM straddle VRD-style 09:15→15:30 IST today line + 5d avg dashed orange). Browser verification at http://13.63.27.85/marketview: NIFTY 23,922.6 + ACCEL [23,600-23,900] + PIN [24,200] + ATM straddle ₹308·5d avg ₹299; SENSEX 75,922.22 + dealer flow ±195,839 Cr + ATM straddle ₹43·5d avg ₹204. **ENH-83 calibration console graduated** from PROPOSED build-deferred → SHIPPED via Lovable scaffold + S39 trimmed ALTER (operator's ADR-016 contract enforced at DB layer — mandatory change_reason CHECK + range-check + atomic versioning). 5 new TDs filed S39: TD-S39-NEW-1 S2 REMEDIATED (Lovable auto-grant exposure), TD-S39-NEW-2 S3 (Marketview label collision cosmetic), TD-S39-NEW-3 S3 (`.env` in public repo hygiene — pending operator local `git rm --cached`), TD-S39-NEW-4 S4 (launch-wizard-2 orphan SG cleanup), TD-S39-NEW-5 S3 (stale-threshold verification pending live-day). 0 TDs CLOSED S39 (TD-S37-01 closure via `patch_s39_enh83_view_tau_rewrite.py` PENDING operator run against `sql/2026-05-25_enh81_v_gex_strike_*.sql` swapping hardcoded τ=0.3 for `get_parameter_num('pin.tau.{symbol}')` lookup). §D.21 added to Assumption Register (4 rows D.21.1-D.21.4: Lovable auto-grant safety REFUTED + anon-key-in-public-repo trust model VALIDATED + IMDSv2 attached-SG check mandatory REFUTED + Lovable framework default SPA-conversion REFUTED). 0 new ADRs S39 (executed against ADR-016 + ADR-017). 0 production code patches (backend ALTER + Lovable iterations + AWS hosting infra only). Scope row bumped to ENH-01..ENH-112 (ENH-110 Phase 1 SHIPPED; ENH-83 SHIPPED). |

---

| 2026-07-02 | ENH-115 | S63 P1 build + ENH-07 reconcile | 48e25c4→afa273a→31713c7→f00eca9 (+dc63bb3 flip) | **ENH-115 P1 BUILT** (participant-OI writer live 5 rows 2026-07-01 + 270-day backfill + consolidated FII/DII cash leg + 2 Mon–Fri AWS cron lines; participant OI NSE-only, cash consolidated NSE+BSE+MSEI, BSE participant stub dropped; new tables `participant_oi_daily`/`fii_dii_cash_daily`/`v_participant_oi_latest`). **ENH-07 A CLOSED (no-op) / B SHIPPED-Measure** Part-1 + Part-4 reconciled + three Phase-2 commits `894332a→cd7078d→0f997c7` (`measure_rate_sensitivity.py`) documented. No new ADR (Rule 10 bar not met). |
| 2026-07-04 | ENH-116 + ENH-117 | S64 ENH-116 BUILT+DEPLOYED end-to-end + ENH-117 FILED | 43176b8→21b08d9→cbbe81e→62cd2de→0ff8c04→7250b11→185c48e→dae1799→1da0af6→1be5239→61df758→61ab702 | **ENH-116 BUILT + DEPLOYED end-to-end (backend):** `market_environment_snapshots` + `expiry_outcomes` (65-row seed) + `v_expiry_base_rates`; compiler L1+L2+L3 + reconcile v2 + Phase-B receipt; idempotent reconciler; forward-accrual labeler; observability; three MERDIAN-AWS crons `0 16`/`15 16`/`55 3`. Marketview v5 six-page terminal + public TLS/Google-auth domain marketview.meridianalpha.in. **ENH-117 FILED** (branded sign-in, P3). ENH-115 P2 subsumed into Marketview v5 + Lens 3 wired. ENH-07A Phase-2 rate-floor `max(DTE,25)/365` committed (`21b08d9`). TD-S62-NEW-2 RESOLVED. No new ADR (Rule 10 bar not met). |
| 2026-07-04→07 | ENH-116 + ENH-117 | S65 ENH-117 client_secret rotation APPLIED (security fold) + ENH-116 intraday-drift banner prompt-ready + anon-grants SQL / 5 Lovable prompt docs staged | (S65 — 0 confirmed commits) | **ENH-117:** rotated the exposed Google OAuth `client_secret` via a NEW client (changes both `client_id`+`client_secret`); `/etc/oauth2-proxy.cfg` updated on `i-0878c118835386ec2`; `oauth2-proxy` `active (running)` PID 710516 @ 2026-07-04 08:05:42 UTC; login-verify + old-client delete + non-allow-list denial test pending; branded sign-in page stays P3. **ENH-116:** intraday-drift (live-vs-settled) banner prompt ready for meridian-connect (deploy pending); the S64-carried console anon-grants SQL (`sql/2026-07-03_enh116_console_anon_grants.sql`) + Lovable prompt docs staged — doc count corrected 3→5 and all five reproduced+homed `docs/lovable_prompts/`. No new ENH; no new ADR (Rule 10 bar not met); Scope unchanged ENH-01..ENH-117. |
| 2026-06-19 | — | S57 register sync | 963b062 | ENH-02 +ΔPCR/strike-PCR fold; ENH-07 +CoC/basis-velocity fold; ENH-02/07 **COMPLETE→IN PROGRESS** (stale v7 bulk-flip corrected); +ENH-115 FII/DII participant positioning (PROPOSED, ADR-018-supervised source); +ENH-SDM structural-divergence monitor (PROPOSED, ADR-018 D4); register dual-structure inconsistency filed as TD-S57-NEW-3. |
| 2026-10-05→06 | ENH-133 | S90 / AM-1 — ENH-133 applied + wired + reconciler; agentic layer Stage 0 tracked in the roadmap, not here | `38a0a84`…`ca79717` | ENH-133 table, writer and reconciler live (front leg only, S90-B). The agentic-layer items (R0.x / R1.x / R2.x) are roadmap-local IDs in `docs/research/s90_agentic/agentic_layer_roadmap_S90.md`; none minted an ENH id. |

## Part 6 -- Archive References

Historical registers are preserved under `docs/registers/archive/`:

- `MERDIAN_Enhancement_Register_v1.md` (2026-03-31)
- `MERDIAN_Enhancement_Register_v2.md` (2026-04-03)
- `MERDIAN_Enhancement_Register_v3.md` (2026-04-09)
- `MERDIAN_Enhancement_Register_v4.md` (2026-04-11)
- `MERDIAN_Enhancement_Register_v5.md` (2026-04-12)
- `MERDIAN_Enhancement_Register_v6.md` (2026-04-13)
- `MERDIAN_Enhancement_Register_v7.md` (2026-04-13, v8-appended 2026-04-19)
- `MERDIAN_Enhancement_Register_v6_V18H_v2.md` (V18H_v2 session artifact, pre-Rule-5 renumbering)

Each archive file is the committed state at its version. This unified file is the living register going forward.

---

*MERIDIAN Enhancement Register -- unified 2026-04-19, updated 2026-04-20 -- do not version the filename.*


---

# Deltas pending merge into v8

# MERIDIAN Enhancement Register — Delta 2026-04-21

**Purpose:** Addendum to Enhancement Register v7 covering Session 3+4 of 2026-04-21. To be merged into v8 during next documentation debt closeout.

**Context:** Enhancement Register v7 on disk stops at ENH-59 (2026-04-13). Sessions between 2026-04-13 and 2026-04-21 added ENH-60 through ENH-74+ which are referenced in code comments and commits but not yet in the register. This delta captures tonight's additions only. Full v8 overhaul to cover the ENH-60..71 gap deferred to a future session.

---

## ENH-72 — ExecutionLog Write-Contract Propagation (9 of 9 critical scripts) — CLOSED 2026-04-21

| Field | Detail |
|---|---|
| Status | **COMPLETE** — all 9 targets |
| Sessions | 2 (base layer), 3 (targets 1-5), 4 (targets 6-9) |
| Updated | 2026-04-21 |
| Authority | V19 §15 governance rule `script_execution_log_contract` |

**What this programme delivered:**

Every production script in the 5-minute pipeline now records each invocation to `script_execution_log` with:
- `exit_reason` classification (SUCCESS, DATA_ERROR, DEPENDENCY_MISSING, TOKEN_EXPIRED, HOLIDAY_GATE, SKIPPED_NO_INPUT)
- `contract_met` boolean (actual writes ≥ expected floor)
- `duration_ms` timing
- Structured `notes` for operator triage (symbol coverage, feature flags, subsystem degradation)
- `error_message` for failure triage

**Scripts instrumented:**

| # | Script | Contract | Commit |
|---|---|---|---|
| 1 | ingest_option_chain_local.py | {option_chain_snapshots: 50 or 8 by mode} | 3a22735 |
| 2 | compute_gamma_metrics_local.py | {gamma_snapshots: 1} via set_symbol helper | d676a73 |
| 3 | compute_volatility_metrics_local.py | {volatility_snapshots: 1} via set_symbol | 2173002 |
| 4 | build_momentum_features_local.py | {momentum_snapshots: 1} | 74e15a0 |
| 5 | build_market_state_snapshot_local.py | {market_state_snapshots: 1} | 70df409 |
| 6 | build_trade_signal_local.py | {signal_snapshots: 1}, ict_failed/enh06_failed flags, action in notes | b3d88fa |
| 7 | compute_options_flow_local.py | {options_flow_snapshots: 1} floor, partial-success tolerant | 1e75a74 |
| 8 | ingest_breadth_intraday_local.py | {equity_intraday_last: 100}, 4-layer guard → HOLIDAY_GATE | dd66076 |
| 9 | detect_ict_patterns_runner.py | {ict_zones: 0} floor, non-blocking exit 0 preserved | f121fca |

**Production validation (2026-04-21 trading day, live):**
- 1,871 total invocations logged across targets 1-5 during full session
- 5 failures (~99.7% clean rate)
- Failures classified correctly: 3 DATA_ERROR (Dhan timeouts), 2 incidental
- Final cycle 15:27 IST clean shutdown

**Critical behaviour decisions baked in:**
- `action=DO_NOTHING` is NOT a failure — it's a reasoned decision. contract_met=true for all successful decisions including DO_NOTHING.
- `trade_allowed=False` is NOT a failure — it's a gate firing. contract_met=true.
- Detector "no patterns found" (ict_zones floor=0) is NOT a failure — patterns are rare events.
- HOLIDAY_GATE exits (CalendarSkip) record cleanly instead of crashing.

**Remaining known contract hazards (out of ENH-72 scope):**
- signal_snapshots, volatility_snapshots use INSERT not UPSERT — duplicate (symbol, ts) would 23505. Latent; no production repro.
- ENH-72 instrumented everything but did NOT refactor the underlying write operations. Contracts audit data flow, not trade logic.

---

## ENH-37 ADDENDUM — 1H zone trigger made data-driven (supersedes is_hour_boundary time-window check)

| Field | Detail |
|---|---|
| Parent | ENH-37 (ICT Pattern Detection Layer) |
| Updated | 2026-04-21 |
| Trigger | OI-27 (1H zones never triggered in production) |
| Commit | d15c494 |

**Problem:** Original `is_hour_boundary()` in `detect_ict_patterns_runner.py` returned True only when `minute < 3`. Production runner cycle schedule (5-min offset from 09:14 start) never lands in minutes 0-2. Result: `detect_1h_zones` never called, `ict_htf_zones` had ZERO rows with timeframe='H' across the entire life of the pipeline.

**Fix:** Replaced time-window check with `should_rebuild_1h_zones(sb, symbol)`. Queries `ict_htf_zones` directly for existing H-timeframe rows in current hour. Rebuilds if none found. Works for any cycle schedule (whether :00/:05/:10 or :14/:19/:24). Idempotent upsert means re-firing would be harmless, but the check prevents wasted work. Fails open on query error.

**Verification:** 4 1H zones now visible in ict_htf_zones (first time ever in production). PDH/PDL for both NIFTY and SENSEX from today's session. No BULL_OB/BEAR_OB/BULL_FVG detected today because hourly moves didn't cross the 0.40% OB_MIN_MOVE_PCT threshold — that threshold is calibration, separate from this fix.

**Secondary fix (same commit):** `build_ict_htf_zones.py` had `if __name__ == "__main__": main()` positioned mid-file at line 559, before `detect_1h_zones` was defined at line 600+. CLI `python build_ict_htf_zones.py --timeframe H` crashed with NameError. Runner path via `from build_ict_htf_zones import detect_1h_zones` was unaffected. Moved `__main__` block to end of file.

---

## ENH-38 ADDENDUM — expiry lookup source changed to option_chain_snapshots

| Field | Detail |
|---|---|
| Parent | ENH-38 (Live Kelly Tiered Sizing) |
| Updated | 2026-04-21 |
| Trigger | OI-26 (SENSEX dte=-54d, NIFTY dte=252d observed) |
| Commit | 49c5e3c |

**Problem:** Kelly sizing input `dte_days` was computed via `build_expiry_index_simple(sb, inst_id) → nearest_expiry_db(trade_date, index)` in `merdian_utils.py`. The index was built by sampling `hist_option_bars_1m.expiry_date` at hardcoded monthly dates spanning 2025-04-01 through 2026-03-03. On 2026-04-21 the entire hardcoded window was in the past, producing a stale index with no future expiries. `nearest_expiry_db` fell through to `expiry_index[-1]` returning historical expiries, producing impossible DTEs (SENSEX -54d, NIFTY 252d).

**Fix:** New function `get_nearest_expiry(sb, symbol)` reads the latest `option_chain_snapshots.expiry_date` directly. This field is written every 5-minute cycle by `ingest_option_chain_local.py` from Dhan's live option chain response. Dhan itself handles NSE holiday-driven expiry shifts (Thursday holiday → Wednesday expiry, etc.) natively in its API, so the value is always correct without a local calendar.

**Architectural principle:** Don't re-implement calendar logic that the upstream broker API already handles correctly. Use the authoritative source.

**Retired (no current callers, kept for audit trail):**
- `build_expiry_index_simple()` — DEPRECATED
- `nearest_expiry_db()` — DEPRECATED
- ENH-63 `_EXPIRY_INDEX_CACHE` dict — REMOVED

**Smoke validation:**
- NIFTY dte=0d (correct — NIFTY weekly expires Tuesday 2026-04-21, today)
- SENSEX dte=2d (correct — SENSEX weekly expires Thursday 2026-04-23)

---

## ENH-63 — Expiry Index Cache

| Field | Detail |
|---|---|
| Status | **RETIRED 2026-04-21** (superseded by ENH-38 addendum) |

Original purpose: cache `build_expiry_index_simple()` output across cycles to avoid 12 paginated queries per call. Removed with OI-26 fix — the whole expiry index approach is obsolete, replaced by single-query `get_nearest_expiry()` reading the authoritative `option_chain_snapshots.expiry_date`.

---

## Non-Enhancement Fix: OI-24 (ICT schema mismatch)

| Field | Detail |
|---|---|
| Type | Bug fix (documented here because OI Register v7 is permanently closed) |
| Updated | 2026-04-21 |
| Commit | f121fca (folded into ENH-72 target 9) |

**Problem:** `detect_ict_patterns_runner.py` `load_atm_iv()` queried `market_state_snapshots.market_state` — a column that doesn't exist. The table stores features as separate JSONB columns (`volatility_features`, `gamma_features`, etc.). Original script's tail `sys.exit(0)` on any exception had silently masked this error in production for an unknown duration.

**Fix:** `load_atm_iv()` now reads `volatility_features.atm_iv_avg` directly — matches how `build_trade_signal_local.py` consumes the same field. Entire function body wrapped in try/except returning None (atm_iv is an optional input for the detector; downstream uses fallback thresholds).

**Why this matters beyond the immediate fix:** This is exactly the kind of silent degradation ENH-72 was designed to surface. Pre-instrumentation, the pipeline logged "all green" while a critical enrichment was failing. Post-instrumentation, the failure surfaced in `script_execution_log` as `exit_reason=DATA_ERROR` with the specific error message — we could see and fix it within one session.

---

*Delta document 2026-04-21 — to merge into Enhancement Register v8 at next full documentation update.*

---

### ENH-73a: Tradable signal alerts via existing pipeline alert daemon (extends ENH-73)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-04-26 (Session 9 wave 2)** |
| Type | Operational extension of ENH-73 |
| Parent | ENH-73 (Dashboard truth + alert daemon contract-violation rules) |
| Area | OPS / Observability |
| Session | 9 wave 2 |
| Commit | `<hash>` (Session 9 wave 2 commit batch) |

**Context.** ENH-73 deployed Session 8 with name "pipeline alert daemon" but implementation alerted only on infrastructure failures from script_execution_log (TOKEN_EXPIRED, DATA_ERROR, DEPENDENCY_MISSING, RUNNING, contract-violated SUCCESS). It did not poll signal_snapshots. Empirical evidence Session 9: 1,017 BUY_PE rows + 1 BUY_CE row produced over 21 trade days; only 3 PE rows had trade_allowed=true; operator reported never having seen any of them surface in real time. Combined with merdian_live_dashboard.py overwriting any displayed signal every ~3 minutes (limit=1, latest-cycle query), zero operator-facing surface existed for "actionable signal just occurred."

**Implementation.** Two-step patch on `merdian_pipeline_alert_daemon.py`:

1. `fix_enh46a_signal_alerts.py` — added SIGNAL_ALERT_ACTIONS constant, fetch_new_tradable_signals(), format_signal_alert(), run_signal_cycle() with own watermark (`last_alerted_signal_ts`). Hooked into both cmd_daemon main loop and cmd_once for testability.
2. `fix_enh46a_init_bug.py` — discovered post-deploy that the original patch placed signal-watermark init INSIDE init_watermark_if_missing() AFTER the early-return-on-existing-state guard. Result: warm restarts silently skipped signal-watermark init. Refactored into separate `init_signal_watermark_if_missing()` called independently from cmd_daemon, cmd_once.

**Note on naming.** Filed in working notes as "ENH-46-A" because the working filename `fix_enh46a_signal_alerts.py` predated the ID resolution. Live register ID is **ENH-73a** because semantically this extends ENH-73's scope. Patch script filenames retained for git history continuity.

**Verified live.** Synthetic INSERT into signal_snapshots with action='BUY_PE', trade_allowed=true → Telegram delivered within poll cycle. Watermark advanced. signal_alerts_sent_total counter incremented. Daemon PID 19636 (relaunched after patch).

**Files changed.**

- `merdian_pipeline_alert_daemon.py`: +5,566 bytes (across both patches).
- `runtime/pipeline_alert_state.json`: schema extended with `last_alerted_signal_ts`, `signal_alerts_sent_total`, `last_signal_alert_at`.
- Backups preserved at `.pre_enh46a.bak` and `.pre_enh46a_initbug.bak`.

**Caveats.**

- Surfaces every trade_allowed=true cycle, not just transitions. In a SHORT_GAMMA window producing 38 PE cycles in 2 hours, operator receives 38 alerts. Rate-limiting / dedup not yet implemented; may add if alert fatigue becomes an issue.
- BUY_PE trade_allowed=false rows (1,014 of 1,017 historical) NOT alerted. By design — those are gated downstream and not actionable.

**Related TDs filed Session 9 wave 2:**

- TD-027 (S4): Alert daemon scope drift — file is named for one job, now does two.
- TD-028 (S3): `merdian_pm.py` silent fail on unknown name — discovered during ENH-73a daemon restart.

**History:** 2026-04-26=SHIPPED end-to-end with synthetic verification.

---

### ENH-73b: Dashboard latched-signal panel (DEFERRED)

| Field | Detail |
|---|---|
| Status | **PROPOSED 2026-04-26 (Session 9 wave 2). Deferred pending ENH-73a live evaluation.** |
| Type | Operational; alternative surface to ENH-73a |
| Parent | ENH-73 (Dashboard truth + alert daemon contract-violation rules) |
| Area | OPS / Dashboard |
| Session | 9 wave 2 (filed) |

**Context.** merdian_live_dashboard.py displays only the latest signal_snapshots row per symbol (limit=1 query, no trade_allowed filter). Tradable signals overwrite within ~3 minutes per cycle. Operator looking at dashboard during a SHORT_GAMMA window may still miss the alert.

**Why deferred.** ENH-73a's Telegram path push-notifies the operator's phone. If A meets operational need in practice, B may be unnecessary entirely. Re-evaluate after first live SHORT_GAMMA window with ENH-73a in production.

**If proceeded later.** Add a second panel ("Latest Tradable Signal") that latches the most recent action != DO_NOTHING AND trade_allowed=true row per symbol with T+30m retention (matches documented exit horizon). ~50-100 lines HTML/JS in merdian_live_dashboard.py.

**History:** 2026-04-26=PROPOSED, deferred.


---

## Session 13 New ENH Entries (2026-04-29)

### ENH-84 — Dashboard "Refresh Zones + Pine" Button (intraday)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-04-30 (Session 14, with hotfix)** |
| Priority | 1 |
| Session filed | Session 13 (2026-04-29) |
| Goal | Add a button to the MERIDIAN signal dashboard that: (1) calls `build_ict_htf_zones.py --timeframe H` to rebuild hourly zones, (2) calls `generate_pine_overlay.py` to regenerate the Pine file, (3) serves the updated `.pine` file for one-click copy-paste into TradingView. Enables intraday zone refresh without manual CLI. |
| Type | Code — small. Dashboard endpoint + button. |
| Blocker | None. |
| Note | TradingView Pine cannot receive live data pushes (sandboxed). This is the practical near-term solution. Full intraday charting in MERIDIAN dashboard (TradingView Lightweight Charts) is ENH-87 candidate. |
| Patch | `fix_enh84_refresh_zones_pine_button.py` — added 🔄 REFRESH ZONES button to topbar after PINE OVERLAY + GET endpoint `/refresh_and_download_pine` that subprocess-runs `build_ict_htf_zones.py --timeframe H` (60s timeout) then calls `_gen_pine(sb)` and serves `merdian_ict_htf_zones_refreshed.pine`. Two anchors. ast.parse PASS. |
| Hotfix | `fix_enh84_hotfix_sys_executable.py` — initial deploy used `sys.executable` for the subprocess call. Dashboard had no `import sys` at module level (only `import sys as _sys` deep inside `build()`), so `sys` was undefined at endpoint scope. Hotfix replaces `sys.executable` with bare `"python"`. Lesson: grep imports in target file at module level before writing endpoint code that references module attributes. |
| Live verification | Post-hotfix: button visible in topbar, endpoint returns Pine file, operator pasted into TradingView showing 21 zones (`MERDIAN HTF | SENSEX | 21 zones | entry-band | 2026-04-30`). Dashboard zombie-listener pattern surfaced during deploy (PIDs 32052, 24764 both bound to port 8766 simultaneously); operator pattern: `netstat -ano | findstr :8766 | findstr LISTENING` → `taskkill /F /PID <pid>` for each, restart. |

---

### ENH-85 — PO3 Session Direction Lock (anti-flip-flop)

| Field | Detail |
|---|---|
| Status | **PROPOSED-DEFERRED (pending Exp 43)** |
| Priority | 1 |
| Session filed | Session 13 (2026-04-29) |
| Goal | Prevent ENH-55 `ret_session` momentum opposition from flipping `direction_bias` intraday on confirmed PO3 session days. On PO3_BEARISH days, lock direction BEARISH for the session; on PO3_BULLISH days, lock BULLISH. Eliminates random BUY_CE signals appearing between BUY_PE signals when spot briefly crosses the session open price. |
| Evidence | Observed 2026-04-29: 12:01 IST BUY_PE → 13:10 IST BUY_CE (spot briefly above open) → 13:51 IST BUY_PE. Mechanically caused by `ret_session` sign change, not genuine reversal. |
| Blocker | **Exp 43 (Signal Direction Stability) must be run first.** Markets do genuinely reverse intraday. A hard lock prevents adapting to those reversals. Need backtested stability criterion (persistence filter, hysteresis, or slower momentum anchor) before implementing. |
| Build built and reverted | `build_trade_signal_local.pre_enh85.bak` on disk. Do NOT re-apply without Exp 43 backing. |

---

### ENH-86 — Dashboard WIN RATE Section Redesign

| Field | Detail |
|---|---|
| Status | **SHIPPED v1 2026-04-30 (Session 14). v2 (BLOCKED/ALLOWED visual prominence) DEFERRED.** |
| Priority | 1 |
| Session filed | Session 13 (2026-04-29) |
| Goal (original combined) | Current WIN RATE table mixes signal quality, execution tiers, and historical WR into one opaque block. Redesign into two separate visual sections: (A) Signal quality — pattern, condition, historical WR, EV, N. (B) Execution — tier, lots, BLOCKED/ALLOWED shown prominently. Remove tier from signal quality display entirely. BLOCKED/ALLOWED should be the most prominent element in execution, not buried in a table row. |
| Type | Code — medium. Dashboard HTML/JS changes. |
| Blocker | None. |
| **v1 scope (SHIPPED)** | WIN RATE legend extended from 5-column to 7-column: added EV (per-trade) and N (sample size) columns. New LIVE rows added at top of legend for E4 (BEAR_OB MIDDAY+PO3_BEARISH 88.2% N=17 +116.5pts SENSEX) and E5 (BULL_OB AFT+PO3_BULLISH SENSEX 73.7% N=19 +35.5pts). Existing pattern rows (BEAR_OB MORNING 100% N=9 +81.2%; BULL_OB DTE=0 100% N=20 +121.4%; BULL_FVG HIGH+DTE=0 87.5% N=12 +58.9%; BEAR_OB MOM_YES 83% N=23 +56.1%) backfilled from MERDIAN_Experiment_Compendium_v1; remaining rows display `—` honestly where data wasn't available. |
| **v1 patch** | `fix_enh86_winrate_redesign_v1.py` — three anchor replacements: (1) `WIN_RATES` list extended from 5-tuple to 7-tuple; (2) `legend_rows()` 7-col unpack emitting EV+N td cells (colspan 5→7); (3) `<thead>` updated 5→7 columns. Live verified after hard refresh + zombie-listener kill. |
| **v2 scope (DEFERRED)** | Signal quality vs Execution visual separation. BLOCKED/ALLOWED moved out of table-row context into a prominent execution panel element (banner, large badge, or border-highlighted card). Tier removed from signal quality display. Removes the original conflation issue but is structurally a bigger UI change. Not blocking; legend now carries EV+N which was the highest-value information gap. |
| **v2 trigger** | Operator decides v2 priority based on usage — if BLOCKED/ALLOWED conflation continues to cause misreads, escalate; otherwise the v1 EV/N visibility may be sufficient. |

---

### Exp 43 — Signal Direction Stability (filed Session 13)

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Session filed | Session 13 (2026-04-29) |
| Question | What is the minimum stability criterion for `direction_bias` before a MERIDIAN signal should be trusted? How often does `direction_bias` flip intraday, and when it flips, is it associated with genuine reversals or noise? |
| Motivation | ENH-55 `ret_session` crosses zero whenever spot oscillates around session open, producing spurious direction flips (BUY_CE between two BUY_PEs on 2026-04-29). Need empirical backing before implementing ENH-85. |
| Approach options | (1) Persistence filter: require N consecutive cycles same direction (query: how often does direction stay stable ≥3 cycles before a signal fires?). (2) Slower anchor: use ret_30m or ret_60m instead of ret_session for V4 direction. (3) Hysteresis: require stronger threshold to flip back (e.g. 0.15% not 0.05%). (4) PO3 as soft prior: weight confidence ±N when PO3 agrees/disagrees rather than hard lock. |
| Data source | `hist_pattern_signals` + `hist_market_state` (ret_session per bar). Cross-reference direction flips with T+30m outcomes. |
| Output | Empirical answer to: "does holding direction stable improve WR vs allowing ENH-55 full rein?" If yes, implement ENH-85 with the winning criterion. |


---

### ENH-78 — DTE<3 PDH sweep → current-week PE rule

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-04-30 (Session 14)** |
| Priority | 1 |
| Session filed | Session 11 (2026-04-28, Exp 35D PASS) — formally added to register Session 14. |
| Session shipped | Session 14 (2026-04-30) |
| Goal | When PO3_BEARISH session bias confirmed AND DTE is 1 or 2 AND signal action is BUY_PE: lift the standard DTE<=1 confidence penalty (was -12 conf points + "DTE gate" caution) and treat as a high-conviction current-week PE setup. Tag with explicit stop rule. |
| Evidence | Exp 35D — PDH DTE<3 current-week PE: 90.9% EOD WR (N=11), +125% mean SENSEX option return. Current-week beats next-week on this rule. |
| Type | Code — small. Single guarded block in `build_trade_signal_local.py` before `return out, flags`. |
| Logic | If `po3_session_bias=PO3_BEARISH AND 1<=dte<=2 AND action=BUY_PE`: DTE=1 — reverse -12 confidence penalty, remove "DTE gate" cautions, add stop rule "40% premium OR PDH reclaim", set `out["raw"]["enh78_triggered"]=True/dte/stop_note`. DTE=2 — same but tagged "confirmed" (no original gate to reverse since 2 was already allowed by base logic). |
| Stop rule rationale | Premium-based stop (40%) protects against opening-print decay on DTE=1; PDH reclaim is the structural invalidation (sweep failed, no continuation). Either trigger exits. |
| Patch | `fix_enh78_dte_lt3_pe_rule.py` — single ENH-78 block insertion before `return out, flags`. CRLF auto-detect. |
| Validation | ast.parse PASS + 5 functional scenarios verified: (1) DTE=1 BEAR PO3_BEARISH BUY_PE → triggered, conf reversed; (2) DTE=2 same → triggered as confirmed; (3) DTE=3 → not triggered; (4) PO3_NONE → not triggered; (5) action=BUY_CE → not triggered. |
| Live verification | Smoke test post-apply ran clean. Live ENH-78 trigger pending — requires PO3_BEARISH session day with DTE<=2 — natural verification within 1–2 weeks. |
| Carries | TD-044 fix (Session 14) ensures ENH-76/77 dict-sync — relevant because ENH-78 reads `action` after ENH-76/77 may have set `out["action"]`. Without TD-044, ENH-78 would have triggered against stale `action=BUY_PE` even when ENH-76 supposedly blocked. With TD-044, the gate ordering is sound. |

---

### ENH-79 — PWL weekly sweep detection + signal entry rules

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Priority | 1 |
| Session filed | Session 11 (2026-04-28, Exp 39B PASS) — formally added to register Session 14. |
| Session target | Session 15 (primary build target) |
| Goal | Detect PWL (Previous Week's Low) weekly sweep at start of new trading week, persist daily session bias, gate appropriate ATM CE entry signals on the sweep day or next 1–2 days. Mirrors PO3 daily session bias detection (ENH-75) but at weekly cadence. |
| Evidence | Exp 39B — PWL refined weekly: 76.9% EOW WR (N=13), T+2D mean +534pts SENSEX (E6). Subset E7 — PWL weekly + daily PDL confluence: 100% conf-day WR (N=5), highest conviction signal in research set but smallest N. |
| Sub-decisions pending operator confirmation | (1) Storage shape — Option A: column on `market_state_snapshots` (per-cycle, redundant). Option B (recommended): new table `weekly_sweep_state(symbol, trade_date, weekly_sweep_bias, daily_pdl_confluence, swept_pwl_value, prev_week_range, detected_at, raw)` keyed `(symbol, trade_date)`. (2) Detection time — Option A: 08:50 IST pre-market (analyses yesterday's close, reflects sweep that completed in last session). Option B: 15:35 IST EOD (detects today's sweep for tomorrow's trade). Compendium implies pre-market 08:50 detection. (3) E6 vs E7 — Option A: ship E6 detection, E7 emerges as a confluence flag. Option B: ship E7 only (highest WR, smallest N). Option C (recommended): ship E6 with `daily_pdl_confluence` boolean flag — signal engine handles both, tags confluence case for higher-conviction sizing. |
| Default plan | New table `weekly_sweep_state` per Option B; new script `detect_weekly_sweep_bias.py` modeled on `detect_po3_session_bias.py` runs 08:50 IST daily; new Task Scheduler entry `MERDIAN_WeeklySweep_0850`; helper `_get_weekly_sweep_bias()` in `build_trade_signal_local.py` (mirroring `_get_po3_bias()`); entry gating logic for E6 + E7 confluence flag — when `weekly_sweep_bias=BULLISH` AND it's the sweep day's EOD or T+1/T+2, allow next-week ATM CE; if `daily_pdl_confluence=True`, tag for higher-conviction sizing. |
| Caveat | Entry trigger "sweep day EOD" differs from MERIDIAN's existing intraday cycle entry triggers. May require a separate alert path (e.g. a daily 15:35 IST evaluation gate that fires Telegram if conditions met) rather than firing through the regular intraday signal cycle. Worth flagging in design phase. |
| Forbidden ground | Do NOT replicate ENH-85 mistake (build before research). Operator approval of sub-decisions before code. |



---

### ENH-87 — `hist_pattern_signals` deprecation review (move research to live-detector replay pattern)

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Priority | 2 |
| Session filed | Session 16 (2026-05-03) |
| Session target | Session 17 / 18 — decision-only first session, then 2-3 sessions to migrate consumers if approved |
| Goal | Deprecate `hist_pattern_signals` (the 5m-batch detector path) as a research scaffold, in favour of the live-detector replay pattern demonstrated by Session 16's `experiment_15_with_csv_dump.py` + `analyze_exp15_trades.py` workflow. |
| Motivation | Three accumulated integrity issues with `hist_pattern_signals`: (1) `ret_30m` column has 4.7-5.0% agreement with locally-computed forward return across 3 cohorts (TD-054 expanded), 30% NULL — every research finding using `ret_30m` directly is suspect. (2) `ret_60m` uniformly 0 across all rows (TD-054). (3) Bull-skew is structural to this code path (TD-056) — produces 5.6x BULL/BEAR_FVG ratio in NIFTY DOWN regime. Plus: the live trading pipeline does NOT consume `hist_pattern_signals` — it reads `signal_snapshots` from `build_trade_signal_local.py` which uses the live 1m detector path. So `hist_pattern_signals` is research scaffolding, not production state. The Session 16 finding that `experiment_15_pure_ict_compounding.py` (live-detector replay, 1m bars, ICTDetector running per bar) replicates Compendium headlines within 2-3pp on 231 trades demonstrates that the same research questions are answerable on the live-detector cohort with better integrity. |
| Approach options | **(A) Hard deprecate.** Stop running `build_hist_pattern_signals_5m.py`. Migrate any active research that depends on it to the live-detector replay pattern. Mark table read-only "research-archive only, do not trust column values, do not extend." TD-054 / TD-055 / TD-056 close as wontfix-by-deprecation. **(B) Fix and keep.** Diagnose `ret_30m`/`ret_60m` column population, fix at source (signal builder or upstream `hist_market_state`), backfill via signal rebuild. Investigate bull-skew (TD-056 Phase 1). 2-3 sessions of work. **(C) Coexist.** Keep table for historical research (Sessions 1-13 experiments still in Compendium reference it), explicitly tag any new research as "live-detector replay required" — don't allow new findings on `hist_pattern_signals` cohort without parallel live-cohort verification. |
| Recommendation | **Option C in the short term, Option A long-term.** Don't drop the table now (existing Compendium entries reference it; auditing those would take a session). But require new research to use live-detector replay pattern. Migrate downstream consumers (research dashboards, `merdian_signal_dashboard.py` if it reads from this table — needs check) gradually. Re-evaluate hard deprecation in 3-6 months when no live consumers depend on it. |
| Cost | Option C: ~0.5 session to add migration guidance to CLAUDE.md and tag new-research workflow. Option A (eventual): 2-3 sessions to migrate all consumers + drop table. |
| Forbidden ground | Do NOT delete the table or stop the builder until downstream consumers verified migrated. Hard deprecation in middle of production migrations creates orphan-data audit trail issues. |

---

### ENH-88 — BULL_FVG production routing requires recent BULL_OB context (90 min lookback) — SHIPPED Session 26, 2026-05-10

| Field | Detail |
|---|---|
| Status | **COMPLETE (SHIPPED 2026-05-10 Session 26)** |
| Priority | 1 |
| Session filed | Session 16 (2026-05-03) |
| Session built | Session 17 (BUILT NOT DEPLOYED — `_PATCHED.py` in working tree, gated on Mon BULL_OB live data confirmation) |
| Session shipped | Session 26 (2026-05-10) — commit `8407169` |
| Goal | Patch `build_trade_signal_local.py` to skip BULL_FVG signals UNLESS a BULL_OB signal fired in the same symbol within the last 90 minutes. Standalone BULL_FVG = SKIP. Clustered BULL_FVG = full sizing. |
| Evidence | Section 18 of `analyze_exp15_trades.py` on Session 16 live-cohort 231-trade CSV: BULL_FVG with recent BULL_OB at 90-min lookback (N=64) WR 57.8% [44.4, 70.5], vs standalone BULL_FVG (N=91) WR 45.1% [35.2, 55.5] — **+12.8pp lift**. At 60-min lookback: clustered N=57 WR 54.4%, standalone N=98 WR 48.0% — +6.4pp lift. At 30-min lookback: +1.0pp lift only. Standalone BULL_FVG pooled across full year is statistically a coin flip (Section 9: N=155, WR 50.3%, CI [42.5, 58.1] spans 50%). The cluster effect transforms a coin flip into a real edge. |
| Build | `build_trade_signal_local.py` modified by `patch_s26_enh88_deploy.py` — adds two chunks: (1) module-level `ENH88_LOOKBACK_MIN: int = 90` + helper `_has_recent_bull_ob(sb, symbol, current_ts_iso, lookback_min=90)` after the `# -- end ENH-75 helper` anchor; (2) ENH-88 gate block before `return out, flags` — when `out.get("ict_pattern") == "BULL_FVG" and action == "BUY_CE"`, query `signal_snapshots` for BULL_OB in last 90min same symbol with `trade_allowed=True`. ALLOW (proceed) or BLOCK (action=DO_NOTHING, trade_allowed=False, three-site sync of action + trade_allowed + out{}). Sets `out["raw"]["enh88_decision"] = "ALLOW"\|"BLOCK"` for telemetry. |
| Lookback choice | 90 min — strongest-evidenced lift in Session 16 Section 18. Configurable via module-level constant `ENH88_LOOKBACK_MIN`. |
| Validation | `ast.parse()` PASS post-patch. Smoke test 2026-05-10 (Sunday non-trading day): both NIFTY+SENSEX `_has_recent_bull_ob` returned False as expected (no Sunday data); no errors; ENH88_LOOKBACK_MIN imported as 90. Live verification deferred to first BULL_FVG signal post-Mon 2026-05-12. |
| Asymmetry preserved | BEAR-side anti-clusters NOT mirrored. Per Session 16 Section 18 BEAR_FVG analysis (filed as ENH-90 candidate): BEAR_FVG with recent BEAR_OB at 90-min lookback shows -16.5pp anti-edge (anti-cluster, opposite direction to BULL effect). BEAR_FVG signals ship without cluster gate; ENH-90 deferred for N expansion. |
| Production data baseline | TD-101 fix (Session 26 commit `3cb84e2`) restored ret_session population starting Mon 2026-05-12; signal_snapshots BULL_OB writes were unaffected by the TD-101 silent failure (BULL_OB does not gate on ret_session). The S17→S26 deployment delay was warranted by the Phase α Q1+Q2 architecture conversation in S25 + S26's TD-080 + TD-079 priorities; the gate's input data path was always live. |
| Cross-reference | TD-058 (BEAR_FVG live emission) was the original gate for symmetric BEAR_FVG version of ENH-88; status post-Session 17 should be confirmed. ENH-90 (BEAR_FVG anti-cluster gate) is the asymmetric BEAR-side instance per Session 16 evidence; remains CANDIDATE pending N expansion. |

**Mon 2026-05-12 verification SQL (P0b S27):**
```sql
SELECT
    COUNT(*) FILTER (WHERE ict_pattern = 'BULL_FVG' AND action = 'BUY_CE')        AS bull_fvg_signals,
    COUNT(*) FILTER (WHERE raw->>'enh88_decision' = 'ALLOW')                       AS enh88_allow,
    COUNT(*) FILTER (WHERE raw->>'enh88_decision' = 'BLOCK')                       AS enh88_block
FROM signal_snapshots
WHERE ts >= CURRENT_DATE;
-- Expect: enh88_allow + enh88_block = bull_fvg_signals (every BULL_FVG BUY_CE records a decision)
```

**History:** v7=PROPOSED Session 16 (2026-05-03) | Session 17 (2026-05-03)=BUILT NOT DEPLOYED (`_PATCHED.py` in working tree, gated on Mon BULL_OB live data confirmation) | **Session 26 (2026-05-10)=COMPLETE (SHIPPED, commit `8407169`)**

---

### ENH-89 — ENH-37 MTF context hierarchy redesign or removal (LOW outperforms HIGH)

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Priority | 2 |
| Session filed | Session 16 (2026-05-03) |
| Session target | Session 18+ (lower priority than ENH-88 / TD-058 fixes, since this is a sizing input not a gate) |
| Goal | Redesign or remove MTF context hierarchy in production scoring. Current implementation (HIGH=W zone confluence, MEDIUM=H zone, LOW=no zone) treats higher confluence as higher confidence. Session 16 evidence: this is inverted on OB patterns. |
| Evidence | Section 10 of `analyze_exp15_trades.py` on Session 16 live-cohort 231 trades, Wilson 95% CIs: **BULL_OB|HIGH (D zone) 71.4% N=7, BULL_OB|MEDIUM (H zone) 81.8% N=11 [52.3, 94.9], BULL_OB|LOW (no zone) 87.1% N=31 [71.1, 94.9]**. **BEAR_OB|HIGH 71.4% N=7, BEAR_OB|MEDIUM 100% N=1, BEAR_OB|LOW 100% N=17 [81.6, 100]**. LOW context outperforms HIGH on BOTH OB patterns. The hierarchy as currently built may be filtering away the cleanest signal cohort or boosting confidence on contested-price-action cells. |
| Hypothesis | When a signal triggers in HIGH context (inside a daily zone), the price action is contested — buyers and sellers are both engaged at a known level. The "trade against the zone" logic plays out, but with chop and reduced edge. When a signal triggers in LOW context (no archive-zone confluence), price is in clean expansion — the OB pattern catches a moving market with directional follow-through. Effectively, archive zones may CAUSE the chop they're supposed to identify. Untested but consistent with the data. |
| Approach options | **(A) Annotation-only.** Keep MTF context as informational tag in `signal_snapshots` but do NOT use it as a confidence multiplier or sizing input. Production scoring becomes context-agnostic. Lowest-risk change. ~0.5 session. **(B) Inversion.** LOW becomes "high confidence" tier. Risky — current N=17-31 per cell is enough for direction signal but not enough for magnitude calibration. Could overfit to Session 16 cohort. **(C) Shadow A/B test.** Wire `confidence_score_v2` (inverted hierarchy) into `signal_snapshots` alongside current `confidence_score_v1`. Run both for 4-8 weeks live. Compare per-trade outcomes. Decide based on accumulated live data. ~1 session to wire shadow + 4-8 weeks measurement + 1 session to decide and ship. |
| Recommendation | **Option C — measure before changing production.** Current sizing rule is "wrong" on backtest but live regime may differ. Shadow-mode lets us decide on real data without disrupting current operations. While shadow runs, reduce sizing-multiplier-from-MTF-context magnitudes by half as a hedge against inverted-rule cost. |
| Caveat | Vocabulary alignment must be settled first (TD-057). Current production code uses post-Apr-13 vocabulary (HIGH=D, MEDIUM=H). The "ENH-37 thesis" was filed against pre-Apr-13 vocabulary (HIGH=W, MEDIUM=D). Before redesigning, document which vocabulary is canonical going forward. (Recommend: post-Apr-13, since that's what `detect_ict_patterns.py` produces today.) |
| Cost | Option C: 2 sessions across 4-8 weeks of live measurement. |
| Forbidden ground | Do NOT ship Option B without parallel measurement. N per cell is too small for confidence in the inverted magnitude. |



---

### Exp 44 — Intraday Inverted Hammer Reversal After Cascade (filed Session 14)

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Session filed | Session 14 (2026-04-30) |
| Seed observation | NIFTY 15m on 2026-04-30, ~09:30-10:00 IST: opening cliff drop -300pts, terminal candle was an inverted hammer at the bottom of the move (~23,800 area), next candle tested but did not break below the hammer's range, third candle began the V-recovery to ~24,080 by 12:00 IST. Pattern observed real-time as a structurally clean capitulation reversal. |
| Question | Does an inverted hammer after a sustained intraday cascade, followed by a non-violating range test, predict a reversal large enough to be tradeable at T+30m / T+60m / EOD? Run both the bearish-cascade (long-side reversal) AND bullish-cascade mirror (short-side reversal) sides separately. |
| Hypothesis (bearish side / long entry) | (1) spot drops >=X% from session open within last N bars; (2) candle K is inverted hammer — high-wick >= 2x body, body in lower 1/3, close near low; (3) candle K+1 retests range of K (touches near K's low) but does NOT close below K's low; (4) entry at K+2 open; (5) measure T+30m, T+60m, EOD return. |
| Hypothesis (bullish side / short entry — MIRROR) | (1) spot rises >=X% from session open within last N bars; (2) candle K is hammer/shooting star — low-wick >= 2x body, body in upper 1/3, close near high; (3) candle K+1 retests range of K (touches near K's high) but does NOT close above K's high; (4) entry at K+2 open; (5) measure T+30m, T+60m, EOD return. |
| Specification gaps | (a) X = cascade magnitude threshold? Try {0.3%, 0.5%, 0.7%, 1.0%}. (b) N = look-back window for cascade? Try {10, 15, 20} 5m bars. (c) "near low/high" tolerance — 0.05%? 0.10%? (d) "body in lower/upper" — fixed 1/3 vs ratio. (e) Wick ratio threshold — 2x body vs 3x body. |
| Data source | `hist_spot_bars_5m` 12 months NIFTY + SENSEX, IST window 09:15-15:30 only. Apply TD-029 timezone workaround: `replace(tzinfo=None)`. Apply Bug B4 workaround: filter by time, no `is_pre_market` column. Apply Rule 15: page_size=1000. |
| Outcome metric | T+30m / T+60m / EOD spot return from K+2 entry. Win rate at each horizon. EV per trade in points. Sample size per side (bearish, bullish). |
| Comparison hurdles | If WR < ~70% for either side, edge is not actionable. Need N >= 30 events per side per symbol for statistical power. Compare against existing edges: BEAR_OB MIDDAY+PO3 (88.2% N=17), E1 PDH first-sweep (93.3% N=15) — must beat baseline. |
| Risk of overlap | Pattern may overlap with: (a) E1 PDH first-sweep (similar capitulation+reversal but daily TF); (b) BEAR_OB MORNING (5m TF, 100% N=9 — small N); (c) Wyckoff spring/upthrust (well-documented in TA literature). If found-edge is just a 5m re-expression of E1, the additive value is questionable. |
| Estimated cost | 3-5 hours research time. Single research session. Could fit Session 15 if ENH-79 deferred to Session 16. |
| Today's data point | 2026-04-30 NIFTY 15m candle K ~09:45 IST. Verify candle attributes via `hist_spot_bars_5m` after EOD rollup tomorrow. Treat as live N=1 prior. |
| Forbidden ground | Do NOT cherry-pick threshold values. Use canonical sweep methodology from Exp 29 v2 (full-year sweep, multiple thresholds, report best/worst). Do NOT mix Bearish + Bullish samples — they are independent hypotheses. |
| Output | Compendium entry with N, WR, EV per side per symbol per horizon. Decision: PASS (file as ENH-N), MARGINAL (revisit later), FAIL (rule out). |


---

## Session 15 New ENH Entries (2026-05-02)

No new ENH IDs filed Session 15. Six experiments registered (Exp 44 result, Exp 47, Exp 47b, Exp 50, Exp 50b, ADR-003 Phase 1 result). Two production patches shipped to zone builders, closing TD-S1-BEAR-FVG-DETECTOR (see `tech_debt.md`). ENH-85's design space was reduced by Exp 47b — see status update in Part 1 Status Summary table.

### Exp 44 — Intraday Inverted Hammer Reversal After Cascade (RESULT — FAIL, with TZ-bug caveat)

| Field | Detail |
|---|---|
| Status | **FAIL (with caveat — re-run as Exp 44 v2 with era-aware Rule 16 if revisiting). Resolves PROPOSED state from Session 14 EOD addendum entry above.** |
| Session run | Session 15 (2026-05-01) |
| Script | `experiment_44_inverted_hammer_cascade.py` |
| Sweep grid | 6 cascade thresholds × 4 lookback bars × 2 sides (bull/bear) × 3 horizons (6/12/30 bars) × 2 symbols = 288 cells |
| Decision rule (set Session 14) | PASS = (sym, cas, lb, side, horizon) cell with WR ≥ 70 AND N ≥ 30 |
| Result | **No cell met both thresholds simultaneously.** Highest-WR cells were N=4-12 (underpowered). Highest-N cells (>50) had WR in 48-58% range. |
| Verdict | FAIL. The seed observation (NIFTY 09:30-10:00 IST V-recovery on 2026-04-30) appears to be a single memorable instance, not a generalisable rule. |
| Caveat (filed Session 15 post-result) | Script applied CLAUDE.md Rule 16 verbatim to the entire 263-day sample. The post-04-07 era (~22 sessions) requires era-aware TZ handling per TD-NEW-RULE16-ERA-AWARE — those sessions had ~9 in-session bars analysed instead of ~76. Verdict survives a back-of-envelope re-evaluation (the affected sessions are too few to flip the cell counts) but a v2 re-run with era-aware TZ would close the verdict cleanly. Filed as Session 16 Candidate C contingent. |
| Forbidden ground | (Already-honored.) Did NOT cherry-pick threshold; canonical sweep methodology preserved per the Session 14 entry above. |
| Builds | None. |

---

### Exp 47 — Direction Stability Anchor (INVALID — superseded by Exp 47b)

| Field | Detail |
|---|---|
| Status | **INVALID (tautological by construction). Superseded by Exp 47b.** |
| Session run | Session 15 (2026-05-01) |
| Script | `experiment_47_direction_stability_anchors.py` |
| Question | Does using `ret_30m`, `ret_60m`, or `ret_session` as a slower anchor instead of ENH-55 V4's current anchor reduce same-session direction flips? |
| Method | For each `hist_pattern_signals` row, compute candidate-anchor-direction; per-pattern WR using the anchor as policy and `ret_30m` sign as outcome; same-session flip count per anchor. |
| Result | Per-pattern WR 99-100% across all anchors. Suspicious — no real-world classifier achieves this. |
| Diagnosis | `ret_30m` was used as BOTH the policy (direction sign) and the outcome (forward T+30m return per Rule 14). Tautological — predicting the sign of `ret_30m` from the sign of `ret_30m`. |
| Verdict | INVALID by construction. Filed Exp 47b with backwards-looking anchors only. |
| Builds | None. |

---

### Exp 47b — Backwards-Looking Anchors (HYPOTHESIS FALSIFIED — closes ENH-85 "slower anchor" path)

| Field | Detail |
|---|---|
| Status | **HYPOTHESIS FALSIFIED. ENH-85 design space reduced — "use a slower anchor" path closed; remaining options: hard PO3 lock OR persistence filter.** |
| Session run | Session 15 (2026-05-01) |
| Script | `experiment_47b_backwards_anchor.py` |
| Question | Are `ret_30m_back` (close[B] - close[B-6]) or `ret_60m_back` (close[B] - close[B-12]) more stable than `ret_session` (anchored to session open, the ENH-55 V4 baseline) as direction policy? |
| Method | Pulled `hist_pattern_signals` rows + matching `hist_spot_bars_5m` for backwards lookups. Computed both backwards anchors per signal. Counted same-session flips per anchor. Per-pattern WR Rule-14-compliant (forward `ret_30m` as outcome, backwards anchor as policy). |
| Result | ret_session baseline: 0.27 flips/session. ret_30m_back: 0.85 flips/session = **3.13x baseline** (213% MORE flips). ret_60m_back: 0.77 flips/session = **2.87x baseline** (187% MORE flips). Per-pattern WR using backwards anchors: 53-58% (within noise). |
| Verdict | FALSIFIED. Backwards-looking rolling anchors flip MORE than `ret_session`, not less. `ret_session` (anchored to session open, zero rolling) is structurally the slowest available anchor — there is no "slower anchor" path remaining for ENH-85. |
| Implication for ENH-85 | Remaining design paths reduced to: (a) **hard PO3 lock** (anchor flips disallowed regardless of underlying signal — risks fighting genuine reversals; needs Exp 43-style stability backing per Session 13 entry), or (b) **persistence filter** (require N consecutive same-direction signals before flipping — adds latency but preserves adaptation). Decision deferred to Session 16+. |
| Note on Exp 43 relationship | Exp 47b answers a subset of Exp 43's question (option 2 of 4: "slower anchor"). Options 1 (persistence filter), 3 (hysteresis), and 4 (PO3 as soft prior weight) remain testable. Exp 43 itself remains PROPOSED at register-level — Session 16+ work. |
| Builds | None. ENH-85 design space recorded. |

---

### Exp 50 — FVG-on-OB Cluster vs Standalone (FAIL with anomaly; bug-discovery vehicle)

| Field | Detail |
|---|---|
| Status | **FAIL with monotonic INVERSION anomaly, BULL-only — invalid until re-run on now-symmetric data. CRITICAL: the bug-discovery vehicle for the BEAR_FVG defect closed this session.** |
| Session run | Session 15 (2026-05-01) |
| Script | `experiment_50_fvg_on_ob_cluster.py` |
| Question | Per ICT's PD Array Matrix theory: does an FVG forming after price leaves an OB (same direction) have higher WR than a standalone FVG? Theory: cluster = institutional sponsorship + structural foundation = higher probability. |
| Method | 3×3 sweep (lookback_min ∈ {30, 60, 120} × proximity_pct ∈ {0.20, 0.50, 1.00}). For each cell: cluster = BULL_FVG within `lookback_min` after a BULL_OB and within `proximity_pct` of OB zone; standalone = BULL_FVG with no preceding BULL_OB in window. Outcome: ret_30m sign. |
| Decision rule | PASS = cluster WR ≥ standalone + 5pp AND cluster EV_30m ≥ standalone × 1.3 AND cluster N ≥ 30. |
| Result (BULL-only) | **1/9 cells PASS** (only 120min/0.50% loose threshold). Pattern shows monotonic INVERSION of ICT prediction at tight thresholds: cluster WR is WORSE than standalone WR. Effect grows as thresholds tighten (largest at 30min/0.20% = -36.2pp WR delta). Headline cell (60min/0.50%, N=75): cluster WR 24.0% vs standalone 36.7%, delta -12.7pp. |
| Verdict | FAIL with anomaly. Inversion plausibly explained by either (a) exhaustion (tight cluster = price moved fast = FVG forms over-extended, fails more), or (b) survivorship bias (cluster definition expands → standalone bucket loses higher-quality FVGs that had a "background" OB → standalone WR drops disproportionately at loose thresholds, making cluster look better). Tested via Exp 50b. |
| **CRITICAL ancillary finding** | During Exp 50 setup, discovered `hist_pattern_signals` contains 1,261 BULL_FVG and **0 BEAR_FVG** signals over 13 months. Per market structure (sustained bear periods clearly visible on weekly chart Apr 2024-2026, NIFTY -17% Aug 2024 → Mar 2025), this is impossible. Operator challenged. Triggered five-step `diagnostic_bear_fvg_audit.py`, six-bug code review of `build_ict_htf_zones_historical.py`, two production patches (S1.a + S1.b), full historical backfill (40,384 rows), live builder patch (S1.a + S1.b + 1H BEAR_FVG mirror), and signal table rebuild (6,318 → 7,484 rows; **BEAR_FVG 0 → 795**). Closes TD-S1-BEAR-FVG-DETECTOR. |
| Carry-forward | Re-run on now-symmetric data in Session 16 (Candidate A). 18 cells (vs 9) with bear-side data added. Drop EV-ratio criterion when re-running (when both standalone and cluster EVs are tiny negatives, the ratio is meaningless); keep WR-delta + N-floor only. |
| Builds | None directly from Exp 50. The bug discovery led to S1 production patches — that's the actual deliverable from this experiment. |

---

### Exp 50b — Velocity Test on Cluster Inversion (MARGINAL, BULL-only)

| Field | Detail |
|---|---|
| Status | **MARGINAL — direction supports exhaustion at headline cell but sweep robustness fails. BULL-only — invalid until re-run on now-symmetric data.** |
| Session run | Session 15 (2026-05-01) |
| Script | `experiment_50b_fvg_on_ob_velocity.py` |
| Question | Is Exp 50's cluster-FVG inversion driven by exhaustion? Hypothesis: tight clusters imply fast pre-FVG velocity, FVG forms over-extended, fails more often. Test: partition cluster-FVGs by velocity quartile and check if WR drops as velocity rises. |
| Method | Reused Exp 50 cluster definition. For each cluster pair: velocity = abs(fvg_price - ob_price) / delta_min. Partitioned cluster pairs into velocity quartiles per cell. Measured WR per quartile. |
| Decision rule | PASS = headline cell shows DECREASING WR Q1→Q4 AND ≥60% of voting cells (N≥20) show same direction. |
| Result (BULL-only) | Headline cell (60min/0.50%, N=75): Q1 WR 36.8% → Q4 WR 13.3% — DECREASING (consistent with exhaustion). Sweep across 7 voting cells (N≥20): 3 of 7 = 43% DECREASING (below the 60% bar). 1 anomaly cell (120min/1.00%, N=242): Q1 55.7% → Q4 47.5% INCREASING. |
| Verdict | MARGINAL. Direction supports exhaustion hypothesis at the headline cell, but sweep robustness fails. Could be (a) real exhaustion, (b) survivorship in standalone bucket (Exp 50 alternative explanation), or (c) noise. Cannot ship as a filter without bidirectional validation. |
| Carry-forward | Re-run on bidirectional data in Session 16 (Candidate A). The bigger N from bear-side data should make quartile partitioning more robust. |
| Builds | None. |

---

### ADR-003 Phase 1 — Zone Respect-Rate (RESULT — INVALID, methodology bug)

| Field | Detail |
|---|---|
| Status | **INVALID — script-side TZ-handling methodology bug. v3 with era-aware Rule 16 needed. Filed Session 16 Candidate C.** Resolves PROPOSED state from Session 14 EOD addendum. |
| Session run | Session 15 (2026-05-01) |
| Script | `adr003_phase1_zone_respect_rate_v2.py` |
| ADR file | See `ADR-003-ict-zone-architecture-review.md` for full Phase 1 results section + carry-forward Phase 1 v3 plan. |
| Question | Per Session 14 ADR-003 proposal: do `ict_htf_zones` and `hist_ict_htf_zones` zones reflect price-pivot behaviour? Compute respect-rate over last 10 trading days per timeframe. |
| Result (raw, before discovery) | 0% respect across all timeframes for both symbols. Apparent post-04-07 `hist_spot_bars_5m` coverage 27.5%. 0 D zones in 10-day lookback. |
| Diagnosis (mid-investigation) | The 27.5% coverage was a script-side bug, not a pipeline failure. Script applied CLAUDE.md Rule 16 (`replace(tzinfo=None)` then filter to 09:15-15:30) verbatim to post-04-07 era. Post-04-07 bars are stored as true UTC; the verbatim filter dropped to ~9 bars/day. Real coverage post-04-07 is ~100% per `diagnostic_bar_coverage_audit_v3.py` (which uses `trade_date` column instead). The 0 D zones in lookback was a separate finding — D-zone non-FVG validity in the historical builder is exactly 1 day (TD-S2.b), so D zones expire by next session. |
| Verdict | INVALID. Methodology compromised by script-side TZ-handling bug AND latent D-zone validity bug. Phase 1 v3 with era-aware Rule 16 needed before any architecture verdict can be drawn. |
| Builds | Two TDs filed — TD-NEW-RULE16-ERA-AWARE (CLAUDE.md Rule 16 needs era-aware addendum, addressed Session 16 Candidate C) and reinforcement of TD-S2.b (D-zone single-day validity for non-FVG). |

---

### Status update — TD-S1-BEAR-FVG-DETECTOR (CLOSED Session 15)

This is a TD entry, not an ENH. Cross-referenced here because closure is the headline outcome of Session 15 and affects how downstream ENH evidence is interpreted (any Compendium entry's "WR on BEAR_FVG" derived from `hist_pattern_signals` pre-Session-15 was based on 0 rows and is invalid). See `tech_debt.md` for full TD detail; summary:

| Field | Detail |
|---|---|
| Discovered | Session 15 (during Exp 50 setup) |
| Symptom | 0 BEAR_FVG signals in `hist_pattern_signals` over 13 months despite 1,129 canonical 3-bar BEAR_FVG shapes existing in `hist_spot_bars_5m` (60d) and 46-50% of recent sessions being bear days. |
| Root cause | `build_ict_htf_zones_historical.py` and `build_ict_htf_zones.py` had no W BEAR_FVG branch in `detect_weekly_zones()` (only BULL_FVG implemented). `detect_daily_zones()` had no FVG of either direction. `detect_1h_zones()` (live builder only) had only BULL_FVG. Three locations affected, two scripts. Signal builder `build_hist_pattern_signals_5m.py` was direction-symmetric and innocent. |
| Fix shipped | S1.a (W BEAR_FVG branch in both builders) + S1.b (D BULL_FVG + D BEAR_FVG in both builders, with new constants `FVG_D_MIN_PCT=0.10%` and `D_FVG_VALID_DAYS=5`) + 1H BEAR_FVG mirror in live `detect_1h_zones()`. Full historical backfill ran (40,384 rows; W BEAR_FVG=1,384). Live builder ran (85 rows). Signal rebuild via existing `build_hist_pattern_signals_5m.py` (no code change — direction-symmetric verified): hist_pattern_signals 6,318 → 7,484 rows. **BEAR_FVG 0 → 795.** |
| Files renamed | `build_ict_htf_zones.py` and `build_ict_htf_zones_historical.py` are now the patched versions; originals preserved as `_PRE_S15.py`. |
| Status | **CLOSED 2026-05-02.** |
| Bugs intentionally NOT fixed (catalogued as separate TDs) | TD-S2.a (D-OB definition non-standard ICT — uses move bar K+1 as OB instead of opposing prior K), TD-S2.b (D-zone non-FVG validity = 1 day), TD-S3.a (PDH/PDL `+/-20pt` hardcoded, 3.2x narrower in % on SENSEX vs NIFTY), TD-S3.b (zone status workflow write-once-never-recompute on historical builder). All four candidates for Session 16 Candidate D. |

---

*End Session 15 closeout block. Next session entries land below this line.*

---

## Session 27/28 New ENH Entries (originating Session 27 2026-05-11; formal Enhancement Register filing Session 28 2026-05-13)

> **ID renumbering note (Session 28 P2).** These two entries were verbally NEW in Session 27 as "ENH-84" and "ENH-85" in ADR-002 v2 acceptance scope. At formal Enhancement Register filing time (Session 28 P2), slots ENH-84 and ENH-85 were found already occupied by the SHIPPED REFRESH ZONES dashboard button (Session 14, 2026-04-30) and PROPOSED-DEFERRED PO3 Session Direction Lock (Session 13, design space reduced via Exp 47b Session 15) respectively. Per Documentation Protocol v2 Rule 5 (monotonic integers, no ID reuse, REJECTED IDs keep their slot as rejection record), the new entries are filed at the next available monotonic IDs after ENH-96 (last assigned in Session 25): **ENH-97** (vol_analytics + RR ratio writer) and **ENH-98** (vanna/charm second-order Greeks). Cross-document rename propagation — i.e. updating S27/S28 references to "ENH-84"/"ENH-85" in NEW-context lines across `CURRENT.md`, `CLAUDE.md` settled-decisions S27+S28 blocks + v1.18/v1.19 footers, `MERDIAN_Assumption_Register.md` §D.10/§D.11.4, `session_log.md` S27 entry, `tech_debt.md` B21 cross-ref, `merdian_reference.json` S27 change_log entry, `MERDIAN_Deployment_Topology.md` §Update-log S28 row, and `ADR-002 v2` §P7/§P8/build-sequence — is filed as **TD-NEW-15** in `tech_debt.md`. Stale-window risk during the propagation gap is codified in TD-NEW-15. **Do NOT touch S13/S14/S15 historical references to ENH-84/85** — those refer to the original OLD-semantic occupants (REFRESH ZONES button, PO3 lock) and are historically correct as written. The discriminator for which references to update is contextual: NEW-context lines couple ENH-84/85 to `vol_analytics` / RR / vanna / charm / ADR-002 v2 / Phase 0b / P7 / P8 / S27 / S28; OLD-context lines couple ENH-84/85 to REFRESH ZONES / PO3 lock / SHIPPED 2026-04-30 / REVERTED S13 / Exp 47b. Blind sed is wrong here.

---

### ENH-97 — vol_analytics table + RR ratio writer (ADR-002 v2 P7 dependency)

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Filed | 2026-05-13 (Session 28 P2) |
| Source | ADR-002 v2 §Schema (new `vol_analytics` table spec) + §P7 (vol-pricing principle); Assumption Register §D.10.1 (LIVE — pending Phase 0b validation). Verbal NEW in S27 as "ENH-84"; formal filing deferred to S28 by operator consent; renumbered to ENH-97 at S28 filing due to slot-84 collision with SHIPPED REFRESH ZONES dashboard button (S14). |
| Priority Tier | 1 |
| Build cost | ~1-2 sessions |
| Blocks | Phase 0b overlay calibration study (P3 S28 carry-forward) — RR ratio conditional-WR test requires live `vol_analytics` rows. Downstream ENH-80 build sequence (per ADR-002 v2 build plan: Phase 0 → ENH-80 → ENH-97 → ENH-81 → Exp 23 → ENH-82 → buyer-polarity gates → ENH-98 → ENH-83) assumes ENH-97 producing data. |
| Blocked by | Nothing structural. Operator scheduling decision. |
| Area | Market structure intelligence / vol-pricing |

**Context.** ADR-002 v2 P7 introduces vol-pricing as a first-class principle alongside zones, force, and trapped sellers. The premise: a buyer making a directional bet at zone touch is unconditionally betting on realized > implied volatility for the holding period. Today's pipeline computes zones, force, and structure but does not measure whether buying options is *cheap enough at this moment*. RR (Realized vs Implied vol Ratio) is the buyer's missing filter.

Quantitative thresholds locked in ADR-002 v2 §P7:

- **HIGH (RR > 1.2)** — Realized comfortably exceeds Implied. Options are cheap. Buyer-favorable regime.
- **FAIR (0.85 ≤ RR ≤ 1.2)** — Balanced regime; structural edge (zones, force) must carry the trade alone.
- **LOW (RR < 0.85)** — Implied prices in volatility that isn't materializing. Buying is structurally disadvantaged.
- **COMPRESSED (RR < 0.4)** — Compression regime; mean-reversion in implied dominates. Buyer should mostly stand aside; expansion plays only.

**What this enhancement ships.**

1. **Table `vol_analytics`.** Schema per ADR-002 v2 §Schema. Per-cycle row with: `ts`, `symbol`, `realized_vol_<window>` (multiple horizons — typically intraday + multi-day), `implied_vol_atm` (from option chain ATM straddle or front-month average), `rr_ratio`, `rr_regime` (HIGH/FAIR/LOW/COMPRESSED), supporting columns for diagnostic reproducibility. Single writer; UPSERT on (symbol, ts).

2. **Writer script.** New `compute_vol_analytics_local.py` following the established write-contract pattern (ExecutionLog instrumentation, idempotent UPSERT, host-aware). Runs at the same 5-min cadence as `compute_gamma_metrics_local.py`. Probable invocation: chained from existing pipeline orchestration on Local; shadow on AWS post-TD-NEW-12 (now RESOLVED Session 28).

3. **Reader stubs.** None yet built — Phase 0b overlay calibration is the first consumer (retroactive metric tagging on historical signal cohort). Build downstream gate logic in subsequent ENH only after Phase 0b confirms RR has independent edge.

**Open methodology decisions** (resolved in Phase 0b execution, not at filing):

- RR window selection (intraday only vs intraday + 5-day blend) — drives HIGH/LOW threshold sensitivity.
- IV source: ATM straddle vs front-month average vs DTE-weighted.
- Threshold calibration discipline: Assumption Register §D.8.2 holdout discipline + §D.9.3 cohort-translation lesson both apply.

**Falsification criterion.** If Phase 0b finds RR regime has no statistically significant differential effect on signal WR (after controlling for zone-class), ENH-97 may PIVOT to logging-only (data captured but no gate). Per ADR-002 v2 falsification commitment.

**Cross-references.**

- ADR-002 v2 §Schema + §P7 — source spec.
- Assumption Register §D.10.1 — RR ratio independent edge LIVE pending Phase 0b.
- Assumption Register §D.8.2, §D.8.3, §D.9.3 — calibration discipline applies.
- Assumption Register §D.11.4 — P1 broken-window `gamma_metrics` backfill CLOSED Session 28 (Phase 0b data prerequisite met; study remains blocked on ENH-97 build for RR ratio dimension specifically).
- Phase 0b overlay calibration (P3 S28+ carry-forward) — first consumer; gates Phase 0c methodology selection.
- TD-NEW-15 — cross-document rename propagation tracking the S27/S28 "ENH-84" → ENH-97 references.

**History.** 2026-05-11 (Session 27) NEW verbally in ADR-002 v2 acceptance scope, as "ENH-84". 2026-05-13 (Session 28) formal Enhancement Register filing as **ENH-97**; renumbered ENH-84 → ENH-97 due to slot-84 collision with the SHIPPED REFRESH ZONES dashboard button (ENH-84 OLD = SHIPPED 2026-04-30 Session 14, full entry at Part 4 § ENH-84). Status PROPOSED. Cross-doc rename propagation queued as TD-NEW-15. **2026-05-16 (Session 29) status update PROPOSED → SHIPPED-AS-LOGGING.** Stage 1 backfill `backfill_volatility_snapshots.py` (Local — 647 lines / 22,885 bytes) wrote 19,520 rows to `volatility_snapshots` full year Apr 2025 → Mar 2026 (inverse-BS IV solve from `hist_atm_option_bars_5m` + `hist_spot_bars_5m`; bridges 5h30m IST-as-UTC vs real UTC offset between hist tables and live writer). Stage 2 backfill `backfill_vol_analytics.py` (Local — 519 lines / 17,854 bytes) wrote 24,758 rows to `vol_analytics`. Regime distribution: LOW 38.1% / COMPRESSED 32.7% / FAIR 15.1% / HIGH 14.1%. Phase 0b verdict on ADR-002 v2 P7 4-way regime gate via `phase0b_rr_conditional_wr.py` (Local — 462 lines): joined 1,968 regime-tagged signals from `hist_pattern_signals × vol_analytics × hist_atm_option_bars_5m`; overall WR 46.2%; χ²=1.56 p≈0.30 across LOW/COMPRESSED/FAIR/HIGH regimes; **FAIL** — RR-conditional WR not statistically distinguishable from baseline. Phase 0b salvage test on COMPRESSED veto binary via `phase0b_compressed_veto.py` (Local — 309 lines): direction right but variance dominates; bootstrap CI [-3.36, +17.69]pp **INCLUDES ZERO**; median P&L negative both buckets. **Verdict: definitive FAIL on signal-time gating.** Per ADR-002 v2 falsification commitment (recorded above) ENH-97 **PIVOTS to logging-only**: `vol_analytics.rr_regime` column is written by forward-cycle writer (`compute_vol_analytics_local.py` from S28 build, bit-identical Local+AWS verified) and backfilled for full year; no signal-time gate consumes it; future-analysis data available without production-decision dependency. Verdict implication codified: ICT cohort itself is median-negative across all regimes (buyer-edge lives in tails not at median); variance dominates the signal at this cohort size; more parameter tweaks ≠ statistical power. **Codified as candidate for ADR-009 calibration-discipline content** — "Phase 0b FAIL means abandon the dimension as a gate, not retry with different parameters." Codified as S29 CRITICAL LESSON #9 in CURRENT.md. **Downstream effects:** ENH-80 per-strike GEX (build-sequence prerequisite per ADR-002 v2 §Build) was previously blocked on this entry; now unblocked because (a) ENH-97 signal-time gate is no longer the dependency (logging-only doesn't gate ENH-80), AND (b) S29 TD-094 RECLASSIFIED-STALE (vendor data populated `hist_option_bars_1m.oi` 99.9%) provides the OI data required for per-strike GEX computation. ENH-80 is P5 S30 carry-forward. ENH-83 stress-test pipeline + Phase 0c methodology selection (P5b S30 carry-forward) now gated on the ENH-97 logging-only baseline established this session. **TD-S30-CANDIDATE-1 surfaced via parity comparison during this work**: backfill `net_gex` is in plausible ±10K-1M Cr range; live `gamma_metrics` rows post-S27 commit `241f943` show ±trillions/quadrillions; ratio matches `/1e7` Cr conversion that TD-NEW-3 was supposed to apply; live writer apparently regressed at some point between S27 close and S29 start; S30 P0_PRIMARY investigation target. **Cross-references S29**: CURRENT.md Last session block + CRITICAL LESSON #9; CLAUDE.md v1.20 footer entry; tech_debt.md TD-094 RECLASSIFIED-STALE status block + TD-S30-CANDIDATE-1 entry; session_log.md S29 entry; merdian_reference.json v21 change_log + session_log entry; Assumption Register §D.10.1 (RR ratio independent edge — falsification realized).

**2026-05-17 (Session 30) status: SHIPPED-AS-LOGGING preserved + RE-EVALUATE-on-live-cohort queue added.** S29 SHIPPED-AS-LOGGING disposition stands on the 5m-batch (`hist_pattern_signals × vol_analytics × hist_atm_option_bars_5m`) cohort it was validated against; FAIL verdict on ADR-002 v2 P7 4-way regime gate remains valid for that cohort. S30 live-cohort diagnostic (`s30_path1_live_cohort_pnl_v1` through `_v5` on `signal_snapshots` ICT-tagged 8-week cohort 2026-03-23 → 2026-05-15) measured pure-ICT cohort N=211 WR 58.3% mean +6.96% median +3.38% **POSITIVE on live cohort** (BULL_FVG sub-N=99 WR 58.6% z=1.72 one-sided p=0.043 beats Compendium settled 50%; BEAR_FVG sub-N=107 WR 58.9% z=2.65 two-sided p=0.008 beats Compendium settled 46%); the 5m-batch verdict does NOT translate to live cohort. Per D.13.1 cohort-translation general principle (Assumption Register §D.13 + ADR-009 §Phase 1 S30 sub-rule "cohort-prior gate hazard" + CLAUDE.md B29), ENH-97 RE-EVALUATE-on-live-cohort is queued: re-run Phase 0b RR-conditional-WR test on live cohort once `vol_analytics` accumulates to N≥30 per regime × ICT-pattern bucket (~3 calendar months given current cycle cadence). S30 RE-EVALUATE is calendar-gated (P1 S31 carry-forward) not session-gated. **Outcome of RE-EVALUATE undecidable a priori** — may produce (a) verdict consistent with 5m-batch FAIL on live cohort too (ENH-97 stays logging-only forever); (b) verdict diverges and live cohort shows RR-conditional edge (ENH-97 pivots back to signal-time gating with live-cohort thresholds, possibly different from ADR-002 v2 spec); (c) inconclusive — extend window. **Cross-refs new this session:** Assumption Register §D.13.1 (cohort-translation general principle, ENH-97 included in scope); ADR-009 §S30 case study + §Phase 1 S30 sub-rule; CLAUDE.md B29; tech_debt.md TD-S30-NEW-3 (OB attachment broken — required fix before per-OB-pattern live-cohort RE-EVALUATE possible for any ICT pattern × RR-regime cell that intersects OB patterns; FVG-only RE-EVALUATE can proceed independently); session_log.md S30 entry; CURRENT.md S30 last-session block; merdian_reference.json v22 change_log + session_log entry.

---

### ENH-98 — Vanna/charm second-order Greeks (ADR-002 v2 P8 — Phase 3 prep)

**S82 go/no-go RE-RUN — the S81 measurement was repeated on clean inputs, and the
result is a PARTIAL confirmation, not a pass. Build still NOT started.**

| Field | Detail |
|---|---|
| **What was re-run** | The S81 notes' query **verbatim** (79 lines, extracted programmatically; sha256 `d5930ee55d608aad`), 2026-09-24 **14:12 IST mid-session**. The notes specified `~11:00 IST`; this ran later, still well inside the session. |
| **The contamination is gone** | Spot now comes from `option_chain_snapshots.spot`, the **same row as the greeks** — verified structurally: `option_chain_snapshots` is the query's ONLY base table and `gamma_metrics` appears **0** times. |
| **The prediction, recorded against its own sentence** | *"ATM `delta_abs_err` should fall from ~0.046 to **well under 0.01**."* **Measured 0.0139** (`exact/365`) / 0.0140 (`dte/365`) — a ~70 % reduction that **confirms the spot explanation but does not clear the stated bar.** Recorded as **half-met**, not rounded into a pass. |
| **Gamma: the refusal condition is NOT met** | NIFTY dte 5 — `dte/365` ATM **0.0307** NEAR **0.0438**; `exact/365` ATM **0.0251** NEAR **0.0419**; `dte/252` ATM 0.1336. The S81 blocker was NEAR at 0.127; it is now 0.042. **Calendar-year time confirmed again**, and at 5 DTE `exact/365` now separates from `dte/365` in its favour, which 2 DTE could not do. |
| **The residual ~12-point offset is NOT a spot effect — a negative result** | 59 clean cycles, 08:40→14:20 IST, futures matched to the **near-month** contract within **±1 second**: median(implied − basis) **−6.4 pts**, median(implied − carry) **−9.1 pts**, **Pearson(implied, basis) = −0.0655.** Tracking requires small residual AND positive correlation; **neither holds.** `implied_pts` is near-constant 11.3–13.1 all session while the basis wanders −1.7→+30.5. So there is **no second spot correction left to find**; the remainder is a convention or model detail — `q = 0` is confirmed absent from the formulation and was never tested. |
| **SENSEX is VOID today** | 0 DTE (front expiry 2026-09-24). `gamma_relerr_med` **0.83 / 0.99 / 1.07** vs NIFTY's 0.025–0.070; `dte/365` and `dte/252` yield **no SENSEX rows at all** because `dte=0` ⇒ `tt=0` trips the query's own `tt > 0` filter. This **reproduces the S62 singularity**, it does not test the hypothesis. |
| **Vendor greek junk, worse than S81** | front-expiry rows NIFTY 996 / SENSEX 756; `iv` zero-or-null **35 % / 42 %** (S81 measured 34 %); `iv_max` NIFTY 178.27, **SENSEX 1493.45**. The `[0.05, 0.95]` delta band leaves **86 NIFTY rows** (ATM 20 / NEAR 31 / FAR 35) — thin, and removed by rule rather than by eye. |
| **Verdict** | **NOT a clean go.** One symbol, n=20 at ATM, delta error ~40 % above the predicted bar with a **consistent sign**, second symbol untested. **Owed before build: a re-run with SENSEX at dte 1–2**, which is where the conventions separate. |
| **Status unchanged** | **IN BUILD (S81) — build NOT started.** This entry records the measurement; it does not authorise the build. |

**S84 — the instrument now exists as a file, A0 reproduces the S82 record 12/12, and the
L78 scope is RULED. Build still NOT started; no ruling below authorises it.**

| Field | Detail |
|---|---|
| **The instrument was never a file** | The S81/S82 go/no-go query existed only as a fenced block in `docs/session_notes/s81_docclose_notes.md:696-773` — **78 body lines**, not the 79 the brief recalled. Extracted verbatim to `scratch/s84_l78/s81_gonogo_query.sql`, sha256 **`d5930ee55d608aadb53204950a1ec3ab9cb16def294cdc00c5b936253e24e912`**; the matching variant is **LF with a trailing newline** (LF-without, CRLF-with and CRLF-without all differ). **The token `implied_pts` appears in no file outside two registers** — the column the instrument emits is `implied_spot_offset_pts`. **Owed: commit it to `sql/research/enh98/`.** |
| **A0 — the S82 record reproduces 12/12, no MISS** | Re-run pinned to 2026-09-24 **14:10:07 IST** (target 14:12:59; 5-minute cadence). Expected values were printed into the output file **before** the run. All twelve match: NIFTY `exact/365` gamma ATM **0.0251** / NEAR **0.0419**; `dte/365` **0.0307** / **0.0438**; `dte/252` ATM **0.1336**; `delta_abserr` ATM **0.0139** / **0.0140**; rows after band **86 = 20/31/35**; SENSEX dte **0** with gamma **0.8336 / 0.9918 / 1.0732** and `dte/365` + `dte/252` returning **0 rows**. |
| **A1 — a new point, and SENSEX is no longer void** | 2026-09-25 **11:00:07 IST**. NIFTY dte **4**, SENSEX dte **6** — so the S82 "SENSEX VOID at 0 DTE" condition does not apply. NIFTY `exact/365` gamma **0.0336 / 0.0324 / 0.0320**, `delta_abserr` ATM **0.0141**; SENSEX **0.0204 / 0.0519 / 0.0543**, ATM **0.0151**. **The owed "re-run with SENSEX at dte 1–2" is still owed** — dte 6 is not dte 1–2. |
| **`r_eff` — INFORMATIONAL (T3), and the offset reads as a rate convention** | `r_eff = median(implied_dspot) / (median(spot) × T)`, computed in SQL: **0.038125** / **0.037034** / **0.036416** — **3.64 %–3.81 %** across two symbols and two days, against the instrument's hardcoded **0.065**. D.38.3 refuted basis and carry; what remains is consistent with a **rate-convention** difference, **not** a spot effect. **n = 3, stated.** The dte-0 arm is excluded on its own arithmetic: `SE(median)` **964.843** against a median of **22.9**. |
| **T1 pre-registered as the SOLE go/no-go** | Capture §2.6, written before A2–A4: **refuse if `exact/365` median `gamma_relerr` > 0.10 in BOTH ATM and NEAR**, at **SENSEX dte 1–2** (A3 Tue 09-29 dte 2, A4 Wed 09-30 dte 1; A2 Mon 09-28 is a gradient point). T2/T3 are **INFORMATIONAL** on the vendor convention. **Precondition CORRECTED:** an arm counts only if its **ATM median offset ≥ 3 × SE(median)** — the **across-strike** SE, not the across-cycle band (§D.40.3). |
| **E1/E2 pre-registered, with the dte-0 NO-TEST named in advance** | Capture §2.8, written 2026-09-27 before any run. **E1** Tue 2026-09-29 and **E2** Thu 2026-10-01, both **10:15:59 IST**, testing **W1 gamma fidelity at dte 0** (~5 h 15 m to expiry) under T1's unchanged bar. **The offset at dte 0 is pre-registered as an expected NO-TEST**, with its arithmetic stated, so its failure cannot later be read as news. The only dte-0 gamma prior (A0 SENSEX, 14:10 IST, ~80 min left) failed at 0.8336 / 0.9918 / 1.0732 — **there is no prior at 10:15, and no pass/fail is predicted.** |
| **OPERATOR RULING L78-1 — definition: compute BOTH** | Textbook `∂delta/∂sigma` and `∂delta/∂t` in **δ-notional ₹ Cr**, *and* the parity target's `∂gamma` constructs. Each displays under a **distinct name with a one-line narration**; **neither is labelled plain "vanna" or "charm".** The two are not the same quantity and the choice is recorded rather than inferred at build time. |
| **OPERATOR RULING L78-2 — scope: show BOTH** | Full **standing book is primary**; today's new positions are secondary, labelled *"since open; assumes the standard dealer side"*, and **hidden when the L13 outlier guard trips** (TD-S84-NEW-4 — the stale-`ltp` row that fabricates a nine-figure rotation). A previous-close baseline and side classification come later. |
| **OPERATOR RULING L78-3 — cadence, horizon, and the expiry leg** | **One daily reading at the 10:15 IST cycle**, after the initial balance. Charm horizon is **the same time next trading session**, decaying in **calendar** time, weekends included. **No post-close reads.** On expiry day W2 and the monthlies compute as normal; **W1's "charm to 15:30" is COMPUTED AND RECORDED under its own label but NOT DISPLAYED** until E1/E2-type evidence accumulates across several expiries. **S62 is amended for that leg only, and only with evidence.** A per-expiry closure record (forecast vs observed) is to be designed as an extension of `expiry_outcomes` (**ENH-116**), **schema measured first.** |
| **Capture depth — REOPENED, and it is an open decision not a ruling** | The operator wants **SENSEX the same as NIFTY** (W1, W2, current monthly, next monthly). This **reopens the ADR-025 S80 ruling**, which stood on SENSEX monthly OI at **0.089 %**. **Owed measurement: SENSEX monthly quote quality — share of strikes live-quoted.** Both symbols' depth 4 remain behind the **stage-2 gate**, which must **first be redefined per TD-S81-NEW-14** to count **fail-fasts by class and dropped captures** rather than retries — a retry-shaped counter reads zero whatever happens. That redefinition is itself an **owed operator decision**. |
| **Status unchanged, again** | **IN BUILD (S81) — build NOT started.** S84 added an instrument with a hash, a 12/12 reproduction, two pre-registrations and three scope rulings. **None of them is a build.** |

**S85 — A3 PASSES T1 on its own arm and E1's refusal FIRES, so W1's expiry-day charm
stays unrecorded. T1 itself is still undecided. Build still NOT started; nothing below
authorises it.**

| Field | Detail |
|---|---|
| **Instrument, unchanged in substance** | `scratch/s85_l78/a3.sql`, sha256 `85666a833df950bc…`, **one hunk `4c4,5`** off the `d5930ee5…` instrument re-verified at build time — the same pin-only edit shape as `a0.sql`/`a1.sql`/`a2b.sql`. Helpers `a3_rows.sql` (`43588da3…`) and `a3_reff.sql` (`b934e56f…`) derived from the A2b pair by the same substitution, **pin-only edits asserted** — every changed line checked to be a pin line, 4 diff lines each. |
| **Gate passed BEFORE the arm** | Both symbols resolved to **10:15:06 IST** (≥ 10:15:00) at **0.00 %** row deviation against **their own** 09:15 reference — NIFTY 1020/1020, SENSEX 768/768. The gate is what stopped A2 substituting the 09:15 cycle at S84; it fired correctly then and passed correctly now, which is the only way to know it is a gate and not a formality. |
| **A3 — SENSEX dte 2, the first T1 arm. T1 PASSES on this arm** | Expected dte 2, observed **2 — MATCH**. Precondition **PASS at 3.79×**: ATM median offset **19.1** against 3 × SE(median) = 3 × 5.051 = **15.153**. `exact/365` ATM **0.0425**, NEAR **0.0439** — the refusal requires *both* above 0.10 and **neither is**. Interpretation clause **NOT TRIGGERED**: it governs only a refusal on `exact/365`, and none occurred, so **no vendor time-convention divergence is recorded**. |
| **T1 is NOT decided, and this arm does not decide it** | §2.6 evaluates T1 **across the dte 1–2 pair**. A3 is the first of two; **the verdict follows A4 (Wed 2026-09-30, SENSEX dte 1)**. Recorded explicitly because a single passing arm reads like a pass. |
| **E1 — NIFTY dte 0. The refusal FIRED** | Expected dte 0, observed **0 — MATCH**. Precondition **PASS**: ATM rows after the delta band **17 ≥ 10**. `exact/365` ATM **0.2657**, NEAR **0.4949** — **both over the 0.10 bar T1 sets and §2.8 inherits unchanged**, so the refusal fires. Per §2.8 outcome use, **W1's "charm to 15:30" stays UNRECORDED until re-tested**, and **L78-3's expiry leg is therefore not amended**. E2 (Thu 2026-10-01, SENSEX dte 0) is unaffected. |
| **The dte-0 NO-TEST landed exactly as pre-registered** | Offset/`r_eff` ratio **0.49×**, below the 3× precondition → **NO-TEST**, which §2.8 named in advance as the expected outcome **so its failure could not later be read as news**. `dte/365` and `dte/252` returned **0 rows at dte 0**, also pre-registered. **E1's `r_eff` of 0.596859 is NOT evidence** — it comes from an arm that failed its own precondition, `sd` **54.079** against a median of **8.1**. |
| **E1 is ~3× tighter than the only prior dte-0 reading and still refuses** | A0 SENSEX at 14:10 IST (~80 min left) read **0.8336 / 0.9918 / 1.0732** (§2.3, `a0_result.out:34-36`). E1 at 10:15, `secs_to_expiry` **18893.6** (~5 h 15 m), reads **0.2657 / 0.4949 / 0.4973** — roughly **3× tighter, still ~2.7× over the bar at ATM**. §2.8 predicted **no** pass/fail at this hour, so this is the first 10:15 dte-0 point and **it is one point.** |
| **Two observations, recorded as observations** | **(a)** A3's precondition clears at **3.79×** against A2 SENSEX's **6.41×** — it passes the pre-registered bar; on one arm a narrower margin is a margin, not a trend. **(b)** At SENSEX dte 2 `exact/365` remains the **lowest-error** convention (ATM 0.0425 vs `dte/252` 0.0698, `dte/365` 0.0940), so **the ordering reversal §2.9 measured at NIFTY dte 1 did not appear here** — different symbol and different dte, so it neither confirms nor contradicts that observation. **(c)** SENSEX `r_eff` **0.043683** against A2's 0.038406 is **+13.7 %**, inside T3's ±25 % band and **INFORMATIONAL only**. |
| **The NIFTY L9 stage-1 max-pain arm is STILL OUTSTANDING** | It rode on the A3 date (TD-S80-NEW-1, owed from S82) and **was not run**. The Decision-Index-adjacent A3 row says so explicitly rather than reading as done, because a row marked DONE for one of its two obligations is the shape that loses the other. |
| **Status unchanged, a fourth time** | **IN BUILD (S81) — build NOT started.** S85 added one passing T1 arm, one pre-registered refusal, and the record that T1 needs A4. **No ruling or result in this block authorises the L7/L8 build.** |

**S86 — A4 runs, and T1 comes out UNDECIDED rather than decided. The precondition
declines for the third consecutive arm and is now binding at dte 1. Build still NOT
started; nothing below authorises it.**

| Field | Detail |
|---|---|
| **Instrument, unchanged in substance** | `scratch/s86_l78/a4.sql`, sha256 `80926bac428b634e…`, derived from `a3.sql` by a **pin-only edit** to `2026-09-30 10:15:59+05:30` and verified to carry **one hunk `4c4,5`** off the `d5930ee5…` instrument re-verified at build time — A3's exact shape. Helpers `a4_rows.sql` (`6b2836b4…`), `a4_reff.sql` (`2794e2ef…`) and gate `a4_gate.sql` (`70f2c27f…`) derived the same way, **every changed line asserted to be a date line**. The two dates are equal-length, so all four files are **byte-length-identical to their A3 sources** — a length change would itself have been the tell, and it is asserted rather than inspected. |
| **Pre-registration stamped and operator-ratified BEFORE the arm** | `scratch/s86_l78/a4_02_prereg.out`, ratified **2026-09-30 10:07:42 IST**, ~8 minutes ahead of the target cycle. It carries the expected dte values, the gate thresholds **as coded**, and the **T1 pair rule**: clause **(a)** T1 refuses if the refusal condition fires on **any counting** SENSEX dte 1–2 arm; clause **(b)** if A4 is a **NO-TEST** on its own precondition, **T1 is UNDECIDED** — *not* "rests on A3 alone" — because §2.6 scopes T1 to dte 1–2 and one dte-2 arm does not cover that scope. §2.6 writes **no combining clause**; (a) is its literal per-arm reading, (b) is the operator's ruling on the gap. |
| **The gate was not tightened to the observed value** | A3 and A2b each returned **0.00 %** row deviation; the coded gate2 bar stays `abs(pct) <= 5.0`. The stamp records the distinction rather than promoting two measurements into a threshold. A **10:17:00 IST hold** was also recorded rather than skipped (`a4_03_clock.out`): the first clock read **10:09:51** and **nothing ran** — no gate, no arm, no query — and the re-check at **10:18:26** released it. |
| **Gate passed BEFORE the arm** | Both symbols resolved to **10:15:06 IST** (≥ 10:15:00) at **0.00 %** row deviation against **their own** 09:15 reference — NIFTY 936/936, SENSEX 780/780. |
| **A4 — SENSEX dte 1, the second T1 arm. It does NOT count** | Expected dte **1**, observed **1 — MATCH**; NIFTY expected **6**, observed **6 — MATCH** (front rolled to 2026-10-06). Precondition **FAIL at 1.18×**: ATM median offset **10.0** against 3 × SE(median) = 3 × 8.453 = **25.359** → **NO-TEST**. T1's refusal condition **does not fire on this arm's numbers** — `exact/365` ATM **0.0675**, NEAR **0.0760**, neither above 0.10 — **but the arm does not count**, so this is not a T1 pass. Interpretation clause **NOT TRIGGERED**. |
| **T1 PAIR VERDICT — UNDECIDED** | Counting arms: **A3 only** (3.79×, no refusal). Refusals among them: **none**. Clause (a) therefore returns no refusal and clause **(b) governs: T1 is UNDECIDED.** Re-run is the next SENSEX dte 1 cycle, **Wed 2026-10-07 10:15:59 IST**. **No L7/L8 view is proposed.** Per the stamp, **an UNDECIDED T1 is NOT a refusal and must not be recorded as one** — §2.6's "T1 FAIL → no L7/L8" and this outcome share a consequence but not a meaning. |
| **The precondition gradient — three consecutive SENSEX arms, monotone, and now binding** | **6.41×** at dte 3 (A2, §2.9) → **3.79×** at dte 2 (A3, §2.10) → **1.18×** at dte 1 (§2.11). §2.10 flagged A3's narrower margin and said that on one arm a margin is not a trend; there are now three points. The mechanism is **dispersion, not the centre**: the SENSEX ATM offset roughly halved, **19.1 → 10.0**, while SE(median) grew **5.051 → 8.453**, leaving `sd` **35.691** at ~3.6× the median — the same shape as A2's NIFTY NO-TEST (`sd` 11.825 against a median of 3.2, 0.93×). **Stated before the re-run rather than after it: on this gradient the 2026-10-07 dte-1 arm is more likely than not to be a NO-TEST as well.** If it is, T1 as written is scoped to a dte range whose lower half its own precondition may not admit, and that is a **decision owed to the operator, not a result**. |
| **A pre-registration ambiguity that flips the verdict, NOT applied to this arm — TD-S86-NEW-9** | §2.6 reads *"an arm counts only if…"*, which is what clause (b) and the verdict above rest on. But §2.8 gave the E1/E2 **gamma** test its own separate precondition (ATM rows ≥ 10), and §2.10 recorded **E1's gamma refusal as firing while E1's offset was a NO-TEST at 0.49×**. Under that precedent the ≥ 3×SE precondition gates the **offset / `r_eff`** reading only, A4's gamma counts (28 ATM rows ≥ 10), and **T1 would read PASS on both arms**. **Same data, two verdicts.** The ambiguity was noticed **after** A4 was measured, so it cannot settle it — choosing the reading that changes the verdict after seeing the numbers is the fitting the pre-registration exists to prevent. **The ratified clause (b) governs.** Filed as **TD-S86-NEW-9**; an operator ruling is **owed, pre-registered and dated, before the 2026-10-07 arm runs**, so that arm is not measured under two live readings at once. **RULED 2026-10-03 (TD-S86-NEW-9):** precondition gates offset/r_eff only; prospective from 10-07; A4 stands UNDECIDED. See `rulings_s89.md`. |
| **Observations, recorded as observations** | **(a)** The convention-ordering reversal §2.9 measured at NIFTY dte 1 **IS present at SENSEX dte 1**: `dte/252` ATM **0.0065** against `exact/365` **0.0675** — a factor of ~10 on the same rows — with `dte/365` worst at **0.1418**. §2.10 recorded it **absent** at SENSEX dte 2, so across five arms it appears at NIFTY dte 1 and SENSEX dte 1 and is absent at SENSEX dte 2, dte 3 and NIFTY dte 4–6: **the reversal tracks dte 1, not the symbol.** Two points, recorded as two. **(b)** T1's fixed choice of `exact/365` is **load-bearing at dte 1** — SENSEX `dte/365` reads ATM **0.1418** and NEAR **0.1836**, both above 0.10, so a T1 written on `dte/365` would have refused this arm while `dte/252` would have passed comfortably. **T1 is not changed here.** **(c)** SENSEX `r_eff` **0.041030** is **NOT evidence** — it comes from the arm that failed its own precondition. **NIFTY's 0.037194 at dte 6 IS a valid T3 point**, passing its precondition at **18.57×** and sitting at 3.72 %, inside the 3.64–3.81 % band. **(d)** The dte-1 far-strike offsets carry the **stale-`ltp` signature** (`exact/365` FAR **−287.6**, NEAR **−84.5** against an ATM of **+10.0**; `dte/365` FAR **−607.4**) — a **resemblance, not a diagnosis**, since no per-strike `ltp` freshness check was run on this cycle. |
| **Every number above is parsed and every verdict computed** | `scratch/s86_l78/apply_a4.py` reads each figure out of `a4_04_gate.out` / `a4_05_result.out` / `a4_06_rows_reff.out`, asserts each lookup matches **exactly one row**, branches every verdict line on the computed value, prints the raw source line beside each figure, and closes with `assertion failures: 0`. It also recomputes A3's precondition from the S85 artefacts so the **pair** verdict is computed rather than citing A3's recorded one. **The parse caught two defects in its own first draft** — a uniqueness assertion fired on `SENSEX`/`ATM` matching in two different tables, and the expected-`dte` regex matched nothing. §D.42.9. |
| **Status unchanged, again** | **IN BUILD (S81) — build NOT started.** S86 added one arm that does not count, an UNDECIDED go/no-go, a three-point gradient and a filed ambiguity. **No ruling or result in this block authorises the L7/L8 build.** An UNDECIDED T1 authorises nothing, exactly as a refusal would; the difference is that it is not yet a verdict. |
| **Source** | `docs/research/capture_s84.md` **§2.11** (A4 result, in §2.10's shape) · `scratch/s86_l78/a4_0{0..8}_*.out` · `apply_a4.py` · TD-S86-NEW-9. |

**S87 — E2 runs and the refusal FIRES, so W1's expiry-day charm stays unrecorded. T1 is untouched and still UNDECIDED. Build still NOT started.**

| Field | Detail |
|---|---|
| **Instrument, unchanged in substance** | `scratch/s87_l78/e2.sql`, sha256 `899c5852e5601612…`, derived from `a4.sql` by a **pin-only edit** to `2026-10-01 10:15:59+05:30`, **one hunk `4c4,5`** off the re-verified `d5930ee5…` instrument. Helpers `e2_rows.sql` (`7a6fe5b4…`), `e2_reff.sql` (`a68003ac…`) and gate `e2_gate.sql` (`42b53a39…`) derived the same way; all four **byte-length-identical** to their A4 sources, every changed line asserted to be a date line. **All five hashes re-verified against `e2_00_build.out` before any database access.** |
| **Pre-registration ratified BEFORE the arm, and it CORRECTED §2.8** | `e2_02_prereg.out`, sha256 `41b4426b…`, ratified **2026-10-01 05:59:47 IST**, ~4 h 16 m ahead of the cycle. §2.8 states NIFTY **dte 2** for this cycle; the query's `dte` is calendar-day subtraction, so the expected value is **5**. The 2 is a **trading**-day count (10-02 Gandhi Jayanti + weekend), reproduced exactly, so the origin was identified rather than guessed. Computed from `e2.sql`'s own definition and **controlled against A4's observed pair 2/2** before being stamped. §2.8's text is left unchanged. |
| **Gate passed BEFORE the arm** | Both symbols at **10:15:06 IST** (≥ 10:15:00), **0.00 %** deviation against their own 09:15 — NIFTY 944/944, SENSEX 780/780. |
| **E2 — SENSEX dte 0. The refusal FIRES** | Expected dte **0**, observed **0 — MATCH**; NIFTY expected **5** (corrected), observed **5 — MATCH**. Precondition **PASS**: ATM rows after the band **28 ≥ 10**, so the gamma test counts. `exact/365` ATM **0.2620**, NEAR **0.5140** — both over the 0.10 bar → **REFUSE**. |
| **Outcome use — the expiry leg is NOT amended** | §2.8 requires a pass on **both** E1 and E2 to start the evidence count. **E1 refused (S85) and E2 refuses**, so W1's *"charm to 15:30"* stays **UNRECORDED** and **L78-3's expiry leg is not amended**. E2 is **not** a T1 arm (T1 is scoped to dte 1–2), so **T1 remains UNDECIDED** and the 2026-10-07 re-run stands. |
| **Pre-registered absences all landed** | SENSEX `dte/365` and `dte/252` returned **0 rows** (`dte 0 ⇒ tt 0` trips the query's own `tt > 0`); NIFTY returned **all three** conventions, which the stamp required so that 0 NIFTY rows could not be read as the pre-registered absence; the dte-0 offset was an **expected NO-TEST** and is one at **0.09×**. |
| **Observations** | **(a)** E1 and E2 — two symbols, two expiry days, same 10:15 cycle — agree closely: ATM 0.2657 vs **0.2620**, NEAR 0.4949 vs **0.5140**. **n = 2.** **(b)** SENSEX `r_eff` **0.090615** is **not** evidence (failed its own precondition, `sd` 178.134 on a median of 3.9). **(c)** NIFTY `r_eff` **0.035718** at **12.83×** is a valid T3 point at **3.57 %**, just **below** the 3.64–3.81 % band — recorded unadjusted. |
| **Status unchanged, a fifth time** | **IN BUILD (S81) — build NOT started.** S87 added one pre-registered refusal and a corrected expectation. **Nothing here authorises the L7/L8 build.** |
| **Source** | `docs/research/capture_s84.md` **§2.12** (E2 result, in §2.11's shape) · `scratch/s87_l78/e2_0{4,4b,5,6,7}_*.out` · `e2_02_prereg.out`. |

**S89 — the L7/L8 views are DESIGNED, AUTHORED AND MEASURED PRE-APPLY, and nothing below
authorises the build. T1 is still UNDECIDED and the 10-07 arm still decides it. Status
unchanged, a sixth time.**

| Field | Detail |
|---|---|
| **What was produced, and what deliberately was not** | Bound spec `docs/research/s89_rulings/ENH-98_L78_design_spec_S89.md`; authored, **unapplied** DDL `sql/2026-10-03_s89_v_gex_greeks_l2.sql` — two views, `v_gex_greeks_l2_strike` (grain `symbol, expiry_date, strike`) and `v_gex_greeks_l2_net` (grain `symbol, expiry_date`). **No DDL applied, no object created, no database write.** Application lands **Mon 2026-10-05 ≥ 16:00 IST** with ENH-133 / ADR-030. Every figure measured this session as `merdian_ro`, read-only. |
| **PROVISIONAL stamp and a PRE-COMMITTED KILL, written before the measurement** | Both views are **display-only** and badged **"PROVISIONAL — T1 pending 10-07"** on every surface. **If 10-07 refuses T1** (`exact/365` median `gamma_relerr` > 0.10 at **both** ATM and NEAR) **both views are DROPped.** An **UNDECIDED** 10-07 extends the stamp, does not fire the kill and does not clear it — the third outcome is adjudicated **now**, not after the fact. |
| **Method: ANALYTIC Black-Scholes, explicitly NOT a finite difference off the ENH-131 grid** | The cheap route looks available and is not: the repricer sweeps **spot** at fixed σ and fixed T, so it carries **no σ axis and no t axis** and neither ∂/∂σ nor ∂/∂t can be read off it (**§D.45.6**). Closed forms (q = 0) for ∂Δ/∂σ, ∂Δ/∂t, ∂Γ/∂σ and ∂Γ/∂t at the observed spot. **L78-1 satisfied in full** — all four computed, each under a distinct name, **no column named bare `vanna` or `charm`**. |
| **The repricer exposes nothing per-strike, which is why this is a new view and not a projection** | `v_gex_repriced_flip` is grain **`(symbol)`**, 18 columns, one row per symbol. Its per-strike BS machinery lives entirely in CTEs and is **not published**. L7/L8 re-implement its leg set, `r`, `T` and Crore convention **verbatim**, which keeps L3 and L7/L8 reconcilable: a disagreement between them is about the derivative, never about which chain was priced. |
| **Units explicit, because an implicit unit is the defect here (TD-NEW-3, Rule 14)** | `_cr_per_volpt` = derivative ÷ **100** → per **+1 implied-vol POINT** (per +0.01 of σ, **not** per 1.00). `_cr_per_day` = derivative ÷ **365** → per **one CALENDAR day**, 365 not 252, weekends included per **L78-3**. Delta pair scales by `oi · S / 1e7` (δ-notional ₹ Cr, per **L78-1**); gamma pair by `oi · S² / 1e7`, which is `signed_gamma_exposure()`'s own convention. |
| **`r` barely matters here and `T` does — the OPPOSITE of the L3 result** | Sweeping r over **{0, 0.037, 0.065, 0.10, 0.12}** moves SENSEX dte 1 net ∂Δ/∂t by **0.22 %** and net ∂Δ/∂σ by **0.50 %**; NIFTY dte 5 by 7.6 % and 2.0 %. **The r convention that failed ENH-131's Gates 3 and 4 is not the sensitive axis for L7/L8.** T is: across `exact/365` / `dte/365` / `dte/252`, SENSEX **dte 2** net ∂Δ/∂t reads **−1760 / −1150 / −2746** Cr/day, a factor of **2.4**. Separately **§D.45.7**: the 10:15 cadence does **not** degrade `r_sess` (NIFTY 0.0609 n=18 vs 0.0598 n=140). |
| **`exact/365` chosen because T1 is written on it — and S86 observation (b) is NOT acted on** | At dte 1 S86 found `dte/252` ~**10×** better on gamma and recorded it **without** changing T1. This spec follows T1. **Changing a convention after seeing which arm it favours is the fitting a pre-registration exists to prevent**; if 10-07 re-opens it, these views change with T1 and not before. |
| **dte 0 SKIPPED, and on this layer that is measured rather than inherited from S62** | Net ∂Δ/∂t at 10:15: SENSEX **dte 2 −1,820** → **dte 1 −23,744** (13×) → **dte 0 −156,855** (86×); net ∂Γ/∂t at dte 0 **−4,951,550** Cr/day. A *"per calendar day"* rate published with **0.222 days** left is an instantaneous derivative extrapolated over a horizon that does not exist. An **independent control agrees**: median \|BS − vendor delta\| in the `[0.05, 0.95]` band reads **0.0031–0.0185 at dte 1–12** and **0.0643 at dte 0**. `status = SKIPPED_EXPIRY`, all four values NULL. |
| **L78-3's W1 expiry-day leg is NOT built** | **E1 (S85) and E2 (S87) both REFUSED**, so the leg stays **UNRECORDED** and L78-3's expiry clause is **not amended** — unchanged from S87, restated because a spec is exactly where such a leg would quietly reappear. |
| **The session gate, and its shape was earned by an EXPLAIN that FAILED twice** | `is_trading_session = count(DISTINCT spot) > 1`, windowed **00:00 IST on the ts date through ts INCLUSIVE** (no look-ahead), **write-and-flag** per ENH-133 D-3 clause 3 and now **ADR-030 D1**. Three gate shapes on a two-construct precursor, same data: plain CTE over a day window **11,040 ms** (Seq Scan, 2.52 M rows) · un-materialized correlated subquery **26,424 ms** (490 loops) · **`AS MATERIALIZED` joined on `(symbol, ts)` 164 ms**. **The first two breach the PostgREST 8 s ceiling — the exact ADR-021 failure, reproduced inside this file's own first draft.** |
| **2026-10-02 is why the gate exists, and it is the live default read** | Gandhi Jayanti: **83 distinct `ts`, 79,680 NIFTY rows, `distinct_spot = 1`** — passes a row count *and* a distinct-`ts` count (**TD-S89-NEW-1**) and fails only on distinct spot. At the live latest `ts` the net view returns **4 rows, all `is_trading_session = f`**: the default read today is a **frozen holiday**, flagged rather than silently published. |
| **Net vs gross — the two pairs differ, and the spec says which** | \|net\| ÷ gross-of-per-strike-nets over **eight arms**: ∂Δ/∂σ **0.844–1.000**; ∂Δ/∂t **0.957–1.000 on 7 of 8**, SENSEX dte 2 the exception at **0.181**; ∂Γ/∂σ **0.008–0.384**; ∂Γ/∂t **0.092–0.376**. The **delta pair's net is meaningfully signed** and nearly equals its gross — structurally, because `d2` flips sign at the money while `(oi_call − oi_put)` flips with it — while the **gamma pair's net is a cancellation residue and must not be read alone.** Both gross and `net_over_gross_*` ship, so **no consumer repeats the judgement ENH-131's Gate 2 made and got wrong.** |
| **Measured pre-apply, twice, and the MATERIALIZED hint is verified not assumed** | Both bodies run inline as queries, **no object created**: strike **210.280 / 186.476 ms**, net **157.714 / 191.610 ms**, 4 net rows both times — ~40× under the 8 s ceiling. `CTE Scan on gate` reports **`loops = 1`** in both plans, discharging the `.claude/rules/sql-views.md` obligation. Plans: `scratch/s89_l78/explain_plans.txt`. |
| **D2 four-clause status at apply** | **Clause 1 MET** · **clause 2 MET** · **clause 3 NOT MET — PENDING BY DECISION under ADR-025 Amendment B**, which suspends rendering until every layer carries a disposition; the surface, when lifted, is the Flows tab, badged PROVISIONAL · **clause 4 MET at apply** (DDL committed with `COMMENT` and `GRANT` as **LIVE** statements, TD-S81-NEW-5). **L7 and L8 stay PENDING, not BUILT — and would stay PENDING even if T1 passed**, because clause 3 is suspended for every layer. |
| **Grant pattern, measured from `pg_class.relacl` and not assumed** | Ten sibling board views read **`anon=r`**; **`v_gex_max_pain` and `v_gex_pin_maxpain` read `anon=rm`**, carrying MAINTAIN — the CASE-2026-09-22 shape, now filed as **TD-S89-NEW-5**. This file follows the majority, does not copy the anomaly and does not repair it. **`information_schema.role_table_grants` is useless here** — as `merdian_ro` it omits `anon`'s grants entirely. |
| **SENSEX dte 1–2 is the regime T1 covers and is where this layer is least reliable — five measured reasons** | (i) ENH-131 **Gate 3b gross fidelity FAILED at ~11 %** on the SENSEX 1-dte arm. (ii) The d1 control degrades **0.0031 → 0.0185** from dte 8 to dte 1. (iii) T-sensitivity is largest there, **and S86 observation (b) found the convention ordering reverses at dte 1**. (iv) Vendor `iv` is null-or-zero on **34 % / 36 % / 50 %** of SENSEX W1 rows at dte 2 / 1 / 0, `iv_max` **2062.81** on W2 — removed **by rule, never by eye**. (v) The precondition gradient **6.41× → 3.79× → 1.18×** is dispersion-driven and has not improved. |
| **The weakest joint, stated as an assumption rather than left implicit** | **10-07 tests gamma relative error. It does not test ∂Δ/∂t, ∂Γ/∂σ or ∂Γ/∂t, and no arm ever has.** The inference from *"gamma reproduces"* to *"its derivatives reproduce"* is an **assumption**: the derivatives carry `1/(2T)` and `1/σ` factors gamma does not, amplifying exactly the inputs worst at short dte. **A derivative-level arm is OWED and deliberately not specified here**, because writing it after seeing these numbers would be the same fitting the convention choice refuses. |
| **D-4 is in scope and is NOT satisfied by these views** | D-4 folds the today's-flow-vs-standing-book ΔOI classification into L7/L8 as a **parity prerequisite**. These views carry the **standing book only** (L78-2's primary). D-4's baseline is **previous close**, while shipped L13 `v_oi_rotation_since_open` anchors at **09:15 same-session open**, front expiry only. **Operator PARKED it 2026-10-03**; filed as **PPC-1** in `docs/research/post_parity_candidates.md`, where the measured `v_oi_prev_close_snapshots` execution of **25,117 ms** (~3× the 8 s ceiling) is recorded so it is not re-measured. |
| **Also not built, recorded so the omissions are visible** | L78-2's *"today's new positions"* secondary leg · the **monthly** expiry legs (capture holds exactly W1 and W2 — `n_expiry = 2` every session 09-28 → 10-02, both symbols — a **capture limit**, not a filter, behind the TD-S81-NEW-14 stage-2 redefinition) · any reconciliation of SENSEX `r_sess ≈ 0.10` against `r_eff` **3.57–3.81 %**, filed as **TD-S89-NEW-3**. |
| **Status unchanged, a sixth time** | **IN BUILD (S81) — build NOT started.** S89 added a bound spec, authored-unapplied DDL, a pre-apply EXPLAIN, a pre-committed kill and a D2 clause-by-clause status. **None is a build, and nothing here decides T1.** |
| **Source** | `docs/research/s89_rulings/ENH-98_L78_design_spec_S89.md` · `sql/2026-10-03_s89_v_gex_greeks_l2.sql` · `scratch/s89_l78/` · rulings **L78-1/-2/-3**, **D-4**, **TD-S86-NEW-9** (`rulings_s89.md`) · **§D.45.6**, **§D.45.7** · **PPC-1**. |

| Field | Detail |
|---|---|
| Status | **IN BUILD (S81, 2026-09-23)** — deferral LIFTED |
| Filed | 2026-05-13 (Session 28 P2) · **deferral lifted 2026-09-23 (Session 81)** |
| Source | ADR-002 v2 §P8 (second-order Greeks principle); Assumption Register §D.10.8 (LIVE — pending Phase 3 backtest). Verbal NEW in S27 as "ENH-85"; formal filing deferred to S28 by operator consent; renumbered to ENH-98 at S28 filing due to slot-85 collision with PROPOSED-DEFERRED PO3 Session Direction Lock (S13, design space reduced via Exp 47b S15). |
| Priority Tier | 2 |
| Build cost | TBD when Phase 2 plan locks; rough ~1 session for compute + table |
| Blocks | Phase 3 writer's strategy mode (sellers). Phase 1 buyer + Phase 2 spreads not blocked. |
| Blocked by | **NOTHING as of S81.** Previously: *"Phase 2 (spreads) deployment plan commitment."* **Operator decision S81: the deferral is LIFTED.** The block existed because vanna/charm had no Phase-1 consumer; **Hedgewall parity L7 (vanna) and L8 (charm) are that consumer.** Build L7 and L8 under **this existing ID** — do not mint a new one. Parent remains ADR-002 v2 §P8. |
| Build gate, NOT yet met | The go/no-go measurement is **INCONCLUSIVE and must be re-run before any build starts.** The stated stopping rule — refuse if `gamma_rel_err_med > 0.10` in ATM **and** NEAR — was **neither met nor passed**: under `dte/365` ATM read 0.0739 (so no refusal) while NEAR read 0.127 (so no pass). **Calendar-year time fits better than trading-day time** (ATM 7.4 % on `dte/365` vs 12.9 % on `dte/252`), but `dte/365` and `exact/365` are **indistinguishable at 2 DTE** (0.0739 vs 0.0757) — **they only separate at 0–1 DTE, which is exactly when it matters.** That is a fact about the test, not about the conventions. |
| Why the sample was contaminated, and it was self-inflicted | `gamma_metrics` was joined for spot when **`option_chain_snapshots` carries its own `spot` column on the same row at the same moment** (0 nulls on 66,528 rows). Worse, the gap is not drift: the chain was at 15:40 and the spot at ~15:20, and per **ADR-022** the index is **frozen 15:15–15:28** with the settled close in the 15:29 bar — **the two straddle the auction boundary, i.e. two different market states.** Quantified: SENSEX `ocs.spot` 74,529.08 vs the 74,653.2 used = **124 points, 0.17 %**; via `delta_err ≈ gamma × dS` a 0.046 delta error implies ~75 points — same order, same direction. **The spot mismatch accounts for most of the error.** |
| Vendor greek coverage is partial and the wings are junk | **133 of 392** SENSEX front-expiry rows (**34 %**) carry `iv` zero or null — the TD-S79-NEW-8 shape at the **greek** level — and `iv` reaches **337.86** on the wings. Those are not volatilities. **They must be excluded BY RULE, never by eye**: the re-run uses a `abs(vendor delta) ∈ [0.05, 0.95]` band and **reports how many rows the rule removed.** |
| Re-run conditions | **Mid-session ~11:00 IST, not post-close**, both symbols, NIFTY at dte ≥ 1 and SENSEX dte 1; spot from `option_chain_snapshots.spot` — **the same row as the greeks**. Same three conventions, same stopping rule. The ready-to-paste query, two defects already corrected in it (an `exact/365` term off by exactly one day, and a `round(double precision, int)` that would have thrown `42883`), and a **prediction stated before the re-run** — ATM `delta_abs_err` should fall from ~0.046 to well under 0.01, and **if it does not, the spot explanation is wrong** — are all in the S81 doc-close notes. |
| Area | Market structure intelligence / writer's risk model |

**Context.** ADR-002 v2 P8 introduces second-order Greeks — vanna (dδ/dIV) and charm (dδ/dt) — as Phase 3 prerequisites. For sellers (Phase 3 writer's strategy mode), these surfaces govern when a written position's delta drifts away from initial neutrality due to IV shifts (vanna) or time decay (charm), independent of underlying move. The buyer/writer inversion principle (ADR-002 v2 §Buyer-Writer Inversion) means the same gamma layer is consumed differently: buyers care about gamma magnitude for convexity; writers care about vanna + charm to predict when their delta-hedged book becomes accidentally directional.

**What this enhancement ships** (when triggered).

1. **Compute extension to `compute_gamma_metrics_local.py`** (or new sibling writer) — per-strike vanna + charm. Existing greeks pipeline already produces delta/gamma/theta/vega; extending to second-order is mechanical given the BS pricing infrastructure (ENH-33 PRODUCTION).

2. **Storage.** Either extension columns on `gamma_metrics` (`vanna_atm`, `charm_atm`, plus per-strike fields in `raw` JSONB) or a dedicated `greeks_l2_analytics` table. Schema decision deferred until build session.

3. **Reader stubs.** None at Phase 1. Phase 2 (spreads) may opportunistically consume vanna for vol-spread structural detection. Phase 3 (writers) is the primary consumer.

**Why defer.** Phase 1 buyer architecture has no operational consumer of vanna/charm — they are risk-advisory at best. Building them now incurs storage + compute cost with no Phase 1 lift. ADR-002 v2 §P8 falsification commitment: revisit only when Phase 2 deployment plan is committed; revisit gate is operator decision, not data-driven.

**Cross-references.**

- ADR-002 v2 §P8 — source spec.
- ADR-002 v2 §Buyer-Writer Inversion — architectural framing for why vanna/charm are writer-specific.
- Assumption Register §D.10.8 — Phase 1/2 consumption deferred until Phase 2 imminent.
- ENH-20 (delta hedging cadence, Tier 2 PROPOSED) — long-deferred companion that would consume the same compute layer.
- TD-NEW-15 — cross-document rename propagation tracking the S27/S28 "ENH-85" → ENH-98 references.

**S91 / AM-2 — T1 = PASS on the A5 arm, measured against a pre-registered expectation.
The six-session blocker is cleared. The build is still NOT started.**

| Field | Detail |
|---|---|
| **The arm** | **A5 — SENSEX dte 1**, read **2026-10-07 10:15:59 IST**, the re-run owed since S89 and carried through the S90 list. Artefacts in `scratch/s91_l78/`. |
| **Pre-registered BEFORE the read, and the hash is the proof** | `a5_02_prereg.out`, sha256 **`2a978967f95680dcc68ac01fc4957a210debbb1accb921e618328cb35ef17eb4`**, recorded in `a5_02_prereg.sha256` before the result query ran. This is the clause the S83/§D.40.1 discipline exists for: **the belief was stated, then measured** — the number was not adjusted until it passed, and the hash is what makes that checkable rather than claimed. |
| **Result — `exact/365`, SENSEX dte 1** | `gamma_relerr_med` **ATM 0.0716**, **NEAR 0.0369**, with **ATM rows n = 28 ≥ 10**. Against the other conventions on the same rows: `dte/365` ATM **0.1528** (NEAR 0.0768), `dte/252` ATM 0.0045. **`exact/365` is confirmed a third time**, and at dte 1 it separates from `dte/365` by a factor of ~2.1 at ATM. |
| **NIFTY, same read, dte 6** | `exact/365` ATM **0.0204** / NEAR **0.0250** / FAR 0.0295, n = 18 / 29 / 58 — consistent with S82's 5-DTE reading and not the arm under test. |
| **T1 PASSES — and what that does NOT mean** | The **row-count gate was pre-registered as independent of the offset ratio**: the gamma reading is gated on ATM rows ≥ 10 after the delta band, "whatever the offset ratio does". 28 ≥ 10, so the gamma verdict stands on its own. **T1 is no longer the L7/L8 blocker.** But **a PASS does not build the views, and does not authorise the build** — the same sentence this entry has carried since S81. Status is unchanged for a **seventh** session. |
| **The pre-committed DROP has nothing to drop** | S89 badged the L7/L8 views **PROVISIONAL with a pre-committed DROP if 10-07 refused**. S90-A scoped its apply to ENH-133, so **the views were never created** — 10-07 did not refuse, and the DROP is moot rather than discharged. Recorded so a later reader does not infer the DROP was executed. |
| **OPEN — `r_eff` 3.08 % against T3's definition** | NIFTY reads **`r_eff` 0.030777 = 3.08 %**. Pre-registration stated `r_eff` at dte 1 as **UNKNOWN**, deliberately not as an expected no-test, because the 3× guard has gone **both ways** on SENSEX (A4 at the same dte read **1.18×, FAIL**; A3 at dte 2 read **3.78×, PASS**) and a one-sided expectation would have been invented. **This reading gates the `r_eff` point ONLY and cannot touch the gamma verdict.** Owed: check 3.08 % against **T3's definition of `r_eff`** before it is used for anything — the `r_sess`/`r_eff` definitional split is still open as **TD-S89-NEW-3**. |
| **Status** | **IN BUILD (S81) — build NOT started. T1 cleared; L7/L8 un-applied; `r_eff` definition owed.** |

**History.** 2026-05-11 (Session 27) NEW verbally in ADR-002 v2 acceptance scope, as "ENH-85". 2026-05-13 (Session 28) formal Enhancement Register filing as **ENH-98**; renumbered ENH-85 → ENH-98 due to slot-85 collision with the PROPOSED-DEFERRED PO3 Session Direction Lock (ENH-85 OLD = filed Session 13, design space reduced via Exp 47b Session 15 — slower-anchor path falsified; remaining paths hard PO3 lock OR persistence filter; full entry at Part 4 § ENH-85). Status PROPOSED. Cross-doc rename propagation queued as TD-NEW-15.

---

*End Session 28 P2 new ENH entries block. Next session entries land below this line.*

---

### ENH-100 — Outcomes-magnitude profiling + ATM PnL + DTE (extend `ict_primitive_outcomes` schema 8+ cols)

| Field | Detail |
|---|---|
| Status | **IMPLEMENTED** (v3 S32 — schema extension + initial writer against `hist_atm_option_bars_5m`; v6 mid-S33 — extended for ENH-103 retest cohort; **v7 S33 — chain-table held-strike rebuild via ADR-011**). Coverage 20-44× lift on populated M5 cells; median PnL flipped universally negative (v6) → universally positive on every directional cell with real spot edge post-v7. |
| Filed | 2026-05-21 (Session 31-B P0 priority) |
| Source | S31-B ADR-009 Phase-1 holdout validation produced direction-of-edge verdicts (H FVG retest VALIDATED, M5 FVG REFUTED, OB retest paradox surfaced) but the current `ict_primitive_outcomes` schema carries only `forward_30m_pct` — magnitude characterization is impossible. Operator's six follow-up questions at S31-B Q2 sanity check all gate on per-primitive magnitude data: (1) "how far did the move go?", (2) magnitude profiling by TF×type, (3) ATM PnL + DTE — what does an ATM option actually return from primitive formation?, (4) sweep visual ID + reversal magnitude, (5) optimum stop loss (blocks ENH-101), (6) optimum entry technique, (7) D/H FVG retest distance characterization. All seven questions answerable only with extended outcomes table. |
| Priority Tier | 1 (P0 priority for S32 — gates ENH-101 + answers all six magnitude questions) |
| Build cost | ~1 session: schema extension + outcomes re-compute + ATM option join. Re-compute cost ~30s/symbol per S31-B Task 4 baseline (NIFTY 8838 + SENSEX 10561 primitives in 156.3s combined). |
| Blocks | ENH-101 stop-loss optimization (MAE column must exist on outcomes table first). Operator's six magnitude questions all gate here. |
| Blocked by | None — `ict_primitive_outcomes` table exists post-S31-B Task 3 DDL deploy; schema extension is additive. |
| Area | Market structure intelligence / outcomes characterization layer |

**Context.** S31-B Wave 1 backfill produced `ict_primitives` (8838 NIFTY + 10561 SENSEX) and `ict_primitive_outcomes` (1:1 row count) over the 2025-04-01 → 2026-05-19 window. Q1 counts sanity check confirmed healthy primitive emission across W/D/H/M5; Q2 WR sanity check exposed the OB retest paradox (formation > retest for OBs) and BULL_FVG-with-OB-context lift; ADR-009 Phase-1 holdout split (train 2025-04-01 → 2026-02-28 vs holdout 2026-03-01 → 2026-05-19) returned its headline finding: NIFTY/SENSEX H BEAR_FVG + BULL_FVG retest holds AND strengthens on holdout across both symbols, both directions (+10.2 to +25.7pp deltas; train WRs 64.3-76.6%, holdout WRs 80.8-92.0%). Standalone M5 FVG refuted on holdout (at-or-below 50% baseline). The headline edge is validated; what's missing is magnitude characterization.

**What this enhancement ships.**

1. **Schema extension to `ict_primitive_outcomes`** — eight additive columns:
   - `forward_5m_pct numeric` — return at +5 minutes from primitive valid_from
   - `forward_15m_pct numeric` — return at +15 minutes
   - `forward_60m_pct numeric` — return at +60 minutes
   - `forward_120m_pct numeric` — return at +120 minutes
   - `forward_eod_pct numeric` — return at session close (15:30 IST) of primitive's session
   - `mfe_pct numeric` — maximum favorable excursion as percent (directional: positive for BULL primitives if spot moves up; positive for BEAR primitives if spot moves down)
   - `mae_pct numeric` — maximum adverse excursion as percent (the magnitude that disqualifies trades; gates ENH-101)
   - `time_to_mfe_min integer` — minutes from valid_from to MFE peak (answers operator's "T+10-20m flip bucket WR 64.3%" S30 finding — does the magnitude peak match the win-rate sweet spot?)

2. **ATM option PnL join** — four additional columns derived from joining `option_chain_snapshots` at primitive `valid_from` timestamp to identify the at-the-money strike, then tracking that strike's CE (for BULL primitives) or PE (for BEAR primitives) forward:
   - `atm_pnl_5m_pct numeric` — ATM option return at +5 minutes
   - `atm_pnl_15m_pct numeric` — at +15 minutes
   - `atm_pnl_30m_pct numeric` — at +30 minutes (parallel to existing `forward_30m_pct` spot column)
   - `atm_pnl_60m_pct numeric` — at +60 minutes

3. **DTE-at-formation column** — `dte_at_formation integer` derived from primitive valid_from timestamp against weekly expiry calendar (NIFTY Tue per NSE 2025+ change, SENSEX Thu per BSE). Answers "ATM PnL + DTE — what does an ATM option actually return?" by enabling DTE-bucketed slices of the ATM PnL columns.

4. **Re-compute outcomes** — extend the S31-B Task 2 writer `build_ict_primitives.py` outcomes computation block to populate the 13 new columns per primitive. Per S31-B Task 4 baseline (156.3s for 8838+10561 primitives across NIFTY+SENSEX), expected re-compute time ~30s per symbol if option chain lookups are cached per session.

5. **Schema migration discipline** — ALTER TABLE ADD COLUMN x13 + NOTIFY pgrst, 'reload schema'. Doc Protocol v4 Rule 10 trigger MET (schema-affecting change) — ENH-100 ships with **ADR-010 schema extension** (drafted at build time, accepted before code lands; lightweight since schema is additive and table is research-tier not load-bearing).

**Why P0 priority.** All six of the operator's S31-B Q2 follow-up questions (magnitude profiling, "how far did the move go", ATM PnL + DTE, sweep reversal magnitude, optimum stop loss, optimum entry technique, D/H FVG retest distance) gate on this enhancement. ENH-101 stop-loss optimization is structurally blocked (MAE distribution prerequisite). ENH-102 H-FVG-retest signal isolation can begin without this but its operational sizing parameters (entry price tolerance band, stop placement, exit horizon) are calibrated from this data. Until ENH-100 ships, the holdout-validated edge cannot be turned into live trading rules.

**Falsification commitment.** ENH-100 is infrastructure not a hypothesis — its only failure mode is implementation defect. Falsification criterion: post-build, the new columns must agree with locally-computed forward returns from `market_spot_snapshots` to within 1bp on a 100-sample audit; ATM PnL columns must agree with `hist_option_bars_1m` premium-percent change to within 5% on a 100-sample audit. Discrepancies beyond these thresholds indicate writer bug.

**Cross-references.**

- ADR-009 §Phase 1 — outcomes table is the canonical home for holdout validation; magnitude columns extend Phase 1 split into magnitude-stratified analysis.
- ENH-101 — stop-loss optimization; blocked by ENH-100 (MAE column prerequisite).
- ENH-102 — H-FVG-retest signal isolation; consumer of ATM PnL + MFE/MAE columns for live routing rule calibration.
- ADR-004 (S31-A acceptance) — ICT primitive canon Wave 1 produced the 5 primitives whose outcomes get magnitude-extended here.
- Operator S31-B follow-up questions (six). All answerable with the extended schema; none answerable with current 1-column outcomes.

**History.** 2026-05-21 (Session 31-B) NEW filed as **ENH-100** during S31-B doc-close. Numbered ENH-100 to skip ENH-99 reserved slot (per S29/S30 memory: ENH-99 reserved for TD-080 Dhan 429 retry layer + circuit breaker; S31-B does not consume the reservation). Status PROPOSED. P0 priority for S32 — first item in starter prompt.

---

### ENH-101 — Stop-loss optimization from MAE distribution (90th pct of profitable trades per TF×type×direction)

| Field | Detail |
|---|---|
| Status | **PROPOSED — blocked by ENH-100** |
| Filed | 2026-05-21 (Session 31-B P1 priority — blocked) |
| Source | Operator S31-B Q2 follow-up #5 "optimum stop loss" — direct response. Methodology: for each (timeframe, primitive_type, direction) cell with N≥30, compute the 90th percentile of MAE among trades that ended profitable at the canonical exit horizon (forward_30m_pct > 0 for canonical; extensible to forward_60m for H-FVG-retest signals per ENH-102). That 90th-pct MAE value is the stop-loss threshold that would have preserved 90% of winning trades while exiting losing trades earlier. |
| Priority Tier | 1 (P1 for S32 — blocked by ENH-100; unblocks immediately after) |
| Build cost | ~0.5 session post-ENH-100: SQL aggregation + per-cell percentile + Pine overlay annotation (stops drawn alongside zones). |
| Blocks | Sizing layer can use stop-distance directly for Kelly fraction adjustment. Wire to existing tier multiplier path (if re-enabled per ENH-76/77/88 D.13.1 live-cohort validation). |
| Blocked by | **ENH-100** — MAE column must exist on `ict_primitive_outcomes` table before this query is runnable. Strict dependency, no workaround. |
| Area | Market structure intelligence / risk model |

**Context.** Standard stop-loss design in MERIDIAN to date has been ad-hoc per primitive type (zone-bound, ATR-based, fixed pp). S31-B's ADR-009 Phase-1 holdout validation surfaced a structural finding: when an FVG retest signal works (H FVG retest 80-92% holdout WR), the question of "how much room to give the trade before stopping out" is answerable from the cohort's own MAE distribution. The 90th-percentile MAE of winning trades is the conservative-but-tight stop: it preserves 90% of winners while exiting the 10% of winners that had the deepest drawdowns alongside the losers that never recovered.

**Methodology.**

1. **Per-cell aggregation** — group by (`symbol`, `timeframe`, `primitive_type`, direction inferred from type, `retest_or_formation` based on entry semantics). Compute 90th percentile of `mae_pct` (negative-valued, so 90th pct is closer-to-zero — the larger absolute value is the 10th pct of winners). Filter to N≥30 per cell; cells below N≥30 inherit parent-cell stop (broader TF or pooled across symbols).

2. **Tabular output** — per-cell stop_distance_pct table joined back to live signal builder for runtime lookup. Schema: `(symbol, tf, primitive_type, direction, mode, n, mae_p90_pct, generated_at, source_window)`. Versioned by `generated_at` for audit.

3. **Pine overlay annotation** — extend `generate_pine_overlay.py` to draw stop-loss horizontal line alongside each zone's entry band (existing tier system T1/T2/T3 by spot proximity). Stop computed from zone entry price + signed `mae_p90_pct`.

4. **Live routing wire** — `enrich_signal_with_ict()` adds `stop_distance_pct` to the signal payload for downstream Kelly sizing layer to consume. Reversible via `MERDIAN_ENH101_ENABLED` env flag pattern (mirror S26 ENH-55 / S30 ENH-76/77/88 reversibility per D.13.1).

**Falsification commitment.** Post-deploy 30-trading-day audit: compare live MAE of trades exited at the computed stop vs. trades that would have completed at the canonical exit horizon. If the stop systematically exits trades that would have profited at horizon (false-positive stops > 25% of trades), the 90th-pct threshold is too tight and gets relaxed to 95th-pct; if it allows too many losers to deepen (drawdown beyond stop in <5% of trades not flagged), threshold tightens to 85th-pct. Threshold is a hyperparameter, not a structural finding.

**Cross-references.**

- ENH-100 — strict prerequisite (MAE column).
- ENH-102 — H-FVG-retest signal isolation is the natural first consumer (highest-confidence signal class, stops most informative there).
- ADR-009 §Phase 1 — graduated split discipline applies (Phase 1 N≥30 cells get the stop; smaller cells inherit).
- D.13.1 cohort-translation general principle — stops computed on historical cohort require live-cohort re-validation per the N≥30 per-cell threshold; env-flag default OFF.

**History.** 2026-05-21 (Session 31-B) NEW filed as **ENH-101**. Blocked by ENH-100. Status PROPOSED.

---

### ENH-102 — H-FVG-retest signal isolation: codify the holdout-validated edge into live routing

| Field | Detail |
|---|---|
| Status | **PROPOSED** |
| Filed | 2026-05-21 (Session 31-B P1 priority — independent of ENH-100/101 for filing) |
| Source | S31-B ADR-009 Phase-1 holdout split (train 2025-04-01 → 2026-02-28 vs holdout 2026-03-01 → 2026-05-19) returned the headline finding: NIFTY/SENSEX H BEAR_FVG + BULL_FVG retest **holds AND strengthens** on holdout across both symbols, both directions: NIFTY H BEAR_FVG retest 75.0 → 85.2 (+10.2), NIFTY H BULL_FVG retest 64.3 → 90.0 (+25.7), SENSEX H BEAR_FVG retest 76.6 → 92.0 (+15.4), SENSEX H BULL_FVG retest 70.2 → 80.8 (+10.6). All four buckets simultaneously holdout-validated. **This single finding justifies the entire S31-B effort.** |
| Priority Tier | 1 (P1 for S32 — independent of ENH-100/101 for filing; integration target is S31-C consumer-rewire) |
| Build cost | ~1 session for routing-rule spec + env-flag gate + smoke test. Operator decision on Kelly tier / sizing posture lands at integration time. |
| Blocks | S31-C consumer rewire scope (the validated edge is the canonical first signal to route through any rewired consumer layer). |
| Blocked by | None for filing. **Live deployment blocked by ENH-100** (need magnitude characterization for sizing/stop) and D.13.1 cohort-translation pre-flight check (re-run on `signal_snapshots` runtime cohort before production deployment per S30 general principle). |
| Area | Signal architecture — live routing rule |

**Context.** S31-B's most consequential finding. Four conditions independently holdout-validate the same signal class: H-timeframe Fair Value Gap retests on both NIFTY and SENSEX, both BEAR and BULL direction, holdout sample N=27-30 per cell with WR 80.8-92.0%. The deltas vs train (+10.2 to +25.7pp) are large and asymmetric in the favorable direction (holdout exceeds train, opposite of overfit signature). M5 FVG standalone is at-or-below baseline in holdout (refuted as standalone). OBs are inconclusive at N. Sweeps hold modestly at ~60%. Displacement_UP holds 70-87% across TFs. The H-FVG-retest cell is the single highest-confidence edge in the entire S31-B cohort.

**What this enhancement ships.**

1. **Routing-rule spec** — codify the four-bucket H-FVG-retest pattern as a live signal routing preference. When a signal candidate is generated and matches (timeframe='H' AND primitive_type IN ('BULL_FVG','BEAR_FVG') AND mode='retest'), route preferentially over formation-mode entries. Sizing posture: TIER1 candidate pending ENH-101 stop calibration.

2. **Env-flag gate** — `MERDIAN_ENH102_ENABLED` default OFF until D.13.1 live-cohort re-validation passes. Mirror of S30 reversibility pattern: explicit `=0` in `.env`, audit-friendly, code-path lit but inactive, reversible without code change.

3. **Live-cohort re-validation pre-flight** — before flag flip to `=1`, run S30-style cohort progression on live `signal_snapshots` filtered to H-FVG-retest events. Cell N must reach ≥30 per (symbol, direction) live-cohort bucket; WR must land within 10pp of S31-B holdout WR (per D.8.2 graduated-strictness tolerance at N≥30). If transfer-confirmed, flag goes `=1`; if not, escalate to architect review.

4. **Telemetry** — emit `caution_string` or `raw` field tag `enh102_route_preference` on each signal carrying the routing-preference application; downstream P&L attribution can isolate ENH-102-routed cohort from baseline.

**Why P1 not P0.** The signal is validated; the operational layer to consume it cleanly does not yet exist. S31-C consumer rewire is the natural integration target; until that lands, wiring ENH-102 into the current `build_trade_signal_local.py` gate stack means it sits behind LONG_GAMMA + ENH-76/77/88 (env-disabled per S30) + DTE + confidence threshold. The holdout-validated edge would still be 99.4% rejected per S30 gate-stack-inversion finding. Cleaner integration path: wire after S31-C rewire scope clarifies the gate stack ordering.

**Falsification commitment.** If live-cohort re-validation at N≥30 fails the 10pp transfer threshold per D.8.2, ENH-102 stays env-flagged off pending architect review. If live deployment passes pre-flight but produces drift in either direction (live WR >15pp from holdout WR over a 60-day window with N≥30), env-flag flips back to `=0` and ENH-102 is re-classified as cohort-specific not transferable. The signal's validity claim is graduated, not absolute.

**Cross-references.**

- ADR-009 §Phase 1 — holdout split discipline is the source of the validation; H-FVG-retest is the first signal to clear it cleanly.
- D.13.1 cohort-translation general principle — applies to ENH-102 deployment; live-cohort re-validation required before flag flip.
- D.8.2 graduated-strictness — 10pp tolerance at N≥30, 15pp at 30≤N<60.
- ENH-100 — required for sizing/stop calibration before flag flip (entry/exit posture under-specified without magnitude data).
- ENH-101 — provides the stop-loss threshold for the live routing rule.
- S31-A ADR-004 §5.2 — FVG canonical detection (the H-FVG-retest signal's primitive source).
- TD-S30-NEW-3 — OB attachment broken at signal-builder layer; affects OB-pattern signals; does NOT affect FVG patterns. ENH-102 is unblocked by TD-S30-NEW-3 because FVG attachment was empirically the highest-attachment pattern in S30 audit.

**History.** 2026-05-21 (Session 31-B) NEW filed as **ENH-102**. Status PROPOSED. P1 priority for S32 — integration target S31-C.

---

*End Session 31-B P0/P1 new ENH entries block (ENH-100 + ENH-101 + ENH-102). Next session entries land below this line.*

---

### ENH-103 — Retest-anchored option PnL columns (extend `ict_primitive_outcomes` schema 5 cols)

| Field | Detail |
|---|---|
| Status | **IMPLEMENTED** (v6 mid-S33 — schema extension + writer extension against `hist_atm_option_bars_5m`; **v7 S33 — chain-table held-strike rebuild via ADR-011**). |
| Filed | 2026-05-22 (Session 33 mid-session, P0-derived from ENH-100 cohort analysis surfacing retest-anchor magnitude gap) |
| Source | S33 ENH-100 cohort analysis showed retest-mode primitives had no option-PnL anchor — ATM PnL columns were formation-anchored only. Retest cohort empirical validation of ADR-009 §Phase 1 H-FVG retest finding (S31-B headline edge) requires retest-anchored option PnL to confirm spot-WR finding survives translation to real-money held-strike PnL. |
| Priority Tier | 1 (P0 — gates ADR-009 §Phase 1 empirical confirmation cross-symbol with held-strike option PnL) |
| Build cost | ~0.5 session combined (SQL migration + writer extension + backfill ~5 min mid-session for v6; chain-table rebuild rolled into v7 same session via ENH-106). |
| Blocks | ENH-102 H-FVG-retest live routing (sizing/stop calibration prerequisite on retest cohort PnL distribution). |
| Blocked by | None — `ict_primitive_outcomes` table exists post-S31-B Task 3 DDL deploy; schema extension is additive. |
| Area | Market structure intelligence / outcomes characterization layer — retest anchor |

**What this enhancement ships.**

1. **Schema extension to `ict_primitive_outcomes`** — five additive columns:
   - `option_pnl_5m_pct numeric` — ATM option return at +5 minutes from primitive retest anchor (NULL for formation-only primitives)
   - `option_pnl_15m_pct numeric` — at +15 minutes
   - `option_pnl_30m_pct numeric` — at +30 minutes
   - `option_pnl_60m_pct numeric` — at +60 minutes
   - `option_pnl_eod_pct numeric` — at session close (15:30 IST) of retest's session

2. **Writer extension** — `build_ict_primitives.py::compute_retest_atm_pnl` populates the 5 new columns per retest anchor for primitives that retest (per existing `compute_retest_outcomes_zone` / `compute_retest_outcomes_level` enumeration).

3. **Schema migration** — ALTER TABLE ADD COLUMN x5 + NOTIFY pgrst, 'reload schema'. Doc Protocol v4 Rule 10 trigger MET (schema-affecting change) — ENH-103 schema covered under ADR-010 v3 §"Schema extension" umbrella (ADR-011 supersedes only §"Source table choice" clause).

**Why P0.** S31-B headline finding (4 H-FVG-retest buckets HOLD AND STRENGTHEN on holdout, +10.2 to +25.7pp deltas, WR 80.8-92.0%) was spot-WR-only. ADR-009 §Phase 1 calibration discipline requires empirical confirmation with real-money metrics before live-routing flag flip per D.13.1. Retest-anchored option PnL is that confirmation layer.

**Falsification commitment.** Same architecture as ENH-100 — column agreement to within 5% of chain-table premium-percent change on 100-sample audit. Post-ADR-011, this criterion is tautological (writer reads chain directly); replaced with strike-rounding + expiry-calendar lookup correctness audit per TD-S33-NEW-3.

**Empirical results (post-ADR-011 v7 rebuild).** Retest coverage 12%→65% of retested primitives. NIFTY D BULL_FVG retest median 30m +11.7% / median 60m +22.3% / WR 88.2% / N=17 (strongest single retest cell); NIFTY H BEAR_FVG retest +4.8% / 7.3% / 72.5% / N=51; NIFTY H BULL_FVG retest +3.8% / 2.1% / 60.0% / N=50; SENSEX H BEAR_FVG retest +9.9% / 6.3% / 75.6% / N=45; SENSEX H BULL_FVG retest +7.0% / 6.7% / 68.4% / N=38. **ADR-009 §Phase 1 H-FVG retest finding empirically confirmed cross-symbol with held-strike option PnL — two independent metrics agreeing (spot-WR S31-B + option-PnL S33).** **M5 OB retest paradox CONFIRMED at option-PnL level — FALSIFIED as edge** (NIFTY M5 BEAR_OB retest median 30m -11.1% / WR 35.3% / N=17; all M5 retest cells negative median).

**Cross-references.**

- ADR-009 §Phase 1 — empirical confirmation layer; D.14.1 strengthened from spot-WR-only to spot-WR + option-PnL.
- ADR-011 — supersedes ENH-103 v6 source-table choice (`hist_atm_option_bars_5m` → `hist_option_bars_1m` chain with held strike); schema unchanged.
- ENH-100 — co-rebuilt to v7 in the same patch; formation-anchored and retest-anchored option PnL now share chain-table architecture.
- ENH-102 — H-FVG-retest live routing; live-deploy now has both sizing/stop magnitude (ENH-100) AND retest-cohort PnL distribution (ENH-103) as inputs.
- D.14.3 (Assumption Register) — M5 OB retest paradox; D.14.3 promoted from investigation-queued to falsified at option-PnL level.
- D.15.1 (Assumption Register) — chain-table canonical for held-strike PnL VALIDATED-IMPLEMENTED via this enhancement's v7 rebuild.

**History.** 2026-05-22 (Session 33 mid-session) NEW filed as **ENH-103** as schema extension + writer extension v6 against `hist_atm_option_bars_5m`. Cohort analysis post-v6 showed universally-negative median option PnL — diagnosed as source-table mismatch (operator pushback on "sparse vendor data" framing → architectural diagnosis → ADR-011 + ENH-106 v7 chain-table rebuild). 2026-05-22 (Session 33) **v6 → v7 IMPLEMENTED via ENH-106** (chain-table held-strike rebuild). Status flips to IMPLEMENTED post-v7 cohort flip (universally negative → universally positive medians on directional cells).

---

### ENH-106 — Chain-table held-strike ATM PnL rebuild (ADR-011 implementation)

| Field | Detail |
|---|---|
| Status | **IMPLEMENTED** (S33 v7 writer patch deployed + TRUNCATE + full re-backfill 1775.9s rebuilt 19,399 outcomes; **S35 v8/v8.1/v8.2 dual-source layer added** — `compute_retest_atm_pnl` + `compute_atm_pnl_and_dte` route per-tuple by `CHAIN_TIER_BOUNDARY_UTC = 2026-04-01` to `hist_option_bars_1m` (pre) or `historical_option_chain_snapshots` (post); `_prefetch_hocs_for_tuple` helper added; `option_pnl_source` audit column annotates outcome rows `'merdian_hist_5m'` (HOCS-sourced post-Apr-2026) or `'hist_option_bars_1m'` (vendor-sourced pre-Apr-2026); expiry calendar UNIONs vendor + HOCS via `get_hocs_distinct_expiries(text)` RPC + `idx_hocs_symbol_expiry` covering index; TRUNCATE + full re-backfill 19,571 outcomes in 2,107s — 81% post-Apr-2026 retest recovery on zone-primitive denominator). |
| Filed | 2026-05-22 (Session 33) |
| Source | S33 ENH-100 v3 + ENH-103 v6 cohort analyses both showed universally-negative median option PnL across every (symbol, tf, primitive_type, direction) cell — contradicting Exp 2's known +70% T+30m expectancies on BULL_OB. Operator challenged "sparse vendor data" framing with verified knowledge (12 months of chain data paid for and validated dense); architectural diagnosis within one push-back cycle: `hist_atm_option_bars_5m` is the 27k-row aggregated table built for **wick-reversal analysis** (read by `experiment_26/27/27b`), NOT for held-strike PnL across horizons. Same-strike enforcement on rolling-ATM source filters 50-70% of primitives where vendor rolled ATM — non-random self-selection against winners. Canonical source for held-strike PnL is `hist_option_bars_1m` chain (54.8M rows, dense, paid-for) with manual ATM strike picking + held strike across horizons. ADR-011 mandatory per Doc Protocol v4 Rule 10 (reversal of ADR-010 v3 settled decision). |
| Priority Tier | 0 (P0 — architectural correction blocking trust in ENH-100/103 outputs) |
| Build cost | 1 session — patch script (4 substitutions) + dry-run + live + TRUNCATE + full re-backfill 1775.9s (NIFTY 830.7s + SENSEX 656.3s). |
| Blocks | None new (ENH-100/103 IMPLEMENTED status both gated on this rebuild). |
| Blocked by | None — schema unchanged per ADR-011; chain table existed pre-session. |
| Area | Market structure intelligence / data layer / outcomes characterization architecture |

**What this enhancement ships.**

1. **Writer patch via `patch_s33_enh106_chain_heldstrike_atm_pnl_writer.py`** — 4 substitutions in `C:\GammaEnginePython\build_ict_primitives.py`:
   - **SUB1**: replaces head of `compute_atm_pnl_and_dte` through `anchor_strike_norm = str(anchor_strike)` line — v7 head computes via chain cache + returns early; trailing v3 for-loop becomes unreachable dead code (filed TD-S33-NEW-2 S4 for cleanup in next refactor).
   - **SUB2**: replaces entire `compute_retest_atm_pnl` with v7 chain-cache version.
   - **SUB3**: inserts 4 new helpers before `compute_outcomes`: `_load_expiry_calendar` (DISTINCT on `hist_atm_option_bars_5m.expiry_date` — small fast lookup for canonical calendar), `_nearest_weekly_expiry` (bisect_left on sorted calendar with same-day-pre-15:30-IST DTE=0 handling), `_chain_premium_at` (per-minute cache lookup keyed by minute-floored real-UTC ISO), `_prefetch_chain_for_primitives` (per-tuple range query enumeration).
   - **SUB4**: modifies `compute_outcomes` head to call `_prefetch_chain_for_primitives(sb, primitives, events, bars_1m, idx, atm_cache)` before per-primitive loop — single pre-pass populates `atm_cache` for all (strike, expiry, type) tuples needed across formation + retest + event anchors.

2. **Per-tuple range-prefetch architecture** — group I/O by tuple, amortize query overhead. Each unique `(strike, expiry, option_type)` tuple gets ONE paginated range query against `hist_option_bars_1m` covering `[min_target_ts, max_target_ts + 1min)`. NIFTY: 839 tuples / 704,272 bars in 830.7s; SENSEX: 1417 tuples / 970,904 bars in 656.3s. Live cycle path untouched (live ATM is computed differently).

3. **Era-aware vendor labeling** — chain table `bar_ts` is IST-mislabeled-as-UTC (same Bug B3 era as 5m table). Existing `_vendor_bar_ts_label()` + `normalize_hist_bar_ts()` helpers reused; cache keyed by minute-floored real-UTC ISO for canonical lookup.

4. **Empirical expiry calendar** — handles NSE/BSE 2025-09-01 weekday swap (NIFTY Thu→Tue / SENSEX Tue→Thu) + ~15% holiday-shifted weeks (Mon/Wed expiries) + same-week double expiries (monthly weeks). Pure DOW rule fails ~15% of weeks — empirical calendar via bisect_left is uniform.

5. **Held strike across horizons** — at anchor: query chain at `(instrument_id, bar_ts, strike, expiry_date, option_type)`. At +5m/+15m/+30m/+60m/EOD: SAME `(strike, expiry, option_type)`, different `bar_ts`. No vendor-roll attrition; PnL is trader-realistic for the entry position.

6. **DTE derivation** — `(expiry - valid_from.date()).days` from manually-picked expiry. Replaces v3's reliance on vendor's `dte` column.

**Empirical results.** TRUNCATE + full re-backfill 1775.9s rebuilt 19,399 outcomes (NIFTY 8838 + SENSEX 10561). Coverage 20-44× lift on populated M5 cells (NIFTY M5 BEAR atm_pnl_30m 85→2650, SENSEX M5 BULL 60→2662). Retest coverage 12%→65% of retested primitives. **Median PnL flipped universally NEGATIVE (v6) → POSITIVE on every directional cell with real spot edge:** NIFTY M5 BULL_OB +17.2% median 30m / WR 82.1% / N=28; NIFTY M5 BEAR_OB +20.3% / 85.7% / N=28; SENSEX M5 BULL_OB +16.4% / 77.8% / N=45; NIFTY M5 DISPLACEMENT_DOWN +14.8% / 77.4% / N=93; NIFTY H DISPLACEMENT_DOWN +34.7% / 100% / N=17; SENSEX H DISPLACEMENT_UP +22.8% / 94.4% / N=18. M5 FVGs remain coin flips (~50% WR, ~0% median 30m) confirming D.14.2 independently of source-table choice. **DTE 3-bucket structure discovered:** DTE=0 feast-or-famine (UP median 30m +58.7% / DOWN median 60m turns negative -4.8% to -9.2% — exit at 30m); DTE=1-2 M5 sweet spot; DTE≥3 H-TF home (NIFTY H DISP_DOWN median 60m +37.5% / WR 100%). Codified D.15.3.

**Why P0.** v6 "universally negative median" diagnostic was misleading — would have produced incorrect trading conclusion ("ATM options have no edge"). v6 attrition was non-random — filtered precisely the primitives where spot moved enough for vendor to roll ATM, which are the primitives where the edge plays out. Self-selection bias against winners. The architectural correction is mandatory for downstream consumers (ENH-101 sizing/stop calibration, ENH-102 H-FVG-retest live routing, ADR-009 §Phase 1 empirical validation).

**Falsification commitment.** Original ENH-100 5% agreement criterion against `hist_option_bars_1m` premium-percent change now tautological (writer reads chain directly). Replaced criterion (TD-S33-NEW-3): 50-100 sample audit comparing writer's stored strike + expiry against independently-computed values via spot lookup + manual rounding + direct DOW + holiday rule. Confirms strike-rounding + expiry-calendar lookup correctness, not trivial chain-read agreement.

**Cross-references.**

- ADR-011 — the architectural decision document this enhancement implements. Supersedes ADR-010 v3 §"Source table choice" only; schema clauses unchanged.
- ENH-100 v3→v7 IMPLEMENTED via this rebuild (formation-anchored ATM PnL).
- ENH-103 v6→v7 IMPLEMENTED via this rebuild (retest-anchored option PnL).
- ADR-009 §Phase 1 — H-FVG retest finding now empirically confirmed cross-symbol with held-strike option PnL (D.14.1 strengthened).
- D.14.3 (Assumption Register) — M5 OB retest paradox; promoted from investigation-queued to falsified at option-PnL level.
- D.15.1-D.15.4 (Assumption Register §D.15 NEW S33) — chain-table canonical VALIDATED-IMPLEMENTED, M5 OB retest REFUTED, DTE 3-bucket structure VALIDATED, D-TF horizon extension HYPOTHESIS.
- TD-S32-NEW-4 — vendor cross-tier drift on `hist_atm_option_bars_5m` CLOSED via architectural retirement (writer no longer reads the drifting column).
- TD-S33-NEW-1 — `hist_atm_option_bars_5m` reason-to-exist re-evaluation post-wick-experiment retirement (table remains read by `experiment_26/27/27b`; orphan-candidate when those retire).
- TD-S33-NEW-2 — v6 dead code cleanup in `compute_atm_pnl_and_dte` trailing for-loop + retired `_atm_anchor_at` / `_atm_future_at` helpers (~15 min in next refactor).
- TD-S33-NEW-3 — post-v7 falsification audit re-scope (original 5% agreement criterion now tautological).
- TD-S33-NEW-4 — D-TF horizon extension via mfe_pct + time_to_mfe_min SQL-only analysis (D-TF cells positive spot WR ~67% but negative option PnL median at 30m/60m — theta drains before spot move materializes).

**History.** 2026-05-22 (Session 33) NEW filed as **ENH-106** and IMPLEMENTED same-session via `patch_s33_enh106_chain_heldstrike_atm_pnl_writer.py`. Backup `build_ict_primitives_PRE_S33_v7.py` preserved. AST validated pre+post. Marker `ENH-106 (S33) v7` in `build_ict_primitives.py`. TRUNCATE + full re-backfill 1775.9s. Numbered ENH-106 (not ENH-103/104/105 which were used or skipped per monotonic-no-reuse discipline; ENH-99 reservation for TD-080 Dhan 429 retry layer preserved).

---

*End Session 33 new ENH entries block (ENH-103 + ENH-106; ENH-100 status update to IMPLEMENTED via v7 ADR-011 rebuild). Next session entries land below this line.*

---

### ENH-108 — Second-touch / N-touch retest detection on ICT primitives

| Field | Value |
|---|---|
| Filed | 2026-05-24 (Session 34) |
| Status | PROPOSED |
| Area | Market structure intelligence / outcomes anchoring layer |
| Related ADR | ADR-004 §10 (current single-retest schema), ADR-012 candidate (spot-anchored SL doctrine — consumer of expanded retest data) |
| Related TD | TD-S34-NEW-4 (`hist_option_bars_1m` post-2026-04-01 coverage gap — validation cohort for ENH-108 blocked until that closes) |
| Related ENH | ENH-100 (formation-anchored magnitude profiling — populates the same outcomes table this ENH extends), ENH-103 (retest-anchored option PnL — direct upstream consumer), ENH-106 (chain-table held-strike rebuild — same compute path will produce N-touch outcomes), ENH-107 (D-TF FVG retest signal isolation — consumer of N-touch retest hit rates for routing decisions) |

**Premise.** ADR-004 §10 records `first_retest_ts` and `retest_status` (PENDING / RETESTED / NEVER_RETESTED / BREACHED_BEFORE_RETEST) on each primitive. Only the *first* retest is captured per primitive's lifetime. Subsequent touches of the same active zone — which are mechanically identical retests by ICT canon (price re-enters the zone after exiting, rejects, moves away) — are invisible to outcomes data. This is a structural model gap, not a detection deficiency.

**Evidence of need.** S34 audit (2026-05-24) measured: across 119 days where the index moved ≥1% intraday and MERIDIAN had at least one aligned primitive whose zone interacted with the move, **118 days were captured** (99% structural rate). But only **7 days had `first_retest_ts` falling on the move-day itself**. The remaining 112 days were powered by zones whose `first_retest_ts` was days or weeks earlier — price returned again, but the model doesn't log a new retest event. The implication: prior retest-cohort research (D-FVG retest 78-86% WR, H-FVG retest 60-76% WR per ADR-009 holdout, ENH-103+ENH-106 v7 outcomes) is **valid for the first-touch population it measured** but **systematically underweights the live universe of actionable structures**. Second-, third-, fourth-touch retests of HTF zones are the dominant trigger mechanism for ≥1% moves but carry zero outcomes data today.

**Scope.** Two design alternatives — operator decision required before build:

| Design | Pros | Cons |
|---|---|---|
| **A — Extend `ict_primitive_outcomes` in place.** Add columns `n_touches INTEGER`, `touch_history JSONB` (array of `{touch_ts, touch_depth_pct, fwd_5m_pct, fwd_15m_pct, fwd_30m_pct, fwd_60m_pct, fwd_eod_pct, option_pnl_5m/15m/30m/60m/eod_pct}`). | One row per primitive preserved; backward compatibility with existing readers; lightweight schema delta. | JSONB query patterns are awkward for cohort selection ("give me all 2nd touches across D-FVG"); aggregation requires LATERAL unnesting; N-touch indexing is harder. |
| **B — New `ict_primitive_touches` table.** FK `primitive_id` to `ict_primitives.id`, one row per discrete touch event, columns include `touch_seq INTEGER` (1-indexed), `touch_ts`, `touch_depth_pct`, all forward + option PnL columns. | Clean relational model; trivial cohort selection ("WHERE touch_seq = 2 AND primitive_type='BULL_FVG'"); standard B-tree indexes. | New table → new joins for existing readers; ENH-106 v7 prefetch path needs to learn the new table. |

**Recommendation.** Design B. Cleaner aggregation, simpler indexes, more honest about the 1:N relationship between a primitive and its touches. Existing readers continue to read `ict_primitive_outcomes` for the canonical first-touch row; downstream consumers wanting N-touch data join the new table.

**Detection canon (must be defined before build).** "What counts as a discrete re-touch" — proposed canon analogous to current `first_retest_ts`: after a recorded touch (touch_seq N), the next touch (touch_seq N+1) is recognised when price first **fully exits** the zone after touch N, then **re-enters** the zone after exit. Tolerance for "fully exit" matches existing `RETEST_TOLERANCE_PCT` per timeframe (W 0.15% / D 0.08% / H 0.04% / M5 0.02%, per ADR-004 §11). Same canon as `first_retest_ts` extension — not a new ICT primitive, just N applied iteratively.

**Selection-research dependency.** ENH-108 is foundational for the selection-research arc (next session-tier work item per S34 sequencing). Selection requires "is this primitive being touched right now for the Nth time, and what's the empirical hit rate by N?" — impossible to answer without per-touch outcomes data. ENH-107 (D-TF FVG retest signal isolation: BEAR=EOD, BULL=60m) can ship without ENH-108 but will be operating on first-touch cohort statistics; live signal calibration against N-touch reality requires ENH-108.

**Risks.** (a) Detection logic edge cases for zones that wick in-and-out multiple times within a single 5m bar (canon needs to commit to "1m-bar resolution touch detection" or "5m-bar resolution"). Recommend 5m-bar resolution matching the primitive timeframe convention. (b) Outcomes compute cost scales linearly with N. Current 19,399 primitives → ~10-15% retested → expected 1-3 additional touches per retested primitive → ~5-10K extra outcome rows. Manageable on the ENH-106 v7 prefetch path. (c) Per-touch option-PnL requires the chain table — TD-S34-NEW-4 (post-2026-04-01 chain coverage gap) blocks the full-window backfill; partial backfill against the pre-Apr-2026 window is feasible immediately.

**Cost to build.** ~2-3 sessions: 1 for detector + schema (DDL + writer extension to `build_ict_primitives.py` outcomes block), 1 for backfill (TRUNCATE + full rebuild on the pre-Apr-2026 window — chain-coverage permitting), 1 for validation + downstream consumer updates (ENH-107 routing logic if shipping concurrently; v_ict_primitive_edge cohort views).

**Blocked by.** Nothing structural for the build itself. Full validation cohort blocked by TD-S34-NEW-4 closure (post-2026-04-01 chain data). Pre-Apr-2026 build + validation can start any session.

**Priority.** HIGH — gates the selection-research arc, directly addresses the 112/119 invisible-retest cohort, and is the structurally honest fix for ADR-004 §10's known scope limitation.

---

*End Session 34 new ENH entries block (ENH-108). Next session entries land below this line.*

---

### ENH-109 — Graduate ICICI Breeze API as canonical historical options backfill source

| Field | Value |
|---|---|
| Filed | 2026-05-24 (Session 35) |
| Status | PROPOSED |
| Area | Data layer / historical options backfill source canonicalization |
| Related ADR | ADR-013 PROPOSED (Breeze as canonical historical backfill source — decision document this enhancement implements) |
| Related TD | TD-S35-NEW-1 (HOCS strike-coverage structural limit — Breeze full-chain capability is the recovery vector); TD-S35-NEW-2 (pre-Apr-2026 vendor uncatalogued — Breeze graduation displaces the vendor renewal dependency); TD-S35-NEW-3 (SENSEX `stock_code='BSESEN'` symbology — codified by this build); TD-080 (Dhan 429 retry layer — Breeze cadence absorbs no retry-storm pressure from this path) |
| Related ENH | ENH-106 v8 dual-source chain reader (downstream consumer of any Breeze-graduated source); ENH-80 per-strike GEX (Phase 3 prerequisite per ADR-002 v2 P7/P8 — full-chain history requirement) |
| Priority Tier | 3 (P3 — Phase 3 GEX time-series prerequisite; not on S36 critical path until ADR-013 decision concludes) |
| Build cost | ~2-3 sessions: 1 for Breeze API client + rate-limit + symbology layer (`stock_code` table + product_type + DTE strike-grid expansion logic) + auth/cookie session manager; 1 for full-window backfill across pre-Apr-2026 vendor coverage gaps + post-Apr-2026 HOCS coverage residuals (TD-S35-NEW-1) + AWS-side scheduler integration; 1 for downstream consumer wiring (ENH-106 v8 source-tier annotation extension to `'breeze_canonical'` + audit cohort validation against existing vendor data on 100-sample overlap window) |

**Premise.** S22 Kite-based backfill of `hist_option_bars_1m` broke at unknown date (`oi=0` across all rows, TD-094 RECLASSIFIED-STALE S29 when vendor data superseded it). Vendor `hist_option_bars_1m` is currently the only known retail-accessible source for full-chain SENSEX history >2 years but vendor identity + contract terms + refresh cadence are not catalogued in System Map (TD-S35-NEW-2 S1, bus-factor-of-one). Dhan API used by MERDIAN-ingest (`ingest_option_chain_local.py` writing to `historical_option_chain_snapshots` aka HOCS) has structural ATM±N strike-coverage limit per cycle (TD-S35-NEW-1 — retests with large spot drift miss held-strike). Breeze (ICICI Direct retail API) demonstrated S35 capability: full-chain backfill for one trading day (2026-04-16 NIFTY + SENSEX) writing 107,630 rows in 4-5min wallclock from MERIDIAN AWS with `source='breeze_backfill_s35'`. No ATM±N cap; 3-year lookback; 5000 calls/day budget + 100/min throttle; SEBI static-IP whitelist already in place via MERIDIAN AWS Elastic IP 13.63.27.85.

**Evidence of need.** Three concurrent gaps converged at S35: (1) post-2026-04-01 chain coverage hole in `hist_option_bars_1m` (vendor stopped delivering — diagnosed S34 TD-S34-NEW-4, closed-mechanical S35 via ENH-106 v8 routing to HOCS but routed-to-HOCS retests are gated on HOCS strike-coverage which has its own residual gap); (2) S22 Kite backfill known broken via TD-094 (vendor superseded); (3) Dhan retry-storm pattern recurring via TD-080 (3rd documented occurrence S29). A canonical historical backfill source with full-chain capability + retest-strike depth + production stability would resolve all three simultaneously. Breeze's S35 surgical-fill capability demonstrates the architectural fit empirically.

**Scope.** Two functions on the Breeze API are relevant:

| Function | Coverage | Best fit |
|---|---|---|
| `rollingoption` | ATM±N strikes per call across DTE range; 3-year lookback; high call efficiency | Buyer-side ATM PnL history (mirrors current vendor `hist_option_bars_1m` shape; ATM-only cap acceptable for ATM-anchored research) |
| `get_historical_data_v2` | Per-strike per-expiry full granular control; 3-year lookback; lower call efficiency (one call per strike-expiry-day cell) | Full-chain backfill for gamma layer (no strike-cap restriction; matches HOCS shape; supports Phase 3 GEX time-series prerequisite) |

**Recommendation.** Build both. Use `rollingoption` for cost-efficient ATM-anchored backfills (replaces broken Kite + supplements vendor); use `get_historical_data_v2` for full-chain backfills as Phase 3 GEX requires. Operator confirms `rollingoption` proven capable on S35 verification.

**Symbology codification.** SENSEX on Breeze requires `stock_code='BSESEN'` not `'SENSEX'` (empirically discovered S35 via 6-variant probe; not in Breeze public docs). NIFTY uses `stock_code='NIFTY'`. F&O `product_type='options'` + `right` = `'call'` / `'put'`. `exchange_code='NFO'` (NIFTY) / `'BFO'` (SENSEX). Codified in TD-S35-NEW-3.

**Falsification commitment.** Audit cohort: 100-sample overlap window where Breeze-sourced data exists alongside vendor `hist_option_bars_1m` (pre-Apr-2026 weekly NIFTY ATM strikes 2025-11 through 2026-02). Acceptance criterion: per-minute OHLC agreement within 1bp on close prices + within 5% on volume. Failure mode: per-strike systematic bias (e.g., Breeze reports stale prices) — file as TD; partial-bucket coverage (Breeze missing some dates) — file as ENH retry layer.

**Cross-references.**

- ADR-013 (PROPOSED 2026-05-24) — the architectural decision document this enhancement implements (Breeze as canonical historical backfill source).
- ENH-106 v8/v8.1/v8.2 (S35 IMPLEMENTED) — downstream consumer; `option_pnl_source` audit column will need a new value `'breeze_canonical'` once ENH-109 ships.
- ENH-80 (per-strike GEX, UNBLOCKED S29 by TD-094 RECLASSIFIED-STALE) — Phase 3 consumer of full-chain history; gating prerequisite if shipped before ENH-109 graduates Breeze canonical.
- TD-S35-NEW-1 (HOCS strike-coverage structural limit) — recovery vector.
- TD-S35-NEW-2 (pre-Apr-2026 vendor uncatalogued) — displaced by this graduation.
- TD-S35-NEW-3 (SENSEX Breeze `stock_code='BSESEN'`) — codified by this build.
- TD-080 (Dhan 429 retry layer + ENH-99 reservation) — Breeze cadence offers no retry-storm pressure on this path; orthogonal not displacing.

**Blocked by.** Operator decision on ADR-013 (whether to graduate Breeze to canonical) + Phase 3 sequencing decision (whether ENH-109 ships before ENH-80 per-strike GEX or alongside).

**Priority.** Tier 3 — gates Phase 3 GEX time-series build (ENH-80 / ADR-002 v2 P7/P8) but not on S36 critical path; S35 surgical-fill capability serves as architectural fallback meanwhile.

**History.** 2026-05-24 (Session 35) NEW filed as **ENH-109** PROPOSED following S35 demonstrated capability (Breeze 2026-04-16 surgical fill of HOCS coverage gap via `fill_2026_04_16_breeze_v3.py` writing 107,630 rows from MERIDIAN AWS in 4-5min wallclock; SENSEX symbology empirically discovered via 6-variant probe). Numbered ENH-109 — ENH-99 reservation for TD-080 preserved per Doc Protocol v2 Rule 5 monotonic-no-reuse; ENH-103/106/108 used per S33-S34; ENH-104/105/107 skipped or reserved per same discipline.

---

*End Session 35 new ENH entries block (ENH-109; ENH-106 status update to v8/v8.1/v8.2 IMPLEMENTED via S35 dual-source layer; ADR-012 status implication update reflected in main metadata). Next session entries land below this line.*

## Part 4 — ENH-99 detail block (Session 36 SHIPPED)

### ENH-99 — Dhan 429 retry layer + orphan-run janitor + RETRY_BURN_DOWN telemetry (TD-080 CLOSED)

**Status.** **SHIPPED Session 36, 2026-05-25.** Three components live in production. Mode B token expiry DROPPED from scope (upstream-resolved S29). Component 4 audit thresholds DEFERRED to S37+ pending `merdian_daily_audit.py` config schema visibility.

**Origin.** S29 firefighting promoted TD-080 to S1 RECURRING after the third documented Dhan 429 occurrence (~99/808 cycles on 2026-05-14). ENH-99 slot reserved S29 with the spec carried as "Dhan 429 retry layer + circuit breaker". Reservation preserved through S30-S35 (5 sessions un-actioned per the priority queue). S36 picked up the spec, diagnosed the failure shape against `script_execution_log`, and shipped a smaller-scope deliverable than the original "circuit breaker" framing — see Scope below.

**Scope decision.** The original S29 framing ("retry layer + circuit breaker") was scoped against a single failure mode (429 quota). S36 failure-shape diagnosis against `script_execution_log` revealed three independent failure modes:

| Mode | Surface | S36 disposition | Rationale |
|---|---|---|---|
| **A** — Dhan 429 quota storm | Recurring (post-S29) | **In scope** | 2026-05-14: 99/808 cycles, error_code 805. Existing retry 3×5s×1.5x = ~24s vs ~60s quota window → real failure pattern. |
| **B** — Token 401 expiry | Pre-S29 | **DROPPED — upstream-resolved S29** | 2026-05-07: 151/299 cycles, error_code 808. Root cause fixed S29 via `pull_token_from_supabase.py` atomic write + readback + `dhan_token_probe_log`. Zero post-S29 401s observed in 11 instrumented days. Mode B in the retry layer would mask re-regression. |
| **C** — Orphan RUNNING rows | Silent (never reaped) | **In scope** | 25 stale rows aged 0.7-25 days across 8 weeks across 8 scripts. Audit-blind. Not a retry concern per se — a janitor concern; included in ENH-99 scope because the same `script_execution_log` failure-shape diagnosis surfaced it. |

The scope reduction (Mode B dropped) is itself a finding worth codifying: **instrument the failure log before extending the retry layer.** The "extend the retry budget" reflex would have burned ~12s per non-429 transient and not addressed Modes B or C. Pattern codified in Assumption Register §D.18.2.

**Component 1 — `retry_call` predicate kwarg + telemetry.**

Patched file: `gamma_engine_retry_utils.py` via `patch_s36_enh99_v3.py` (regex-anchor `def retry_call\(.*?raise RuntimeError\([^)]*\)` with re.DOTALL, matched 947 chars; v1+v2 failed on literal first-400-char anchor due to CRLF/LF EOL straddle and deeper-body mismatch). Backup `gamma_engine_retry_utils_PRE_S36.py`. AST validated pre+post. +996 bytes net.

Changes to `retry_call` signature:
- NEW kwarg: `retry_predicate: Callable[[Exception], bool] | None = None`
- Per-attempt evaluation: when predicate is non-None and returns False on an exception, that exception raises immediately (does NOT consume the retry budget).
- NEW: `[RETRY_BURN_DOWN]` stderr telemetry tag on final-failure raise (carries script identity + last exception class + attempt count for downstream audit visibility).
- Backwards compatibility: all existing call sites WITHOUT the kwarg continue exception-blind behavior unchanged. Zero migration burden on the existing call surface.

Call-site changes — `ingest_option_chain_local.py` via `patch_s36_enh99_v2.py` (backup `ingest_option_chain_local_PRE_S36.py`, +504 bytes net, AST validated):
- Line 316 + line 346 (Dhan API calls): `attempts=3, delay_seconds=5.0, backoff_multiplier=1.5` → `attempts=6, delay_seconds=15.0, backoff_multiplier=1.5, retry_predicate=is_dhan_429`. Worst-case retry budget: 15 + 22.5 + 33.75 + 50.6 + 75.9 + 113.9 ≈ 311s (sum across attempts). Effective wait-to-final-failure budget at default backoff ≈ 96s. Both well above the ~60s Dhan quota window.
- Line 417 (Supabase INSERT retry): NOT touched. Different exception class, no quota semantics, no benefit from 429-gated retry.

Predicate `is_dhan_429(exc)` defined locally in `ingest_option_chain_local.py` module:
- Checks `getattr(exc, 'status', None) == 429` (handles HTTP wrapper exceptions)
- OR string-match on `'too many requests'` / `'805'` in `repr(exc)` (handles Dhan-specific error class 805 "Too many requests" wrapping)
- INTENTIONALLY does NOT match Dhan 401 (error_code 808) — Mode B is solved upstream and a 401 retry would mask token re-regression.

**Component 2 — `orphan_run_janitor.py` NEW + Task Scheduler task.**

NEW file at `C:\GammaEnginePython\orphan_run_janitor.py` (Local). 3-iteration discovery path:

| Version | Failure | Lesson |
|---|---|---|
| v1 | `KeyError: 'SUPABASE_KEY'` | House convention is `SUPABASE_SERVICE_ROLE_KEY` not `SUPABASE_KEY`. Also: house convention is raw HTTP via `requests` against `/rest/v1/*`, not `supabase-py create_client`. Reference: `ingest_option_chain_local.py`. |
| v2 | PostgREST 400 on every PATCH | `Prefer: return=representation` interacts with RLS on PATCH path differently than on GET. v3 dropped header. Codified §D.18.3. |
| v3 | 22/24 success, 2 PG `22003 numeric_value_out_of_range` | `script_execution_log.duration_ms` is int4. Orphan ages > ~24 days overflow `2^31 - 1 = 2,147,483,647 ms`. Clamp added: `age_ms = min(int((now - started_at).total_seconds() * 1000), 2_147_483_647)`. Codified §D.18.4. |

v3 final behaviour: GET `script_execution_log?exit_reason=eq.RUNNING&select=*` filtered to age > 5 min; for each, PATCH:
- `exit_reason='DATA_ERROR'`
- `notes='ORPHAN_RECOVERED: age_min=N | ' + (existing notes or '')` (preserves any prior notes)
- `finished_at=<now>`
- `duration_ms=<min(actual_age_ms, 2_147_483_647)>`

CHECK constraint `chk_exit_reason_valid` excludes 'ORPHANED' literal — operational pattern uses `DATA_ERROR` with notes prefix. Daily audit greps `notes LIKE 'ORPHAN_RECOVERED%'` for visibility. Avoid proposing 'ORPHANED' constraint extension — the closed set is treated as architectural at S36.

Task Scheduler registration via PowerShell `Register-ScheduledTask`:
- Task name: `MERDIAN_Orphan_Janitor`
- Schedule: Weekly Mon-Fri 09:14 IST
- Action: `pythonw.exe orphan_run_janitor.py`
- Settings: Hidden + IgnoreNew + 5min execution limit + battery flags + Interactive Limited principal (same conventions as other 19 MERDIAN_* tasks established S29)
- Smoke-fire test: `LastRunTime=2026-05-25 17:26:26 LastTaskResult=0`
- Next scheduled run: 2026-05-26 09:14 IST
- Task count: 19 → 20

**Component 3 — telemetry.**

`[RETRY_BURN_DOWN]` stderr tag on final-attempt failure carries `script={script_name} exc={ExceptionClass} attempts={N}`. Visible to:
- Task Scheduler log output (per-task stderr capture)
- Supervisor pipe (when called under `gamma_engine_supervisor.py`)
- Telegram alert daemon (if pipeline configured for stderr forwarding)

This is downstream visibility, not active alerting. Component 4 (audit thresholds) would add active alerting on rate of `[RETRY_BURN_DOWN]` events per day + rate of `ORPHAN_RECOVERED:` notes-prefix events per day.

**Component 4 — DEFERRED.**

Threshold additions to `merdian_daily_audit.py` for:
- `[RETRY_BURN_DOWN]` event count threshold per day (likely 0 normal, alert at ≥1)
- `notes LIKE 'ORPHAN_RECOVERED%'` count threshold per day (likely 0 normal, alert at ≥1)
- `script_execution_log` RUNNING > 5min count threshold (real-time, alert at ≥1)

Deferred because `merdian_daily_audit.py` config schema not visible from S36 working context. Quick-win when next operating on the audit path. S37+ priority.

**Falsification.**

Mode A — observe `script_execution_log` for Dhan 429 cycles over the next 30-day window. Expected: zero 429-driven final failures (predicate-gated retry should absorb the quota window). If 429 final failures persist, predicate detection is wrong OR retry budget still insufficient (escalate to circuit-breaker scope).

Mode C — observe `script_execution_log` for orphan RUNNING rows aged > 5min over the next 30-day window. Expected: zero (janitor reaps weekday mornings at 09:14 IST). If orphans accumulate, either (a) the janitor task is not firing (Task Scheduler issue), (b) the GET query is mis-targeting, or (c) a new script path is writing RUNNING rows the janitor can't reach (RLS / permission issue).

**Cross-references.**

- **TD-080 → CLOSED via ENH-99 SHIPPED** — see `tech_debt.md` Resolved section.
- **D.18.1 → writer-state-vs-data-state diagnosis ordering** — orthogonal lesson from S36 (TD-S30-CANDIDATE-1 closure); applies to gamma_metrics not capture layer but shares the "read the source before inferring from aggregates" pattern.
- **D.18.2 → Mode A/B/C taxonomy** — empirical foundation for this build; the failure-shape diagnosis approach generalizes to every capture/ingest service.
- **D.18.3 → PostgREST `Prefer: return=representation` RLS interaction** — codified from v2 → v3 transition.
- **D.18.4 → `script_execution_log.duration_ms` int4 clamp** — codified from v3 smoke-fire 22/24 partial-success.
- **TD-S36-NEW-2 → `MERDIAN_Dhan_Token_Refresh` not instrumented** — surfaced during failure-shape diagnosis; quick-win remediation pattern.
- **TD-S36-NEW-3 → `dhan_token_probe_log` forward-only from 2026-05-10** — pre-S29 token incidents invisible to probe log; documentation-only gap.
- **TD-S36-NEW-4 → int4 → int8 duration_ms schema migration** — proper fix for clamp pattern; non-urgent.
- **ADR-002 v2 P1-P8** — capture-layer resilience is the substrate for Layer 1 data integrity per operator's S36 sequencing directive (capture → compute → display → execution). ENH-99 SHIPPED closes the last major Layer 1 reliability gap; Layer 2 compute work (ENH-80 per-strike GEX → ENH-81 Positioning Landscape → ENH-82 Pin Risk Score) is the dominant S37+ thrust.

**Priority.** Tier 1 — capture-layer reliability prerequisite for all downstream Layer 2 / Layer 3 builds. SHIPPED 2026-05-25.

**History.**

- **2026-05-14 (S29):** TD-080 PROMOTED to S1 RECURRING (3rd documented 429 occurrence). ENH-99 slot reserved with spec "Dhan 429 retry layer + circuit breaker". P0_SECONDARY S30 carry-forward.
- **S30 → S35:** Reservation preserved un-actioned (5 sessions). Other P0 priorities consumed sessions (S30 ENH-76/77/88 ENV-DISABLE; S31-A/B ADR-004 Wave 1; S32 ENH-100 v3; S33 ENH-106 v7; S34 ADR-012 acceptance; S35 ENH-106 v8/v8.1/v8.2 + ADR-012 v9).
- **2026-05-25 (S36):** ENH-99 SHIPPED. Three components live. Mode B dropped from scope. Component 4 deferred. TD-080 CLOSED.

---

*End Session 36 new ENH entries block (ENH-99 SHIPPED; consumes reservation slot; no other ENH activity). Next session entries land below this line.*

---

## Part 4 — ENH-110 Phase 1 + ENH-83 detail blocks (Session 39 SHIPPED)

### ENH-110 Phase 1 — Consolidated Marketview Build (frontend SPA + backend Supabase consolidation)

**Status.** **SHIPPED Session 39, 2026-05-27.** Phase 1 live end-to-end via Lovable → GitHub → AWS pipeline. Browser at `http://13.63.27.85/marketview` renders live MERIDIAN data (NIFTY + SENSEX views, ICT zones, ATM straddle, dealer flow, today's signals stream). ENH-110 Phase 2 (confluence detection primitive writer + IV skew + journal hooks) and Phase 3 (salience signals + intelligence layers) remain PROPOSED — separate session scope, no S39 work.

**Origin.** ADR-017 (S38, 2026-05-26) — Operator Console Design Principles codified after live walking 3 parallel surfaces (localhost:8765 Live + localhost:8766 SIGNAL + ENH-81 Lovable dashboard at `lovable.dev/projects/e8fde6f9-58d0-4444-860d-508b3635b014`). Six principles + keyboard corollary: P1 three-filter rule (cut implicit + redundant + systemic content) + P2 role contract (Marketview=decisions / Health=diagnostics / Settings=config) + P3 asymmetric surfacing + P4 confluence-as-bidirectional-context (amended post-Exp 53) + P5 motion replaces timestamps + P6 distance×time salience + P7 keyboard-first ergonomics. ENH-110 PROPOSED Session 38 as the 3-phase build spec implementing those principles. Operator chose Lovable scaffold (paid tier upgraded mid-S39) over hand-built React frontend for velocity reasons.

**Scope decision.** Three phases were committed in the S38 ENH-110 spec; S39 ships only Phase 1.

| Phase | Scope | S39 disposition |
|---|---|---|
| **1** | Marketview consolidation (NIFTY+SENSEX symbol switch / GEX hero chart with PIN+ACCEL annotations / ICT nearest-10 zones panel / today's signals stream / dealer flow 6-scenario / ATM straddle intraday vs 5d avg) + Settings tab (parameter editor wired to `merdian_parameters` via `update_parameter` RPC) + RLS triplets on consumed surfaces | **SHIPPED** |
| **2** | Confluence detection primitive writer (bidirectional polarity per ADR-017 P4 amendment) + IV skew panel (smile from `gamma_call`/`gamma_put` per-strike, ships with ENH-84) + journal hooks for operator post-trade annotation | PROPOSED |
| **3** | Salience signals (distance×time-weighted PIN/ACCEL prominence) + intelligence layers (regime detection + confluence narrative generation) | PROPOSED |

Phase 1 is the minimum viable operator console satisfying ADR-017 P1-P7. Phases 2-3 build on the Phase 1 substrate.

**Backend deliverables (Supabase).** Five DDL ships consolidated in a single S39 trimmed-ALTER block applied via Supabase SQL editor:

1. **`merdian_parameters` constraints** (table itself was auto-scaffolded by Lovable mid-session before operator's planned DDL ran — see ENH-83 detail block for design discussion). 4 CHECK constraints: `chk_change_reason_nonempty` (`length(trim(change_reason)) > 0`) enforces ADR-016 mandatory non-empty change-reason at DB layer; `chk_value_type_valid` (`value_type IN ('num','text','bool','jsonb')`); `chk_value_present` 4-way XOR (exactly one of `value_num`/`value_text`/`value_bool`/`value_jsonb` is non-null per row); `chk_valid_from_to` (`valid_to IS NULL OR valid_to > valid_from`).
2. **Unique partial index** `uniq_merdian_parameters_active_key ON (key) WHERE valid_to IS NULL` — enforces "exactly one active row per key" invariant. Multiple closed rows OK (audit trail); multiple open rows REJECTED at DB layer.
3. **3 STABLE SQL read RPCs** — `get_parameter_num(p_key text)` returns `numeric`, `get_parameter_text(p_key text)` returns `text`, `get_parameter_bool(p_key text)` returns `boolean`. SECURITY INVOKER. Returns the typed column directly (e.g. `SELECT value_num FROM merdian_parameters WHERE key=p_key AND valid_to IS NULL LIMIT 1`) to avoid jsonb cast overhead per call site. Used by ENH-81 views (when TD-S37-01 closes via `patch_s39_enh83_view_tau_rewrite.py` — patch staged, operator run pending), by future ENH-101/111 env-flag replacements, and by any consumer needing the active value of a parameter at query time.
4. **1 SECURITY DEFINER write RPC** — `update_parameter(p_key text, p_change_reason text, p_value_num numeric default NULL, p_value_text text default NULL, p_value_bool boolean default NULL, p_value_jsonb jsonb default NULL, p_changed_by text default 'operator')`. Enforces ADR-016 contract end-to-end: (a) mandatory non-empty `p_change_reason` validated before any write (raises early on empty/null); (b) `FOR UPDATE` row lock on current-active row prevents lost-write race against concurrent calibration commits; (c) numeric range-check against `min_value`/`max_value` columns when present and `p_value_num` provided (raises on out-of-range); (d) atomic CLOSE-old (`UPDATE ... SET valid_to=now() WHERE key=p_key AND valid_to IS NULL`) + INSERT-new (active row with `valid_to=NULL`) in same transaction — no window where 0 active rows or 2 active rows possible; (e) `GRANT EXECUTE TO anon` so Marketview Settings tab can write via the JWT-scoped function rather than direct table write.
5. **`v_merdian_parameter_audit` view** — reverse-chronological `ORDER BY valid_from DESC` projection of `merdian_parameters` for Settings tab audit-history display.

6. **RLS triplets** to 8 base tables (`gex_strike_snapshots` 44,953 / `gamma_metrics` 39,317 / `signal_snapshots` 9,695 / `ict_zones` 439 / `market_breadth_intraday` 2,790 / `po3_session_state` 42 / `market_spot_session_markers` 96 / `merdian_parameters` 11) + GRANT SELECT to anon on 5 SQL views (`v_gex_strike_pin_zone` + `v_gex_strike_accel_zone` + `v_dealer_flow_sim` + `v_oi_prev_close_snapshots` + `v_merdian_parameter_audit`).

**CRITICAL SECURITY FINDING + REMEDIATION (TD-S39-NEW-1 S2 REMEDIATED).** Anon-grants audit post-RLS-triplet application returned 91 rows = 7 privilege types × 13 surfaces. Lovable's auto-scaffold had granted anon ALL privileges (DELETE/INSERT/UPDATE/TRUNCATE/REFERENCES/TRIGGER/SELECT) on every consumed table+view. Threat model: anon JWT inlines into Vite bundle at build time via `import.meta.env.VITE_SUPABASE_URL/ANON_KEY` — publicly visible via DevTools on any deployed dashboard; with full grants, anyone holding the site URL could `TRUNCATE signal_snapshots` via PostgREST regardless of RLS (RLS filters rows but GRANT lets role attempt the operation). Remediated same-session via PL/pgSQL DO block iterating the 13-surface array with `EXECUTE format('REVOKE ALL ON public.%I FROM anon', t)` followed by `EXECUTE format('GRANT SELECT ON public.%I TO anon', t)`. Post-remediation audit returned 13 rows, all `privilege_type=SELECT`. No exploitation observed pre-remediation (sole consumer during the S39 vulnerability window was operator-controlled Marketview build).

**Frontend deliverables (Lovable → GitHub → AWS pipeline).**

Repo: `https://github.com/balannavin-cyber1/meridian-connect.git` (public, owned `balannavin-cyber1`). Lovable project: `lovable.dev/projects/5988f9ff-50e5-483d-8947-c30528ec8960` (paid tier upgraded by operator mid-S39 to unblock turn count).

6 Lovable iteration turns shipped to production:

| Turn | Scope | Commit / Outcome |
|---|---|---|
| 1 | Initial scaffold from S38 ENH-110 Appendix A+B prompts | **Wrong template** — Lovable defaulted to `tanstack_start_ts_2026-05-12` (SSR + Cloudflare Workers), incompatible with nginx static-host target. Discarded. |
| 2 | SPA conversion via explicit prompt to `vite_react_shadcn_ts` | Commit `72dc296`. Vite + React + shadcn/ui + Tailwind. |
| 3 | Supabase client installation at `src/lib/supabase.ts` + `.env` with Supabase URL + anon JWT | Commit `6b95ded`. Lovable auto-committed `.env` to PUBLIC repo without prompting. TD-S39-NEW-3 S3 filed (`.env` hygiene — pending operator local `git rm --cached .env` + push; Lovable cannot push removal commits from its side). Trust model VALIDATED per D.21.2 (anon JWT ships in browser bundle anyway via `import.meta.env`; public repo provides no additional exposure beyond what's already accessible via deployed dashboard URL). |
| 4 | Data wiring — Marketview + Settings | Commit `2998819 Wired Marketview & Settings` (742 insertions / 455 deletions). 3 schema adaptations Lovable surfaced empirically: (a) `v_gex_strike_pin_zone` uses `pin_lower`/`pin_upper`/`peak_pin_strike`/`tau_used` columns not the originally-specified column names; (b) `ict_zones` has NO `valid_to` column → ordered by `detected_at_ts DESC` for nearest-10 panel; (c) `signal_snapshots` has NO standalone `tier` column → used `entry_quality NOT IN ('SKIP','NO_TRADE')` predicate for routing. Created `src/lib/queries.ts` (307 lines) encapsulating all data fetches. |
| 5 | Polish — 6 fixes | Label stagger 16px (resolves ICT zone label collision at dense bands — partially; TD-S39-NEW-2 S3 cosmetic residual at tightest cluster). Chart x-axis clip to spot ±2% NIFTY / ±5% SENSEX (prevents Recharts auto-scaling to extreme PIN strikes 25,000 SENSEX). Stale threshold 60s → 300s using `signal_snapshots.ts` (matches 5-min batch cadence). ICT zones sort by `abs(zone_midpoint-spot)` ascending. `entry_quality` color chip A=green / B=blue / C=amber / D=red / SKIP=muted. SENSEX GEX bars fallback when `gex_strike_snapshots` empty. |
| 6 | Final polish | NIFTY 50pt / SENSEX 100pt strike-grid x-axis ticks (operator-specific Indian options grid). Interactive chart — scroll-zoom + drag-pan + `r` to reset (no React state explosion via Recharts native handlers). ATM straddle VRD-style panel — today line (blue solid) + 5d avg (orange dashed) + 09:15→15:30 IST time axis labels. |

**Browser verification post-final-redeploy** (2026-05-27 15:35 IST screenshot bundle): bundle env-var inline check `grep -o 'kilmcowcikwdhvdxwofi' /var/www/marketview/assets/*.js | wc -l = 1` confirmed Supabase URL baked at build time. Live data rendering at `http://13.63.27.85/marketview` — NIFTY tab: 23,922.6 + ACCEL [23,600-23,900] + PIN [24,200-24,200] + ICT nearest-10 panel populated + today's signals D-quality stream (03:01-03:26pm DO_NOTHING 23,900 + 02:51-02:56pm BUY_CE 23,900) + ATM straddle ₹308 today · ₹299 5d avg. SENSEX tab: 75,926.73 + 100pt ticks + dealer flow ±183,462 Cr / ±91,731 Cr / ±45,866 Cr scenario fan + ICT zones populated + ATM straddle ₹43 today · ₹621 5d avg (today dramatically below 5d avg — legit market color not bug). "postmarket" header chip correctly tracking session window. `stale 612s` badge fires post-15:30 IST close — genuine `signal_snapshots.ts` staleness 10+min from last live cycle, not a display bug. TD-S39-NEW-5 S3 filed to confirm via live-day verification.

**AWS hosting pipeline.** `setup_marketview_aws_host.sh` bootstrap (staged at `/home/claude/setup_marketview_aws_host.sh` and run on EC2 `i-0878c118835386ec2` EIP `13.63.27.85` eu-north-1, t3.small Ubuntu 22.04): installed nginx 1.18.0 + Node 20.20.2 (replaced Node 12) + git; cloned `meridian-connect.git` to `/home/ssm-user/merdian-marketview/`; `npm install` + `npm run build` (vite); published `dist/` → `/var/www/marketview/`; nginx site config with SPA fallback `try_files $uri $uri/ /index.html` + 30d cache on hashed assets + no-cache on `index.html` + `/_health` endpoint; `/home/ssm-user/redeploy_marketview.sh` orchestrator for subsequent deploys. Browser served at `http://13.63.27.85/marketview` (port 80, no TLS, no domain — internal operator dashboard, not a public production property).

**AWS networking debug arc.** Browser connectivity to `13.63.27.85:80` failed for hours despite VPC route table + NACL + iptables all clean. Root cause via IMDSv2 token query — `curl -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/security-groups` returned `launch-wizard-1`; operator had been editing orphan `launch-wizard-2` SG (unattached, residue from earlier instance) for hours. Adding TCP 80 from `0.0.0.0/0` to `launch-wizard-1` produced instant connectivity. Filed as TD-S39-NEW-4 S4 (orphan SG cleanup — verify zero attached resources via IMDSv2 audit then delete). Operative discipline codified in §D.21.3: IMDSv2 attached-SG check is mandatory before any SG configuration edits; cannot rely on console naming or operator memory.

**Falsification.** Phase 1 falsifies by either of: (a) operator finds a decision they would normally make on the localhost:8765 Live dashboard that the Marketview cannot answer; (b) live-data render lag exceeds 30s (current ~5-15s acceptable on Supabase free tier); (c) stale threshold misfires occur on confirmed-fresh signal_snapshots (TD-S39-NEW-5 live-day verification target); (d) any anon-key exploitation observed post-RLS remediation (sentinel: `audit_log` of any non-SELECT operation by anon role on consumed surfaces).

**Cross-references.**

| Ref | Document | Locator |
|---|---|---|
| ADR-017 | Operator Console Design Principles | `docs/decisions/ADR-017-operator-console-design-principles.md` |
| ADR-016 | Parameter calibration pattern | `docs/decisions/ADR-016-parameter-calibration-pattern.md` (DB-layer contract enforcement realized via `update_parameter` RPC this session) |
| ENH-83 | Calibration console (SHIPPED S39) | See sibling detail block immediately below |
| ENH-110 PROPOSED spec | Phase 1+2+3 with Lovable prompts | `docs/registers/ENH-110-consolidated-marketview-build.md` (S38) |
| D.21.1 | Lovable auto-grant safety REFUTED | `MERDIAN_Assumption_Register.md` §D.21.1 |
| D.21.2 | Anon-key-in-public-repo trust model VALIDATED | `MERDIAN_Assumption_Register.md` §D.21.2 |
| D.21.3 | IMDSv2 attached-SG check mandatory REFUTED | `MERDIAN_Assumption_Register.md` §D.21.3 |
| D.21.4 | Lovable framework default SPA-conversion REFUTED | `MERDIAN_Assumption_Register.md` §D.21.4 |
| TD-S39-NEW-1 | Lovable auto-grant exposure (REMEDIATED) | `tech_debt.md` |
| TD-S39-NEW-2 | Marketview label collision cosmetic | `tech_debt.md` |
| TD-S39-NEW-3 | `.env` in public GitHub repo hygiene | `tech_debt.md` |
| TD-S39-NEW-4 | launch-wizard-2 orphan SG cleanup | `tech_debt.md` |
| TD-S39-NEW-5 | Marketview stale-threshold verification | `tech_debt.md` |
| TD-S37-01 | Hardcoded τ in ENH-81 views (closure patch staged) | `tech_debt.md` + `/home/claude/patch_s39_enh83_view_tau_rewrite.py` |

**History.**

- **2026-05-26 (S38):** ENH-110 PROPOSED — 3-phase Consolidated Marketview Build spec with Lovable prompts embedded as Appendix A+B verbatim. ENH-83 graduated from PROPOSED build-deferred → required-by-ENH-110-Phase-1.
- **2026-05-27 (S39):** Phase 1 SHIPPED end-to-end. Lovable scaffold + 6 iteration turns + AWS hosting + RLS remediation. Phase 2 + Phase 3 remain PROPOSED.

---

### ENH-83 — Calibration console + temporal-immutable `merdian_parameters` table

**Status.** **SHIPPED Session 39, 2026-05-27** via Lovable auto-scaffold + S39 trimmed ALTER. Backend table + RPCs + view live; frontend Settings tab live as part of ENH-110 Phase 1 ship (see sibling detail block above for browser verification).

**Origin.** PROPOSED Session 37 (2026-05-25) as build-deferred — operator's decision to wait until N grows for cohort-driven recalibration to be useful. ADR-016 (ACCEPTED S37) codified the parameter calibration pattern with temporal-immutable storage (close-old + insert-new, no in-place updates) + mandatory change-reason audit trail + DB-layer contract enforcement. ENH-83 was the implementing build of that pattern.

S38 (2026-05-26) re-classified ENH-83 from "indefinitely deferred" → "required by ENH-110 Phase 1 Settings tab" — the consolidated Marketview build needs a parameter editor surface, and a parameter editor requires the table + write contract first.

S39 (2026-05-27) shipped the build as a SIDE EFFECT of Lovable scaffolding ENH-110 Phase 1: Lovable autonomously created `merdian_parameters` with a typed-column schema (4 typed value cols + value_type discriminator) before operator's planned single-jsonb DDL ran. Operator inspected via `information_schema.columns`, found the typed-column variant equivalent-or-better (avoids jsonb cast overhead in hot-path read RPCs), and proceeded with a trimmed ALTER adding only the constraints + indexes + RPCs not already present.

**Scope decision.** The originally-planned design was single `value jsonb` column + cast at read time. Lovable's typed-column variant (4 typed value cols `value_text`/`value_num`/`value_bool`/`value_jsonb` + `value_type` discriminator + 4-way XOR constraint) was retained for the following reasons:

| Dimension | Single-jsonb design | 4-typed-column design (shipped) | Decision |
|---|---|---|---|
| Read path overhead | Cast on every call site | Direct typed column read | typed wins (zero cast) |
| Schema discoverability | `value` is opaque jsonb | `value_num`/`value_text`/`value_bool` self-documenting | typed wins |
| Storage cost | Slightly smaller (no NULL cols) | Slightly larger (3 NULL cols per row) | jsonb wins marginally — irrelevant at 11-row scale |
| Type safety | Runtime cast errors possible | DB-enforced via XOR + value_type CHECK | typed wins |
| ADR-016 contract enforcement | Equivalent via cast-and-validate | Equivalent via typed-read + range-check | tie |

Net assessment: typed-column variant strictly dominates at MERIDIAN's parameter scale (single-digit rows per key, ~10 active keys, low write rate, hot-path read by view + signal-builder + UI). Single-jsonb design was acceptable; typed-column design is preferable.

**Backend deliverables.** See ENH-110 Phase 1 detail block (sibling above) for full DDL — `merdian_parameters` table (auto-scaffolded by Lovable) + 4 CHECK constraints + unique partial index + 3 STABLE SQL read RPCs (`get_parameter_num`/`text`/`bool`) + 1 SECURITY DEFINER write RPC (`update_parameter` with mandatory change-reason + FOR UPDATE lock + range-check + atomic close-old+insert-new) + `v_merdian_parameter_audit` view. RLS triplet applied; anon GRANT EXECUTE on `update_parameter` so Settings tab writes via JWT-scoped function rather than direct table write.

**11 active param rows seeded by Lovable at scaffold time:**

| Key | Value | Type | Category |
|---|---|---|---|
| `pin.tau.NIFTY` | 0.30 | num | ICT/GEX zone detection |
| `pin.tau.SENSEX` | 0.30 | num | ICT/GEX zone detection |
| `accel.tau.NIFTY` | 0.30 | num | ICT/GEX zone detection |
| `accel.tau.SENSEX` | 0.30 | num | ICT/GEX zone detection |
| `sl.buffer_pct` | 0.005 | num | Stop-loss (ADR-012) |
| `retest.tolerance_pct` | 0.001 | num | ICT zone retest matching |
| `capital.default_inr` | 25000 | num | Position sizing |
| `capital.kelly_multiplier` | 1.0 | num | Position sizing |
| `capital.max_position_inr` | 50000 | num | Position sizing |
| `ict.zone.h_valid_days` | 7 | num | H-FVG zone TTL |
| `ict.zone.dwm_breach_only` | true | bool | D/W/M FVG filter |

**Frontend deliverables.** Settings tab live in Marketview shell at `http://13.63.27.85/marketview` (route `/settings`). Reads from `v_merdian_parameter_audit` for current + history display; writes via `update_parameter` RPC (mandatory change-reason text input enforced client-side + server-side). See ENH-110 Phase 1 detail block for Lovable iteration history.

**Downstream activations.**

- **TD-S37-01 closure path opened** — `patch_s39_enh83_view_tau_rewrite.py` staged at `/home/claude/patch_s39_enh83_view_tau_rewrite.py` to rewrite `v_gex_strike_pin_zone.sql` + `v_gex_strike_accel_zone.sql` swapping hardcoded `tau_used := 0.3` for `get_parameter_num('pin.tau.{symbol}')` lookup. PENDING operator run against `sql/2026-05-25_enh81_v_gex_strike_*.sql`. Closes TD-S37-01 S3 (hardcoded τ in ENH-81 views).
- **ENH-101 + ENH-111 env-flag wiring path opened** — `MERDIAN_ENH101_ENABLED` and `MERDIAN_ENH111_ENABLED` env flags can be migrated to `merdian_parameters` keys with full audit trail.
- **9 magic-number clusters identified S37** as candidates for migration (per ADR-016 design discussion). Migration to be sequenced as cohort sizes grow per category.

**Falsification.** ENH-83 falsifies by: (a) any signal-builder or view consumer reads a stale parameter value (i.e. fails to pick up an `update_parameter` write within one cache-invalidation window); (b) any write succeeds with empty/null `change_reason` (RPC contract failure); (c) any concurrent-write race produces two active rows for the same key (unique partial index failure); (d) any out-of-range value writes successfully when `min_value`/`max_value` constraints are populated for that key.

**Cross-references.**

| Ref | Document | Locator |
|---|---|---|
| ADR-016 | Parameter calibration pattern | `docs/decisions/ADR-016-parameter-calibration-pattern.md` |
| ENH-110 Phase 1 | Frontend Settings tab consumer | Sibling detail block immediately above |
| TD-S37-01 | Hardcoded τ in ENH-81 views (closure patch staged) | `tech_debt.md` + `/home/claude/patch_s39_enh83_view_tau_rewrite.py` |
| D.21.1 | Lovable auto-grant safety REFUTED — affected `merdian_parameters` too | `MERDIAN_Assumption_Register.md` §D.21.1 |

**History.**

- **2026-05-25 (S37):** ADR-016 ACCEPTED. ENH-83 PROPOSED build-deferred per operator until N grows for cohort-driven recalibration to be useful.
- **2026-05-26 (S38):** ENH-83 graduated from "indefinitely deferred" → "required by ENH-110 Phase 1 Settings tab".
- **2026-05-27 (S39):** ENH-83 SHIPPED via Lovable auto-scaffold + S39 trimmed ALTER. ADR-016 contract enforced at DB layer.

---

*End Session 39 new ENH entries block (ENH-110 Phase 1 SHIPPED + ENH-83 SHIPPED; ENH-111 + ENH-112 untouched per operator redirect). Next session entries land below this line.*

---

## ENH-116 — S68 (2026-07-12): **Objective 1 (Ambient Trajectory) SHIPPED end-to-end**

**Status: Objective 1 COMPLETE (compiler → data → production panel). Objective 2 / Phase-C remains N-GATED (a wait, not a build).**

### What shipped

The ambient loop had been emitting a *snapshot* verdict since S64. What it could not do was show **how the room got here** — the trajectory. S68 closed that.

**Compiler (`compile_market_environment_local.py`), three Canon-v3 patches:**

| Emit | Commit | Why it was the missing piece |
|---|---|---|
| **`front_expiry`** (date) | `ddd7077` | **Clock-2's cycle *position* anchor.** `cycle_oi_call_put_asym` already gave Clock-2's *magnitude*, but there was no x-axis — nothing said *where in the expiry cycle* a row sat, so the cycle hand could not be drawn and rollovers were invisible. The front expiry was already fetched (`gamma_metrics.expiry_date`), used once by `_next_expiry_type`, then discarded. Storing the **raw date** is strictly richer than a derived `dte` scalar: the view derives DTE **and** cycle-progress **and** rollover boundaries from the stored series. Verified per-symbol — NIFTY 2026-07-14 / SENSEX 2026-07-16. |
| **`eod_spot`** (numeric) | `403cf4f` | **The settled price anchor.** The panel plots three clocks *over price* and `market_environment_snapshots` had **no price column** — the frontend would have needed a client-side join against `gamma_metrics` plus an intraday→daily collapse on every refresh. The settled spot was already in hand at row-assembly (`gamma_daily[-1]["spot"]`, the same series lens2 slopes on). Panel is now a single-table read. |
| **Fetch-window bound** | `177aa3a` | **A latent correctness bug the backfill exposed** — see below. |

### The bug the build surfaced

`fetch_gamma_daily` / `fetch_breadth_daily` / `fetch_wcb_daily` were **`gte`-only**: the window ran `[as_of−30d, ∞)`. On the nightly cron (as_of = today) this is harmless — the newest row IS today's, which is why it survived unnoticed since S62. On **any `--as-of` backfill** it pulls rows right up to NOW, so `gamma_daily[-1]` is the **latest bar in the table, not the as-of bar** — stamping today's values onto every historical row.

Observed: 15 backfilled NIFTY sessions all carrying `eod_spot=24203.5`, `front_expiry=2026-07-14`, `gex_regime_persistence_20d=0.85`, `wcb_slope_5d=7.176085` — **identical**. A 06-19 row cannot have a 07-14 *weekly* front expiry (dte=25 on a weekly cycle).

**The diagnostic tell required no inference:** `cycle_oi_call_put_asym` was the **only** column that varied — and `fetch_participant_nse()` is the **only** fetcher that bounds *both* ends (`gte` lo / `lte` as_of). Lens 3 was correct throughout; the asymmetry *was* the proof. Fixed by binding `UNTIL_ISO` (as_of IST end-of-day → UTC) in `main()` and wrapping all three fetchers in `_ts_window()`. Nightly behaviour unchanged.

Post-fix, every value moved: persistence 0.85→0.5556, max-γ drift −60→+90, `wcb_slope` 7.176→0.550, `pct_above_20dma_slope` **null→−2.31** (Lens-2 had been silently degraded too), participant tilt NEUTRAL→BULLISH, divergence BULLISH_DIV→CONFIRM — and SENSEX resolved **MONTHLY** where NIFTY read **WEEKLY**, a per-symbol distinction that was structurally impossible before.

### Data state (post-fix, verified)

- **44 settled sessions**, 2026-05-08 → 2026-07-10. `asym_present = 44`, `asym_null = 0` (the participant feed reaches back further than expected — Clock-2 has **no gaps** in the deep window).
- `eod_spot` tracks a real path; `front_expiry` **steps** with `dte` sawtoothing to 0 at each expiry (06-23 → 06-30 → 07-07 → 07-14 — clean rollovers).
- Clock-1 persistence shows a genuine **multi-week arc**: SENSEX ~100% early May → collapse to **37%** mid-May → rebuild to **75%** by July. A full cage-break-and-rebuild cycle, with the divergence markers clustering exactly where the cage broke. *This read did not exist in the system before S68.*
- Verdicts differentiate (ACCUMULATION / TREND_UP / DISTRIBUTION / UNSTABLE) where the contaminated series had been frozen on two values.

### `expiry_outcomes` — checked, CLEAN, no re-accrual needed

The two live rows were written by the `15 16` cron **on the expiry day itself** (`created_at` 07-07 / 07-09 16:15, `source=expiry_memory_live`) — when `as_of = today`, the open-ended window terminated at today anyway. Cross-check: id-66 (NIFTY, expiry 07-07) carries `gex_regime_persistence 0.7368` + ACCUMULATION/ALIGNED + `breadth_div_at_open=CONFIRM` — an **exact match** to the corrected 07-06 backfill row. The bug never reached the labels.

### Marketview — the trajectory panel is now the Home hero (v6 → v9, production)

Home restructured per operator direction: **verdict line → three-clocks-over-price hero → everything else one click away** (four-lens strip, expiry memory, key params, net-γ intraday all demoted to drill-down). Four Lovable prompt docs homed at `docs/lovable_prompts/` (`377239b` v6, `4976343` v7, `e5232b5` v8, + v9 label pass).

Design decisions worth keeping:

- **The timeframe selector IS the clock selector.** MONTH promotes Clock-1 (positioning, multi-week) to the top and tallest lane; CYCLE (default) promotes Clock-2 (cycle-so-far); WEEK promotes Clock-3 (live session furniture — flip level, max-γ, pin zone) and collapses Clock-1 to a chip. Three clocks running at three speeds cannot share one zoom; each view lets one lead and the others recede.
- **Three stacked lanes**, one shared x-axis, cycle dividers spanning all three — not one overloaded canvas.
- **Autoscale every lane to observed range.** `cycle_oi_call_put_asym` (real range ±0.15) on a fixed ±1 axis and persistence (0.50–0.85) on a fixed 0–1 both rendered as **dead flat lines**. A correct value on the wrong axis is an invisible value.
- **NULL is a gap, never a zero.** When the ADR-018 D2 recency guard makes Lens-3 *abstain*, drawing 0 would assert “perfectly balanced OI” — a statement that was never measured. Hard styling rule.
- **WEEK must never be degenerate.** My own v7 spec scoped it to *strictly* the current cycle, which breaks immediately after every rollover (SENSEX rolled 07-09 → “1 settled session in week window”) — exactly when the operator most wants to see what the *last* cycle did. Floored to ≥6 sessions, extending into the prior cycle (dimmed, divider crisp).

**Frontend bug caught by reading the rendered values against the DB:** v6 shipped with the verdict card, as-of/for line and four-lens strip reading `data[0]` of an **ascending** array — the *oldest* row — while the Clock-1 chip correctly read the last element. The page rendered beautifully and was **three weeks stale** (`as-of 19 Jun`, asym `0.0362`). Fixed to newest-row (v7); verified `as-of 10 Jul → for 13 Jul`, asym `−0.0972`. *A screenshot is evidence; “it renders” is not.*

### Remaining ENH-116 scope

- **Lens-4 (macro)** — still NULL; operator has ruled out USDINR for now. Blocked on feed selection.
- **Pairwise-divergence flags** beyond the current breadth-vs-participant pair.
- **Expiry memory beyond Phase-B** (the N-floored base-rate receipt is live and correctly says “insufficient N”).
- **Objective 2 / Phase-C (analog retrieval) — genuinely a WAIT, not a build.** Real N ≈ **1 per regime cell**: the `expiry_memory_s62` retro-seed (ids 48–65) is **degenerate by construction** — every row RANGE/ALIGNED with NULL lenses, because the backfiller hardcoded `div=NEUTRAL` (breadth/participant unavailable historically). The genuine regimes therefore have N≈1 while the RANGE/ALIGNED bucket is full of non-labels. Forward accrual is the only path, exactly as the ENH-116 spec anticipated. **Do not re-run the seed.**
- **Watch item:** the ≥2-consecutive-DIVERGENT-session callout has **not yet fired on live data** (the DIVERGENT sessions in the backfill are scattered, not consecutive). The first live run is worth a CASE file if it precedes a real move.
---

## Part 4 — ENH-120 detail block (Session 79 SHIPPED)

### ENH-120 — OI wall layer: `v_gex_strike_walls` (SHIPPED 2026-09-15, S79)

| Field | Value |
|---|---|
| **Status** | **SHIPPED 2026-09-15 (Session 79).** View live in production; equivalence gate passed; parameters seeded; band parameter proven wired. |
| **Priority tier** | 1 |
| **Artefacts** | `sql/2026-09-15_s79_v_gex_strike_walls.sql` (commit `10a7ae5`, both trees + `origin/main`) · view `public.v_gex_strike_walls` · `merdian_parameters` keys `wall.band.NIFTY`, `wall.band.SENSEX`, `wall.iv_floor_min` (category `walls`, seeded by operator) |
| **What it is** | Put wall / call wall as **raw-OI argmax** restricted to a ±`band`·σ moneyness window, scoped to the latest run per symbol. Sibling of the ENH-81 `v_gex_strike_pin_zone` / `v_gex_strike_accel_zone` views; same latest-run scoping (ADR-021 + S72 FIX 2 lateral form), same `get_parameter_num` wiring (ADR-016 + S72 FIX 1). |
| **σ definition** | `spot × atm_iv/100 × sqrt(GREATEST(dte,1)/252)`, with `atm_iv` from `volatility_snapshots.atm_iv_avg` (percentage points, per TD-095). |

#### Calibration provenance

Measured over `gex_strike_snapshots`, window `ts >= 2026-05-25`, ~5,670 runs per symbol:

- **Gamma-weighting TESTED AND REJECTED.** `argmax(gamma × oi)` collapses to ATM — put wall −0.09σ, call wall +0.19σ, **both symbols** — because gamma is maximal at the money. It finds the money, not the wall. This is the load-bearing negative result behind the raw-OI choice.
- **Band = 1.5σ**, from a sweep at 1.0 / 1.5 / 2.0 / 3.0 / unbounded. 1.5 → unbounded buys 2.9 points of containment on NIFTY and costs 1.20σ of p90 corridor width. The trade turns between 1.0 and 1.5.
- **The band is a TAIL CONTROL ONLY.** Median corridor width moves 0.48 → 0.58σ across the *entire* sweep. On a typical run the restriction changes nothing; it removes the occasional stale far-OTM round strike that wins an unbounded argmax.
- **The corridor is ASYMMETRIC** — the call wall sits ~2× further above spot than the put wall sits below (NIFTY +0.30 / −0.15; SENSEX +0.33 / −0.27). Consistent with call-heavy OI.
- **~30 % of runs have spot OUTSIDE the corridor.** That is a state to render, not an error — hence `corridor_state`.

#### Equivalence gate (2026-09-15 09:50:05) — checked arithmetically, not accepted

| | NIFTY | SENSEX |
|---|---|---|
| dte / spot | 0 / 23,172.35 | 2 / 74,171.82 |
| atm_iv / σ | 16.796 / 245.2 | 15.948 / 1,053.8 |
| put wall / call wall | 23,100 / 23,300 | 74,000 / 75,000 |
| putσ / callσ / widthσ | −0.295 / +0.521 / 0.816 | −0.163 / +0.786 / 0.949 |
| corridor_state / n_eligible | INSIDE / 14 | INSIDE / 32 |

- **σ reproduces exactly on both rows.** 23,172.35 × 0.16796 × √(1/252) = 245.2; 74,171.82 × 0.15948 × √(2/252) = 1,053.8.
- **The band filter reproduces exactly.** NIFTY ±367.8 → 22,850…22,…,23,500 on a 50-point grid = **14**, reported 14. SENSEX ±1,580.7 → 72,600…75,700 on a 100-point grid = **32**, reported 32. Full in-band grid on both symbols — no strike lost to the writer's zero-noise drop.
- **Signs correct on all four cells.** Magnitudes are n=1 and no cell should equal a median.

#### Liveness probe — the parameter drives the computation, not the label

`wall.band.NIFTY` 1.5 → 0.5, SENSEX held at 1.5 as control, band restored afterwards:

- `n_eligible_strikes` **14 → 5**
- call wall **23,300 → 23,250**
- put wall **unmoved at 23,100** — correct, and the fourth outcome that makes the probe conclusive: at 0.5σ the half-window is 122.6 pts and the put wall sits 72.35 below spot, *inside* it. Only the call side was ever held out (`call_sig` 0.521 > 0.5).
- SENSEX unchanged at 1.5 / 32.

**This retires the "all seeded parameters equal their `COALESCE` defaults" concern for `wall.band.*`.** All three seeds were numerically identical to the view-body fallbacks (1.5 / 1.5 / 120), so a successful read and a NULL return were indistinguishable — the exact S72 FIX 1 shape in which τ stayed decorative for three sessions while an operator changed it, saw nothing move, and reverted within 30 seconds. The probe removes that ambiguity for the band. **It does not remove it for `wall.iv_floor_min`** — see TD-S79-NEW-2.

#### Design choices, each stated so it can be argued with

1. **Symbols derived by RECURSIVE SKIP SCAN**, not a literal `VALUES` list and not `SELECT DISTINCT`. The shipped pin/accel views carry `VALUES ('NIFTY'),('SENSEX')` in the view body, so a third symbol renders nothing, silently (TD-S72-NEW-3 exists to guard exactly that). This view does not inherit the hazard — and does not pay for it either: `SELECT DISTINCT symbol` is a full scan, the same cost shape S72 FIX 2 removed (1,317,355 rows read to return two). The skip scan is O(distinct symbols) index seeks against `idx_gss_symbol_ts`.
2. **Latest-run scoped**, per ADR-021. The 299-day history this layer supports is a **separate object**; widening this view into an unbounded ordered scan is precisely what S72 FIX 2 undid.
3. **`expiry_date` in the grain.** MEASURED no-op: `build_gss_rows()` in `compute_gamma_metrics_local.py` takes a single `expiry_date` scalar and stamps every row of the run with it, so one run == one expiry today. It matches the sibling views' grain, hands the panel the expiry it needs to label the walls, and survives a writer that ever emits two.
4. **OI argmax `FILTER`ed to `oi > 0`.** Without it, a band in which every `oi_put` is NULL still returns a strike — `array_agg` ordering among all-NULL keys is arbitrary — so the view would emit a wall it has no evidence for.
5. **`corridor_state` is FOUR-valued**, not three: a NULL wall is `UNDEFINED`. Calling it `BELOW_FLOOR` would be a stable lie (ADR-001).
6. **Sigma columns ship alongside points.** Points are not a distance; every consumer should read the σ column, and the raw strike exists only for labelling.
7. **ATM IV staleness SURFACED but NOT enforced to absent** (`atm_iv_ts`, `atm_iv_age_min`, `iv_fresh`, parameterised `wall.iv_floor_min`). This is **weaker than ADR-023 D1** and is recorded as a deviation, not an omission: a hard floor could empty the view and defeat its own equivalence gate, and the 1.5σ calibration was itself measured without one. Tightening to absent is an open operator decision now the gate has passed.

#### Rule 5 residual — why ENH-120 and not ENH-118

**ENH-118** (vol-regime / Vega-crush lens) and **ENH-119** (momentum layer) are cited by ID in backlog prose across four sessions — S69 through S72 carry-forwards and the Decision Index S72 footer — but **were never filed in this register**. The S72 footer records the open question explicitly: *"whether a backlog may cite an ID before the register holds it is an open numbering question, not a missing update."* Filing this layer at 118 would collide with the vol-regime lens. Per the monotonic-no-reuse discipline and the **ENH-99 precedent** (reserved slot skipped explicitly at next-filing time, ENH-100/101 filed past it), 118 and 119 are **skipped and documented** and this layer takes **ENH-120**. No reuse, no renumber; **TD-S75-NEW-4's deferral stands**.

#### Known hazards carried, not fixed

- **TD-S79-NEW-1** — `GREATEST(dte,1)` overstates σ on expiry day.
- **TD-S79-NEW-2** — `wall.iv_floor_min` unproven in both directions.
- **TD-S79-NEW-4** — SENSEX call-wall asymmetry watch item.
- **`volatility_snapshots` is single-expiry and silently switches expiry class** (TD-S78-NEW-6), so `atm_iv_used` may be a monthly IV against a weekly DTE. The calibration that chose 1.5σ carried the same hazard, so the view is consistent with its own calibration. Sourcing ATM IV from the chain is a follow-up, filed not fixed.

#### Not in scope, and deliberately so

The **299-day wall history** this layer supports is a separate object and is not this view. `corridor_state` is rendered, not gated — per the S37 GEX-as-context-not-gate doctrine, this ships as a display layer and is **not** wired into `build_trade_signal_local.py`. Any routing use requires explicit operator request plus N≥30 live-cohort validation per D.13.1.


---

## Part 4 — ENH-121 + ENH-122 detail blocks (Session 79 SHIPPED)

Both views are siblings of ENH-120 and share its structure exactly: the recursive
loose-index-scan (`skip scan`) for symbols, the bounded `CROSS JOIN LATERAL` for latest run
(ADR-021 + S72 FIX 2), and the `(run_id, symbol, expiry_date)` grain. Symbols are **derived,
never a literal list** — the shipped pin/accel views carry `VALUES ('NIFTY'),('SENSEX')` in the
view body, so a third symbol would render nothing, silently (TD-S72-NEW-3). Neither view
inherits that hazard and neither pays a full scan to avoid it.

The **Rule 5 residual** explaining why this run numbers 120/121/122 rather than 118/119 is
recorded once under the ENH-120 block above and is not restated here. 118 and 119 remain
skipped-and-documented; TD-S75-NEW-4's deferral stands.

Both views are **display layers** per the S37 GEX-as-context-not-gate doctrine. Neither is
wired into `build_trade_signal_local.py`, and routing use requires explicit operator request
plus N≥30 live-cohort validation per D.13.1.

### ENH-121 — Absolute GEX: `v_gex_abs_exposure` (SHIPPED 2026-09-15, S79)

**What shipped.** `sum(abs(gex_cr))` per run beside the signed `sum(gex_cr)`, plus `n_strikes`
and `n_contributing`. The signed sum says **which way** hedging pushes; the absolute sum says
**how much** gamma is on the board at all. A net near zero on a huge gross book is a different
market from a net near zero on an empty one, and the sign cannot distinguish them. L6 of
`MERDIAN_Parity_Target_Spec.md`.

**APPLIED 2026-09-15.** Section 1 run against the live database; verification 3a–3c clean;
Section 2 grants applied and `anon` confirmed **SELECT-only** per the D.21.1 security-first
sequence (`REVOKE ALL` then `GRANT SELECT`, not policy-plus-grant alone). **3d — the EXPLAIN
cost check — is outstanding, TD-S79-NEW-14.**

**Measured, 2026-05-25 → present, ~5,650 runs/symbol.** `abs_gex` p10 / median / p90:
NIFTY 4,123,267 / 7,509,653 / 25,245,720; SENSEX 1,101,101 / 2,520,880 / 28,632,751.
`net_gex` median NIFTY 948,535, SENSEX 157,115. Average contributing strikes NIFTY 93.9,
SENSEX 106.9.

**Two observations recorded and NOT acted on.** (a) SENSEX's gross book varies **26× p10→p90**
against NIFTY's 6×, on a median a third the size. **UNEXPLAINED** — expiry cycle is the obvious
candidate and is **UNMEASURED**. (b) 106.9 average contributing against ~166 stored rows per
SENSEX run means ~36 % of stored strikes contribute nothing, **independently reproducing
TD-S79-NEW-8's 35.1 % zeroed figure from a different query**. Both figures **understate** the
fraction against the full vendor chain, because `build_gss_rows()` drops fully-noise strikes
before insert, so entirely-empty strikes never reach the table and are invisible to both.

**Deliberately absent: a `net`-over-`abs` ratio.** It was specced, measured and **DROPPED**. It
is a gamma-weighted restatement of PCR, which Hedgewall already carries twice, and the argument
for it — that the spread carries information — is the **ENH-97 mistake** (χ² 1.56, p ≈ 0.30 on
1,968 signals; shipped as logging-only after a definitive FAIL). It is derivable from two
columns at render time. **Do not add it.**

**`net_gex_cr` is not an independent check.** `gamma_metrics.net_gex` already holds this value
and both sides are produced by `signed_gamma_exposure()`, so the comparison passes **by
construction** — ADR-014 §2.5 and Rule 0 clause 1. It is carried so a consumer can compute
net-against-gross in one query. It verifies nothing. **This shape has now been rediscovered
independently four times** (see ENH-122).

### ENH-122 — Gamma concentration: `v_gex_concentration` (SHIPPED 2026-09-15, S79)

**What shipped.** Herfindahl concentration on the gamma book — how much of the total sits on the
single largest strike — as **three** values: `hhi_net` over `abs(gex_cr)`, `hhi_call` over
`abs(gamma_call*oi_call)`, `hhi_put` over `abs(gamma_put*oi_put)`. Plus `top_strike_net`, a
stored `dte_bucket`, `n_strikes` and `n_contributing`. L12 of the parity spec, which specs the
**net leg only**; the split is an addition justified by measurement.

**APPLIED 2026-09-15.** Section 1 run against the live database; verification 3a, 3d and 3e
clean on both symbols; Section 2 grants applied and `anon` confirmed **SELECT-only** per D.21.1.
**3f — the EXPLAIN cost check — is outstanding, TD-S79-NEW-14.**

**Measured medians by DTE bucket, 2026-05-25 → present, with corr(hhi_call, hhi_put):**

| symbol | DTE | n_runs | hhi_net | hhi_call | hhi_put | corr |
|---|---|---:|---:|---:|---:|---:|
| NIFTY | 0 | 1,296 | 0.2244 | 0.3189 | 0.3204 | **0.711** |
| NIFTY | 1-2 | 1,082 | 0.1438 | 0.2164 | 0.2280 | **0.149** |
| NIFTY | 3+ | 3,296 | 0.1102 | 0.1713 | 0.1792 | **0.052** |
| SENSEX | 0 | 1,153 | 0.1480 | 0.2146 | 0.2202 | **0.874** |
| SENSEX | 1-2 | 2,325 | 0.1025 | 0.1532 | 0.1430 | **-0.001** |
| SENSEX | 3+ | 2,145 | 0.0846 | 0.1387 | 0.1433 | **0.424** |

**Finding 1 — the split earns its place.** At expiry the two sides move together (0.711 / 0.874);
away from expiry they **decouple almost completely** (0.149, 0.052, -0.001). On most days call
concentration and put concentration are independent quantities, and a single combined number
averages two unrelated signals. Hedgewall ships three; the measurement agrees **independently**.

**Finding 2 — concentration falls ~2× across DTE, so `dte_bucket` is stored.** A reading of 0.22
is the **median** at 0 DTE and **above the 90th percentile** at 3+ DTE. Percentiling across
buckets is the same error class as reading distance in percent instead of sigma
(TD-S79-NEW-11). The bucket is stored rather than derived at render time precisely so a
consumer cannot pool buckets by accident.

**Finding 3 — tier comparability, for whoever builds the percentile.** `hist_gamma_metrics`
(2025-04 → 2026-03) and `gamma_metrics` (2026-06 → now) medians agree within **9.4 % NIFTY** and
**19.5 % SENSEX**, so a percentile across 259 trading days is defensible. **But live p90 exceeds
hist p90 by 42 % / 36 % while p10 barely moves** — the live distribution is right-skewed relative
to history, so a high reading judged against a mostly-historical tail reads as **more extreme
than it is**. **NIFTY runs ~35 % more concentrated than SENSEX at every quantile in both tiers:
the percentile must be per-symbol, never pooled.**

**The basis difference, settled by measurement.** `hhi_net` comes from `abs(gex_cr)`, which
carries the TD-NEW-2 Part A deep-ITM guard; the split legs come from `gamma_call*oi_call` and
`gamma_put*oi_put` and **bypass it**, because signed netting destroys the per-side view. The
inconsistency was **measured, not assumed**: applying the guard predicate to the split legs, the
largest `|filtered - raw|` at p90 is **0.0021** (NIFTY 3+ DTE) — **1.2 % of that cell's HHI of
0.172, against a criterion of 0.01 fixed before the query was run**. Five of twelve cells are at
or below 0.0001. **Ruling: ship as-is, document the difference, do not build filtered call/put
legs** — a filtered leg would exist nowhere else in the system and would buy a correction two
orders of magnitude below the value it corrects.

**And it settles a hedge.** `hhi_call` 0.32 against `hhi_net` 0.22 on NIFTY at 0 DTE is
**entirely the sign netting**, not partly the guard — the guard contributes 0.0001 there. This
was carried as "partly the guard" until it was measured.

**`hhi_net` IS `gamma_metrics.gamma_concentration`.** `build_strike_exposure_map()` sums
`signed_gamma_exposure()` per strike; `compute_gamma_concentration()` returns `max|v|/sum|v|`
over that; `build_gss_rows()` writes `gex_cr` as the same per-strike sum of the same function.
All three candidate divergences close to zero: `filter_usable_option_rows` (`gamma != 0 and
oi > 0`) drops **exactly** the rows that function zeroes, so the totals are **identical**, not
merely close; dropped zero-noise strikes contribute to neither max nor sum; and `build_gss_rows`
stamps one scalar `expiry_date`, so the table is single-expiry-per-run and `GROUP BY` yields one
group. The comparison therefore passes **by construction** and is recorded as a **deliberate
omission** at verification 3g rather than shipped as a check. **This is not the ADR-024 §A7
shape** — there, two implementations of one intent disagreed on semantics; here there is one
implementation read from two places.

**Verification is split CAN FIRE / CANNOT FIRE, and this is now the house pattern.** The 0..1
bound on `hhi_net` was briefed as the one assertion that could fire. **It cannot** —
`max(abs(x)) <= sum(abs(x))` is arithmetic and NULLs are skipped identically by both aggregates.
It is retained and **labelled CANNOT FIRE**, as is `n_contributing <= n_strikes`. Two checks
that do fire were added in their place: **3d leg availability** (a NULL leg means a whole side
missing gamma) and **3e bucket determinacy** (a NULL bucket means NULL or negative `dte`, the
TD-NEW-4 shape). Operator has adopted the split for future views.

**First light, 2026-09-15.** 3a, 3d and 3e **PASS** on both symbols: one row each, no NULL legs,
buckets correct (`dte 0 → '0'`, `dte 2 → '1-2'`). NIFTY `hhi_net` 0.1734 / call 0.2460 / put
0.2622, `top_strike_net` 23150 against spot 23172.35, 58 of 92 contributing (63.0 %). SENSEX
0.0926 / 0.1260 / 0.1045, `top_strike_net` 75000 against spot 74171.82, 105 of 143 (73.4 %).
SENSEX's 105 sits essentially on ENH-121's recorded 106.9 average, and 73.4 % falls between the
~45 % at 0 DTE and ~78 % at 3+ DTE recorded for that symbol — **the DTE gradient reproduces from
a different query**.

**The first-light values also demonstrate the layer's own stated gap.** Both `hhi_net` readings
are below their bucket median (77 % and 90 % of it), which is **not a signal** — half of
everything is. Saying whether 0.1734 is *unremarkable* or *low* requires the per-bucket
quantiles, which this view deliberately does not carry. **Three numbers with no scale to read
them against** is the argument for building the percentile object next, per-bucket and
per-symbol.

**Not in scope, deliberately.** The **PERCENTILE**, **Δ1D HHI** and **Δ vs MEAN** that Hedgewall
carries alongside HHI need the 259-day cross-tier series described in Finding 3 and are a
**separate object**. This view is latest-run scoped per ADR-021; building a percentile inside it
would require it to read history it deliberately does not scan.

**Schema note — `oi_call` / `oi_put` / `dte` are the live names, SETTLED.** ADR-015's 12-column
list as quoted in CLAUDE.md names `oi_total_calls` / `oi_total_puts` / `source_table` and omits
`dte`. **That list has drifted from the shipped table**, and the drift is settled rather than
suspected — confirmed from three independent places: `build_gss_rows()` writes those keys and is
live (a PostgREST insert naming an absent column returns PGRST204); `v_gex_strike_walls`
(ENH-120) uses `oi_call`/`oi_put` and is live and verified with its equivalence gate passed; and
`merdian_reference.json` `columns_live_s75` records the 14 live columns measured from the
PostgREST OpenAPI document on 2026-09-08, including `oi_call`, `oi_put` and `dte`, and no
`source_table`.

#### Known hazards carried, not fixed

- **TD-S79-NEW-13** — `call_wall`/`put_wall` (raw-OI argmax) and `top_strike_net`
  (gamma-weighted argmax) are both correct and neither view comment distinguishes them.
- **TD-S79-NEW-14** — no EXPLAIN taken for ENH-120, ENH-121 or ENH-122; the skip scan is
  unconfirmed across the whole session's output. Both views are **applied and serving**, so if
  the skip scan is not being used the cost is live, not hypothetical.
- Sections were run **separately**, as the files instruct — the Supabase SQL editor wraps a
  pasted script in one transaction, so the weakest statement gates the strongest (S72 Section 5
  took Sections 2 and 3 down with it).

> **CORRECTION, Session 80 (2026-09-22).** The TD-S79-NEW-14 bullet above is **stale**. That
> item was **RESOLVED in S79** by a single combined `EXPLAIN (ANALYZE, BUFFERS)` pass, operator-run
> in the Supabase SQL editor: `Index Only Scan using ix_gex_strike_snap_sym_ts` on all three views,
> **no base-table scan**, execution **2.507 / 1.077 / 1.943 ms** against planning **4.588 / 2.925 /
> 3.197 ms**, all shared-buffer hits, zero disk reads. **Planning exceeds execution on all three** —
> planning-bound, not scan-bound, the inverse of the ADR-021 A1.1 failure mode. The evidence is
> **transcript-only and uncommitted**: re-run it, do not go looking for a file.
>
> The bullet is annotated rather than rewritten, per this register's convention that an entry
> records what was believed before it was measured. The defect is that S79 closed the item in
> `tech_debt.md` and left **three** references to it stale one file over — two Part-1 summary rows
> and this bullet. Filed as **TD-S80-NEW-14**; it is the **TD-S76-NEW-12 shape**, an edit landing
> without the register's own self-description moving with it.

---

## Part 4 — ENH-123 + ENH-124 detail blocks (Session 80)

> **Neither is a parity layer.** Max pain appears nowhere in the fourteen layers or the ten-row
> build order of `MERDIAN_Parity_Target_Spec.md`. **ADR-025 D5** rules that a layer outside the
> fourteen does not count toward parity — otherwise the criterion is unfalsifiable, since a layer
> can always be added and progress reported. Both file as **L19** under spec section 2.5 alongside
> L15–L18, and are **parked**: applied to the live database, granted to `anon`, **unrendered**, and
> excluded from the parity count.
>
> They were built because a session brief called max pain *"the next layer"* and *"cheapest
> remaining board value."* The brief was off-spec, and that was not checked against the spec until
> four hours in. **TD-S80-NEW-2** records the spec's own stale claims; ADR-025 records the scope
> ruling that stops this recurring.

### ENH-123 — Max pain on the GEX base: `v_gex_max_pain` (SHIPPED 2026-09-22, S80)

**What it is.** Total writer pain at each candidate strike over `gex_strike_snapshots`, the argmin,
and a `PE_SIDE` / `CE_SIDE` / `MAX_PAIN` side label — scoped per `(symbol, run_id, expiry_date)`.

**Why a second max-pain view exists.** `v_max_pain_by_strike` shipped at **S40 (2026-05-29)** and
renders on the Marketview Max Pain page. It is **not replaced**; both are live. Four differences
motivated the new one, each measured:

1. **Base and history.** ENH-123 reads `gex_strike_snapshots` — 1.58M rows, no retention policy.
   The S40 view reads `option_chain_snapshots`, measured at **18 distinct days** (2026-08-24 →
   09-17), **not** the ~11 previously carried in the register (**TD-S80-NEW-11**). The brief's claim
   that max pain offered *"full history rather than the 62-day IV window"* fails on that source
   either way.
2. **Expiry scoping.** ENH-123 groups by `(symbol, run_id, expiry_date)`. The S40 view groups by
   `(symbol, strike)` with **no expiry filter**, so a snapshot carrying two expiries would collapse
   into a per-strike `max()` mixture. **Latent, not firing** — one expiry per cycle across all 2,923
   cycles — but it arms the moment ingest depth is raised (**TD-S80-NEW-10**).
3. **A clock.** ENH-123 emits `ts`, `run_id`, `expiry_date`, `dte`, OI coverage and `is_fresh`. The
   S40 view emits **no timestamp at all** and takes an unbounded `max(ts)`, so it serves a complete,
   plausible, **stale** strike if chain ingest stops, undetectably. Observed live: at 2026-09-19
   11:40 IST it was serving a strike from 2026-09-17 15:40 IST.
4. **A deterministic tie-break** on the argmin, where the S40 view's bare `row_number()` leaves ties
   to plan order.

**Equivalence gate — PASSED, and it is a real cross-check.** NIFTY **23,300** and SENSEX **74,400**
from both views at first light, from different base tables, different pivots, and snapshots 20
minutes apart. Two independent computations agreeing is evidence; the same computation agreeing with
itself would not be.

**Freshness floor, proven CAN FIRE.** `maxpain.stale_floor_min` via `get_parameter_num`, `COALESCE`
default 30. Probed inside `BEGIN`/`ROLLBACK`: `stale_floor_min_used` tracked **30 → 20 → 99999** and
`is_fresh` flipped **false → true at an unchanged snapshot age of 895.6 min**. So the parameter drives
the comparison — it is not decoration. That closes the **TD-S79-NEW-2** ambiguity for this view; the
parameter is deliberately **unseeded**, because a seeded value equal to the fallback makes a
successful read and a NULL read indistinguishable, which is TD-S79-NEW-2's whole content.

**Cross-ref.** `sql/2026-09-22_s80_v_gex_max_pain.sql` · ADR-025 D5 · ADR-015 (`oi_call` / `oi_put`)
· ADR-023 (the recency-floor obligation this satisfies and the S40 view does not) · TD-S80-NEW-10,
TD-S80-NEW-11 · commit `85dfad2`.

### ENH-124 — Pin ↔ max-pain distance: `v_gex_pin_maxpain` (SHIPPED 2026-09-22, S80)

**What it is.** ENH-123's max pain joined to ENH-81's pin zone and ENH-120's walls **on the same
run**, emitting the distance between max pain and peak gamma in **points, strike steps and sigma**,
plus `max_pain_in_pin_band`, `max_pain_in_corridor` and `corridor_state`.

**It emits a distance and not a verdict, deliberately.** The reading the brief asked for — *"when max
pain and the pin land on the same strike, that is the strongest picture the screen can show"* —
requires a tolerance. **TD-S79-NEW-21**'s ruling binds: measure first, then parameterise, because
parameterising an unmeasured constant relocates it rather than calibrating it. **No tolerance
constant appears in this view and none may be added until the history supports one.**

**What the history says** — `gex_pin_maxpain_history`, 11,795 runs, 2026-05-25 → 09-18, session hours:

- **The gap is a stable −0.4σ.** Medians −0.32 to −0.66 across **both symbols, every DTE and every
  session hour**; it never changes sign. Max pain sits systematically below peak gamma — closer to a
  constant of this market than to a varying relationship.
- **Exact coincidence is rare and concentrated.** 1.2–5.4 % everywhere **except NIFTY at 0 DTE,
  which runs 13.9 %** (164 / 1,182) — roughly 3× the next cell and ~13× a random landing over 96
  strikes. **SENSEX at 0 DTE is not elevated (3.4 %)**, so this is *NIFTY expiry day*, not expiry day
  generically. Grid granularity accounts for part of the symbol gap (NIFTY 50 on ~23,500 = 0.21 % per
  strike against SENSEX 100 on ~75,000 = 0.13 %) but cannot account for 13.9 % against NIFTY's own
  2.8–5.4 % at other DTEs, since the grid does not change with DTE.
- **`max_pain_in_pin_band` is not a weaker form of coincidence.** NIFTY 6-DTE carries the *highest*
  band rate in the sample (42.1 %) on a 2.9 % exact rate, while the one genuinely elevated cell has a
  *lower* band rate (41.9 %). The two do not rank the same cells. **TD-S80-NEW-3.**
- **No intraday drift.** Flat 09:00–15:00 on both symbols, which retired a worry that the one-run-
  per-day sampling used earlier was answering the wrong question. It was not; the sample size was.

**Sigma, not points.** First light: NIFTY −4 strikes / **−0.587σ**, SENSEX −1 strike / **−0.128σ** —
near-equal in strikes, **4.6× apart in σ**. Any rule that eventually reads this view reads
`gap_sigma`. `sigma_overstated_expiry_day` is a **column, not a footnote**, so TD-S79-NEW-1 travels
with the row instead of relying on a reader remembering the entry.

**Whether coincidence predicts anything is UNANSWERED and deliberately so.** That is a conjunction
question governed by parity-spec section 5 and **ADR-009**: pre-registration, target and success
criterion written before the first query. **ENH-97** is the standing warning — chi-sq 1.56, p ≈ 0.30
on 1,968 signals, and a salvage test that failed on power with a bootstrap CI spanning zero. n = 164
is enough to run it properly and not enough to justify running it casually.

**Substrate built for it.** `gex_pin_maxpain_history` (table) and `backfill_pin_maxpain_runs()`
(chunked populator, `p_limit` 20) exist because `v_gex_strike_pin_zone` is latest-run scoped by
**ADR-021** — its recursive τ walk crossed the PostgREST 8 s ceiling at 1.06M rows — so the pin band
and `peak_pin_strike` **cannot be read historically from the view at all**. The table materialises the
same computation per run. Gate: reproduced the live view on 2026-09-18 for both symbols, all four of
`peak_pin_strike` / `pin_lower` / `pin_upper` / `n_strikes` identical. Backfill completed
**11,795 / 11,795 runs, zero failures**. The table itself still owes a Rule 10 ADR —
**TD-S80-NEW-7**.

**Cross-ref.** `sql/2026-09-22_s80_v_gex_pin_maxpain.sql` · `sql/2026-09-22_s80_gex_pin_maxpain_history.sql`
· `sql/2026-09-22_s80_backfill_pin_maxpain_runs.sql` · `scripts/backfill_pin_maxpain.py` · ENH-81,
ENH-120, ENH-123 · ADR-021, ADR-025 D5, ADR-009 · TD-S79-NEW-1, TD-S79-NEW-21, TD-S80-NEW-3,
TD-S80-NEW-7, TD-S80-NEW-8 · commit `85dfad2`.

### ENH-125 — L12 ranked leg: `v_gex_strike_rank` (SHIPPED 2026-09-22, S81)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-09-22 (S81)** — commit `4fcd740`, `sql/2026-09-22_s81_v_gex_strike_rank.sql` |
| Filed | 2026-09-23 (Session 81 doc-close) |
| Source | Hedgewall parity **L12**; ADR-025 D2 |
| Priority Tier | 1 |
| Area | Positioning / per-strike GEX |
| Blocked by | nothing |

**What it ships.** The **ranked** leg of L12, beside ENH-122's HHI leg. L12 now has **both legs computing**: concentration as a scalar (`v_gex_concentration`) and the ordered book (`v_gex_strike_rank`). Ranks strikes by `abs(gex_cr)` within the latest run per symbol, carrying the signed value so a reader sees magnitude and direction without a second query.

**ADR-025 D2 status.** Clause 1 **MET** — output read. Clause 2 **MET** — `EXPLAIN` 11.8 ms execution / 12.2 ms planning, 618 shared hit / 7 read, **no Seq Scan on `gex_strike_snapshots`**; 251 rows scoped → 84 removed by `gex_cr <> 0` → 167 ranked. Clause 4 **MET**. **Clause 3 PENDING BY DECISION** under **ADR-025 Amendment B** — a deliberate hold, not a lapse.

**First object for which `sql/` == database including COMMENT and GRANT.** Sections 2 and 3 shipped as **live statements** for exactly that reason, and that choice became the S81 rule after ENH-126 demonstrated the alternative failing (see TD-S81-NEW-5).

**Also satisfies parity spec §2.5 L15** — "Absolute Gamma Strike" is `strike_rank = 1` and "Large Gamma Strike, ranked" is `1..N`. Per **ADR-025 D5 an extension does not count toward parity**, so this **counts as L12 only**.

**Two observations, recorded as observations and not findings.**
(a) Every DAMPENING row sits above spot and every AMPLIFYING row below, on both symbols. That is **ADR-024 Amendment A's OI-imbalance arithmetic made visible per row** — the tautology this design exists to *expose* rather than hide. **It is not evidence of dealer behaviour.**
(b) NIFTY coverage fell 64/96 (08:15) → 56/96 (~14:35) → 60/96 (14:41) on its expiry day — the TD-S79-NEW-8 DTE effect moving live intraday. NIFTY concentration is extreme: top 5 strikes hold **72.6 %** of the `|gex|` book against SENSEX's 37.9 %.

**Plan-shape note, recorded and deliberately not fixed.** The `volatility_snapshots` LEFT JOIN LATERAL in the `sig` CTE runs `loops=167` — once per ranked **row**, not once per run; the planner pushed it below the join. 0.019 ms/loop, 501 buffer hits: trivial at this grain, but **it scales with STRIKE count, not SYMBOL count.** Revisit if chains widen or a history object replays many runs.

**Cross-ref.** ENH-122 (the HHI leg) · ADR-025 D2 / D5 / **Amendment B** · ADR-024 Amendment A · TD-S79-NEW-8 · TD-S81-NEW-5.

**2026-11-21 (S106).** D-5a — "do not re-propose a proximity-weighted-gamma pressure key" — **lifted for the MR-PIN look-back only** (ruling 2026-11-20, project `claude/pin/ruling_D5a_reopen_2026-11-20.md`; git copy lands at the MR-PIN2 close). **The Board decline stands.**

### ENH-126 — L14 net-gamma river: `v_gex_net_gamma_river` (SHIPPED 2026-09-22, S81)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-09-22 (S81)** — `sql/2026-09-22_s81_v_gex_net_gamma_river.sql` |
| Filed | 2026-09-23 (Session 81 doc-close) |
| Source | Hedgewall parity **L14**; ADR-025 D2 |
| Priority Tier | 1 |
| Area | Positioning / cross-session gamma trajectory |
| Blocked by | nothing |

**What it ships.** One daily net-gamma value per symbol over a 90-day predicate on `gamma_metrics`, 30 sessions per symbol, with `dte` and a `session_complete` flag.

**ADR-025 D2 status.** Clause 1 **MET** — 30 rows per symbol, **all seven invariants 0**, including two 08-17 regression assertions. Clause 2 **MET** — `EXPLAIN` 54 ms, Seq Scan on `gamma_metrics` (11,280 scanned, 10,170 kept by the predicate); **a seq scan is correct at this size and the predicate exists for when it is not.** Clause 4 **MET**, with COMMENT and REVOKE/GRANT as live statements. **Clause 3 PENDING BY DECISION** under **ADR-025 Amendment B** — a deliberate hold, not a lapse.

**A defect in this design, caught by the operator on first read.** `session_complete` shipped in draft as `session_date < today_IST OR last_run >= 15:15`. **The date clause made every past session complete by construction — the column could not fail for the reason it existed.** That is **Rule 0 clause 1, authored fresh rather than inherited.** The counter-example it missed is **2026-08-17**: both symbols, 64 runs, last run at or before 15:15 = **14:10** — the writer stopped ~an hour early and the old rule called the day finished. Redefined to `last_ts_ist_any >= session_date + time '15:10'`, no date clause; today mid-session now reads false under the same rule with no special case. (**TD-S81-NEW-19** carries the 08-17 day itself.)

**The daily value is the 15:10 cycle, not the 15:15 one.** Runs stamp ~7 s past the five-minute mark, so the 15:15 cycle lands at 15:15:07 and falls outside the at-or-before-15:15 test in `pick`. The last qualifying cycle is 15:10:07. This is intended — inside continuous trading, clear of the **ADR-022** auction boundary — but **the window is named 15:15 and the value taken is the 15:10 cycle, and those are not the same sentence.** Recorded in the COMMENT so a later reader does not rediscover it as a bug.

**Expiry days dominate the scale, and this is not a defect.** Session minima all at `dte = 0`: SENSEX 2026-09-10 **−62.2M**, NIFTY 2026-08-11 −40.1M, NIFTY 2026-09-01 −27.9M, SENSEX 2026-09-17 −25.3M — against typical non-expiry closes of ~0.1–3M, **one to two orders of magnitude.** This is the **S62 0-DTE gamma blow-up visible in the live series**, not a reconstruction: `gamma_metrics` is the live source, which is exactly why S62 permits expiry days here. **Do not "fix" it by excluding expiry days** — they are real sessions and the largest gamma states in the window. For rendering, `dte` is already a column so a renderer can mark, separate or axis-break them without a schema change; that is a presentation question, **deferred under Amendment B**.

**The grant miss, observed rather than theorised.** Section 3b (`GRANT SELECT`) was skipped on the first application pass. **The view existed, computed correctly, and returned nothing to anon** until the grant was re-run; 4d caught it (`anon_select` false on all seven privileges). **This is the TD-S37-03 silent-empty-dataset shape happening, not being described** — harmless only because nothing consumes this view yet. It is the direct evidence behind **TD-S81-NEW-5** and the S81 rule that COMMENT and GRANT ship as live statements.

**Cross-ref.** ADR-025 D2 / **Amendment B** · ADR-022 · S62 (0-DTE singularity) · TD-S81-NEW-5 · TD-S81-NEW-19 · TD-S37-03 · **Rule 0**.

### ENH-127 — L13 live leg: `v_oi_rotation_since_open` (SHIPPED 2026-09-22, S81)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-09-22 (S81)** — `sql/2026-09-22_s81_v_oi_rotation_since_open.sql` |
| Filed | 2026-09-23 (Session 81 doc-close) |
| Source | Hedgewall parity **L13** (live leg); ADR-025 D2 |
| Priority Tier | 1 |
| Area | Positioning / intraday OI rotation |
| Blocked by | nothing |

**What it ships.** Per-strike OI change from the session's opening snapshot to the latest, per symbol, with a direction classification and an `is_fresh` recency column.

**ADR-025 D2 status.** Clause 1 **MET** — NIFTY anchor 09:15:04, latest 15:40:05, dte 0, 236 strikes, all BOTH, churned 0; SENSEX the same shape at 196 strikes, dte 2. Top-10 reads sane (NIFTY 23350 CE **+20.0M** qty on expiry day, 23400 PE −8.8M). Clause 2 **MET** — `EXPLAIN` **24.7 ms**, index seeks throughout via `idx_ocs_symbol_created_at_desc` and `idx_ocs_ts_symbol_expiry`, **no full scan** — against `v_max_pain_by_strike` at 3,396 ms before its retrofit. Clause 4 **MET**, COMMENT and REVOKE/GRANT live. 4c: all five invariants 0. **Clause 3 PENDING BY DECISION** under **ADR-025 Amendment B**.

**`is_fresh` worked on its first run rather than being decorative** — it read FALSE at verification time, 72.3 min past the 15:40 snapshot against a 30-minute floor.

**This view located the max-pain fix.** Its 4a plan is what showed `option_chain_snapshots` carries `idx_ocs_symbol_created_at_desc` alongside `idx_ocs_ts_symbol_expiry` — the `(symbol, <time> DESC)` prefix the S72 FIX 2 lateral probe needs. **A caveat was raised and then measured rather than assumed**: the index name says `created_at`, not `ts`, and those are close but not the same column. Measured: it is `(symbol, created_at DESC)`, so it is valid for the **symbol skip-scan only**, while the latest-ts probe rides `idx_ocs_ts_symbol_expiry (ts DESC, symbol, expiry_date)`. **Both exist, so the retrofit had the indexes it needed** — and the caveat was worth raising, because the name would otherwise have been read as `ts`. (The S72 *names-are-not-definitions* shape.)

**A correction recorded against this entry.** An expected `comment_len` of 4637 was handed to the operator as a verification target. The file literal is **5632**, which is what the database stored — **the artefact was always correct and the number came from nowhere**: the verification run that would have printed it aborted on a wrong assertion before reaching that line, and a figure was stated anyway. Distinct from the session's other assertion slips, which were checks misfiring on prose; **this was a wrong claim with no measurement behind it.** The rule it produced — *an expected value handed to a verifier must be computed, and computed from the artefact, not recalled* — was applied for the rest of the session and is now in CLAUDE.md.

**Cross-ref.** ADR-025 D2 / **Amendment B** · ADR-021 · S72 FIX 2 · TD-S81-NEW-17 (the retrofit this enabled) · TD-S81-NEW-18 (the index set, undocumented in `merdian_reference.json`).

### ENH-128 — `v_max_pain_by_strike` (BUILT S40; **registered retroactively at S81**)

| Field | Detail |
|---|---|
| Status | **BUILT 2026-05-27 (S40) — REGISTERED 2026-09-23 (S81).** DDL first committed at S81: baseline `cebcc03`, fix `b1bb829`. |
| Filed | 2026-09-23 (Session 81 doc-close) — **retroactive** |
| Source | Marketview Max Pain page (S40) |
| Priority Tier | 1 |
| Area | Positioning / max pain |
| Blocked by | nothing |

**Why this entry exists, and why its ID is out of build order.** The object has been **live and rendering on an operator page since S40 with no Enhancement Register entry at all.** Rule 5 is monotonic-no-reuse, so a retroactive filing takes the **next free ID (128)** rather than a slot near its build date; the ID records **when it was filed**, not when it was built. (ENH-118/119 remain **cited-but-never-filed** — consumed, not reusable.)

**`sql/v_max_pain_by_strike.sql` had NEVER EXISTED.** Absent from disk; `git log --all` for the path is **empty**; the only max-pain DDL in the repo was ENH-123's. **The Enhancement Register's own S40 footer claim of "1 new SQL file (`sql/v_max_pain_by_strike.sql`)" is FALSE**, and TD-S80-NEW-10's Component row cited the same non-existent path. From S40 until S81 this object lived **in the live database only** — exactly **ADR-025 D2 clause 4's "one DROP from unrecoverable"**, and the clearest instance of it the project has found.

**Five defects measured in the S40 body**, all recorded in the captured-baseline file's header: (1) no expiry filter → per-strike `max()` mixture across expiries; (2) no `ts` and an unbounded `max(ts)`, no recency floor; (3) **non-deterministic `max_pain` tie-break** (→ **TD-S81-NEW-6**); (4) the `strikes` CTE is a structural no-op; (5) `latest_ts` full-index-scanned the table (→ **TD-S81-NEW-17**, filed and resolved the same session).

**Fixed at S81: (1), (2) and (5).** The view now emits **12 columns** — `symbol, candidate_strike, total_pain, max_pain_strike, side, ts, expiry_date, dte, n_strikes, snapshot_age_min, stale_floor_min_used, is_fresh` — measured against the live object, not inferred. **(3) and (4) carried unchanged by instruction: one change, one reason.**

**Method worth keeping.** The baseline was captured with `pg_get_viewdef` **before** any change, so both S81 edits land as **reviewable diffs rather than assertions**; the inertness gate ran as a **single statement** so both bodies read the same transaction snapshot; and the output SELECT block was asserted **byte-identical in the generator, not eyeballed**, so the frozen Marketview is provably untouched.

**Cross-ref.** TD-S80-NEW-10 (closed S81, both halves) · **TD-S81-NEW-6** · **TD-S81-NEW-17** · ENH-123 (`v_gex_max_pain`, the correct reference) · ADR-021 · ADR-023 D1 · ADR-025 D2 clause 4.

### ENH-129 — depth-aware `eod_health_check`: seven per-symbol checks, a crontab-derived expected set, and the two standing S81 assertions (PROPOSED 2026-09-24, S82)

| Field | Detail |
|---|---|
| Status | **PROPOSED 2026-09-24 (S82).** Design only; no code written. Implements TD-S82-NEW-3, which is the register entry that costs the expected-set work TD-S82-NEW-1 and TD-S82-NEW-2 each decline to cost. |
| Filed | 2026-09-24 (Session 82) |
| Source | Operator S82 brief; TD-S82-NEW-3 |
| Priority Tier | 1 |
| Area | Observability / capture integrity |
| Blocked by | nothing |

**The finding that reframes the work: `scripts/eod_health_check.py` IS NOT SCHEDULED.** Measured S82 — no crontab line, no systemd unit, no timer, and no invocation anywhere in `deploy/` or `bin/`. It is **manual-only**. Worse, the file asserts its own schedule twice — the docstring at `:29` and the design note at `:127-129` both state *"this check runs 00:45 UTC"*, and that claimed runtime is the **stated justification** for `resolve_cron_log()`'s entire mtime-and-size design. The logic is correct; its premise is unfounded. This is **ADR-025 D2 clause 2** exactly: a computed verdict reaching an exit code that no consumer reads. **Until a scheduled consumer exists, every check below is documentation rather than verification** — so scheduling is part of this ENH, not a follow-up to it.

**What the current script already does, and does well.** Four PRIMARY tables with calibrated floors, per-table `tail_utc` truncation detection (TD-S72-NEW-10), and proportional per-symbol parity (TD-S71-NEW-15). Six COMPUTE tables per symbol with a parity gap. GEX view symbol coverage by exact server-side counts — with an inline record that the first attempt built a Python set from a 1000-row-capped page and reported SENSEX absent against 856,031 SENSEX rows. Reference freshness on `ts` never `created_at` (TD-S59-NEW-1), with an explicit NOT AUDITABLE state for back-dated runs over an upsert table. **None of this is replaced.** ENH-129 adds a depth dimension the script has no model of.

**Access path, MEASURED per relation rather than assumed.** The test is `has_table_privilege('merdian_ro', oid, 'SELECT')` AND (NOT `relrowsecurity` OR a SELECT/ALL policy admitting `merdian_ro` or PUBLIC). Result: **`option_chain_snapshots`, `options_flow_snapshots`, `market_spot_snapshots`, `index_futures_snapshots`, `equity_intraday_last` are RLS-off and readable; `gamma_metrics` and `gex_strike_snapshots` are RLS-ON but carry `merdian_ro_select … TO merdian_ro USING (true)` and are therefore FULLY readable — no row filtering.** So **all seven checks below run on `merdian_ro`; none needs service-role.** Three relations are **silently blind** (`script_execution_log`, `market_breadth_intraday`, `market_spot_session_markers` — RLS on, `anon`-only policies) and two are **loudly denied** (`system_config`, `dhan_auth_tokens` — no SELECT privilege at all, so a read raises rather than returning zero). **Distinguishing silent-zero from loud-denial is the point**; only the first can be mistaken for data loss.

**A withdrawn claim, recorded rather than quietly dropped.** An earlier S82 reading asserted `gamma_metrics` returning 8 rows to `merdian_ro` was a *partial* blind spot, generalising TD-S81-NEW-16's silent-zero finding. It is **WITHDRAWN**: the policy is `USING (true)`, so 8 is the complete count (4 cycles × 2 symbols) and no service-role comparison is needed. TD-S81-NEW-16's finding is real but is **not uniform across RLS tables**, and the per-relation test above is what separates the cases.

**The expected set — derived at check time, never hardcoded.** Parse `crontab -l` at run time; extract every `run_ingest.sh` line and the single shadow-runner line; expand both into UTC minute-stamps for the audited date; intersect with `core/trading_calendar_gate.py` per Rule 18 (never a weekday test). **Two classes are expected-absent and are CLASSIFIED, not reported as loss** — the runner tail (TD-S82-NEW-1: 15:25/15:30/15:35 IST) and the one-cycle selector lag (TD-S82-NEW-2). Anything else absent is **named with its timestamp**, never summed. A hardcoded cycle count, or a hardcoded 15:25–15:35 exclusion, would have read healthy before 2026-08-24 and silently wrong after — the ADR-021 shape.

**The seven per-symbol checks, each with the defect that produces exactly its FAIL.** **(1) Expiries and `run_id`s per cycle = 2/2** — `count(DISTINCT expiry_date)` and `count(DISTINCT run_id)` per `(symbol, ts)`; FAILs on a 1/1 cycle not classified by (2); defect: the W2 pass stopped running. **(2) Every 1/1 cycle classified `vendor-single-expiry` vs `extra-pass-failed`, FROM THE LOG** — the line is `S80 extra expiries captured=… failed=… rows=…` (`ingest_option_chain_local.py:585-588`), emitted once per **completed** cycle; FAILs on a non-empty `failed=`; defect: W2 vendor rejection, caught by the `except Exception` at `:582` so the run still exits 0. **The database cannot tell these apart** — both are one expiry, one `run_id`. Measured 2026-09-23: 169 such lines, exactly one non-empty. **(3) Dropped cycles against the expected set**, as above. **(4) Front expiry, tested self-referentially** — the expected value is `min(expiry_date)` over the chain **at the same `ts`**, computed per cycle, never stored or remembered; defect: the selector hands a derived writer W2's `run_id` (TD-S79-NEW-12 / `89ad2bb`), invisible to any single-expiry guard because each `run_id` is internally consistent. **(5) Fail-fast counts BY CLASS (401/500/502/429), not retry counts** — per TD-S81-NEW-14 the ENH-99 retry budget has never been exercised, so a retry-shaped counter cannot fail; measured 2026-09-23 `{502:2, 401:2, 500:2}`. **(6) Per-cycle row counts against the previous session** — FAILs on a chain that silently narrows while cycle count and freshness stay correct. **(7) `run_ingest.sh` END banner PRESENT per cycle — W1-only, and blind to W2 by construction** — `run_ingest.sh:4` is `set -eo pipefail` and the ingest call is `:17`, so a non-zero exit terminates before the END echo at `:19`: **an absent END is a real non-zero exit, not a lost log line.** Measured 2026-09-23: 87 STARTs per symbol against 85/84 ENDs, the five unmatched each carrying a fail-fast error in its own block. **It CANNOT fail on W2** — NIFTY 08:35 IST lost W2 to a 401 and printed `END … rc=0`. Checks (2) and (7) are complementary and **neither is sufficient alone**.

**A non-check recorded inside check (7), so it is not re-proposed.** The `rc=` **field** cannot fail: `run_ingest.sh:18` (`rc=$?`) is reachable only when `:17` exited 0, so it is a structural constant — measured 169 END banners on 2026-09-23, all `rc=0`. The banner's **presence** carries the signal; its rc **value** is CLAUDE.md Rule 0.

**Check (5) carries a TIME-BOUNDED exemption that must be removed when its cause is fixed.** A 401 inside the token-refresh cycle (03:05Z / 08:35 IST) classifies **EXPECTED under TD-S81-NEW-20**, because the refresh and the ingest collide in that minute; any 401 **outside** that cycle is FAIL. Both 401s on 2026-09-23 and both on 2026-09-18 fell at 08:35. **When the collision is fixed the exemption is deleted and any 401 at any time is FAIL again** — leaving it in place afterwards would convert check (5) into a check that cannot fail for the reason it names.

**Two standing checks owed from S81, and they CANNOT use `merdian_ro`.** **(8) The anon revoke (TD-S81-NEW-3)** — assert `relations_with_anon_non_select = 0` and that `system_config` and `dhan_auth_tokens` are unreadable by anon. This requires a probe **carrying the anon key**: neither `merdian_ro` nor service-role can answer it, and both would pass while a live broker token stayed readable through the public key. Both tables are RLS-**off**, so the GRANT alone is the boundary — there is no policy to filter. It fails the moment a new object comes up with the old grants, which is what S39's REVOKE-only remediation did not prevent for 42 sessions. **(9) The RLS control (TD-S81-NEW-16)** — every RLS-table read asserts a non-zero count or states that zero is expected, and the suite carries **one known-nonempty RLS table as a control**, asserted before any other RLS verdict is trusted; if the control reads zero the suite reports **reader defect** and refuses to report on data at all. Per the measurement above the control must be **per-relation**, since `gamma_metrics` is fully readable while `script_execution_log` is blind — a single global control would clear the former and hide the latter.

**Exit-code contract.** Current: `0` clean, `1` for **any** WARN or FAIL — a boundary WARN and a vanished symbol are indistinguishable to a caller. Proposed: **0** clean · **1** WARN · **2** FAIL · **3** reader defect (control failed, verdicts void). Class 3 is the state in which the suite must decline to speak.

**Cost.** TD-S82-NEW-3 estimated **~2–3 h** for the seven checks, the expected set, the two S81 checks and the control — **an estimate, not a measurement**. It did **not** cover scheduling, the alert path, or anon-key probe plumbing (a second credential this script has never held); those add an estimated **1–2 h**. Operator to confirm before the build is scheduled against it.

**Cross-ref.** **TD-S82-NEW-3** (the requirement) · **TD-S82-NEW-1** and **TD-S82-NEW-2** (the two expected-absent classes; DO NOT MERGE any of the three) · **TD-S81-NEW-3** (anon revoke, trusted not verified) · **TD-S81-NEW-14** (retry budget never exercised — why check 5 counts classes) · **TD-S81-NEW-16** (`merdian_ro` silent-zero — refined here, not merely cited) · **TD-S81-NEW-20** (the refresh/ingest collision behind check 5's exemption) · **TD-S79-NEW-12** / **`89ad2bb`** (front-expiry resolution — what check 4 tests) · **TD-S72-NEW-8/-9/-10** · **TD-S71-NEW-15** · **TD-S69-NEW-2** · **ADR-025 D2** · **ADR-021** · **CLAUDE.md Rule 0** and **Rule 18**.

### ENH-130 — L9 IV term structure: `v_iv_term_structure` (SHIPPED 2026-09-24, S83)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-09-24 (S83)** — `sql/2026-09-24_s83_v_iv_term_structure.sql` |
| Filed | 2026-09-25 (Session 83 doc-close) |
| Source | ADR-025 parity spec **L9**; ADR-025 D2 |
| Priority Tier | 1 |
| Area | Volatility / term structure |
| Blocked by | nothing built; **comparability** to the parity target is blocked on capture depth |

**What it ships.** One row per (symbol, leg) at the latest `option_chain_snapshots` ts: ATM IV for each listed expiry, the spread of each leg against the front, the forward volatility implied between adjacent legs, and the term slope. 17 columns, grain (symbol, leg). COMMENT length **4922**, md5 `a8fa5b05a873b7ea697e4eba27ae8864`.

**Three deliberate deviations, each recorded in the COMMENT rather than absorbed.** (1) **Zero maps to NULL** — the house writer guards `None` but not zero, so an iv of 0 is averaged in there as a real volatility; here the leg abstains. (2) **T = dte/365 is a stated convention, not a model** — quoting the COMMENT, *"The house file carries no T at all (grep for 365, 252 and sqrt returns only an unrelated 252-row history window) and its dte at :690 is anchored on datetime.now()"*; this view anchors on `ts`. (3) **The back leg is W2, not the furthest listed expiry** — an **ADR-025 D3 deviation, PENDING OPERATOR DECISION**, because capture stage 1 holds W1+W2 only, so `term_slope` is a short-end slope and is **not** comparable to the parity target's figure.

**Measured at build, and each number shaped the design.** **341 cycles, 169,396 NIFTY / 128,156 SENSEX rows**, exactly one `run_id` per (ts, expiry) on all **679 pairs**. **Three cycles carried one expiry, not two** — the single-leg path fires roughly once per hundred cycles and yields one row with `term_slope` NULL, with **no fallback to an earlier ts**. CE minus PE at ATM is negative on all four symbol-leg pairs (median −0.589 to −2.502 vol points), so averaging the two sides is not a neutral operation and `parity_gap` is published as the quality column. Forward variance was negative in **0 of 336** paired cycles and is never clamped. The term structure was **inverted on 93.5 % of NIFTY and 97.6 % of SENSEX cycles**, in every dte bucket present — the normal state of this two-session window, not an event, and deliberately not filed as a finding about the market.

**Cross-ref.** **ADR-025** D2/D3 · **ENH-132** (L10, same feed, same zero-means-absent deviation) · **TD-S83-NEW-2** (the house writer's zero guard and wall-clock dte) · **TD-S83-NEW-3** (the single-expiry cycles).

---

### ENH-131 — L3 repriced zero-gamma level: `v_gex_repriced_flip` (SHIPPED 2026-09-25, S83)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-09-25 (S83)** — `sql/2026-09-25_s83_v_gex_repriced_flip.sql` |
| Filed | 2026-09-25 (Session 83 doc-close) |
| Source | ADR-025 parity spec **L3**; ADR-025 **Amendment B7** |
| Priority Tier | 1 |
| Area | Positioning / gamma |
| Blocked by | nothing |

**What it ships.** One row per symbol at the latest cycle. The front-expiry chain is repriced strike by strike with Black-Scholes gamma from each strike's own implied volatility, swept over 201 points spanning ±10 % of spot in 0.1 % steps, and the sign change of TotalGEX nearest spot is published as `flip`. 18 columns, grain (symbol). COMMENT length **6997**, md5 `d12ef107140ca423c83e0275ced58b7a`. EXPLAIN **122.9 ms**, no Seq Scan.

**It is independent of `gamma_metrics.flip_level` and neither reads nor writes it** (ADR-025 B7). The existing scalar is **not one construction** — per **TD-S79-NEW-17** that column pools several, emitted by different paths under one name — which is a further reason the two numbers are not reconcilable by inspection. They share no code, no column and no input, they may disagree, and nothing here reconciles or overwrites them.

**The gate record is part of what the column means, and three of five gates failed.** **Gate 1 PASSED** — each strike's stored `gex_cr` was rebuilt from `gamma_call`, `gamma_put`, `oi_call`, `oi_put` and spot using `signed_gamma_exposure()` verbatim, matching to a max per-strike absolute difference of **1.1e-10 Cr** and a relative difference of at most **6.5e-15**. **Gate 2 FAILED and was mis-specified** — it compared the repriced net against the stored net at 1 % and missed by 19.3 / 19.7 %, but net divided by gross measures **0.0095 to 0.341** across arms, so it amplified a 2–4 % *gross* error into a 19 % *net* error and scored the cancellation rather than the model. **Gate 3 FAILED on 1 of 3 arms**, r-driven on every arm, and its second clause was mis-specified. **Gate 4 FAILED on 1 of 4 arms**: its r band, `{r_fut − 0.01, r_fut, r_fut + 0.01}`, is **~19× narrower** than the measured cross-arm dispersion of single-cycle carry, so passing it measured the band width rather than a pinned r. **Gate 5 PASSED 5 of 5**, pre-registered, including three out-of-sample arms.

**r is the session-median futures carry, with no look-ahead**, over 09:20 IST through the snapshot ts, requiring ≥6 rows or the row reports `UNMEASURABLE_R` with a NULL flip. Single-cycle carry measured **0.0203 to 0.2087** across the five gate arms against a session median of **0.0368 to 0.0584** — an **8.7-fold** reduction in dispersion, which is the whole reason the median is used. **dte 0 is SKIPPED_EXPIRY, never floored**, per S62.

**Caveats kept in the COMMENT rather than dropped.** Gross fidelity measured 3.4 / 10.9 / 4.7 %, **failing its 5 % threshold on the SENSEX 1-dte arm** — a stable crossing is not a reproduced curve. One far-tail crossing at 9.4 % of spot (~17σ) appeared and vanished with the T convention; `n_cross_full_grid` publishes that count so the instability stays visible.

**Cross-ref.** **ADR-025** B7 · **ADR-021** (run scoping) · **ADR-023 D1** (fail to absent) · **S62** (0-DTE unreconstructible) · **TD-S79-NEW-16** · **TD-S79-NEW-17**.

---

### ENH-132 — L10 IV surface: `v_iv_surface` (SHIPPED 2026-09-25, S83)

| Field | Detail |
|---|---|
| Status | **SHIPPED 2026-09-25 (S83)** — `sql/2026-09-25_s83_v_iv_surface.sql` |
| Filed | 2026-09-25 (Session 83 doc-close) |
| Source | ADR-025 parity spec **L10**; ADR-025 D2 |
| Priority Tier | 1 |
| Area | Volatility / surface |
| Blocked by | nothing built; **depth** to the parity target is blocked on capture depth |

**What it ships.** A strike × expiry mesh of implied volatility at the latest cycle per symbol, with a companion skew per leg. 21 columns, grain (symbol, ts, expiry_date, strike). **No fitting, no interpolation, no moneyness cut.** COMMENT length **4709**, md5 `adff5d5a7ab68f79c74ec36b052ea93d`. EXPLAIN **28.1 ms**, no Seq Scan.

**The OTM convention was adopted on measurement, not preference.** `iv` is the OTM side — the put below spot, the call above. Inside ±2 % the CE−PE disagreement is negligible (medians −0.064, −0.079, −0.065 vol points on the NIFTY front leg), so averaging would be harmless there. Outside it is not: the SENSEX front leg's −5..−2 % bucket reads a median **average** of **369.99** vol points where the OTM side reads **40.30** on the same strikes. **789 of 876** mesh rows carry a quoted OTM side, which is **exactly** the number carrying any quote at all, so there is no strike where averaging recovers a value the OTM convention loses.

**Zero means absent.** `iv IS NULL` occurs on **0 of 1,752** legs while `iv = 0` occurs on **20 to 134 legs per side per leg**. Every read is `NULLIF(iv, 0)` and `quote_state` reports OTM_QUOTED or OTM_ABSENT per row.

**All 20 worst outliers by iv/ATM sit on the ITM side**, so the convention excludes every one; 14 of 20 carry `oi = 0`, and the exception with real open interest is the SENSEX back leg at 72100–72400 CE, 1.6–2.0 % ITM, iv 110–117 against an ATM of 13.1 on 48.7 M OI. Wings run **33 to 89 %** absent; the three central buckets are clean on **two of four** legs, both NIFTY.

**`leg_skew_98` is per leg and NOT comparable across expiries** — a fixed 2 %-below-ATM strike sits at a different point on the smile at each tenor. This is written into the COMMENT because an S83 pre-check applied one level threshold across tenors and was **withdrawn as mis-specified rather than loosened**; the strike anchor itself was separately cleared, landing within 0.013 % of the −2.000 % target over 170 cycles with 0 cycles more than 0.25 % off.

**A performance defect found at validation, not in review.** The first EXPLAIN measured **2,715 ms**: single-reference CTEs were inlined, so the k98 ranking CTE was evaluated **once per output row** (loops=876) and the header CTE was re-scanned **767,376** times. Fixed by marking `px`, `hdr`, `k98r` and `legmeta` `AS MATERIALIZED` → **28.1 ms**, k98r loops=1, with **V1–V5 outputs byte-identical before and after** to prove the change inert.

**Cross-ref.** **ADR-025** D2 · **ADR-021** · **ENH-130** (same feed, same deviations) · **TD-S83-NEW-2/-4/-5**.

---

### ENH-133 — Per-run layer history table (PROPOSED 2026-10-01, S88)

**Why.** **11 of 12 per-cycle parity views return exactly ONE distinct `ts`** (`capture_s88.md` §5.1, `scratch/s88_move/part5_depth.out`). Only `v_gex_net_gamma_river` has history, 30 days. So no base-rate question can be asked of the layers as shipped; every historical read must either re-derive from base tables or parameterise the view body.

**Scope if approved.** One row per (run_id, symbol, expiry_date) carrying each layer's scalars, written by the existing compute chain. Not a backfill proposal — the window before the first write is unrecoverable except through ENH-134.

**ORDERING NOTE, load-bearing.** ENH-133 and ENH-134 are **alternatives for the same gap, not a sequence.** A history table makes as-of functions unnecessary for new data but not for the existing window; as-of functions need no migration but re-derive on every read. **The choice is an operator decision and neither should be started before it.**
**SUPERSEDED 2026-10-03 (D-3, `rulings_s89.md`):** ruled COMPLEMENTS, not alternatives — ENH-133 is pulled into parity scope ahead of §H phase 2 (not yet started — schema ADR owed before DDL); ENH-134 covers the stored window. See the D-3 note below.

**ADR-030 FILED S89 (2026-10-04), ACCEPTED at the close — the schema ADR this entry owed.** It is deliberately SHORT and POINTS at `ENH-133_schema_spec_S89.md` rather than restating the schema; its own two decisions are **D1** (adopt a per-cycle layer-history persistence pattern — one row per `(symbol, expiry_date, ts)`, both legs, `run_id` stored not keyed, timestamp key so a 1-minute pass needs no renumbering, **write-and-flag** so a frozen session is flagged rather than absent) and **D2** (**outside `pg_cron` jobid 19, keep indefinitely**, ratifying spec §4 rather than setting a new value). **The DDL applies Mon 2026-10-05 ≥ 16:00 IST against ADR-030.** **RULED 2026-10-03 (D-3, `rulings_s89.md`): pulled into parity scope ahead of §H phase 2; ENH-133/134 are COMPLEMENTS not alternatives; table sits outside jobid 19 targets with its own retention; schema ADR owed before DDL.**

### ENH-134 — As-of functions for the latest-only views (PROPOSED 2026-10-01, S88)

**Why.** S88 proved a one-line parameterisation works on all six bodies — `AND <alias>.ts <= :'AS_OF'::timestamptz` inside the `latest` CTE lateral, diff **1 added / 0 removed** per body, parity **byte-identical** at each view's own ts, control **live** at an earlier AS_OF, returned `ts` compared **by column name** (§5.2, `part5_parityC.out`). Today it exists only as `scratch/s88_move/c/*__ASOF.sql`, which is not a deliverable.

**Acceptance test, already written.** The three computed conditions above. **A parity test at the view own ts is NOT sufficient on its own** — it cannot detect a `now()`-dependence, so the wall-clock scan is part of the gate (D.44.2).

**See the ordering note in ENH-133.**

**RULED 2026-10-03 (D-3, `rulings_s89.md`): complement to ENH-133 — as-of functions for the already-stored window; `part5_parityC.out` is the test.**

### ENH-135 — A dte-0 mode for L3 and L10 (PROPOSED 2026-10-01, S88)

**Why.** On an expiry-day cohort L3's `flip` and L10's `leg_skew_98` are NULL on **all 90 cells** measured (§5.3). **This is a decision to revisit a decision, not a bug fix, and must not be filed as one:** L3's refusal is S62-sourced (`.claude/rules/sql-views.md:20` — 0-DTE flat-vol gamma is numerically unreconstructible), and the per-view behaviour is already documented at `MERDIAN_System_Map.md:1963-1976`.

**L10 already does most of what this would ask.** It skips **partially** — `ce_iv` and `pe_iv` are KEPT so the degradation stays inspectable (D.44.10). The cheapest honest version of this candidate is therefore to publish the raw sides plus an explicit interpretation warning, **changing nothing that is withheld for a numerical reason**.

### ENH-136 — `sql_guard.sh` (PROPOSED 2026-10-01, S88)

**Why.** Four pre-flight checks, each of which caught something real this session: the **write-verb scan**; **quote-pair balance**, which guards `roq.sh`'s own string-stripping; the **wall-clock-function scan**, the only thing that makes an as-of parity test meaningful; and a **day-bound check on correlated laterals**, which took a plan from **cost=6,972,256 to 757,332** and removed a `Seq Scan` (§5.2). All four were run by hand, every time.

### ENH-137 — `sql-reviewer` subagent, SHADOW ONLY (PROPOSED 2026-10-01, S88)

**Why.** Two defects this session were caught by the operator, not by me, and both are mechanically detectable: a column referenced **by position** (`fut_cell` read as 19 when it is 18), and an **IST wall-clock string cast to `timestamptz` in a UTC session**, which would have pinned every bucket to the same run of the day and looked plausible (D.44.4).

**Per ADR-029 this is a shadow candidate.** Nothing gears down to it, it does no real work, and it stays shadow until a measured pass rate exists. **TC1 v1's shadow failed 6/10 against a 10/10 bar**, which is the standing reason not to route work to a new agent on expectation.

### ENH-138 — Move-forensics skill (PROPOSED 2026-10-01, S88)

**Why.** The S88 scaffolding — cohort from `trading_calendar`, bucket grid, as-of layer read, leave-one-out scoring against a stated chance line — took most of the session; the measurement itself took minutes.

**Stated plainly: it packages a method that returned a NEGATIVE result** (§5.6). Its value is making the next question cheap, not the answer it produced. **Any version must carry the two confound exclusions as defaults** — price levels are not comparable across days at different index levels, and a window re-anchored to spot cannot be differenced across time — or it will reproduce the first pass's errors.


### ENH-139 — `v_gex_strike_terrain`, the read surface for the optional 3D view (LIVE 2026-10-09, S92)

**Why.** The operator's 3D experiment (`meridian-connect` branch `lab-3d`, `78fb26e`) drew its γ terrain
and pain bowl from **~29 raw reads per load** — `trading_calendar` plus two `gex_strike_snapshots`
queries per session — chose the "settled" run in the browser (last run ≤ 15:30 IST) and **recomputed
max pain in the browser**. Ruling S92-G removed that shape from L13 (one rule, one implementation, in
the database); ruling **S92-J** publishes the 3D view as optional on the same terms, and this view is
the implementation.

**What it is.** Grain (symbol, session_date, strike). The 14 newest sessions holding a GEX run and
not explicitly closed; per session the **settled run = last run ≤ 15:15 IST** (ENH-126's river rule —
the lab's 15:30 would have threaded the auction-frozen spot into every slice); front expiry; strikes
within ±6 % of session 1's spot. `gex_cr` is **NULL where the run has no gamma** (SENSEX lacks it on
~30 % of strikes, ADR-024 §A3). `writer_pain` is ENH-123's formula, computed by **running sums**
instead of ENH-123's O(n²) self-join — algebraically identical, exact in `numeric`; the self-join form
measured **3.5 s** on the fixture, the running-sum form **90 ms**, and equality with a brute-force sum
held on all 2,254 rows. `is_max_pain` is the argmin over all of the run's candidates (ties → lower
strike), checked against `gex_pin_maxpain_history`, an independently written store: **28 / 28**.

**Privileges.** `REVOKE ALL … FROM anon, authenticated`, then `GRANT SELECT` to anon and `merdian_ro`
— it does **not** repeat TD-S92-NEW-4.

**Not a parity layer** (ADR-025 D5) and display-only (S37). **Status: APPLIED and VERIFIED 2026-10-09** (14 sessions per symbol; pain curve equal to ENH-123 strike for strike on the same run; a first cut ranked a holiday date with only a 15:40 run and showed 13 — fixed the same morning, TD-S92-NEW-5). **Earlier fixture claim corrected:** the "28 / 28 against `gex_pin_maxpain_history`" was true only on the synthetic fixture; live, that table is an S80 one-time backfill ending 2026-09-18 and matches none of the 14 sessions, so the live check is against ENH-123 instead. Applied
and verified by Section 4 of its own file. **LIVE 2026-10-09 ~11:20 IST** at Marketview `/board/3d`
(`meridian-connect` `417e966`): `mv_lovable_guard_lab3d.sh 1deeb87` PASS, three.js absent from the
2D entry chunk, ACL fingerprint identical before and after, and `/staging/` read against this view —
sessions, peak |γ| (5,802,384 / 6,344,113), expiry days, NULL holes (28 / 75), max pain (22500 /
72400 on the 10:55 run) — all equal.

### ENH-140 — `v_dex_standing_book`, the DEX standing book (LIVE 2026-10-10, S94)

**Roadmap** §2.1 **P6** of the S92-I post-parity priority track ("DEX standing book plus
zero-Δ strike, on the board"). **Ruling basis** S92-I; S94-G released it from the S94-A hold;
S94-H (S\* as its own view) and S94-I (vendor delta) settled its two owed questions; S92-G /
S92-J for the one-rule / one-implementation constraint. **Not a parity layer** — ADR-025
closed at Amendment D; this adds no layer and amends no disposition. Display-only (S37
GEX-as-context-not-gate). Spliced from `docs/research/s93_priority/p6/ENH-140_draft.md`,
which this entry supersedes; the id was checked free there against highest ENH-139.

**What it is.** Per strike, the delta exposure standing in the open interest:
`call_dex_cr`, `put_dex_cr`, `net_dex_cr` from `option_chain_snapshots` as
`delta × oi × spot / 1e7` — ₹ crore on the same convention as `gex_cr`, with **one** power
of spot where GEX uses two. Grain `(symbol, expiry_date, strike)`. The session is decided in
the view: up to 5 dates back from the newest chain run, a date with no explicit
`is_open = false` row **and** a moving tape (`count(DISTINCT spot) > 1` on
`market_spot_snapshots` to 15:15 IST). Per leg, the **settled** run (last run at or before
15:15 IST — the ENH-126 river rule, ADR-022). Both legs, `leg_n` ranks them; consumers filter
`leg_n = 1`. Per-leg totals and the un-deltaed OI are **columns**, so no client recomputes
anything (S92-G). The leg totals are the **measured part** of the leg, not a complete total:
`leg_gap_oi_qty` is the OI they do not cover, and the pair is read together (S94-I). **No
running cumulative.**

**STATUS: LIVE 2026-10-10 (S94).** Applied in the SQL editor, Sections 1→3, **in two
executions**: the first landed Section 1 only — `COMMENT` NULL, ACL at Supabase's defaults
(`anon=rm`, `authenticated=rm`, no `merdian_ro`) — and 4a passed anyway because the default
grant already gives anon SELECT. It was found at 4b, when `merdian_ro` was refused the view.
Sections 2–3 were re-run in one batch ending in a verification `SELECT`, which returned
`comment_len 7807`, md5 `a560c0dbfbbd33965afeaf3006dae3d3` (computed from the file before
the apply) and `relacl {postgres, service_role, anon=r, merdian_ro=r}`. TD-S94-NEW-3.

**Section 4, run 2026-10-10 on the 2026-10-09 session (settled 15:10:07 IST, both symbols):**

- **4a** as anon in one execution: NIFTY 474 rows, SENSEX 388, one session, two legs,
  0 duplicates, 0 off-day rows. (The file's expected "400–480 **per leg**" is per
  **symbol**; corrected in the file comment at the S94 close.)
- **4b** warm 112.6 ms (shared hits only), no seq scan on `option_chain_snapshots`, legs
  lateral `loops=2`, settled `Limit` and `px` seek `loops=4` at 431 rows. The cold figure
  stands from 10-09 (1,322.7 / 1,445.0 / 1,934.3 ms, 1.55× under anon's 3 s ceiling). The
  largest node is the legs lateral's DISTINCT-expiry scan, **68,770 index entries per symbol
  (36 ms)** — the part that grows with the chain.
- **4c** independent in-SQL recompute: diff **0** on all four legs, strike mismatch 0, sign
  counts 0. Addendum (not in the file): view strikes = chain strikes on every leg, and 43–113
  strictly negative put / 49–93 strictly positive call strikes per leg, so the sign counts are
  not vacuous.
- **4d** `n_zero_where_gap_c/_p` = 0 on all legs, with 25 / 12 / 9 / 8 gap strikes (not
  vacuous). Its limit, recorded: both CASEs read one gap flag, so a wrong gap **predicate**
  passes 4c and 4d alike; only 4i's Python tests that rule independently.
- **4f** chain distinct spot 75 / 76 on 10-09; control on the frozen 2026-10-02 reads 1 / 1,
  so the check separates a frozen day from a live one.
- **4g** `7807` / `a560c0db…`. **4h** `anon=r`, `merdian_ro=r`, no `authenticated`,
  `security_invoker=false`. Both had already **failed** on the first, partial apply.
- **4i** `tests/test_dex_recompute.py --compare` on live exports (view `e90faa87…`, chain
  `a3277f7b…`, 4 run_ids each): PASS on **862** strikes, max abs diff **3.638e-12 Cr**.

**Measured at design time** (probes in `docs/research/s93_priority/p6/P6_dex_design_note.md`):
`oi` is a quantity (100 % divisibility at 20 / 65, ADR-014 §2.3's S75 correction); `gex_cr`
reconstructed from the chain to 1.17e-9 Cr; PE delta stored negative, so **no** explicit PE
flip; `delta = 0` with `iv = 0` is a vendor gap (ITM-concentrated, put-asymmetric by units),
published NULL; `run_id` is per `(symbol, ts, expiry_date)`; the leg-discovery CTE as a plain
join measured 8,095 ms and as `CROSS JOIN LATERAL` 61 ms (ADR-021 shape).

**Two things this view deliberately does NOT carry.**

1. **No dealer column.** ADR-014 §2.3 reads positive `gex_cr` as calls dealer-long, puts
   dealer-short; ADR-015's gloss says the inverse on both legs (owed ruling). The two
   readings give dealer delta `= call_dex_cr − put_dex_cr` or `= −net_dex_cr`; they differ
   in sign whenever `net_dex_cr > 0`. **On 2026-10-09 that happened on two of four legs**
   (NIFTY 10-19 `leg_net_dex_cr` +2,052.06 Cr, SENSEX 10-22 +129.90 Cr), where the 10-08
   design measurement had seen none. **P2 returned REGIME-DEPENDENT** (`2dbf8a4`), so every
   surface reads *"open-interest delta; dealer side regime-dependent (P2)"* (S94-G).
2. **No zero-Δ column.** Both briefed candidates measured degenerate. **S\***, the re-priced
   zero-Δ level on the ENH-131 code path with gamma replaced by delta, ships as **its own view
   `v_dex_repriced_zero` after this one**, with L3's gate record **re-run** for the delta
   curve (S94-H).

**Limits on how far the numbers may be read.** Put–call delta parity fails in the vendor
data (`Δ_CE − Δ_PE` mean 0.816–0.882 against ≈1); the parity gate is recorded as
mis-specified and dropped (S83). `|net| ÷ gross` 9.2–23.7 %. **The magnitude is indicative,
not measured; no gate is built on it.** The book reads the **vendor** delta (S94-I); a
Black–Scholes delta may return once S\* builds the repricer.

**Access** (ADR-031 D6): `security_invoker = false`; `REVOKE ALL … FROM anon, authenticated`
then `GRANT SELECT` to `anon` and `merdian_ro` — verified live by 4h. The base table's own
`anon = rm` is neither widened nor relied on.

**Artefacts.** `sql/2026-10-09_s93_v_dex_standing_book.sql` · the design note ·
`tests/test_dex_recompute.py` (`run_offline.sh` step 11/11). Live exports used by 4i stay
local (`.gitignore:43`, TD-S93-NEW-2), pinned by sha256 above.

**Carries:** the **board read** — one Lovable pass under the S92 guard showing DEX with the
P2 caveat and the leg total beside its gap quantity, verified on `/staging/` (roadmap P6);
S\* (S94-H); P7, held until P6 is live (S94-G) — the roadmap's P6 row reads view LIVE,
board read owed; the ADR-015 gloss ruling.
A **Resolved** mirror block is added when the board reads it (registers.md rule 23).

### ENH-140 — RESOLVED mirror: the board read (S95, 2026-10-11)

The DEX standing book is on the Marketview Flows tab: a bordered DEX group with Net DEX full
width and Call / Put DEX in two columns, each total beside its `leg_gap_oi_qty`, the phrase
*"open-interest delta; dealer side regime-dependent (P2)"*, and on dte 0 the note that greek gaps
can flip a total's sign (S94-I). `meridian-connect` `d1912d2` (round 1 rendered nothing,
§D.49.1) → **`392256a` LIVE**; S\* added in `858cb46`. Read on `/staging/` and live against SQL
on both symbols. Prompt and record: `docs/lovable_prompts/s95/`. Roadmap P6 → DONE.

### ENH-141 — `v_dex_repriced_zero`, S\* the re-priced zero-Δ level (LIVE 2026-10-11, S95)

**Roadmap** §2.1 **P6**, ruling **S94-H** (S\* ships as its own view; L3's gate record re-run
for the delta curve, not inherited). Not a parity layer; display-only (S37). **What it is:** the
spot level at which the front book's open interest, each leg re-priced with Black–Scholes at its
own iv (sticky strike), carries zero net delta. **ENH-131 (`v_gex_repriced_flip`) with exactly two
changes:** Φ(d1) / Φ(d1) − 1 in place of γ, and one power of S with no PE flip. Unique by
construction (Σ Δ·OI strictly increasing), always a neg→pos crossing. Grain `(symbol)`, latest
chain cycle; dte 0 refused (`SKIPPED_EXPIRY`). **Gate record** (pre-registration
`docs/research/s95_priority/sstar/sstar_prereg_2026-10-11.md`, `7bfafb49`, commit `90c8c50`,
before the first export; result `sstar_result_2026-10-11.md`): G1 PASS on 11 arms; G3, G4, G5 PASS
on 7 of 10 scorable arms; G5's widest spread **0.239 σ₁d (95 % of tolerance) on 1-dte SENSEX**;
mutants M1–M5 caught; three NIFTY L3 arms unscorable (no September `trading_calendar` rows,
TD-S95-NEW-2). All of it is in the view COMMENT (3,897 chars). **Artefacts:**
`sql/2026-10-11_s95_v_dex_repriced_zero.sql` (`7566e8c`; Section 1 byte-identical to the gated
body). **Access:** `REVOKE ALL … FROM anon, authenticated; GRANT SELECT … TO anon, merdian_ro`.
**Consumer:** Marketview Flows tab, tile *"Zero-Δ level · S\*"* and a dotted `S* (ZERO-Δ)` ladder
rule when a DEX tile is selected (`858cb46`). **Caveat carried on the board:** it can disagree in
sign with the vendor-delta Net DEX tile (2 of 7 gate days).

### ENH-142 — `v_oi_since_preopen`, open interest since the pre-open row (LIVE 2026-10-11, S95)

**Roadmap** §2.1 **P5** (PPC-1, parked S89, released S94-G), ruling **S95-B**. Not a parity
layer; display-only. **L13 (`v_oi_rotation_since_open`, ENH-127) with exactly one change, the
anchor:** the first snapshot of the session date in the front expiry, refused if stamped at or
after 09:15 IST. Grain `(symbol, expiry_date, strike)`, CE and PE side by side, per-side presence,
NULL never 0. **Why that anchor** (measured, `docs/research/s95_priority/p5/P5_preopen_baseline_note_2026-10-11.md`):
on NIFTY it equals the previous 15:40 close on every leg (26/26 changeovers); on SENSEX BSE revises
23–41 % of legs overnight, which the anchor keeps out of the day's flow; it reads only the session's
own rows, so a closed day with rows cannot become the baseline. Anchor seek 0.18 ms against
25,117 ms for `v_oi_prev_close_snapshots`. **Verified:** Section 4 PASS — plan all index seeks
(18.4 ms); independent recompute 0 / 0 on 239 + 198 rows; 7 invariants 0; anchor vs previous close
NIFTY 472 / 0 / 0 and SENSEX 390 / 102 / max 8,420, the values measured before the view existed;
anon path in the S84 form. **Artefacts:** `sql/2026-10-11_s95_v_oi_since_preopen.sql`
(`21d3142`, Section 4b corrected `47989ed`). **Consumer:** none yet — P7 (the flow leg).

### ENH-143 — `v_dex_flow_vs_book`, DEX flow since the pre-open beside the book (LIVE 2026-10-11/12, S96)

**Roadmap** §2.1 **P7a**, rulings **S96-A** (design D1–D7), **S96-C** (bricks; pre-open value from the database),
**S96-D** (untraded-leg guard), **S96-E** (badge columns). Not a parity layer; display-only. **Two live views joined, no
rule re-implemented:** `v_dex_standing_book` (ENH-140) supplies the session, front leg, settled run, OI, delta and
spot; `v_oi_since_preopen` (ENH-142) supplies the anchor. flow = delta(settled) × (OI(settled) − OI(anchor)) × spot / 1e7,
one clock (the settled run); identity book − flow = delta × OI(anchor) × spot / 1e7. **Join guard:** rows only when the
book's session date and front expiry equal P5's, else none. `flow_window` PRE_OPEN / SESSION. **Guard (S96-D):** `leg_s2_gross_cr`,
`leg_s2_gross_share`, `untraded_guard` (S2 share ≥ 2 %). **Badge (S96-E):** `leg_book_net_p_cr`, `leg_flow_net_p_cr` (parity
put delta), `flow_book_badge` SAME / OPPOSITE / ABSTAIN with `flow_book_abstain_code` (PRE_OPEN, UNTRADED, ZERO_NET,
DELTA_SET, first match), built after M-P7 scored BUILD (`7faa9fb`). **Verified:** checks 4a–4i in the DDL file, including
4h (independent recompute from the chain) and 4i (the M-P7 scorer's own `state()` on the same cycle). **Artefacts:**
`sql/2026-10-11_s96_v_dex_flow_vs_book.sql`; `docs/research/s96_priority/p7/`, `docs/research/s96_priority/guard/`.
**Consumer:** Marketview Flows tab DEX tiles and ladder (bricks `62f5c55`; badge `c81b700`).

### ENH-144 — `v_delta_drift_flow_vs_book`, ∂Δ/∂σ and ∂Δ/∂t flow beside the L7/L8 book (LIVE 2026-10-12, S96)

**Roadmap** §2.1 **P7b**, rulings **S96-F** (per-leg base) and **S96-G** (this view). Reads `v_gex_greeks_l2_leg` (the
L7/L8 per-leg base, S96-F — ENH-98 maintenance, the strike view re-pointed at it bit-for-bit, C5) once, and
`v_oi_since_preopen` (ENH-142). The Δ pair only; the γ pair carries no flow (its net is a cancellation residue). Priced on
`priceable`, so a leg closed to zero OI carries removal flow; non-zero ΔOI on an unpriced side → `gap_d_oi_qty`; no anchor →
`no_anchor_oi_qty`; dte-0 front → SKIPPED_EXPIRY. **Verified (live, 10-09):** K1 identity to 1.4e-13; K2 leg book =
`v_gex_greeks_l2_net` front-leg net to 3.6e-12 (the board's own L7/L8 tile figures); K3 ΔOI and gap recomputed
independently, 0 mismatches; K5 anon; K6 295 / 327 ms. **Artefacts:** `sql/2026-10-12_s96_v_delta_drift_flow_vs_book.sql`,
`sql/2026-10-12_s96_v_gex_greeks_l2_leg.sql`, `docs/research/s96_priority/p7/p7b/`. **Consumer:** the two Δ sensitivity
tiles (bricks, each on its own scale, `804d684`).

### ENH-145 — P3b per-cycle invariant sidecar (BUILT, APPLY OWED, S96)

**Roadmap** §2.1 **P3b** (= R2.2 + R2.3 live), ruling **S96-H** (H1–H8). Table `public.p3b_invariant_checks` (one row
per symbol, expiry, run, check; sweep rows as the heartbeat) and `public.p3b_sweep(p_now, p_window, p_min_age)`
(SECURITY DEFINER, `SET enable_nestloop = off` scoped to it) under `pg_cron` job `p3b_invariants`, `*/5 3-10 * * 1-5`
UTC. Checks and tolerances are P3a's (I1 Σgex = net_gex, I2 per-strike recompute from the chain, I3 OI sums, I4
top-1 share asserted; I5 flip bracket, I6 put-call parity descriptive), re-implemented in SQL — a third
implementation beside the writer and P3a. RLS on, `merdian_ro` reads, nobody else. Off switch
`cron.unschedule('p3b_invariants')`. Shadow only, no consumer. **Verified before apply:** fixture (six golden days)
equal to P3a on every check and day, 24/24 mutants, five state cases; real volume (10-09, 154 runs, read body through
`roq.sh`) 1,902 ms, I1–I4 n_fail 0; DDL dry-run on a uuid fixture copy. **Artefacts:**
`sql/2026-10-12_s96_p3b_invariant_checks.sql`, `docs/research/s96_priority/p3b/`.

### ENH-145 — RESOLVED mirror: applied and read (S97, 2026-10-12 → 10-19)

Applied by the operator in the SQL editor after the 2026-10-12 close. **Section A:** the A-V verification row exact
(17:36 IST). **Section B** (rolled back): exact on T4c's real window, 09:00–15:30 IST — 154 runs, 12 rows including I6;
the stated 8-hour window found 166 runs, so the expected rows had carried the wrong window (§D.51.1); run as a `DO` block
ending in `RAISE EXCEPTION` with the numbers, because the editor shows only the last statement (§D.51.2). **Cron:**
`p3b_invariants` swept 96 times a day 2026-10-13 → 10-19, 0 `SWEEP_ERROR`, 162–166 runs checked a day, **0 check FAIL**;
on 10-20 (holiday) and 10-21 (no data) only heartbeat rows, 0 runs — `pg_cron` is calendar-blind (§D.51.7). ACL
fingerprint moved by the table, sequence, function and policy and was re-baselined (`docs/lovable_prompts/s92/README.md`,
S97 record). Roadmap P3b → DONE, P3 → DONE. Rulings `docs/research/s92_parity/rulings_s97.md`.

*Part 4 (Session 80) — 2026-09-22. Two enhancements shipped, both L19 extensions rather than parity
layers, both unrendered. **Enhancement Register TRIGGERED** for a second consecutive session after
nine non-triggers ending at S79.*

*Part 4 (Session 81) — 2026-09-23. **Four entries: ENH-125, ENH-126, ENH-127 shipped; ENH-128 registered retroactively for an object live since S40 with no entry and no committed DDL.** ENH-98 moves **PROPOSED → IN BUILD** on an operator decision — the deferral's own condition (a Phase-1 consumer for vanna/charm) is met by Hedgewall parity L7/L8 — **with the build gate explicitly NOT met**: the go/no-go measurement was inconclusive on a self-contaminated sample and is recorded with its re-run conditions rather than rounded into a pass. **Enhancement Register TRIGGERED — third consecutive session.** All three shipped views sit at ADR-025 D2 clauses 1/2/4 with **clause 3 PENDING BY DECISION under Amendment B**, which is a deliberate hold and must not be read as a lapse. **Part 1's ID count was stale at 86 against a measured 108 before this pass** and is now derived rather than carried.*

*Part 4 (Session 83) — 2026-09-25. **Three entries, all shipped: ENH-130 (L9 IV term structure), ENH-131 (L3 repriced zero-gamma level), ENH-132 (L10 IV surface)** — and production Python was **unchanged** throughout. **Enhancement Register TRIGGERED — fifth consecutive session**, counted from this register's footers plus CLAUDE.md: S80 second, S81 third, S82 fourth. **This register carries no Part 4 footer for Session 82** — ENH-129 was filed there with a Part 1 row and a Part 4 entry but no closing paragraph — so the S82 count is taken from CLAUDE.md's close, and that gap is recorded here rather than silently continued. All three sit at ADR-025 D2 clauses 1/2/4 with **clause 3 PENDING BY DECISION under Amendment B1**, a deliberate hold that must not be read as a lapse; **BUILT therefore stays 2 of 14**, unchanged by three ships. **The gate record is the substance of ENH-131 and is kept in full because three of its five gates failed** — Gate 2 mis-specified against a cancelled net, Gate 3 r-driven with a blind clause, Gate 4's band ~19x too narrow — and **four mis-specified gates across the session were recorded as mis-specified, never loosened**. ENH-132 carries a defect found at validation rather than in review: inlined single-reference CTEs made its ranking CTE run once per output row (**2,715 ms**), fixed with `AS MATERIALIZED` to **28.1 ms** and proven inert by byte-identical V1–V5 outputs. **Two comparability limits are recorded rather than closed:** ENH-130's back leg is W2 and not the furthest listed expiry (an **ADR-025 D3 deviation pending an operator decision**), and ENH-132's depth is bounded by the same capture stage — both block comparison to the parity target, neither blocks the build.*

*Part 4 (Session 88) — 2026-10-01, closed 2026-10-02. **Six entries, ALL PROPOSED — none approved, none started, no tier assigned.** IDs checked free before minting: highest prior was ENH-132, and `as-of`/`as_of`/`sql_guard`/`sql-reviewer`/`forensics`/`dte-0 mode` returned no existing entry. **Part 1's ID count recomputed from the file** per the S81 precedent that it be derived rather than carried. **Enhancement Register TRIGGERED — but by a negative result:** the session's measured finding is that on the built layers 2026-10-01 was **not** distinguishable from the other five SENSEX expiry days before 12:15 IST (§5.6), and that 08-27, the highest-scoring day, has a **rank-5-of-17** range. These candidates exist because the attempt exposed what the layers cannot currently do. **ENH-133 and ENH-134 are alternatives, not a sequence** (ordering note in ENH-133). **SUPERSEDED 2026-10-03 (D-3): complements — see the ENH-133 entry.** **ENH-135 revisits a deliberate S62 decision and is not a defect report.** **ENH-137 is a shadow candidate under ADR-029 and nothing gears down to it.** Two of this session's own claims were corrected by later measurement within the same session and are recorded in §D.44.1/§D.44.7 with their corrections in `capture_s88.md` §5.7 and §3.2.*

*Part 5 (Session 89) — 2026-10-03, closed 2026-10-04. **No new ENH id was minted and none was needed.** The session's register work is: the **ENH-98 S89 block** above (L7/L8 designed, authored-not-applied, measured pre-apply — **status unchanged, build NOT started, a sixth time**), and **ENH-133 gaining the schema ADR it owed — ADR-030, filed and accepted at this close**, which moves that entry from *"schema ADR owed before DDL"* to *"DDL applies Monday against ADR-030"*. **Part 1's ID count is DERIVED, and the handle is stated so the next recomputation is a comparison rather than a fresh guess: distinct `### ENH-NN` entry headings = **124**.** S88 recorded **122** with no handle, and **122 is not reproducible by any handle tried** — the alternatives yield 112 (distinct ids inside the Part-1 tables) and 136 (distinct ids anywhere in the file). The discrepancy is recorded as **§D.45.11** rather than silently overwritten. **ENH-133's Priority Tier remains OPERATOR-TO-ASSIGN**, and the comparator is now in the file rather than in a chat: **all thirteen sibling parity ENHs, ENH-120 through ENH-132, carry Priority Tier 1** — ENH-134 is the only other unassigned slot. **ENH-125's D-5a decline and ENH-122's D-5c conviction stamp landed mid-session** (`5987ba1`) and are not restated here. **No ENH was shipped, started or approved this session.***

*Part 6 (Session 90 / AM-1) — 2026-10-05, closed 2026-10-06. **No new ENH id minted.** ENH-133 moved from "DDL applies Monday" to **LIVE** (applied, writer wired, reconciler scheduled, front leg only by ruling S90-B); its tier is **still operator-to-assign**. The session's other work is the agentic layer's Stage 0, tracked under roadmap-local IDs (R0.1…R2.1) in `docs/research/s90_agentic/agentic_layer_roadmap_S90.md` — the roadmap's own rule is that an item becomes an ENH or TD entry only when it is ruled in, and none of the S90 items needed an ENH id to be built. Part 1's count is unchanged and not re-derived this session.*

*Part 7 (Session 92) — 2026-10-08 → 10-09. **One new ENH id minted: ENH-139** (S92-J, the optional 3D view's read surface), checked free — highest prior ENH-138. The session's other register work is the **ADR-025 clause-3 text** on ENH-98/120/121/122/125/126/127/130/131/132/133 (`8853539`). **Parity closed** (ADR-025 Amendment D). The post-parity track (S92-I) mints **no** ENH ids yet: the DEX standing book (P6) and the flow leg (P7) are filed when P1 returns, by operator sequencing. **Post-close:** ENH-139 moved APPLIED → **LIVE** (`417e966`).*

*Part 8 (Session 93) — 2026-10-09. **No new ENH id minted.** P1 returned **NO on both arms**, so the S92-I decision point is open as ruling **S93-B** and the Part-7 condition above ("filed when P1 returns") is **not** discharged by P1 merely having returned: **ENH-140 (P6, the DEX standing book) stays UNFILED** — drafted at `docs/research/s93_priority/p6/ENH-140_draft.md`, id checked free against highest ENH-139, deliberately not spliced here until S93-B. P7 likewise unfiled. Rulings: `docs/research/s92_parity/rulings_s93.md`.*

*Part 9 (Session 94) — 2026-10-10. **One new ENH id minted: ENH-140** (P6, the DEX standing book), checked free — highest prior ENH-139 — and spliced from the S93 draft, which it supersedes. The Part-8 hold is **discharged**: S93-B was ruled as S94-A, which held P6; **S94-G released it**, S94-H and S94-I settled its two owed questions, and the view went **LIVE 2026-10-10** with Section 4 passing. The board read is still owed, so ENH-140 has no Resolved block yet. **P7 stays unfiled** — held until P6 is live (S94-G). No other id minted: P2 and P1c are research results (`docs/research/s94_priority/`), P4 is a pre-registration accruing data, and P3a is a test file. Rulings: `docs/research/s92_parity/rulings_s94.md`.*

*Part 10 (Session 95) — 2026-10-11. **Two new ENH ids minted: ENH-141** (S\*, `v_dex_repriced_zero`) **and ENH-142** (P5, `v_oi_since_preopen`), checked free against highest ENH-140. **ENH-140 board read DONE** (Resolved mirror block). Both new views LIVE with Section 4 PASS. Rulings `docs/research/s92_parity/rulings_s95.md`.*

*Part 11 (Session 96) — 2026-10-12. **Three new ENH ids minted: ENH-143** (P7a, `v_dex_flow_vs_book`), **ENH-144** (P7b, `v_delta_drift_flow_vs_book`) **and ENH-145** (P3b sidecar, apply owed), checked free against highest ENH-142. `v_gex_greeks_l2_leg` is ENH-98 maintenance (S95-D), not a new id. D-4 (ENH-98's flow-vs-book classification) is DECLINED-ON-EVIDENCE (S96-I). Rulings `docs/research/s92_parity/rulings_s96.md`.*

*Part 12 (Session 97) — 2026-10-12 → 10-23. **No new ENH id minted.** **ENH-145 LIVE** (P3b applied and read; Resolved mirror block). ENH-143 / ENH-144 unchanged: P7's live read passed (roadmap P7 DONE). The session's code changes — `telegram_utils.py`, `monitor_orchestrator_health.py`, `validate_compute_contracts.py` — are fixes to existing components, filed as TD-S97-NEW-1 / -2 / -7 / -20, not enhancements. Rulings `docs/research/s92_parity/rulings_s97.md`.*

### ENH-146 — Candidate A: the 1-minute re-pricing pass between chain runs (PROPOSED, post-parity; minted S103 close)

**Origin.** Post-parity Candidate A, named 2026-10-03 (S89) in `claude/post_parity_candidates_S89.md` (project knowledge) and
carried as track **Q2** of the S89 dovetail plan (`claude/parity_dovetail_and_post_parity_plan_S89.md` §2 "After parity"). The
S89 close owed the id; minted here (checked free against highest ENH-145).

**What the name says (my reading at this close — the S89 detail is gone, see below).** A pass that re-prices the standing book
against the 1-minute spot between the five-minute chain runs; the exact scope is to be re-stated by the operator before any build.

**Preconditions named at S89 (unchanged):** the runner selector race fixed; TD-081 freshness gate; TD-080 call spacing;
`gex_strike_snapshots` retention. **Order:** after Q1 (the replay / paper-trading tests) has at least one stamped rule — its own
test needs a pre-registered rule, which Q1 supplies. **Overlap check owed:** ENH-51.

**Record limit.** The S89 detail document was deleted from project knowledge in the S104 prune (2026-10-31, batch 3) on the
mistaken reading that `docs/research/post_parity_candidates.md` held it; that git file holds PPC-1 only (§D.57.16). This block
is written from the dovetail plan's summary; anything beyond it is re-derived, not recalled.

**Status.** **PROPOSED — gate "post-parity"; not scheduled.** Tracker §2.2 does not carry it; it enters the list only by ruling.

### ENH-147 — Candidate B: multi-timeframe leverage context (PROPOSED, post-parity; minted S103 close)

**Origin.** Post-parity Candidate B, named 2026-10-03 (S89) beside Candidate A; track **Q3** of the S89 dovetail plan. Minted here
with ENH-146 (checked free against highest ENH-145).

**What the name says (my reading at this close — the S89 detail is gone, see below).** A multi-timeframe leverage / positioning
context beside the board's single-session read; research first, display-only until a holdout passes (the S89 constraint).

**Constraints named at S89 (unchanged):** independent of the board; scrape governance under ADR-018; hypotheses H1–H3
pre-registered before any read (ADR-009). **Order:** can run in parallel with Q1 as research only. **Overlap check owed:**
ENH-115 / ENH-116.

**Record limit.** As ENH-146: written from the dovetail plan's summary after the detail document was deleted (§D.57.16).

**Status.** **PROPOSED — gate "post-parity"; not scheduled.**

### ENH-148 — Marketview data-path latency: HTTP/2 now, the Supabase project in Mumbai later (PROPOSED; minted S104 close)

**Origin.** The same-origin read proxy that closed the anon exposure (`docs/decisions/CASE-2026-11-03-marketview-anon-key-exposure.md`) made the Board's first load ≈ 6.5 s against ≈ 3.1 s (TD-S104-NEW-1); the operator asked on 2026-11-03 whether the project could move from Sydney (`ap-southeast-2`) to Mumbai (`ap-south-1`). Minted here (checked free against highest ENH-147).

**Scope.** Step 1: enable `http2` on the two `listen 443` lines (a few minutes, reversible, re-measure with the browser Performance API). Step 2: a **new Supabase project in `ap-south-1`** and a migration — a region cannot be changed in place — covering schema, data (≈ 30 GB), RLS and GRANTs, the SECURITY DEFINER functions, `marketview_ro` and its token, the pooler host, a **new anon key and JWT secret** (so every `.env` changes: engine, retail, tape) and the nginx `$mv_upstream`. Best combined with the anon-key rotation so the key rotates once. Whether Supabase's restore-to-new-project can target another region was **not confirmed**; read their documentation first.

**Gain (expected, unmeasured).** The box measured ≈ 1.16 s per request to Sydney; Mumbai would help Marketview and the engine's ingest and every other database call. **Cost:** a coordinated cutover across three streams; it needs its own plan (inventory, cutover order, rollback, checks) and a quiet window.

**Status.** **PROPOSED — step 1 ready; step 2 needs a ruling and a plan (offered, not yet drafted).**

### ENH-149 — Gross pin: `v_gex_strike_rank_gross` and the Board Pin on it through `v_gex_pin_gross` (LIVE 2026-11-23 / 2026-11-25, S107)

**Origin.** Board-pin lane, MR-PIN2 intake row 1 (`docs/registers/intake/I002.md`): the Board pin was rank 1 of
`v_gex_strike_rank` on `abs(gex_cr)`, a **net** quantity, and matched the gross-gamma strike on 15–36 % of runs
(AR §D.60.1). The id was allocated in I-002 (checked free against highest ENH-148); this block is its body.

**What is live.**

| Object | State | Record |
|---|---|---|
| `v_gex_strike_rank_gross` (revision 3) | **LIVE, applied by the operator 2026-11-23.** Ranks the strikes within 5 % of spot with gross exposure > 0 by `gross_cr` = `gamma_strike` × (OI call + OI put) × spot² / 1e7, where `gamma_strike` is the mean of the stored `gamma_call` and `gamma_put` when both are > 0 and the one that is > 0 otherwise; carries the legs-supplied column and a per-run count of in-set strikes with OI and no gamma. SELECT to `merdian_ro` only. | `sql/2026-11-23_s107_v_gex_strike_rank_gross.sql`; rule 25: length 5281, md5 `aa4946064341c1d1ae835819d8cba858`, PostgreSQL 17.6; plan 2.407 ms, no sequential scan (I-002 §3a). Pin lane order check on revision 3: PASS (`docs/research/pin_proof/order_check_rev3_prereg_FROZEN_2026-11-23.md`) |
| `v_gex_pin_gross` | **LIVE, applied by the operator 2026-11-25.** Owner-rights wrapper, one row per symbol: pin strike, pin share, legs, runner-up strike and share, lead in share points, counts. SELECT to `authenticated`, `marketview_ro`, `merdian_ro`; `anon` and PUBLIC revoked. No Crore column, so no `_1pct` form (ADR-032). | `sql/2026-11-25_s107_v_gex_pin_gross.sql`; rule 25: plain length 823, md5 `e622b8bb88f5850e777da33aeec68a9d`; pretty length 803, md5 `59d5f21b2d7768a042f69998eac6fb32`; PostgreSQL 17.6; plan 2.261 ms, index scans only; ACL read 2026-11-25 (`authenticated=rm`, `marketview_ro=r`, `merdian_ro=r`, `service_role` full, no `anon`); COMMENT applied |
| Board Pin tile | **LIVE 2026-11-25 about 18:08 IST**, Board `d7642c2` (pin switch `caecef8` + `cba0695`, labels `457fc99`, manual v0.6). The tile shows the gross pin's strike, share and lead. The earlier pin is shown as **"Net peak"** with pin state, held cycles and conviction beneath it; `gex_cycle_history.pin_leader_strike` is not redefined. Regime, expansion probability, pin score and the dealer-flow simulation are labelled "legacy, unvalidated"; the Flip "experimental". | Operator rulings 2026-11-25 09:23 (`docs/research/s107/rulings_s107.md`); read against SQL on staging and live: NIFTY 26,000, 10.03 %, lead 1.00; SENSEX 84,000, 8.14 %, lead 2.34. Rollback `/var/www/marketview.bak-90cb618` |

**Not done.** The ten-day shadow this entry was first scoped with was **dropped by the operator** on 2026-11-23
(`docs/research/pin_proof/ruling_shadow_dropped_2026-11-23.md`); a daily pin monitor (pin lane, forward only from
2026-11-25) replaces it. `data_contracts` rows: TD-S107-NEW-2. The order-flow note that STREAMS X1 required before
a switch was written after it (AR §D.62.4). **Owed at a later Board round, authored and not run:** the Pin detail
panel caveat, the "#2" label, manual v0.7 (TD-PIN3-NEW-3). **Correction lines owed by I-002 row 17** on ADR-024
Amendment A, ENH-125 and ENH-122: none of the three calls the net a gross pin, so none is wrong; each now describes
the quantity the Board shows as "Net peak", and this block is the cross-reference.

**Status.** **LIVE.** Pin Band, pin state and conviction remain on the net quantity; whether they follow the gross pin
is open and outside this entry (operator ruling 2026-11-26: no Pin Band rebuild, no label changes).

### ENH-150 — Gamma V2 beside V1: `merdian_compute/gamma_v2.py`, `gex_strike_v2`, `gex_run_v2`, `p3b2` (BUILT and BACKFILLED 2026-11-25/26; live writer NOT APPROVED; minted S107 close)

**Origin.** ADR-033 (versioned isolation, operator rulings R1–R6 of 2026-11-25). V1 is frozen and named legacy; V2
computes one gamma per strike (rule v1.2) into new tables and never into a V1 column. Minted here (checked free
against highest ENH-149).

**State.**

| Part | State | Record |
|---|---|---|
| Rule v1.2 and `merdian_compute/gamma_v2.py` | Built; standard library only; not exported from the package; not part of the retail contract. Self-test: 28 mutants caught. Independent check by the pin lane: **PASS** at three commits (486 chain runs and 313 stored-row runs, 0 mismatches). | ADR-033 §3, §6; `tests/test_gamma_v2_selftest.py`; `docs/research/pin_proof/v2_rule_conformance_result_v12_2026-11-25.md`; sha256 `ba611363f28ed8c3d89ccc3c3f0bfb99c87fb077d16c081f36d40f298bac4e95` |
| Tables `gex_strike_v2`, `gex_run_v2`; `p3b2_invariant_checks`, `p3b2_sweep` | **APPLIED by the operator 2026-11-25 about 19:15 IST** in one transaction. RLS on; SELECT for `merdian_ro`; SELECT, INSERT, UPDATE for `service_role`; nothing for `anon` or `authenticated`. **No job scheduled.** | `sql/2026-11-25_s107_stepA_apply_ALL.sql` (md5 `8a42bfd34edf2cee7d5e92f6bc475374`) |
| Backfill from stored `gex_strike_snapshots` | **DONE 2026-11-25/26:** 19,050 runs, 2,679,771 strike rows, 2026-05-25 → 2026-11-25, 0 input errors, stamp `v2-1.2-gss`; V2 counts equal the stored V1 counts per symbol; a dry rerun reports every run already written. One-day check by the pin lane (B2): PASS, 156 of 156 fixture runs. | `backfill_gamma_v2_from_gss.py`; `docs/research/s107/engine_to_pin_LATEST.md`; `docs/research/pin_proof/b2_backfill_check_result_2026-11-25.md` |
| `p3b2` sweep over the history (by hand) | V0, V2, V3, V4 OK on 19,050 runs; V1 (recompute from the chain) OK on 10,067 and NOT_COMPUTED on 8,983 where no chain rows are stored; no failure. | as above, §3 |
| Live writer hook | **Authored, NOT APPROVED.** `gamma_v2_writer.py`, off unless `MERDIAN_GAMMA_V2=1`; `scripts/gamma_v2_writer_hook_patch.py` (three insertions in `compute_gamma_metrics_local.py`). | ADR-033 §4, §8 |
| `p3b2` job; the seven `v_gex2_*` views; any Board tile on V2 | **Not approved; views not authored.** | ADR-033 §8, §9 |

**Gate before the hook is put up for approval** (operator ruling 2026-11-26 05:45 IST), each with evidence: V1 output
byte-identical with V2 enabled on a golden-day replay; both versions carry run and expiry identity; no shared view
changes its source version; the V1 checks still work; `p3b2` catches planted faults in the database, not only in the
Python self-test; an interrupted V2 write recovers and a second `--apply` over written days is idempotent (both
unexercised); a V2 failure cannot stop V1 (tested); rollback stops V2 being read without deleting either history.

**Board.** Operator ruling 2026-11-26: the Board moves to V2 **by family in one release** (net gamma, strike
exposure, concentration, Net peak, net river), each figure checked on staging against a database read; not tile by
tile. Nothing is approved.

**Next.** The pin lane's pre-registered comparison of V1 against V2 on the stored history (its step 9), then the
operator's decision.

**Status.** **BUILT and BACKFILLED; live writer, job, views and Board tiles NOT APPROVED.**

**ENH-150, update at the S108 close (2026-11-29).** The block above is left as written on 2026-11-26.

| Part | State on 2026-11-29 | Record |
|---|---|---|
| ADR-033 | **ACCEPTED** by the operator (S108-G), scope in ADR §10 | `docs/research/s108/rulings_s108.md` |
| The gate's eight checks | 2, 5, 6 closed on production (27 Nov: identity read; D1 planted faults 7 of 7; kill at 45 s, recovery to 174 runs and 32,934 strike rows exactly, second `--apply` writes nothing). 1, 7, 8 shown offline and on the box (Python 3.10.12): 486 of 486 golden runs identical with the hook on; fault cases; patch round trip. **3 and 4 close after a live V2 day** | `docs/research/s108/step11/` |
| Live writer hook | **Stage one DEPLOYED 2026-11-28, flag off.** `write_v2_bounded` (10 s) in `gamma_v2_writer.py`; three insertions in `compute_gamma_metrics_local.py`; two tests added (`cee6654`, `b9ecffa`, PR #8 `b24ff39`). Stage two (`MERDIAN_GAMMA_V2=1` in the engine `.env`) approved for Mon 2026-11-30 evening; first V2 rows Tue 2026-12-01, stamp `v2-1.2` | S108-D |
| Backfill | 26 Nov added and kept: **19,224 runs** | S108-B |
| Source rule | Leg averaging accepted within 5 % of spot, in session, as a stopgap; **guard unchanged, question closed**; no v1.3 | S108-G, S108-L; two result records in `docs/research/s108/` |
| `p3b2` job; `v_gex2_*` views; Board tiles | **Not approved.** Views not authored. Two design points wait: expiry day after 15:30 (TD-S108-NEW-4) and the near-zero flag (S108-M) | — |

**Status.** **BUILT, BACKFILLED, hook deployed with its flag off; views and Board tiles NOT APPROVED.**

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

### ENH-153 to ENH-158 — minted at the S110 documentation close (2026-12-28); pointer blocks

Doc Protocol v5 keeps a register entry as a pointer: the home document holds the detail. Each id was checked free against ENH-152.

| ID | What, in one paragraph | Home | State |
|---|---|---|---|
| **ENH-153** | Futures open interest beside chain and tape. A one-minute writer on the production box (`futoi-1m`, table `futures_oi_1m`, role `futoi_w`, 392-point grid, 377 on a contract's own expiry day); the official end-of-day loader (`futures_oi_eod`, role `futoi_eod_w`, `futoi-eod.timer`); the Fyers backfill; Board views `v_futoi_board_minute` and `v_futoi_board_day`, granted to `tape_ro`. Checker rows in `data_contracts` (grace 120 s from 2026-12-28) | `docs/research/futoi/` (MR_FOI3, MR_FOI4 close inputs; `futoi_gates_record_2026-11-30.md`); PRs #120, #170, #172 | LIVE |
| **ENH-154** | `/tape`: an operator-only page that reads the order-flow record and the futures block. Release rule: the operator sees a surface first; retail later and separately | `docs/research/s110/engine_view_rulings_foi_ofl_2026-12-20.md`, `engine_operator_view_today_2026-12-20.md` | LIVE for the operator |
| **ENH-155** | Index capture to 15:30 and a backfill of 15:15 to 15:30 for the stored days | register addendum 71; TD-S110-NEW-3 | PROPOSED; not yet passed to the fix lane |
| **ENH-156** | `backfill_cycle.py`: rebuild a past day's cycles from stored inputs; `history` mode proves the rebuild against stored rows (`--proof-from`, `--proof-skip-low-ticks`, ticks counted as of each row's own time). First real use: 23 Dec 2026, both indices, reconciler 352 of 352 | fix register FX-23; PRs #21 to #23, #136, #144 | BUILT; replace mode (FX-13) needs the operator's approval |
| **ENH-157** | Each morning the read is written with no result attached, on each index's free days; scored once enough new entries exist | hand-over addendum 2 §4 item 4, §5 | PROPOSED |
| **ENH-158** | The vendor's gamma rests on a forward of spot plus about 10 % a year. Solve gamma from the chain's own prices on the parity forward; show no sign where net is under about 8 % of gross; carry the labels the data lane proved | `docs/research/data/DATA1_G3_verdict_2026-12-26.md`, `DATA1_net_verdict_2026-12-27.md`; register addendum 124 | PROPOSED; an ADR before any code |

*Part 13 (Sessions 98–103; written at the S103 close, 2026-11-01) — **Two new ENH ids minted: ENH-146** (post-parity Candidate A, the 1-minute re-pricing pass) **and ENH-147** (post-parity Candidate B, MTF leverage context), both PROPOSED with gate "post-parity", checked free against highest ENH-145; owed since the S89 close (`claude/parity_dovetail_and_post_parity_plan_S89.md` §2: "At the S89 doc-close: mint ENH IDs for Candidates A and B"). The S89 detail document `claude/post_parity_candidates_S89.md` was deleted from project knowledge in the S104 prune on a mistaken identity with `docs/research/post_parity_candidates.md` (PPC-1 only); the blocks are written from the surviving summary (§D.57.16). No other id: S98–S103 shipped fixes and views under existing ids (`v_close_print` is R20 / TD-S97-NEW-13 maintenance; the `_1pct` wrappers are ADR-032 D1). Rulings `docs/research/s92_parity/rulings_s103.md`.*

*Part 14 (Session 104; written at the S104 close, 2026-11-04) — **One new ENH id minted: ENH-148** (Marketview data-path latency: HTTP/2, then the Supabase project in Mumbai), PROPOSED, checked free against highest ENH-147; filed by TD-S104-NEW-1 after the anon-exposure plug (`docs/decisions/CASE-2026-11-03-marketview-anon-key-exposure.md`).*

*Part 15 (Session 107; written at the S107 close, 2026-11-26) — **Two ENH bodies written: ENH-149** (gross pin and the Board Pin on it; LIVE; the id was allocated in intake I-002 on 2026-11-23) **and ENH-150** (gamma V2 beside V1, ADR-033; BUILT and BACKFILLED, live writer not approved; minted here, checked free against highest ENH-149). **ENH-125 and ENH-122 are not edited:** each describes a net quantity and says so; the Board shows that quantity as "Net peak" from 2026-11-25 (cross-reference in ENH-149; intake I-002 row 17). ENH-131 (the repriced flip) is labelled "experimental" on the Board; its leg filter is TD-PIN3-NEW-2. Rulings `docs/research/s107/rulings_s107.md`.*

*Part 16 (Session 108; written at the S108 close, 2026-11-29) — **No new ENH id minted** (next free ENH-151). **ENH-150 updated** by a dated table after its block and in its index row: ADR-033 ACCEPTED with scope; the V2 writer hook deployed with its flag off; the guard question closed on a pre-registered study. ENH-149 is not edited. The futures-OI lane's live writer (`futures_oi_1m`, applied 2026-11-29) gets its ENH id at the intake of that lane's close. Rulings `docs/research/s108/rulings_s108.md`.*

*Part 17 (Session 109; written at the S109 close, 2026-12-05) — **Two new ENH ids minted: ENH-151** (expiry status on the pin reads, hand-off H1-A; LIVE) **and ENH-152** (expiry-day wall window on the priced move to the stop, hand-off H1-B; BUILT, LIVE and SWITCHED OFF), each checked free against the highest id before it (next free ENH-153). **ENH-150 updated** by a dated table after its S108 update and in its index row: live beside V1 from 2026-12-01; gate checks 3 and 4 closed. The futures-OI lane's live writer still gets its ENH id at the intake of that lane's close. Rulings `docs/research/s109/rulings_s109.md`.*

*Part 18 (Session 110; written at the S110 documentation close, 2026-12-28) — **Six new ENH ids minted: ENH-153** (futures open interest: writer, loader, views; LIVE; the id I-005 deferred to this intake), **ENH-154** (the `/tape` operator view; LIVE for the operator), **ENH-155** (index capture to 15:30 and its backfill; PROPOSED), **ENH-156** (the standing backfill tool; BUILT), **ENH-157** (a daily situation-read writer; PROPOSED), **ENH-158** (gamma on our own forward with a banded sign; PROPOSED). Next free **ENH-159**. **ENH-152 status change:** ADR-034 ACCEPTED 2026-12-10 with the switches ruled for NIFTY on 15 Dec and SENSEX on 17 Dec; whether each switch row was inserted on its day was not re-read at this close. Index rows added; no existing block edited. Rulings `docs/research/s110/rulings_s110_DIGEST.md`.*
