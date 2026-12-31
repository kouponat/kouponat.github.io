#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""تصحيح نصوص كروت المتاجر: جمل مقطوعة، تاريخ الإضافة بدل التحقق، وتاريخ ISO مكرر في الشارة.

طلب main ٣١ ديسمبر ٢٠٢٦. آمن يتكرر: كل استبدال مشروط بوجود النص الأصلي.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]

AR_MONTH = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو',
            7: 'يوليو', 8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}
EN_MONTH = {1: 'January', 2: 'February', 3: 'March', 4: 'April', 5: 'May', 6: 'June',
            7: 'July', 8: 'August', 9: 'September', 10: 'October', 11: 'November', 12: 'December'}
AR_DIGITS = '٠١٢٣٤٥٦٧٨٩'

TEXT_FIXES = [
    # ١) نمشي — جملة مكسورة
    ('كاش باك ١٠ ريال للطلب ريال أو درهم للطلب', 'كاش باك ١٠ ريال أو درهم للطلب'),
    ('10 riyals per order riyals or dirhams per order', '10 riyals or dirhams cashback per order'),
    # ٢) دي كي إن واي — جملة مقطوعة
    ('متحقق في سلة حقيقية ٢٤ ديسمبر ٢٠٢٦ الرقم المن', 'متحقق في سلة حقيقية · ٢٤ ديسمبر ٢٠٢٦'),
    # ٣) نخيل العجوة — سنة ناقصة
    ('متحقق في سلة حقيقية — الخصم فقط ٢٢ ديسمبر ٢٠٢', 'متحقق في سلة حقيقية · الخصم فقط · ٢٢ ديسمبر ٢٠٢٦'),
    # ٦) عنوان كاتيجوري الإلكترونيات الإنجليزي كان بيكرر السنة
    ('Electronics coupon codes 2027 2027', 'Electronics coupon codes 2027'),
    # ٤) ريبوك
    ('متحقق في سلة حقيقية ٢٢ ديسمبر ٢٠٢٦ اختبار سلة', 'متحقق في سلة حقيقية · ٢٢ ديسمبر ٢٠٢٦'),
]

# ٥) ميني سو: الشارة كانت بتعرض تاريخ الإضافة (٢٠٢٦-١٢-٢٠) بدل آخر تحقق (٢٠٢٦-١٢-٢٨)
MINISO_FIX = [
    ('متحقق في سلة حقيقية ٢٢ ديسمبر<span class="rv-date">٢٠٢٦-١٢-٢٠</span>',
     'متحقق في سلة حقيقية · ٢٨ ديسمبر ٢٠٢٦'),
    ('Verified in a real cart 22 December<span class="rv-date">2026-12-20</span>',
     'Verified in a real cart · 28 December 2026'),
]


# أجودا: مفيش كود ومفيش تجربة سلة — الشارة ما تقولش «متحقق في سلة»
AGODA_FIX = [
    ('<span class="rail-verified">متحقق في سلة حقيقية</span>', '<span class="rail-verified">بدون كود</span>'),
    ('<span class="rail-verified">Verified in a real cart</span>', '<span class="rail-verified">No code</span>'),
]


def ar_date(iso):
    y, m, d = iso.split('-')
    num = ''.join(AR_DIGITS[int(c)] for c in str(int(d)))
    return '%s %s %s' % (num, AR_MONTH[int(m)], ''.join(AR_DIGITS[int(c)] for c in y))


def en_date(iso):
    y, m, d = iso.split('-')
    return '%d %s %s' % (int(d), EN_MONTH[int(m)], y)


def fix_badge(inner, is_en):
    """شارة واحدة: حقل تاريخ واحد بالصيغة العربية، ومن غير ISO خام."""
    m = re.search(r'<span class="rv-date">(\d{4}-\d{2}-\d{2})</span>', inner)
    if not m:
        return inner
    iso = m.group(1)
    rest = inner[:m.start()] + inner[m.end():]
    has_date = bool(re.search(r'[٠-٩]{4}', rest)) or bool(re.search(r'20\d\d', rest))
    if has_date:
        return rest
    return rest.rstrip() + (' ' if is_en else ' · ') + (en_date(iso) if is_en else ar_date(iso))



# --- الشارة: تاريخ واحد بالعربي، مصدره آخر تحقق من data/codes.json ---
import json

def load_verified():
    """slug -> آخر تاريخ تحقق ISO، وcode -> slug."""
    data = json.loads((ROOT / 'data' / 'codes.json').read_text(encoding='utf-8'))
    by_slug, code_slug = {}, {}
    for store in data:
        slug = store['slug']
        for row in store.get('rows', []):
            code_slug[row.get('code', '').upper()] = slug
            v = row.get('verified_on')
            if not v:
                continue
            v = ''.join(str('٠١٢٣٤٥٦٧٨٩'.index(c)) if c in '٠١٢٣٤٥٦٧٨٩' else c for c in v)
            if re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
                if slug not in by_slug or v > by_slug[slug]:
                    by_slug[slug] = v
    return by_slug, code_slug


