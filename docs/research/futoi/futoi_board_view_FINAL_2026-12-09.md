# H2: Board futures views — SQL FINAL (9 Dec 2026)

**Lane:** FOI · **Asked by:** `claude/engine_to_futoi_2026-12-09.md` §H2 · **Reviewed:** `claude/engine_review_futoi_board_view_2026-12-09.md` (approved with changes) · **Status:** FINAL. The operator applies **after 16:00 IST** and pastes the read-backs. The engine adds the role, grant and route later, when the Board tile is built (section 5).

**Changes from the DRAFT (`claude/futoi/futoi_board_view_DRAFT_2026-12-09.md`, superseded):**

| Review item | Where it lands |
|---|---|
| Change 1: index pre-check, and over 1 s at R8 is a stop | §3 P3 (new), with its stop rule. R8's expected result in §6 is now a stop condition. |
| Change 2: Fyers values are operator-only | One sentence added to the COMMENT on `v_futoi_board_minute` (§4). The COMMENT's doc reference now points to this FINAL. |
| Change 3: apply after 16:00 IST | §4 header and §6 R2. |
| Answers to §5 | §5 now records the engine's answers in place of the questions. |

The view SQL itself is unchanged from the reviewed DRAFT. Only the two COMMENT strings differ.

## 1. What the two views give the Board

| View | Grain | Sources | Use on the Board |
|---|---|---|---|
| `v_futoi_board_minute` | one row per symbol per grid minute of the **latest session** (09:15–15:45, then 15:55) | `futures_oi_1m` (live), `fyers_futures_bars_1m` (fallback per contract-minute, labelled), `futures_oi_eod` (previous official close), `market_spot_snapshots` (basis) | Read, Changes, intraday deep dive |
| `v_futoi_board_day` | one row per symbol per session, **last 25 sessions** | `futures_oi_eod` only (official, reconciled) | day class, history strip, previous-close context |

Columns of `v_futoi_board_minute`:
- `F` (all contracts, in contracts) and `F1` (near);
- the near price;
- ΔF since the open and over 15/30/60 minutes (plus %);
- ΔP over the same windows;
- `class_15/30/60`;
- `class_state`, `direction_held` and `held_reason`;
- the previous official F, ΔF against it, and `prev_official_state`;
- `roll_share` and `in_roll_week`;
- `spot`, `basis` and `basis_state`;
- per-minute `src` (`live` / `mixed_fyers` / `gap`), `n_present`, `includes_closed_contract`, `near_closed`, `post_close`.

## 2. Guarantees, and where each is enforced

| # | Guarantee | Mechanism | Proof (section 6) |
|---|---|---|---|
| G1 | Gaps are gaps, never zero | F is NULL when any contract lacks a value for the minute; deltas propagate NULL; no carry-forward except G4 | R3 |
| G2 | Fallback is labelled | per contract-minute: live, else the Fyers bar for the same minute, else gap; the minute's `src` says `mixed_fyers` when any contract came from Fyers | R3, test T3 |
| G2a | Fyers values are operator-only | the COMMENT on the minute view says so; before any subscriber release the fallback is removed or Fyers' redistribution terms are confirmed in writing (engine review, change 2) | §4 COMMENT |
| G3 | NIFTY near-month intraday direction held (v2 record) | for NIFTY: `class_*` NULL, `class_state = held_nifty_near_drift`, `d_f_prev_official` NULL with `prev_official_state = held_nifty_near_drift`; the raw ΔF columns stay for the operator's deep dive, flagged by `direction_held` | R4 |
| G4 | Expiry day (SEBI para 4.2.4) | on its own expiry day the expiring contract is `closed` from 15:31, carried at its 15:30 value (`includes_closed_contract`, `near_closed`); classes and basis for that minute become `near_closed` | test T4 |
| G5 | Basis flagged 15:31–15:45 | `basis_state = cash_auction` (the cash index is in the closing auction, para 4.2.1); `post_close` at 15:55; `no_spot` when no spot was captured in the 5 minutes to the read | R5 |
| G6 | Post-close point is not a session minute | 15:55: `post_close`, windowed deltas and classes NULL | test T5 |
| G7 | Day-to-day uses official figures only | `v_futoi_board_day` reads `futures_oi_eod` only; `d_f` NULL with `day_state = expiry_settled` on the session after a contract expired | R7 |
| G8 | Not-yet minutes are not gaps | the minute view includes only minutes whose :30 read is due (`ts <= now() − 35 s`); before 09:15 it shows the previous session | R2 |
| G9 | Definer rights, nothing public | `security_invoker = false` (the Board role gets the views, never the base tables); `REVOKE ALL … FROM PUBLIC, anon, authenticated` | R1 |
| G10 | Latest-only scope (ADR-021), and fast | latest `trading_day` via `ix_futures_oi_1m_trading_day`; day view capped at 25 sessions; join indexes checked before apply (P3); over 1 s is a stop | P3, R8 |

