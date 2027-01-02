#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مولّد /updates و /en/updates — Updates page builder
=====================================================
سبب الوجود: صفحة «آخر التحديثات» كانت بتتكتب باليد، ومولّدها القديم
(`kouponat-internal/scripts/build_updates.py`) كان بيقرأ من `/workspace/kouponat-fix`
(مجلد مش مجلد النشر) وتاريخه مثبّت على ٢٦ ديسمبر ٢٠٢٦، وكان بيعيد بناء الصفحة من
`privacy.html` فبيكسر نسخة الإنجليزي ويكتب فوق صفحات تانية.

المولّد ده بيعمل حاجة واحدة: يقرأ `data/codes-meta.json` ويعيد بناء **صفوف الجدول بس**
جوّه الصفحتين، ويسيب الهيدر والعنوان والوصف والـJSON-LD والهيكل زي ما هما.

- النافذة: آخر ٣٠ يوم من `verified_on` (تاريخ التحقق في سلة حقيقية).
- صفّ صفحة العروض ثابت في الأول عشان `/offers/new-year` يفضل موصول من `/updates`.
- التاريخ في الميتا وفي التذييل بيتحدّث لتاريخ النهاردة (أرقام عربية في النسخة العربية).

بيشتغل من `tools/publish.sh` بعد `verified.py` وقبل `chrome.py`.
"""
import datetime
import json
import os
import pathlib
import re

ROOT = pathlib.Path(os.environ.get("KOUPONAT_REPO", "/workspace/kv7"))
BASE = "https://kouponat.pages.dev"
WINDOW = 30

AR_M = {1: "يناير", 2: "فبراير", 3: "مارس", 4: "أبريل", 5: "مايو", 6: "يونيو", 7: "يوليو",
        8: "أغسطس", 9: "سبتمبر", 10: "أكتوبر", 11: "نوفمبر", 12: "ديسمبر"}
EN_M = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun", 7: "Jul", 8: "Aug",
        9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}
DIGITS = str.maketrans("0123456789", "٠١٢٣٤٥٦٧٨٩")

OFFER_DATE = datetime.date(2026, 12, 27)

# وصف الصفحتين: الجملة المولّدة القديمة كانت بتلزق الـH1 في أول الوصف
# («آخر التحديثات الأكواد اللي…») وتتقص في نص كلمة. النسخة دي جملة واحدة كاملة.
DESC = {
    "ar": "آخر التحديثات: الأكواد اللي اتأكدت أو اتغيّرت في آخر ٣٠ يوم، الأحدث الأول، والصفحة بتتولّد من سجل التحقق.",
    "en": "Latest updates: the codes confirmed or changed in the last 30 days, newest first, generated from the verification record.",
}


def ar(n):
    return str(n).translate(DIGITS)


def rows():
    codes = json.loads((ROOT / "data" / "codes-meta.json").read_text(encoding="utf-8"))["codes"]
    today = datetime.date.today()
    out = []
    for c in codes:
        if not c.get("verified_on"):
            continue
        d = datetime.date.fromisoformat(c["verified_on"])
        if d > today or (today - d).days > WINDOW:
            continue
        out.append((d, c))
    out.sort(key=lambda r: (r[0], r[1].get("slug", "")), reverse=True)
    return out


def build(lang):
    items = rows()
    if lang == "ar":
        cells = []
        cells.append(
            '<tr><td>%s %s</td><td><a href="%s/offers/new-year">عروض رأس السنة ٢٠٢٧</a></td>'
            '<td dir="ltr">—</td><td>صفحة العروض اتنشرت: ١٩ متجرًا بعروضهم وشروطهم</td></tr>'
            % (ar(OFFER_DATE.day), AR_M[OFFER_DATE.month], BASE))
        for d, c in items:
            what = "اتأكد الكاش باك في سلة حقيقية" if c.get("kind") == "cashback" else "اتأكد الكود في سلة حقيقية"
            cells.append('<tr><td>%s %s</td><td><a href="%s/%s">%s</a></td><td dir="ltr">%s</td><td>%s</td></tr>'
                         % (ar(d.day), AR_M[d.month], BASE, c.get("page") or c["slug"], c.get("name_ar", c["slug"]),
                            c.get("code") or "—", what))
        return "".join(cells), len(items)
    cells = []
    cells.append(
        '<tr><td>%d %s</td><td><a href="%s/en/offers/new-year">New Year offers 2027</a></td>'
        '<td dir="ltr">—</td><td>Offers page published: 19 stores with their terms</td></tr>'
        % (OFFER_DATE.day, EN_M[OFFER_DATE.month], BASE))
    for d, c in items:
        what = "Cashback confirmed in a real cart" if c.get("kind") == "cashback" else "Code confirmed in a real cart"
        cells.append('<tr><td>%d %s</td><td><a href="%s/en/%s">%s</a></td><td dir="ltr">%s</td><td>%s</td></tr>'
                     % (d.day, EN_M[d.month], BASE, c.get("page") or c["slug"], c.get("name_en", c["slug"]),
                        c.get("code") or "—", what))
    return "".join(cells), len(items)


def patch_page(path, lang):
    p = ROOT / path
    h = p.read_text(encoding="utf-8")
    body, n = build(lang)
    new = re.sub(r"(<tbody>).*?(</tbody>)", lambda m: m.group(1) + body + m.group(2), h, count=1, flags=re.S)
    today = datetime.date.today()
    if lang == "ar":
        stamp = "%s-%s-%s" % (ar(today.year), ("%02d" % today.month).translate(DIGITS),
                              ("%02d" % today.day).translate(DIGITS))
        new = re.sub(r'<p class="meta-row">.*?</p>', '<p class="meta-row"><span>آخر تحديث: %s</span></p>' % stamp,
                     new, count=1, flags=re.S)
        new = re.sub(r'<p class="fine">آخر تحديث للصفحة: [^<]*</p>',
                     '<p class="fine">آخر تحديث للصفحة: %s</p>' % stamp, new, count=1)
    else:
        stamp = today.isoformat()
        # سطر التاريخ الظاهر: النسخة الإنجليزية مفيهاش meta-row، فبيتضاف جوّه الـhero
        line = '<p class="meta-row"><span>Last updated: %s</span></p>' % stamp
        if 'class="meta-row"' in new:
            new = re.sub(r'<p class="meta-row">.*?</p>', line, new, count=1, flags=re.S)
        else:
            new = re.sub(r'(<p class="hero-sub">.*?</p>)', lambda m: m.group(1) + '\n  ' + line, new, count=1, flags=re.S)
        # dateModified في JSON-LD الإنجليزي (الوصف العربي فيه السطر ده أصلًا)
        if '"dateModified"' not in new:
            new = new.replace('"inLanguage": "en"', '"inLanguage": "en", "dateModified": "%s"' % stamp, 1)
    # الوصف: جملة كاملة بدل H1 ملزوق في نص الوصف
    d = DESC[lang]
    new = re.sub(r'<meta name="description" content=".*?"',
                 '<meta name="description" content="%s"' % d, new, count=1)
    new = re.sub(r'<meta property="og:description" content=".*?"',
                 '<meta property="og:description" content="%s"' % d, new, count=1)
    # التواريخ مش سبب لكتابة الملف: لو المحتوى نفسه ما اتغيّرش، الصفحة بتفضل
    # بتاريخها القديم بدل ما تاخد تاريخ البيلد (وده اللي كان بيولّد كوميت كل يوم).
    def _undated(t):
        t = re.sub(r'\d{4}-\d{2}-\d{2}', 'DATE', t)
        return re.sub(r'[\u0660-\u0669]{4}-[\u0660-\u0669]{2}-[\u0660-\u0669]{2}', 'DATE', t)
    if _undated(new) == _undated(h):
        return False, n
    new = re.sub(r'"dateModified": "\d{4}-\d{2}-\d{2}"', '"dateModified": "%s"' % today.isoformat(), new)
    if new != h:
        p.write_text(new, encoding="utf-8")
        return True, n
    return False, n


changed = []
for path, lang in (("updates.html", "ar"), ("en/updates.html", "en")):
    did, n = patch_page(path, lang)
    if did:
        changed.append(path)
print("updates: %d صف · ملفات اتغيّرت: %s" % (n, changed or "مفيش"))
