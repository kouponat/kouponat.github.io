#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""أرقام الصفحات بتتولد من البيانات نفسها، مش مكتوبة بالإيد.

- صفحة كل دولة: عدد المتاجر = عدد كروت المتاجر اللي في القايمة فعلاً.
- الرئيسية: عدد الأكواد = عدد كروت الأكواد اللي في القسم.
كل رقم بيتكتب في الوصف المرئي وفي وصف الميتا، والاتنين من نفس العدّ.
"""
import io
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]

AR_DIGITS = '٠١٢٣٤٥٦٧٨٩'


def to_ar(n):
    return ''.join(AR_DIGITS[int(d)] for d in str(n))


def set_number(html, value, word, lang):
    """يبدّل أول «رقم + كلمة» في نص الصفحة، وأول واحد في وصف الميتا."""
    num = to_ar(value) if lang == 'ar' else str(value)
    pat = re.compile(r'([٠-٩]+|\d+)(\s*)(%s)' % re.escape(word))
    hits = list(pat.finditer(html))
    if not hits:
        return html, None, None
    before = [m.group(0) for m in hits]
    html = pat.sub(lambda m: num + m.group(2) + m.group(3), html, count=1)
    # وصف الميتا: أول رقم في content
    meta = re.search(r'<meta name="description" content="([^"]*)"', html)
    if meta and pat.search(meta.group(1)):
        new = pat.sub(lambda m: num + m.group(2) + m.group(3), meta.group(1), count=1)
        html = html[:meta.start(1)] + new + html[meta.end(1):]
    return html, before[:1], num


def count_cards(html):
    return len(re.findall(r'class="rc-link"', html))


def count_code_cards(html):
    i = html.find('id="codes"')
    if i < 0:
        return None
    sec = html[i:]
    end = sec.find('</section>')
    if end > 0:
        sec = sec[:end]
    return len(re.findall(r'class="cc-code"', sec))


def main():
    report = []
    countries = ['sa', 'ae', 'egypt']
    for slug in countries:
        for f, lang, word in ((slug + '.html', 'ar', 'متجر'), ('en/' + slug + '.html', 'en', 'stores')):
            p = ROOT / f
            if not p.exists():
                continue
            html = p.read_text(encoding='utf-8')
            n = count_cards(html)
            if not n:
                continue
            new, before, after = set_number(html, n, word, lang)
            if new != html:
                p.write_text(new, encoding='utf-8')
            report.append((f, before, after, n))
    for f, lang, word in (('index.html', 'ar', 'كودًا'), ('en/index.html', 'en', 'codes')):
        p = ROOT / f
        if not p.exists():
            continue
        html = p.read_text(encoding='utf-8')
        n = count_code_cards(html)
        if not n:
            continue
        new, before, after = set_number(html, n, word, lang)
        if new != html:
            p.write_text(new, encoding='utf-8')
        report.append((f, before, after, n))
    for f, before, after, n in report:
        print('counts: %-18s %-14s -> %s (كروت: %d)' % (f, before, after, n))


if __name__ == '__main__':
    main()
