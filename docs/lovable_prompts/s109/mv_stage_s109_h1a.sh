#!/usr/bin/env bash
# mv_stage_s109_h1a.sh -- S109 H1-A Board round (expiry_status display, dte-0 corridor label).
# Checks ONE commit (206e6e4) against d7642c2, then builds it to /staging/. Never pushes, never touches live.
# dc92eca (Lovable tooling devDependencies in package.json / bun.lock) is HELD: it is not built.
# Modelled on ~/mv_lovable_guard_s107_pin.sh and ~/mv_stage_ofl5_pin.sh.
#   MV_GUARD_NOBUILD=1 bash ~/mv_stage_s109_h1a.sh     (checks only)
#   bash ~/mv_stage_s109_h1a.sh                        (checks, build, stage)
# Run outside 08:30-15:40 IST on a trading day (it builds on the production box).
set -euo pipefail
BASE=d7642c2; WANT=206e6e4
cd "$HOME/meridian-connect"; git fetch -q origin
HEAD7=$(git rev-parse --short=7 HEAD)
echo "== HEAD $HEAD7  origin/main $(git rev-parse --short=7 origin/main)  base $BASE  want $WANT"
git merge-base --is-ancestor "$BASE" "$WANT" || { echo "REFUSED: $BASE is not an ancestor of $WANT"; exit 1; }
git merge-base --is-ancestor "$WANT" origin/main || { echo "REFUSED: $WANT is not on origin/main"; exit 1; }
[ "$(git rev-list --count "$BASE".."$WANT")" = 1 ] || { echo "REFUSED: $BASE..$WANT is not exactly one commit"; exit 1; }
[ "$HEAD7" = "$BASE" ] || [ "$HEAD7" = "$WANT" ] || { echo "REFUSED: tree HEAD is neither $BASE nor $WANT"; exit 1; }
[ -z "$(git status --porcelain | grep -v '^??' || true)" ] || { echo "REFUSED: tracked changes present"; git status --short; exit 1; }
fail=0
ALLOW='AGENTS\.md|roadmap\.md|src/lib/board\.ts|src/lib/expiryStatus\.ts|src/lib/expiryStatus\.selfcheck\.ts|src/lib/read\.ts|src/pages/Board\.tsx|src/pages/Home\.tsx|src/components/board/LadderPanel\.tsx|src/components/board/PinFlowsBody\.tsx|src/marketview/sections\.tsx|src/marketview/ui\.tsx'
echo "== changed paths $BASE..$WANT:"
while read -r p; do
  if printf '%s\n' "$p" | grep -qxE "$ALLOW"; then echo "   ok   $p"; else echo "   FAIL: outside allowlist -> $p"; fail=1; fi
done < <(git diff --name-only "$BASE" "$WANT")
FROZEN='package.json package-lock.json bun.lock vite.config.ts src/App.tsx src/lib/supabase.ts src/lib/queries.ts src/pages/Tape.tsx src/pages/TapeFlowBook.tsx src/lib/tapePin.ts src/lib/tapeLabels.ts src/lib/tapeClient.ts'
if git diff --quiet "$BASE" "$WANT" -- $FROZEN; then echo "   ok   frozen files identical to $BASE (packages, vite config, client, tape)"; else echo "   FAIL: a frozen file changed"; git diff --stat "$BASE" "$WANT" -- $FROZEN; fail=1; fi
ADDED=$(git diff "$BASE" "$WANT" -- src | grep -E '^\+[^+]' || true)
chk() { local label="$1" re="$2" hits; hits=$(printf '%s\n' "$ADDED" | grep -nE "$re" || true)
  if [ -n "$hits" ]; then echo "   FAIL: $label"; printf '%s\n' "$hits" | head -5 | cut -c1-160 | sed 's/^/      /'; fail=1; else echo "   ok   $label"; fi; }
