> **SUPERSEDED (2026-11-03 22:20 IST). Read `claude/anon_plug_RESULT_S104.md` instead.** This self-hosted PostgREST design (A2) was built, measured at ~1.16 s per request, and dropped. What is live: nginx forwards same-origin `/rest/v1/` (GET/HEAD only, behind Google auth) to Supabase REST with a server-held `marketview_ro` token. Kept below as the decision record only.

# Marketview anon exposure — Phase 2 design (shape A2: PostgREST on the production box), S104, 2026-11-03 20:30 IST

Companion to `claude/anon_exposure_plan_S104.md` (measured state, Phase 1 applied) and the tape stream's `claude/brief_marketview_anon_key_exposure.md`. **Status at time of writing: DESIGN, nothing built, nothing decided.**

## 1. Measured facts the design rests on (production box `ip-172-31-35-90`, 2026-11-03)

- Marketview's client is `createClient(VITE_SUPABASE_URL, VITE_SUPABASE_ANON_KEY)` in `src/lib/supabase.ts` (repo `balannavin-cyber1/meridian-connect` at `6f14a92`). Both are Vite build-time env vars; no generated integration file. **No Realtime** in `src`. One RPC: `update_parameter` (Settings; anon cannot execute it since S90-E; TD-S90-NEW-8). The repo is public and its `.env` (URL + anon key) is committed.
- Frontend reads: 43 named relations + 5 source views for the `security_invoker` `_1pct` wrappers = **48**. `merdian_ro` can SELECT all 48 and passes RLS on each.
- Box: x86_64, 1,910 MB RAM, 2 vCPU, nginx 1.18.0. `merdian_ro` DSN is the Supabase session-mode pooler (`aws-1-ap-southeast-2.pooler.supabase.com:5432`).
- nginx `:443` server block has `auth_request /oauth2/auth;` and `auth_request_set $email ...`; a staging copy lives at `/staging/` (S90-J).

## 2. Shape (as designed)

PostgREST as a systemd unit on `127.0.0.1:3000`, dedicated read role, exposed same-origin as `/rest/v1/` under the existing `auth_request`. Design rule that carried over to the live build: **expose only a dedicated role that can read the 48, never `merdian_ro` (reads all 315)**. That role is `marketview_ro`.

## 3. Outcome (added 22:20)

Built and tested on staging; works but costs ~1.16 s per request because the box talks to Sydney Postgres over the pooler. Replaced by nginx to Supabase REST (server-held `marketview_ro` JWT, `apikey` header, GET/HEAD only, `rpc` 403). Steps 1–6 of the original order are done (role, proxy, staging parity, promote). Steps 7–8 (revoke anon on the 48, rotate key, replace committed `.env`, standing check) remain open; see the RESULT doc.

## 4. Risks noted at design time, still relevant

- Statement timeout: Supabase `anon` has 3 s; `marketview_ro` sets its own, so heavy views (e.g. `v_dealer_flow_sim` 500 today, TD-S81-NEW-4) can behave differently.
- Expired Google session makes `/rest/v1/*` return the sign-in page; supabase-js errors until reload.
- Settings write route (`update_parameter`) stays out of scope (TD-S90-NEW-8); no write path through the proxy.
- Tape page and retail must not use the anon key.
