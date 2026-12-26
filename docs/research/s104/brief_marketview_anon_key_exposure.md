# Brief for the MERIDIAN engine stream — Marketview reads the database with a public key; "operator-only" is not enforced at the data layer

Written Tue 2026-11-03 18:40 IST from MR-OFL2 (tape stream). Raised because the tape's operator-only `/tape` page cannot be built honestly on the current read path. The operator ruled: plug the hole for engine, tape and retail alike; the tape waits for the shape. This brief states the problem, what is already known and measured, the candidate shapes, and the checks to run first. It decides nothing.

## 1. The problem in one paragraph

Marketview (`https://marketview.meridianalpha.in`, production box `ssm-user@ip-172-31-35-90`, bundle `/var/www/marketview` built from `~/meridian-connect`) is a browser app. It reads MERIDIAN's Supabase directly with the project's **anon key**, which is compiled into the bundle. Google login (oauth2-proxy, allow-listed emails, nginx `auth_request` on the 443 block — S64/S65) decides who may **open the page**; it has no bearing on who may **use the key**. Anyone who has the key — every allow-listed user, anyone who opened developer tools, anyone who fetched the bundle while `:80` served it un-gated (TD-S89-NEW-5) — can query every relation that carries an `anon` SELECT policy, from anywhere, with no login, for as long as the key lives. Rotating the key resets the clock and not the shape. The data layer therefore has one trust level, "holds the key", and "operator-only" is a property of the page, not of the data.

## 2. What is already measured (do not re-derive; verify)

- **Writes are closed.** S81: `REVOKE INSERT/UPDATE/DELETE/TRUNCATE/REFERENCES/TRIGGER ON ALL TABLES IN SCHEMA public FROM anon`, `ALTER DEFAULT PRIVILEGES`, `relations_with_anon_non_select = 0`; `system_config` and `dhan_auth_tokens` fully revoked (`CASE-2026-09-22-anon-privilege-exposure.md`). The exposure is **read-only**.
- **Reads are open by policy.** ENH-110 RLS triplets (`ENABLE RLS` + `CREATE POLICY … FOR SELECT USING (true)` + `GRANT SELECT TO anon`) on at least `gex_strike_snapshots`, `gamma_metrics`, `signal_snapshots`, `ict_zones`, `market_breadth_intraday`, `po3_session_state`, `market_spot_session_markers`, `merdian_parameters`, plus views (`v_gex_strike_pin_zone`, `v_gex_strike_accel_zone`, `v_dealer_flow_sim`, `v_oi_prev_close_snapshots`, `v_merdian_parameter_audit`, the S92/S95 views) and whatever ENH-116/ENH-133 added since. The exact current set is **not** known from the docs — it is check C1 below.
- **Known open register items in this class:** TD-S89-NEW-5 (bundle reached scanners while `:80` was un-gated), TD-S89-NEW-4 (TCP 80 open at the SG), TD-S103-NEW-11 (duplicate `anon` SELECT policies on `gamma_metrics` and `gex_strike_snapshots`), TD-S84-NEW-5 (`anon` holds `MAINTAIN` on three objects), TD-S92-NEW-4 (S92 views grant `authenticated` beyond SELECT via default privileges), TD-S90-NEW-8 (Settings write route; `update_parameter` RPC `GRANT EXECUTE TO anon` — a **write path** through the anon key, closed to read-only by S90-E but still an RPC `anon` can execute: check C4).
- **Tape side (2026-11-03):** the six `tape_*` tables were created with RLS on, one `merdian_ro_select` policy, `REVOKE ALL FROM anon, authenticated` (ADR-031 D6), verified by catalogue query. They are therefore **invisible to Marketview as built**. The tape stream will not add `anon` policies to them; the `/tape` page waits for this brief's outcome.
- **Retail** (`meridian-retail` Supabase project, separate) uses `authenticated` and per-user sessions; it is not the same hole, but the same question — which role reads what — applies before anything retail shares a database with the engine.

## 3. Why rotation and "views only" are not fixes

- Rotation: the new key ships in the next bundle; it is readable by any logged-in user within seconds; the exposure resumes.
- View grain (expose only summarised views): reduces what leaks, not whether it leaks. Reasonable as a stop-gap for new data, not a plug.
- Both are worth doing anyway (C5), but neither changes the trust model.

## 4. Candidate shapes (for the engine stream to weigh)

