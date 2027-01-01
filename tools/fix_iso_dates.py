#!/usr/bin/env python3
"""يحوّل التواريخ ISO الظاهرة للنص العربي/الإنجليزي لصيغة مفهومة.

(دفعة تدقيق ١ يناير ٢٠٢٧: «٢٠٢٧-٠١-٠١» و«2026-12-31» في ٢٦٠ صفحة.)
مش بيلمس datetime ولا JSON-LD ولا الـattributes — النص الظاهر بس.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو', 'يوليو', 'أغسطس',
             'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']
EN_MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
             'September', 'October', 'November', 'December']
AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
ISO = re.compile(r'(?<![0-9\-])(20\d\d)-(\d\d)-(\d\d)(?![0-9\-])')
ISO_AR = re.compile(r'(?<![٠-٩\-])([٢][٠-٩]{3})-([٠-٩]{2})-([٠-٩]{2})(?![٠-٩\-])')
AR2EN = {ord(a): str(i) for i, a in enumerate('٠١٢٣٤٥٦٧٨٩')}
PROTECT = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<[^>]*>)', re.S | re.I)


def arabic_num(n):
    return str(n).translate(AR_DIGITS)


def convert(text, lang):
    def rep(m):
        y, mo, d = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            return m.group(0)
        if lang == 'ar':
            return '%s %s %s' % (arabic_num(d), AR_MONTHS[mo - 1], arabic_num(y))
        return '%s %s %s' % (d, EN_MONTHS[mo - 1], y)
    text = ISO.sub(rep, text)
    def rep_ar(m):
        y, mo, d = (int(m.group(i).translate(AR2EN)) for i in (1, 2, 3))
        if not (1 <= mo <= 12 and 1 <= d <= 31):
            return m.group(0)
        return '%s %s %s' % (arabic_num(d), AR_MONTHS[mo - 1], arabic_num(y))
    return ISO_AR.sub(rep_ar, text)


changed = 0
for base, dirs, names in os.walk(ROOT):
    if '/.git' in base or 'node_modules' in base:
        continue
    for n in names:
        if not n.endswith('.html'):
            continue
        full = os.path.join(base, n)
        rel = os.path.relpath(full, ROOT).replace(os.sep, '/')
        lang = 'en' if rel.startswith('en/') else 'ar'
        s = open(full, encoding='utf-8').read()
        parts = PROTECT.split(s)
        out = []
        for i, part in enumerate(parts):
            if i % 2 == 1:  # علامة أو سكربت — زي ما هو
                out.append(part)
            else:
                out.append(convert(part, lang))
        new = ''.join(out)
        if new != s:
            open(full, 'w', encoding='utf-8').write(new)
            changed += 1
print('iso dates: %d pages' % changed)