Classes come from the signs of ΔP and ΔF over the window. The "flat" and "strong" thresholds (time-slot medians) are **not measured**, so only an exact zero reads `flat`, and `strong` is never emitted. This is the brief's named-state rule.

## 3. Pre-checks before apply (each in its own execution; stop on any miss)

Types come from the real catalogue (the E4 42804 lesson).

**P1: column types**

```sql
SELECT table_name, column_name, data_type FROM information_schema.columns
WHERE table_schema = 'public'
  AND ((table_name = 'market_spot_snapshots' AND column_name IN ('ts','symbol','spot'))
    OR (table_name = 'fyers_futures_bars_1m' AND column_name IN ('underlying','expiry_date','ts','oi','close'))
    OR (table_name = 'futures_oi_eod' AND column_name IN ('trade_date','symbol','expiry_date','lot_size','oi_units','close_price')))
ORDER BY 1, 2;
```

**P2: spot symbol spellings**

```sql
SELECT symbol, count(*) AS n, max(ts) AS last_ts FROM public.market_spot_snapshots
WHERE ts > now() - interval '3 days' GROUP BY 1 ORDER BY 1;
```

**P3: join indexes (engine review, change 1)**

```sql
SELECT tablename, indexname, indexdef FROM pg_indexes
WHERE schemaname = 'public' AND tablename IN ('futures_oi_1m','fyers_futures_bars_1m','market_spot_snapshots')
ORDER BY 1, 2;
```

**Expected:**

**P1.**
- `market_spot_snapshots`: `ts` timestamptz, `symbol` text, `spot` numeric.
- `fyers_futures_bars_1m`: `underlying` text, `expiry_date` date, `ts` timestamptz, `oi` bigint, `close` numeric.
- `futures_oi_eod`: as applied.
- **Stop** on any type that differs. Report it and the SQL is corrected before apply.

**P2.**
- Symbols exactly `NIFTY` and `SENSEX`.
- Basis joins on those spellings. **Stop** on any other spelling; the SQL is corrected before apply.

**P3.** Each table needs an index whose leading columns are the view's join keys. The order among them does not matter, because the join is equality on all three.

| Table | Required leading columns | If missing |
|---|---|---|
| `futures_oi_1m` | `symbol`, `expiry_date`, `ts` | **stop**: report, do not apply |
| `fyers_futures_bars_1m` | `underlying`, `expiry_date`, `ts` | **stop**: report, do not apply |
| `market_spot_snapshots` | `symbol`, `ts` (the lateral latest-spot lookup) | not a stop; note it for R8 |

The unique key of each table usually serves (for example, a unique index on `(ts, symbol, expiry_date)`). A missing index gets its own engine-reviewed DDL; it is not added inside this apply.

## 4. Forward SQL (operator, SQL editor, as postgres, ONE execution, after 16:00 IST and after P1–P3 pass)

