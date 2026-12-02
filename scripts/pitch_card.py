"""Owner-facing pitch card: where the business is online today vs the proposed website.

The left side depends on prospect.json -> website.status:
  outdated / broken / functional : a real screenshot of the current site (workflow A).
  missing                        : a panel listing the verified online presence, each item with
                                   the date it was checked (workflow B). No screenshot is faked.

Add --full for the one-page sales card: the same comparison plus the improvements listed in
prospect.json -> pitch.improvements (each {"title", "detail"}) and a next-step line.

Usage:
  python scripts/pitch_card.py <prospect.json> <new-site-url> <out.jpg> [--old <url>] [--branding branding.json] [--full]
Example:
  python scripts/pitch_card.py prospects/acme/prospect.json http://localhost:4812/index.html prospects/acme/pitch/card.jpg
"""
import asyncio, base64, html, json, os, sys, tempfile
from datetime import date
from playwright.async_api import async_playwright
from _common import launch_kwargs, dismiss_cookies

HERE = os.path.dirname(os.path.abspath(__file__))
E = html.escape

CSS = """
*{box-sizing:border-box;margin:0}
body{width:1800px;font-family:'Inter','Liberation Sans','DejaVu Sans',Arial,sans-serif;background:#0f1218;color:#fff}
#card{padding:0 70px 44px;border-top:8px solid var(--accent)}
h1{font-size:50px;font-weight:700;letter-spacing:-.02em;padding-top:44px}
.sub{font-size:24px;color:#99a2b3;margin-top:10px}
.cols{display:grid;grid-template-columns:1fr 1fr;gap:70px;margin-top:40px;align-items:start}
.pill{display:inline-block;font-size:24px;font-weight:600;padding:9px 24px;border-radius:999px;background:#454c5a}
.pill.new{background:var(--accent);color:var(--on-accent)}
.stage{position:relative;margin-top:24px;padding-bottom:150px}
.desk{width:100%;display:block;border-radius:12px;box-shadow:0 18px 44px rgba(0,0,0,.5)}
.phone{position:absolute;right:22px;bottom:0;width:232px;height:470px;object-fit:cover;object-position:top;
  border:7px solid #fff;border-radius:30px;box-shadow:0 18px 40px rgba(0,0,0,.55)}
.presence{margin-top:24px;background:#181c25;border:1px solid #2a303c;border-radius:12px;padding:30px 32px;min-height:500px}
.presence h2{font-size:22px;font-weight:600;color:#99a2b3;text-transform:uppercase;letter-spacing:.08em;margin-bottom:8px}
.item{padding:20px 0;border-top:1px solid #2a303c}
.item:first-of-type{border-top:0}
.item b{font-size:26px;display:block}
.item p{font-size:21px;color:#c5ccd8;margin-top:6px;line-height:1.4}
.item small{font-size:17px;color:#7d8696;display:block;margin-top:8px}
.none b{color:#ffb86b}
.why{margin-top:44px}
.why h2{font-size:22px;font-weight:600;color:#99a2b3;text-transform:uppercase;letter-spacing:.08em}
.pts{display:grid;grid-template-columns:repeat(5,1fr);gap:18px;margin-top:18px}
.pt{background:#181c25;border:1px solid #2a303c;border-radius:12px;padding:24px 22px}
.pt i{font-style:normal;display:grid;place-items:center;width:38px;height:38px;border-radius:50%;background:var(--accent);color:var(--on-accent);font-weight:700;font-size:19px}
.pt b{display:block;font-size:23px;line-height:1.2;margin-top:16px}
.pt p{font-size:18px;line-height:1.45;color:#c5ccd8;margin-top:10px}
.next{margin-top:28px;font-size:25px;font-weight:600}
.next span{color:var(--accent)}
.foot{margin-top:36px;padding-top:22px;border-top:1px solid #2a303c;font-size:19px;color:#7d8696;display:flex;justify-content:space-between;gap:30px}
"""

CONFIDENCE = {'verified': 'Checked', 'likely': 'Likely, not fully confirmed', 'unconfirmed': 'Unconfirmed'}


async def grab(b, url, prefix):
    """Desktop + phone viewport screenshots; returns two data URIs."""
    out = []
    for name, vp, mob in [('d', {'width': 1440, 'height': 900}, False), ('m', {'width': 390, 'height': 844}, True)]:
        ctx = await b.new_context(viewport=vp, is_mobile=mob, device_scale_factor=2 if mob else 1)
        pg = await ctx.new_page()
        await pg.goto(url, wait_until='load', timeout=60000); await pg.wait_for_timeout(2500)
        await dismiss_cookies(pg)
        path = f'{prefix}-{name}.png'
        await pg.screenshot(path=path); await ctx.close()
        out.append('data:image/png;base64,' + base64.b64encode(open(path, 'rb').read()).decode())
    return out


