#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بحث الموقع: /data/search.json + /search.html + /en/search.html

المصدر الوحيد: صفحات المتاجر نفسها (مفيش قايمة مكتوبة بالإيد)، فالبحث ما يفرقش
عن الموقع. بيتنده من tools/publish.sh قبل الفحص.

  python3 scripts/build/search.py
"""
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://kouponat.pages.dev'
OUT = os.path.join(ROOT, 'data', 'search.json')

COUNTRIES = {'sa': 'السعودية', 'ae': 'الإمارات', 'kuwait': 'الكويت',
             'qatar': 'قطر', 'bahrain': 'البحرين', 'oman': 'عمان', 'egypt': 'مصر'}


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def store_slugs():
    out = []
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith('.html'):
            continue
        p = os.path.join(ROOT, name)
        try:
            s = read(p)
        except Exception:
            continue
        if 'class="phero phero-store"' in s:
            out.append(name[:-5])
    return out


def name_ar(slug, s):
    m = re.search(r'<h1>(.*?)</h1>', s, re.S)
    if not m:
        return slug
    t = re.sub('<[^>]+>', ' ', m.group(1))
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.sub(r'^كود\s+خصم\s+', '', t)
    t = re.split(r'\s+[A-Za-z0-9]{3,}\s|لعام|٢٠٢٧|2027', t)[0]
    return t.strip() or slug


def name_en(slug, s):
    m = re.search(r'<h1>(.*?)</h1>', s, re.S)
    if not m:
        return slug
    t = re.sub('<[^>]+>', ' ', m.group(1))
    t = re.sub(r'\s+', ' ', t).strip()
    t = re.split(r'\s+code\s+|\s+codes\s+', t, flags=re.I)[0]
    return t.strip() or slug


def main():
    slugs = store_slugs()
    # البلدان والتصنيفات: من صفحات البلد/التصنيف نفسها — مش تخمين
    co_map, cat_map = {}, {}
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith('.html'):
            continue
        key = name[:-5]
        if key in COUNTRIES:
            s = read(os.path.join(ROOT, name))
            for slug in slugs:
                if re.search(r'href="https://kouponat\.pages\.dev/%s"' % re.escape(slug), s):
                    co_map.setdefault(slug, []).append(key)
        elif key.startswith('category-'):
            s = read(os.path.join(ROOT, name))
            for slug in slugs:
                if re.search(r'href="https://kouponat\.pages\.dev/%s"' % re.escape(slug), s):
                    cat_map.setdefault(slug, []).append(key.replace('category-', ''))

    rows = []
    for slug in slugs:
        ar = read(os.path.join(ROOT, slug + '.html'))
        en_path = os.path.join(ROOT, 'en', slug + '.html')
        en = read(en_path) if os.path.exists(en_path) else ''
        codes = sorted(set(re.findall(r'data-code="([^"]+)"', ar)) |
                       set(re.findall(r'data-code="([^"]+)"', en)))
        logo = re.search(r'<span class="logo-chip[^"]*"><img src="([^"]+)"[^>]*alt="([^"]*)"', ar)
        pct = re.search(r'class="pct">([^<]+)<', ar)
        def clean_name(t):
            t = t.replace('&amp;', '&').strip()
            t = re.sub(r'^شعار\s+', '', t)
            t = re.sub(r'\s+logo$', '', t, flags=re.I)
            t = re.split(r'\s*[:：|]\s*|\s+[A-Z0-9]{4,}\b|\s+—\s+', t)[0]
            return t.strip()
        n_ar = clean_name(logo.group(2)) if logo and logo.group(2) else name_ar(slug, ar)
        logo_en = re.search(r'<span class="logo-chip[^"]*"><img src="([^"]+)"[^>]*alt="([^"]*)"', en) if en else None
        n_en = clean_name(logo_en.group(2)) if logo_en and logo_en.group(2) else (name_en(slug, en) if en else slug)
        def final(t):
            t = re.split(r'\s*[:：|]\s*|\s+[A-Z0-9]{4,}\b|\s+—\s+|\s+لعام', t)[0]
            return re.sub(r'\s+', ' ', t).strip()
        n_ar, n_en = final(n_ar), final(n_en)
        rows.append({
            'n': n_ar,
            'en': n_en,
            'u': '/%s.html' % slug,
            'c': codes,
            'd': pct.group(1).strip() if pct else '',
            'co': co_map.get(slug, []),
            'cat': ','.join(sorted(cat_map.get(slug, []))),
            'cnt': len(codes),
            'l': logo.group(1) if logo else '',
        })

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', encoding='utf-8') as f:
        json.dump(rows, f, ensure_ascii=False, separators=(',', ':'))
    print('search.json: %d stores, %d bytes' % (len(rows), os.path.getsize(OUT)))
    return rows


PAGE_AR = """
<section class="phero small"><div class="wrap narrow">
  <p class="crumbs"><a href="https://kouponat.pages.dev/">الرئيسية</a> ← بحث</p>
  <h1>ابحث عن متجر أو كود</h1>
  <p class="lead">اكتب اسم المتجر بالعربي أو الإنجليزي، أو الكود نفسه. النتايج بتيجي من نفس بيانات صفحات المتاجر، من غير أي حاجة مكتوبة لوحدها.</p>