```sql
-- FOI H2: Board futures views (FINAL, engine-reviewed 9 Dec). Operator applies as postgres, ONE execution, after 16:00 IST.
-- No role, grant or route here: the engine adds them when the Board tile is built (engine review §1, answers 1-2).
-- Revokes by name per rule 26.

BEGIN;

DO $v$ BEGIN
  IF current_user <> 'postgres' THEN
    RAISE EXCEPTION 'futoi board views: apply as postgres, not %', current_user;
  END IF;
END $v$;

-- --------------------------------------------------------------------------------------------
-- 1. Intraday: the latest session in futures_oi_1m, one row per symbol per grid minute.
-- --------------------------------------------------------------------------------------------
CREATE VIEW public.v_futoi_board_minute
WITH (security_invoker = false)   -- definer rights: the Board role is granted this view only, never the base tables
AS
WITH d AS (
    SELECT max(trading_day) AS day FROM public.futures_oi_1m
),
grid AS (   -- union grid, identical every day: 09:15..15:45 every minute, then the post-close point 15:55
    SELECT ((d.day::timestamp + time '09:15' + n * interval '1 minute') AT TIME ZONE 'Asia/Kolkata') AS ts, n AS idx
    FROM d, generate_series(0, 390) AS n
    UNION ALL
    SELECT ((d.day::timestamp + time '15:55') AT TIME ZONE 'Asia/Kolkata'), 391 FROM d
),
gridp AS (   -- only minutes whose :30 read is already due; later minutes are "not yet", not gaps
    SELECT * FROM grid WHERE ts <= now() - interval '35 seconds'
),
contracts AS (   -- the contracts the live writer resolved for the day
    SELECT DISTINCT f.symbol, f.expiry_date, f.lot_size, (f.expiry_date = d.day) AS expiring
    FROM public.futures_oi_1m f, d
    WHERE f.trading_day = d.day
),
ranked AS (
    SELECT c.*, row_number() OVER (PARTITION BY c.symbol ORDER BY c.expiry_date) AS rnk FROM contracts c
),
cm AS (   -- contract x minute: live row, else the Fyers bar for the same minute, else gap
    SELECT r.symbol, r.expiry_date, r.lot_size, r.expiring, r.rnk, g.ts, g.idx,
           ((g.ts AT TIME ZONE 'Asia/Kolkata')::time) AS t,
           -- SEBI para 4.2.4: on its own expiry day the expiring contract stops at 15:30. From 15:31 it is shown as
           -- closed at its 15:30 value (its 15:40 post-close read stays in futures_oi_1m for research only).
           (r.expiring AND (g.ts AT TIME ZONE 'Asia/Kolkata')::time > time '15:30') AS closed_now,
           l.oi AS live_oi, l.ltp AS live_px, fb.oi AS fy_oi, fb.close AS fy_px
    FROM ranked r
    CROSS JOIN gridp g
    LEFT JOIN public.futures_oi_1m l
           ON l.symbol = r.symbol AND l.expiry_date = r.expiry_date AND l.ts = g.ts
    LEFT JOIN public.fyers_futures_bars_1m fb
           ON fb.underlying = r.symbol AND fb.expiry_date = r.expiry_date AND fb.ts = g.ts
),
frozen AS (   -- the expiring contract's value at its 15:30 close, carried after 15:30 on its expiry day
    SELECT symbol, expiry_date, coalesce(live_oi, fy_oi) AS oi, coalesce(live_px, fy_px) AS px
    FROM cm WHERE expiring AND t = time '15:30'
),
cv AS (
    SELECT cm.*,
           CASE WHEN NOT cm.closed_now THEN coalesce(cm.live_oi, cm.fy_oi) ELSE fz.oi END AS oi,
           CASE WHEN NOT cm.closed_now THEN coalesce(cm.live_px, cm.fy_px) ELSE fz.px END AS px,
           CASE WHEN cm.closed_now THEN 'closed'
                WHEN cm.live_oi IS NOT NULL THEN 'live'
                WHEN cm.fy_oi IS NOT NULL THEN 'fyers'
                ELSE 'gap' END AS src
    FROM cm LEFT JOIN frozen fz ON fz.symbol = cm.symbol AND fz.expiry_date = cm.expiry_date
),
sm AS (   -- symbol x minute
    SELECT symbol, ts, idx, min(t) AS t,
           count(*) AS n_contracts,
           count(*) FILTER (WHERE oi IS NOT NULL) AS n_present,
           CASE WHEN count(*) FILTER (WHERE oi IS NULL) = 0
                THEN sum(oi::numeric / lot_size) END AS f_contracts,                         -- NULL if any contract is missing: a gap, never a partial sum
           max(oi::numeric / lot_size) FILTER (WHERE rnk = 1) AS f1_contracts,
           max(oi::numeric / lot_size) FILTER (WHERE rnk = 2) AS f2_contracts,
           max(px) FILTER (WHERE rnk = 1) AS near_px,
           min(expiry_date) AS near_expiry,
           bool_or(src = 'closed' AND rnk = 1) AS near_closed,
           bool_or(src = 'closed') AS includes_closed_contract,
           CASE WHEN bool_or(src = 'gap') THEN 'gap'
                WHEN bool_or(src = 'fyers') THEN 'mixed_fyers'
                ELSE 'live' END AS src
    FROM cv GROUP BY symbol, ts, idx
),
w AS (
    SELECT sm.*,
           first_value(f_contracts) OVER (PARTITION BY symbol ORDER BY idx) AS f_open,
           first_value(near_px)     OVER (PARTITION BY symbol ORDER BY idx) AS px_open,
           lag(f_contracts, 15) OVER (PARTITION BY symbol ORDER BY idx) AS f_m15,
           lag(f_contracts, 30) OVER (PARTITION BY symbol ORDER BY idx) AS f_m30,
           lag(f_contracts, 60) OVER (PARTITION BY symbol ORDER BY idx) AS f_m60,
           lag(near_px, 15) OVER (PARTITION BY symbol ORDER BY idx) AS p_m15,
           lag(near_px, 30) OVER (PARTITION BY symbol ORDER BY idx) AS p_m30,
           lag(near_px, 60) OVER (PARTITION BY symbol ORDER BY idx) AS p_m60
    FROM sm
),
prev_off AS (   -- previous official day-end F per symbol (futures_oi_eod), with the expiry-settled state
    SELECT e.symbol, e.trade_date,
           sum(e.oi_units::numeric / e.lot_size) AS f_prev,
           bool_or(e.expiry_date = e.trade_date) AS prev_was_expiry_day
    FROM public.futures_oi_eod e, d
    WHERE e.trade_date = (SELECT max(trade_date) FROM public.futures_oi_eod x
                          WHERE x.symbol = e.symbol AND x.trade_date < d.day)
    GROUP BY e.symbol, e.trade_date
),
x AS (
    SELECT w.*, d.day AS trading_day,
           (w.idx = 391) AS post_close,
           (w.symbol = 'NIFTY') AS direction_held,
           w.f_contracts - w.f_open AS d_f_open,
           CASE WHEN w.idx < 391 THEN w.f_contracts - w.f_m15 END AS d_f_15,
           CASE WHEN w.idx < 391 THEN w.f_contracts - w.f_m30 END AS d_f_30,
           CASE WHEN w.idx < 391 THEN w.f_contracts - w.f_m60 END AS d_f_60,
           w.near_px - w.px_open AS d_p_open,
           CASE WHEN w.idx < 391 THEN w.near_px - w.p_m15 END AS d_p_15,
           CASE WHEN w.idx < 391 THEN w.near_px - w.p_m30 END AS d_p_30,
           CASE WHEN w.idx < 391 THEN w.near_px - w.p_m60 END AS d_p_60,
           po.trade_date AS prev_official_date,
           po.f_prev AS f_prev_official,
           CASE WHEN po.trade_date IS NULL THEN 'official_missing'
                WHEN po.prev_was_expiry_day THEN 'expiry_settled'
                WHEN w.symbol = 'NIFTY' THEN 'held_nifty_near_drift'   -- live F vs official F carries the intraday drift
                ELSE 'ok' END AS prev_official_state,
           (w.near_expiry - d.day) <= 7 AS in_roll_week,
           CASE WHEN w.f1_contracts + w.f2_contracts > 0
                THEN w.f2_contracts / (w.f1_contracts + w.f2_contracts) END AS roll_share,
           sp.spot
    FROM w CROSS JOIN d
    LEFT JOIN prev_off po ON po.symbol = w.symbol
    LEFT JOIN LATERAL (   -- latest spot captured within the 5 minutes up to this minute's :30 read
        SELECT s.spot FROM public.market_spot_snapshots s
        WHERE s.symbol = w.symbol
          AND s.ts <= w.ts + interval '30 seconds'
          AND s.ts >  w.ts - interval '270 seconds'
        ORDER BY s.ts DESC LIMIT 1
    ) sp ON true
)
SELECT
    trading_day, symbol, ts, to_char(t, 'HH24:MI') AS t_ist, post_close,
    n_contracts, n_present, src, includes_closed_contract,
    round(f_contracts, 2) AS f_contracts, round(f1_contracts, 2) AS f1_contracts,
    near_expiry, near_px, near_closed,
    round(d_f_open, 2) AS d_f_open,
    round(100 * d_f_open / nullif(f_open, 0), 3) AS d_f_open_pct,
    round(d_f_15, 2) AS d_f_15, round(d_f_30, 2) AS d_f_30, round(d_f_60, 2) AS d_f_60,
    d_p_open, d_p_15, d_p_30, d_p_60,
    -- class from the signs of dP and dF over the window; thresholds for "flat"/"strong" are not measured, so
    -- only an exact zero reads "flat" and "strong" is never emitted (named state in class_state)
    CASE WHEN class_state <> 'ok' THEN NULL ELSE
         CASE WHEN d_f_15 IS NULL OR d_p_15 IS NULL THEN NULL
              WHEN d_f_15 > 0 AND d_p_15 > 0 THEN 'long_buildup'
              WHEN d_f_15 < 0 AND d_p_15 > 0 THEN 'short_covering'
              WHEN d_f_15 > 0 AND d_p_15 < 0 THEN 'short_buildup'
              WHEN d_f_15 < 0 AND d_p_15 < 0 THEN 'long_unwinding'
              ELSE 'flat' END END AS class_15,
    CASE WHEN class_state <> 'ok' THEN NULL ELSE
         CASE WHEN d_f_30 IS NULL OR d_p_30 IS NULL THEN NULL
              WHEN d_f_30 > 0 AND d_p_30 > 0 THEN 'long_buildup'
              WHEN d_f_30 < 0 AND d_p_30 > 0 THEN 'short_covering'
              WHEN d_f_30 > 0 AND d_p_30 < 0 THEN 'short_buildup'
              WHEN d_f_30 < 0 AND d_p_30 < 0 THEN 'long_unwinding'
              ELSE 'flat' END END AS class_30,
    CASE WHEN class_state <> 'ok' THEN NULL ELSE
         CASE WHEN d_f_60 IS NULL OR d_p_60 IS NULL THEN NULL
              WHEN d_f_60 > 0 AND d_p_60 > 0 THEN 'long_buildup'
              WHEN d_f_60 < 0 AND d_p_60 > 0 THEN 'short_covering'
              WHEN d_f_60 > 0 AND d_p_60 < 0 THEN 'short_buildup'
              WHEN d_f_60 < 0 AND d_p_60 < 0 THEN 'long_unwinding'
              ELSE 'flat' END END AS class_60,
    class_state,
    direction_held,
    CASE WHEN direction_held THEN 'NIFTY near-month live OI drifts upward intraday and is reset to the official figure overnight (claude/futoi/futoi_close_oi_check_record_v2_2026-12-08.md); intraday OI direction held from the Read and the classes' END AS held_reason,
    prev_official_date, round(f_prev_official, 2) AS f_prev_official,
    CASE WHEN prev_official_state = 'ok' THEN round(f_contracts - f_prev_official, 2) END AS d_f_prev_official,
    prev_official_state,
    in_roll_week, round(roll_share, 4) AS roll_share,
    spot,
    CASE WHEN basis_state IN ('ok', 'cash_auction') THEN near_px - spot END AS basis,
    basis_state
FROM (
    SELECT x.*,
           CASE WHEN post_close THEN 'post_close'
                WHEN near_closed THEN 'near_closed'
                WHEN src = 'gap' THEN 'gap'
                WHEN direction_held THEN 'held_nifty_near_drift'
                ELSE 'ok' END AS class_state,
           CASE WHEN post_close THEN 'post_close'
                WHEN near_closed THEN 'near_closed'
                WHEN t > time '15:30' THEN 'cash_auction'      -- 15:31-15:45: cash index in the closing auction (SEBI para 4.2.1); flagged, not a normal value
                WHEN spot IS NULL OR near_px IS NULL THEN 'no_spot'
                ELSE 'ok' END AS basis_state
    FROM x
) y;

COMMENT ON VIEW public.v_futoi_board_minute IS
'FOI H2. Board futures, intraday: the latest session in futures_oi_1m, one row per symbol per grid minute (09:15-15:45 and 15:55). Per contract: live row, else the Fyers bar for the minute (src mixed_fyers), else gap; F is NULL when any contract is missing (a gap, never zero). On a contract''s own expiry day it is carried at its 15:30 value after 15:30 (includes_closed_contract). NIFTY: intraday direction held (classes NULL, class_state held_nifty_near_drift). Basis flagged cash_auction 15:31-15:45. Classes from signs only; flat/strong thresholds not measured. Fyers-sourced values (src mixed_fyers) are for the operator only; before any subscriber release the fallback is removed or Fyers'' redistribution terms are confirmed in writing. Operator-only: Board role SELECT on this view only (engine). claude/futoi/futoi_board_view_FINAL_2026-12-09.md';

-- --------------------------------------------------------------------------------------------
-- 2. Day-to-day: official day-end OI (futures_oi_eod), the last 25 sessions per symbol.
-- --------------------------------------------------------------------------------------------
CREATE VIEW public.v_futoi_board_day
WITH (security_invoker = false)
AS
WITH e AS (
    SELECT trade_date, symbol, expiry_date, oi_units::numeric / lot_size AS c, close_price,
           row_number() OVER (PARTITION BY symbol, trade_date ORDER BY expiry_date) AS rnk
    FROM public.futures_oi_eod
),
day AS (
    SELECT symbol, trade_date,
           sum(c) AS f_contracts,
           max(c) FILTER (WHERE rnk = 1) AS f1_contracts,
           max(c) FILTER (WHERE rnk = 2) AS f2_contracts,
           min(expiry_date) AS near_expiry,
           count(*) AS n_contracts,
           bool_or(expiry_date = trade_date) AS expiry_day
    FROM e GROUP BY symbol, trade_date
),
near AS (   -- the near contract's close today and the SAME contract's close on the previous session
    SELECT d.symbol, d.trade_date, en.close_price AS near_close,
           (SELECT ep.close_price FROM public.futures_oi_eod ep
             WHERE ep.symbol = d.symbol AND ep.expiry_date = d.near_expiry AND ep.trade_date < d.trade_date
             ORDER BY ep.trade_date DESC LIMIT 1) AS near_prev_close
    FROM day d JOIN e en ON en.symbol = d.symbol AND en.trade_date = d.trade_date AND en.rnk = 1
),
z AS (
    SELECT d.*, n.near_close, n.near_prev_close,
           lag(d.f_contracts) OVER (PARTITION BY d.symbol ORDER BY d.trade_date) AS f_prev,
           lag(d.expiry_day)  OVER (PARTITION BY d.symbol ORDER BY d.trade_date) AS prev_expiry_day,
           lag(d.trade_date)  OVER (PARTITION BY d.symbol ORDER BY d.trade_date) AS prev_date,
           row_number() OVER (PARTITION BY d.symbol ORDER BY d.trade_date DESC) AS recency
    FROM day d JOIN near n USING (symbol, trade_date)
)
SELECT trade_date, symbol, n_contracts, near_expiry,
       round(f_contracts, 2) AS f_contracts, round(f1_contracts, 2) AS f1_contracts,
       near_close, near_prev_close,
       prev_date,
       CASE WHEN f_prev IS NULL THEN 'no_previous'
            WHEN prev_expiry_day THEN 'expiry_settled'
            ELSE 'ok' END AS day_state,
       CASE WHEN f_prev IS NOT NULL AND NOT prev_expiry_day THEN round(f_contracts - f_prev, 2) END AS d_f,
       CASE WHEN f_prev IS NOT NULL AND NOT prev_expiry_day THEN round(100 * (f_contracts - f_prev) / nullif(f_prev, 0), 3) END AS d_f_pct,
       near_close - near_prev_close AS d_p,
       CASE WHEN f_prev IS NULL OR prev_expiry_day OR near_prev_close IS NULL THEN NULL
            WHEN f_contracts - f_prev > 0 AND near_close - near_prev_close > 0 THEN 'long_buildup'
            WHEN f_contracts - f_prev < 0 AND near_close - near_prev_close > 0 THEN 'short_covering'
            WHEN f_contracts - f_prev > 0 AND near_close - near_prev_close < 0 THEN 'short_buildup'
            WHEN f_contracts - f_prev < 0 AND near_close - near_prev_close < 0 THEN 'long_unwinding'
            ELSE 'flat' END AS day_class,
       (near_expiry - trade_date) <= 7 AS in_roll_week,
       CASE WHEN f1_contracts + f2_contracts > 0 THEN round(f2_contracts / (f1_contracts + f2_contracts), 4) END AS roll_share
FROM z
WHERE recency <= 25;

COMMENT ON VIEW public.v_futoi_board_day IS
'FOI H2. Board futures, day-to-day: official day-end OI (futures_oi_eod, NSE/BSE UDiFF), last 25 sessions per symbol. d_f is NULL with day_state expiry_settled on the session after a contract expired (F loses the settled contract). day_class from signs only. No intraday hold applies: official figures are reconciled. Operator-only: Board role SELECT on this view only (engine). claude/futoi/futoi_board_view_FINAL_2026-12-09.md';

-- Rule 26: revoke by name from all three (Supabase grants new objects to anon/authenticated by name).
REVOKE ALL ON public.v_futoi_board_minute FROM PUBLIC, anon, authenticated;
REVOKE ALL ON public.v_futoi_board_day    FROM PUBLIC, anon, authenticated;

COMMIT;
```