| # | Shape | What changes | Pros | Costs / risks |
|---|---|---|---|---|
| A | **Server-side read proxy on the production box.** nginx exposes `/api/*` on the 443 block under the same `auth_request`; a small service (FastAPI/Flask, systemd unit, user with no other rights) answers only after the oauth2-proxy session is validated and queries Postgres with a **private** read-only credential (`merdian_ro`-class DSN in a 600 file, never in the bundle). The bundle loses the Supabase key entirely. | The browser never holds a database credential; one gate (Google session) governs page and data; `merdian_ro` already exists and is already the verification role; works for tape, engine and later retail-operator pages identically. | New service to run and watch (contract + heartbeat per ADR-031); every Marketview query rewritten from `supabase-js` to `fetch('/api/...')` (Lovable prompt, staging → guard → promote); query surface must be enumerated (an open SQL endpoint would reproduce the hole with a better key). |
| B | **Supabase Auth with per-user JWTs and RLS on `auth.uid()` / a claim.** Marketview signs the operator in through Supabase (Google provider), the anon key stays but every policy becomes `TO authenticated USING (auth.jwt() ->> 'email' IN (allow-list))` or a role claim. | Stays inside Supabase; no new box service; the same mechanism retail already uses. | Every `anon` policy must be rewritten and the `anon` grants revoked (large surface, every table); the operator allow-list moves into policies or a table; a second login beside oauth2-proxy unless oauth2-proxy is removed; mistakes in policies produce silent empty reads (TD-S37-03), so each needs a fixture. |
| C | **Supabase Edge Functions** with a service-role secret, one function per board query, JWT-checked. | No box service. | Same enumeration work as A, plus Deno, plus a vendor runtime; the secret lives at the vendor. Weaker than A for an operator-only system on an owned box. |
| D | **Do nothing beyond C5** and accept the model for exchange-derived summaries. | Zero work. | "Operator-only" stays a page property; the tape page and any future operator-only data either join the public set or do not exist. |

A is the shape that makes "operator-only" true for every table at once and reuses what exists (oauth2-proxy, `merdian_ro`, nginx on the box). B is the shape if the engine wants no new service and is willing to rewrite every policy. The tape stream needs only: a read path the browser can call without a database key, returning rows of `tape_strike_cycle`, `tape_events`, `tape_daily_report` for a symbol and day.

## 5. Checks to run first (measure before deciding; all read-only)

**C1 — what `anon` can read today** (SQL editor, postgres; one result set):
```sql
SELECT n.nspname, c.relname, c.relkind, c.relrowsecurity AS rls,
       has_table_privilege('anon', c.oid, 'SELECT') AS anon_select,
       (SELECT count(*) FROM pg_policies p WHERE p.schemaname = n.nspname AND p.tablename = c.relname AND 'anon' = ANY(p.roles)) AS anon_policies,
       pg_total_relation_size(c.oid) AS bytes
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname NOT IN ('pg_catalog','information_schema') AND c.relkind IN ('r','v','m')
  AND has_table_privilege('anon', c.oid, 'SELECT')
ORDER BY 1, 2;
```
Record the count and the list in the engine's register. Rule 0: the query must be able to return 0 rows (it would if `anon` had nothing) — confirm by also running it for a role that holds nothing (`authenticated` after TD-S92-NEW-4, or a throwaway role).

**C2 — what `anon` can execute** (RPC write paths):
```sql
SELECT p.proname, pg_get_function_identity_arguments(p.oid) AS args, p.prosecdef AS security_definer
FROM pg_proc p JOIN pg_namespace n ON n.oid = p.pronamespace
WHERE n.nspname = 'public' AND has_function_privilege('anon', p.oid, 'EXECUTE')
ORDER BY 1;
```
Every `security_definer = true` row here is a write path the anon key can trigger (TD-S90-NEW-8 territory).

**C3 — prove the exposure end to end, from outside the login** (any machine, no Google session). The anon key is readable in the bundle; take it from there (or the dashboard), then:
```powershell
$k = "<anon key>"
Invoke-RestMethod -Uri "https://<ref>.supabase.co/rest/v1/gex_strike_snapshots?select=ts,symbol,strike,gex_cr&order=ts.desc&limit=3" -Headers @{ apikey = $k; Authorization = "Bearer $k" }
```
PASS for this brief's claim = three rows come back with no login. (If it returns nothing or 401, the model is different from the one described here — say so and stop.) Never paste the key in chat.

**C4 — where the key lives:** `grep -o 'eyJ[A-Za-z0-9_-]\{20,\}' /var/www/marketview/assets/*.js | head -3` on the production box (prints the JWT prefix; the first 20 chars identify it without exposing the whole key). Confirms the key ships in the bundle.

**C5 — hygiene regardless of shape (operator DDL / dashboard):** close TD-S103-NEW-11 (duplicate policies), TD-S84-NEW-5 (`MAINTAIN`), TD-S92-NEW-4 (`authenticated` default privileges); after the plug lands, rotate the anon key once and rebuild the bundle.

## 6. Acceptance for whichever shape is chosen

- From outside a Google session, the C3 request returns **401/403 or 0 rows for every relation** that is operator-only; the C1 list for `anon` is the explicitly ruled public set (possibly empty).
- Marketview pages render the same numbers as before (guard: the existing page-parity checks on staging).
- A verification fixture exists that **fails** when a new table is created with default grants (the S90 `gex_cycle_history` mechanism) — the check is generated from `data_contracts.access`, not hand-written.
- The tape `/tape` page is built on the new path, reading `tape_strike_cycle`, `tape_events`, `tape_daily_report` with no `anon` policy on any `tape_*` relation.

## 7. What the tape stream does meanwhile

Option 3 from MR-OFL2: no `/tape` page via the anon key. Operator reads come from `bin/roq.sh` (`merdian_ro`) on the production box and from the CSVs on Local. The sidecar tables stay as built (RLS on, `merdian_ro` only). When the engine stream settles the shape, the tape stream writes the page prompt against it.
