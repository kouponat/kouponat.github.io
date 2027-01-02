#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مصدر واحد لأرقام الموقع (قرار main، ٢ يناير ٢٠٢٧).

/stats و/en/stats و/all-stores بياخدوا أرقامهم من هنا، مفيش رقم مكتوب بالإيد.
ملاحظة: `counts.py` ملف تاني بيكتب أرقام كروت الدول في نص الصفحات — ده مش بتاعه.
"""
import json
import os
import re

def _data_file(name):
    """مسار ملفات البيانات الداخلية (main، ٢ يناير ٢٠٢٧).

    health.json و link-health.json مايتنشروش: بقوا في kouponat-internal/data/،
    والريبو بيقرا منهم من هناك. لو مش موجودين، بيرجع لنسخة الريبو القديمة.
    """
    import os as _os
    here = _os.path.dirname(_os.path.abspath(__file__))
    repo = _os.path.abspath(_os.path.join(here, ".."))
    local = _os.path.join("/workspace", "kouponat-internal", "data", name)
    if _os.path.exists(local):
        return local
    return _os.path.join(repo, "data", name)


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# صفحات فروع البلد: صفحة في health.json باسم متجر + لاحقة بلد.
BRANCHES = [
    'buy-egypt', 'mamas-and-papas-uae',
    'mumzworld-bahrain', 'mumzworld-kuwait', 'mumzworld-oman', 'mumzworld-qatar',
    'namshi-saudi', 'namshi-uae', 'noon-egypt', 'noon-saudi',
]

# صفحات الفنادق (ليها كارت في /all-stores). «فنادق مكة والمدينة» دليل مش فندق.
HOTELS = ['makkah-hotels', 'madinah-hotels']

# صفحات أساسية بتخص بلد واحد ومنسوبة لمتجرها الأم — مذكورة بالاسم في التفكيك.
SINGLE_COUNTRY = {'amazon-ae': 'أمازون الإمارات'}


def counts():
    health = json.load(open(_data_file('health.json'), encoding='utf-8'))
    slugs = [x['slug'] for x in health['stores']]
    branches = [s for s in BRANCHES if s in slugs]
    stores = len([s for s in slugs if s not in branches])
    hotels = len([h for h in HOTELS if os.path.exists(os.path.join(ROOT, h + '.html'))])
    page = open(os.path.join(ROOT, 'all-stores.html'), encoding='utf-8').read()
    cards = len(re.findall(r'class="st-card', page))
    # ٢ يناير ٢٠٢٧ (main): متجر مفيهوش كود ومفيش لينك شراء شغال مايتعرضش في القوايم
    SOCIAL = ('youtube.com', 'youtu.be', 'tiktok.com', 'instagram.com', 'pinterest', 'x.com',
              'twitter.com', 'facebook.com', 't.me', 'linkedin.com', 'snapchat.com',
              'kouponat.pages.dev', 'schema.org', 'w3.org')
    # قابل للشراء = عنده كود في codes.json أو عنده زرار شراء اتفحص في link-health.json
    try:
        _codes = json.load(open(os.path.join(ROOT, 'data', 'codes.json'), encoding='utf-8'))
    except Exception:
        _codes = []
    with_code = {st['slug'] for st in _codes if st.get('rows')}
    with_button = set()
    try:
        lh = json.load(open(_data_file('link-health.json'), encoding='utf-8'))
        for v in lh.values():
            pg = (v.get('page') or '').replace('en/', '')
            with_button.add(pg[:-5] if pg.endswith('.html') else pg)
    except Exception:
        pass
    # صفحة فيها data-open خارجي (زرار شراء بيفتح بالجافاسكربت) = قابلة للشراء
    for sl in slugs:
        pth = os.path.join(ROOT, sl + '.html')
        if not os.path.exists(pth):
            continue
        body = open(pth, encoding='utf-8').read()
        links = re.findall(r'(?:href|data-open)="(https?://[^"]+)"', body)
        if any(not any(d in h for d in SOCIAL) for h in links):
            with_button.add(sl)
    unbuyable = [sl for sl in slugs if sl not in with_code and sl not in with_button]
    # ٢ يناير ٢٠٢٧ (main): «إجمالي الأكواد» بالكود الفريد مش بالمدخل.
    # ARWA2014 على نون ونون السعودية كود واحد للزائر.
    try:
        rows = json.load(open(os.path.join(ROOT, 'data', 'codes.json'), encoding='utf-8'))
        entries = [r['code'] for st in rows for r in st.get('rows', [])]
    except Exception:
        entries = []
    code_entries = len(entries)
    unique_codes = len({c.strip().lower() for c in entries if c and c.strip()})
    # نفس المنطق للأسطر التانية: الكود الواحد بيتعدّ مرة، بأقوى شارة عنده.
    rank = {'cart': 3, 'store': 2, 'programme': 1, 'unverified': 0}
    best = {}
    for st in rows:
        for r in st.get('rows', []):
            k = (r.get('code') or '').strip().lower()
            if not k:
                continue
            cur = best.get(k)
            if cur is None or rank.get(r.get('badge'), 0) > rank.get(cur.get('badge'), 0):
                best[k] = r
    # ٢ يناير ٢٠٢٧ (main): «متاجر عليها كود» = عدد المتاجر اللي ليها صف كود في codes.json
    stores_with_code = len([st for st in rows if st.get('rows')])
    # نافذة التحقق من verified.json نفسه (مش رقم مكتوب بالإيد)
    try:
        vj = json.load(open(os.path.join(ROOT, 'data', 'verified.json'), encoding='utf-8'))
        verified_7d = len(vj.get('codes') or [])
        verified_window = int(vj.get('window_days') or 7)
    except Exception:
        verified_7d, verified_window = 0, 7
    u_verified = sum(1 for r in best.values() if r.get('badge') in ('cart', 'store'))
    u_cart = sum(1 for r in best.values() if r.get('badge') == 'cart')
    u_expired = sum(1 for r in best.values() if r.get('status') == 'expired')
    return {
        'stores': stores,
        'country_branches': len(branches),
        'hotels': hotels,
        'cards': cards,
        'pages_total': stores + len(branches) + hotels,
        'branches_list': branches,
        'single_country': SINGLE_COUNTRY,
        'code_entries': code_entries,
        'stores_with_code': stores_with_code,
        'verified_7d': verified_7d,
        'verified_window_days': verified_window,
        'unique_verified': u_verified,
        'unique_cart': u_cart,
        'unique_expired': u_expired,
        'unique_codes': unique_codes,
        'unbuyable': unbuyable,
        'unbuyable_stores': [u for u in unbuyable if u not in branches],
        'cards_match': cards == stores + hotels - len([u for u in unbuyable if u not in branches]),
    }


if __name__ == '__main__':
    c = counts()
    print(json.dumps(c, ensure_ascii=False, indent=1))
    assert c['cards_match'], 'كروت /all-stores مش مطابقة: %s' % c
    assert c['unique_codes'] <= c['code_entries'], 'الأكواد الفريدة أكتر من المدخلات: %s' % c
    assert c['unique_verified'] <= c['unique_codes'], 'أكواد متحقق منها أكتر من الإجمالي: %s' % c
    assert c['unique_cart'] <= c['unique_verified'], 'تجارب السلة أكتر من المتحقق: %s' % c
