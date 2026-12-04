#!/usr/bin/env python3
# pk: lane=engine; git=meridian-engine:scripts/patch_s109_vix_dhan.py
"""S109 (engine), 2026-12-04: compute_volatility_metrics_local.py takes India VIX from Dhan.

One edit, asserted to match exactly once: the lambda written by patch_s109_vix_fallback.py
(fetch_india_vix(max_attempts=2, ...)) becomes fetch_india_vix_dhan(), with a function-level import
on the line before the `try:`. The stored-value fallback is unchanged. Requires fetch_india_vix_dhan.py
beside the target. Dry run by default; --apply writes. Keeps line endings. Ends with ast.parse.
"""
import ast
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
TARGET = ROOT / "compute_volatility_metrics_local.py"
PAT = re.compile(r'(\r?\n)(    try:\r?\n        vix_payload = retry_call\(\r?\n            )'
                 r'lambda: fetch_india_vix\(max_attempts=2, sleep_seconds=1\.0\),  # S109-VIX-FALLBACK')
REP = (r'\1    from fetch_india_vix_dhan import fetch_india_vix_dhan  # S109-VIX-DHAN (NSE refused 2026-12-04)'
       r'\1\2lambda: fetch_india_vix_dhan(),  # S109-VIX-DHAN')


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    if not (ROOT / "fetch_india_vix_dhan.py").is_file():
        print("REFUSED: fetch_india_vix_dhan.py is not in the repo root")
        return 1
    ast.parse((ROOT / "fetch_india_vix_dhan.py").read_text(encoding="utf-8"))
    raw = TARGET.read_bytes()
    text = raw.decode("utf-8")
    if "S109-VIX-DHAN" in text:
        print("REFUSED: already applied")
        return 1
    n = len(PAT.findall(text))
    if n != 1:
        print(f"REFUSED: edit matches {n} times (need 1); is patch_s109_vix_fallback applied?")
        return 1
    new = PAT.sub(REP, text, count=1)
    ast.parse(new)
    a, b = text.count("\r\n"), new.count("\r\n")
    lf_only = new.count("\n") - b
    print(f"OK edit; bytes {len(raw)} -> {len(new.encode('utf-8'))}; CRLF lines {a} -> {b}; bare LF {lf_only}; ast.parse OK")
    if (a > 0 and lf_only != 0) or (a == 0 and b != 0):
        print("REFUSED: mixed line endings")
        return 1
    if apply:
        TARGET.write_bytes(new.encode("utf-8"))
    print("APPLIED" if apply else "DRY RUN (nothing written; add --apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
