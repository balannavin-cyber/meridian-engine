#!/usr/bin/env bash
# Tests data1_month_run.sh in a throwaway repository with a stand-in for data1_month.py. Run: bash tests/test_data1_month_run.sh
S=$(cd "$(dirname "$0")/.." && pwd)/docs/research/data/data1_month_run.sh; T=$(mktemp -d); bad=0
mkdir -p "$T/docs/research/data" "$T/runtime"; cp "$S" "$T/docs/research/data/"; cd "$T"
cat > docs/research/data/data1_month.py <<'P'
import sys, resource
w, m = sys.argv[1:3]; print(w, m, "limit", resource.getrlimit(resource.RLIMIT_AS)[0])
if w == "build":
    if m == "stops": sys.exit(3)
    open(sys.argv[3], "w").write(sys.argv[3] if m == "differs" else m)
sys.exit(1 if w == "check" and m == "misses" else 0)
P
git init -q . && printf 'runtime/\n' > .gitignore && git add -A && git -c user.name=t -c user.email=t@t commit -qm t
is() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: $2, not $3"; bad=1; fi; }
o=$(DATA1_TEST_HOUR=2100 bash docs/research/data/data1_month_run.sh good stops differs misses last 2>&1)
is "exits" "$(echo "$o" | grep -oE 'MONTH [a-z]+ EXIT [0-9]' | tr '\n' ',')" "MONTH good EXIT 0,MONTH stops EXIT 3,MONTH differs EXIT 1,MONTH misses EXIT 1,MONTH last EXIT 0,"
is "a month that stops is not built twice" "$(echo "$o" | grep -c '^build stops')" 1
is "files that differ are not checked" "$(echo "$o" | grep -c '^check differs')" 0
is "memory limit" "$(echo "$o" | grep -c 'limit 716800000')" "$(echo "$o" | grep -c 'limit')"
is "no second run over old files" "$(DATA1_TEST_HOUR=2100 bash docs/research/data/data1_month_run.sh good 2>&1 | grep -c 'EXIT 4')" 1
for h in 0500 0829 1200 1554; do is "not at $h" "$(DATA1_TEST_HOUR=$h bash docs/research/data/data1_month_run.sh h$h 2>&1 | grep -c 'NOT STARTED')" 1; done
for h in 1555 2359 0000 0459; do is "at $h" "$(DATA1_TEST_HOUR=$h bash docs/research/data/data1_month_run.sh h$h 2>&1 | grep -c 'EXIT 0')" 1; done
( exec 9> runtime/data1_month.lock; flock 9; DATA1_TEST_HOUR=2100 bash docs/research/data/data1_month_run.sh locked 9>&- ) > lock.out 2>&1; is "one run at a time" "$(grep -c 'holds the lock' lock.out)" 1; rm lock.out
echo "# x" >> docs/research/data/data1_month.py; is "a changed checkout" "$(DATA1_TEST_HOUR=2100 bash docs/research/data/data1_month_run.sh x 2>&1 | grep -c 'changed files')" 1
rm -rf "$T"; [ $bad = 0 ] && echo "DATA1-MONTH-RUN PASS" || echo "DATA1-MONTH-RUN FAIL"; exit $bad