def fmt_date(iso):
    try: return date.fromisoformat(iso).strftime('%-d %b %Y')
    except Exception: return iso or 'date not recorded'


def presence_panel(p):
    w = p['website']
    rows = []
    for it in p.get('presence', []):
        rows.append(f"<div class='item'><b>{E(it['type'])}</b><p>{E(it['summary'])}</p>"
                    f"<small>{CONFIDENCE.get(it.get('confidence'), 'Unconfirmed')} · {fmt_date(it.get('verified_on'))}</small></div>")
    n = len(w.get('searches', []))
    rows.append(f"<div class='item none'><b>No independent website found</b>"
                f"<p>{E(w.get('summary', ''))}</p><small>{n} searches recorded · last checked {fmt_date(w.get('verified_on'))}</small></div>")
    return "<div class='presence'><h2>What customers can find today</h2>" + ''.join(rows) + '</div>'


def stage(shots):
    return f"<div class='stage'><img class='desk' src='{shots[0]}' alt=''><img class='phone' src='{shots[1]}' alt=''></div>"


def improvements(p, br):
    pts = p.get('pitch', {}).get('improvements', [])
    if not pts: sys.exit('--full needs pitch.improvements in prospect.json')
    cards = ''.join(f"<div class='pt'><i>{n}</i><b>{E(x['title'])}</b><p>{E(x['detail'])}</p></div>" for n, x in enumerate(pts[:5], 1))
    nxt = br.get('card_next_step', '')
    return f"<div class='why'><h2>What the new design changes</h2><div class='pts'>{cards}</div>" + (f"<p class='next'><span>Next step:</span> {E(nxt)}</p>" if nxt else '') + '</div>'


async def main(prospect_path, new_url, out, old_url=None, branding_path=None, full=False):
    p = json.load(open(prospect_path, encoding='utf-8'))
    br = json.load(open(branding_path or os.path.join(HERE, '..', 'branding.json'), encoding='utf-8'))
    status = p['website']['status']
    old_url = old_url or p['website'].get('url')
    mode_a = status in ('outdated', 'broken', 'functional') and old_url
    if status == 'unknown':
        sys.exit('website.status is "unknown": finish the website check before making a pitch card.')
    if not mode_a and status != 'missing':
        sys.exit(f'website.status is "{status}" but there is no URL to screenshot.')
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        async with async_playwright() as pw:
            b = await pw.chromium.launch(**launch_kwargs())
            new = await grab(b, new_url, os.path.join(tmp, 'new'))
            if mode_a:
                left = f"<span class='pill'>{E(br['label_current_site'])}</span>" + stage(await grab(b, old_url, os.path.join(tmp, 'old')))
            else:
                left = f"<span class='pill'>{E(br['label_current_presence'])}</span>" + presence_panel(p)
            doc = f"""<!doctype html><html><head><meta charset='utf-8'><style>:root{{--accent:{br['accent']};--on-accent:{br['on_accent']}}}{CSS}</style></head>
<body><div id='card'><h1>{E(p['business']['name'])}</h1><p class='sub'>{E(br['card_subtitle'])}</p>
<div class='cols'><div>{left}</div><div><span class='pill new'>{E(br['label_proposed'])}</span>{stage(new)}</div></div>
{improvements(p, br) if full else ''}
<div class='foot'><span>{E(br['card_footer'].replace('{agency}', br['agency_name']))}</span><span>Prepared {date.today().strftime('%-d %b %Y')}</span></div>
</div></body></html>"""
            pg = await b.new_page(viewport={'width': 1800, 'height': 1000})
            await pg.set_content(doc, wait_until='load')
            await pg.locator('#card').screenshot(path=out, type='jpeg', quality=90)
            await b.close()
    print('saved', out, '(workflow A: current site vs proposed)' if mode_a else '(workflow B: current presence vs proposed)')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x != '--full']
    opt = {}
    for flag in ('--old', '--branding'):
        if flag in a:
            i = a.index(flag); opt[flag] = a[i + 1]; a = a[:i] + a[i + 2:]
    if len(a) < 3: sys.exit(__doc__)
    asyncio.run(main(a[0], a[1], a[2], opt.get('--old'), opt.get('--branding'), full='--full' in sys.argv))
