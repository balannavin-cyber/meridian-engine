-- pk: lane=fix; FX-25 (FIX1, 2026-12-26). The table COMMENT of public.gex_cycle_history said "both expiry legs";
-- ruling S90-B (2026-10-05 09:04 IST, docs/research/s90_agentic/rulings_s90.md) made it front leg only, the same day
-- the comment was applied (sql/2026-10-05_s90_enh133_apply_editor.sql). The data lane (G2) found October front-only.
-- Run by the operator as postgres in the SQL editor, ONE statement a run, out of market hours. Metadata only: no row,
-- no grant, no view changes.

-- Statement 1 (precondition read; expect length 948 and md5 f84babbbf6baab1ac1efd121f823831f, the text of 5 Oct):
select length(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as len,
       md5(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as md5;

-- Statement 2 (the change; refuses unless the live comment is the 5 Oct text):
DO $fx25$
BEGIN
  IF md5(coalesce(obj_description('public.gex_cycle_history'::regclass, 'pg_class'), '')) <> 'f84babbbf6baab1ac1efd121f823831f' THEN
    RAISE EXCEPTION 'FX-25: the live comment is not the 5 Oct text; nothing changed';
  END IF;
  EXECUTE $c$COMMENT ON TABLE public.gex_cycle_history IS 'ENH-133 per-cycle layer history. One row per (symbol, expiry_date, ts) at the 5-minute gamma cadence, written by the existing compute chain. FRONT EXPIRY LEG ONLY, by ruling S90-B (2026-10-05 09:04 IST): gamma_metrics holds one expiry per symbol per cycle and the writer reads its legs from gamma_metrics; the second expiry is captured in option_chain_snapshots under its own run_id but gets no gamma_metrics row and no row here until a W2 compute path is ruled. (Corrected 2026-12-26, FX-25: the text applied on 2026-10-05 still said both expiry legs.) Grain accommodates a future 1-minute pass (Candidate A) unchanged.
RETENTION: KEEP INDEFINITELY. This table is explicitly NOT a target of pg_cron jobid 19 (cleanup_gamma_engine_daily, currently active=false). Any future retention job must name this table explicitly to touch it; a blanket gamma-chain cleanup must not.
Rows are written on every cycle regardless of session state; the DEFAULT history read filters session_gate_state = ''OPEN''. A frozen-market cycle (see TD-S89-NEW-1, 2026-10-02) is recorded and flagged FROZEN, never silently dropped.
Scope ruled 2026-10-03 — docs/research/s89_rulings/rulings_s89.md; bound spec — docs/research/s89_rulings/ENH-133_schema_spec_S89.md. Complement to ENH-134 (as-of functions cover the already-stored window; this table accumulates forward).'$c$;
END
$fx25$;

-- Statement 3 (read-back; expect length 1343, md5 53efc9c71338e22ee90026add4a77d69, and the phrase present):
select length(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as len,
       md5(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as md5,
       position('FRONT EXPIRY LEG ONLY' in obj_description('public.gex_cycle_history'::regclass, 'pg_class')) > 0 as front_only_stated;
