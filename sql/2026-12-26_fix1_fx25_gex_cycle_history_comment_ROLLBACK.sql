-- pk: lane=fix; FX-25 rollback (revised 2026-12-26): puts the leg sentence back inside the live text, so the comment
-- returns to the 5 Oct text with its CRLF line endings (length 951, md5 50581db51603c32288caa775639df5ae).
-- One statement; refuses unless the live comment is the FX-25 result (md5 c032aaa202d55cae7f61ab336420519d).
DO $fx25rb$
DECLARE
  cur text := obj_description('public.gex_cycle_history'::regclass, 'pg_class');
BEGIN
  IF md5(coalesce(cur, '')) <> 'c032aaa202d55cae7f61ab336420519d' THEN
    RAISE EXCEPTION 'FX-25 rollback: the live comment is not the FX-25 result; nothing changed';
  END IF;
  EXECUTE format('COMMENT ON TABLE public.gex_cycle_history IS %L',
                 replace(cur, 'at the 5-minute gamma cadence, written by the existing compute chain. FRONT EXPIRY LEG ONLY, by ruling S90-B (2026-10-05 09:04 IST): gamma_metrics holds one expiry per symbol per cycle and the writer reads its legs from gamma_metrics; the second expiry is captured in option_chain_snapshots under its own run_id but gets no gamma_metrics row and no row here until a W2 compute path is ruled. (Corrected 2026-12-26, FX-25: the text applied on 2026-10-05 still said both expiry legs.)', 'at the 5-minute gamma cadence, both expiry legs, written by the existing compute chain.'));
END
$fx25rb$;
