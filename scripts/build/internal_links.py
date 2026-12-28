#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""روابط داخلية إلزامية — Internal links guard
================================================
سبب الوجود: فحص ٢٨ ديسمبر ٢٠٢٦ لقى ٤ صفحات في الخريطة مفيش أي لينك داخلي بيوصلها
(`/temu` · `/en/temu` · `/offers/new-year` · `/en/offers/new-year`)، وصفحة العروض
مالهاش أي مدخل في `/updates`. الصفحة اليتيمة مش بتتكتشف.

السكربت ده بيشتغل في كل نشر (من `tools/publish.sh` بعد `chrome.py`) وبيضمن:
1. كارت «تيمو» في جريد المتاجر في `/` و`/en/` و`/sa` و`/en/sa`.
2. شريط لينك لصفحة عروض رأس السنة في `/` و`/en/`.
3. سطر في `/updates` و`/en/updates` بيوصل لصفحة العروض بتاريخها.

كل بلوك متوسّم بـ`<!-- internal-links:* -->` فالتشغيل المتكرر مش بيكرّر حاجة.
الفحص ١٨ في `tools/prepublish_check.py` بيفشل أي نشر فيه صفحة يتيمة.
"""
import os
import pathlib
import re

ROOT = pathlib.Path(os.environ.get("KOUPONAT_REPO", "/workspace/kv4"))
BASE = "https://kouponat.pages.dev"
LOGO = BASE + "/img/temu-logo-official.png"

TEMU_CARD_AR = (
    '<!-- internal-links:temu --><li><a class="st-card st-temu" href="%s/temu" data-c="sa">'
    '<span class="st-plate"><img src="%s" alt="شعار تيمو" width="124" height="46" loading="lazy" decoding="async"></span>'
    '<span class="st-name">تيمو</span><span class="st-badge">رابط</span></a></li>' % (BASE, LOGO)
)
TEMU_CARD_EN = (
    '<!-- internal-links:temu --><li><a class="st-card st-temu" href="%s/en/temu" data-c="sa">'
    '<span class="st-plate"><img src="%s" alt="Temu logo" width="124" height="46" loading="lazy" decoding="async"></span>'
    '<span class="st-name">Temu</span><span class="st-badge">Link</span></a></li>' % (BASE, LOGO)
)
TEMU_RAIL_AR = (
    '<!-- internal-links:temu --><div class="rail-card"><a class="rc-link" href="%s/temu">'
    '<div class="thumb"><span class="logo-plate"><img src="%s" alt="شعار تيمو" width="236" height="68" loading="lazy" decoding="async"></span></div>'
    '<div class="rail-body"><h3>تيمو</h3><p class="rail-line">رابط شراء بدون كود — عرض المستخدمين الجدد</p>'
    '<span class="rail-note">تسوّق</span></div></a></div>' % (BASE, LOGO)
)
TEMU_RAIL_EN = (
    '<!-- internal-links:temu --><div class="rail-card"><a class="rc-link" href="%s/en/temu">'
    '<div class="thumb"><span class="logo-plate"><img src="%s" alt="Temu logo" width="236" height="68" loading="lazy" decoding="async"></span></div>'
    '<div class="rail-body"><h3>Temu</h3><p class="rail-line">Buying link, no code — new-customer offer</p>'
    '<span class="rail-note">Shopping</span></div></a></div>' % (BASE, LOGO)
)
OFFER_STRIP_AR = (
    '<div class="wrap"><p class="chrome-links"><!-- internal-links:newyear -->'
    '<a href="%s/offers/new-year">عروض رأس السنة ٢٠٢٧ — المتاجر والعروض</a>'
    '<a href="%s/updates">آخر التحديثات</a></p></div>' % (BASE, BASE)
)
OFFER_STRIP_EN = (
    '<div class="wrap"><p class="chrome-links"><!-- internal-links:newyear -->'
    '<a href="%s/en/offers/new-year">New Year offers 2027 — the stores and the deals</a>'
    '<a href="%s/en/updates">Latest updates</a></p></div>' % (BASE, BASE)
)
ROW_AR = ('<tr><!-- internal-links:newyear --><td>٢٧ ديسمبر</td>'
          '<td><a href="%s/offers/new-year">عروض رأس السنة ٢٠٢٧</a></td><td dir="ltr">—</td>'
          '<td>صفحة العروض اتنشرت: ١٩ متجرًا بعروضهم وشروطهم</td></tr>' % BASE)
ROW_EN = ('<tr><!-- internal-links:newyear --><td>27 Dec</td>'
          '<td><a href="%s/en/offers/new-year">New Year offers 2027</a></td><td dir="ltr">—</td>'
          '<td>Offers page published: 19 stores with their terms</td></tr>' % BASE)


def read(p):
    return (ROOT / p).read_text(encoding="utf-8")


def write(p, s):
    (ROOT / p).write_text(s, encoding="utf-8")


def insert_before(s, anchor, block, marker):
    if marker in s:
        return s, False
    i = s.find(anchor)
    if i < 0:
        return s, False
    return s[:i] + block + s[i:], True


def ensure_grid_card(path, card, marker, anchor_re):
    s = read(path)
    if marker in s:
        return False
    m = re.search(anchor_re, s, re.S)
    if not m:
        return False
    s = s[:m.end()] + card + s[m.end():]
    write(path, s)
    return True


changed = []

# 1) Temu card — home grids (ul.store-index) and country pages (after the stores h2)
for path, card in (("index.html", TEMU_CARD_AR), ("en/index.html", TEMU_CARD_EN)):
    if ensure_grid_card(path, card, "internal-links:temu", r'<ul class="store-index[^"]*">\s*'):
        changed.append(path)

for path, card, anchor in (("sa.html", TEMU_RAIL_AR, r'<h2 class="mt0">[^<]*السعودية[^<]*</h2>\s*'),
                           ("en/sa.html", TEMU_RAIL_EN, r'<h2 class="mt0">[^<]*Saudi Arabia[^<]*</h2>\s*')):
    if ensure_grid_card(path, card, "internal-links:temu", anchor):
        changed.append(path)

# 2) offer strip on both homes, before the stores section
for path, strip in (("index.html", OFFER_STRIP_AR), ("en/index.html", OFFER_STRIP_EN)):
    s = read(path)
    s2, did = insert_before(s, '<div class="wrap" id="stores">', strip, "internal-links:newyear")
    if did:
        write(path, s2)
        changed.append(path)

# 3) updates row
for path, row, anchor in (("updates.html", ROW_AR, r'<tbody>\s*'),
                          ("en/updates.html", ROW_EN, r'<tbody>\s*')):
    s = read(path)
    if "internal-links:newyear" in s:
        continue
    m = re.search(anchor, s)
    if not m:
        continue
    s = s[:m.end()] + row + s[m.end():]
    write(path, s)
    changed.append(path)

print("internal-links: %d ملف اتغيّر %s" % (len(changed), changed))
