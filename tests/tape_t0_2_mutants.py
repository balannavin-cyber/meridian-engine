#!/usr/bin/env python3
"""Tape T0.2 mutant harness (docs/tape/T0_2_recorder_1545_plan.md section 3). Same discipline as tests/tape_t0_1_mutants.py:
copy the tree, apply ONE exact-string patch (it must match exactly once -- "MUTANT NOT APPLIED" is a FAIL, never a
skip), run the named guard of tests/test_tape_t0_2.py against the copy and require FAIL **and** every named cell
printed red ("[XX] <cell text>"): a mutant that turns the guard red through some other cell is MISSED. The control
(the unpatched copy, same guard) must PASS. Required mutants decide the verdict; extras are reported separately.

  python3 tests/tape_t0_2_mutants.py [--repeat N] [--only NAME]

Local, inside Mon-Fri 08:30-16:00 IST: set TAPE_RULE23_OVERRIDE_R1=1 on the command line (operator ruling R-1); the
guard file refuses otherwise. Last line: "TAPE T0.2 MUTANTS PASS (R/R required caught xN, E/E extra caught, C/C
controls)" or FAIL.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPY = ["merdian_compute", "services", "tests/test_tape_t0.py", "tests/test_tape_t0_1.py", "tests/test_tape_t0_2.py",
        "tests/tape_t1a", "tests/rehearsal", "tests/run_offline.sh"]

R = "services/tape_runner/recorder.py"
C = "services/tape_runner/config.py"
S = "services/tape_runner/session.py"
ST = "services/tape_runner/stats.py"
RB = "services/tape_runner/rollback.sh"
# (name, guard, file, old, new, required, [cell texts that must print [XX]])
M = [
    ("N1-CLOSE-BACK-1530", "profile-1545", C, 'T_SESSION_END = "15:45"', 'T_SESSION_END = "15:30"', True,
     ["regular window = ruled profile"]),
    ("N2-EXPIRING-END-1545", "report-expected-silence", C, 'T_EXPIRING_END = "15:30"', 'T_EXPIRING_END = "15:45"', True,
     ["12-29 NIFTY (all expiring) silent after 15:30"]),
    ("N3-WD-WINDOW-END-UNCHANGED", "wd-window-1545", R,
     'self._close_ns = clk.ist_ns(self.day, self.win["session_end"])',
     'self._close_ns = clk.ist_ns(self.day, self.win["expiring_end"])', True, ["(a) stall from 15:35:00"]),
    ("N4-WD-WINDOW-END-1555", "wd-window-1545", R,
     "if not self.connected or self.ticker is None or now < self._open_ns or now > self._close_ns:\n",
     'if not self.connected or self.ticker is None or now < self._open_ns or now > clk.ist_ns(self.day, self.win["stop"]):\n',
     True, ["(c) silence from 15:44:50"]),
    ("N5-REPORT-COUNTS-EXPECTED-SILENCE", "report-expected-silence", ST,
     "e = self._sym_end[sym] = clk.ist_ns(self.day, hm) if hm else self._end_ns",
     "e = self._sym_end[sym] = self._end_ns", True, ["12-29 NIFTY (all expiring) silent after 15:30"]),
    ("N6-INDEX-IS-LIVE", "report-expected-silence", S,
     '    if role == "IDX":\n        return win["expiring_end"]\n', "", True, ["control 2"]),
    ("N7-EXPIRY-COMPARE", "expected-end", S,
     "if expiry is not None and str(expiry)[:10] == day:", "if expiry is not None and str(expiry)[:10] < day:", True,
     ["instrument cases"]),
    ("N8-STOP-OLD", "stop-1555", C, 'T_STOP = "15:55"', 'T_STOP = "15:40"', True, ["still recording 15:40"]),
    ("N9-INSTALL-BOUND-OLD", "guard-bounds", "services/tape_runner/install.sh",
     '-lt 1600 ]; then\n  die "market hours (Mon-Fri 08:30-16:00 IST); install',
     '-lt 1545 ]; then\n  die "market hours (Mon-Fri 08:30-16:00 IST); install', True,
     ["services/tape_runner/install.sh weekday bound"]),
    ("N10-ROLLBACK-NOT-ATOMIC", "rollback", RB,
     'ln -sfn "$DEST" "$APP_ROOT/current.new"\nmv -T "$APP_ROOT/current.new" "$APP_ROOT/current"\n',
     'ln -sfn "$DEST" "$APP_ROOT/current"\n', True, ["atomic repoint"]),
    ("N11-ROLLBACK-BOUND-OLD", "guard-bounds", RB,
     '-lt 1600 ]; then\n  die "market hours (Mon-Fri 08:30-16:00 IST); roll back',
     '-lt 1545 ]; then\n  die "market hours (Mon-Fri 08:30-16:00 IST); roll back', True,
     ["services/tape_runner/rollback.sh weekday bound"]),
    ("N12-RUN-OFFLINE-DROPS-T0-2", "run-offline", "tests/run_offline.sh",
     'python3 tests/test_tape_t0_2.py | tail -1; [ "${PIPESTATUS[0]}" -eq 0 ] || rc=1', "true", True, ["step order"]),
    # _set_ends' catch removed (the except re-raises): fault cell A must turn red
    ("N13-SET-ENDS-NO-CATCH", "expected-end", R,
     "        except Exception as exc:  # noqa: BLE001 -- a fault in the expiry rule must never stop recording\n",
     "        except Exception as exc:  # noqa: BLE001 -- a fault in the expiry rule must never stop recording\n            raise\n",
     True, ["fault cell A"]),
    # the guard around the fallback loop removed (its except re-raises): fault cell B must turn red, A must not need it
    ("N14-FALLBACK-NO-GUARD", "expected-end", R,
     "            except Exception as exc2:  # noqa: BLE001 -- the fallback ends as a logged no-op, never a raise\n",
     "            except Exception as exc2:  # noqa: BLE001 -- the fallback ends as a logged no-op, never a raise\n                raise\n",
     True, ["fault cell B"]),
    # restart-1545: a restarted process (state file present) must re-establish the expected ends ...
    ("N15-RESTART-SKIPS-ENDS", "restart-1545", R,
     "            if self.universe is not None:\n                self._set_ends()",
     "            if self.universe is not None and not self.had_state:\n                self._set_ends()", True,
     ["restart re-resolves and logs"]),
    # ... and a process started after the stop, on a day that recorded, must still write the report from the state file
    ("N16-RESTART-AFTER-STOP-NO-REPORT", "restart-1545", R,
     "recorded = self.had_state or self.ever_connected", "recorded = self.ever_connected", True,
     ["start at 15:56 (after the stop)"]),
    ("X15-REHEARSAL-BOUND-OLD", "guard-bounds", "tests/rehearsal/run_rehearsal.py",
     "< (16, 0)):", "< (15, 45)):", False, ["run_rehearsal.py bound"]),
    # Deleting the special-day branch outright is an EQUIVALENT mutant (measured 2026-12-10, MISSED): derive() sets
    # expiring_end = close on a special day, so every instrument still ends at the close. The branch is a second
    # guarantee, not the only one. This mutant makes the branch return a wrong time instead, which is observable.
    ("X16-SPECIAL-END-WRONG", "expected-end", S,
     '    if win.get("special"):\n        return win["session_end"]\n', '    if win.get("special"):\n        return win["start"]\n',
     False, ["Muhurat: every instrument"]),
    ("X17-OFFLINE-BUCKET-1545", "offline-unchanged", "merdian_compute/tape/minute.py",
     '    if hhmm >= "15:30":\n        return "post_1530"\n', '    if hhmm >= "15:45":\n        return "post_1530"\n', False,
     ["15:29 -> "]),
    ("X18-STAGE-BOUND-OLD", "guard-bounds", "tests/rehearsal/stage.sh",
     '-lt 1600 ]; then die "market hours"', '-lt 1545 ]; then die "market hours"', False,
     ["tests/rehearsal/stage.sh weekday bound"]),
]


def make_copy():
    d = tempfile.mkdtemp(prefix="tape_mut02_")
    for rel in COPY:
        src, dst = os.path.join(REPO, rel), os.path.join(d, rel)
        if os.path.isdir(src):
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
        else:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
    return d


def run_guard(root, guard):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PYTHONIOENCODING="utf-8")
    p = subprocess.run([sys.executable, os.path.join(root, "tests", "test_tape_t0_2.py"), "--root", root, "--repo", REPO,
                        "--only", guard], capture_output=True, text=True, env=env, timeout=900)
    lines = p.stdout.strip().splitlines() or [""]
    return p.returncode, lines


def red(lines, cell):
    return any(x.lstrip().startswith("[XX]") and cell in x for x in lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeat", type=int, default=1)
    ap.add_argument("--only", default=None)
    a = ap.parse_args()
    muts = [m for m in M if a.only in (None, m[0])]
    ok_all, req_caught, req_n, ext_caught, ext_n = True, 0, 0, 0, 0
    for name, guard, rel, old, new, required, cells in muts:
        caught, why = 0, ""
        for _ in range(a.repeat):
            d = make_copy()
            try:
                path = os.path.join(d, rel)
                text = open(path, encoding="utf-8").read()
                n = text.count(old)
                if n != 1:
                    why = "MUTANT NOT APPLIED (%d matches in %s)" % (n, rel)
                    print("%s %s" % (why, name))
                    break
                open(path, "w", encoding="utf-8", newline="").write(text.replace(old, new))
                rc, lines = run_guard(d, guard)
                miss = [c for c in cells if not red(lines, c)]
                if rc != 0 and "FAIL" in lines[-1] and not miss:
                    caught += 1
                else:
                    why = "rc=%s last=%r cells not red: %s" % (rc, lines[-1][:80], miss)
            finally:
                shutil.rmtree(d, ignore_errors=True)
        row = caught == a.repeat
        if required:
            req_n += 1
            req_caught += row
            ok_all &= row
        else:
            ext_n += 1
            ext_caught += row
        print("%s %s guard=%s cells=%s %d/%d%s%s" % ("CAUGHT" if row else "MISSED", name, guard, cells, caught, a.repeat,
                                                    "" if required else " (extra)", "" if row else " -- " + why))
    guards = sorted({m[1] for m in muts})
    ctl_ok = 0
    for guard in guards:
        good = True
        for _ in range(a.repeat):
            d = make_copy()
            try:
                rc, lines = run_guard(d, guard)
                good &= rc == 0 and "PASS" in lines[-1]
            finally:
                shutil.rmtree(d, ignore_errors=True)
        ctl_ok += good
        ok_all &= good
        print("%s control guard=%s" % ("PASS" if good else "FAIL", guard))
    print("TAPE T0.2 MUTANTS %s (%d/%d required caught x%d, %d/%d extra caught, %d/%d controls)"
          % ("PASS" if ok_all and ext_caught == ext_n else "FAIL", req_caught, req_n, a.repeat, ext_caught, ext_n,
             ctl_ok, len(guards)))
    return 0 if ok_all and ext_caught == ext_n else 1


if __name__ == "__main__":
    sys.exit(main())
