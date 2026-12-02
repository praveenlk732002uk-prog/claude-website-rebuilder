"""Website-level 'is this business still operating?' signals. These are hints, not proof:
record what you find in prospect.json with the source URL and the date you checked.

For each URL: domain registration / renewal dates (RDAP, sends the domain name to rdap.org),
SSL certificate dates, newest year mentioned on the page, and social links to check by hand.

Usage:
  python scripts/alive_check.py https://site1.co.uk https://site2.com ...
  python scripts/alive_check.py -f urls.txt
Output: one JSON object per line.
"""
import json, re, socket, ssl, sys, urllib.request, urllib.parse
from datetime import date, datetime
from _common import UA, fetch

SECOND_LEVEL = ('co', 'org', 'me', 'ltd', 'plc', 'net', 'ac', 'gov', 'sch', 'nhs')  # .co.uk, .org.uk ...
SOCIAL = r'(?:facebook\.com|instagram\.com|linkedin\.com/(?:company|in)|tiktok\.com|x\.com|twitter\.com|youtube\.com)/[^"\'\s<>?]+'


def rdap(host):
    parts = host.split('.')
    dom = '.'.join(parts[-3:]) if len(parts) > 2 and parts[-2] in SECOND_LEVEL else '.'.join(parts[-2:])
    try:
        d = json.load(urllib.request.urlopen(urllib.request.Request(f'https://rdap.org/domain/{dom}', headers=UA), timeout=20))
        ev = {e['eventAction']: e['eventDate'][:10] for e in d.get('events', [])}
        return {'domain': dom, 'registered': ev.get('registration'), 'last_changed': ev.get('last changed'), 'expires': ev.get('expiration')}
    except Exception as e:
        return {'domain': dom, 'rdap_error': str(e)[:50]}


def cert(host):
    try:
        with socket.create_connection((host, 443), timeout=10) as s:
            with ssl.create_default_context().wrap_socket(s, server_hostname=host) as t:
                c = t.getpeercert()
        f = lambda k: datetime.strptime(c[k], '%b %d %H:%M:%S %Y %Z').date().isoformat()
        return {'ssl_issued': f('notBefore'), 'ssl_expires': f('notAfter')}
    except Exception as e:
        return {'ssl': 'none/invalid (' + str(e)[:40] + ')'}


def check(url):
    host = urllib.parse.urlparse(url).hostname or ''
    out = {'url': url, 'checked_on': date.today().isoformat()}
    try:
        h, final, tls_ok = fetch(url, timeout=25)
        out['site'] = 'up' + ('' if tls_ok else ' (certificate invalid)')
        if final != url: out['redirects_to'] = final
    except Exception as e:
        out['site'] = 'DOWN: ' + str(e)[:60]; h = ''
    yrs = [int(y) for y in re.findall(r'\b(20[0-4]\d)\b', h) if 2000 <= int(y) <= date.today().year]
    if yrs: out['newest_year_on_page'] = max(yrs)
    out['social'] = sorted(set(s for s in re.findall(SOCIAL, h, re.I) if 'sharer' not in s and '/share' not in s))[:6]
    if host and host not in ('localhost', '127.0.0.1'):
        out.update(rdap(host)); out.update(cert(host))
    return out


if __name__ == '__main__':
    args = sys.argv[1:]
    urls = open(args[1], encoding='utf-8').read().split() if args[:1] == ['-f'] else args
    if not urls: sys.exit(__doc__)
    sys.stdout.reconfigure(encoding='utf-8')
    for u in urls:
        print(json.dumps(check(u), ensure_ascii=False))
