#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة: التوثيق ما ينفيش نفسه.

١) أي صفحة بتقول «متحقق في سلة حقيقية» والكود بتاعها `verified_on` بتاعه داخل نافذة
   verified.json (٧ أيام) لازم الكود يكون موجود في data/verified.json.
٢) رقم /stats «أكواد متحقق منها في آخر N أيام» لازم يساوي طول data/verified.json.

FAIL = النشر يتوقف. (طلب main، ٢ يناير ٢٠٢٧)
"""
import datetime
import glob
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
AR_D = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
CLAIMS = ('متحقق في سلة حقيقية', 'متحققين في سلة حقيقية', 'Verified in a real cart')
CODE_ATTR = re.compile(r'data-code="([A-Za-z0-9]{2,20})"')
CODE_TEXT = re.compile(r'class="cc-code"[^>]*>([A-Za-z0-9]{2,20})<')

def load(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f:
        return json.load(f)

def main():
    vj = load('verified.json')
    verified = {c.get('code') for c in (vj.get('codes') or [])}
    window = int(vj.get('window_days') or 7)
    meta = {c['code']: c for c in (load('codes-meta.json').get('codes') or [])}
    today = datetime.date.today()
    fails = []

    for path in glob.glob(os.path.join(ROOT, '**', '*.html'), recursive=True):
        rel = os.path.relpath(path, ROOT)
        if '.git' in rel.split(os.sep) or rel.startswith('404'):
            continue
        s = open(path, encoding='utf-8', errors='replace').read()
        if not any(c in s for c in CLAIMS):
            continue
        codes = set(CODE_ATTR.findall(s)) | set(CODE_TEXT.findall(s))
        for code in codes:
            m = meta.get(code)
            if not m or not m.get('verified_on'):
                continue
            try:
                d = datetime.date.fromisoformat(m['verified_on'])
            except ValueError:
                continue
            if (today - d).days <= window and code not in verified:
                fails.append('%s: بيدّعي توثيق حديث للكود %s (%s) ومش في verified.json'
                             % (rel, code, m['verified_on']))

    for rel, lang in (('stats.html', 'ar'), ('en/stats.html', 'en')):
        fn = os.path.join(ROOT, rel)
        if not os.path.exists(fn):
            continue
        s = open(fn, encoding='utf-8').read()
        m = re.search(r'(?:أكواد متحقق منها في آخر|verified in the last)\s*(\d+)\s*(?:أيام|days)[^<]*</dt><dd>([^<]+)</dd>', s)
        if not m:
            fails.append('%s: مش لاقي رقم «أكواد متحقق منها» في الصفحة' % rel)
            continue
        shown = int(m.group(2).translate(AR_D))
        if shown != len(verified):
            fails.append('%s: بيقول %d كود متحقق، وverified.json فيه %d' % (rel, shown, len(verified)))

    # ٣) صفحة /verified نفسها: العدد المعروض وكل تاريخ عليها من السجل، مش أرقام مكتوبة.
    for rel in ('verified.html', 'en/verified.html'):
        fn = os.path.join(ROOT, rel)
        if not os.path.exists(fn):
            continue
        s = open(fn, encoding='utf-8').read()
        m = re.search(r'(?:دلوقتي:|Right now:)\s*(?:<b>)?\s*(\d+)\s*(?:كود|codes?)', s)
        if not m:
            fails.append('%s: مش لاقي عدد الأكواد المعروض' % rel)
        else:
            shown = int(m.group(1).translate(AR_D))
            if shown != len(verified):
                fails.append('%s: بيقول %d كود، وverified.json فيه %d' % (rel, shown, len(verified)))
        dates = re.findall(r'(\d{1,2})\s+(يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر|January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{4})', s)
        months = {'يناير':1,'فبراير':2,'مارس':3,'أبريل':4,'مايو':5,'يونيو':6,'يوليو':7,'أغسطس':8,'سبتمبر':9,'أكتوبر':10,'نوفمبر':11,'ديسمبر':12}
        for d, mo, y in dates:
            mm = months.get(mo) or months.get({v:k for k,v in months.items()}.get(0)) or None
            if mm is None:
                names = ['January','February','March','April','May','June','July','August','September','October','November','December']
                mm = names.index(mo) + 1
            try:
                dd = datetime.date(int(y), int(mm), int(d.translate(AR_D)))
            except ValueError:
                continue
            if (today - dd).days > window:
                fails.append('%s: تاريخ %s أقدم من نافذة %d يوم' % (rel, dd.isoformat(), window))

    if fails:
        print('FAIL — التوثيق مش متطابق:')
        for f in fails[:20]:
            print('  -', f)
        print('verified.json: %d كود' % len(verified))
        return 1
    print('verified consistency: OK — %d كود في verified.json، و/stats مطابق' % len(verified))
    return 0

if __name__ == '__main__':
    sys.exit(main())
