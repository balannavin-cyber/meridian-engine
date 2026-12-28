-- MR-DATA step 5 (engine ruling of 28 Dec 2026, ~08:15 IST, point d). PROPOSED: for the engine's review. NOT to be applied before its word.
-- Supabase SQL editor, as postgres, one execution. Creates ONE new table of the data lane's own. No existing table or row is touched.
-- One row = one index, one 5-minute mark, one expiry (rank 1 = front, 2 = next), one build.
-- The table takes only NIFTY, June 2025. Each later month needs its own SQL, accepted first: so no reserved, hold-out or reserve day can enter by mistake.
-- Reads: merdian_ro. Writes: data1_w (insert only, no update or delete), which stays switched off except for a load.
-- Undo: DROP TABLE public.data1_series_5m;
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
END $v$;

CREATE TABLE public.data1_series_5m (
    -- which reading
    symbol            text        NOT NULL,
    ts                timestamptz NOT NULL,                      -- the mark, true UTC
    trade_date        date        NOT NULL,                      -- IST
    expiry_date       date        NOT NULL,
    expiry_rank       smallint    NOT NULL,
    minutes_to_stop   integer     NOT NULL,                      -- to the contract's own stop
    build_id          text        NOT NULL,                      -- name of the build; code_sha256 says which code
    code_sha256       text        NOT NULL,
    -- where every input came from, and how old it is
    chain_source      text        NOT NULL,
    chain_bar_ts      timestamptz NOT NULL,                      -- start of the latest option bar used
    last_trade_ts     timestamptz NOT NULL,                      -- start of the latest bar WITH a trade
    spot              numeric     NOT NULL,
    spot_source       text        NOT NULL,
    spot_bar_ts       timestamptz NOT NULL,
    fwd_oldest_trade_ts timestamptz,                             -- the oldest trade behind the forward
    prev_close_ts     timestamptz,                               -- the bar behind the previous close; blank if the contract had none
    n_legs            integer     NOT NULL,
    n_legs_no_bar     integer     NOT NULL,                      -- legs with no bar yet that day
    carried_oi_pct    real        NOT NULL,                      -- their share of the open interest, carried from an earlier session
    oldest_carry_date date,
    -- open interest
    call_oi           bigint      NOT NULL,
    put_oi            bigint      NOT NULL,
    call_oi_chg       bigint,                                    -- since the previous close; blank before 10:00
    put_oi_chg        bigint,
    max_pain          numeric,
    put_wall          numeric,                                   -- full-day window, 1.5 x spot x ATM IV x sqrt(max(dte,1)/252)
    call_wall         numeric,
    wall_window_pts   real,
    put_wall_stop     numeric,                                   -- expiry day only: ADR-034 window, from last trades
    call_wall_stop    numeric,
    wall_stop_window_pts real,
    wall_stop_status  text,
    -- the solve, on our own forward
    solve_status      text        NOT NULL,
    forward           double precision,
    atm_iv            real,                                      -- % a year
    skew_put          real,                                      -- volatility points, 2 % below the forward less ATM
    skew_call         real,
    front_less_next   real,                                      -- on the front row
    exp_move_pts      real,
    -- gamma: front only
    gross_band_cr     double precision,
    net_cr            double precision,
    net_sign          smallint,                                  -- blank where NET_SMALL
    gross_top_share   real,
    pin_strike        numeric,
    pin_runner_up_pct real,                                      -- runner-up's gross as % of the leader's
    filled_share_pct  real,
    -- delta book
    dex_net_cr        double precision,
    dex_gross_cr      double precision,
    labels            text[]      NOT NULL DEFAULT '{}',
    loaded_at         timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (symbol, ts, expiry_rank, build_id),

    CONSTRAINT data1_series_window CHECK (symbol = 'NIFTY' AND trade_date BETWEEN date '2025-06-01' AND date '2025-06-30'),
    CONSTRAINT data1_series_rank CHECK (expiry_rank IN (1, 2) AND expiry_date >= trade_date),
    CONSTRAINT data1_series_mark CHECK (extract(epoch FROM ts)::bigint % 300 = 0 AND (ts AT TIME ZONE 'Asia/Kolkata')::date = trade_date
        AND (ts AT TIME ZONE 'Asia/Kolkata')::time BETWEEN time '09:20' AND time '15:10'),
    CONSTRAINT data1_series_no_future CHECK (chain_bar_ts + interval '1 minute' <= ts AND spot_bar_ts + interval '1 minute' <= ts AND last_trade_ts <= chain_bar_ts
        AND spot_bar_ts >= ts - interval '5 minutes' AND (fwd_oldest_trade_ts IS NULL OR fwd_oldest_trade_ts BETWEEN ts - interval '5 minutes' AND ts - interval '1 minute')
        AND (prev_close_ts IS NULL OR (prev_close_ts AT TIME ZONE 'Asia/Kolkata')::date < trade_date)
        AND (chain_bar_ts AT TIME ZONE 'Asia/Kolkata')::date = trade_date AND (oldest_carry_date IS NULL OR oldest_carry_date < trade_date)),
    CONSTRAINT data1_series_sources CHECK (chain_source IN ('hist_option_bars_1m', 'fyers_chain_bars_1m', 'option_chain_snapshots', 'data1_next_expiry_fill')
        AND spot_source IN ('hist_spot_bars_1m', 'fyers_index_candles', 'option_chain_snapshots')),
    CONSTRAINT data1_series_label_names CHECK (labels <@ ARRAY['OPENING', 'LATE_EXPIRY', 'THIN', 'THIN_FWD', 'THIN_ATM', 'FILLED_HIGH', 'NEAR_TIE', 'WALL_NEAR_TIE', 'NET_SMALL', 'SKEW_NOT_CHECKED',
        'DEX_NOT_CHECKED', 'WALL_STOP_NOT_CHECKED', 'FWD_NOT_PROVEN', 'NO_PREV_CLOSE']),
    CONSTRAINT data1_series_status CHECK (solve_status IN ('OK', 'THIN', 'THIN_FWD', 'THIN_ATM') AND (solve_status = 'OK' OR solve_status = ANY (labels))),
    -- a label that a rule demands cannot be missing, and cannot stand where the rule does not hold
    CONSTRAINT data1_series_opening CHECK (('OPENING' = ANY (labels)) = ((ts AT TIME ZONE 'Asia/Kolkata')::time < time '10:00')
        AND (NOT 'OPENING' = ANY (labels) OR (call_oi_chg IS NULL AND put_oi_chg IS NULL))),
    CONSTRAINT data1_series_late CHECK (('LATE_EXPIRY' = ANY (labels)) = (trade_date = expiry_date AND minutes_to_stop <= 30)),
    CONSTRAINT data1_series_prev CHECK (('NO_PREV_CLOSE' = ANY (labels)) = (prev_close_ts IS NULL) AND (prev_close_ts IS NOT NULL OR (call_oi_chg IS NULL AND put_oi_chg IS NULL))),
    CONSTRAINT data1_series_unsolved CHECK (solve_status = 'OK' OR (atm_iv IS NULL AND skew_put IS NULL AND skew_call IS NULL AND front_less_next IS NULL AND gross_band_cr IS NULL
        AND net_cr IS NULL AND net_sign IS NULL AND pin_strike IS NULL AND dex_net_cr IS NULL AND put_wall IS NULL AND call_wall IS NULL AND put_wall_stop IS NULL AND call_wall_stop IS NULL)),
    CONSTRAINT data1_series_front_only CHECK (expiry_rank = 1 OR (gross_band_cr IS NULL AND net_cr IS NULL AND net_sign IS NULL AND gross_top_share IS NULL AND pin_strike IS NULL
        AND front_less_next IS NULL)),
    CONSTRAINT data1_series_sign CHECK (net_cr IS NULL AND net_sign IS NULL OR net_cr IS NOT NULL AND ('NET_SMALL' = ANY (labels)) = (net_sign IS NULL) AND (net_sign IS NULL OR net_sign = sign(net_cr))),
    CONSTRAINT data1_series_expiry_day CHECK (
        ('SKEW_NOT_CHECKED' = ANY (labels)) = (trade_date = expiry_date AND (skew_put IS NOT NULL OR skew_call IS NOT NULL))
        AND ('DEX_NOT_CHECKED' = ANY (labels)) = (trade_date = expiry_date AND dex_net_cr IS NOT NULL)
        AND ('WALL_STOP_NOT_CHECKED' = ANY (labels)) = (put_wall_stop IS NOT NULL OR call_wall_stop IS NOT NULL)
        AND (trade_date = expiry_date OR (put_wall_stop IS NULL AND call_wall_stop IS NULL AND wall_stop_status IS NULL)))
);

REVOKE ALL ON public.data1_series_5m FROM PUBLIC, anon, authenticated, service_role, data1_w, merdian_ro;
GRANT SELECT ON public.data1_series_5m TO merdian_ro;
GRANT SELECT, INSERT ON public.data1_series_5m TO data1_w;
ALTER TABLE public.data1_series_5m ENABLE ROW LEVEL SECURITY;
CREATE POLICY data1_ro ON public.data1_series_5m FOR SELECT TO merdian_ro USING (true);
CREATE POLICY data1_w_read ON public.data1_series_5m FOR SELECT TO data1_w USING (true);
CREATE POLICY data1_w_add ON public.data1_series_5m FOR INSERT TO data1_w WITH CHECK (true);

COMMENT ON TABLE public.data1_series_5m IS 'MR-DATA rebuilt series, 5-minute marks, front and next expiry. RESEARCH ONLY: not read by the Board or any live writer. Not used by research before the engine accepts the month. '
  'ts and all *_ts columns are true UTC. Methods, labels and limits: docs/research/data/DATA1_step5_proposal_2026-12-28.md. '
  'Limit: on about 0.13 % of leg readings the older vendor''s open interest may be up to one minute ahead of Fyers''; which vendor has the right minute is not shown.';
COMMIT;
