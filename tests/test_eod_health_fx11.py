#!/usr/bin/env python3
"""FIX1 FX-11 (fix lane, 2026-12-23): the EOD health check's exit codes, its
index_futures_snapshots floor, and the cron wrapper's alert wording.

What each cell would catch (CLAUDE.md rule 0):
  E1 WARN-only results exit 3, not 1           (the old code exited 1 for WARN)
  E2 FAIL with WARN exits 1                    (FAIL must win)
  E3 OK and NOT AUDITABLE only exit 0          (no alert on a clean or back-dated run)
  E4 WARN is not 2                             (2 is argparse's code for a bad argument)
  F1 a normal futures day (77 per symbol, 154) is not below the floor   (old floor 250 warned)
  F2 a day three points short per symbol (148) is below the floor       (floor not too loose)
  F3 the futures cadence note no longer says "~1/min"
  F4 a day two points short per symbol (150) is not below the floor  (floor not too tight)
  W1 wrapper, rc 0: no alert
  W2 wrapper, rc 3: one alert containing "WARN" and not "FAILED"
  W3 wrapper, rc 1: one alert containing "FAILED (rc=1)"
  W4 wrapper, rc 2: "FAILED (rc=2)" (a bad invocation is a failure, not a warning)
  W5 wrapper exits 0 in every case (cron must not mail on its own)
Run: python3 tests/test_eod_health_fx11.py   (exit 0 PASS, 1 FAIL). No network, no database.
W1-W5 need a POSIX bash and run only on Linux (the box). On Windows they print SKIP and the
final line says so: a Windows PASS is not a full PASS; the box run is the one that counts.
"""
from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
fails: list[str] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    if not ok:
        fails.append(f"{name} {detail}".strip())


def load_module():
    spec = importlib.util.spec_from_file_location("eod_health_check", REPO / "scripts" / "eod_health_check.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_wrapper(rc: int) -> tuple[int, list[str]]:
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "logs").mkdir()
        (root / "scripts").mkdir()
        fake_py = root / "fake_py.sh"
        fake_py.write_text(f"#!/usr/bin/env bash\nexit {rc}\n")
        fake_py.chmod(0o755)
        calls = root / "alert_calls.txt"
        fake_alert = root / "fake_alert.sh"
        fake_alert.write_text(f'#!/usr/bin/env bash\nprintf "%s\\n" "$1" >> "{calls}"\n')
        fake_alert.chmod(0o755)
        env = dict(os.environ, EOD_ROOT=str(root), EOD_PY=str(fake_py), EOD_ALERT=str(fake_alert))
        p = subprocess.run(["bash", str(REPO / "bin" / "eod_health_run.sh")], env=env,
                           capture_output=True, text=True, timeout=30)
        lines = calls.read_text().splitlines() if calls.exists() else []
        return p.returncode, lines


def main() -> int:
    try:
        m = load_module()
    except Exception as e:  # noqa: BLE001
        print(f"FAIL import: {e}")
        print("EOD FX-11 FAIL (import)")
        return 1

    f = getattr(m, "exit_code_for", None)
    check("E0 exit_code_for exists", callable(f))
    if callable(f):
        check("E1", f([m.OK, m.WARN, m.OK]) == 3, f"got {f([m.OK, m.WARN, m.OK])}")
        check("E2", f([m.WARN, m.FAIL]) == 1, f"got {f([m.WARN, m.FAIL])}")
        check("E3", f([m.OK, m.NA]) == 0 and f([]) == 0)
        check("E4", f([m.WARN]) != 2)

    rows = {t[0]: t for t in m.PRIMARY}
    fut = rows.get("index_futures_snapshots")
    check("F0 futures row present", fut is not None)
    if fut:
        floor, note = fut[2], fut[5]
        check("F1", not (154 < floor), f"floor {floor}")
        check("F2", 148 < floor, f"floor {floor}")
        check("F3", "1/min" not in note, f"note {note!r}")
        check("F4", not (150 < floor), f"floor {floor}")

    wrapper = REPO / "bin" / "eod_health_run.sh"
    check("W0 wrapper exists", wrapper.exists())
    skipped = os.name == "nt"
    if skipped:
        print("SKIP W1-W5: no POSIX bash on Windows; run this test on the box")
    if wrapper.exists() and not skipped:
        rc0, a0 = run_wrapper(0)
        rc3, a3 = run_wrapper(3)
        rc1, a1 = run_wrapper(1)
        rc2, a2 = run_wrapper(2)
        check("W1", a0 == [], f"{a0}")
        check("W2", len(a3) == 1 and "WARN" in a3[0] and "FAILED" not in a3[0], f"{a3}")
        check("W3", len(a1) == 1 and "FAILED (rc=1)" in a1[0], f"{a1}")
        check("W4", len(a2) == 1 and "FAILED (rc=2)" in a2[0], f"{a2}")
        check("W5", (rc0, rc3, rc1, rc2) == (0, 0, 0, 0), f"{(rc0, rc3, rc1, rc2)}")

    for x in fails:
        print("FAIL", x)
    if fails:
        print(f"EOD FX-11 FAIL ({len(fails)})")
    elif skipped:
        print("EOD FX-11 PASS (W1-W5 SKIPPED on Windows; not a full pass)")
    else:
        print("EOD FX-11 PASS")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
