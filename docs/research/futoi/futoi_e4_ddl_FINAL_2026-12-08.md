# E4 DDL, FINAL: `futures_oi_eod`, role `futoi_eod_w`, two contract rows (8 Dec 2026)

**Status:** the engine approved this with changes (`claude/engine_review_futoi_e4_ddl_2026-12-08.md` §1, §2.1). All four changes are applied below. The operator applies it in the Supabase SQL editor as `postgres`, in ONE execution. To be committed to the repo as `sql/2026-12-08_futoi_futures_oi_eod.sql` and `_ROLLBACK.sql` with the loader build.

**Box probe, done 8 Dec 06:41 IST.** Both file URLs answer from the production box: NSE `nsearchives.nseindia.com/content/fo/BhavCopy_NSE_FO_0_0_0_<YYYYMMDD>_F_0000.csv.zip` gave HTTP 200, 1.2 MB, 3 NIFTY IDF rows; BSE `www.bseindia.com/download/BhavCopy/Derivative/BhavCopy_BSE_FO_0_0_0_<YYYYMMDD>_F_0000.CSV` gave HTTP 200, 132 KB, 3 SENSEX IDF rows. The NSE zip is about 1.2 MB, not the 6.5 MB of the unzipped CSV, so the historical load from 1 Sep is roughly 100 MB in total, not 450 MB. The `unzip` command is not installed on the box; the loader uses Python's `zipfile`.

## 1. Forward file

