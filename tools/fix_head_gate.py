#!/usr/bin/env python3
"""توحيد رأس الصفحة قبل البوابة (قاعدة ٤٠/٤٤، main ٢ يناير ٢٠٢٧).

١) أي رقم هندي في <title> أو <meta name="description"> بيتحوّل لغربي.
٢) hreflang="x-default" واحد مشترك في الزوج: النسخة العربية (/X) في العربي
   والإنجليزي، والصفحة اللي ملهاش توأم عربي بتعلن نفسها. (قرار main، ٢ يناير
   ٢٠٢٧: «كل صفحة في المجموعة تعلن نفس قيم hreflang بالظبط».)
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://kouponat.pages.dev"
AR2LAT = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def ar_twins():
    """مسارات الصفحات العربية الموجودة فعلًا (بدون en/)."""
    out = set()
    for f in ROOT.glob("*.html"):
        out.add(f.stem)
    for f in ROOT.glob("**/*.html"):
        rel = str(f.relative_to(ROOT))
        if rel.startswith("en/") or rel.startswith(".git/"):
            continue
        out.add(rel[:-5])
    return out


def main():
    twins = ar_twins()
    fixed_digits = fixed_x = 0
    for f in sorted(ROOT.glob("**/*.html")):
        rel = str(f.relative_to(ROOT))
        if rel.startswith(".git/"):
            continue
        s = f.read_text(encoding="utf-8")
        o = s

        m = re.search(r"<title>(.*?)</title>", s, re.S)
        if m and re.search(r"[٠-٩]", m.group(1)):
            s = s[:m.start(1)] + m.group(1).translate(AR2LAT) + s[m.end(1):]
        m = re.search(r'<meta name="description" content="([^"]*)"', s)
        if m and re.search(r"[٠-٩]", m.group(1)):
            s = s[:m.start(1)] + m.group(1).translate(AR2LAT) + s[m.end(1):]
        if s != o:
            fixed_digits += 1

        cm = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        if cm:
            canon = cm.group(1)
            slug = rel[:-5]
            if slug.startswith("en/"):
                ar_slug = slug[3:]
            else:
                ar_slug = slug
            target = "%s/%s" % (BASE, ar_slug) if ar_slug in twins else canon

            def _fix(mm, target=target):
                return mm.group(0) if mm.group(1) == target else '<link rel="alternate" hreflang="x-default" href="%s"' % target

            s2 = re.sub(r'<link rel="alternate" hreflang="x-default" href="([^"]+)"', _fix, s)
            if s2 != s:
                s = s2
                fixed_x += 1

        if s != o:
            f.write_text(s, encoding="utf-8")
    print("head-gate: أرقام غربية في %d صفحة، x-default اتصلح في %d صفحة" % (fixed_digits, fixed_x))


if __name__ == "__main__":
    main()
