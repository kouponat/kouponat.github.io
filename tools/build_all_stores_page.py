#!/usr/bin/env python3
"""توليد /all-stores و /en/all-stores: كل متجر عندنا صفحة له، بلوجو واسم، مقسّم بفئة."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = 'https://kouponat.pages.dev'
CAT_AR = {'fashion': 'أزياء وموضة', 'beauty': 'جمال وعطور', 'electronics': 'إلكترونيات',
          'home': 'المنزل والمطبخ', 'baby': 'أمومة وأطفال', 'travel': 'سفر وفنادق',
          'dining': 'مطاعم', 'grocery': 'سوبرماركت', 'jewellery': 'مجوهرات'}
CAT_EN = {'fashion': 'Fashion', 'beauty': 'Beauty & fragrance', 'electronics': 'Electronics',
          'home': 'Home & kitchen', 'baby': 'Baby & kids', 'travel': 'Travel & hotels',
          'dining': 'Dining', 'grocery': 'Grocery', 'jewellery': 'Jewellery'}
OTHER_AR, OTHER_EN = 'متاجر تانية', 'More stores'


def card(st, lang):
    href = '%s/%s%s' % (URL, 'en/' if lang == 'en' else '', st['slug'])
    img = ('<img src="%s%s" alt="%s" width="124" height="46" loading="lazy" decoding="async">'
           % (URL, st['logo'], ('شعار ' + st['name']) if lang == 'ar' else (st.get('name_en') or st['slug']).replace('"','') + ' logo')) if st['logo'] else ''
    label = st['name'] if lang == 'ar' else (st.get('name_en') or st['slug'].replace('-', ' ').title())
    return ('<li><a class="st-card st-%s" href="%s" data-c="%s"><span class="st-plate">%s</span>'
            '<span class="st-name">%s</span></a></li>' % (st['slug'], href, st['country'], img, label))


def build(lang, stores):
    tpl = (ROOT / ('category-fashion.html' if lang == 'ar' else 'en/category-fashion.html')).read_text(encoding='utf-8')
    groups = {}
    for st in stores:
        for c in (st['cats'] or ['other']):
            groups.setdefault(c, []).append(st)
    order = [c for c in (CAT_AR if lang == 'ar' else CAT_EN) if c in groups] + (['other'] if 'other' in groups else [])
    parts = []
    if lang == 'ar':
        parts.append('<section class="hero cat-hero"><div class="wrap">'
                     '<p class="crumbs"><a href="%s/">الرئيسية</a> ← كل المتاجر</p>'
                     '<h1>كل المتاجر اللي عندنا لها صفحة</h1>'
                     '<p class="hero-sub">%d متجر، كل واحد بلوجو واسم ولينك شراء متحقّق. '
                     'مقسّمين بفئة، والمتجر بيفتح في تاب جديد.</p></div></section>' % (URL, len(stores)))
    else:
        parts.append('<section class="hero cat-hero"><div class="wrap">'
                     '<p class="crumbs"><a href="%s/en/">Home</a> ← All stores</p>'
                     '<h1>Every store we have a page for</h1>'
                     '<p class="hero-sub">%d stores, each with its logo, name and a verified shopping link. '
                     'Grouped by category; every link opens in a new tab.</p></div></section>' % (URL, len(stores)))
    for c in order:
        title = (CAT_AR if lang == 'ar' else CAT_EN).get(c, OTHER_AR if lang == 'ar' else OTHER_EN)
        items = sorted(groups[c], key=lambda s: s['name'] if lang == 'ar' else (s.get('name_en') or s['slug']))
        parts.append('<section class="wrap"><h2>%s <span class="muted">(%d)</span></h2>'
                     '<ul class="store-index brands-grid">%s</ul></section>'
                     % (title, len(items), ''.join(card(s, lang) for s in items)))
    body = '\n'.join(parts)
    out = re.sub(r'(<!-- site-chrome:end -->).*?(<footer|<!-- site-footer)', lambda m: m.group(1) + '\n' + body + '\n' + m.group(2), tpl, count=1, flags=re.S)
    out = out.replace('https://kouponat.pages.dev/en/category-fashion', 'https://kouponat.pages.dev/en/all-stores')
    out = out.replace('https://kouponat.pages.dev/category-fashion', 'https://kouponat.pages.dev/all-stores')
    out = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % ('كل المتاجر: %d متجر بلينك شراء متحقّق | الكود الصح' % len(stores) if lang == 'ar' else 'All stores: %d verified shopping links | Al-Koud Al-Sahih' % len(stores)), out, count=1)
    return out



COUNTRY_SUFFIX = ('-saudi', '-egypt', '-uae', '-bahrain', '-kuwait', '-qatar', '-oman', '-sa', '-ae', '-eg')
COUNTRY_WORDS = ['السعودية', 'مصر', 'الإمارات', 'البحرين', 'الكويت', 'قطر', 'عمان', 'Saudi', 'Egypt', 'UAE', 'Bahrain', 'Kuwait', 'Qatar', 'Oman']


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
    stores = dedupe(json.load(open('/tmp/stores-final.json', encoding='utf-8')))
    (ROOT / 'all-stores.html').write_text(build('ar', stores), encoding='utf-8')
    (ROOT / 'en' / 'all-stores.html').write_text(build('en', stores), encoding='utf-8')
    print('built all-stores with', len(stores), 'stores')


if __name__ == '__main__':
    main()
