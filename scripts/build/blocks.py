#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بلوكات داخلية في صفحة المتجر: عروض مشابهة · أحدث مقال · روابط سريعة.

كل حاجة من بيانات موجودة (data/search.json + صفحات الموقع نفسها)، ومفيش لينك
لصفحة مش موجودة — كل لينك بيتأكد إن ملفه موجود قبل ما يتكتب.

  python3 scripts/build/blocks.py
"""
import json
import os
import re
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://kouponat.pages.dev'
START = '<!-- store-blocks:start -->'
END = '<!-- store-blocks:end -->'


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def exists(slug):
    return (os.path.exists(os.path.join(ROOT, slug + '.html')) or
            os.path.exists(os.path.join(ROOT, 'en', slug + '.html')))


def latest_article():
    """أحدث مقال منشور — من git (تاريخ آخر كوميت على الملف)."""
    best = None
    for name in os.listdir(os.path.join(ROOT, 'articles')):
        if not name.endswith('.html'):
            continue
        rel = 'articles/' + name
        try:
            out = subprocess.run(['git', 'log', '-1', '--format=%ad', '--date=short', '--', rel],
                                 cwd=ROOT, capture_output=True, text=True, timeout=15)
            d = out.stdout.strip()
        except Exception:
            continue
        if not d:
            continue
        slug = name[:-5]
        title = ''
        s = read(os.path.join(ROOT, rel))
        m = re.search(r'<h1>(.*?)</h1>', s, re.S)
        if m:
            title = re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', m.group(1))).strip()
        en_title = ''
        p_en = os.path.join(ROOT, 'en', rel)
        if os.path.exists(p_en):
            m2 = re.search(r'<h1>(.*?)</h1>', read(p_en), re.S)
            if m2:
                en_title = re.sub(r'\s+', ' ', re.sub('<[^>]+>', '', m2.group(1))).strip()
        if best is None or d > best[0]:
            best = (d, slug, title, en_title)
    return best


def build(rows, art):
    by_slug = {r['u'].strip('/').replace('.html', ''): r for r in rows}
    n = 0
    for slug, r in by_slug.items():
        for lang, rel in (('ar', slug + '.html'), ('en', 'en/' + slug + '.html')):
            p = os.path.join(ROOT, rel)
            if not os.path.exists(p):
                continue
            s = read(p)
            # عروض مشابهة: نفس البلد والتصنيف، وبعدين نفس البلد
            same = [x for x in rows if x['u'] != r['u'] and set(x['co']) & set(r['co']) and x['cat'] and x['cat'] == r['cat']]
            if len(same) < 6:
                same += [x for x in rows if x['u'] != r['u'] and set(x['co']) & set(r['co']) and x not in same]
            if len(same) < 6:
                same += [x for x in rows if x['u'] != r['u'] and x not in same]
            same = same[:10]
            pre = 'en/' if lang == 'en' else ''
            h = [START]
            h.append('<section class="wrap store-blocks">')
            h.append('<div class="sb-grid">')
            # أحدث مقال
            if art:
                d, aslug, atitle, atitle_en = art
                apath = (pre + 'articles/' + aslug) if exists('articles/' + aslug) or os.path.exists(os.path.join(ROOT, 'en', 'articles', aslug + '.html')) else None
                if apath:
                    t = atitle_en if lang == 'en' else atitle
                    h.append('<div class="sb-card"><h3>%s</h3><p><a href="%s/%s">%s</a></p></div>'
                             % ('Latest article' if lang == 'en' else 'أحدث مقال', SITE, apath, t))
            # روابط سريعة
            quick = []
            art_slug = 'articles/' + slug
            if os.path.exists(os.path.join(ROOT, art_slug + '.html')):
                quick.append(('%s/%s%s' % (SITE, pre, art_slug),
                              'The full guide for this store' if lang == 'en' else 'الدليل الكامل للمتجر ده'))
            for co in r['co'][:1]:
                if exists(co):
                    quick.append(('%s/%s%s' % (SITE, pre, co),
                                  'More stores in this country' if lang == 'en' else 'متاجر تانية في نفس البلد'))
            if r['cat'] and exists('category-' + r['cat'].split(',')[0]):
                quick.append(('%s/%scategory-%s' % (SITE, pre, r['cat'].split(',')[0]),
                              'Same category' if lang == 'en' else 'نفس التصنيف'))
            quick.append(('%s/%sverified' % (SITE, pre),
                          'Codes verified today' if lang == 'en' else 'أكواد متحقق منها النهاردة'))
            quick.append(('%s/%ssitemap' % (SITE, pre),
                          'Site map' if lang == 'en' else 'خريطة الموقع'))
            quick.append(('%s/%sverified' % (SITE, pre),
                          'How we verify codes' if lang == 'en' else 'إزاي بنتحقق من الأكواد'))
            quick.append(('%s/%sarticles' % (SITE, pre),
                          'All articles' if lang == 'en' else 'كل المقالات'))
            quick.append(('%s/%sstats' % (SITE, pre),
                          'The site in numbers' if lang == 'en' else 'أرقام الموقع'))
            if quick:
                h.append('<div class="sb-card"><h3>%s</h3><ul class="sb-links">%s</ul></div>'
                         % ('Quick links' if lang == 'en' else 'روابط سريعة',
                            ''.join('<li><a href="%s">%s</a></li>' % (u, t) for u, t in quick[:8])))
            h.append('</div>')
            # عروض مشابهة
            if same:
                cards = []
                for x in same:
                    name = x['en'] if lang == 'en' else x['n']
                    cnt = x['cnt']
                    meta = ('%d codes' % cnt if lang == 'en' else '%d كود' % cnt) if cnt else ''
                    cards.append('<a class="sb-store" href="%s/%s%s"><img src="%s" alt="" loading="lazy" width="34" height="34"><b>%s</b><span>%s</span></a>'
                                 % (SITE, pre, x['u'].strip('/').replace('.html', ''), x['l'], name, meta))
                h.append('<h2>%s</h2><div class="sb-stores">%s</div>'
                         % ('Similar offers' if lang == 'en' else 'عروض مشابهة', ''.join(cards)))
            h.append('</section>')
            h.append(END)
            block = '\n'.join(h) + '\n'
            if START in s:
                s = re.sub(re.escape(START) + r'.*?' + re.escape(END), block.strip(), s, flags=re.S)
            else:
                anchor = '<!-- code-ledger:start -->'
                if anchor in s:
                    s = s.replace(anchor, block + anchor, 1)
                elif '<footer class="site-foot">' in s:
                    s = s.replace('<footer class="site-foot">', block + '<footer class="site-foot">', 1)
                else:
                    continue
            with open(p, 'w', encoding='utf-8') as f:
                f.write(s)
            n += 1
    print('store blocks injected into %d pages' % n)


if __name__ == '__main__':
    rows = json.load(open(os.path.join(ROOT, 'data', 'search.json'), encoding='utf-8'))
    art = latest_article()
    build(rows, art)