## 5. Engine rulings (review of 9 Dec, §1 answers)

1. **Role and grant:** the engine adds them when the Board tile is built, not before; a grant with no reader is an exposure with no use. Until then only `postgres` reads the views, and every read-back is through the SQL editor.
2. **Route:** decided at the same time, either the existing operator-gated path or a new one. In either case `marketview_ro` is not widened.
3. **Fyers through definer rights:** covered by the COMMENT sentence (G2a). Before any subscriber release, the fallback is removed or Fyers' redistribution terms are confirmed in writing.
4. **`service_role` defaults:** the 9 Dec leave-it ruling applies. R1 may show `service_role` in the ACL; that is expected.
5. **Data contracts for views:** none.

## 6. Read-back after apply (each in its own execution)

```sql
-- R1 settings and access
SELECT c.relname, c.reloptions::text AS options, c.relacl::text AS acl,
       (c.relacl::text ~ '(^|[{,])=') AS has_public_entry,
       has_table_privilege('anon', c.oid, 'SELECT') AS anon_select,
       has_table_privilege('authenticated', c.oid, 'SELECT') AS authenticated_select
FROM pg_class c JOIN pg_namespace n ON n.oid = c.relnamespace
WHERE n.nspname = 'public' AND c.relname IN ('v_futoi_board_minute', 'v_futoi_board_day') ORDER BY 1;
```

