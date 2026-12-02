"""Shared helpers: find Chromium, fetch pages with TLS checks on, dismiss cookie banners."""
import os, ssl, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) site-review'}
# Checked in order. CHROME_PATH wins; the second is the browser pre-installed in Claude Code on the web.
CHROMIUM_CANDIDATES = ['/opt/pw-browsers/chromium']


def launch_kwargs():
    """kwargs for playwright chromium.launch(): reuse an existing Chromium when there is one."""
    path = os.environ.get('CHROME_PATH')
    if not path:
        path = next((c for c in CHROMIUM_CANDIDATES if os.path.exists(c)), None)
    return {'executable_path': path} if path else {}


def fetch(url, timeout=20, limit=600000):
    """Return (html, final_url, tls_ok). Certificates are verified; if verification fails the page
    is fetched once more without it, read-only, and tls_ok is False so the caller can report it."""
    req = urllib.request.Request(url, headers=UA)
    try:
        r = urllib.request.urlopen(req, timeout=timeout)
        tls_ok = True
    except urllib.error.URLError as e:
        if not isinstance(getattr(e, 'reason', None), ssl.SSLError):
            raise
        ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
        r = urllib.request.urlopen(req, timeout=timeout, context=ctx)
        tls_ok = False
    return r.read(limit).decode('utf-8', 'replace'), r.geturl(), tls_ok


COOKIE_BUTTONS = ['Accept all', 'Accept All', 'Allow all', 'Accept cookies', 'Accept', 'I agree', 'Agree', 'Got it', 'OK']


async def dismiss_cookies(page):
    """Best effort: click a visible cookie-consent button so it does not cover the screenshot."""
    for label in COOKIE_BUTTONS:
        try:
            btn = page.get_by_role('button', name=label, exact=True).first
            if await btn.is_visible(timeout=300):
                await btn.click(timeout=1000); await page.wait_for_timeout(600)
                return True
        except Exception:
            pass
    return False
