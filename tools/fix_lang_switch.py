#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""زر اللغة بيوري اللغة اللي هتروحلها، مش اللي انت فيها (محمد، ٣٠ ديسمبر ٢٠٢٦).

الصفحة العربية: الزر مكتوب عليه English. الصفحة الإنجليزية: عربي.
بيحافظ على أي أيقونة (svg.ls-ico) جوه الزر، وبيمسح ls-cur/ls-sep/ls-alt القديمة.
"""
import glob
import io
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A_RE = re.compile(r'(<a\b[^>]*class="lang-switch"[^>]*>)(.*?)(</a>)', re.S)
ICO_RE = re.compile(r'<svg\b.*?</svg>', re.S)


def page_lang(html):
    m = re.search(r'<html[^>]*\blang="([a-zA-Z-]+)"', html)
    return (m.group(1).lower() if m else 'ar')


def label_for(lang):
    return ('<span class="ls-tgt" lang="ar">عربي</span>' if lang.startswith('en')
            else '<span class="ls-tgt" lang="en">English</span>')


changed = 0
files = []
for base, dirs, names in os.walk(ROOT):
    if '/.git' in base or 'node_modules' in base:
        continue
    for n in names:
        if not n.endswith('.html'):
            continue
        p = os.path.join(base, n)
        html = io.open(p, encoding='utf-8').read()
        if 'class="lang-switch"' not in html:
            continue
        lang = page_lang(html)
        lab = label_for(lang)

        def repl(m):
            inner = m.group(2)
            ico = ICO_RE.search(inner)
            return m.group(1) + ((ico.group(0) + ' ') if ico else '') + lab + m.group(3)

        new = A_RE.sub(repl, html)
        if new != html:
            io.open(p, 'w', encoding='utf-8').write(new)
            changed += 1
            files.append(os.path.relpath(p, ROOT))
print('pages changed:', changed)
print('\n'.join(files[:8]))
