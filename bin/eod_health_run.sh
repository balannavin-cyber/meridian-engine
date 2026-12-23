#!/usr/bin/env bash
# FIX1 (2026-12-23, FX-11) -- runs the EOD health check and alerts with the right word.
# Replaces the cron form `python3 scripts/eod_health_check.py --date prev >> log || eod_alert.sh "...FAILED..."`,
# which said FAILED on every WARN because the script exited 1 for both.
#   rc 0 -> no alert;  rc 3 -> "WARN";  any other non-zero rc -> "FAILED (rc=N)".
# Proposed cron line (engine applies):
#   45 0 * * 2-6 cd /home/ssm-user/meridian-engine && source .env && bash bin/eod_health_run.sh
# EOD_PY, EOD_ALERT and EOD_ROOT exist only so the test can substitute fakes.
root="${EOD_ROOT:-/home/ssm-user/meridian-engine}"
py="${EOD_PY:-python3}"
alert="${EOD_ALERT:-bin/eod_alert.sh}"
cd "$root" || exit 0
"$py" scripts/eod_health_check.py --date prev >> logs/eod_health_check.log 2>&1
rc=$?
case "$rc" in
  0) ;;
  3) bash "$alert" "eod_health_check WARN for the previous trading day - see logs/eod_health_check.log" ;;
  *) bash "$alert" "eod_health_check FAILED (rc=$rc) for the previous trading day - see logs/eod_health_check.log" ;;
esac
exit 0
