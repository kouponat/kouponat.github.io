#!/usr/bin/env python3
"""Second pass: JSON-LD names lose the code, over-long titles get trimmed, miniso keeps its Arabic name only."""
import re, glob

AR = '٠١٢٣٤٥٦٧٨٩'
SKIP = {'index.html', 'about.html', 'articles.html', 'contact.html', 'privacy.html', 'terms.html'}
pages = [f for f in sorted(glob.glob('*.html'))
         if not f.startswith(('category-', 'google')) and f not in SKIP]

log = []
for f in pages:
    s = open(f, encoding='utf-8').read()
    if 'data-year' not in s:
        continue

    # miniso: official Arabic name only
    if f == 'miniso.html':
        s = s.replace('كود خصم ميني سو miniso <span data-year>', 'كود خصم ميني سو <span data-year>')

    h = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1)
    new_h1 = re.sub(r'<[^>]+>', '', h).strip()

    code = re.search(r'data-code="([^"]*)"', s)
    code = code.group(1) if code else ''

    def fix_ld(m):
        name = m.group(1)
        if code and code in name:
            parts = [p.strip() for p in name.split('|')]
            head = re.sub(r'\s+', ' ', parts[0].replace(code, '')).strip()
            if '2026' not in head and '٢٠٢٦' not in head:
                head = head + ' 2026'
            rest = ' | '.join(parts[1:])
            return '"name": "' + (head + (' | ' + rest if rest else '')) + '"'
        return m.group(0)

    s = re.sub(r'"name": "([^"]*)"', fix_ld, s, count=1)

    t = re.search(r'<title>(.*?)</title>', s, re.S)
    title = t.group(1)
    if len(title) > 60:
        new_title = '%s | كوبونات الخليج' % new_h1
        s = s[:t.start(1)] + new_title + s[t.end(1):]
        s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + new_title + m.group(2), s)
        s = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + new_title + m.group(2), s)
        log.append((f, len(title), len(new_title)))

    open(f, 'w', encoding='utf-8').write(s)

print(log)
for f in ['noon.html', 'miniso.html', 'clarks.html', 'mumzworld.html']:
    s = open(f, encoding='utf-8').read()
    ti = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    print(f, '|', ti, '|', len(ti))
    print('   H1:', re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S).group(1))
    print('   LD:', re.search(r'"name": "([^"]*)"', s).group(1))