```sql
-- FOI E4: public.futures_oi_eod, role futoi_eod_w, two data_contracts rows.
-- Engine review 2026-12-08 (S110): approved with changes 1-5; this text carries them.
-- Operator action, Supabase SQL editor, as postgres, ONE execution. Password is NOT here (box step, SCRAM verifier).

BEGIN;

DO $v$ BEGIN
  IF current_user <> 'postgres' THEN
    RAISE EXCEPTION 'futoi eod: apply as postgres, not %', current_user;
  END IF;
  IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'merdian_ro') THEN
    RAISE EXCEPTION 'futoi eod: role merdian_ro does not exist';
  END IF;
END $v$;

CREATE TABLE public.futures_oi_eod (
    trade_date        date          NOT NULL,
    exchange          text          NOT NULL CHECK (exchange IN ('NSE','BSE')),
    symbol            text          NOT NULL CHECK (symbol IN ('NIFTY','SENSEX')),
    expiry_date       date          NOT NULL,
    actual_expiry     date,
    instrument_id     bigint,
    lot_size          integer       NOT NULL CHECK (lot_size > 0),
    oi_units          bigint        NOT NULL CHECK (oi_units >= 0),
    oi_change_units   bigint,
    close_price       numeric(14,4),
    last_price        numeric(14,4),
    settle_price      numeric(14,4),
    underlying_price  numeric(14,4),
    ttl_trdg_vol_raw  bigint,
    source_file       text          NOT NULL,
    source_sha256     text          NOT NULL,
    loaded_at         timestamptz   NOT NULL DEFAULT now(),
    CONSTRAINT futures_oi_eod_pk PRIMARY KEY (trade_date, symbol, expiry_date),
    CONSTRAINT futures_oi_eod_exch_ck CHECK ((symbol = 'NIFTY' AND exchange = 'NSE') OR (symbol = 'SENSEX' AND exchange = 'BSE'))
);

-- Change 2: attributes in full; VALID UNTIL as for tape_w (12 months).
CREATE ROLE futoi_eod_w LOGIN NOINHERIT NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS
    CONNECTION LIMIT 1 VALID UNTIL '2027-12-08';
ALTER ROLE futoi_eod_w SET statement_timeout = '30s';
ALTER ROLE futoi_eod_w SET idle_in_transaction_session_timeout = '10s';

-- Change 1: revoke by name from all three, before any grant.
REVOKE ALL ON public.futures_oi_eod FROM PUBLIC, anon, authenticated;

GRANT USAGE ON SCHEMA public TO futoi_eod_w;
GRANT SELECT, INSERT, UPDATE ON public.futures_oi_eod TO futoi_eod_w;   -- change 4: no DELETE
GRANT SELECT ON public.futures_oi_eod TO merdian_ro;
GRANT SELECT ON public.futures_oi_eod TO service_role;                    -- the contract runner reads with the service key

ALTER TABLE public.futures_oi_eod ENABLE ROW LEVEL SECURITY;

CREATE POLICY futoi_eod_w_insert ON public.futures_oi_eod FOR INSERT TO futoi_eod_w
    WITH CHECK (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
-- Change 3: USING bounded as well as WITH CHECK.
CREATE POLICY futoi_eod_w_update ON public.futures_oi_eod FOR UPDATE TO futoi_eod_w
    USING      (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date)
    WITH CHECK (trade_date <= ((now() AT TIME ZONE 'Asia/Kolkata'))::date);
CREATE POLICY futoi_eod_w_select ON public.futures_oi_eod FOR SELECT TO futoi_eod_w USING (true);
CREATE POLICY merdian_ro_select ON public.futures_oi_eod FOR SELECT TO merdian_ro USING (true);

COMMENT ON TABLE public.futures_oi_eod IS
'FOI E4. Official end-of-day OI per index-futures contract, from the exchange UDiFF bhavcopy (NSE for NIFTY, BSE for SENSEX). One row per contract per trading day. Writer: services/futoi eod loader as futoi_eod_w (past days allowed, no future dates, no DELETE). The day-to-day reference for futures OI; live intraday OI (futures_oi_1m) is not interchangeable with it (claude/futoi/futoi_close_oi_check_record_v2_2026-12-08.md). Operator-only: the board reads it only through its view.';
COMMENT ON COLUMN public.futures_oi_eod.oi_units IS 'OpnIntrst as published, in index units. Contracts = oi_units / lot_size.';
COMMENT ON COLUMN public.futures_oi_eod.ttl_trdg_vol_raw IS 'TtlTradgVol as published. NSE appears to be contracts; BSE not established. Stored, not displayed.';
COMMENT ON COLUMN public.futures_oi_eod.source_sha256 IS 'sha256 of the downloaded file (the zip for NSE, the CSV for BSE). A re-load of a corrected file updates the row and this hash.';

-- Engine 2.1: daily contracts. A missed load shows as MISSING on the morning of D+1; the loader's exit 2 is the same-evening signal.
INSERT INTO public.data_contracts
 (product, relation_name, scope_symbol, scope_col, time_col, grain, cadence_min, freshness_sla_min,
  expected_per_cycle, movement_cols, movement_window_cycles, calendar, tier, writer, owner, access_rls,
  change_reason, session_end_ist)
VALUES
 ('futures_oi_eod:NIFTY', 'futures_oi_eod', 'NIFTY', 'symbol', 'trade_date',
  ARRAY['trade_date','symbol','expiry_date'], 1440, 1440,
  '{"rows": [2, 3]}'::jsonb, '{}'::text[], 1, 'NSE_FO', 3,
  'services/futoi (cli eod, role futoi_eod_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI E4 seed 2026-12-08: official end-of-day OI from the NSE UDiFF bhavcopy, one row per NIFTY futures contract per trading day; 2-3 contracts live; daily, one trading day allowed (engine review 2.1). A missed load on day D shows as MISSING on the morning of D+1, not on the evening of D: the loader''s exit 2 with a ledger row is the same-evening signal.',
  NULL),
 ('futures_oi_eod:SENSEX', 'futures_oi_eod', 'SENSEX', 'symbol', 'trade_date',
  ARRAY['trade_date','symbol','expiry_date'], 1440, 1440,
  '{"rows": [2, 3]}'::jsonb, '{}'::text[], 1, 'BSE_FO', 3,
  'services/futoi (cli eod, role futoi_eod_w)', 'operator', 'ENABLED_WITH_RO_POLICY',
  'FOI E4 seed 2026-12-08: as futures_oi_eod:NIFTY, from the BSE UDiFF bhavcopy (SENSEX only, not SENSEX50). SENSEX lot size differs between contracts (20 and 25).',
  NULL)
ON CONFLICT (product) DO UPDATE SET
  relation_name = EXCLUDED.relation_name, scope_symbol = EXCLUDED.scope_symbol, scope_col = EXCLUDED.scope_col,
  time_col = EXCLUDED.time_col, grain = EXCLUDED.grain, cadence_min = EXCLUDED.cadence_min,
  freshness_sla_min = EXCLUDED.freshness_sla_min, expected_per_cycle = EXCLUDED.expected_per_cycle,
  movement_cols = EXCLUDED.movement_cols, movement_window_cycles = EXCLUDED.movement_window_cycles,
  calendar = EXCLUDED.calendar, tier = EXCLUDED.tier, writer = EXCLUDED.writer, owner = EXCLUDED.owner,
  access_rls = EXCLUDED.access_rls, session_end_ist = EXCLUDED.session_end_ist,
  valid_from = now(), valid_to = NULL,
  change_reason = EXCLUDED.change_reason || ' | re-applied after a rollback';

COMMIT;
```

## 2. Rollback file

