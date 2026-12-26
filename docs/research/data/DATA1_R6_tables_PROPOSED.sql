-- MR-DATA DATA1, engine ruling R6. ACCEPTED by the engine on 26 Dec 2026 with one change (the window check), made here.
-- Applied by the operator after the merge.
-- Supabase SQL editor, as postgres, one execution.
-- Two tables, not one: the proof bars (parts A, B) are dropped whole after the gates, which frees the space at once;
-- part C (the next expiry, 31 Aug to 22 Sep 2026) is kept.
-- Loading: COPY straight into a table with row security is refused by PostgreSQL, so the loader copies into a temporary
-- table and inserts from it (ON CONFLICT DO NOTHING). Tested on a scratch PostgreSQL 16, 26 Dec 2026.
-- NOT in this file: ALTER ROLE data1_w PASSWORD; the operator sets it himself and it never enters chat or git.
BEGIN;
DO $v$ BEGIN
  IF current_user <> 'postgres' THEN RAISE EXCEPTION 'data1: apply as postgres, not %', current_user; END IF;
END $v$;

CREATE TABLE public.data1_overlap_bars (
    underlying   text        NOT NULL CHECK (underlying IN ('NIFTY','SENSEX')),
    asof_ts      timestamptz NOT NULL,
    expiry_date  date        NOT NULL,
    strike       numeric     NOT NULL,
    option_type  text        NOT NULL CHECK (option_type IN ('CE','PE')),
    bar_ts       timestamptz NOT NULL,
    close        numeric     NOT NULL,
    oi           bigint      NOT NULL,
    source       text        NOT NULL DEFAULT 'fyers_expired',
    loaded_at    timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (underlying, asof_ts, expiry_date, strike, option_type),
    CONSTRAINT data1_overlap_no_future_bar CHECK (bar_ts + interval '1 minute' <= asof_ts),
    CONSTRAINT data1_overlap_same_day CHECK ((bar_ts AT TIME ZONE 'Asia/Kolkata')::date = (asof_ts AT TIME ZONE 'Asia/Kolkata')::date),
    CONSTRAINT data1_overlap_window CHECK (   -- the five pulled windows, IST dates; nothing else can enter
           (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-06-16' AND date '2025-06-20'
        OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-09-15' AND date '2025-09-19'
        OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2025-12-15' AND date '2025-12-19'
        OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-03-09' AND date '2026-03-13'
        OR (asof_ts AT TIME ZONE 'Asia/Kolkata')::date BETWEEN date '2026-10-05' AND date '2026-10-30')
);
CREATE TABLE public.data1_next_expiry_fill (LIKE public.data1_overlap_bars INCLUDING DEFAULTS,
    PRIMARY KEY (underlying, asof_ts, expiry_date, strike, option_type),
    CHECK (underlying IN ('NIFTY','SENSEX')), CHECK (option_type IN ('CE','PE')),
    CONSTRAINT data1_fill_no_future_bar CHECK (bar_ts + interval '1 minute' <= asof_ts),
    CONSTRAINT data1_fill_same_day CHECK ((bar_ts AT TIME ZONE 'Asia/Kolkata')::date = (asof_ts AT TIME ZONE 'Asia/Kolkata')::date),
    CONSTRAINT data1_fill_mark CHECK (extract(epoch FROM asof_ts)::bigint % 300 = 0),
    CONSTRAINT data1_fill_window CHECK (asof_ts >= timestamptz '2026-08-31 00:00+05:30' AND asof_ts < timestamptz '2026-09-23 00:00+05:30')
);

CREATE ROLE data1_w LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION CONNECTION LIMIT 1;
ALTER ROLE data1_w SET statement_timeout = '120s';
GRANT USAGE ON SCHEMA public TO data1_w;

REVOKE ALL ON public.data1_overlap_bars, public.data1_next_expiry_fill FROM PUBLIC, anon, authenticated, service_role;
GRANT SELECT ON public.data1_overlap_bars, public.data1_next_expiry_fill TO merdian_ro;
GRANT SELECT, INSERT ON public.data1_overlap_bars, public.data1_next_expiry_fill TO data1_w;

ALTER TABLE public.data1_overlap_bars ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.data1_next_expiry_fill ENABLE ROW LEVEL SECURITY;
CREATE POLICY data1_ro ON public.data1_overlap_bars FOR SELECT TO merdian_ro USING (true);
CREATE POLICY data1_ro ON public.data1_next_expiry_fill FOR SELECT TO merdian_ro USING (true);
CREATE POLICY data1_w_read ON public.data1_overlap_bars FOR SELECT TO data1_w USING (true);
CREATE POLICY data1_w_read ON public.data1_next_expiry_fill FOR SELECT TO data1_w USING (true);
CREATE POLICY data1_w_add ON public.data1_overlap_bars FOR INSERT TO data1_w WITH CHECK (true);
CREATE POLICY data1_w_add ON public.data1_next_expiry_fill FOR INSERT TO data1_w WITH CHECK (true);

COMMENT ON TABLE public.data1_overlap_bars IS 'MR-DATA proof bars, parts A and B of the overlap pull (Fyers expired contracts). TEMPORARY: dropped by the operator after the gates. asof_ts = the moment the row speaks for; bar_ts = start (true UTC) of the last 1-minute bar finished by then. Research only.';
COMMENT ON TABLE public.data1_next_expiry_fill IS 'MR-DATA part C: next expiry, 31 Aug to 22 Sep 2026, which own capture did not take. KEPT. Same columns as data1_overlap_bars; asof_ts is a 5-minute mark. Research only; not used before gate G1a is accepted.';
COMMIT;

-- After the gates (operator, on the engine's word):
--   DROP TABLE public.data1_overlap_bars;
--   DROP POLICY data1_w_read ON public.data1_next_expiry_fill;
--   DROP POLICY data1_w_add ON public.data1_next_expiry_fill;
--   REVOKE ALL ON public.data1_next_expiry_fill FROM data1_w;
--   REVOKE USAGE ON SCHEMA public FROM data1_w;
--   DROP ROLE data1_w;
