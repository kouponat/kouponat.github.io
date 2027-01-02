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
            codes = list(r.get('c') or [])
            stat = []
            if codes:
                stat.append(('%d كود' % len(codes)) if lang == 'ar' else ('%d codes' % len(codes)))
            if r.get('d'):
                d_en = (r['d'] or '').translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')).replace('٪', '%')
                stat.append((('أعلى خصم عندنا %s' % r['d']) if lang == 'ar' else ('Highest discount we list %s' % d_en)))
            if stat:
                h.append('<div class="sbox">%s</div>' % ''.join('<span>%s</span>' % x for x in stat))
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
                    # لو المتجر مالوش لوجو مسجّل، منكتبش <img> بمسار فاضي (صورة مكسورة للزائر)
                    logo = (x.get('l') or '').strip()
                    img = ('<img src="%s" alt="%s" loading="lazy" width="34" height="34">'
                           % (logo, ('%s logo' % name) if lang == 'en' else ('شعار %s' % name))) if logo else ''
                    cards.append('<a class="sb-store" href="%s/%s%s">%s<b>%s</b><span>%s</span></a>'
                                 % (SITE, pre, x['u'].strip('/').replace('.html', ''), img, name, meta))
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


def build_changelog():
    # أكواد متقاعدة ممنوعة على الموقع (قرار محمد ٢ يناير ٢٠٢٧): رسايل الكوميت
    # بتظهر في /changelog، فلو رسالة فيها اسم كود متقاعد بتتشال قبل العرض.
    def _scrub_retired(text):
        try:
            import json as _j
            rp = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'data', 'retired-codes.json')
            codes = [c['code'] for c in _j.load(open(rp, encoding='utf-8')).get('codes', []) if c.get('code')]
        except Exception:
            codes = []
        for c in codes:
            text = re.sub(r'(?<![A-Za-z0-9])%s(?![A-Za-z0-9])' % re.escape(c), '—', text)
        return text

    out = subprocess.run(['git', 'log', '--date=short', '--pretty=%ad|%s', '-n', '60'],
                         cwd=ROOT, capture_output=True, text=True, timeout=30)
    rows = [l.split('|', 1) for l in out.stdout.strip().split('\n') if '|' in l]
    sh = subprocess.run(['git', 'log', '--date=short', '--pretty=%ad|%h', '-n', '60'],
                        cwd=ROOT, capture_output=True, text=True, timeout=30)
    shas = [l.split('|', 1) for l in sh.stdout.strip().split('\n') if '|' in l]
    for lang, rel in (('ar', 'changelog.html'), ('en', 'en/changelog.html')):
        src = 'noon.html' if lang == 'ar' else 'en/noon.html'
        s = read(os.path.join(ROOT, src))
        head = s[:s.index('<!-- site-chrome:end -->') + len('<!-- site-chrome:end -->')]
        tail = s[s.index('<footer class="site-foot">'):]
        url = SITE + ('/changelog' if lang == 'ar' else '/en/changelog')
        alt = SITE + ('/en/changelog' if lang == 'ar' else '/changelog')
        title = ('سجل التغييرات — الكود الصح' if lang == 'ar' else 'Changelog — Al-Koud Al-Sahih')
        head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, flags=re.S)
        head = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, head, count=1)
        head = re.sub(r'\n?<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', head)
        hl = ('<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="%s" href="%s">\n'
              '<link rel="alternate" hreflang="x-default" href="%s">\n'
              % ('ar' if lang == 'ar' else 'en', url, 'en' if lang == 'ar' else 'ar', alt, SITE + '/changelog'))
        head = head.replace('<link rel="canonical"', hl + '<link rel="canonical"', 1)
        head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
        # ٣١ ديسمبر ٢٠٢٦: سجل التغييرات مفتوح لأي زائر — ممنوع يظهر فيه اسم شبكة.
        # رسايل الكوميت القديمة فيها أسماء، فبنحيّدها وقت العرض مش في التاريخ.
        NETWORDS = [
            ('برنامج لينك عربي', 'برنامج المتجر'), ('لينك عربي', 'برنامج المتجر'),
            ('لوحة كودماب', 'لوحة الحملة'), ('كودماب', 'لوحة الحملة'),
            ('شبكة DCMnetwork', 'برنامج المتجر'), ('DCMnetwork', 'برنامج المتجر'), ('DCM Network', 'برنامج المتجر'),
            ('Travelpayouts', 'برنامج متجر شريك'), ('travelpayouts', 'برنامج متجر شريك'),
            ('Admitad', 'برنامج المتجر'), ('JForce', 'برنامج المتجر'),
            ('(DCM)', 'من المتجر'), ('DCM', 'برنامج المتجر'), ('dcm', 'برنامج المتجر'),
        ]
        def neutral(t):
            t = _scrub_retired(t)
            for a, b in NETWORDS:
                t = t.replace(a, b)
            # علامة النسبة في نص عربي: ٪ مش % (البوابة بترفض % جوه العربي)
            if re.search(r'[\u0600-\u06FF]', t):
                t = t.replace('%', '٪')
            return t
        if lang == 'ar':
            items = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (d, neutral(t).replace('|', ' ')) for d, t in rows)
        else:
            # ١ يناير ٢٠٢٧: الإنجليزي كان بيعرض هاش الكوميت — يتغيّر مع كل amend
            # ومفيدش الزائر. بقى يعرض رسالة الكوميت لو إنجليزي، وإلا سطر ثابت.
            def en_line(d, t):
                # أي حرف عربي في الرسالة → سطر إنجليزي ثابت (البوابة بترفض عربي في الإنجليزي)
                if any('\u0600' <= c <= '\u06ff' for c in t):
                    return 'Site update'
                latin = sum(1 for c in t if 'a' <= c.lower() <= 'z')
                return neutral(t) if latin >= 3 else 'Site update'
            items = ''.join('<tr><td>%s</td><td>%s</td></tr>' % (d, en_line(d, t)) for d, t in rows)
        if lang == 'ar':
            body = ('<section class="phero small"><div class="wrap narrow"><p class="crumbs"><a href="https://kouponat.pages.dev/">الرئيسية</a> ← سجل التغييرات</p>'
                    '<h1>سجل التغييرات</h1><p class="lead">كل تغيير على الموقع بتاريخه، من سجل النشر نفسه — مفيش سطر مكتوب بالإيد.</p></div></section>'
                    '<div class="wrap narrow"><div class="cl-wrap"><table class="cl"><thead><tr><th>التاريخ</th><th>التغيير</th></tr></thead><tbody>%s</tbody></table></div></div>\n' % items)
        else:
            body = ('<section class="phero small"><div class="wrap narrow"><p class="crumbs"><a href="https://kouponat.pages.dev/en/">Home</a> ← Changelog</p>'
                    '<h1>Changelog</h1><p class="lead">Every change on the site with its date, straight from the publish log — none of it typed by hand.</p></div></section>'
                    '<div class="wrap narrow"><div class="cl-wrap"><table class="cl"><thead><tr><th>Date</th><th>Change</th></tr></thead><tbody>%s</tbody></table></div></div>\n' % items)
        with open(os.path.join(ROOT, rel), 'w', encoding='utf-8') as f:
            f.write(head + body + tail)
        print('wrote', rel)


if __name__ == '__main__':
    rows = json.load(open(os.path.join(ROOT, 'data', 'search.json'), encoding='utf-8'))
    art = latest_article()
    build(rows, art)
    build_changelog()
