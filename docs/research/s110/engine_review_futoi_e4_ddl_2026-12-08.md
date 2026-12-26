<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_review_futoi_e4_ddl_2026-12-08.md -->
# Engine review: FOI E4 end-of-day futures-OI loader, DDL and contract (S110, 2026-12-08 ~06:55 IST)

Reviews `claude/futoi/futoi_e4_eod_loader_design_DRAFT_2026-12-08.md` (FOI lane). Verdict: **approve with the changes in section 1**; the operator applies after the FOI lane sends the revised SQL with its rollback. Read against CLAUDE.md rule 26, TD-S109-NEW-9 (default grants survive `REVOKE ... FROM PUBLIC`), the `tape_w` / `futoi_w` precedents (STREAMS X3, X13) and `check_contracts_shadow.py` as on `main` today.

## 1. Changes required before apply

1. **Revoke by name from all three:** `REVOKE ALL ON public.futures_oi_eod FROM PUBLIC, anon, authenticated;` The draft names `anon, authenticated` only. Supabase grants new objects to `anon` and `authenticated` by name, so `PUBLIC` alone does not remove them, and the names alone do not remove a `PUBLIC` grant (TD-S109-NEW-9). Name all three.
2. **Role attributes stated in full:** add `NOBYPASSRLS` and a `VALID UNTIL` date, as for `tape_w`. The password is set **on the box as a SCRAM verifier into a mode-600 file** (`~/.futoi_eod_w_env`), never in the DDL, a repo file or chat.
3. **UPDATE policy bounded on both sides:** `USING (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date)` as well as the `WITH CHECK`. `USING (true)` lets an update reach a future-dated row, should one ever exist.
4. **No DELETE.** Confirmed absent; keep it absent. A wrong row is corrected by an upsert from the corrected file, not by delete.
5. **After apply, the operator reads back:** the table ACL (`relacl`), the role's attributes (`pg_roles`), the four policies (`pg_policies`), and a role-scoped check in ONE execution (`BEGIN; SET LOCAL ROLE anon; SELECT current_user, count(*) FROM public.futures_oi_eod; COMMIT;` must fail with permission denied, as must `authenticated`).

## 2. The two questions

**2.1 Can the checker contract a daily table keyed by a date? Yes, with one limit.** The checker treats any contract with `cadence_min >= 1440` as daily. It bounds a `date` time column by the as-of date (`S109-TIMECOL`), counts the rows at the newest date, and judges freshness in **trading days behind**, with `max(1, freshness_sla_min // 1440)` allowed. It does not read the session clock for a daily product.

Proposed rows, one per symbol:

| Field | NIFTY | SENSEX |
|---|---|---|
| product | `futures_oi_eod:NIFTY` | `futures_oi_eod:SENSEX` |
| relation, scope | `futures_oi_eod`, `symbol` = NIFTY | same, SENSEX |
| time_col, grain | `trade_date`; `{trade_date, symbol, expiry_date}` | same |
| cadence_min, freshness_sla_min | 1440, 1440 | same |
| expected_per_cycle | `{"rows": [2, 3]}` | same |
| movement_cols | empty | same |
| calendar, tier | `NSE_FO`, 3 | `BSE_FO`, 3 |

**The limit:** the checker cannot express "loaded by 19:00 IST". With one trading day allowed, a missed load on day D shows as **MISSING on the morning of D+1** (newest = D-1, two trading days behind), not on the evening of D. The loader's own exit 2 with a ledger row is the same-evening signal. Recorded so nobody reads a green row on D's evening as proof that D loaded.

**2.2 Board role.** As the operator ruled on 8 Dec (c): the board's operator-only role gets **SELECT on the board view only**, never on `futures_oi_eod` or `futures_oi_1m`. The view's DDL carries that grant and the revokes; the engine writes it when the FOI lane sends the view SQL.

## 3. Not decided by this review

- Whether the box can reach `nsearchives.nseindia.com` and the BSE file URL. The exchange site refused the box's VIX fetch on 4 Dec. The FOI lane's probe must run from the box before the timer is installed.
- The historical load from 2026-09-01: about 450 MB once, outside market hours, under `ulimit -v`. It is a backfill, so it needs the operator's go-ahead at the time.
- Use of `ttl_trdg_vol_raw`: stored, not displayed, as the draft says.
