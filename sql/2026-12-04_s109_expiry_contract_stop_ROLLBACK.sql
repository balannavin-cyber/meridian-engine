-- pk: lane=engine; git=meridian-engine:sql/2026-12-04_s109_expiry_contract_stop_ROLLBACK.sql
-- Rollback of sql/2026-12-04_s109_expiry_contract_stop.sql. Valid only while nothing reads the table
-- (no function, no view). Once expiry_run_status exists, its own rollback comes first.
DROP TABLE public.expiry_contract_stop;
