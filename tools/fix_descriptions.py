#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""أوصاف الميتا: قياس وإصلاح — meta description audit + fixer
==============================================================
الخلل اللي بيعالجه (والتلاتة دول بس):
1. مقصوص في نص الجملة (الوصف ما بينتهيش بعلامة وقف).
2. الـH1 ملزوق في نص الوصف من غير فاصل.
3. أطول من ١٦٠ حرف.

الشكل الجديد: «H1 — أول جملة كاملة من نص الصفحة» جوه ١٦٠ حرف.
كل النص من الصفحة نفسها؛ مفيش محتوى جديد.
لو نص ما بعد الـH1 بلوك مشترك بين صفحات كتير (مش خاص بالصفحة)،
الوصف بيبقى الـH1 لوحده.

  python3 tools/fix_descriptions.py --dry   # قياس + معاينة قبل/بعد
  python3 tools/fix_descriptions.py         # تنفيذ
"""
import glob
import html
import json
import re
import sys
from collections import Counter

END_OK = '.!?؟…'
SEP_OK = ' :،,.!?؟—-'
SENT = re.compile(r'[.!?؟…](?=\s|$)')


def text(s):
    s = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', s, flags=re.S)
    s = re.sub(r'<[^>]+>', ' ', s)
    return re.sub(r'\s+', ' ', html.unescape(s)).strip()


def load():
    files = sorted(f for f in glob.glob('**/*.html', recursive=True)
                   if not f.startswith(('node_modules/', '.git/', 'scripts/')))
    rows = []
    for f in files:
        if 'google' in f:
            continue
        h = open(f, encoding='utf-8').read()
        m = re.search(r'<meta name="description" content="(.*?)"', h)
        t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
        h1 = text(t.group(1)) if t else ''
        d = text(m.group(1)) if m else ''
        issues = []
        if not d:
            issues.append('missing')
        else:
            if len(d) > 160:
                issues.append('long')
            if d[-1] not in END_OK:
                issues.append('cut')
            if h1 and d.startswith(h1) and len(d) > len(h1) and d[len(h1)] not in SEP_OK:
                issues.append('glued')
        tail = d[len(h1):].strip(' —:،,') if (h1 and d.startswith(h1)) else ''
        rows.append(dict(f=f, h=h, h1=h1, d=d, issues=issues or ['ok'], tail=tail))
    sig = Counter(r['tail'][:50] for r in rows if len(r['tail']) > 20)
    shared = {k for k, n in sig.items() if n >= 3}
    for r in rows:
        r['shared'] = bool(r['tail']) and r['tail'][:50] in shared
    return rows


def body_after_h1(d, h1):
    if not (h1 and d.startswith(h1)):
        return d
    rest = d[len(h1):].lstrip(' :،,.').strip()
    return rest


DANGLING = {'to', 'of', 'in', 'and', 'or', 'the', 'a', 'with', 'for', 'at', 'by', 'from',
            'في', 'من', 'على', 'عن', 'إلى', 'الى', 'مع', 'أو', 'او', 'و', 'أن', 'ان', 'اللي', 'بـ', 'لـ'}


def word_ok(word, page):
    w = re.sub(r'[^\w\u0600-\u06FF]+$', '', word)
    if len(w) < 2:
        return True
    return re.search(r'(?<![\w\u0600-\u06FF])' + re.escape(w) + r'(?![\w\u0600-\u06FF])', page) is not None


def trim_to_word(s, page):
    """يرجع النص منتهي بكلمة كاملة موجودة في الصفحة، أو None."""
    s = s.rstrip('،,؛; ') 
    for _ in range(6):
        if not s:
            return None
        last = s.split(' ')[-1]
        if last.strip('.,') in DANGLING:
            s = ' '.join(s.split(' ')[:-1]).rstrip('،,؛; ')
            continue
        if word_ok(last, page):
            return s.rstrip('،,؛; ') + '.'
        s = ' '.join(s.split(' ')[:-1]).rstrip('،,؛; ')
    return None


def first_clause(s, room, page):
    """أول جزء من الجملة يدخل في المساحة المتاحة."""
    for m in SENT.finditer(s):
        if m.end() <= room and word_ok(s[:m.end()].split(' ')[-1], page):
            return s[:m.end()]
    cut = None
    for m in re.finditer(r'[،,؛;]\s', s[:room + 1]):
        cut = m
    if cut and cut.start() >= 40:
        return trim_to_word(s[:cut.start()], page)
    if room >= 60:
        return trim_to_word(s[:room], page)
    return None


def tidy(s):
    s = re.sub(r'\s+([,:;.])', r'\1', s)
    return re.sub(r'\s+', ' ', s).strip()


def alone(h1):
    return tidy(h1.rstrip('،,— ') + ('' if h1[-1] in END_OK else '.'))


def build(r):
    d, h1 = r['d'], r['h1']
    page = text(r['h'])
    if not h1:
        return None, 'no-h1'
    if len(h1) > 160:
        return first_clause(h1, 160, page), 'h1-too-long'
    body = body_after_h1(d, h1)
    if r['shared']:
        STOP = {'كود', 'خصم', 'كوبون', '٢٠٢٧', '2027', 'code', 'coupon', 'discount', 'off',
                'the', 'and', 'for', 'في', 'من', 'على', 'كوبونات', 'coupons'}
        key = [w for w in h1.split() if len(w) >= 3 and w.strip('،:.,') not in STOP]
        relevant = any(w.strip('،:.,') in body for w in key)
        if not relevant:
            return alone(h1), 'h1'
    if not d:
        return alone(h1), 'h1'
    room = 160 - len(h1) - 3
    cl = first_clause(body, room, page) if body else None
    if not cl:
        return alone(h1), 'h1'
    # تركيب مش متلزوق: مفيش شرطتين، ومش بيعيد أول كلام الـH1
    head = ' '.join(h1.split()[:3])
    messy = (' — ' in cl) or (head and body.startswith(head))
    if messy and len(h1) >= 55:
        return alone(h1), 'h1'
    join = '. ' if ' — ' in h1 else ' — '
    tail_out = '%s%s%s' % (h1.rstrip('،,— '), join, cl)
    if len(tail_out) > 160:
        return alone(h1), 'h1'
    return tidy(tail_out), 'h1+clause'


def main(dry):
    rows = load()
    flagged = [r for r in rows if r['issues'] != ['ok']]
    before = Counter(i for r in flagged for i in r['issues'])
    plan = []
    for r in flagged:
        new, how = build(r)
        plan.append(dict(f=r['f'], how=how, old=r['d'], new=new, shared=r['shared'], h1=r['h1']))
        if new and not dry:
            h = r['h']
            h2 = re.sub(r'<meta name="description" content=".*?"',
                        lambda _m: '<meta name="description" content="%s"' % new, h, count=1)
            h2 = re.sub(r'<meta property="og:description" content=".*?"',
                        lambda _m: '<meta property="og:description" content="%s"' % new, h2, count=1)
            if h2 != h:
                open(r['f'], 'w', encoding='utf-8').write(h2)
    print('pages: %d | flagged: %d | before: %s' % (len(rows), len(flagged), dict(before)))
    print('how:', Counter(p['how'] for p in plan).most_common())
    json.dump(plan, open('/tmp/desc_plan.json', 'w'), ensure_ascii=False, indent=1)
    if dry:
        for p in plan:
            print('\n%-34s [%s%s]' % (p['f'], p['how'], ',shared' if p['shared'] else ''))
            print('  old:', p['old'][:130])
            print('  new:', (p['new'] or 'NONE')[:130])
    else:
        rows2 = load()
        after = Counter(i for r in rows2 if r['issues'] != ['ok'] for i in r['issues'])
        left = [r['f'] for r in rows2 if r['issues'] != ['ok']]
        print('after:', dict(after) or '0', '| left:', left[:10], '(%d)' % len(left))


if __name__ == '__main__':
    main('--dry' in sys.argv)
