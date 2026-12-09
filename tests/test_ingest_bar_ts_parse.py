#!/usr/bin/env python3
"""S110 T21b: fetch_last_spot_bar parses every PostgREST stamp width on Python 3.10 and fails closed on garbage.

fetch_last_spot_bar is taken from ingest_option_chain_local.py's own source (ast); requests.get is faked.
No network, no database. Cells:
  P1-P5 fraction widths 0, 1, 2, 5 (the S110 3.10 failure) and 6 -> parsed to the right UTC instant
  P6 a 'Z' suffix   P7 a naive stamp (taken as UTC)   P8 garbage -> None (no bar), never an exception
Mutant M1 puts the bare fromisoformat back: P4 (5 digits) must fail under it on Python 3.10.
"""
from __future__ import annotations
import ast, sys, types
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO))
SRC = (REPO / "ingest_option_chain_local.py").read_text()


class _Resp:
    def __init__(self, rows): self._rows = rows
    def raise_for_status(self): pass
    def json(self): return self._rows


def load(src: str, stamp: str):
    tree = ast.parse(src)
    fn = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "fetch_last_spot_bar"]
    mod = types.ModuleType("bar")
    exec("from __future__ import annotations\nfrom datetime import datetime, timezone\n"
         "from core.ts_parse import parse_pg_ts\n", mod.__dict__)
    mod.SPOT_INSTRUMENT_ID = {"SENSEX": 1}
    mod.SUPABASE_URL, mod.SUPABASE_KEY = "https://stub.invalid", "k"
    mod.requests = types.SimpleNamespace(get=lambda *a, **k: _Resp([{"bar_ts": stamp, "close": 84264.89}]))
    exec(compile(ast.Module(body=fn, type_ignores=[]), "ingest", "exec"), mod.__dict__)
    return mod


T0 = datetime(2026, 12, 7, 9, 59, tzinfo=timezone.utc)
CASES = {
    "P1 width 0": ("2026-12-07T09:59:00+00:00", T0),
    "P2 width 1": ("2026-12-07T09:59:00.5+00:00", T0.replace(microsecond=500000)),
    "P3 width 2": ("2026-12-07T09:59:00.25+00:00", T0.replace(microsecond=250000)),
    "P4 width 5": ("2026-12-07T09:59:00.12345+00:00", T0.replace(microsecond=123450)),
    "P5 width 6": ("2026-12-07T09:59:00.123456+00:00", T0.replace(microsecond=123456)),
    "P6 Z": ("2026-12-07T09:59:00Z", T0),
    "P7 naive": ("2026-12-07T09:59:00", T0),
    "P8 garbage": ("not-a-time", None),
}


def run(src):
    res = {}
    for name, (stamp, want) in CASES.items():
        try:
            got = load(src, stamp).fetch_last_spot_bar("SENSEX")
            ok = (got is None) if want is None else (got is not None and got[0] == want and got[1] == 84264.89)
        except Exception as e:  # noqa: BLE001
            got, ok = f"raised {type(e).__name__}", False
        res[name] = ok
    return res


def main():
    res = run(SRC)
    for k, v in res.items():
        print(("PASS  " if v else "FAIL  ") + k)
    old = ('    ts = parse_pg_ts(rows[0]["bar_ts"])\n',
           '    ts = datetime.fromisoformat(str(rows[0]["bar_ts"]).replace("Z", "+00:00"))\n'
           '    ts = ts if ts.tzinfo else ts.replace(tzinfo=timezone.utc)\n')
    assert SRC.count(old[0]) == 1
    m = run(SRC.replace(*old))
    caught = not all(m.values())
    print(f"M1 bare fromisoformat: failing {[k for k, v in m.items() if not v]} -> {'caught' if caught else 'NOT CAUGHT'}")
    if sys.version_info < (3, 11) and not caught:
        return 1
    if not all(res.values()):
        print("BAR TS FAIL"); return 1
    print("BAR TS PASS" + ("" if sys.version_info < (3, 11) else " (mutant check meaningful on Python 3.10 only)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
