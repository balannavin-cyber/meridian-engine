#!/usr/bin/env python3
"""FIX1 FX-12 (27 Dec 2026): rehearse sql/2026-12-27_fix1_fx12_grid_grace.sql on a throwaway local Postgres.
Needs PostgreSQL server binaries (initdb, pg_ctl) and psql; no network, no project database, no credentials.
The data_contracts table is created from its own DDL (sql/2026-10-05_s90_apply_S90E_r05_r11.sql) and seeded with
the eight rows as the operator read them on 27 Dec ~09:30 IST, plus one unrelated product.

What each cell catches (CLAUDE.md rule 0):
  P1 STEP 2 aborts, writing nothing, when one row no longer holds the recorded values (the gate)
  P2 STEP 1 then STEP 2 give the ruled values: futures 120 / start NULL; tape 180 / 09:20 / 15:30; valid_from moved
  P3 the unrelated product is untouched by every step
  P4 STEP 2 run a second time aborts (its gate no longer matches): it cannot double-append or re-stamp
  P5 the STEP 2 rollback restores every recorded value, valid_from included
  P6 the STEP 1 rollback leaves the table with its original columns
Run: python3 tests/sql_rehearsal/fx12_grid_grace_rehearsal.py   (exit 0 PASS, 1 FAIL, 2 no Postgres here)
"""
import os, re, shutil, subprocess, sys, tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SQL = (ROOT / "sql" / "2026-12-27_fix1_fx12_grid_grace.sql").read_text()
DDL_FILE = (ROOT / "sql" / "2026-10-05_s90_apply_S90E_r05_r11.sql").read_text()
BIN = next((d for d in ["/usr/lib/postgresql/16/bin", "/usr/lib/postgresql/15/bin"] if os.path.exists(d + "/initdb")),
           os.path.dirname(shutil.which("initdb") or "") or None)
if not BIN:
    print("FX-12 SQL REHEARSAL: no PostgreSQL server binaries here (exit 2, not a pass)")
    sys.exit(2)

ddl = DDL_FILE[DDL_FILE.index("CREATE TABLE public.data_contracts"):]
ddl = ddl[:ddl.index("\n);") + 3]
step1 = SQL[SQL.index("-- STEP 1"):SQL.index("-- Post-check")]
step2 = SQL[SQL.index("-- STEP 2: the values"):SQL.index("-- Read-back")]
rb = SQL[SQL.index("-- ROLLBACK of STEP 2"):]
rb2 = "\n".join(l[3:] for l in rb[:rb.index("-- ROLLBACK of STEP 1")].splitlines() if l.startswith("-- ") and not l.startswith("-- ROLLBACK") and "restores the recorded" not in l and "to which the rollback" not in l)
rb1 = [l[3:] for l in rb[rb.index("-- ROLLBACK of STEP 1"):].splitlines() if l.startswith("-- ALTER")][0]

FUT = ["futures_oi_1m:NIFTY", "futures_oi_1m:SENSEX"]
TAPE = ["tape_live_%s:%s" % (t, s) for t in ("cycle", "label", "wall") for s in ("NIFTY", "SENSEX")]
seed = ["INSERT INTO public.data_contracts (product, relation_name, scope_symbol, scope_col, time_col, grain, cadence_min, "
        "freshness_sla_min, tier, access_rls, valid_from, change_reason, session_end_ist) VALUES "]
vals = []
for p in FUT:
    vals.append("('%s','futures_oi_1m','%s','symbol','ts',ARRAY['symbol'],1,5,3,'ENABLED_WITH_RO_POLICY',"
                "'2026-11-29 09:52:23.070132+00','seed',NULL)" % (p, p.split(":")[1]))
for p in TAPE:
    vals.append("('%s','%s','%s','symbol','ts_ist',ARRAY['symbol'],5,10,3,'ENABLED_WITH_RO_POLICY',"
                "'2026-12-04 12:14:47.532847+00','seed','15:30')" % (p, p.split(":")[0], p.split(":")[1]))
vals.append("('market_spot_snapshots:NIFTY','market_spot_snapshots','NIFTY','symbol','ts',ARRAY['symbol'],1,5,1,"
            "'ENABLED_WITH_RO_POLICY','2026-10-06 00:00:00+00','seed','15:15')")
SEED = seed[0] + ",".join(vals) + ";"
READ = ("select product||'|'||cadence_min||'|'||freshness_sla_min||'|'||coalesce((to_jsonb(d)->>'session_start_ist'),'-')||'|'"
        "||coalesce(session_end_ist::text,'-')||'|'||coalesce((to_jsonb(d)->>'grid_grace_s'),'-')||'|'||valid_from::text "
        "from public.data_contracts d order by 1;")

