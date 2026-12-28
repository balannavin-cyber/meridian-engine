#!/usr/bin/env bash
# T0.2 fenced rollback rehearsal (operator, with sudo, outside Mon-Fri 08:30-16:00 IST):
#   cd ~/meridian-tape-dev && sudo bash tests/rehearsal/rollback_rehearsal.sh [prev-commit, default bedced5]
# Builds two app directories in the REHEARSAL prefix /var/lib/tape/rehearsal_apps (never /var/lib/tape/app):
#   <prev> from `git archive <prev> services/__init__.py services/tape_runner` (the pre-T0.2 build, close 15:30 stop 15:40)
#   <new>  from `git archive HEAD   services/__init__.py services/tape_runner` (this build, close 15:45 stop 15:55)
# points `current` at <new> (as install.sh would leave it), then runs THIS build's rollback.sh against that prefix:
# rollback to <prev>, show the rolled-back build's SESSION line (must read close=15:30 ... stop=15:40), roll forward
# to <new> (must read close=15:45 ... stop=15:55). Touches nothing of the production install, unit, timer or spool.
set -euo pipefail
die() { echo "ROLLBACK REHEARSAL REFUSED: $*" >&2; exit 2; }
[ "$(id -u)" -eq 0 ] || die "run with sudo"
ist=$(TZ=Asia/Kolkata date +%u/%H%M); dow=${ist%%/*}; hhmm=$((10#${ist##*/}))
if [ "$dow" -le 5 ] && [ "$hhmm" -ge 830 ] && [ "$hhmm" -lt 1600 ]; then die "market hours (Mon-Fri 08:30-16:00 IST)"; fi
id tape >/dev/null 2>&1 || die "user tape does not exist"
VAR="${TAPE_REHEARSAL_VAR:-/var/lib/tape}"   # override: tests only (FX-01, fix lane)
VENV_PY="$VAR/venv/bin/python"
[ -x "$VENV_PY" ] || die "missing $VENV_PY"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(git -C "$HERE" rev-parse --show-toplevel)"
G=(git -c safe.directory="$REPO" -C "$REPO")
[ -z "$("${G[@]}" status --porcelain -- services tests/rehearsal)" ] || die "uncommitted changes under services/ or tests/rehearsal/"
PREV="${1:-bedced5}"
R="$VAR/rehearsal_apps"
PSHA="$("${G[@]}" rev-parse --short=12 "$PREV")"
NSHA="$("${G[@]}" rev-parse --short=12 HEAD)"
[ "$PSHA" != "$NSHA" ] || die "previous and new build are the same commit ($NSHA)"
rm -rf "$R"
install -d -o root -g root -m 755 "$R"
for pair in "$PREV:$PSHA" "HEAD:$NSHA"; do
  ref="${pair%%:*}"; sha="${pair##*:}"
  install -d -o root -g root -m 755 "$R/$sha"
  "${G[@]}" archive "$ref" services/__init__.py services/tape_runner | tar -x -C "$R/$sha"
done
chown -R root:root "$R"; chmod -R u=rwX,go=rX "$R"
cp "$HERE/session_line.py" "$R/session_line.py"; chmod 644 "$R/session_line.py"
ln -sfn "$R/$NSHA" "$R/current"
line() { sudo -u tape "$VENV_PY" -I "$R/session_line.py" "$(readlink "$R/current")"; }
echo "BEFORE      current -> $(readlink "$R/current"): $(line)"
TAPE_APP_ROOT="$R" TAPE_VENV_PY="$VENV_PY" bash "$R/$NSHA/services/tape_runner/rollback.sh" "$PSHA"
L="$(line)"; echo "ROLLED BACK current -> $(readlink "$R/current"): $L"
case "$L" in *" close=15:30 "*" stop=15:40"*) ;; *) die "rolled-back SESSION line is not close=15:30 ... stop=15:40: $L" ;; esac
TAPE_APP_ROOT="$R" TAPE_VENV_PY="$VENV_PY" bash "$R/$NSHA/services/tape_runner/rollback.sh" "$NSHA"
L="$(line)"; echo "ROLLED FWD  current -> $(readlink "$R/current"): $L"
case "$L" in *" close=15:45 "*" stop=15:55 "*) ;; *) die "rolled-forward SESSION line is not close=15:45 ... stop=15:55: $L" ;; esac
echo "ROLLBACK REHEARSAL OK prev=$PSHA new=$NSHA"
