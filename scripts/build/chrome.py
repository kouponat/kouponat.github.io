#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مكوّن هيكل الموقع — Site chrome component
=========================================
شريط التصنيفات (cat-bar-fw) + شريط الدول (country-filter) + قسم المقالات:
تلات بلوكات بتتولّد من الصفحة الرئيسية نفسها (index.html / en/index.html) عشان
تفضل متطابقة معاها أول ما تتغير، وبتتحقن في كل صفحة HTML على الموقع.

القاعدة (من محمد، ٢٧ ديسمبر ٢٠٢٦): أي صفحة على الموقع لازم تلبس نفس هيكل
الموقع — الهيدر، شريط التصنيفات بالعدادات، شريط الدول بالأعلام، قسم المقالات.
البوابة (tools/prepublish_check.py، الفحص ١٤) بتفشل أي صفحة ناقصة.

الاستخدام:
  python3 scripts/build/chrome.py            # يطبّق على كل صفحات الموقع
  python3 scripts/build/chrome.py --check    # يعرض الناقص من غير ما يكتب

وظيفة chrome_blocks(lang) بتستدعيها سكريبتات البناء (scripts/occasions/build.py)
عشان الصفحات الجديدة تاخد نفس المكوّن تلقائيًا.
"""
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://kouponat.pages.dev'

BAR_START = '<!-- site-chrome:start -->'
BAR_END = '<!-- site-chrome:end -->'
ART_START = '<!-- site-articles:start -->'
ART_END = '<!-- site-articles:end -->'

# بلد → صفحة البلد (الشريط بيوصّل للصفحة على أي صفحة مش الرئيسية، ويفلتر
# المتاجر على الرئيسية نفسها)
COUNTRY = {'all': '/', 'kw': '/kuwait', 'qa': '/qatar',
           'bh': '/bahrain', 'om': '/oman', 'eg': '/egypt'}

SKIP = ('google', '_')


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def extract_block(html, start_re):
    """أول عنصر يطابق start_re بمطابقة الوسوم المتداخلة."""
    m = re.search(start_re, html)
    if not m:
        return ''
    tag = m.group(1)
    depth = 0
    for t in re.finditer(r'<(/?)%s\b[^>]*?(/?)>' % tag, html[m.start():]):
        if t.group(2) == '/':
            continue
        depth += -1 if t.group(1) == '/' else 1
        if depth == 0:
            return html[m.start():m.start() + t.end()]
    return ''


def _pack(page_html):
    cat = extract_block(page_html, r'<(nav)\b[^>]*class="cat-bar-fw"[^>]*>')
    i = page_html.find('country-filter')
    cf = ''
    if i > 0:
        j = page_html.rfind('<div class="wrap">', 0, i)
        if j > 0:
            cf = extract_block(page_html[j:], r'<(div)\b[^>]*class="wrap"[^>]*>')
    art = extract_block(page_html, r'<(section)\b[^>]*class="wrap articles-block"[^>]*>')
    return cat, cf, art


def chrome_blocks(lang='ar'):
    """(شريط التصنيفات، شريط الدول، قسم المقالات) لغةً بلغة."""
    src = 'en/index.html' if lang == 'en' else 'index.html'
    return _pack(read(src))


def linkify_countries(cf, lang='ar'):
    """الشريط على أي صفحة مش الرئيسية بيودّي لصفحة البلد بدل ما يفلتر — زر
    مش بيعمل حاجة على صفحة مفيهاش كروت متاجر أسوأ من مفيش زر."""
    prefix = '/en' if lang == 'en' else ''
    cf = cf.replace(' cf-btn is-on', ' cf-btn')

    def rep(m):
        attrs, inner = m.group(1), m.group(2)
        c = re.search(r'data-c="([a-z]+)"', attrs)
        if not c:
            return m.group(0)
        code = c.group(1)
        href = COUNTRY.get(code)
        if href is None:
            return m.group(0)
        path = prefix + href if href != '/' else (prefix + '/' if prefix else '/')
        rel = path.strip('/') + '.html' if path.strip('/') else 'index.html'
        if not os.path.exists(os.path.join(ROOT, rel)):
            return m.group(0)
        return '<a class="cf-btn" href="%s%s">%s</a>' % (SITE, path, inner)

    return re.sub(r'<button([^>]*data-c="[a-z]+"[^>]*)>(.*?)</button>', rep, cf, flags=re.S)


LINKS_STRIP = {
    'ar': ('<div class="wrap"><p class="chrome-links">'
           '<a href="https://kouponat.pages.dev/verified">أكواد متحقق منها النهاردة</a>'
           '<a href="https://kouponat.pages.dev/articles/first-order">كود أول طلب: ليه بيدي أكتر</a>'
           '</p></div>'),
    'en': ('<div class="wrap"><p class="chrome-links">'
           '<a href="https://kouponat.pages.dev/en/verified">Codes verified today</a>'
           '<a href="https://kouponat.pages.dev/en/articles/first-order">First-order codes: why they give more</a>'
           '</p></div>'),
}



# ٢٩ ديسمبر ٢٠٢٦ — كيان الموقع نفسه: Organization + WebSite + sameAs.
# جوجل محتاج يعرف إن الموقع كيان واحد مرتبط بحساباته، مش صفحات متفرقة.
# (طلب main من مواصفات الموافير — البند ٤.)
SITE_LD = {
    'ar': (
        '<script type="application/ld+json">{"@context":"https://schema.org","@graph":['
        '{"@type":"Organization","@id":"https://kouponat.pages.dev/#org",'
        '"name":"الكود الصح","url":"https://kouponat.pages.dev/",'
        '"logo":"https://kouponat.pages.dev/img/favicon-180.png",'
        '"sameAs":["https://www.youtube.com/@couponatalkhaleej",'
        '"https://www.tiktok.com/@lqatat_khasm",'
        '"https://www.instagram.com/couponatalkhaleej"]},'
        '{"@type":"WebSite","@id":"https://kouponat.pages.dev/#site",'
        '"url":"https://kouponat.pages.dev/","name":"الكود الصح",'
        '"inLanguage":"ar","publisher":{"@id":"https://kouponat.pages.dev/#org"},'
        '"potentialAction":{"@type":"SearchAction",'
        '"target":"https://kouponat.pages.dev/search?q={search_term_string}",'
        '"query-input":"required name=search_term_string"}}]}</script>'
    ),
    'en': (
        '<script type="application/ld+json">{"@context":"https://schema.org","@graph":['
        '{"@type":"Organization","@id":"https://kouponat.pages.dev/#org",'
        '"name":"Al-Koud Al-Sahih","url":"https://kouponat.pages.dev/en/",'
        '"logo":"https://kouponat.pages.dev/img/favicon-180.png",'
        '"sameAs":["https://www.youtube.com/@couponatalkhaleej",'
        '"https://www.tiktok.com/@lqatat_khasm",'
        '"https://www.instagram.com/couponatalkhaleej"]},'
        '{"@type":"WebSite","@id":"https://kouponat.pages.dev/#site",'
        '"url":"https://kouponat.pages.dev/en/","name":"Al-Koud Al-Sahih",'
        '"inLanguage":"en","publisher":{"@id":"https://kouponat.pages.dev/#org"},'
        '"potentialAction":{"@type":"SearchAction",'
        '"target":"https://kouponat.pages.dev/en/search?q={search_term_string}",'
        '"query-input":"required name=search_term_string"}}]}</script>'
    ),
}


def bar_html(lang='ar', link_countries=True):
    cat, cf, _ = chrome_blocks(lang)
    if link_countries:
        cf = linkify_countries(cf, lang)
    return BAR_START + '\n' + SITE_LD.get(lang, SITE_LD['ar']) + '\n' + cat + '\n' + cf + '\n' + LINKS_STRIP[lang] + '\n' + BAR_END


def articles_html(lang='ar', compact=False):
    """قسم المقالات. على صفحات الدول (data-country) بيتحط بدون ملخصات المقالات:
    الملخصات فيها أرقام بعملات بلاد تانية (درهم على صفحة سعودية)، وقاعدة العملة
    بتاعة البوابة بتمنع ده — فالصفحة بتعرض العناوين بس، والعنوان مالوش عملة."""
    _, _, art = chrome_blocks(lang)
    if compact:
        # ١) شيل ملخصات المقالات (فيها أرقام بعملات)
        art = re.sub(r'<p>.*?</p>', '', art, flags=re.S)
        # ٢) وشيل أي كارت عنوانه فيه عملة (زي «capped at 10 SAR») — صفحة قطر
        #    مش مكانها ريال سعودي
        money = ('SAR', 'AED', 'EGP', 'KWD', 'BHD', 'OMR', 'QAR',
                 'درهم', 'ريال', 'دينار', 'جنيه', 'ر.س', 'د.إ')
        cards = re.findall(r'<a class="art-card".*?</a>', art, re.S)
        keep = [c for c in cards if not any(m in c for m in money)]
        if cards:
            grid = '<div class="art-grid">' + ''.join(keep) + '</div>'
            art = re.sub(r'<div class="art-grid">.*?</div>', lambda m: grid, art, count=1, flags=re.S)
    return ART_START + '\n' + art + '\n' + ART_END


def _put_after_header(html, block):
    if BAR_START in html:
        return re.sub(re.escape(BAR_START) + r'.*?' + re.escape(BAR_END),
                      lambda m: block, html, count=1, flags=re.S)
    m = re.search(r'</header>', html, re.I)
    if m:
        return html[:m.end()] + '\n' + block + html[m.end():]
    m = re.search(r'<body\b[^>]*>', html, re.I)
    if m:
        return html[:m.end()] + '\n' + block + html[m.end():]
    return html


def _put_before_footer(html, block):
    if ART_START in html:
        return re.sub(re.escape(ART_START) + r'.*?' + re.escape(ART_END),
                      lambda m: block, html, count=1, flags=re.S)
    m = re.search(r'<footer\b', html, re.I)
    if m:
        return html[:m.start()] + block + '\n' + html[m.start():]
    m = re.search(r'</body>', html, re.I)
    if m:
        return html[:m.start()] + block + '\n' + html[m.start():]
    return html


SRC_PARAM = """<script id="src-param">
(function () {
  var src = new URLSearchParams(location.search).get('src');
  if (src !== 'yt' && src !== 'tt') return;   // anything else (or no src) stays site
  var from = 'aff_sub=site-';
  var to   = 'aff_sub=' + src + '-';
  var attrs = ['href', 'data-open', 'data-href'];
  document.querySelectorAll('a[href*="aff_sub=site-"], [data-open*="aff_sub=site-"], [data-href*="aff_sub=site-"]').forEach(function (el) {
    attrs.forEach(function (attr) {
      var v = el.getAttribute(attr);
      if (v && v.indexOf(from) !== -1) el.setAttribute(attr, v.split(from).join(to));
    });
  });
})();
</script>
"""


def apply_page(rel, write=True):
    """يحقن المكوّن في صفحة واحدة. يرجّع True لو اتغيّرت."""
    html = read(rel)
    lang = 'en' if rel.startswith('en/') or rel.startswith('en\\') else 'ar'
    new = _put_after_header(html, bar_html(lang))
    compact = 'data-country=' in html
    # الرئيسية بقى فيها قسم مقالات فوق المتاجر (home_articles.py)، فمش محتاجة
    # تكرار القسم تاني قبل الفوتر.
    if rel not in ('index.html', 'en/index.html', 'index.html'):
        new = _put_before_footer(new, articles_html(lang, compact))
    if 'id="src-param"' in new:
        # تحديث النسخة القديمة من البلوك لو موجودة
        new = re.sub(r'<script id="src-param">.*?</script>\n?', SRC_PARAM, new, flags=re.S)
    else:
        # ?src=yt / ?src=tt بيغيّر aff_sub في اللينكات (وكيل النشر)
        m2 = re.search(r'</body>', new, re.I)
        new = (new[:m2.start()] + SRC_PARAM + new[m2.start():]) if m2 else new + SRC_PARAM
    if 'app.js' not in new:
        # الشرائط محتاجة app.js (فلتر البلد، العدادات، السلايدر)
        m = re.search(r'</body>', new, re.I)
        tag = '<script src="/app.js?v=f93ec5d8" defer></script>\n'
        new = (new[:m.start()] + tag + new[m.start():]) if m else new + tag
    if new == html:
        return False
    if write:
        with open(os.path.join(ROOT, rel), 'w', encoding='utf-8') as f:
            f.write(new)
    return True


def targets():
    out = []
    for dirpath, _, names in os.walk(ROOT):
        if '/.git' in dirpath or dirpath.endswith('/.git'):
            continue
        for n in sorted(names):
            if not n.endswith('.html'):
                continue
            if n.startswith(SKIP):
                continue
            rel = os.path.relpath(os.path.join(dirpath, n), ROOT).replace(os.sep, '/')
            if rel in ('index.html', 'en/index.html'):
                continue  # المصدر نفسه
            out.append(rel)
    return sorted(out)


def main():
    check = '--check' in sys.argv
    rels = targets()
    missing = []
    changed = 0
    for rel in rels:
        html = read(rel)
        ok = ('cat-bar-fw' in html and 'country-filter' in html
              and '/articles' in html)
        if not ok:
            missing.append(rel)
        if not check and apply_page(rel):
            changed += 1
    print('صفحات: %d · ناقصة قبل: %d · اتعدلت: %d' % (len(rels), len(missing), changed))
    if check and missing:
        for r in missing[:20]:
            print('  -', r)
    return 0


if __name__ == '__main__':
    sys.exit(main())
