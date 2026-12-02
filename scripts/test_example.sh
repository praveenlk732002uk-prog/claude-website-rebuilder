#!/usr/bin/env bash
# End-to-end test on the fictional example. Output goes to examples/brackenfold-roofing/out (git-ignored).
set -euo pipefail
cd "$(dirname "$0")/.."
E=examples/brackenfold-roofing
rm -rf "$E/out"
python3 -m http.server 4811 --directory "$E/old-site" >/dev/null 2>&1 & OLD=$!
python3 -m http.server 4812 --directory "$E/site" >/dev/null 2>&1 & NEW=$!
trap 'kill $OLD $NEW 2>/dev/null' EXIT
sleep 1
echo "== 1. score (old site should score high, new site low)"
python3 scripts/score_sites.py http://localhost:4811/index.html http://localhost:4812/index.html
echo "== 2. validate prospect + site, workflow A and B"
python3 scripts/validate.py "$E/prospect.json" "$E/site"
python3 scripts/validate.py "$E/prospect-no-website.json" "$E/site"
echo "== 3. validator must reject an invented claim"
T=$(mktemp -d); cp -r "$E/site/." "$T"
sed -i 's#<p class="eyebrow">Recent work</p>#<p>Rated 4.9 stars. Repairs from £95. Call 0113 496 0999.</p>#' "$T/index.html"
if python3 scripts/validate.py "$E/prospect.json" "$T" >/dev/null; then echo "FAIL: invented claim was not caught"; exit 1; else echo "OK: invented claim rejected"; fi
rm -rf "$T"
echo "== 4. screenshots and page checks"
python3 scripts/shoot.py http://localhost:4812 index,services,contact "$E/out/shots"
echo "== 5. pitch cards"
python3 scripts/pitch_card.py "$E/prospect.json" http://localhost:4812/index.html "$E/out/pitch-card-A-redesign.jpg"
python3 scripts/pitch_card.py "$E/prospect-no-website.json" http://localhost:4812/index.html "$E/out/pitch-card-B-no-website.jpg"
echo; echo "ALL PASSED. Output in $E/out"