def rewrite_cards(html, by_slug, code_slug, is_en):
    out = []
    pos = 0
    for m in re.finditer(r'<div class="rail-card">.*?</div>\s*</div>', html, re.S):
        card = m.group(0)
        slug = None
        h = re.search(r'class="rc-link" href="[^"]*/(?:en/)?([a-z0-9-]+)"', card)
        if h:
            slug = h.group(1)
        if slug not in by_slug:
            c = re.search(r'data-code="([A-Za-z0-9]+)"', card)
            if c:
                slug = code_slug.get(c.group(1).upper())
        # شارة «متحقق في سلة» من غير تاريخ تحقق مسجّل = ادعاء مش مسنود
        if slug and slug not in by_slug:
            def drop_claim(mb):
                inner = mb.group(1)
                txt = re.sub('<[^>]+>', '', inner)
                if 'متحقق في سلة' in txt or 'Verified in a real' in txt:
                    return '<span class="rail-verified">%s</span>' % ('No code' if is_en else 'بدون كود')
                return mb.group(0)
            card = re.sub(r'<span class="rail-verified">(.*?)</span>(?=\s*</div>)', drop_claim, card, flags=re.S)
        if slug in by_slug:
            iso = by_slug[slug]
            date_txt = en_date(iso) if is_en else ar_date(iso)

            def fix_badge(mb):
                inner = mb.group(1)
                tick = ''
                mt = re.search(r'<span class="rv-tick"[^>]*>.*?</span>', inner)
                if mt:
                    tick = mt.group(0)
                txt = re.sub(r'<span class="rv-date">.*?</span>', '', inner)
                txt = re.sub(r'<span class="rv-tick"[^>]*>.*?</span>', '', txt)
                txt = re.sub('<[^>]+>', '', txt)
                txt = re.sub(r'[٠-٩]{1,2}\s+(?:يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر)\s+[٠-٩]{4}', '', txt)
                txt = re.sub(r'\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}', '', txt)
                txt = re.sub(r'[٠-٩]{1,2}\s+(?:يناير|فبراير|مارس|أبريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر)', '', txt)
                txt = re.sub(r'\d{1,2}\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)', '', txt)
                txt = re.sub(r'\d{4}-\d{2}-\d{2}', '', txt)
                txt = re.sub(r'\s*[·—]\s*$', '', txt.strip()).strip()
                if not re.search(r'متحقق|Verified', txt):
                    return mb.group(0)
                return '<span class="rail-verified">%s%s · %s</span>' % (tick, txt, date_txt)

            card = re.sub(r'<span class="rail-verified">(.*?)</span>(?=\s*</div>)', fix_badge, card, flags=re.S)
        if m.start() < pos:
            continue
        out.append(html[pos:m.start()])
        out.append(card)
        pos = m.end()
    out.append(html[pos:])
    return ''.join(out)

# قرار main ٢٩ ديسمبر ٢٠٢٦: كود لايفي وعبايات النجمة بيتعرض cm6o بحروف صغيرة في كل مكان
LOWERCASE_CODES = {'laafii': ('CM6O', 'cm6o'), 'alnjmah': ('CM6O', 'cm6o')}


def main():
    changed = 0
    for p in sorted(ROOT.rglob('*.html')):
        rel = p.relative_to(ROOT)
        if any(x in rel.parts for x in ('.git', 'node_modules', 'fonts')):
            continue
        s = p.read_text(encoding='utf-8')
        orig = s
        for a, b in TEXT_FIXES + MINISO_FIX + AGODA_FIX:
            s = s.replace(a, b)
        is_en = rel.parts[0] == 'en'
        stem = p.stem
        if stem in LOWERCASE_CODES:
            old_c, new_c = LOWERCASE_CODES[stem]
            s = s.replace(old_c, new_c)

        def repl(m):
            return '<span class="rail-verified">%s</span>' % fix_badge(m.group(1), is_en)

        s = re.sub(r'<span class="rail-verified">(.*?)</span>(?=\s*</div>)', repl, s, flags=re.S)
        by_slug, code_slug = load_verified()
        s = rewrite_cards(s, by_slug, code_slug, is_en)
        if s != orig:
            p.write_text(s, encoding='utf-8')
            changed += 1
    print('fix_card_text: %d ملف اتعدل' % changed)


if __name__ == '__main__':
    main()
