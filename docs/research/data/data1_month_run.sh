#!/usr/bin/env bash
# MR-DATA step 5: builds the named months one after another on the box, each twice, then its checks. Read-only on the database.
#   setsid nohup bash docs/research/data/data1_month_run.sh 2025-05 2025-08 > ~/data1_months.out 2>&1 < /dev/null &
# A month that stops or misses a check ends there; the next one goes on. Nothing is run a second time.
# A month starts only between 15:55 and 05:00 IST (a month takes about 30 minutes; all of it must end by 05:45), under 80 % disk, and only if its files do not exist.
cd "$(dirname "$0")/../../.." || exit 2
M=docs/research/data/data1_month.py
[ $# -gt 0 ] || { echo "name the months"; exit 2; }
[ -z "$(git status --short --untracked-files=no)" ] || { echo "STOPPED: this checkout has changed files"; exit 2; }
exec 9> runtime/data1_month.lock
flock -n 9 || { echo "STOPPED: another run holds the lock"; exit 2; }
ulimit -v 700000
now() { TZ=Asia/Kolkata date "+%d %b %H:%M:%S IST"; }
one() (
  set -e
  A=runtime/data1_$1_a.csv.gz; B=runtime/data1_$1_b.csv.gz
  if [ -e "$A" ] || [ -e "$B" ]; then echo "STOPPED: a file of $1 exists already"; exit 4; fi
  nice -n 10 python3 -B $M build "$1" "$A"; echo "FIRST BUILD DONE $(now)"
  nice -n 10 python3 -B $M build "$1" "$B"; echo "SECOND BUILD DONE $(now)"
  sha256sum "$A" "$B"
  cmp "$A" "$B"
  nice -n 10 python3 -B $M check "$1" "$A" "$B"
)
echo "START $(now)  $(git log --oneline -1)"
for m in "$@"; do
  h=${DATA1_TEST_HOUR:-$(TZ=Asia/Kolkata date +%H%M)}; d=$(df --output=pcent . | tail -1 | tr -dc 0-9)
  echo; echo "########## MONTH $m  $(now)  disk $d %"
  if [ "$((10#$h))" -ge 500 ] && [ "$((10#$h))" -lt 1555 ]; then echo "MONTH $m NOT STARTED: $h IST is outside 15:55 to 05:00"; continue; fi
  if [ "$d" -ge 80 ]; then echo "MONTH $m NOT STARTED: disk"; continue; fi
  one "$m"; r=$?
  echo "MONTH $m EXIT $r  $(now)"
done
echo; echo "ALL ENDED $(now)"