```sql
-- R2 shape
SELECT count(*) AS rows, count(DISTINCT symbol) AS symbols, min(t_ist) AS first_t, max(t_ist) AS last_t, max(trading_day) AS day FROM public.v_futoi_board_minute;
```

```sql
-- R3 gaps are gaps
SELECT count(*) FILTER (WHERE src = 'gap' AND f_contracts IS NOT NULL) AS gap_with_value,
       count(*) FILTER (WHERE f_contracts = 0) AS zero_f FROM public.v_futoi_board_minute;
```

```sql
-- R4 NIFTY hold
SELECT count(*) FILTER (WHERE class_15 IS NOT NULL OR class_30 IS NOT NULL OR class_60 IS NOT NULL OR d_f_prev_official IS NOT NULL) AS nifty_unheld
FROM public.v_futoi_board_minute WHERE symbol = 'NIFTY';
```

```sql
-- R5 basis flag
SELECT count(*) AS unflagged_late FROM public.v_futoi_board_minute
WHERE t_ist BETWEEN '15:31' AND '15:45' AND basis_state NOT IN ('cash_auction', 'near_closed');
```

```sql
-- R6 hand check at 11:00 (no expiry carry at that minute): view F equals the live rows summed by hand
SELECT v.symbol, v.src, v.f_contracts AS view_f,
       (SELECT round(sum(f.oi::numeric / f.lot_size), 2) FROM public.futures_oi_1m f
         WHERE f.symbol = v.symbol AND f.ts = v.ts) AS hand_f
FROM public.v_futoi_board_minute v WHERE v.t_ist = '11:00' ORDER BY 1;
```

