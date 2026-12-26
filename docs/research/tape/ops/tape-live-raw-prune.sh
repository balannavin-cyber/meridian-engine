#!/bin/bash
# R10-C: delete /var/lib/tape-live/<day>/raw only after S3 holds every box file (same name, same size). Dry run unless --go.
# Installed on the production box at /usr/local/sbin/tape-live-raw-prune.sh (mode 755), 2026-12-25. Record: docs/research/tape/ofl_to_engine_raw_prune_2026-12-25.md
set -u
ROOT=/var/lib/tape-live; BUCKET=s3://meridian-tape-raw; LOG=/var/log/tape-live-raw-prune.log
GO=0; [ "${1:-}" = "--go" ] && GO=1
TODAY=$(TZ=Asia/Kolkata date +%F); NOW=$(TZ=Asia/Kolkata date '+%F %T IST')
ACTIVE=$(systemctl is-active tape-live.service)
RES=$(systemctl show tape-live.service -p Result --value)
EXIT_DAY=$(TZ=Asia/Kolkata date -d "$(systemctl show tape-live.service -p ExecMainExitTimestamp --value)" +%F 2>/dev/null || echo none)
say(){ echo "$NOW $*" | tee -a "$LOG"; }
freed=0; cleared=0; kept=0
[ "$ACTIVE" = active ] && { say "SKIP ALL: tape-live is active"; exit 0; }
for dir in "$ROOT"/20??-??-??; do
  day=$(basename "$dir"); raw="$dir/raw"; [ -d "$raw" ] || continue
  if [ "$day" = "$TODAY" ] && { [ "$EXIT_DAY" != "$TODAY" ] || [ "$RES" != success ]; }; then
    say "KEEP $day: today's session not ended cleanly (result=$RES exit_day=$EXIT_DAY)"; kept=$((kept+1)); continue; fi
  ok=1; why=""
  for sub in "$raw"/*/; do
    s=$(basename "$sub"); tmp=$(mktemp)
    if ! aws s3 ls "$BUCKET/$s/$day/" > "$tmp" 2>/dev/null; then ok=0; why="$why $s:s3-list-failed"; rm -f "$tmp"; continue; fi
    nbox=0; nbad=0
    while IFS= read -r -d '' f; do
      rel=${f##*/}; size=$(stat -c %s "$f"); nbox=$((nbox+1))
      awk -v n="$rel" -v z="$size" '$4==n && $3==z {f=1} END{exit !f}' "$tmp" || nbad=$((nbad+1))
    done < <(find "$sub" -type f -print0)
    ns3=$(awk 'NF>=4' "$tmp" | wc -l); rm -f "$tmp"
    why="$why $s:box=$nbox,s3=$ns3,bad=$nbad"
    { [ "$nbad" -eq 0 ] && [ "$nbox" -gt 0 ]; } || ok=0
  done
  mb=$(du -sm "$raw" | cut -f1)
  if [ "$ok" = 1 ]; then
    if [ "$GO" = 1 ]; then rm -rf --one-file-system -- "$raw" && say "CLEARED $day raw ${mb}MB ($why )"; else say "WOULD CLEAR $day raw ${mb}MB ($why )"; fi
    cleared=$((cleared+1)); freed=$((freed+mb))
  else say "KEEP $day raw ${mb}MB: S3 check failed ($why )"; kept=$((kept+1)); fi
done
say "SUMMARY mode=$([ "$GO" = 1 ] && echo GO || echo DRY) cleared=$cleared kept=$kept freed_mb=$freed disk=$(df --output=pcent / | tail -1 | tr -d ' ')"
