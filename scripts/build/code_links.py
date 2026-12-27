#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""لينك «أبلغ عن كود» + «سياسة التحقق» تحت كل كود، وتاريخ التحقق في JSON-LD.

المصدر: verification/VERIFICATION.md (تاريخ آخر تحقق ناجح للكود).
بيتنده من tools/publish.sh قبل البوابة، فكل صفحة جديدة بتاخدها تلقائي.
"""
import datetime
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://kouponat.pages.dev'
LEDGER = '/workspace/kouponat-internal/verification/VERIFICATION.md'
AR_D = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5,
          'يونيو': 6, 'يوليو': 7, 'أغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10,
          'نوفمبر': 11, 'ديسمبر': 12}


def parse_date(cell):
    s = cell.translate(AR_D)
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', s)
    if m:
        return '%s-%s-%s' % (m.group(1), m.group(2), m.group(3))
    m = re.search(r'(\d{1,2})\s+([\u0600-\u06FF]+)\s+(\d{4})', s)
    if m and m.group(2) in MONTHS:
        return '%04d-%02d-%02d' % (int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    return None


def ledger_dates():
    best = {}
    for line in open(LEDGER, encoding='utf-8'):
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 8:
            continue
        code = cells[1].replace('**', '').strip()
        if not re.fullmatch(r'[A-Za-z0-9]{2,20}', code):
            continue
        if not cells[6].replace('**', '').strip().startswith('ناجح'):
            continue
        d = parse_date(cells[2])
        if d and (code not in best or d > best[code]):
            best[code] = d
    return best


def links_html(lang, store, code, need_report, need_policy):
    parts = []
    if need_report:
        label = 'الكود مش شغال؟ أبلغنا' if lang == 'ar' else 'Code not working? Tell us'
        parts.append('<a href="%s/contact?store=%s&amp;code=%s">%s</a>'
                     % (SITE + ('/en' if lang == 'en' else ''), store, code, label))
    if need_policy:
        label = 'إزاي بنتحقق من الأكواد' if lang == 'ar' else 'How we verify codes'
        parts.append('<a href="%s%s">%s</a>'
                     % (SITE + ('/en' if lang == 'en' else ''), '/verification-policy', label))
    if not parts:
        return ''
    sep = ' &middot; ' if lang == 'ar' else ' &middot; '
    return ('<div class="wrap narrow"><p class="code-links">%s</p></div>\n'
            % sep.join(parts))


def add_jsonld_date(html, iso):
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
    if not m or '"dateVerified"' in m.group(1):
        return html, False
    try:
        data = json.loads(m.group(1))
    except Exception:
        return html, False
    done = False
    for node in data.get('@graph', []):
        if node.get('@type') in ('WebPage', 'Article'):
            node['dateVerified'] = iso
            done = True
    if not done:
        return html, False
    return (html[:m.start(1)] + json.dumps(data, ensure_ascii=False, indent=1) + html[m.end(1):]), True


def main():
    dates = ledger_dates()
    changed = []
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith('.html'):
            continue
        path = os.path.join(ROOT, name)
        html = open(path, encoding='utf-8').read()
        if 'class="phero phero-store"' not in html:
            continue
        codes = [c for c in re.findall(r'data-code="([^"]+)"', html) if c in dates]
        if not codes:
            continue
        code = codes[0]
        lang = 'ar'
        orig = html
        body = html.split('<footer')[0]
        need_report = 'أبلغ' not in body and 'Tell us' not in body
        need_policy = 'verification-policy' not in body
        block = links_html(lang, name[:-5], code, need_report, need_policy)
        if block:
            anchor = html.find('</div></section>')
            if anchor > 0:
                html = html[:anchor + len('</div></section>')] + '\n' + block + html[anchor + len('</div></section>'):]
        html, _ = add_jsonld_date(html, dates[code])
        if html != orig:
            open(path, 'w', encoding='utf-8').write(html)
            changed.append(name)
    print('code_links: %d pages updated' % len(changed))


if __name__ == '__main__':
    main()
