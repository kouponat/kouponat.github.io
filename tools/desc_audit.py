import re, glob, html, json, os

files = sorted(set(glob.glob('*.html') + glob.glob('*/*.html')))
END_OK = '.!?؟…»)"\'”'
rows = []
for f in files:
    h = open(f, encoding='utf-8').read()
    m = re.search(r'<meta name="description" content="(.*?)"', h)
    if not m:
        rows.append(dict(f=f, issue='missing', d=''))
        continue
    d = html.unescape(m.group(1)).strip()
    t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    h1 = re.sub(r'<[^>]+>', '', t.group(1)).strip() if t else ''
    h1 = html.unescape(h1)
    issues = []
    if len(d) > 160:
        issues.append('long')
    if d and d[-1] not in END_OK:
        issues.append('cut')
    if h1 and d.startswith(h1) and len(d) > len(h1) and d[len(h1)] not in ' :،,.!?؟—-':
        issues.append('glued')
    # clean alternative in jsonld?
    jl = ''
    for mm in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            j = json.loads(mm.group(1))
        except Exception:
            continue
        cand = []
        if isinstance(j, dict):
            if 'description' in j: cand.append(j['description'])
            for g in j.get('@graph', []) if isinstance(j.get('@graph'), list) else []:
                if isinstance(g, dict) and 'description' in g: cand.append(g['description'])
        for c in cand:
            if c and len(c) <= 165:
                jl = c
                break
    rows.append(dict(f=f, issue=','.join(issues) or 'ok', n=len(d), d=d, h1=h1, jl=jl))

bad = [r for r in rows if r['issue'] not in ('ok',)]
print('total pages:', len(rows), '| clean:', len(rows) - len(bad), '| flagged:', len(bad))
from collections import Counter
print(Counter(r['issue'] for r in bad).most_common())
json.dump(rows, open('/tmp/desc_audit.json', 'w'), ensure_ascii=False)
for r in bad[:40]:
    print('%-28s %-12s %3d | %s' % (r['f'], r['issue'], r.get('n', 0), r['d'][-45:]))
