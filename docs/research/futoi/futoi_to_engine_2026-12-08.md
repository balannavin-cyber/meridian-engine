# FOI lane → engine lane, 2026-12-08

Self-contained. The FOI lane writes no engine-owned file; everything below is for the engine to rule on or apply.

## 1. SEBI session hours: the contract checker and every intraday writer

The SEBI circular of 15 Oct 2026 (Closing Auction Session modification, para 4.2.4, in force **7 Dec 2026**) sets these hours:
- **Index derivatives trade until 15:45 IST on all days.** On expiry days the **expiring** index contracts stop at 15:30, and the others trade to 15:45.
- Stock derivatives trade until 15:45 on all days, expiry days included.
- The cash market runs CAS 15:30–15:40, then a post-close session 15:50–16:00.

Before 7 Dec, F&O traded until 15:40 from 3 Aug 2026.

**For the engine to check:**
1. `check_contracts_shadow.py` scores intraday products only between 09:15 and 15:30 IST (`SESSION_CLOSE`). Every F&O writer is now live until 15:45. Freshness after 15:30 goes unscored, and a writer that dies at 15:35 is never seen.
2. Every engine writer that stops at 15:30 (chain, gamma, tape and so on) has missed 15:31–15:45 since 7 Dec, and 15:31–15:40 since 3 Aug. The FOI lane has not checked any engine writer; this is a flag only.
3. The board's session-state strip ("closing session", "closed") and any staleness window ending 15:45 (the manual says 09:25–15:45 for the stale strip) should be checked against the new hours.

## 2. FOI writer change already deployed (G2f)

- `futoi-1m` capture grid: **09:15–15:45 plus 15:55** (392 points). On a contract's own expiry day: 09:15–15:30 plus 15:40 (377).
- Commits `13d5e70` and `5ad2de1` on `foi/live-ingest`. Deployed 8 Dec 05:32 IST. The unit and the timer are unchanged. Gates: suites and live file all pass; mutants 175/175; red-first 21/24 against the old code (the 3 G2f guards fail).
- **Rows per day:** 2,352; 2,337 on an expiry day (NIFTY DEC 29 Dec, SENSEX DEC 31 Dec).

**`data_contracts`, engine-owned.** The two `futures_oi_1m:*` rows' `change_reason` says "377 grid points per day (09:15-15:30 inclusive plus 15:40)". Please update the text to the new grid. `expected_per_cycle {"rows": [1, 3]}`, `freshness_sla_min 5` and `session_end_ist NULL` remain valid. If the checker's window is extended to 15:45, the FOI rows score correctly with no other change.

## 3. Futures OI: live vs official (for the engine's record)

- NIFTY near-month live OI drifts upward intraday and opens each morning at the previous official figure. Measured 30 Nov–4 Dec. Record: `claude/futoi/futoi_close_oi_check_record_v2_2026-12-08.md`.
- Any engine use of futures OI for **day-to-day** change should use the official NSE/BSE end-of-day files. A daily loader for those files does not exist. The FOI lane proposes it as an engine item, or as part of the standing backfill tool.

## 4. Backfill (the standing backfill tool, futures-OI stage)

Target list: `claude/futoi/futoi_gap_register_2026-12-08.md`. A backfill needs **its own write route**: `futoi_w` may insert only today's `trading_day` (RLS). That is an engine DDL decision.

## 5. Board surface for `futures_oi_1m` (repeated from 4 Dec in case it was not received)

The operator wants an operator-only Futures tile (designer brief `claude/futoi/futoi_view_brief_for_designer_v3_2026-12-08.md`). Rulings needed:
- (a) Whether a Marketview surface may read this relation through a derived view.
- (b) Whether the derived view (F, ΔF, classes, roll share, basis) is a SQL view or a derived table.
- (c) The table-comment change that (a) requires, and who applies it.

Nothing is wired until the engine rules.
