#!/usr/bin/env python3
# pk: lane=engine; git=meridian-engine:scripts/patch_s109_spot_close_guard.py
"""S109 (engine), 2026-12-04: capture_spot_1m_v2.py close guard follows the market-timing regime.

SEBI circular of 2026-10-15, effective 2026-12-07: the cash index trades to 15:30 (closing auction
15:30-15:40). The guard `MARKET_CLOSE_GUARD = dtime(15, 15)` (S70, for the 15:15-15:28 freeze of
2026-08-03..2026-12-04) would discard the 15:15-15:29 bars from 2026-12-07.

Change: ONE line is replaced by a date-keyed function and the same constant name, computed from
today's IST date at import (the script is a fresh process every minute). Every other use of
MARKET_CLOSE_GUARD is untouched. Expected values, written before any run:
    2026-07-31 -> 15:30   2026-08-03 -> 15:15   2026-12-04 -> 15:15   2026-12-07 -> 15:30

Dry run by default; --apply writes. Refuses (exit 1, nothing written) unless the old line occurs
exactly once and the marker S109-CLOSE-GUARD is absent. Keeps the file's line endings. Ends with
ast.parse of the result (rule 5) and an execution of the new function against the four dates.
"""
import ast
import datetime
import pathlib
import re
import sys

TARGET = pathlib.Path(__file__).resolve().parent.parent / "capture_spot_1m_v2.py"
OLD = re.compile(r"^MARKET_CLOSE_GUARD\s*=\s*dtime\(15, 15\)[^\r\n]*(?=\r?\n|\Z)", re.M)
NEW = '''def _s109_close_guard_for(d):
    # S109-CLOSE-GUARD (exclusive bound; the last kept bar is one minute earlier).
    #   to 2026-07-31             15:30  (no closing auction; 15:29 last)
    #   2026-08-03 .. 2026-12-04  15:15  (S70-CAS-WINDOW-GUARD: index frozen 15:15-15:28; 15:14 last)
    #   from 2026-12-07           15:30  (SEBI 2026-10-15: trading to 15:30, auction 15:30-15:40; 15:29 last)
    import datetime as _dt_s109
    if _dt_s109.date(2026, 8, 3) <= d <= _dt_s109.date(2026, 12, 6):
        return dtime(15, 15)
    return dtime(15, 30)


def _s109_today_ist():
    import datetime as _dt_s109
    return _dt_s109.datetime.now(IST).date()


MARKET_CLOSE_GUARD = _s109_close_guard_for(_s109_today_ist())  # S109-CLOSE-GUARD exclusive; date-keyed'''
EXPECT = {datetime.date(2026, 7, 31): datetime.time(15, 30), datetime.date(2026, 8, 3): datetime.time(15, 15),
          datetime.date(2026, 12, 4): datetime.time(15, 15), datetime.date(2026, 12, 7): datetime.time(15, 30)}


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    if not TARGET.is_file():
        print(f"FAIL: {TARGET} not found")
        return 1
    raw = TARGET.read_bytes()
    eol = "\r\n" if b"\r\n" in raw else "\n"
    text = raw.decode("utf-8")
    if "S109-CLOSE-GUARD" in text:
        print("REFUSED: already applied (marker S109-CLOSE-GUARD present)")
        return 1
    hits = OLD.findall(text)
    if len(hits) != 1:
        print(f"REFUSED: old guard line occurs {len(hits)} times (need 1)")
        for i, ln in enumerate(text.splitlines(), 1):
            if "MARKET_CLOSE_GUARD" in ln and "=" in ln.split("#")[0] and "<" not in ln:
                print(f"  line {i}: {ln!r}")
        return 1
    if not re.search(r"^IST\s*=", text, re.M) or text.index("IST =") > OLD.search(text).start():
        print("REFUSED: IST is not defined above the guard line")
        return 1
    new_text = OLD.sub(lambda m: NEW.replace("\n", eol), text, count=1)
    tree = ast.parse(new_text)  # rule 5
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_s109_close_guard_for")
    ns = {"dtime": datetime.time}
    exec(compile(ast.Module(body=[fn], type_ignores=[]), "<s109>", "exec"), ns)
    for d, want in EXPECT.items():
        got = ns["_s109_close_guard_for"](d)
        print(f"  {d} -> {got}  (expected {want})  {'OK' if got == want else 'FAIL'}")
        if got != want:
            print("REFUSED: function does not return the expected value")
            return 1
    uses = len(re.findall(r"MARKET_CLOSE_GUARD", new_text))
    print(f"old line: {hits[0]!r}")
    print(f"eol {'CRLF' if eol != chr(10) else 'LF'}; bytes {len(raw)} -> {len(new_text.encode('utf-8'))}; "
          f"MARKET_CLOSE_GUARD now appears {uses} times; ast.parse OK")
    if apply:
        TARGET.write_bytes(new_text.encode("utf-8"))
    print("APPLIED" if apply else "DRY RUN (nothing written; add --apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
