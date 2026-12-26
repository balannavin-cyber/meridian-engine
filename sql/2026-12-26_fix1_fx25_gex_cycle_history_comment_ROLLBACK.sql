-- pk: lane=fix; FX-25 rollback: restores the comment applied on 2026-10-05 (sql/2026-10-05_s90_enh133_apply_editor.sql).
-- One statement; then read back: length 948, md5 f84babbbf6baab1ac1efd121f823831f.
COMMENT ON TABLE public.gex_cycle_history IS
'ENH-133 per-cycle layer history. One row per (symbol, expiry_date, ts) at the 5-minute gamma cadence, both expiry legs, written by the existing compute chain. Grain accommodates a future 1-minute pass (Candidate A) unchanged.
RETENTION: KEEP INDEFINITELY. This table is explicitly NOT a target of pg_cron jobid 19 (cleanup_gamma_engine_daily, currently active=false). Any future retention job must name this table explicitly to touch it; a blanket gamma-chain cleanup must not.
Rows are written on every cycle regardless of session state; the DEFAULT history read filters session_gate_state = ''OPEN''. A frozen-market cycle (see TD-S89-NEW-1, 2026-10-02) is recorded and flagged FROZEN, never silently dropped.
Scope ruled 2026-10-03 — docs/research/s89_rulings/rulings_s89.md; bound spec — docs/research/s89_rulings/ENH-133_schema_spec_S89.md. Complement to ENH-134 (as-of functions cover the already-stored window; this table accumulates forward).';