```sql
-- R7 day view against the official rows by hand, last day
SELECT v.symbol, v.trade_date, v.f_contracts AS view_f,
       (SELECT round(sum(e.oi_units::numeric / e.lot_size), 2) FROM public.futures_oi_eod e
         WHERE e.symbol = v.symbol AND e.trade_date = v.trade_date) AS hand_f, v.day_state, v.day_class
FROM public.v_futoi_board_day v WHERE v.trade_date = (SELECT max(trade_date) FROM public.futures_oi_eod) ORDER BY 1;
```

```sql
-- R8 timing (the deciding performance check)
EXPLAIN (ANALYZE, BUFFERS, SUMMARY ON, TIMING OFF) SELECT * FROM public.v_futoi_board_minute;
```

**Expected:**
- **R1:** both views show `{security_invoker=false}`; `has_public_entry` f; `anon_select` f; `authenticated_select` f. The ACL holds `postgres`, and may also hold `service_role` (§5.4).
- **R2:** applied after 16:00 IST, 784 rows (2 × 392), 09:15–15:55, today's date.
- **R3:** both counts 0.
- **R4:** 0.
- **R5:** 0.
- **R6:** `view_f = hand_f` for both symbols, with `src` live.
- **R7:** `view_f = hand_f`. Before the 17:15 E4 load the last official day is 8 Dec. That is fine for this check.
- **R8:** `Execution Time` well under 1 s. **Over 1 s is a stop.** Report it with the plan, and do not proceed to any grant. The engine decides between the rollback (§7) and an index. The PostgREST ceiling is 8 s (ADR-021).

