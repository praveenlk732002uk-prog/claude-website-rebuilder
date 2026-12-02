#!/usr/bin/env bash
# One-time setup for a fresh machine or a new Claude Code on the web session.
# Installs the pinned Python packages and reuses an existing Chromium when there is one.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pip install -q --root-user-action=ignore -r requirements.txt
if [ -n "${CHROME_PATH:-}" ] && [ -x "$CHROME_PATH" ]; then
  echo "Chromium: $CHROME_PATH (from CHROME_PATH)"
elif [ -x /opt/pw-browsers/chromium ]; then
  echo "Chromium: /opt/pw-browsers/chromium (pre-installed, nothing downloaded)"
  # The scroll video needs Playwright's small ffmpeg build (about 2 MB). Screenshots work without it.
  python3 -m playwright install ffmpeg >/dev/null 2>&1 || echo "note: ffmpeg not installed, use shoot.py --no-video"
else
  echo "No Chromium found: downloading Playwright's build"
  python3 -m playwright install chromium
fi
python3 - <<'PY'
import asyncio, sys
sys.path.insert(0, 'scripts')
from playwright.async_api import async_playwright
from _common import launch_kwargs
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_kwargs()); print('Browser OK:', b.version); await b.close()
asyncio.run(main())
PY
