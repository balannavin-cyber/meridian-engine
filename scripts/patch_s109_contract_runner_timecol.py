#!/usr/bin/env python3
# pk: lane=engine; git=meridian-engine:scripts/patch_s109_contract_runner_timecol.py
"""S109 (engine), 2026-12-04: check_contracts_shadow.py can judge an intraday product whose time
column is not named "ts" (the four tape_live_* tables use ts_ist).

read_product() bounded the newest-row read by a TIMESTAMP only when time_col == "ts", and by a DATE
otherwise. For an intraday product on another column that reads `ts_ist <= '<today>'` (midnight), so
today's rows are never seen and the product reads MISSING all day.

One edit, asserted to match exactly once:
    if t == "ts" else      ->      if (t == "ts" or not is_daily(c)) else
Every existing contract keeps its behaviour: time_col "ts" still gets the timestamp bound; a daily
product on another column still gets the date bound. Only a non-daily product on a non-"ts" column
changes (none existed on 2026-11-30). Dry run by default; --apply writes. Keeps line endings.
"""
import ast
import pathlib
import sys

TARGET = pathlib.Path(__file__).resolve().parent.parent / "check_contracts_shadow.py"
OLD = 'bound = as_of.isoformat() if t == "ts" else as_of.astimezone(IST).date().isoformat()'
NEW = 'bound = as_of.isoformat() if (t == "ts" or not is_daily(c)) else as_of.astimezone(IST).date().isoformat()  # S109-TIMECOL'


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    raw = TARGET.read_bytes()
    text = raw.decode("utf-8")
    if "S109-TIMECOL" in text:
        print("REFUSED: already applied")
        return 1
    n = text.count(OLD)
    if n != 1:
        print(f"REFUSED: old line occurs {n} times (need 1)")
        return 1
    if "def is_daily(" not in text:
        print("REFUSED: is_daily() not found")
        return 1
    new = text.replace(OLD, NEW, 1)
    ast.parse(new)
    print(f"OK edit; bytes {len(raw)} -> {len(new.encode('utf-8'))}; CRLF lines {text.count(chr(13)+chr(10))} -> {new.count(chr(13)+chr(10))}; ast.parse OK")
    if apply:
        TARGET.write_bytes(new.encode("utf-8"))
    print("APPLIED" if apply else "DRY RUN (nothing written; add --apply)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
