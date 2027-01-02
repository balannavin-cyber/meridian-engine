#!/usr/bin/env python3
"""Print the SESSION line the Recorder of the build in <app_dir> logs at construction (T0.2 rollback rehearsal).

  python -I tests/rehearsal/session_line.py <app_dir> [YYYY-MM-DD]

<app_dir> holds services/__init__.py and services/tape_runner/ (an install.sh app directory, or `current`). The
Recorder is constructed with no Kite, no ticker and no S3 in a throwaway root: nothing connects, nothing is uploaded,
nothing under /var/lib/tape is touched. Works for any build that has the SESSION log line (T0.1 onwards).
Exit 0 with exactly one SESSION line printed, 1 otherwise.
"""
import shutil
import sys
import tempfile

app = sys.argv[1]
day = sys.argv[2] if len(sys.argv) > 2 else "2026-12-14"      # an ordinary Monday, not a special date
sys.path.insert(0, app)

from services.tape_runner import clock as clk  # noqa: E402
from services.tape_runner.recorder import Recorder  # noqa: E402


class _Clock:
    def __init__(self):
        self.ns = clk.ist_ns(day, "08:50")

    def now_ns(self):
        return self.ns

    def sleep(self, s):
        self.ns += int(s * 1e9)


root = tempfile.mkdtemp(prefix="tape_session_line_")
lines = []
try:
    Recorder(None, lambda: None, None, _Clock(), root=root, bucket="none", threaded=False, log=lines.append)
finally:
    shutil.rmtree(root, ignore_errors=True)
sess = [x for x in lines if x.startswith("SESSION ")]
for x in sess:
    print(x)
sys.exit(0 if len(sess) == 1 else 1)