</div></section>
<div class="wrap narrow">
  <p class="sr-line">بتدور على: <b id="sr-q"></b></p>
  <div id="sr-list" class="sr-list"></div>
  <p class="sr-help">مفيش حاجة ظاهرة؟ <a href="https://kouponat.pages.dev/articles">دليل المقالات</a> فيه شرح كل كود، و<a href="https://kouponat.pages.dev/verified">صفحة الأكواد المتحقق منها</a> فيها اللي اتجرّب في سلة حقيقية.</p>
</div>
"""

PAGE_EN = """
<section class="phero small"><div class="wrap narrow">
  <p class="crumbs"><a href="https://kouponat.pages.dev/en/">Home</a> ← Search</p>
  <h1>Search for a store or a code</h1>
  <p class="lead">Type the store name in Arabic or English, or the code itself. Results come from the same data the store pages are built from, nothing written separately.</p>
</div></section>
<div class="wrap narrow">
  <p class="sr-line">Looking for: <b id="sr-q"></b></p>
  <div id="sr-list" class="sr-list"></div>
  <p class="sr-help">Nothing showing? The <a href="https://kouponat.pages.dev/en/articles">articles guide</a> explains every code, and the <a href="https://kouponat.pages.dev/en/verified">verified codes page</a> lists the ones tested in a real cart.</p>
</div>
"""


def build_page(lang, rows):
    src = 'noon.html' if lang == 'ar' else 'en/noon.html'
    s = read(os.path.join(ROOT, src))
    head_end = s.index('<!-- site-chrome:end -->') + len('<!-- site-chrome:end -->')
    foot = s.index('<footer class="site-foot">')
    head = s[:head_end]
    tail = s[foot:]
    url = SITE + ('/search' if lang == 'ar' else '/en/search')
    alt = SITE + ('/en/search' if lang == 'ar' else '/search')
    title = 'ابحث عن متجر أو كود — الكود الصح' if lang == 'ar' else 'Search for a store or a code — Al-Koud Al-Sahih'
    desc = ('ابحث في متاجر الكود الصح بالأسماء العربية والإنجليزية أو بالكود نفسه.'
            if lang == 'ar' else
            'Search the Al-Koud Al-Sahih stores by Arabic or English name, or by the code itself.')
    head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, flags=re.S)
    head = re.sub(r'<meta name="description" content="[^"]*">',
                  '<meta name="description" content="%s">' % desc, head, count=1)
    head = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, head, count=1)
    head = re.sub(r'\n?<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', head)
    hl = ('<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="%s" href="%s">\n'
          '<link rel="alternate" hreflang="x-default" href="https://kouponat.pages.dev/search">\n'
          % ('ar' if lang == 'ar' else 'en', url, 'en' if lang == 'ar' else 'ar', alt))
    head = head.replace('<link rel="canonical"', hl + '<link rel="canonical"', 1)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc,
         "inLanguage": lang},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية" if lang == 'ar' else "Home",
             "item": SITE + ('/' if lang == 'ar' else '/en/')},
            {"@type": "ListItem", "position": 2, "name": "بحث" if lang == 'ar' else "Search", "item": url}]}]}
    head = head.replace('</head>', '<script type="application/ld+json">%s</script>\n</head>'
                        % json.dumps(ld, ensure_ascii=False))
    body = PAGE_AR if lang == 'ar' else PAGE_EN
    out = head + body + tail
    path = os.path.join(ROOT, 'search.html' if lang == 'ar' else 'en/search.html')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out)
    print('wrote', path)


def build_pages():
    build_page('ar', None)
    build_page('en', None)


if __name__ == '__main__':
    rows = main()
    build_pages()
