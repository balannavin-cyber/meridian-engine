#!/usr/bin/env bash
# MERIDIAN tape runner (T0.2) one-step rollback / roll-forward. Run by the operator on the retail box:
#   sudo bash /var/lib/tape/app/current/services/tape_runner/rollback.sh <sha>
# Repoints /var/lib/tape/app/current at /var/lib/tape/app/<sha>, a directory install.sh already created (install.sh
# never deletes one, and prints "previous current -> ..." before each switch). Never builds, copies or deletes an app
# directory; never touches the unit, the timer, the venv, /etc/tape, the spool or the state. The target takes effect
# at the next service start (the 08:50 timer); a running process keeps the code it loaded. Refused Mon-Fri
# 08:30-16:00 IST, the same window as install.sh. Exit 0 only after the read-back matches.
set -euo pipefail

APP_ROOT="${TAPE_APP_ROOT:-/var/lib/tape/app}"              # override: tests and the fenced rehearsal only
VENV_PY="${TAPE_VENV_PY:-/var/lib/tape/venv/bin/python}"    # override: tests only

die() { echo "ROLLBACK REFUSED: $*" >&2; exit 2; }

[ "$#" -eq 1 ] || die "usage: rollback.sh <sha>  (an existing $APP_ROOT/<sha>)"
SHA="$1"

# 1. root, and not during market hours (Mon-Fri 08:30-16:00 IST = recorder stop 15:55 + 5 min)
[ "$(id -u)" -eq 0 ] || die "run with sudo"
ist=$(TZ=Asia/Kolkata date +%u/%H%M); dow=${ist%%/*}; hhmm=$((10#${ist##*/}))
if [ "$dow" -le 5 ] && [ "$hhmm" -ge 830 ] && [ "$hhmm" -lt 1600 ]; then
  die "market hours (Mon-Fri 08:30-16:00 IST); roll back after 16:00 or at the weekend"
fi

# 2. the target: a sha-named directory under APP_ROOT, complete, importable by user tape
[[ "$SHA" =~ ^[0-9a-f]{7,40}$ ]] || die "not a commit sha: '$SHA'"
DEST="$APP_ROOT/$SHA"
[ -d "$DEST" ] || die "missing $DEST (only a directory install.sh created can be a target)"
for f in services/__init__.py services/tape_runner/__init__.py services/tape_runner/__main__.py \
         services/tape_runner/config.py services/tape_runner/session.py services/tape_runner/recorder.py \
         services/tape_runner/stats.py services/tape_runner/segments.py services/tape_runner/uploader.py; do
  [ -f "$DEST/$f" ] || die "incomplete $DEST: no $f"
done
# -I: no current directory, no PYTHONPATH, no user site on sys.path, so the import can only come from $DEST (run
# from inside a clone, a plain -c would import the clone's code and the check would pass for the wrong tree).
PROFILE=$(sudo -u tape "$VENV_PY" -I -c \
  'import sys; sys.path.insert(0, sys.argv[1]); from services.tape_runner import config; import services.tape_runner.recorder; print("close=%s stop=%s" % (config.T_SESSION_END, config.T_STOP))' \
  "$DEST") || die "$DEST does not import as user tape"

# 3. atomic repoint, then read back
ln -sfn "$DEST" "$APP_ROOT/current.new"
mv -T "$APP_ROOT/current.new" "$APP_ROOT/current"
got="$(readlink "$APP_ROOT/current")"
[ "$got" = "$DEST" ] || die "read-back: current -> '$got', want '$DEST'"
echo "ROLLBACK OK current=$SHA ($PROFILE)"
