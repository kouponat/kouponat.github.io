#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سطر «كوبونات حسب الدولة» في الفوتر: قائمة واحدة موحّدة على كل الصفحات.

كان بيختلف من صفحة لصفحة: صفحة فيها ٧ دول، وصفحة ٥ و«مصر» نص مش لينك،
وصفحة ٣ دول وبفاصل فاضي. ده بيوحّدهم كلهم على ٧ دول بلينكات، عربي وإنجليزي.
"""
import os, re, io

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://kouponat.pages.dev'

AR = ('<div class="row">كوبونات حسب الدولة: '
      + ' · '.join('<a href="%s/%s">%s</a>' % (SITE, s, n) for s, n in
                   (('sa', 'السعودية'), ('ae', 'الإمارات'), ('kuwait', 'الكويت'),
                    ('qatar', 'قطر'), ('bahrain', 'البحرين'), ('oman', 'عمان'), ('egypt', 'مصر')))
      + '</div>')
EN = ('<div class="row">Coupons by country: '
      + ' &middot; '.join('<a href="%s/en/%s">%s</a>' % (SITE, s, n) for s, n in
                          (('sa', 'Saudi Arabia'), ('ae', 'UAE'), ('kuwait', 'Kuwait'),
                           ('qatar', 'Qatar'), ('bahrain', 'Bahrain'), ('oman', 'Oman'), ('egypt', 'Egypt')))
      + '</div>')

AR_RE = re.compile(r'<div class="row">\s*كوبونات حسب الدولة:.*?</div>', re.S)
EN_RE = re.compile(r'<div class="row">\s*Coupons by country:.*?</div>', re.S)


def main():
    n = 0
    for dirpath, _, names in os.walk(ROOT):
        if '/.git' in dirpath or dirpath.endswith('/.git'):
            continue
        for name in sorted(names):
            if not name.endswith('.html'):
                continue
            p = os.path.join(dirpath, name)
            s = io.open(p, encoding='utf-8').read()
            new = AR_RE.sub(AR, s)
            new = EN_RE.sub(EN, new)
            if new != s:
                io.open(p, 'w', encoding='utf-8').write(new)
                n += 1
    print('footer countries unified in %d pages' % n)


if __name__ == '__main__':
    main()
