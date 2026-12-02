"""Verify a demo site: full-page desktop + mobile screenshots of every page, plus checks.

Checks per page: no sideways scroll, no console errors, a noindex robots tag, the "design concept"
banner, no form that posts anywhere, alt text on images, and every image loads. Also records a homepage scroll video.
Exits with status 1 if any check fails.

Elements marked data-shot-hide (for example a fixed call bar) are hidden in the full-page captures only,
after the checks have run, so they do not float mid-page.

Usage:
  python scripts/shoot.py http://localhost:4812 index,services,contact out_dir [--no-video] [--widths 375,390,768,1440]
Default widths: desktop 1440 and mobile 390. With --widths, files are named w<width>-<page>.png.
"""
import asyncio, os, sys
from playwright.async_api import async_playwright
from _common import launch_kwargs

CHECKS = """(vw) => ({
  overflowX: Math.max(document.documentElement.scrollWidth, document.body.scrollWidth) - vw,  // vw = the real device width
  noindex: !!document.querySelector('meta[name="robots"][content*="noindex"]'),
  banner: !!document.querySelector('[data-demo-banner]'),
  liveForms: [...document.forms].filter(f => f.getAttribute('action')).length,
  missingAlt: [...document.images].filter(i => !i.hasAttribute('alt')).length,
  brokenImgs: [...document.images].filter(i => !i.complete || i.naturalWidth === 0).map(i => (i.currentSrc || i.src).split('/').pop()),
})"""

# Lazy images are switched to eager and given up to 8 seconds, so a slow image is not reported as broken.
LOAD_IMAGES = """() => { const imgs = [...document.images]; imgs.forEach(i => { i.loading = 'eager'; });
  return Promise.race([Promise.all(imgs.map(i => i.complete ? 1 : new Promise(r => { i.onload = i.onerror = r; }))), new Promise(r => setTimeout(r, 8000))]).then(() => true); }"""


def viewports(widths):
    if not widths:
        return [('desktop', {'width': 1440, 'height': 900}, False), ('mobile', {'width': 390, 'height': 844}, True)]
    heights = {375: 812, 390: 844, 768: 1024}
    return [(f'w{w}', {'width': w, 'height': heights.get(w, 900)}, w < 1024) for w in widths]


async def main(base, pages, out, video=True, widths=None):
    os.makedirs(out, exist_ok=True)
    fails = []
    async with async_playwright() as p:
        b = await p.chromium.launch(**launch_kwargs())
        for name, vp, mob in viewports(widths):
            ctx = await b.new_context(viewport=vp, is_mobile=mob, has_touch=mob)
            pg = await ctx.new_page(); errs = []
            pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
            pg.on('pageerror', lambda e: errs.append(str(e)))
            for page in pages:
                await pg.goto(f'{base}/{page}.html', wait_until='networkidle'); await pg.wait_for_timeout(800)
                height = await pg.evaluate('document.documentElement.scrollHeight')
                for y in range(0, height, 600):  # trigger scroll-reveal and lazy content
                    await pg.evaluate(f'window.scrollTo(0,{y})'); await pg.wait_for_timeout(100)
                await pg.evaluate('window.scrollTo(0,0)'); await pg.wait_for_timeout(1200)
                await pg.evaluate(LOAD_IMAGES)
                c = await pg.evaluate(CHECKS, vp['width'])
                await pg.add_style_tag(content='[data-shot-hide]{display:none!important}')
                await pg.screenshot(path=os.path.join(out, f'{name}-{page}.png'), full_page=True)
                bad = []
                if c['overflowX'] > 0: bad.append(f"sideways scroll {c['overflowX']}px")
                if not c['noindex']: bad.append('no noindex tag')
                if not c['banner']: bad.append('no design-concept banner')
                if c['liveForms']: bad.append(f"{c['liveForms']} form(s) with an action")
                if c['missingAlt']: bad.append(f"{c['missingAlt']} image(s) without alt")
                if c['brokenImgs']: bad.append('image(s) failed to load: ' + ', '.join(c['brokenImgs'][:5]))
                print(f'{name:8} {page:12} ' + ('OK' if not bad else 'FAIL: ' + '; '.join(bad)))
                fails += [f'{name} {page}: {x}' for x in bad]
            print(f'{name} console errors: {errs or "none"}')
            fails += [f'{name} console: {e}' for e in errs if 'favicon' not in e]
            await ctx.close()
        if video:
            ctx = await b.new_context(viewport={'width': 1440, 'height': 900}, record_video_dir=os.path.join(out, '_vid'))
            pg = await ctx.new_page(); await pg.goto(f'{base}/{pages[0]}.html', wait_until='networkidle'); await pg.wait_for_timeout(2000)
            for _ in range(40):
                await pg.mouse.wheel(0, 160); await pg.wait_for_timeout(180)
            path = await pg.video.path(); await ctx.close()
            os.replace(path, os.path.join(out, 'home-scroll.webm')); print('video:', os.path.join(out, 'home-scroll.webm'))
        await b.close()
    print('\nRESULT:', 'all checks passed' if not fails else f'{len(fails)} problem(s)')
    return 1 if fails else 0


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--no-video']
    widths = None
    if '--widths' in a:
        i = a.index('--widths'); widths = [int(w) for w in a[i + 1].split(',')]; a = a[:i] + a[i + 2:]
    if len(a) < 3: sys.exit(__doc__)
    sys.exit(asyncio.run(main(a[0].rstrip('/'), a[1].split(','), a[2], video='--no-video' not in sys.argv, widths=widths)))
