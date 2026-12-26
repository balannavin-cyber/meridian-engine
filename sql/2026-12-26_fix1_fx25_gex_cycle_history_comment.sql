-- pk: lane=fix; FX-25 (FIX1, 2026-12-26). The table COMMENT of public.gex_cycle_history said "both expiry legs";
-- ruling S90-B (2026-10-05 09:04 IST, docs/research/s90_agentic/rulings_s90.md) made it front leg only, the same day
-- the comment was applied (sql/2026-10-05_s90_enh133_apply_editor.sql). The data lane (G2) found October front-only.
-- REVISED 2026-12-26 ~19:00 IST: the live comment is the 5 Oct text with Windows line endings (CRLF; length 951,
-- md5 50581db51603c32288caa775639df5ae), not the LF text of the file (948, f84babbb...); the first version's guard
-- refused, as designed, before anything changed. This version replaces only the leg sentence inside the live text, so
-- the rest of the comment, line endings included, stays byte for byte.
-- Run by the operator as postgres in the SQL editor, ONE statement a run, out of market hours. Metadata only.

-- Statement 1 (precondition read; expect length 951 and md5 50581db51603c32288caa775639df5ae):
select length(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as len,
       md5(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as md5;

-- Statement 2 (the change; refuses unless the live comment is that text and holds the sentence exactly once):
DO $fx25$
DECLARE
  cur text := obj_description('public.gex_cycle_history'::regclass, 'pg_class');
  old_s text := 'at the 5-minute gamma cadence, both expiry legs, written by the existing compute chain.';
  new_s text := 'at the 5-minute gamma cadence, written by the existing compute chain. FRONT EXPIRY LEG ONLY, by ruling S90-B (2026-10-05 09:04 IST): gamma_metrics holds one expiry per symbol per cycle and the writer reads its legs from gamma_metrics; the second expiry is captured in option_chain_snapshots under its own run_id but gets no gamma_metrics row and no row here until a W2 compute path is ruled. (Corrected 2026-12-26, FX-25: the text applied on 2026-10-05 still said both expiry legs.)';
  nxt text;
BEGIN
  IF md5(coalesce(cur, '')) <> '50581db51603c32288caa775639df5ae' THEN
    RAISE EXCEPTION 'FX-25: the live comment is not the 5 Oct text (CRLF); nothing changed';
  END IF;
  IF (length(cur) - length(replace(cur, old_s, ''))) / length(old_s) <> 1 THEN
    RAISE EXCEPTION 'FX-25: the leg sentence is not present exactly once; nothing changed';
  END IF;
  nxt := replace(cur, old_s, new_s);
  EXECUTE format('COMMENT ON TABLE public.gex_cycle_history IS %L', nxt);
END
$fx25$;

-- Statement 3 (read-back; expect length 1346, md5 c032aaa202d55cae7f61ab336420519d, and the phrase present):
select length(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as len,
       md5(obj_description('public.gex_cycle_history'::regclass, 'pg_class')) as md5,
       position('FRONT EXPIRY LEG ONLY' in obj_description('public.gex_cycle_history'::regclass, 'pg_class')) > 0 as front_only_stated;
