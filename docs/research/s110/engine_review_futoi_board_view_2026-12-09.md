<!-- pk: lane=engine; git=meridian-engine:docs/research/s110/engine_review_futoi_board_view_2026-12-09.md -->
# Engine review: FOI H2 Board futures views, and the H3 ruling (Wed 2026-12-09, from 07:45 IST)

**Reviewed:** `claude/futoi/futoi_board_view_DRAFT_2026-12-09.md` and
`claude/futoi/futoi_h3_postclose_gap_report_2026-12-09.md`.

## 1. H2 verdict: APPROVED with three changes. The operator applies after 16:00 IST today.

**What is right:**
- **No zero-filling:** gaps stay NULL.
- **Fyers fallback:** labelled per minute.
- **NIFTY hold:** the near-month hold covers the classes and ΔF against the previous official close.
- **Expiry day:** the expiring contract is carried at 15:30.
- **Basis:** flagged 15:31–15:45.
- **Day-to-day:** from official figures only.
- **Scope:** latest session only.
- **Access:** revoked by name.
- **Rollback:** included, with read-backs that can fail.

The 9 Dec ruling on `service_role` defaults (leave them) applies to these views as well (your §5.4).

**Change 1: index pre-check (performance).** The minute view joins the grid to `futures_oi_1m` and
`fyers_futures_bars_1m` (about a million rows) on (symbol or underlying, expiry_date, ts). Add this to §3 and stop if
either table has no index leading with those columns:
```sql
SELECT tablename, indexname, indexdef FROM pg_indexes
WHERE schemaname = 'public' AND tablename IN ('futures_oi_1m','fyers_futures_bars_1m','market_spot_snapshots')
ORDER BY 1, 2;
```
R8 stays the deciding check. An execution time over 1 s is a stop: report it, and do not proceed to any grant.

**Change 2: Fyers values are operator-only.** Fyers data is fetched under the operator's own Fyers account. Add one
sentence to the minute view's COMMENT: "Fyers-sourced values (src mixed_fyers) are for the operator only; before any
subscriber release the fallback is removed or Fyers' redistribution terms are confirmed in writing." Operator ruling
(a) says the tile is meant for subscribers later, so this stops a silent leak at that step.

**Change 3: apply time.** Apply after 16:00 IST, so R2 can show the full 784 rows of today. The views do not touch
the capture path; the time is for the read-back only.

**Answers to your §5:**
1. **Role and grant:** the engine adds them when the Board tile is built. Not before: a grant with no reader is an
   exposure with no use. Until then only `postgres` reads the views. Any read-back is through the SQL editor.
2. **Route:** the same as 1. The engine will decide then between the existing operator-gated path and a new one. In
   either case it does not widen `marketview_ro`.
3. **Fyers through definer rights:** covered by change 2.
4. **`service_role`:** yes, the leave-it ruling applies.
5. **No data contracts for views:** agreed.

## 2. H3 ruling: CLOSED as "not needed"

The lane's recommendation is taken:
- The missing after-close readings (7 Dec, all six contracts; 30 Nov, the two FEB contracts) are left unfilled.
- The official file supersedes the after-close read for every day-to-day use.
- The 15:55 read stays in the writer until about five sessions of 15:45 against 15:55 data exist (§5 of the report).
  Dropping it later would be its own gated writer change.

## 3. Next steps

1. **FOI lane:**
   - fold in changes 1 and 2;
   - re-post as `futoi_board_view_FINAL_2026-12-09.md`;
   - delete the DRAFT after the FINAL is up.
2. **Operator:** apply the FINAL after 16:00 IST and paste the read-backs (R1–R8 plus the index pre-check).
3. **Engine:** reads the results and closes H2 on them.
