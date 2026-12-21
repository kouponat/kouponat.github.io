#!/usr/bin/env python3
"""Conversion layer: store search, verified line, code modal, category counts.

Cards stop showing the code inline; a button opens a modal with the logo, the
store name, the code and a copy-and-shop action. Every card carries a
"verified / last updated" line taken from its store page, and every category
pill carries its store count.
"""
import re, os, glob, html

PAGES = ['index.html'] + sorted(glob.glob('category-*.html'))

STORE_FILES = [f for f in sorted(glob.glob('*.html'))
               if not f.startswith('category-') and f not in
               ('index.html', 'about.html', 'articles.html', 'contact.html',
                'privacy.html', 'terms.html') and not f.startswith('google')]

AR = '٠١٢٣٤٥٦٧٨٩'
def ar(s):
    return ''.join(AR[int(c)] if c.isdigit() else c for c in s)

def store_data():
    data = {}
    for f in STORE_FILES:
        s = open(f, encoding='utf-8').read()
        m = re.search(r'data-coupon\s+data-code="([^"]*)"\s+data-open="([^"]*)"\s+data-name="([^"]*)"', s)
        d = re.search(r'"dateModified"\s*:\s*"([0-9-]{10})"', s)
        data[f] = {
            'code': m.group(1) if m else '',
            'open': m.group(2) if m else '',
            'name': m.group(3) if m else '',
            'date': d.group(1) if d else '',
        }
    return data

DATA = store_data()

CARD_RE = re.compile(r'<a class="rail-card" href="([^"]+)">(.*?)</a>', re.S)

def rebuild_card(href, body, src_page):
    fn = href.rsplit('/', 1)[-1]
    d = DATA.get(fn, {'code': '', 'open': '', 'name': '', 'date': ''})
    logo = re.search(r'<img[^>]*src="([^"]+)"', body)
    logo = logo.group(1) if logo else ''
    name = re.search(r'<h3>(.*?)</h3>', body, re.S)
    name = name.group(1).strip() if name else ''

    # drop the inline code chip (code now lives in the modal)
    body2 = re.sub(r'<span class="code-chip">.*?</span>', '', body, flags=re.S)
    # verified line, generated from the store page's own last-update date
    date_txt = ar(d['date']) if d['date'] else ''
    vline = ('<span class="rail-verified"><span class="rv-tick" aria-hidden="true">✓</span>'
             'تم التحقق · آخر تحديث <span class="rv-date">%s</span></span>' % date_txt)
    if 'rail-verified' not in body2:
        if '</div>\n</a>' in body2:
            pass
        # insert after the cats line when there is one, else before the closing body div
        m = re.search(r'(<span class="rail-cats">.*?</span>)', body2, re.S)
        if m:
            body2 = body2.replace(m.group(1), m.group(1) + '\n    ' + vline, 1)
        else:
            body2 = body2.rstrip()
            idx = body2.rfind('</div>')
            body2 = body2[:idx] + '    ' + vline + '\n  ' + body2[idx:]

    if d['code']:
        foot = ('<div class="rc-foot"><button class="show-code" type="button" '
                'data-code="%s" data-open="%s" data-name="%s" data-logo="%s">اظهر الكود</button></div>'
                % (d['code'], d['open'], d['name'] or name, logo))
    else:
        foot = '<div class="rc-foot"><span class="rc-nocode">لينك المتجر بدون كود</span></div>'

    return ('<div class="rail-card">\n  <a class="rc-link" href="%s">%s</a>\n  %s\n</div>'
            % (href, body2.rstrip(), foot))

MODAL = '''
<div class="codemodal" id="codemodal" hidden>
  <div class="cm-card" role="dialog" aria-modal="true" aria-labelledby="cm-name">
    <button class="cm-x" type="button" aria-label="اقفل">&times;</button>
    <div class="cm-logo"><img id="cm-logo" src="" alt="" width="120" height="60"></div>
    <h3 id="cm-name"></h3>
    <div class="cm-code"><span id="cm-code"></span></div>
    <button class="cm-btn" id="cm-btn" type="button">انسخ الكود وتسوّق</button>
    <p class="cm-note">ينتسخ الكود وينفتح المتجر في تاب جديد. الكود ينلصق في خانة الكوبون عند إتمام الطلب.</p>
  </div>
</div>
'''

SEARCH = ('<div class="wrap store-search"><label class="ss-label" for="store-search">ابحث عن متجر أو كود</label>'
          '<input id="store-search" type="search" inputmode="search" autocomplete="off" '
          'placeholder="مثال: نون، ARWA2014، عطور"><p class="ss-empty" id="ss-empty" hidden>'
          'مفيش متجر بالاسم ده، جرّب اسم تاني</p></div>\n')

# category counts, from the category pages themselves
COUNTS = {}
for f in sorted(glob.glob('category-*.html')):
    t = open(f, encoding='utf-8').read()
    COUNTS[f.replace('category-', '').replace('.html', '')] = len(CARD_RE.findall(t))

report = []
for page in PAGES:
    s = open(page, encoding='utf-8').read()
    if 'class="rc-link"' in s:
        report.append((page, 'already converted'))
        continue
    n_before = len(CARD_RE.findall(s))
    s = CARD_RE.sub(lambda m: rebuild_card(m.group(1), m.group(2), page), s)

    # counts on the pills (twice: real track + duplicate)
    def pill(m):
        slug = m.group(1)
        cnt = COUNTS.get(slug)
        if cnt is None:
            return m.group(0)
        return m.group(0).replace('</a>', '<span class="cat-n">%s</span></a>' % ar(str(cnt)))
    s = re.sub(r'<a data-cat="([a-z]+)"[^>]*>.*?</a>', pill, s, flags=re.S)

    if 'id="codemodal"' not in s:
        s = s.replace('</body>', MODAL + '</body>', 1)
    if 'id="store-search"' not in s:
        i = s.find('<nav class="cat-bar"')
        if i > 0:
            j = s.rfind('<div class="wrap">', 0, i)
            s = s[:j] + SEARCH + s[j:]

    open(page, 'w', encoding='utf-8').write(s)
    report.append((page, n_before))

for p, n in report:
    print(p, n)
print('counts', COUNTS)
