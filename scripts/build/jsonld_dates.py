#!/usr/bin/env python3
"""dateModified = تاريخ آخر تغيّر حقيقي للمحتوى، مش تاريخ الدفعة.

كل دفعة كانت بتختم dateModified بتاريخ النهاردة في كل صفحة، فجوجل بيشوف
٢٩٠ صفحة اتعدلت كل يوم وبيسقط ثقة الخريطة. السكربت ده بيقرا الحالة اللي
بيكتبها sitemap_lastmod.py (data/lastmod.json) ويحط نفس التاريخ في
dateModified — ونفس القاعدة: التاريخ بيتغيّر بس لو المحتوى اتغيّر فعلًا.

بيتشغّل بعد آخر إعادة بناء وقبل البوابة.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
STATE = ROOT / "data" / "lastmod.json"
HOST = "https://kouponat.pages.dev/"
PAT = re.compile(r'("dateModified"\s*:\s*")(\d{4}-\d{2}-\d{2})(")')
PUB = re.compile(r'"datePublished"\s*:\s*"(\d{4}-\d{2}-\d{2})"')


def main():
    if not STATE.exists():
        print("jsonld-dates: no data/lastmod.json — skipped")
        return
    state = json.loads(STATE.read_text(encoding="utf-8"))
    changed = same = 0
    for url, meta in state.items():
        date = meta.get("lastmod")
        if not date or not url.startswith(HOST):
            continue
        rel = url[len(HOST):].strip("/") or "index.html"
        if not rel.endswith(".html"):
            rel += ".html"
        f = ROOT / rel
        if not f.is_file():
            continue
        s = f.read_text(encoding="utf-8")
        if '"dateModified"' not in s:
            continue
        pub = PUB.search(s)
        if pub and pub.group(1) > date:      # مفيش تعديل قبل النشر
            date = pub.group(1)
        new = PAT.sub(lambda m: m.group(1) + date + m.group(3), s)
        if new != s:
            f.write_text(new, encoding="utf-8")
            changed += 1
        else:
            same += 1
    print("jsonld-dates: %d pages updated, %d already correct" % (changed, same))


if __name__ == "__main__":
    main()
