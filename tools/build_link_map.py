#!/usr/bin/env python3
"""الربط الداخلي: كروت المتاجر في صفحات الأقسام + خريطة HTML كاملة (/sitemap).

١) كل صفحة متجر لها كارت في صفحة قسمها (عربي على العربي، إنجليزي على الإنجليزي).
   الكارت نفسه بيتأخد من أي صفحة فيها الكارت بالفعل — مفيش ماركب جديد هنا.
٢) /sitemap و /en/sitemap بيتولّدوا من ملفات الموقع نفسها: أقسام · متاجر · دول ·
   مقالات · صفحات الموقع. الروابط الكنونيكال بس، والصفحات noindex مستثناة.

المصدر الوحيد للتصنيف: data/store-categories.json.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[1]
BASE = "https://kouponat.pages.dev"
COUNTRIES = {"sa", "ae", "egypt", "kuwait", "qatar", "bahrain", "oman", "saudi", "uae"}
SKIP = {"404", "google05afa64a1959b871", "sitemap", "search", "contact"}


def cats():
    return json.loads((ROOT / "data" / "store-categories.json").read_text(encoding="utf-8"))["stores"]


def pages(lang):
    pat = "en/*.html" if lang == "en" else "*.html"
    out = {}
    for f in sorted(ROOT.glob(pat)):
        slug = f.stem
        if slug in SKIP:
            continue
        out[slug] = f
    return out


def noindex(s):
    return re.search(r'<meta[^>]+name="robots"[^>]+noindex', s, re.I) is not None


def collect_cards(lang):
    d = {}
    for f in sorted(ROOT.glob("en/*.html" if lang == "en" else "*.html")):
        s = f.read_text(encoding="utf-8")
        for m in re.finditer(r'<li><a class="st-card st-([a-z0-9-]+)".*?</li>', s, re.S):
            d.setdefault(m.group(1), m.group(0))
    return d


def add_cards(lang, pre):
    """قسم «كل متاجر القسم» في كل صفحة قسم — قائمة روابط كاملة، مصدرها store-categories.json.

    الصفحات اللي عندها شبكة كروت st-card بتكمل كروتها زي ما هي؛ القائمة دي بتضمن
    إن كل متجر موصول من قسمه مهما كان شكل الصفحة. يرجّع (عدد المتاجر الموصولة، فجوات).
    """
    store_cats = cats()
    cards = collect_cards(lang)
    linked = 0
    gaps = []
    T = {"ar": ("كل متاجر القسم", "كود خصم"), "en": ("All stores in this category", "discount code")}[lang]
    for cat in sorted({v["cat"] for v in store_cats.values()}):
        page = ROOT / pre / ("category-%s.html" % cat) if pre else ROOT / ("category-%s.html" % cat)
        if not page.exists():
            gaps.append(("no-category-page", cat))
            continue
        s = page.read_text(encoding="utf-8")
        members = sorted(sl for sl, v in store_cats.items() if v["cat"] == cat)
        lis = []
        for sl in members:
            name = None
            if sl in cards:
                m = re.search(r'<span class="st-name">([^<]+)</span>', cards[sl])
                name = m.group(1) if m else None
            name = name or sl
            lis.append('<li><a href="%s/%s%s">%s — %s</a></li>' % (BASE, pre, sl, name, T[1]))
        block = ('<!-- cat-stores:start -->\n<section class="wrap narrow sm-sec">\n<h2>%s <span class="sm-n">(%d)</span></h2>\n'
                 '<ul class="terms sm-list">%s</ul>\n</section>\n<!-- cat-stores:end -->\n') % (T[0], len(lis), "".join(lis))
        if "<!-- cat-stores:start -->" in s:
            s = re.sub(r'<!-- cat-stores:start -->.*?<!-- cat-stores:end -->\n?', block, s, flags=re.S)
        else:
            i = s.find("<footer")
            if i < 0:
                gaps.append(("no-footer", cat))
                continue
            s = s[:i] + block + s[i:]
        page.write_text(s, encoding="utf-8")
        linked += len(members)
    return linked, gaps


def h1_of(s):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
    if not m:
        return None
    t = re.sub(r"<[^>]+>", "", m.group(1))
    return re.sub(r"\s+", " ", t).strip()


def existing_labels(page_file):
    s = page_file.read_text(encoding="utf-8")
    return dict(re.findall(r'<li><a href="([^"]+)">([^<]+)</a></li>', s))


def build_sitemap(lang, pre):
    store_cats = cats()
    files = pages(lang)
    page_file = ROOT / pre / "sitemap.html" if pre else ROOT / "sitemap.html"
    shell = page_file.read_text(encoding="utf-8")
    old = existing_labels(page_file)
    cards = collect_cards(lang)

    def label(slug, f):
        url = "%s/%s%s" % (BASE, pre, slug)
        if url in old:
            return old[url]
        if slug in cards:
            m = re.search(r'<span class="st-name">([^<]+)</span>', cards[slug])
            if m:
                return m.group(1)
        t = h1_of(f.read_text(encoding="utf-8"))
        if t:
            return t[:90]
        return slug

    groups = {"stores": [], "categories": [], "countries": [], "articles": [], "pages": []}
    for slug, f in files.items():
        s = f.read_text(encoding="utf-8")
        if noindex(s):
            continue
        if slug in store_cats:
            groups["stores"].append(slug)
        elif slug.startswith("category-"):
            groups["categories"].append(slug)
        elif slug in COUNTRIES:
            groups["countries"].append(slug)
        elif "/articles/" in str(f) or slug.startswith("article-") or (ROOT / ("articles/%s.html" % slug)).exists():
            groups["articles"].append(slug)
        else:
            groups["pages"].append(slug)

    # مقالات في مجلد articles/ مش في الجذر
    art_dir = ROOT / pre / "articles" if pre else ROOT / "articles"
    arts = []
    if art_dir.exists():
        for f in sorted(art_dir.glob("*.html")):
            s = f.read_text(encoding="utf-8")
            if noindex(s):
                continue
            arts.append((f.stem, f))

    T = {
        "ar": dict(stores="المتاجر", cats="الأقسام", countries="الدول", arts="المقالات",
                   pages="صفحات الموقع", hero_crumb="الرئيسية", hero="خريطة الموقع",
                   lead="كل صفحات الموقع، مقسّمة كما هي منشورة: كل متجر في قسمه، وكل مقال في مكانه.",
                   more="كل المتاجر"),
        "en": dict(stores="Stores", cats="Categories", countries="Countries", arts="Articles",
                   pages="Site pages", hero_crumb="Home", hero="Sitemap",
                   lead="Every page on the site, grouped as published: each store under its category, each article in place.",
                   more="All stores"),
    }[lang]

    def sec(title, items):
        if not items:
            return ""
        lis = "".join('<li><a href="%s/%s%s">%s</a></li>' % (BASE, pre, sl, lb) for sl, lb in items)
        return '<section class="wrap narrow sm-sec">\n<h2>%s <span class="sm-n">(%d)</span></h2>\n<ul class="terms sm-list">%s</ul>\n</section>\n' % (
            title, len(items), lis)

    def ordered(slugs, by_cat=False):
        if by_cat:
            out = []
            for c in sorted({store_cats[s]["cat"] for s in slugs}):
                for s in sorted(slugs, key=lambda x: label(x, files[x])):
                    if store_cats[s]["cat"] == c:
                        out.append((s, label(s, files[s])))
            return out
        return [(s, label(s, files[s])) for s in sorted(slugs, key=lambda x: label(x, files[x]))]

    hero = ('<section class="phero small"><div class="wrap narrow">\n'
            '<p class="crumbs"><a href="%s/%s">%s</a> ← %s</p><h1>%s</h1>\n'
            '<p class="lead">%s</p>\n</div></section>\n') % (BASE, pre.rstrip("/"), T["hero_crumb"], T["hero"], T["hero"], T["lead"])

    body = hero
    body += sec(T["cats"], ordered(groups["categories"]))
    body += sec(T["stores"], ordered(groups["stores"], by_cat=True))
    body += sec(T["countries"], ordered(groups["countries"]))
    body += sec(T["arts"], ordered(groups["articles"]) + [(f.stem, label(f.stem, f)) for _, f in arts if f.stem not in groups["articles"]])
    body += sec(T["pages"], ordered(groups["pages"]))
    body += "<!-- site-articles:start -->\n\n<!-- site-articles:end -->\n"

    i = shell.find("<!-- site-chrome:end -->")
    j = shell.find("<footer")
    if i < 0 or j < 0:
        return 0
    i += len("<!-- site-chrome:end -->")
    new = shell[:i] + "\n" + body + "\n" + shell[j:]
    page_file.write_text(new, encoding="utf-8")
    return len(groups["stores"]) + len(groups["categories"]) + len(groups["countries"]) + len(groups["articles"]) + len(groups["pages"]) + len(arts)


def main():
    a_ar, g_ar = add_cards("ar", "")
    a_en, g_en = add_cards("en", "en/")
    n_ar = build_sitemap("ar", "")
    n_en = build_sitemap("en", "en/")
    print("link-map: كروت أقسام — عربي %d، إنجليزي %d | فجوات: %s" % (a_ar, a_en, g_ar + g_en))
    print("link-map: /sitemap — عربي %d رابط، إنجليزي %d رابط" % (n_ar, n_en))


if __name__ == "__main__":
    main()
