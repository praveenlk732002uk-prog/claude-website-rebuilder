"""Gate checks before a prospect is recommended or a demo is shown to anyone.

1. prospect.json: every claim has a source URL, a check date and a confidence label; a "missing"
   website needs recorded searches; an opportunity needs a named customer action.
2. site folder (optional): phone numbers, emails, prices, "since <year>" and "<n> years" in the
   visible copy must come from a verified/likely fact, and trust words (reviews, accredited,
   guarantee, insured ...) must either be backed by a fact or sit inside a [data-placeholder]
   element. Anything else is reported as possibly invented.

Usage:
  python scripts/validate.py <prospect.json> [site_dir]
Exits with status 1 on any ERROR. WARN lines need a human look.
"""
import glob, json, os, re, sys
from datetime import date
from html.parser import HTMLParser

STATUSES = ('outdated', 'broken', 'missing', 'functional', 'unknown')
CONF = ('verified', 'likely', 'unconfirmed')
MIN_SEARCHES = 3      # distinct searches before a business may be called website-free
STALE_DAYS = 60       # evidence older than this needs re-checking
TRUST = r'\b(?:review|testimonial|rated|rating|accredit|certified|certificate|award|guarantee|warrant|insured|insurance|qualified|registered|approved|member of|trusted)'
errors, warns = [], []


def evidence(item, where):
    for k in ('source_url', 'verified_on', 'confidence'):
        if not item.get(k): errors.append(f'{where}: missing {k}')
    if item.get('confidence') and item['confidence'] not in CONF: errors.append(f'{where}: confidence must be one of {CONF}')
    try:
        if (date.today() - date.fromisoformat(item.get('verified_on', ''))).days > STALE_DAYS:
            warns.append(f'{where}: checked over {STALE_DAYS} days ago, re-check')
    except ValueError:
        if item.get('verified_on'): errors.append(f'{where}: verified_on must be YYYY-MM-DD')


def check_prospect(p):
    if not p.get('business', {}).get('name'): errors.append('business.name missing')
    if p.get('fictional'): warns.append('marked FICTIONAL: test data, never use for outreach')
    op = p.get('operating', {})
    if op.get('status') not in ('operating', 'unclear', 'closed'): errors.append('operating.status must be operating / unclear / closed')
    if op.get('status') != 'operating': warns.append(f"operating.status is {op.get('status')!r}: do not recommend yet")
    if not op.get('evidence'): errors.append('operating.evidence: need at least one item')
    for i, e in enumerate(op.get('evidence', [])): evidence(e, f'operating.evidence[{i}]')
    w = p.get('website', {})
    if w.get('status') not in STATUSES: errors.append(f'website.status must be one of {STATUSES}')
    if w.get('status') == 'unknown': errors.append('website.status is unknown: finish the check')
    if not w.get('verified_on'): errors.append('website.verified_on missing')
    if w.get('status') == 'missing':
        if len(w.get('searches', [])) < MIN_SEARCHES:
            errors.append(f'website.status "missing" needs at least {MIN_SEARCHES} recorded searches (name, phone, trading names, directory links)')
        for i, s in enumerate(w.get('searches', [])):
            if not (s.get('query') and s.get('result') and s.get('date')): errors.append(f'website.searches[{i}]: need query, result, date')
    elif w.get('status') in ('outdated', 'broken', 'functional'):
        if not w.get('url'): errors.append('website.url missing')
        if not w.get('issues') and w.get('status') != 'functional': errors.append('website.issues: list what is wrong, each observed on the site')
    for i, e in enumerate(p.get('presence', [])): evidence(e, f'presence[{i}]')
    o = p.get('opportunity', {})
    if not o.get('customer_action'): errors.append('opportunity.customer_action missing (what should a visitor do that they cannot easily do today?)')
    if not o.get('demand_signals'): warns.append('opportunity.demand_signals empty: no evidence yet that they want more enquiries')
    for i, e in enumerate(o.get('demand_signals', [])): evidence(e, f'opportunity.demand_signals[{i}]')
    keys = set()
    for i, f in enumerate(p.get('facts', [])):
        if not f.get('key') or 'value' not in f: errors.append(f'facts[{i}]: need key and value')
        if f.get('key') in keys: errors.append(f"facts[{i}]: duplicate key {f.get('key')!r}")
        keys.add(f.get('key')); evidence(f, f"facts[{f.get('key', i)}]")


