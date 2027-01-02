#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مصدر واحد لأرقام الموقع (قرار main، ٢ يناير ٢٠٢٧).

/stats و/en/stats و/all-stores بياخدوا أرقامهم من هنا، مفيش رقم مكتوب بالإيد.
ملاحظة: `counts.py` ملف تاني بيكتب أرقام كروت الدول في نص الصفحات — ده مش بتاعه.
"""
import json
import os
import re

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
    health = json.load(open(os.path.join(ROOT, 'data', 'health.json'), encoding='utf-8'))
    slugs = [x['slug'] for x in health['stores']]
    branches = [s for s in BRANCHES if s in slugs]
    stores = len([s for s in slugs if s not in branches])
    hotels = len([h for h in HOTELS if os.path.exists(os.path.join(ROOT, h + '.html'))])
    page = open(os.path.join(ROOT, 'all-stores.html'), encoding='utf-8').read()
    cards = len(re.findall(r'class="st-card', page))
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
        'unique_verified': u_verified,
        'unique_cart': u_cart,
        'unique_expired': u_expired,
        'unique_codes': unique_codes,
        'cards_match': cards == stores + hotels,
    }


if __name__ == '__main__':
    c = counts()
    print(json.dumps(c, ensure_ascii=False, indent=1))
    assert c['cards_match'], 'كروت /all-stores مش مطابقة: %s' % c
    assert c['unique_codes'] <= c['code_entries'], 'الأكواد الفريدة أكتر من المدخلات: %s' % c
    assert c['unique_verified'] <= c['unique_codes'], 'أكواد متحقق منها أكتر من الإجمالي: %s' % c
    assert c['unique_cart'] <= c['unique_verified'], 'تجارب السلة أكتر من المتحقق: %s' % c
