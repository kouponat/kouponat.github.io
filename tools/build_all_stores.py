#!/usr/bin/env python3
"""صفحة «كل المتاجر» + استكمال كروت الرئيسية.

قاعدة محمد (١ يناير ٢٠٢٧): كل متجر عندنا صفحة له لازم يبقى ظاهر على الموقع.
- /all-stores و /en/all-stores: كل المتاجر بلوجو واسم، مقسّمة بفئة.
- أي متجر مش في شبكة الرئيسية بيتضاف لها.
مصدر البيانات: data/health.json (سجل المتاجر) + الصفحات نفسها (اللوجو والاسم).
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = 'https://kouponat.pages.dev'
DROP = ['عروض', 'كود خصم', 'كوبون', 'خصم', 'أكواد', 'اقوى', 'أقوى']
CLEAN = [r'\s+٢٠٢٧$', r'\s+2027$', r'\s+في\s+الإمارات.*$', r'\s+في\s+السعودية.*$',
         r'\s+في\s+مصر.*$', r'\s+الإمارات$', r'\s+السعودية$']


def clean_name(t):
    t = re.sub(r'<[^>]+>', '', t).strip()
    for pat in CLEAN:
        t = re.sub(pat, '', t)
    words = t.split()
    while words and words[0] in DROP:
        words.pop(0)
    t = ' '.join(words)
    return t.split(':')[0].split('—')[0].strip()[:36] or t[:36]



COUNTRY_SUFFIX = ('-saudi', '-egypt', '-uae', '-bahrain', '-kuwait', '-qatar', '-oman', '-sa', '-ae', '-eg')
COUNTRY_WORDS = ['السعودية', 'مصر', 'الإمارات', 'البحرين', 'الكويت', 'قطر', 'عمان', 'Saudi', 'Egypt', 'UAE', 'Bahrain', 'Kuwait', 'Qatar', 'Oman']


NAME_AR = {}
try:
    import json as _json
    for _c in _json.load(open(ROOT / 'data' / 'codes-meta.json', encoding='utf-8'))['codes']:
        if _c.get('name_ar'):
            NAME_AR.setdefault(_c['slug'], _c['name_ar'])
except Exception:
    pass


def clean_display(name, slug):
    n = re.sub(r'^(كود خصم|كوبون|كود)\s+', '', name)
    n = re.sub(r'\s+(فيه|فيها)\s+[oO0٠]\s*(حرف|صفر).*$', '', n)
    n = re.sub(r'\s+[A-Za-z0-9]{3,12}\s*(٢٠٢٧|2027)?.*$', '', n)
    n = n.strip(' -–—·')
    if len(n) < 3 or len(n) > 20:
        n = NAME_AR.get(slug, n[:20])
    return n


def brand_key(slug):
    for suf in COUNTRY_SUFFIX:
        if slug.endswith(suf) and len(slug) > len(suf) + 2:
            return slug[:-len(suf)]
    return slug


def brand_name(name, lang='ar'):
    out = name
    for w in COUNTRY_WORDS:
        out = re.sub(r'\s+' + re.escape(w) + r'\b', '', out)
        out = re.sub(r'\b' + re.escape(w) + r'\s+', '', out)
    return out.strip() or name


def dedupe(stores):
    """كارت واحد لكل متجر مهما كان عدد فروعه (قاعدة محمد ١ يناير ٢٠٢٧)."""
    by = {}
    for st in stores:
        k = brand_key(st['slug'])
        st = dict(st)
        st['name'] = brand_name(st['name'])
        if st.get('name_en'):
            st['name_en'] = brand_name(st['name_en'], 'en')
        cur = by.get(k)
        if cur is None or (len(st['slug']) < len(cur['slug'])):
            by[k] = st
    return list(by.values())


def main():
    health = json.loads((ROOT / 'data' / 'health.json').read_text(encoding='utf-8'))
    idx_ar = (ROOT / 'index.html').read_text(encoding='utf-8')
    cards = {}
    for m in re.finditer(r'<a class="st-card st-([a-z0-9-]+)"[^>]*data-c="([a-z]*)"[^>]*>(.*?)</a>', idx_ar, re.S):
        nm = re.search(r'<span class="st-name">([^<]*)</span>', m.group(3))
        cards[m.group(1)] = {'country': m.group(2), 'name': nm.group(1) if nm else ''}

    cats_pages = {p.stem.replace('category-', ''): p.read_text(encoding='utf-8', errors='replace')
                  for p in ROOT.glob('category-*.html')}
    CAT_AR = {'fashion': 'أزياء', 'beauty': 'جمال وعطور', 'electronics': 'إلكترونيات',
              'home': 'المنزل والمطبخ', 'baby': 'أمومة وأطفال', 'travel': 'سفر وفنادق',
              'dining': 'مطاعم', 'grocery': 'سوبرماركت', 'jewellery': 'مجوهرات'}
    CAT_EN = {'fashion': 'Fashion', 'beauty': 'Beauty & fragrance', 'electronics': 'Electronics',
              'home': 'Home & kitchen', 'baby': 'Baby & kids', 'travel': 'Travel & hotels',
              'dining': 'Dining', 'grocery': 'Grocery', 'jewellery': 'Jewellery'}

    stores = []
    for s in health['stores']:
        slug = s['slug']
        page = ROOT / (slug + '.html')
        t = page.read_text(encoding='utf-8', errors='replace') if page.exists() else ''
        if not t:
            continue
        h1 = re.search(r'<h1[^>]*>(.*?)</h1>', t, re.S)
        logo = re.search(r'src="' + URL + r'(/img/[a-z0-9-]*logo[a-z0-9.-]*)"', t)
        # لوجو المتجر بس: اسم الملف لازم يطابق اسم المتجر، وإلا بلات بالاسم
        if logo:
            fn = logo.group(1).lower()
            toks = [x for x in re.split(r'[-.]', slug) if len(x) > 2]
            if not any(x in fn for x in toks):
                logo = None
        name = cards.get(slug, {}).get('name') or clean_name(h1.group(1) if h1 else slug)
        name = clean_display(name, slug)
        en_page = ROOT / 'en' / (slug + '.html')
        en_t = en_page.read_text(encoding='utf-8', errors='replace') if en_page.exists() else ''
        en_h1 = re.search(r'<h1[^>]*>(.*?)</h1>', en_t, re.S)
        name_en = re.sub(r'<[^>]+>', '', en_h1.group(1)).strip() if en_h1 else ''
        name_en = re.split(r'[:|—]', name_en)[0].strip()[:36] or slug.replace('-', ' ').title()
        cats = [k for k, v in cats_pages.items() if ('pages.dev/%s"' % slug) in v]
        stores.append({'slug': slug, 'name': name, 'logo': logo.group(1) if logo else '',
                       'country': cards.get(slug, {}).get('country', ''), 'cats': cats, 'name_en': name_en})

    # ١) كروت ناقصة في الرئيسية (عربي + إنجليزي)
    for page, lang in ((ROOT / 'index.html', 'ar'), (ROOT / 'en' / 'index.html', 'en')):
        html = page.read_text(encoding='utf-8')
        m = re.search(r'(<ul class="store-index[^"]*">)(.*?)(</ul>)', html, re.S)
        if not m:
            print('no grid in', page)
            continue
        have = set(re.findall(r'href="[^"]*/(?:en/)?([a-z0-9-]+)"', m.group(2)))
        add = []
        for st in stores:
            if st['slug'] in have:
                continue
            logo = ('<img src="%s%s" alt="%s" width="124" height="46" loading="lazy" decoding="async">'
                    % (URL, st['logo'], ('شعار ' + st['name']) if lang == 'ar' else (st.get('name_en') or st['slug']).replace('"', '') + ' logo'))
            badge = 'رابط' if lang == 'ar' else 'Link'
            add.append('<li><a class="st-card st-%s" href="%s/%s%s" data-c="%s"><span class="st-plate">%s</span>'
                       '<span class="st-name">%s</span><span class="st-badge">%s</span></a></li>'
                       % (st['slug'], URL, 'en/' if lang == 'en' else '', st['slug'], st['country'], '' if logo else ' st-plate-text', logo if logo else (st['name'] if lang == 'ar' else (st.get('name_en') or st['slug'])),
                          st['name'] if lang == 'ar' else (st.get('name_en') or st['name']), badge))
        if add:
            page.write_text(html[:m.end(2)] + ''.join(add) + html[m.end(2):], encoding='utf-8')
        print(lang, 'cards added:', len(add))

    stores = dedupe(stores)
    json.dump(stores, open('/tmp/stores-final.json', 'w'), ensure_ascii=False, indent=1)
    print('stores:', len(stores), '| بلا فئة:', sum(1 for s in stores if not s['cats']))


if __name__ == '__main__':
    main()