echo "== added-line checks (src only):"
chk "no rpc/channel/storage/functions/createClient/fetch added" 'supabase\.(rpc|channel|storage|functions)|createClient|fetch\('
chk "no new .from( (no new read)" '\.from\('
chk "no credentials" 'eyJ[A-Za-z0-9_-]{10,}|service_role|SUPABASE_(URL|ANON|SERVICE)|VITE_SUPABASE|sk_(live|test)_|pk_(live|test)_'
chk "no polling option added" 'refetchInterval|staleTime|refetchOnWindowFocus|refetchIntervalInBackground'
chk "no browser storage added" 'localStorage|sessionStorage|indexedDB|document\.cookie'
chk "no read of v_gex_pin_maxpain" 'v_gex_pin_maxpain'
echo "== round fingerprint (the tree at $WANT):"
n=$(git show "$WANT":src/lib/board.ts | grep -c 'reconciled_at, expiry_status")' || true)
[ "$n" = 1 ] && echo "   ok   v_pin_board select list carries expiry_status (1 line)" || { echo "   FAIL: $n lines carry 'reconciled_at, expiry_status\")' (expected 1)"; fail=1; }
git show "$WANT":src/lib/expiryStatus.ts | grep -qF 'base.startsWith("/staging/")' && echo "   ok   test override gated on base /staging/" || { echo "   FAIL: staging gate not found in expiryStatus.ts"; fail=1; }
echo "   latestBySymbol (must select every column, or name expiry_status):"
git show "$WANT":src/lib/board.ts | grep -n -A7 'const latestBySymbol' | cut -c1-170 | sed 's/^/      /' || true
[ "$fail" = 0 ] || { echo "== GUARD FAILED -- nothing built. Paste this output to Claude."; exit 1; }
[ -n "${MV_GUARD_NOBUILD:-}" ] && { echo "== GUARD PASSED (checks only; nothing built, tree not moved)"; exit 0; }
echo "== guard passed; move the local tree to $WANT (fast-forward only) and build /staging/"
git merge -q --ff-only "$WANT"
[ "$(git rev-parse --short=7 HEAD)" = "$WANT" ] || { echo "REFUSED: HEAD is not $WANT after merge"; exit 1; }
npx tsc --noEmit -p tsconfig.json && echo "   ok   tsc"
B=/tmp/mv-staging-build; rm -rf "$B"
VITE_SUPABASE_URL=https://marketview.meridianalpha.in VITE_SUPABASE_ANON_KEY=proxy nice -n 10 npx vite build --base=/staging/ --outDir "$B" --emptyOutDir 2>&1 | tail -2
JS=$(ls "$B"/assets/ | grep -E '^index-.*\.js$' | head -1); echo "   bundle $JS"
grep -q "/staging/assets/$JS" "$B/index.html" && echo "   ok   base /staging/" || { echo "REFUSED: base wrong"; exit 1; }
if grep -rqE 'https://[a-z0-9-]+\.supabase\.co|eyJ[A-Za-z0-9_-]{20,}|kilmcowcikwdhvdxwofi' "$B"; then echo "REFUSED: bundle holds a supabase.co URL, a JWT-shaped string or the project ref"; exit 1; else echo "   ok   bundle audit: no supabase.co URL, no JWT-shaped string, no project ref"; fi
grep -rlqF "marketview.meridianalpha.in" "$B/assets/" && echo "   ok   bundle reads through our own domain" || { echo "REFUSED: own domain not in bundle"; exit 1; }
L=/var/www/marketview
for w in localStorage anon; do n=$( { cat "$B"/assets/*.js | grep -o "$w" || true; } | wc -l); o=$( { cat "$L"/assets/*.js | grep -o "$w" || true; } | wc -l); echo "   $w: new=$n live_now=$o"; [ "$n" -le "$o" ] || { echo "REFUSED: $w count rose above live"; exit 1; }; done
for m in 'expiry_status' 'contract stopped: not shown' 'late expiry: not shown' 'window sized for a full day' 'TEST OVERRIDE' 'v_gex_pin_gross' 'Net peak'; do
  grep -rlqF "$m" "$B/assets/" --include='*.js' && echo "   ok   marker in built assets: $m" || { echo "REFUSED: marker not in any assets/*.js: $m"; exit 1; }
done
n=$( { cat "$B"/assets/*.js | grep -o 'v_gex_pin_maxpain' || true; } | wc -l); [ "$n" = 0 ] && echo "   ok   v_gex_pin_maxpain not in bundle" || { echo "REFUSED: v_gex_pin_maxpain appears $n times"; exit 1; }
sudo rsync -a --delete "$B"/ /var/www/marketview-staging/
echo "== STAGED $(git rev-parse --short=7 HEAD) $JS -- live untouched, nothing pushed"
echo "   live bundle still: $(ls $L/assets/ | grep -E '^index-.*\.js$')"