tmp = tempfile.mkdtemp()
env = dict(os.environ, PGHOST=tmp, PGPORT="55432", PGDATABASE="postgres")
run_as = [] if os.geteuid() != 0 else ["runuser", "-u", "nobody", "--"]
if run_as:
    os.chmod(tmp, 0o777)


def sh(args, **k):
    return subprocess.run(run_as + args, capture_output=True, text=True, env=env, **k)


fails = []
try:
    sh([BIN + "/initdb", "-D", tmp + "/d", "-A", "trust", "-U", "pg"], check=True)
    sh([BIN + "/pg_ctl", "-D", tmp + "/d", "-o", "-k %s -p 55432 -c listen_addresses=''" % tmp, "-w", "start", "-l", tmp + "/log"], check=True)

    def q(sql):
        r = sh(["psql", "-U", "pg", "-X", "-q", "-t", "-A", "-v", "ON_ERROR_STOP=1", "-c", sql])
        return r.returncode, (r.stdout + r.stderr).strip()

    assert q("CREATE TABLE public.dummy(x int);")[0] == 0
    assert q(ddl)[0] == 0, q(ddl)[1]
    assert q("ALTER TABLE public.data_contracts ADD COLUMN IF NOT EXISTS session_end_ist time;")[0] == 0  # sql/2026-10-06_s90_spot_session_end.sql
    assert q(SEED)[0] == 0, q(SEED)[1]
    before = q(READ)[1]
    cols_before = q("select string_agg(column_name, ',' order by column_name) from information_schema.columns where table_name='data_contracts';")[1]
    c, out = q(step1)
    assert c == 0, out
    # P1: one tape row moved away from the recorded values -> STEP 2 must abort and write nothing
    q("update public.data_contracts set session_end_ist = '15:25' where product = 'tape_live_wall:SENSEX';")
    mid = q(READ)[1]
    c, out = q(step2)
    if c == 0 or "of 8 rows hold the recorded values" not in out or q(READ)[1] != mid:
        fails.append("P1 step 2 did not abort cleanly on a changed row: %s" % out[-200:])
    q("update public.data_contracts set session_end_ist = '15:30' where product = 'tape_live_wall:SENSEX';")
    c, out = q(step2)
    after = q(READ)[1].splitlines()
    rows = {l.split("|")[0]: l.split("|") for l in after}
    ok = c == 0 and all(rows[p][3] == "-" and rows[p][4] == "-" and rows[p][5] == "120" and not rows[p][6].startswith("2026-11-29") for p in FUT) \
        and all(rows[p][3] == "09:20:00" and rows[p][4] == "15:30:00" and rows[p][5] == "180" and not rows[p][6].startswith("2026-12-04") for p in TAPE)
    if not ok:
        fails.append("P2 step 2 values wrong (rc %s): %s" % (c, after))
    norm = lambda txt: "\n".join("|".join(f for i, f in enumerate(l.split("|")) if i not in (3, 5)) for l in txt.splitlines())
    spot = lambda txt: [l for l in txt.splitlines() if l.startswith("market_spot")]
    if norm("\n".join(spot(before))) != norm("\n".join(spot("\n".join(after)))) or spot("\n".join(after))[0].split("|")[5] != "-":
        fails.append("P3 the unrelated product changed")
    c, out = q(step2)
    if c == 0 or q(READ)[1].splitlines() != after:
        fails.append("P4 a second step 2 run did not abort unchanged")
    c, out = q(rb2)
    restored = q(READ)[1]
    if c != 0 or norm(restored) != norm(before) or any(l.split("|")[5] != "-" or l.split("|")[3] != "-" for l in restored.splitlines()):
        fails.append("P5 rollback did not restore the recorded values (rc %s): %s" % (c, out[-200:] or restored))
    c, out = q(rb1)
    cols_after = q("select string_agg(column_name, ',' order by column_name) from information_schema.columns where table_name='data_contracts';")[1]
    if c != 0 or cols_after != cols_before:
        fails.append("P6 columns after the step 1 rollback differ: %s vs %s" % (cols_after, cols_before))
except Exception as e:
    fails.append("rehearsal could not run: %r" % (e,))
finally:
    sh([BIN + "/pg_ctl", "-D", tmp + "/d", "-m", "immediate", "stop"])
    shutil.rmtree(tmp, ignore_errors=True)

for f in fails:
    print("FAIL", f)
print("FX-12 SQL REHEARSAL PASS (6/6)" if not fails else "FX-12 SQL REHEARSAL FAIL (%d)" % len(fails))
sys.exit(1 if fails else 0)
