#!/usr/bin/env python3
"""توحيد رأس الصفحة قبل البوابة (قاعدة ٤٠، main ٢ يناير ٢٠٢٧).

المولّدات (counts · verified · updates · المقالات) بترمي أرقام هندية جوه
<title> والوصف، وبتنسى x-default على صفحات إنجليزي. البوابة بترفض الاتنين،
فالتصحيح لازم يكون خطوة في البايبلاين — مش تعديل بإيد بيتمسح في أول بناء.

١) أي رقم هندي في <title> أو <meta name="description"> بيتحوّل لغربي.
٢) hreflang="x-default" على أي صفحة بيشاور على الكنونيكال بتاعها نفسه.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
AR2LAT = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def main():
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
            def _fix(mm):
                return mm.group(0) if mm.group(1) == canon else '<link rel="alternate" hreflang="x-default" href="%s"' % canon
            s2 = re.sub(r'<link rel="alternate" hreflang="x-default" href="([^"]+)"', _fix, s)
            if s2 != s:
                s = s2
                fixed_x += 1

        if s != o:
            f.write_text(s, encoding="utf-8")
    print("head-gate: أرقام غربية في %d صفحة، x-default اتصلح في %d صفحة" % (fixed_digits, fixed_x))


if __name__ == "__main__":
    main()
