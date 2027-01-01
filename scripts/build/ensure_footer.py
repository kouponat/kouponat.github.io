#!/usr/bin/env python3
"""كل صفحة لازم يكون فيها الفوتر القياسي (سوشيال · تنقل · صفحات قانون).

بعض الصفحات بتتولد من قوالب من غير فوتر (صفحات المتاجر، مكة/المدينة، صفحات
الدول)، وأي إضافة بإيد بتتمسح في أول إعادة بناء. السكربت ده بيتشغّل بعد كل
المولّدات وقبل البوابة، وبيضمن الفوتر في كل صفحة — عربي وإنجليزي — من غير
ما يلمس صفحة عندها فوتر كامل.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
AR_SRC = ROOT / "about.html"
EN_SRC = ROOT / "en" / "about.html"
SKIP = {"google05afa64a1959b871.html"}


def footer(src):
    m = re.search(r'<footer class="site-foot">.*?</footer>', src.read_text(encoding="utf-8"), re.S)
    return m.group(0) if m else None


def social_row(src):
    m = re.search(r'<div class="row foot-social">.*?</div>', src.read_text(encoding="utf-8"), re.S)
    return m.group(0) if m else None


def main():
    ar_f, en_f = footer(AR_SRC), footer(EN_SRC)
    ar_s, en_s = social_row(AR_SRC), social_row(EN_SRC)
    if not (ar_f and en_f and ar_s and en_s):
        print("ensure-footer: المصدر الناقص — اتخطى")
        return
    added = fixed = 0
    for f in sorted(ROOT.glob("**/*.html")):
        rel = str(f.relative_to(ROOT))
        if rel in SKIP or rel.startswith(".git/"):
            continue
        s = f.read_text(encoding="utf-8")
        en = rel.startswith("en/") or '<html lang="en"' in s[:200]
        if '<footer class="site-foot">' not in s:
            body = s.rfind("</body>")
            if body < 0:
                continue
            f.write_text(s[:body] + (en_f if en else ar_f) + "\n" + s[body:], encoding="utf-8")
            added += 1
        elif '<div class="row foot-social">' not in s:
            s2 = re.sub(r'(<footer class="site-foot">)', r'\1', s, count=1)
            s2 = s2.replace('<footer class="site-foot">',
                            '<footer class="site-foot">\n' + (en_s if en else ar_s), 1)
            f.write_text(s2, encoding="utf-8")
            fixed += 1
    print("ensure-footer: %d صفحات اتضاف لها الفوتر، %d اتصلح فيها صف السوشيال" % (added, fixed))


if __name__ == "__main__":
    main()
