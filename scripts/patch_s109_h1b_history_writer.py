#!/usr/bin/env python3
"""S109 H1-B step 5 (writer half): write_gex_cycle_history_local.py stores which wall window produced the walls.

Two hunks, applied together or not at all:
  1. fetch_walls() also selects window_kind, move_status, move_to_stop_points from v_gex_strike_walls.
  2. build_row() writes them as wall_window_kind, wall_move_status, wall_move_to_stop_points.
WRITER_VERSION is not changed. Needs sql/2026-12-05_s109_h1b_gex_cycle_history_wall_provenance.sql applied first.

Dry run by default; --apply writes. Each anchor must match exactly once; a second run refuses (marker S109-H1B-PROV).
Line endings and BOM are kept. Ends with ast.parse on the result.
    python scripts/patch_s109_h1b_history_writer.py            (dry run)
    python scripts/patch_s109_h1b_history_writer.py --apply
"""
import ast, re, sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent / "write_gex_cycle_history_local.py"
MARK = "S109-H1B-PROV"
H1_OLD = '    return _one("v_gex_strike_walls", "call_wall,put_wall",'
H1_NEW = '    return _one("v_gex_strike_walls", "call_wall,put_wall,window_kind,move_status,move_to_stop_points",  # S109-H1B-PROV'
H2_OLD = '        "put_wall_strike": walls.get("put_wall"),'
H2_ADD = ['        "wall_window_kind": walls.get("window_kind"),  # S109-H1B-PROV',
          '        "wall_move_status": walls.get("move_status"),',
          '        "wall_move_to_stop_points": walls.get("move_to_stop_points"),']


def main() -> int:
    apply = "--apply" in sys.argv[1:]
    raw = TARGET.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    eol = "\r\n" if text.count("\r\n") > text.count("\n") - text.count("\r\n") else "\n"
    lines = text.split(eol)
    if MARK in text:
        print(f"REFUSED: {TARGET.name} already carries {MARK}; nothing done"); return 1
    i1 = [i for i, l in enumerate(lines) if l == H1_OLD]
    i2 = [i for i, l in enumerate(lines) if l == H2_OLD]
    if len(i1) != 1 or len(i2) != 1:
        print(f"REFUSED: anchors matched {len(i1)} and {len(i2)} times (each must match once); nothing done"); return 1
    if '"call_wall_strike": walls.get("call_wall"),' not in lines[i2[0] - 1]:
        print("REFUSED: the line before the put_wall_strike anchor is not call_wall_strike; nothing done"); return 1
    out = list(lines)
    out[i1[0]] = H1_NEW
    out[i2[0] + 1:i2[0] + 1] = H2_ADD
    new = eol.join(out)
    ast.parse(new)
    print(f"target {TARGET}")
    print(f"eol {'CRLF' if eol == chr(13) + chr(10) else 'LF'}  bom {bom}  lines {len(lines)} -> {len(out)}")
    print(f"hunk 1 at line {i1[0] + 1}; hunk 2 after line {i2[0] + 1} (+{len(H2_ADD)} lines)")
    if not apply:
        print("DRY RUN: nothing written. Re-run with --apply."); return 0
    TARGET.write_bytes((b"\xef\xbb\xbf" if bom else b"") + new.encode("utf-8"))
    print("APPLIED"); return 0


if __name__ == "__main__":
    sys.exit(main())
