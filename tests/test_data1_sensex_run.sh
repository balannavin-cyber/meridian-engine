#!/usr/bin/env bash
# Tests data1_sensex_run.sh in a throwaway repository with a stand-in for data1_month3.py. Run: bash tests/test_data1_sensex_run.sh
S=$(cd "$(dirname "$0")/.." && pwd)/docs/research/data/data1_sensex_run.sh; T=$(mktemp -d); bad=0
mkdir -p "$T/docs/research/data" "$T/runtime"; cp "$S" "$T/docs/research/data/"; cd "$T"
cat > docs/research/data/data1_month3.py <<'P'
import os, sys, resource
if sys.argv[1] == "hours":      # the answers come from a file, one a line, so that the second month can hear another answer than the first
    a = open("runtime/answers").read().split(); open("runtime/answers", "w").write(" ".join(a[1:])); print("HOURS", a[0]); sys.exit(a[0] != "yes")
w, m = sys.argv[1:3]; print(w, m, "limit", resource.getrlimit(resource.RLIMIT_AS)[0])
if w == "build":
    if m == "stops": sys.exit(3)
    open(sys.argv[3], "w").write(sys.argv[3] if m == "differs" else m)
sys.exit(1 if w == "check" and m == "misses" else 0)
P
git init -q . && printf 'runtime/\n' > .gitignore && git add -A && git -c user.name=t -c user.email=t@t commit -qm t
is() { if [ "$2" = "$3" ]; then echo "ok   $1"; else echo "FAIL $1: $2, not $3"; bad=1; fi; }
go() { echo "$1" > runtime/answers; shift; bash docs/research/data/data1_sensex_run.sh "$@" 2>&1; }
o=$(go "yes yes yes yes yes" good stops differs misses last)
is "exits" "$(echo "$o" | grep -oE 'MONTH [a-z]+ EXIT [0-9]' | tr '\n' ',')" "MONTH good EXIT 0,MONTH stops EXIT 3,MONTH differs EXIT 1,MONTH misses EXIT 1,MONTH last EXIT 0,"
is "a month that stops is not built twice" "$(echo "$o" | grep -c '^build stops')" 1
is "files that differ are not checked" "$(echo "$o" | grep -c '^check differs')" 0
is "memory limit" "$(echo "$o" | grep -c 'limit 716800000')" "$(echo "$o" | grep -c 'limit')"
is "no second run over old files" "$(go yes good | grep -c 'EXIT 4')" 1
is "the hours say no" "$(go no x1 | grep -cE 'MONTH x1 NOT STARTED: hours|^build')" 1
is "asked before each month" "$(go "yes no yes" x2 x3 x4 | grep -oE 'MONTH x[0-9] (NOT|EXIT)' | tr '\n' ',')" "MONTH x2 EXIT,MONTH x3 NOT,MONTH x4 EXIT,"
( exec 9> runtime/data1_month.lock; flock 9; bash docs/research/data/data1_sensex_run.sh locked 9>&- ) > lock.out 2>&1; is "one run at a time, NIFTY's lock too" "$(grep -c 'holds the lock' lock.out)" 1; rm lock.out
echo "# x" >> docs/research/data/data1_month3.py; is "a changed checkout" "$(go yes x | grep -c 'changed files')" 1
rm -rf "$T"; [ $bad = 0 ] && echo "DATA1-SENSEX-RUN PASS" || echo "DATA1-SENSEX-RUN FAIL"; exit $bad
