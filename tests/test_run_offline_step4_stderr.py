"""FX-65 / TD-S110-NEW-11: step 4 of tests/run_offline.sh must not discard its error output.

Until this change step 4 ran `python3 tests/test_execution_log_child.py 2>/dev/null | tail -1`.
From 15 Dec (daf03ab) the step failed on main at its source check: the AssertionError went to
/dev/null, the step's last line read "PASS ledger down does not raise", and the suite printed
OFFLINE FAIL without saying which step had failed or why.

What would make this test fail: the step-4 line in run_offline.sh still discarding stderr. With
the ingest's OI-guard call removed (a forced failure), the step's AssertionError must then reach
the suite's output file and the mini-suite must exit 1 with OFFLINE FAIL. A control run on the
real ingest file must exit 0 with OFFLINE PASS, so the check is not passing on a broken harness.

The step-4 line, the rc start and the two closing lines are taken VERBATIM from run_offline.sh;
nothing in this file restates them. Run from the repo root:  ( ulimit -v 700000; python3 tests/test_run_offline_step4_stderr.py )
No network, no database: step 4 stubs `requests`. Runs in a temp copy of the files it needs.
"""
import ast
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
suite = (ROOT / "tests" / "run_offline.sh").read_text().splitlines()

step4 = [l for l in suite if l.startswith('echo "== 4/')]
assert len(step4) == 1, f"expected one step-4 line in run_offline.sh, found {len(step4)}"
closing = [l for l in suite if l.startswith('echo "OFFLINE ') or l.strip() == "exit $rc"]
assert len(closing) == 2, closing
assert "rc=0" in suite, "run_offline.sh no longer starts rc at 0"
mini = "\n".join(["#!/usr/bin/env bash", 'cd "$(dirname "$0")/.."', "rc=0", step4[0], *closing]) + "\n"


def drop_oi_guard_call(src: str) -> str:
    """The forced failure: remove the S110_OI_GUARD log_child_run statement (by ast line span)."""
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if (isinstance(node, ast.Expr) and isinstance(node.value, ast.Call)
                and getattr(node.value.func, "id", "") == "log_child_run"
                and any(k.arg == "error" and "S110_OI_GUARD" in ast.unparse(k.value) for k in node.value.keywords)):
            lines = src.splitlines(keepends=True)
            indent = lines[node.lineno - 1][: len(lines[node.lineno - 1]) - len(lines[node.lineno - 1].lstrip())]
            return "".join(lines[: node.lineno - 1] + [indent + "pass\n"] + lines[node.end_lineno:])
    raise AssertionError("no S110_OI_GUARD log_child_run call found to remove")


def run(ingest_src: str) -> tuple[int, str]:
    with tempfile.TemporaryDirectory(prefix="fx65_step4_") as d:
        d = Path(d)
        shutil.copytree(ROOT / "core", d / "core")
        (d / "tests").mkdir()
        shutil.copy(ROOT / "tests" / "test_execution_log_child.py", d / "tests")
        (d / "ingest_option_chain_local.py").write_text(ingest_src)
        (d / "tests" / "mini_suite.sh").write_text(mini)
        out = d / "suite.txt"
        with open(out, "w") as fh:     # as on the box: the suite's stdout and stderr both to one file
            r = subprocess.run(["bash", str(d / "tests" / "mini_suite.sh")], cwd=d, stdout=fh, stderr=subprocess.STDOUT)
        return r.returncode, out.read_text()


# The mini-suite needs a working bash (Linux, the box). Without one this check cannot run: it
# REFUSES with exit 2, never a FAIL that reads like a finding (on Windows `bash` may be the WSL
# launcher with no distribution, which exits 1 without running anything).
try:
    probe = subprocess.run(["bash", "-c", "echo bash-ok"], capture_output=True, text=True, timeout=30)
    bash_ok = probe.returncode == 0 and probe.stdout.strip() == "bash-ok"
except (OSError, subprocess.TimeoutExpired):
    bash_ok = False
if not bash_ok:
    print("REFUSED: no working bash here; run this check on Linux (the box or the lane's copy)")
    sys.exit(2)

real = (ROOT / "ingest_option_chain_local.py").read_text()
fails = 0

rc, text = run(real)
ok = rc == 0 and "CHILD RUN ALL PASS" in text and text.rstrip().endswith("OFFLINE PASS")
last = text.rstrip().splitlines()[-1] if text.strip() else "(no output)"
print(f"{'PASS' if ok else 'FAIL'}  control, real ingest: exit {rc} (want 0), last line: {last}")
fails += not ok

rc, text = run(drop_oi_guard_call(real))
ok = rc == 1 and "AssertionError" in text and "child-run call sites" in text and text.rstrip().endswith("OFFLINE FAIL")
last = text.rstrip().splitlines()[-1] if text.strip() else "(no output)"
print(f"{'PASS' if ok else 'FAIL'}  forced failure, OI-guard call removed: exit {rc} (want 1), "
      f"AssertionError in suite file: {'AssertionError' in text}, last line: {last}")
fails += not ok

print("STEP4 STDERR ALL PASS" if fails == 0 else f"STEP4 STDERR {fails} FAIL")
sys.exit(1 if fails else 0)
