#!/usr/bin/env python3
"""Store pages: the year goes in the H1 and the title, the code comes out.

The year is computed from today's date, never typed. Display pages keep
Arabic-Indic digits; JSON-LD keeps Latin digits.
"""
import re, glob, datetime

YEAR = datetime.date.today().year
AR = '٠١٢٣٤٥٦٧٨٩'
def ar(s):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in str(s))
YAR = ar(YEAR)

SKIP = {'index.html', 'about.html', 'articles.html', 'contact.html',
        'privacy.html', 'terms.html'}
PAGES = [f for f in sorted(glob.glob('*.html'))
         if not f.startswith(('category-', 'google')) and f not in SKIP]

changed = []
for f in PAGES:
    s = open(f, encoding='utf-8').read()
    if 'data-year' in s:
        continue
    h = re.search(r'<h1([^>]*)>(.*?)</h1>', s, re.S)
    if not h:
        continue
    old_h1 = re.sub(r'<[^>]+>', '', h.group(2)).strip()
    code = re.search(r'data-code="([^"]*)"', s)
    code = code.group(1) if code else ''

    if old_h1.startswith('كود خصم '):
        name = old_h1[len('كود خصم '):].strip()
        if code and name.endswith(code):
            name = name[:-len(code)].strip()
        new_h1 = 'كود خصم %s %s' % (name, YAR)
    elif old_h1.startswith('عروض '):
        new_h1 = '%s %s' % (old_h1, YAR)
    else:
        continue

    # H1, with the year in a span the browser can refresh in January
    new_h1_html = new_h1[:-len(YAR)] + '<span data-year>%s</span>' % YAR
    s = s[:h.start(2)] + new_h1_html + s[h.end(2):]

    # title, og:title, twitter:title follow the H1
    t = re.search(r'<title>(.*?)</title>', s, re.S)
    parts = [p.strip() for p in t.group(1).split('|')]
    benefit = ''
    if len(parts) >= 3:
        benefit = parts[1]
        benefit = re.sub(r'\s*' + YAR + r'\s*$', '', benefit).strip()
        benefit = re.sub(r'\s*' + str(YEAR) + r'\s*$', '', benefit).strip()
    new_title = '%s | %s | كوبونات الخليج' % (new_h1, benefit) if benefit else '%s | كوبونات الخليج' % new_h1
    s = s[:t.start(1)] + new_title + s[t.end(1):]
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + new_title + m.group(2), s)
    s = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + new_title + m.group(2), s)

    # JSON-LD page name, Latin digits
    new_title_lat = new_title.translate(str.maketrans(AR, '0123456789'))
    new_h1_lat = new_h1.translate(str.maketrans(AR, '0123456789'))
    s = re.sub(r'("name": ")' + re.escape(old_h1.translate(str.maketrans(AR, '0123456789'))) + r'(")',
               lambda m: m.group(1) + new_h1_lat + m.group(2), s)
    s = re.sub(r'("name": ")' + re.escape(old_h1) + r'(")',
               lambda m: m.group(1) + new_h1_lat + m.group(2), s)

    open(f, 'w', encoding='utf-8').write(s)
    changed.append((f, old_h1, new_h1, new_title))

for f, o, n, t in changed:
    print(f'{f:22} {o}  ->  {n}')
print(len(changed), 'pages; year =', YEAR)
