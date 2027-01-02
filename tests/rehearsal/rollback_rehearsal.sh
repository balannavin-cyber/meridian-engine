#!/usr/bin/env bash
# T0.2 fenced rollback rehearsal (operator, with sudo, outside Mon-Fri 08:30-16:00 IST):
#   cd ~/meridian-tape-dev && sudo bash tests/rehearsal/rollback_rehearsal.sh [prev-commit, default f6c3b7e]
# Builds two app directories in the REHEARSAL prefix /var/lib/tape/rehearsal_apps (never /var/lib/tape/app), each from
# `git archive <ref>` of the SAME paths install.sh ships (services/__init__.py services/tape_runner trading_calendar.py
# trading_calendar.json; read from install.sh itself):
#   <prev> the build to roll back to; default f6c3b7e, the build running on the retail box (FX-01, order-flow review)
#   <new>  this build (HEAD)
# points `current` at <new> (as install.sh would leave it), then runs THIS build's rollback.sh against that prefix:
# rollback to <prev>, then forward to <new>. After each step `current` must point at the intended build and that
# build's SESSION line must carry the close and stop its own config.py declares (derived per build, not hard-coded).
# After rolling forward, the new build must import trading_calendar as user tape with -I from the app directory, find
# its json inside that directory and read 2026-12-25 closed (IMPORT OK). Touches nothing of the production install,
# unit, timer or spool.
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
PREV="${1:-f6c3b7e}"
R="$VAR/rehearsal_apps"
PSHA="$("${G[@]}" rev-parse --short=12 "$PREV")"
NSHA="$("${G[@]}" rev-parse --short=12 HEAD)"
[ "$PSHA" != "$NSHA" ] || die "previous and new build are the same commit ($NSHA)"
# the paths install.sh archives, read from its own archive line, so the rehearsal cannot drift from the installer
PATHS="$(sed -n '/archive HEAD services/,/| tar/p' "$REPO/services/tape_runner/install.sh" | tr '\\\n' '  ' | sed -e 's/.*archive HEAD //' -e 's/|.*//')"
case " $PATHS " in *" services/tape_runner "*" trading_calendar.json "*) ;; *) die "could not read install.sh's archive paths: '$PATHS'" ;; esac
rm -rf "$R"
install -d -o root -g root -m 755 "$R"
for pair in "$PREV:$PSHA" "HEAD:$NSHA"; do
  ref="${pair%%:*}"; sha="${pair##*:}"
  install -d -o root -g root -m 755 "$R/$sha"
  # shellcheck disable=SC2086 -- PATHS is a word list of repository paths
  "${G[@]}" archive "$ref" $PATHS | tar -x -C "$R/$sha"
done
chown -R root:root "$R"; chmod -R u=rwX,go=rX "$R"
cp "$HERE/session_line.py" "$R/session_line.py"; chmod 644 "$R/session_line.py"
ln -sfn "$R/$NSHA" "$R/current"
line() { sudo -u tape "$VENV_PY" -I "$R/session_line.py" "$(readlink "$R/current")"; }
# the close and stop a build declares in its own config.py (so the check follows the build, not a literal)
profile() { sudo -u tape "$VENV_PY" -I -c 'import sys; sys.path.insert(0, sys.argv[1]); from services.tape_runner import config; print(config.T_SESSION_END, config.T_STOP)' "$1"; }
expect() {  # expect <label> <sha>: current points at <sha> and its SESSION line carries that build's close and stop
  local want="$R/$2" got c s L; got="$(readlink "$R/current")"
  [ "$got" = "$want" ] || die "$1: current -> $got, want $want"
  read -r c s <<<"$(profile "$want")" || die "$1: cannot read $2's config"
  L="$(line)"; echo "$1 current -> $got: $L"
  case "$L" in *" close=$c "*" stop=$s "*) ;; *) die "$1: SESSION line is not close=$c ... stop=$s: $L" ;; esac
}
echo "BEFORE      current -> $(readlink "$R/current"): $(line)"
TAPE_APP_ROOT="$R" TAPE_VENV_PY="$VENV_PY" bash "$R/$NSHA/services/tape_runner/rollback.sh" "$PSHA"
expect "ROLLED BACK" "$PSHA"
TAPE_APP_ROOT="$R" TAPE_VENV_PY="$VENV_PY" bash "$R/$NSHA/services/tape_runner/rollback.sh" "$NSHA"
expect "ROLLED FWD " "$NSHA"
# FX-01 (c): the rolled-forward build imports trading_calendar as user tape, -I (no cwd, no PYTHONPATH), from the app
# directory, finds its json inside that build and reads Christmas 2026 closed.
IMP="$(sudo -u tape "$VENV_PY" -I -c '
import os, sys
app = os.path.realpath(sys.argv[1]); sys.path.insert(0, sys.argv[1])
import trading_calendar as tc, services.tape_runner.recorder  # noqa: F401
f = os.path.realpath(str(tc.CALENDAR_FILE))
assert f.startswith(app + os.sep), "calendar outside the build: %s" % f
assert not tc.get_session_config_for_date("2026-12-25").is_open, "2026-12-25 reads open"
print("IMPORT OK trading_calendar=%s" % f)' "$R/current")" || die "the rolled-forward build does not import trading_calendar as user tape"
echo "$IMP"
echo "ROLLBACK REHEARSAL OK prev=$PSHA new=$NSHA"
