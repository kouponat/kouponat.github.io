#!/usr/bin/env python3
"""Paragraph-level context for the Arabic/English money parity pass.

For each page it lists the Arabic paragraphs that carry a money figure the
English twin is missing, together with the English paragraph sitting at the
same position, so the English sentence can be written naturally in place.

    python3 tools/parity_ctx.py bahrain mumzworld
"""
import io, re, sys

AR = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")
CUR = r"(?:ر\.س|ريال|ريالًا|ريالا|د\.إ|درهم|درهمًا|ج\.م|جنيه|جنيهًا|SAR|AED|USD|EGP|\$)"
MONEY = re.compile(r"\d[\d,]*(?:\.\d+)?\s*" + CUR + r"|(?:" + CUR + r")\s*\d[\d,]*(?:\.\d+)?"
                   r"|(?<![\d.])\d[\d,]*\.\d{2}(?![\d])")


def paras(path):
    s = io.open(path, encoding="utf-8").read()
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S)
    out = []
    for m in re.finditer(r"<p[^>]*>(.*?)</p>", s, re.S):
        raw = m.group(1)
        out.append((m.start(), m.end(), re.sub(r"\s+", " ", re.sub("<[^>]+>", "", raw))))
    return out


def figs(text):
    out = set()
    for hit in MONEY.findall(text.translate(AR)):
        num = re.search(r"\d[\d,]*(?:\.\d+)?", hit)
        if num:
            out.add(num.group(0).replace(",", "").rstrip("0").rstrip(".") or "0")
    return out


def main(pages):
    for page in pages:
        ar, en = page + ".html", "en/" + page + ".html"
        pa, pe = paras(ar), paras(en)
        seen = set()
        for i, (_, _, text) in enumerate(pa):
            missing = figs(text) - figs(" ".join(t for _, _, t in pe))
            if not missing or not re.search(r"\d", text):
                continue
            key = tuple(sorted(missing))
            if key in seen:
                continue
            seen.add(key)
            twin = pe[i][2] if i < len(pe) else "(no twin paragraph)"
            print("=" * 70)
            print(page, "| missing in EN:", sorted(missing, key=float))
            print("  AR:", text[:400])
            print("  EN@same:", twin[:400])


if __name__ == "__main__":
    main(sys.argv[1:])