```sql
-- Rollback of sql/2026-12-08_futoi_futures_oi_eod.sql. Operator, SQL editor, as postgres. Stop the eod timer first.
-- Destroys every loaded row; the files can be re-loaded. One statement at a time, in this order.
UPDATE public.data_contracts
   SET valid_to = now(), change_reason = change_reason || ' | retired: futures_oi_eod rolled back'
 WHERE relation_name = 'futures_oi_eod' AND valid_to IS NULL;
DROP TABLE IF EXISTS public.futures_oi_eod;
REVOKE USAGE ON SCHEMA public FROM futoi_eod_w;
DROP ROLE IF EXISTS futoi_eod_w;
```

## 3. Password (box, bash, after the forward file)

Generated on the box. The plaintext goes only into a mode-600 file; only the SCRAM verifier is printed, and it is applied in the SQL editor. The verifier is not pasted into chat, the repo or any log.

```
( umask 077; python3 - <<'EOF'
import os, secrets, string, hashlib, hmac, base64
pw = ''.join(secrets.choice(string.ascii_letters + string.digits) for _ in range(40))
salt = os.urandom(16); it = 4096
salted = hashlib.pbkdf2_hmac('sha256', pw.encode(), salt, it)
ck = hmac.new(salted, b'Client Key', hashlib.sha256).digest()
sk = hmac.new(salted, b'Server Key', hashlib.sha256).digest()
st = hashlib.sha256(ck).digest()
b = lambda x: base64.b64encode(x).decode()
dsn = 'postgresql://futoi_eod_w.kilmcowcikwdhvdxwofi:%s@aws-1-ap-southeast-2.pooler.supabase.com:5432/postgres?sslmode=require' % pw
p = os.path.expanduser('~/.futoi_eod_w_env')
fd = os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
with os.fdopen(fd, 'w') as f: f.write('FUTOI_EOD_W_DSN=%s\n' % dsn)
print("ALTER ROLE futoi_eod_w PASSWORD 'SCRAM-SHA-256$%d:%s$%s:%s';" % (it, b(salt), b(st), b(sk)))
EOF
) ; ls -l ~/.futoi_eod_w_env
```

The script refuses to run if the file already exists (`O_EXCL`). Copy the printed `ALTER ROLE` line straight into the SQL editor and run it there. The login itself is proved by the loader's first run.

## 4. Read-back after apply (engine change 5), each in its own execution

```sql
SELECT (SELECT relacl::text FROM pg_class WHERE oid = 'public.futures_oi_eod'::regclass) AS acl,
       (SELECT relrowsecurity FROM pg_class WHERE oid = 'public.futures_oi_eod'::regclass) AS rls,
       (SELECT count(*) FROM pg_policies WHERE schemaname = 'public' AND tablename = 'futures_oi_eod') AS n_policies,
       (SELECT count(*) FROM public.data_contracts WHERE relation_name = 'futures_oi_eod' AND valid_to IS NULL) AS n_contracts,
       has_table_privilege('anon', 'public.futures_oi_eod', 'SELECT') AS anon_can_read,
       has_table_privilege('authenticated', 'public.futures_oi_eod', 'SELECT') AS authenticated_can_read,
       has_table_privilege('futoi_eod_w', 'public.futures_oi_eod', 'DELETE') AS writer_can_delete,
       has_table_privilege('service_role', 'public.futures_oi_eod', 'SELECT') AS service_can_read;
```

```sql
SELECT rolname, rolcanlogin, rolinherit, rolsuper, rolcreatedb, rolcreaterole, rolreplication, rolbypassrls, rolconnlimit, rolvaliduntil, rolconfig
FROM pg_roles WHERE rolname = 'futoi_eod_w';
```

```sql
SELECT policyname, cmd, roles::text, qual, with_check FROM pg_policies
WHERE schemaname = 'public' AND tablename = 'futures_oi_eod' ORDER BY policyname;
```

```sql
BEGIN; SET LOCAL ROLE anon; SELECT current_user, count(*) FROM public.futures_oi_eod; COMMIT;
```

```sql
BEGIN; SET LOCAL ROLE authenticated; SELECT current_user, count(*) FROM public.futures_oi_eod; COMMIT;
```

**Expected:**
- **First query:** an ACL listing only `postgres`, `futoi_eod_w` (arw), `merdian_ro` (r) and `service_role` (r); `rls` true; 4 policies; 2 contracts; `false` for anon, authenticated and writer-delete; `true` for service.
- **Second:** login true, inherit false, every other flag false, connlimit 1, valid until 2027-12-08, both settings present.
- **Third:** four rows, with UPDATE carrying the same expression in `qual` and `with_check`.
- **Last two:** each fails with **permission denied**. If either returns a count, stop and report.
