"""Score business websites for how outdated they look. Higher score = stronger redesign prospect.
The score only finds candidates. Always look at a screenshot before calling a site outdated.

Usage:
  python scripts/score_sites.py https://site1.co.uk https://site2.com ...
  python scripts/score_sites.py -f urls.txt        (one URL per line)
"""
import re, sys, concurrent.futures as cf
from datetime import date
from _common import fetch

# Flag only (no score): template site builders common with UK small businesses.
BUILDERS = r'wix\.com|weebly|jimdo|yell\.com|godaddy|websitebuilder|ionos|1and1|mrsite|moonfruit|vistaprint|site123|webs\.com'
STALE_YEARS = 3  # a copyright year this many years old (or older) counts as stale


def score(url):
    try:
        h, final, tls_ok = fetch(url)
    except Exception as e:
        return (-1, url, 'ERROR ' + str(e)[:60])
    s, f = 0, []
    if not re.search(r'name=["\']viewport["\']', h, re.I): s += 3; f.append('no-viewport')
    t = len(re.findall(r'<table', h, re.I))
    if t > 3: s += 2; f.append(f'tables:{t}')
    yrs = [int(y) for y in re.findall(r'(?:©|&copy;|copyright)\D{0,15}((?:19|20)\d\d)', h, re.I)]
    if yrs and max(yrs) <= date.today().year - STALE_YEARS: s += 2; f.append(f'©{max(yrs)}')
    jq = re.search(r'jquery[-.]?(\d)\.(\d+)', h, re.I)
    if jq and int(jq.group(1)) < 2: s += 1; f.append('old-jquery')
    if final.startswith('http:'): s += 2; f.append('no-https')
    if not tls_ok: s += 2; f.append('bad-certificate')
    if re.search(r'<font|<marquee|<center>|\.swf|bgcolor=', h, re.I): s += 2; f.append('font/marquee')
    g = re.search(r'name="generator" content="([^"]+)', h, re.I)
    if g: f.append('gen:' + g.group(1)[:25])
    b = re.search(BUILDERS, h, re.I)
    if b: f.append('builder:' + b.group(0))
    f.append('FORM' if re.search(r'<form[^>]*>[\s\S]{0,4000}?<textarea', h, re.I) else 'noform')
    return (s, final, ' '.join(f))


if __name__ == '__main__':
    args = sys.argv[1:]
    urls = open(args[1], encoding='utf-8').read().split() if args[:1] == ['-f'] else args
    if not urls: sys.exit(__doc__)
    with cf.ThreadPoolExecutor(10) as ex:
        for s, u, f in sorted(ex.map(score, urls), reverse=True):
            print(s, u, f)