## 7. Rollback

```sql
BEGIN;
DROP VIEW IF EXISTS public.v_futoi_board_minute;
DROP VIEW IF EXISTS public.v_futoi_board_day;
COMMIT;
```

The views hold no data, so the rollback loses nothing. No grant exists yet (§5.1), so nothing depends on them. Once the engine adds the Board grant, it must drop that first.

## 8. Tested before sending (local PostgreSQL 16, not production)

The test used stub tables built from the repo's DDL for `futures_oi_1m` (`sql/2026-11-30_futoi_futures_oi_1m.sql`), the FINAL E4 DDL for `futures_oi_eod`, the November loader's column list for `fyers_futures_bars_1m`, and `sql/meridian_spot_timeline_engine_v1.sql` for `market_spot_snapshots`, plus `anon` and `authenticated` roles. The test day was synthetic: an expiry day for the NIFTY near contract, with rising OI, a live gap on SENSEX JAN at 10:00 and 10:01, a Fyers bar for 10:01 only, spot captured to 15:30, and official day-end rows including a SENSEX contract that expired the session before.

| Test | Result |
|---|---|
| T1 apply, all 8 read-backs | pass; R6/R7 hand sums equal |
| T2 shape | 784 rows, 09:15–15:55 |
| T3 gap and fallback | 10:00 `gap`, F NULL; 10:01 `mixed_fyers`, F = 1,846 + 226 + 66 = 2,138 (by hand) |
| T4 expiry day | 15:30 normal; 15:31–15:45 `near_closed`, `includes_closed_contract`; F carries the expiring contract's 15:30 value |
| T5 15:55 | `post_close`; 15-, 30- and 60-minute deltas and classes NULL; ΔF since the open kept |
| T6 NIFTY hold | 0 unheld values (classes and ΔF against the previous official close) |
| T7 basis | `ok` 09:15–15:30, `cash_auction` 15:31–15:45, `post_close` 15:55 |
| T8 day view | `expiry_settled` on the session after the SENSEX expiry, ΔF NULL; ΔP against the same contract's previous close (850 by hand) |
| T9 rollback | both views dropped |

**Two defects found and fixed in testing (before the DRAFT):**
- On the expiry day the expiring contract's 15:40 post-close read made 15:40 look open. Now every minute after 15:30 is `closed` for it.
- NIFTY's ΔF against the previous official close was not held. It now is.

The FINAL changes only COMMENT strings, so T1–T9 stand. The planner timing on the stub (9.8 ms) says nothing about production, where `fyers_futures_bars_1m` holds about a million rows; P3 and R8 are the real checks.
