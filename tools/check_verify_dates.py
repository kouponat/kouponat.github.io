#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""قاعدة ٤٠ — أي تاريخ تحقق مكتوب في متن صفحة لازم يطابق verified_on في codes.json.

الصفحة اللي فيها كود واحد بس بتتفحص بدقة: بنقرا تاريخ «آخر تحقق» من المتن
(عربي أو إنجليزي) ونقارنه بتاريخ الكود في data/codes.json. أي اختلاف = FAIL.
الصفحات اللي فيها أكتر من كود (قوايم/رئيسية) بتتخطى — تواريخها جوه الجداول
المولّدة من نفس الملف.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
AR_MON = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5,
          'يونيو': 6, 'يوليو': 7, 'أغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10,
          'نوفمبر': 11, 'ديسمبر': 12}
EN_MON = {m: i + 1 for i, m in enumerate(
    ['January', 'February', 'March', 'April', 'May', 'June', 'July',
     'August', 'September', 'October', 'November', 'December'])}
SKIP_DIRS = {'.git', 'node_modules', 'img', 'video', 'downloads'}


def ar2en(t):
    return t.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))


def dates_after(phrase_re, text):
    out = set()
    for m in re.finditer(phrase_re + r'[:\s]{0,3}(\d{1,2})\s+([^\s]+)\s+(\d{4})', text):
        d, mon, y = m.group(1), m.group(2), m.group(3)
        num = AR_MON.get(mon) or EN_MON.get(mon)
        if num:
            out.add('%s-%02d-%02d' % (y, num, int(d)))
    return out


def main():
    codes = {}
    by_store = {}
    data = json.loads((ROOT / 'data' / 'codes.json').read_text(encoding='utf-8'))
    for store in data:
        by_store[store['slug']] = {r['code']: r.get('verified_on') for r in store['rows']}
        for row in store['rows']:
            codes.setdefault(row['code'], row.get('verified_on'))
    fails, checked = [], 0
    for p in sorted(ROOT.rglob('*.html')):
        if any(part in SKIP_DIRS for part in p.relative_to(ROOT).parts):
            continue
        s = p.read_text(encoding='utf-8', errors='replace')
        if 'آخر تحقق' not in s and 'Last checked' not in s and 'last checked' not in s:
            continue
        cs = set(re.findall(r'data-code="([A-Za-z0-9]{2,20})"', s))
        if len(cs) != 1:
            continue
        code = next(iter(cs))
        slug = p.stem
        want = (by_store.get(slug) or {}).get(code) or codes.get(code)
        if not want:
            continue
        found = dates_after(r'(?:آخر تحقق|Last checked|last checked)', ar2en(s))
        if not found:
            continue
        checked += 1
        # أي تاريخ تاني جنب «آخر تحقق» = تعارض، حتى لو الصح موجود معاه
        if found != {want}:
            rel = str(p.relative_to(ROOT))
            fails.append((rel, code, want, sorted(found)))
    for rel, code, want, found in fails:
        print('FAIL %-46s %-8s codes.json=%s · النص=%s' % (rel, code, want, ','.join(found)))
    print('%d صفحة اتفحصت · %d مخالفة' % (checked, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
