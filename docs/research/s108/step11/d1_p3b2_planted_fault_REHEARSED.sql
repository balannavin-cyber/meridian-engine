DO $t$
DECLARE
  v_rid uuid; v_rts timestamptz; v_n int; v_res text; v_verdict text; v_swept int; v_out text := ''; v_planted int;
  v_must text[];
  v_labels text[] := ARRAY['control, no fault','strike net_cr +1','strike row deleted','run row deleted','run gross_top_share shifted 0.01','strike oi_call +1','strike gamma_legs both->call_only'];
BEGIN
  CREATE TEMP TABLE pick ON COMMIT DROP AS
  SELECT run_id, symbol, expiry_date, ts, row_number() OVER (ORDER BY ts) AS rn
  FROM gex_run_v2
  WHERE symbol = 'NIFTY' AND rule_version = 'v2-1.2-gss'
    AND ts >= '2026-11-25 10:00+05:30' AND ts < '2026-11-25 11:00+05:30';
  IF (SELECT count(*) FROM pick) < 7 THEN
    RAISE EXCEPTION 'P3B2 PLANTED-FAULT TEST: fewer than 7 runs in the window (found %); nothing was changed', (SELECT count(*) FROM pick);
  END IF;
  DELETE FROM p3b2_invariant_checks WHERE run_id IN (SELECT p.run_id FROM pick p WHERE p.rn <= 7);
  FOR v_rid, v_rts, v_n IN SELECT p.run_id, p.ts, p.rn FROM pick p WHERE p.rn <= 7 ORDER BY p.rn LOOP
    v_planted := 1;
    IF v_n = 2 THEN
      UPDATE gex_strike_v2 SET net_cr = net_cr + 1 WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.in_map ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 3 THEN
      DELETE FROM gex_strike_v2 WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.in_map ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 4 THEN
      DELETE FROM gex_run_v2 WHERE run_id = v_rid;
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 5 THEN
      UPDATE gex_run_v2 SET gross_top_share = CASE WHEN gross_top_share > 0.5 THEN gross_top_share - 0.01 ELSE gross_top_share + 0.01 END WHERE run_id = v_rid AND gross_top_share IS NOT NULL;
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 6 THEN
      UPDATE gex_strike_v2 SET oi_call = oi_call + 1 WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.in_map ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    ELSIF v_n = 7 THEN
      UPDATE gex_strike_v2 SET gamma_legs = 'call_only' WHERE id = (SELECT s.id FROM gex_strike_v2 s WHERE s.run_id = v_rid AND s.gamma_legs = 'both' ORDER BY s.gross_cr DESC, s.id LIMIT 1);
      GET DIAGNOSTICS v_planted = ROW_COUNT;
    END IF;
    SELECT public.p3b2_sweep(v_rts + interval '3 minutes 30 seconds', interval '4 minutes', interval '3 minutes') INTO v_swept;
    v_must := CASE v_n WHEN 2 THEN ARRAY['V1','V2'] WHEN 3 THEN ARRAY['V1','V2'] WHEN 4 THEN ARRAY['V0'] WHEN 5 THEN ARRAY['V3','V4'] WHEN 6 THEN ARRAY['V1'] WHEN 7 THEN ARRAY['V1'] ELSE ARRAY[]::text[] END;
    SELECT string_agg(c.check_id || '=' || c.status, ' ' ORDER BY c.check_id) INTO v_res FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid;
    IF v_planted <> 1 THEN
      v_verdict := 'FAIL (fault not planted: ' || v_planted || ' rows changed)';
    ELSIF v_n = 1 THEN
      v_verdict := CASE WHEN NOT EXISTS (SELECT 1 FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid AND c.status = 'FAIL')
                         AND EXISTS (SELECT 1 FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid AND c.check_id = 'V0' AND c.status = 'OK') THEN 'PASS' ELSE 'FAIL' END;
    ELSE
      v_verdict := CASE WHEN NOT EXISTS (SELECT 1 FROM unnest(v_must) m WHERE NOT EXISTS (SELECT 1 FROM p3b2_invariant_checks c WHERE c.kind = 'check' AND c.run_id = v_rid AND c.check_id = m AND c.status = 'FAIL')) THEN 'PASS' ELSE 'FAIL' END;
    END IF;
    v_out := v_out || v_n || ' ' || v_labels[v_n] || ' | swept=' || v_swept || ' | ' || coalesce(v_res, 'no rows') || ' | ' || v_verdict || E'\n';
  END LOOP;
  RAISE EXCEPTION E'P3B2 PLANTED-FAULT TEST (everything rolled back)\n%', v_out;
END
$t$;
