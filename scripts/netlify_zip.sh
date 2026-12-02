#!/usr/bin/env bash
# Package a demo site folder as a Netlify-ready zip: pages at the top level, plus files that
# tell search engines to stay away. Upload the zip to Netlify as it is (no unzipping).
# Run the checks (validate.py, shoot.py) first: each Netlify production deploy costs credits.
#
# Usage: bash scripts/netlify_zip.sh <site_dir> <out.zip>
set -euo pipefail
[ $# -eq 2 ] || { sed -n '2,7p' "$0"; exit 1; }
SITE=$(cd "$1" && pwd); OUT=$(cd "$(dirname "$2")" && pwd)/$(basename "$2")
[ -f "$SITE/index.html" ] || { echo "No index.html in $SITE"; exit 1; }
grep -q 'name="robots" content="noindex' "$SITE/index.html" || { echo "index.html has no noindex tag: refusing to package"; exit 1; }
B=$(mktemp -d); trap 'rm -rf "$B"' EXIT
cp -r "$SITE/." "$B/"
find "$B" \( -name 'ASSETS.md' -o -name 'assets.json' -o -name '.DS_Store' \) -delete
cat > "$B/_headers" <<'H'
/*
  X-Robots-Tag: noindex, nofollow
  X-Frame-Options: DENY
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
/img/*
  Cache-Control: public, max-age=31536000, immutable
H
printf 'User-agent: *\nDisallow: /\n' > "$B/robots.txt"
[ -f "$B/404.html" ] || cat > "$B/404.html" <<'H'
<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex, nofollow"><title>Page not found (design concept)</title></head>
<body style="font-family:system-ui,sans-serif;display:grid;place-items:center;min-height:100vh;margin:0;text-align:center;padding:24px"><main><h1>Page not found</h1><p>This page is not part of the design concept.</p><p><a href="/index.html">Back to the home page</a></p></main></body></html>
H
rm -f "$OUT"; (cd "$B" && zip -q -r -X "$OUT" .)
echo "Netlify zip: $OUT ($(du -h "$OUT" | cut -f1), $(unzip -l "$OUT" | tail -1 | awk '{print $2}') files, index.html at the top level)"
