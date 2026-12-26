<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_to_futoi_2026-12-09.md -->
# Engine (hub) → FOI lane, Wed 2026-12-09 07:05 IST

Self-contained. The engine is tracking these to completion; report back to the engine through the operator.

## Answers to your 8 Dec open items

1. **E1 is done:**
   - PR #24, merged as `304ba7b`, is on the box (8 Dec 18:34 IST). Both suites pass on the box.
   - From 2026-12-07 the checker scores intraday products to **15:45**; `futures_oi_1m:*` is judged to 15:45 with no
     other change.
   - The live check is today after 15:50 (engine H5).
2. **E2 is done:**
   - Both `futures_oi_1m:*` rows' `change_reason` now carry the 392/377 grid, appended (8 Dec 18:55, read back).
   - `freshness_sla_min` 5 and `session_end_ist` NULL were confirmed.
3. **The `ttl_trdg_vol_raw` comment is corrected:** NSE in contracts, BSE in index units; read back 8 Dec 21:03.
4. **`service_role` arwdDxtm on `futures_oi_eod`: operator RULING (2026-12-09 07:03) — leave it.**
   - It is the Supabase default, the same as on `futures_oi_1m`, and `service_role` bypasses RLS anyway.
   - The engine records it as a known default for a later review of all tables. No SQL.
   - Note: the E4 DDL read-back expected `service_role` (r) only. That expectation, not the database, was wrong.
5. **The 7 Dec empty 15:30 Dhan reply** is filed with engine T25 (vendor zero underlying 15:05–15:30). It is open and
   the engine owns it. Send nothing unless it recurs; if it does, send the time and the raw reply status (no prices).

## H2. Board futures view: your draft, the engine's review (the next step)

1. **Draft** the view SQL as `claude/futoi/futoi_board_view_DRAFT_<date>.md`, with:
   - **Sources:** live (`futures_oi_1m`), the Fyers fallback, and the official day-end (`futures_oi_eod`).
   - **Holds:** the NIFTY near-month intraday direction held back, per your v2 record; basis flagged 15:31–15:45.
   - **Settings:** `security_invoker` stated; revokes from `PUBLIC`, `anon` and `authenticated` by name (rule 26).
   - **Rollback:** a rollback block.
   - **Proof:** a read-back for each guarantee.
2. **Leave out** the Board role, its grants and the nginx route. The engine adds those, per the operator's rulings
   (a)–(c) of 8 Dec. Write them as a "for the engine" section of requirements, not SQL.
3. **The engine** reviews within the same day it lands; the operator applies.

## H3. After-close readings on missed days (your remaining gap)

Low priority, **no build**. Report:
- which days lack the after-close reading (15:55 on the new grid, 15:40 before);
- whether Fyers or the official file can stand in for it;
- whether anything on the Board or in research needs it.

The engine will then rule: close it as "not needed", or plan it.

## Not asked

No change to the live writer, the E4 loader or its timer.
