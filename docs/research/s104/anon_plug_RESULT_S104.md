# Marketview anon-key exposure: what was changed, what is live, rules for all streams (S104, Tue 2026-11-03, updated 22:45 IST)

**READ THIS FIRST.** This is the canonical record. It supersedes the "decision owed" parts of `claude/anon_exposure_plan_S104.md` and the whole build shape in `claude/anon_phase2_design_S104.md` (self-hosted PostgREST was built, measured, and dropped; see section 3). Origin: tape stream brief `claude/brief_marketview_anon_key_exposure.md`. Applies to the **engine Supabase project** (`kilmcowcikwdhvdxwofi`) and the production box (`ip-172-31-35-90`). Retail uses a separate Supabase project and is not exposed by this; tape tables are protected (see section 5).

**END STATE (22:45 IST): the exposure is closed.** The old anon key (still in the public repo's git history and the committed `.env`) now gets **401 on every table** (outside check from the box on `gex_strike_snapshots`, `v_pin_board`, `capital_tracker`). `anon` holds zero SELECT grants in `public`. Marketview reads everything through same-origin `/rest/v1/` as role `marketview_ro`. Anon-key rotation is now hygiene, not urgent (see section 4).

## 1. The problem (one paragraph)

Marketview's browser bundle held the Supabase anon key (and the repo `balannavin-cyber1/meridian-connect` is public with a committed `.env` holding URL + anon key). Anyone could call the REST API directly, with no Google sign-in, and read the database. Measured on 2026-11-03: anon could SELECT 265 relations (116 `public` tables had RLS off, ~30.8 GB incl. `capital_tracker`, `trade_log`, `app_settings`, vendor option history), held `MAINTAIN` on ~190 relations, and could execute five SECURITY DEFINER write functions.

## 2. What was changed (all done and verified)

| # | Change | Where | Rollback |
|---|---|---|---|
| 1 | **Phase 1 anon shrink** (18:58 IST): `REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon`; `GRANT SELECT` on the **48** relations Marketview reads; default privileges revoked for `postgres` in `public` (new tables get no anon grant); EXECUTE revoked from PUBLIC/anon/authenticated on `insert_option_chain_batch`, `insert_option_chain_run`, `trigger_ingest`, `trigger_ingest_nifty`, `trigger_ingest_sensex` and re-granted to `service_role` | DB | `sql/2026-11-03_s104_anon_shrink_ROLLBACK.sql` (re-grants 251) |
| 2 | **Role `marketview_ro`**: SELECT on the same 48 only, small connection limit, statement timeout; the identity for all Marketview reads | DB | `sql/2026-11-03_s104_marketview_ro_role.sql` rollback: `DROP OWNED BY marketview_ro; DROP ROLE marketview_ro;` |
| 3 | **Same-origin data path**: nginx location `^~ /rest/v1/` on `marketview.meridianalpha.in` proxies to `https://kilmcowcikwdhvdxwofi.supabase.co`, **GET/HEAD only** (`limit_except`), under the existing Google `auth_request`. nginx strips the browser Cookie and injects server-held credentials; `/rest/v1/rpc/` returns 403 | `/etc/nginx/sites-available/marketview` | restore backup `.PRE_S104_PHASE2B_20261103_1547` (earlier `.PRE_S104_PHASE2_20261103_1513`), `nginx -t`, **reload not restart** |
| 4 | **Credentials live only on the box**: `/etc/nginx/snippets/marketview_supabase_auth.conf` (mode 600, root) holds (a) the `marketview_ro` role JWT as `Authorization: Bearer` and (b) the project anon key as `apikey` (the Supabase gateway requires `apikey`; it only passes the gateway, the data role is `marketview_ro`). Token payload `{"iss":"supabase","ref":"kilmcowcikwdhvdxwofi","role":"marketview_ro"}`, signed with the project's legacy HS256 JWT secret, **expires 2027-11-03** | box | re-mint before expiry (calendar reminder owed) |
| 5 | **Production bundle promoted** (~22:00 IST): live is `assets/index-DkX9XNeY.js`, built from `meridian-connect@6f14a92` with `VITE_SUPABASE_URL=https://marketview.meridianalpha.in` and `VITE_SUPABASE_ANON_KEY=proxy`. Bundle audit: 1 same-origin URL, 0 references to the project ref, 0 JWT-shaped strings. Chrome, signed in: Board renders, **42 data requests all to `/rest/v1/` on our own domain, 0 to supabase.co** | `/var/www/marketview` | `sudo rsync -a --delete /var/www/marketview.bak-pre-proxy-20261103_1623/ /var/www/marketview/` (previous bundle `index-BIJiXoC3.js`) |
| 6 | Promote script `~/mv_promote_s104_proxy.sh` (dry run by default, `GO` applies) | box | n/a |
| 7 | **Final revoke (22:36 IST)**: `REVOKE ALL ON ALL TABLES IN SCHEMA public FROM anon;` Verified `anon_select_remaining = 0`. Board re-checked in Chrome afterwards (renders, 42 requests, 0 direct, no errors). Outside check with the old anon key from the backed-up bundle: `gex_strike_snapshots` 401, `v_pin_board` 401, `capital_tracker` 401 | DB | re-run the GRANT block of `sql/2026-11-03_s104_anon_shrink.sql` (re-grants SELECT on the 48) |
| 8 | **Token cleanup (22:39 IST)**: `/tmp/mvro.tok` shredded on the box; `s3://meridian-engine-deploy/s104/mvro.tok` deleted | box, S3 | n/a |

Tests passed on the new path before promote: no Google session returns 0 rows (sign-in page); signed in returns rows; `rpc/*` 403; `capital_tracker` 403/401; a tampered token 401; non-GET methods denied.

## 3. Decision trail (why this shape)

- Brief options A (FastAPI read service), B (Supabase Auth + RLS), C (Edge Functions), D (do nothing). Engine stream first built **A2: PostgREST on the box** (`/opt/postgrest/postgrest-13.0.4`, unit `postgrest-mv`, conf `/etc/postgrest/marketview.conf`, 127.0.0.1). It worked but cost **~1.16 s per request** (box to Sydney Postgres over the pooler), so it was dropped for **Option B-nginx**: nginx forwards to Supabase's own REST API with a server-held read-only token (about 2x faster per request than A2, still slower than the old direct browser call).
- `postgrest-mv` may still be running on 127.0.0.1:3000 and is unused; stopping it is an open cleanup item.
- Real cost of the plug: browser to our domain to Supabase (Sydney) is an extra hop. Measured Board first load ~6.5 s versus ~3.1 s before; per-request roughly 2x. Operator accepted this ("circle back to improve the times"). Planned remedies: enable HTTP/2 on the two `listen 443` lines (6 parallel connections on HTTP/1.1 is the first suspect), and consider moving the Supabase project from Sydney to Mumbai `ap-south-1` (not possible in place; new project plus migration; touches engine, retail, tape env files; best combined with the anon-key rotation).

## 4. What is NOT done yet (open)

1. **Anon-key rotation (optional hygiene, no longer urgent).** The old key reads nothing. If rotated: **the `apikey` line in `/etc/nginx/snippets/marketview_supabase_auth.conf` must be updated in the same step**, and any JWT-secret rotation requires re-minting the `marketview_ro` token. Check how Supabase key management handles legacy keys first. Best combined with the Mumbai migration.
2. **Replace the committed `.env`** in `meridian-connect` with a placeholder (the old key stays in git history; harmless for data now). Open question for operator: who owns/pushes that repo (Lovable vs operator).
3. **Standing check**: generated from `data_contracts.access`; fails when a table is created with default grants. Fold TD-S92-NEW-4 and TD-S103-NEW-11 into it. Brief's C1/C2/C3 re-run from a machine outside AWS (the C3 check above was run from the box).
4. Cleanup left: stop `postgrest-mv`; consider resetting the `marketview_ro` DB password (once sent as a Bearer in a test, low risk); calendar reminder to re-mint the token before 2027-11-03.
5. Unchecked parity on the new path: Pin, Gamma, OI, Flows, IV tabs and Settings page behaviour (staging sweep covered Board and Health). Watch the Wed 2026-11-04 09:15 open.
6. Still open from the audit: 34 non-write functions executable by anon (invoker rights; now no table grants to act on); `authenticated` privileges (TD-S92-NEW-4); duplicate anon policies (TD-S103-NEW-11); `update_parameter` / Settings write route (TD-S90-NEW-8); retired Edge Functions and their `x-cron-secret` still deployed; API-log review (7-day window) for the two insert RPCs and `trigger_ingest*` was never reported back.
7. Performance: HTTP/2 change, re-measure with the browser Performance API; Mumbai region move as its own planned work.

## 5. Rules for every dev stream (engine, tape, retail)

- **No component may use the engine project's anon key to read data.** It has no table grants now; on the box it is only a gateway pass-through. Do not put it in any new bundle, script, or page. Engine scripts use the service-role key (anon was only a fallback; a script that relied on the fallback will now get 401).
- **Browser data reads go through same-origin `/rest/v1/`** (signed-in via the Google session), GET only. There is no browser write path.
- **To expose a new relation to Marketview**: it is not reachable by default. `GRANT SELECT` to `marketview_ro` explicitly (mind RLS) and record it in `data_contracts.access`. New tables no longer inherit anon grants, so a missing grant fails closed.
- **Tape (`tape_*` tables, ADR-031 D6)**: six tables, RLS on, no anon grant; `marketview_ro` cannot read them, so a `/tape` page does **not** work through the current proxy. It needs its own read role and token plus an nginx location gated to the operator's email (`$email` from oauth2-proxy). Not built. Do not widen `marketview_ro` for this.
- **Retail** has its own Supabase project; nothing here applies. Do not point retail components at the engine project's keys.
- **Secrets**: the nginx snippet and tokens are never committed, pasted into chat, or left in `/tmp`. Never `sudo nginx restart`; use `nginx -t` then reload, with a timestamped backup and anchored edits (S89 runbook).

## 6. Register mapping (for doc-close)

TD-S89-NEW-5 audit DONE; TD-S81-NEW-2 DONE for data exposure (shrink + revoke; key rotation optional); TD-S84-NEW-5 closed for `public` (MAINTAIN revoked, platform-schema defaults remain); TD-S92-NEW-4, TD-S103-NEW-11, TD-S90-NEW-8 OPEN. New items to register at close: performance gap of the proxy path (HTTP/2, region), `marketview_ro` token expiry 2027-11-03, nginx snippet `apikey` coupling to anon-key rotation, `postgrest-mv` retirement, committed `.env` replacement. SQL files to commit (no attribution trailer): `2026-11-03_s104_anon_shrink.sql` (+`_ROLLBACK`), `2026-11-03_s104_marketview_ro_role.sql` (+`_ROLLBACK`).
