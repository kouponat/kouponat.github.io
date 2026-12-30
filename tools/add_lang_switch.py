#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضيف زر اللغة للصفحات اللي مفيهاش زر خالص (قرار main، ٣٠ ديسمبر ٢٠٢٦).

الزر بيوري اللغة اللي هتروحلها: عربي في الصفحات الإنجليزية، English في العربية.
بيتحط جوه سطر مسار التنقّل (p.crumbs) عشان مفيش بلوك جديد ولا مسافة زيادة.
"""
import os
import re
import io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://kouponat.pages.dev'
SKIP = {'google05afa64a1959b871.html'}
CRUMBS_RE = re.compile(r'(<p class="crumbs">.*?</p>)', re.S)


def target(rel):
    rel = rel.replace(os.sep, '/')
    if rel.endswith('.html'):
        rel = rel[:-5]
    if rel.startswith('en/'):
        return SITE + '/' + rel[3:], 'ar', 'عربي'
    return SITE + '/en/' + rel, 'en', 'English'


def anchor(rel):
    url, hl, label = target(rel)
    return ('<a class="lang-switch" href="%s" hreflang="%s" lang="%s"><span class="ls-tgt" lang="%s">%s</span></a>'
            % (url, hl, hl, hl, label))


# repair: أي لينك زر لغة لسه فيه .html يتشال (الروابط على الموقع من غير امتداد)
repaired = 0
for base, dirs, names in os.walk(ROOT):
    if '/.git' in base or 'node_modules' in base:
        continue
    for n in names:
        if not n.endswith('.html'):
            continue
        p = os.path.join(base, n)
        html = io.open(p, encoding='utf-8').read()
        new = re.sub(r'(class="lang-switch" href="[^"]*)\.html"', r'\1"', html)
        if new != html:
            io.open(p, 'w', encoding='utf-8').write(new)
            repaired += 1
print('repaired:', repaired)

changed, skipped = [], []
for base, dirs, names in os.walk(ROOT):
    if '/.git' in base or 'node_modules' in base:
        continue
    for n in names:
        if not n.endswith('.html') or n in SKIP:
            continue
        p = os.path.join(base, n)
        rel = os.path.relpath(p, ROOT)
        html = io.open(p, encoding='utf-8').read()
        if 'class="lang-switch"' in html:
            continue
        m = CRUMBS_RE.search(html)
        if not m:
            skipped.append(rel)
            continue
        block = m.group(1)
        newblock = block[:-4] + ' ' + anchor(rel) + '</p>'
        html = html[:m.start(1)] + newblock + html[m.end(1):]
        io.open(p, 'w', encoding='utf-8').write(html)
        changed.append(rel)
print('added:', len(changed))
print('\n'.join(changed[:40]))
if skipped:
    print('no crumbs:', len(skipped), skipped)
