#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""٢ يناير ٢٠٢٧ — قاعدة main: بلوك «سجل الأكواد» مايفضلش على صفحة مالهاش كود نشط.

الكود الرسمي من data/codes-meta.json بس. أي صفحة فيها بلوك سجل ومش موجودة في
data/codes.json (يعني مالهاش كود نشط على الصفحة) → البلوك بيتشال بالكامل،
لأن السطر اللي بيفضل بدرجة وتاريخ «تحقق» لكود اتشال هو أسوأ شهادة على الموقع.
"""
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
START = '<!-- code-ledger:start -->'
END = '<!-- code-ledger:end -->'


def main():
    active = {s['slug'] for s in json.load(open(os.path.join(ROOT, 'data', 'codes.json'), encoding='utf-8'))}
    removed = []
    for base, pre in ((ROOT, ''), (os.path.join(ROOT, 'en'), 'en/')):
        for name in sorted(os.listdir(base)):
            if not name.endswith('.html'):
                continue
            p = os.path.join(base, name)
            s = open(p, encoding='utf-8').read()
            if START not in s:
                continue
            if name[:-5] in active:
                continue
            s2 = re.sub(r'\n?<!-- code-ledger:start -->.*?<!-- code-ledger:end -->\n?', '\n', s, flags=re.S)
            open(p, 'w', encoding='utf-8').write(s2)
            removed.append(pre + name)
    print('ledger blocks removed: %d' % len(removed))
    for r in removed:
        print('  -', r)


if __name__ == '__main__':
    main()
