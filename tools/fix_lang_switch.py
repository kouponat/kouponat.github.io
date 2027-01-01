#!/usr/bin/env python3
"""يصلّح زر اللغة: يودّي على نفس الصفحة في اللغة التانية، ولو مفيش ترجمة يختفي.

(دفعة تدقيق ١ يناير ٢٠٢٧ — ٥١ صفحة كان زرارها بيودّي صفحة تانية خالص.)
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://kouponat.pages.dev'
SWITCH = re.compile(r'<a class="lang-switch".*?</a>', re.S)


def paths(rel):
    if rel.startswith('en/'):
        return rel[3:], rel
    return rel, 'en/' + rel


fixed = hidden = 0
for base, dirs, names in os.walk(ROOT):
    if '/.git' in base or 'node_modules' in base:
        continue
    for n in names:
        if not n.endswith('.html'):
            continue
        full = os.path.join(base, n)
        rel = os.path.relpath(full, ROOT).replace(os.sep, '/')
        s = open(full, encoding='utf-8').read()
        if 'lang-switch' not in s:
            continue
        ar_rel, en_rel = paths(rel)
        want = en_rel if rel == ar_rel else ar_rel
        if not os.path.exists(os.path.join(ROOT, want)):
            new = SWITCH.sub('', s)
            if new != s:
                open(full, 'w', encoding='utf-8').write(new)
                hidden += 1
            continue
        # الرئيسية: /index و/en/index بيرجعوا ٣٠٨ — اللينك الصح / و/en/
        url = (SITE + '/') if want == 'index.html' else ((SITE + '/en/') if want == 'en/index.html' else SITE + '/' + want[:-5])
        hl = 'en' if want.startswith('en/') else 'ar'
        label = 'English' if hl == 'en' else 'عربي'
        anchor = ('<a class="lang-switch" href="%s" hreflang="%s" lang="%s"><span class="ls-tgt" lang="%s">%s</span></a>'
                  % (url, hl, hl, hl, label))
        new, nsub = SWITCH.subn(anchor, s)
        if nsub and new != s:
            open(full, 'w', encoding='utf-8').write(new)
            fixed += 1
print('lang-switch: fixed %d, hidden %d' % (fixed, hidden))
