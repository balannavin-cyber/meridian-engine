#!/usr/bin/env bash
# Box x5 matrix for the tape recorder build (retail box, as the operator; no sudo, no network, no credentials).
#   cd ~/meridian-tape-dev && bash tests/rehearsal/box_x5.sh
# The documented x5 loop (FX-01, order-flow review 28 Dec 2026): tests/run_offline.sh is not used for these because
# tests/test_tape_t0_2.py (g_run_offline) pins that file's exact 45-step list; a new step there would turn the T0.2
# suite red. This file is the list instead, and tests/test_tape_fx01_rehearsal.py checks that it names FX-01.
#   1. each guard suite x5;  2. each mutant harness --repeat 5 (T0 included: recorder.py changed in FX-01).
# Every run's last line and rc go to ~/tape_x5_<UTC stamp>.log. Exit 0 only if every run exits 0.
# Refused Mon-Fri 08:30-16:00 IST (recording hours on this box).
set -uo pipefail
ist=$(TZ=Asia/Kolkata date +%u/%H%M); dow=${ist%%/*}; hhmm=$((10#${ist##*/}))
if [ "$dow" -le 5 ] && [ "$hhmm" -ge 830 ] && [ "$hhmm" -lt 1600 ]; then echo "X5 REFUSED: recording hours" >&2; exit 2; fi
# One heavy job at a time (engine, 28 and 29 Dec 2026). The pattern is matched against other processes' command lines;
# this script's own command line ("bash .../box_x5.sh") holds none of these words.
busy=$(pgrep -af 'data1_build|data1_wallvol|data1_month|run_dim1r|backfill_gamma_v2|tests/run_offline.sh' || true)
if [ -n "$busy" ]; then echo "X5 REFUSED: another heavy job is running:" >&2; echo "$busy" >&2; exit 2; fi
cd "$(git -C "$(dirname "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
LOG="$HOME/tape_x5_$(date -u +%Y%m%dT%H%M%SZ).log"
echo "head $(git rev-parse --short=12 HEAD)" | tee "$LOG"
SUITES=(tests/test_tape_t0.py tests/test_tape_t0_1.py tests/test_tape_t0_2.py tests/test_tape_gate.py
        tests/test_tape_t0_2_fixtures.py tests/test_tape_fx01_calendar_gate.py tests/test_tape_fx01_rehearsal.py)
HARNESSES=(tests/tape_mutants.py tests/tape_t0_1_mutants.py tests/tape_t0_2_mutants.py tests/tape_gate_mutants.py
           tests/tape_fx01_mutants.py)
rc=0
run() {  # run <label> <cmd...>: one line per run, rc checked. The label is shifted off before the command runs.
  local label="$1" out r; shift
  out="$("$@" 2>&1)"; r=$?
  echo "$label rc=$r | $(printf '%s\n' "$out" | tail -1)" | tee -a "$LOG"
  [ "$r" -eq 0 ] || rc=1
}
for s in "${SUITES[@]}"; do for i in 1 2 3 4 5; do run "$s#$i" python3 "$s"; done; done
for h in "${HARNESSES[@]}"; do run "$h" python3 "$h" --repeat 5; done
echo "TAPE X5 $([ $rc -eq 0 ] && echo PASS || echo FAIL) (log $LOG)" | tee -a "$LOG"
exit $rc
