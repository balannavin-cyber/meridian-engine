#!/usr/bin/env python3
# pk: lane=engine; git=meridian-engine:scripts/patch_s109_vix_fallback.py
"""S109 (engine), 2026-12-04 hotfix: compute_volatility_metrics_local.py survives a refused VIX fetch.

Measured 2026-12-04 08:57 IST: NSE refuses the India VIX fetch (403); 3 x 5 retries burn ~75 s (step limit
60 s); the fallback read then fails because core/supabase_client.select turns "not.is.null" into
"eq.not.is.null" (22P02). No volatility_snapshots row since 2026-12-03 15:40 IST.

Two edits, each asserted to match exactly once:
  1. fallback filter  "india_vix": "not.is.null"  ->  "india_vix": "lte.1000"
     (lte. is an operator the client passes through: check_contracts_shadow.py uses it daily; a NULL fails it)
  2. fetch_india_vix(): outer attempts 3 -> 1, inner max_attempts 5 -> 2, sleep 1.0 s
Dry run by default; --apply writes. Refuses if already applied. Keeps line endings. Ends with ast.parse.
"""
import ast
import pathlib
import re
import sys

TARGET = pathlib.Path(__file__).resolve().parent.parent / "compute_volatility_metrics_local.py"
E1 = (re.compile(r'"india_vix": "not\.is\.null"'), '"india_vix": "lte.1000"')
E2 = (re.compile(r'lambda: fetch_india_vix\(\),(\r?\n[ \t]*)attempts=3,'),
      r'lambda: fetch_india_vix(max_attempts=2, sleep_seconds=1.0),  # S109-VIX-FALLBACK\1attempts=1,')


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    if not TARGET.is_file():
        print(f"FAIL: {TARGET} not found")
        return 1
    raw = TARGET.read_bytes()
    text = raw.decode("utf-8")
    if "S109-VIX-FALLBACK" in text:
        print("REFUSED: already applied")
        return 1
    new = text
    for i, (pat, rep) in enumerate((E1, E2), 1):
        n = len(pat.findall(new))
        if n != 1:
            print(f"REFUSED: edit {i} matches {n} times (need 1)")
            return 1
        new = pat.sub(rep, new, count=1)
        print(f"OK edit {i}")
    ast.parse(new)
    crlf_before, crlf_after = text.count("\r\n"), new.count("\r\n")
    print(f"bytes {len(raw)} -> {len(new.encode('utf-8'))}; CRLF lines {crlf_before} -> {crlf_after}; ast.parse OK")
    if crlf_before != crlf_after:
        print("REFUSED: line endings changed")
        return 1
    if apply:
        TARGET.write_bytes(new.encode("utf-8"))
    print("APPLIED" if apply else "DRY RUN (nothing written; add --apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
