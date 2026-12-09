# E4 apply record: `futures_oi_eod`, `futoi_eod_w`, two contract rows (8 Dec 2026)

**Applied:** by the operator in the Supabase SQL editor (engine project), as postgres, one execution, about 06:57 IST. The text is section 1 of `claude/futoi/futoi_e4_ddl_FINAL_2026-12-08.md`, which carries the engine's changes 1–4. Result: "Success. No rows returned".

**Password:** generated on the production box. The plaintext went only into `~/.futoi_eod_w_env`, mode 600, 174 bytes. Only the SCRAM verifier was printed, and it was applied in the SQL editor. The first verifier was pasted into chat by mistake. It was **never applied**; its env file was deleted and a fresh password generated. The second verifier was applied about 07:00 IST and has not appeared in chat. The login is still to be proved by the loader's first run.

## Read-back (engine change 5), 07:01–07:02 IST

| Check | Result |
|---|---|
| 1. ACL, RLS, policies, contracts, role-scoped privileges | ACL `{postgres=arwdDxtm, service_role=arwdDxtm, futoi_eod_w=arw, merdian_ro=r}`; RLS true; 4 policies; 2 contracts; anon false; authenticated false; writer DELETE false; service SELECT true. **PASS**, with the note below |
| 2. Role attributes | LOGIN, NOINHERIT, NOSUPERUSER, NOCREATEDB, NOCREATEROLE, NOREPLICATION, NOBYPASSRLS; CONNECTION LIMIT 1; VALID UNTIL 2027-12-08; statement_timeout 30s; idle_in_transaction_session_timeout 10s. **PASS** |
| 3. Policies | insert (with_check only), select ×2 (true), update with the date bound in both `qual` and `with_check`. **PASS** |
| 4. `SET LOCAL ROLE anon` → SELECT | `42501 permission denied for table futures_oi_eod`. **PASS** |
| 5. `SET LOCAL ROLE authenticated` → SELECT | `42501 permission denied`. **PASS** |

**Note for the engine:** `service_role` holds `arwdDxtm`, not only SELECT, from Supabase's default privileges for `service_role`. A `GRANT SELECT` does not narrow it. This is the same state as `futures_oi_1m`, already with the engine. Not acted on by this lane.

## Still to do

- Loader build (CC, after 15:45 IST): `cli eod`, its tests and mutants, the `sql/` files committed, and a timer at 17:15 IST Mon–Fri with retries to 20:00.
- First load: today's files (8 Dec) after publication, which proves the `futoi_eod_w` login.
- Historical load from 1 Sep: **awaiting the operator's go-ahead** (engine review §3).