class Text(HTMLParser):
    """Collect visible text, split into normal copy and copy inside [data-placeholder]."""
    VOID = {'meta', 'link', 'img', 'br', 'hr', 'input', 'source', 'path', 'circle', 'rect', 'line', 'polyline', 'polygon', 'use'}

    def __init__(self):
        super().__init__(); self.stack = []; self.copy = []; self.attrs_text = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        for k in ('href', 'alt', 'content', 'aria-label', 'placeholder'):
            if a.get(k) and not self.in_placeholder(a): self.attrs_text.append(a[k])
        if tag not in self.VOID:
            self.stack.append((tag, 'data-placeholder' in a or bool(self.stack and self.stack[-1][1])))

    def in_placeholder(self, a=None):
        return bool(a and 'data-placeholder' in a) or bool(self.stack and self.stack[-1][1])

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag: del self.stack[i:]; break

    def handle_data(self, d):
        if any(t in ('script', 'style') for t, _ in self.stack): return
        if d.strip() and not self.in_placeholder(): self.copy.append(d.strip())


def digits(s): return re.sub(r'\D', '', s)


def check_site(p, site):
    usable = [f for f in p.get('facts', []) if f.get('confidence') in ('verified', 'likely')]
    values = ' \n '.join(str(f['value']) for f in usable).lower()
    fact_digits = {digits(str(f['value'])).lstrip('0') for f in usable}  # 0113... and +44113... both match
    fact_digits |= {d[2:] for d in fact_digits if d.startswith('44')}
    pages = sorted(glob.glob(os.path.join(site, '*.html')))
    if not pages: errors.append(f'no .html files in {site}')
    js = [(os.path.basename(f), open(f, encoding='utf-8').read()) for f in sorted(glob.glob(os.path.join(site, '*.js')))]
    for path in pages + [None]:
        if path is None:  # shared scripts: contact details only
            name, copy, everything = 'js files', '', ' '.join(src for _, src in js)
        else:
            name = os.path.basename(path); t = Text(); t.feed(open(path, encoding='utf-8').read())
            copy = ' '.join(t.copy); everything = copy + ' ' + ' '.join(t.attrs_text)
        for ph in set(re.findall(r'(?:\+44\s?\d|\b0\d)(?:\s?\d){8,9}(?!\d)', everything)):
            d = digits(ph).lstrip('0'); d = d[2:] if d.startswith('44') else d
            if d not in fact_digits: errors.append(f'{name}: phone number {ph.strip()!r} is not a verified fact')
        for em in set(re.findall(r'[\w.+-]+@[\w-]+\.[a-zA-Z][\w.-]*', everything)):
            if em.lower() not in values: errors.append(f'{name}: email {em!r} is not a verified fact')
        for pat, what in [(r'£\s?\d[\d,.]*', 'price'), (r'(?:since|established|est\.?)\s+(?:in\s+)?(?:19|20)\d\d', 'founding year'),
                          (r'\b\d+\+?\s+years', 'years claim'), (r'\b\d[\d,]*\+?\s+(?:jobs|projects|customers|clients|roofs|homes)', 'volume claim'),
                          (r'\b\d(?:\.\d)?\s*(?:/\s*5|stars?|★)', 'star rating')]:
            for m in set(re.findall(pat, copy, re.I)):
                nums = re.findall(r'\d[\d,.]*', m)
                if not all(n.rstrip('.,') in values for n in nums): errors.append(f'{name}: {what} {m!r} is not backed by a verified fact')
        for sentence in re.split(r'(?<=[.!?])\s+|\s{2,}', copy):
            for m in set(x.lower() for x in re.findall(TRUST, sentence, re.I)):
                if m not in values: warns.append(f'{name}: trust word {m!r} outside a placeholder, not in any fact: "{sentence[:90]}"')
        if re.search(r'[—–]', copy): warns.append(f'{name}: contains an em or en dash in visible copy')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    p = json.load(open(sys.argv[1], encoding='utf-8'))
    check_prospect(p)
    if len(sys.argv) > 2: check_site(p, sys.argv[2])
    for w in dict.fromkeys(warns): print('WARN ', w)
    for e in dict.fromkeys(errors): print('ERROR', e)
    print(f'\n{len(set(errors))} error(s), {len(set(warns))} warning(s)')
    sys.exit(1 if errors else 0)
