#!/usr/bin/env python3
"""FIX1 FX-23b: offline checks of scripts/fx23_parity_repriced_flip.py (no database).
  P1 expand_exp writes the single exp(ARG) as CASE WHEN (ARG) < -700.0 ... ELSE exp(ARG) END, ARG verbatim
  P2 nested parentheses inside ARG are kept whole
  P3 refuses when exp( occurs 0 or 2 times
  P4 refuses when exp( is the tail of another name (e.g. my_exp()
  P5 refuses on unbalanced parentheses
  P6 the reserved-day guard: 2026-11-26 allowed, 2026-11-27 refused, 2026-12-23 allowed, 2026-12-24 refused
  P8 a '...' literal inside ARG, holding ")" and a doubled quote, is kept whole (FX-23c)
  P9 a "..." identifier inside ARG, holding ")", is kept whole (FX-23c)
  P10 refuses on an unterminated quote and on an E'...' string inside ARG
  P7 if a scratch PostgreSQL is given (FX23_PG="psql args"), the expanded text equals exp_or_zero on a value grid
Run: python3 tests/test_fx23b_parity_tool.py   (exit 0 PASS, 1 FAIL)
"""
import importlib.util
import os
import subprocess
import sys
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("par", REPO / "scripts" / "fx23_parity_repriced_flip.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
fails = []


def refuses(text):
    try:
        m.expand_exp(text)
        return False
    except RuntimeError:
        return True


t = "SELECT a * exp((- 0.5::double precision) * power(x, 2::double precision)) / b FROM t"
out = m.expand_exp(t)
want = ("SELECT a * (CASE WHEN ((- 0.5::double precision) * power(x, 2::double precision)) < -700.0::double precision "
        "THEN 0::double precision ELSE exp((- 0.5::double precision) * power(x, 2::double precision)) END) / b FROM t")
if out != want:
    fails.append(f"P1/P2 got {out!r}")
if not (refuses("SELECT 1") and refuses("SELECT exp(1) + exp(2)")):
    fails.append("P3")
if not refuses("SELECT my_exp(1)"):
    fails.append("P4")
if not refuses("SELECT exp((1)"):
    fails.append("P5")
arg8 = "(- '0.5)''x'::text::double precision) * power(x, 2::double precision)"
t8 = f"SELECT exp({arg8}) / b"
w8 = (f"SELECT (CASE WHEN ({arg8}) < -700.0::double precision THEN 0::double precision ELSE exp({arg8}) END) / b")
try:
    if m.expand_exp(t8) != w8:
        fails.append(f"P8 got {m.expand_exp(t8)!r}")
except RuntimeError as e:
    fails.append(f"P8 refused: {e}")
arg9 = 'x."we)ird" * 2'
t9 = f"SELECT exp({arg9}) FROM t"
try:
    if m.expand_exp(t9) != (f"SELECT (CASE WHEN ({arg9}) < -700.0::double precision THEN 0::double precision "
                            f"ELSE exp({arg9}) END) FROM t"):
        fails.append(f"P9 got {m.expand_exp(t9)!r}")
except RuntimeError as e:
    fails.append(f"P9 refused: {e}")
if not (refuses("SELECT exp('abc) FROM t") and refuses("SELECT exp(E'a\\)b'::text::float8) FROM t")):
    fails.append("P10")
g = m.day_allowed
if not (g(date(2026, 11, 26)) and not g(date(2026, 11, 27)) and g(date(2026, 12, 23)) and not g(date(2026, 12, 24))):
    fails.append("P6")
pg = os.environ.get("FX23_PG")
if pg:
    expr = m.expand_exp("SELECT count(*) FILTER (WHERE exp(x) IS DISTINCT FROM public.exp_or_zero(x)) "
                        "FROM (SELECT (-g/10.0)::float8 AS x FROM generate_series(0, 20000) g) s")
    r = subprocess.run(pg.split() + ["-Atc", expr.replace("exp(x) IS", "exp(x) IS", 1)], capture_output=True, text=True)
    # the expanded CASE replaced the first exp( only; it is compared against the function itself
    if r.returncode != 0 or r.stdout.strip() != "0":
        fails.append(f"P7 rc={r.returncode} out={r.stdout.strip()} err={r.stderr.strip()[:200]}")
    else:
        print("P7 ok (expanded text == exp_or_zero on 20001 values)")
else:
    print("P7 skipped (no FX23_PG)")
for f in fails:
    print("FAIL", f)
print("FX-23b PARITY TOOL PASS" if not fails else f"FX-23b PARITY TOOL FAIL ({len(fails)})")
sys.exit(1 if fails else 0)
