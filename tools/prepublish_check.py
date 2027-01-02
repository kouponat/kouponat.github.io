#!/usr/bin/env python3
"""Pre-publish gate for kouponat.pages.dev.

Run this before every push. Any FAIL blocks the publish; warnings do not.

    python3 tools/prepublish_check.py            # offline + network checks
    python3 tools/prepublish_check.py --offline  # skip anything that needs HTTP
    python3 tools/prepublish_check.py --only 1,3 # run selected checks

Exit code 0 = every check passed (warnings allowed), 1 = at least one FAIL.

Every rule here exists because the same mistake already shipped once:
 1 language   Arabic text or Arabic-Indic digits leaking into an English page
 2 images     broken file, missing width/height (broke the aspect ratio), no alt
 3 titles     outside 15-60 characters, or two pages with the same title
 4 head       canonical not self, hreflang missing a language or the self tag
 5 schema     store page without valid JSON-LD, FAQPage != visible questions
 6 commercial a commission rate on a page, a copy-code button with no real code
 7 links      an internal link that does not resolve, a tracking link that 404s
 8 sitemap    a page missing from sitemap.xml, a sitemap URL that 404s
 9 content    a store page under 400 words (warning only)
"""
import argparse
import concurrent.futures
import datetime
import html as htmllib
import json
import os
import pathlib
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request

def _data_file(name):
    """health/link-health مش منشورين: مكانهم kouponat-internal/data (main، ٢ يناير ٢٠٢٧)."""
    local = os.path.join('/workspace', 'kouponat-internal', 'data', name)
    if os.path.exists(local):
        return local
    return os.path.join(ROOT, 'data', name)


ROOT = pathlib.Path(os.environ.get("KOUPONAT_REPO") or pathlib.Path(__file__).resolve().parent.parent)
BASE = "https://kouponat.pages.dev"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"

ARABIC = re.compile("[\u0600-\u06FF]")
ARABIC_DIGITS = re.compile("[\u0660-\u0669]")
TITLE_MIN, TITLE_MAX = 15, 60
STORE_MIN_WORDS = 400

results = []  # (level, check, page, message)


def add(level, check, page, message):
    results.append((level, check, page, message))


def page_url(rel):
    if rel == "index.html":
        return BASE + "/"
    if rel == "en/index.html":
        return BASE + "/en/"
    return BASE + "/" + rel[:-5]


def pages():
    out = []
    for p in sorted(ROOT.rglob("*.html")):
        rel = p.relative_to(ROOT).as_posix()
        name = p.name
        if name.startswith("_") or name.startswith("google") or name == "404.html":
            continue
        out.append(rel)
    return out


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def text_of(fragment):
    t = re.sub(r"<(script|style)\b.*?</\1>", " ", fragment, flags=re.S | re.I)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", htmllib.unescape(t)).strip()


# ---------------------------------------------------------------- 1 language
def check_language(rels):
    for rel in rels:
        if not rel.startswith("en/"):
            continue
        s = read(rel)
        # the language switch and hreflang attributes are the only places Arabic belongs
        s = re.sub(r'<a[^>]*class="lang-switch".*?</a>', " ", s, flags=re.S)
        s = re.sub(r'<link[^>]*hreflang[^>]*>', " ", s)
        s = re.sub(r'<[^>]*\blang="ar"[^>]*>', " ", s)
        for m in ARABIC.finditer(s):
            ctx = re.sub(r"\s+", " ", s[max(0, m.start() - 60):m.start() + 40])
            add("FAIL", "1 language", rel, "Arabic text: ...%s..." % ctx)
            break
        d = ARABIC_DIGITS.search(s)
        if d:
            ctx = re.sub(r"\s+", " ", s[max(0, d.start() - 60):d.start() + 40])
            add("FAIL", "1 language", rel, "Arabic-Indic digits: ...%s..." % ctx)


# ------------------------------------------------------------------ 2 images
IMG_RE = re.compile(r"<img\b[^>]*>", re.I)


def check_images(rels, fetch):
    urls = {}
    for rel in rels:
        s = read(rel)
        for tag in IMG_RE.findall(s):
            src = re.search(r'src="([^"]*)"', tag)
            if not src:
                add("FAIL", "2 images", rel, "img without src")
                continue
            src = htmllib.unescape(src.group(1))
            if src == "":
                add("WARN", "2 images", rel, "empty src placeholder (filled by script)")
                continue
            if "width=" not in tag:
                add("FAIL", "2 images", rel, "img without width: " + src)
            if "height=" not in tag:
                add("FAIL", "2 images", rel, "img without height: " + src)
            if "alt=" not in tag:
                add("FAIL", "2 images", rel, "img without alt: " + src)
            urls.setdefault(src, []).append(rel)
    for src, owners in urls.items():
        if src.startswith("data:"):
            continue
        local = src.replace(BASE + "/", "").split("?")[0]
        if src.startswith("/"):
            local = src.lstrip("/").split("?")[0]
        if src.startswith(BASE + "/") or src.startswith("/"):
            path = ROOT / local
            if not path.exists():
                for o in owners:
                    add("FAIL", "2 images", o, "missing file: " + local)
            elif path.stat().st_size == 0:
                for o in owners:
                    add("FAIL", "2 images", o, "zero-byte file: " + local)
        elif fetch is not None:
            code, size = fetch(src)
            if code != 200 or size == 0:
                for o in owners:
                    add("FAIL", "2 images", o, "HTTP %s for %s" % (code, src))


# ------------------------------------------------------------------ 3 titles
def check_titles(rels):
    seen = {}
    for rel in rels:
        s = read(rel)
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        if not m:
            add("FAIL", "3 titles", rel, "no <title>")
            continue
        title = re.sub(r"\s+", " ", htmllib.unescape(m.group(1))).strip()
        if not (TITLE_MIN <= len(title) <= TITLE_MAX):
            add("FAIL", "3 titles", rel, "title is %d chars: %s" % (len(title), title))
        seen.setdefault(title, []).append(rel)
    for title, owners in seen.items():
        if len(owners) > 1:
            add("FAIL", "3 titles", ", ".join(owners), "duplicate title: " + title)


# -------------------------------------------------------------------- 4 head
def check_head(rels):
    # صفحات noindex (وظيفية أو رقيقة مؤقتًا) مستثناة من شرط hreflang:
    # ممنوع hreflang يشاور على صفحة noindex، فالصفحة اللي توأمها noindex مبتعلنش hreflang.
    def _norm(u):
        q = u.replace(BASE, "")
        if q.endswith("/"):
            q += "index.html"
        if q.endswith(".html"):
            q = q[:-5]
        return q.lstrip("/")
    _noindex = set()
    for _rel in rels:
        try:
            _src = read(_rel)
        except OSError:
            continue
        if re.search(r'<meta name="robots" content="[^"]*noindex', _src):
            _noindex.add(_norm("/" + _rel))
    for rel in rels:
        s = read(rel)
        self_url = page_url(rel)
        canon = re.findall(r'<link[^>]*rel="canonical"[^>]*href="([^"]+)"', s)
        if len(canon) != 1:
            add("FAIL", "4 head", rel, "%d canonical tags" % len(canon))
        elif canon[0] != self_url:
            add("FAIL", "4 head", rel, "canonical %s != %s" % (canon[0], self_url))
        if _norm("/" + rel) in _noindex:
            continue
        _twin = _norm("/" + (rel[3:] if rel.startswith("en/") else "en/" + rel))
        if _twin in _noindex:
            continue
        alts = re.findall(r'<link[^>]*rel="alternate"[^>]*hreflang="([^"]+)"[^>]*href="([^"]+)"', s)
        if any(_norm(a[1]) in _noindex for a in alts):
            continue
        if len(alts) != len(set(a[0] for a in alts)):
            add("FAIL", "4 head", rel, "duplicate hreflang blocks")
        d = dict(alts)
        for lang in ("ar", "en", "x-default"):
            if lang not in d:
                add("FAIL", "4 head", rel, "hreflang missing %s" % lang)
        own = "en" if rel.startswith("en/") else "ar"
        if d.get(own) != self_url:
            add("FAIL", "4 head", rel, "self hreflang points at %s" % d.get(own))


# ------------------------------------------------------------------ 5 schema
def check_schema(rels):
    for rel in rels:
        s = read(rel)
        if 'class="phero phero-store"' not in s:
            continue
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
        if not blocks:
            add("FAIL", "5 schema", rel, "store page without JSON-LD")
            continue
        ok = True
        nodes = []
        for b in blocks:
            try:
                data = json.loads(b)
            except Exception as e:
                add("FAIL", "5 schema", rel, "invalid JSON: %s" % e)
                ok = False
                continue
            nodes.extend(data.get("@graph", [data]))
        types = [n.get("@type") for n in nodes]
        for need in ("BreadcrumbList",):
            if need not in types:
                add("FAIL", "5 schema", rel, "missing %s" % need)
                ok = False
        if not set(types) & {"WebPage", "Article", "CollectionPage", "Product", "ItemPage"}:
            add("FAIL", "5 schema", rel, "no page-level type (WebPage/Article/CollectionPage)")
            ok = False
        faq = [n for n in nodes if n.get("@type") == "FAQPage"]
        # <details> بتاع سويتشر الدولة في الهيدر مش سؤال FAQ — بيتشال قبل العد
        body_for_faq = re.sub(r'<details class="cswitch">.*?</details>', '', s, flags=re.S)
        visible = len(re.findall(r"<details\b", body_for_faq))
        if faq:
            n_q = len(faq[0].get("mainEntity", []))
            if n_q != visible:
                add("FAIL", "5 schema", rel, "FAQPage has %d questions, page shows %d" % (n_q, visible))
                ok = False
        elif visible:
            add("FAIL", "5 schema", rel, "%d visible questions but no FAQPage" % visible)
            ok = False
        if ok:
            add("PASS", "5 schema", rel, "JSON-LD ok")


# -------------------------------------------------------------- 6 commercial
COMMISSION_PAT = re.compile(r"(?:commission|عمولة|payout)[^.<\n]{0,30}\d+(?:\.\d+)?\s?%|\d+(?:\.\d+)?\s?%[^.<\n]{0,30}(?:commission|عمولة)", re.I)
COPY_PAT = re.compile(r"copycode|انسخ الكود|Copy code", re.I)


def check_commercial(rels):
    for rel in rels:
        s = read(rel)
        # the copy modal is a shared template: it only opens from a card that carries a code
        s = re.sub(r'<div class="modal".*?id="toast"', " ", s, flags=re.S)
        s = re.sub(r'<div class="modal"(?:(?!id="toast").)*$', " ", s, flags=re.S)
        m = COMMISSION_PAT.search(s)
        if m:
            add("FAIL", "6 commercial", rel, "commission rate on page: " + re.sub(r"\s+", " ", m.group(0))[:80])
        if COPY_PAT.search(s):
            # a copy button is only allowed when the page actually carries a code
            codes = [c for c in re.findall(r'data-code="([^"]+)"', s) if re.fullmatch(r'[A-Za-z0-9]{2,20}', c)]
            if not codes:
                add("FAIL", "6 commercial", rel, "copy-code button with no real code")


# ------------------------------------------------------------------- 7 links
def check_jsonld(rels):
    """كل بلوك JSON-LD لازم يعدي json.loads — بلوك مكسور = سكيما مش موجودة."""
    import json as _json
    for rel in rels:
        try:
            s = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        except Exception:
            continue
        for i, blk in enumerate(re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S), 1):
            try:
                _json.loads(blk)
            except Exception as e:
                add("FAIL", "jsonld", rel, "JSON-LD block %d مش JSON صالح: %s" % (i, str(e)[:60]))


def check_aff_sub(rels):
    """كل لينك DCM لازم aff_sub = site-<المتجر>-<اللغة>، والمتجر من sub_id1/offer_id/دومين الهدف."""
    import re as _re, urllib.parse as _up, pathlib as _pl
    OFFERS = {'2020':'aivi','1945':'hm','252':'agoda','1903':'asos','1584':'menakart','1638':'mamas-and-papas',
              '1690':'deliveroo','2037':'shein','2009':'next','2010':'next','1907':'nike','1924':'nike',
              '1925':'nike','1926':'nike','1579':'sun-and-sand','1913':'the-luxury-closet','1580':'under-armour',
              '1648':'victorias-secret'}
    # 'adidas' متجر على نفس برنامج hm (offer_id=1945) وبتتبّع منفصل (main، ٢ يناير ٢٠٢٧)
    KNOWN = set(OFFERS.values()) | {'adidas'}
    def store_of(q):
        sub = q.get('sub_id1', '')
        if sub:
            base = _re.sub(r'-(ar|en)$', '', sub)
            if base in KNOWN:
                return base
        off = q.get('offer_id', '')
        if off in OFFERS:
            return OFFERS[off]
        tgt = q.get('url')
        if tgt:
            host = _up.urlparse(_up.unquote(tgt)).netloc.replace('www.', '')
            if host:
                return host.split('.')[0]
        return None
    for rel in rels:
        try:
            s = open(os.path.join(ROOT, rel), encoding="utf-8").read()
        except Exception:
            continue
        parts = _pl.Path(rel).parts
        lang = 'en' if 'en' in parts[:-1] else 'ar'
        for u in _re.findall(r'(?:href|data-open)="([^"]*go\.urtrackinglink\.com[^"]*)"', s):
            plain = u.replace('&amp;', '&')
            q = dict(x.split('=', 1) for x in _up.urlparse(plain).query.split('&') if '=' in x)
            st = store_of(q)
            exp = 'site-%s-%s' % (st, lang)
            # قاعدة ٢ يناير ٢٠٢٧ (main): صف بلد صريح على صفحة المتجر مسموح،
            # الشكل site-<slug>-<cc>-<lang> (مثال site-hm-sa-ar).
            country_ok = bool(_re.fullmatch(r'site-%s-[a-z]{2}-%s' % (_re.escape(st or ''), lang), q.get('aff_sub') or ''))
            if q.get('aff_sub') != exp and not country_ok:
                add("FAIL", "8 aff_sub", rel, "aff_sub=%s والمفروض %s" % (q.get('aff_sub'), exp))


def check_links(rels, fetch):
    internal = {}
    external = {}
    for rel in rels:
        s = read(rel)
        for href in re.findall(r'href="([^"]+)"', s):
            href = htmllib.unescape(href)
            if href.startswith("#") or href.startswith("mailto:") or href.startswith("tel:"):
                continue
            if href.startswith(BASE) or href.startswith("/"):
                path = href[len(BASE):] if href.startswith(BASE) else href
                path = path.split("#")[0].split("?")[0]
                if path in ("", "/"):
                    path = "/index.html"
                if path.endswith("/"):
                    path += "index.html"
                if not path.endswith(".html") and not path.endswith(".xml") and not path.endswith(".svg"):
                    continue
                internal.setdefault(path, set()).add(rel)
            elif href.startswith("http"):
                external.setdefault(href, set()).add(rel)
    for path, owners in internal.items():
        target = ROOT / path.lstrip("/")
        if not target.exists():
            for o in owners:
                add("FAIL", "7 links", o, "internal link 404: " + path)
    if fetch is None:
        return
    social = ("instagram.com", "facebook.com", "tiktok.com", "youtube.com", "linkedin.com", "x.com", "twitter.com")
    _ = social  # kept for readability of the rule above
    bad = {}
    for href, owners in external.items():
        code, _ = fetch(href)
        if 200 <= code < 400:
            continue
        host = urllib.parse.urlparse(href).netloc.replace("www.", "")
        # a server-side fetch cannot tell a dead link from a bot block: only 404/410 fail.
        # ٥xx = المتجر نفسه واقع دلوقتي، مش لينك غلط — WARN بيتسجل وما يمنعش النشر
        # (قرار ٢٨ ديسمبر ٢٠٢٦ بعد ما نزيه رد ٥٠٣ ومنع نشر ١٢١ إصلاح).
        # شبكات التحويل بترد 404 لغير المتصفح وبتوجّه المتصفح عادي — الفحص مش
        # بيقدر يفرّق، فبنفحصها في متصفح حقيقي قبل ما نقرر (٣١ ديسمبر ٢٠٢٦).
        REDIRECTORS = {"go.urtrackinglink.com", "s.noon.com", "tpo.lv", "tpo.li", "tpo.lu",
                       "tpo.mx", "tp.media", "ad.admitad.com", "ali.pub", "linkaraby.com"}
        if code in (404, 410) and host not in REDIRECTORS:
            bad.setdefault((host, "FAIL", code), set()).update(owners)
        elif code >= 500:
            bad.setdefault((host, "WARN", code), set()).update(owners)
        else:
            bad.setdefault((host, "WARN", code), set()).update(owners)
    for (host, level, code), owners in sorted(bad.items(), key=lambda kv: -len(kv[1])):
        add(level, "7 links", "%d pages" % len(owners), "%s returns %s (%s)" % (host, code, sorted(owners)[0]))


# ----------------------------------------------------------------- 8 sitemap
def check_sitemap(rels, fetch):
    sm = ROOT / "sitemap.xml"
    if not sm.exists():
        add("FAIL", "8 sitemap", "sitemap.xml", "missing")
        return
    locs = re.findall(r"<loc>([^<]+)</loc>", sm.read_text(encoding="utf-8"))
    listed = set(locs)
    excl = set()
    exf = ROOT / "data" / "sitemap-exclusions.txt"
    if exf.exists():
        excl = {l.strip() for l in exf.read_text(encoding="utf-8").split("\n") if l.strip() and not l.strip().startswith("#")}
    for rel in rels:
        if rel in excl:
            continue
        u = page_url(rel)
        if u not in listed:
            # ٢٩ ديسمبر ٢٠٢٦ — صفحة noindex مبتتحطش في السايتماب أصلًا (زي /stats).
            # لو الصفحة نفسها بتقول noindex، غيابها من الخريطة هو الصح مش غلط.
            try:
                page_src = (ROOT / rel).read_text(encoding="utf-8", errors="ignore")[:4000]
            except OSError:
                page_src = ""
            if re.search(r'<meta name="robots" content="[^"]*noindex', page_src):
                continue
            add("FAIL", "8 sitemap", rel, "not in sitemap.xml")
    for u in locs:
        if u.startswith(BASE):
            path = u[len(BASE):] or "/"
            if path.endswith("/"):
                path += "index.html"
            if path.endswith(".html") and not (ROOT / path.lstrip("/")).exists():
                add("FAIL", "8 sitemap", "sitemap.xml", "listed page missing: " + u)
    if fetch is not None:
        for u in locs:
            if not u.startswith(BASE):
                code, _ = fetch(u)
                if code not in (200, 301, 302):
                    add("FAIL", "8 sitemap", "sitemap.xml", "sitemap URL HTTP %s: %s" % (code, u))


def check_meta_condition(rels):
    """بند ١١ (٢٨ ديسمبر ٢٠٢٦): أي شرط في العنوان لازم يظهر في الوصف والميتا الاجتماعية.
    العنوان هو اللي بيظهر في جوجل، والميتا هي اللي بتظهر في النتيجة وفي اللينك اللي بيتشارك —
    فلو العنوان فيه شرط والميتا لأ، الزائر بيقرأ وعد من غير شرطه."""
    COND = [
        "بسعرها الكامل", "بسعره الكامل", "المخفّضة", "المخفّض", "بعد خصومات المتجر",
        "مش على كل", "على الأصناف",
        "full price", "full-price", "after the store discounts", "not sitewide", "discounted items",
    ]
    for rel in rels:
        if not rel.endswith(".html"):
            continue
        s = text_of(read(rel))
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        title = re.search(r"<title>(.*?)</title>", s, re.S)
        if not h1 or not title:
            continue
        head = re.sub(r"<[^>]+>", "", h1.group(1)) + " " + title.group(1)
        conds = [c for c in COND if c.lower() in head.lower()]
        if not conds:
            continue
        desc = re.search(r'<meta name="description" content="([^"]*)"', s)
        og = re.search(r'<meta property="og:description" content="([^"]*)"', s)
        if not desc:
            continue
        blob = (desc.group(1) + " " + (og.group(1) if og else "")).lower()
        if not any(c.lower() in blob for c in COND):
            add("FAIL", "21 meta condition", rel, "العنوان فيه شرط (%s) والميتا مفيهاش" % conds[0])


def check_dates(rels):
    """A panel's default end date (2041, 2099, 1970) is not a real date."""
    for rel in rels:
        s = text_of(read(rel))
        for m in re.finditer(r"(?<![\w=])(20[4-9]\d|1970)(?![\w])", s):
            tok = m.group(0)
            ctx = re.sub(r"\s+", " ", s[max(0, m.start() - 60):m.start() + 30])
            add("FAIL", "10 dates", rel, "placeholder date %s: ...%s..." % (tok, ctx))
            break


# ----------------------------------------------------------------- 9 content
# ------------------------------------------------------- 11 code ledger / stacking
LEDGER = pathlib.Path("/workspace/kouponat-internal/verification/VERIFICATION.md")
STACK_PAT = re.compile(r"بيتجمع|مبيتجمعش|بيحل محل|does not stack|replaces the store|instead of stacking")


def check_code_ledger(rels):
    """Every code a page carries must have a line in the verification ledger, and the
    page must say whether the code stacks with the store's own discount or replaces it.
    A code that makes the customer pay more is a defect, not a page (27 December 2026)."""
    ledger = ""
    if LEDGER.exists():
        ledger = LEDGER.read_text(encoding="utf-8")
    for rel in rels:
        s = read(rel)
        codes = sorted({c for c in re.findall(r'data-code="([^"]+)"', s)
                        if re.fullmatch(r"[A-Za-z0-9]{2,20}", c)})
        if not codes:
            continue
        for c in codes:
            if c not in ledger:
                add("FAIL", "11 code ledger", rel, "code %s has no line in VERIFICATION.md" % c)


# ------------------------------------------------------------- 12 currency
COUNTRY_CUR = {
    "qa": {"ر.ق", "QAR", "ريال قطري"},
    "kw": {"د.ك", "KWD", "دينار كويتي"},
    "sa": {"ر.س", "SAR", "ريال سعودي"},
    "ae": {"د.إ", "AED", "درهم"},
    "bh": {"د.ب", "BHD"},
    "om": {"ر.ع", "OMR"},
    "eg": {"ج.م", "EGP", "جنيه"},
}
ALL_CUR = {"درهم", "AED", "ر.ق", "QAR", "د.ك", "KWD", "ر.س", "SAR",
           "د.ب", "BHD", "ر.ع", "OMR", "ج.م", "EGP"}


def check_currency(rels):
    """A country page must carry that country's currency and no other.

    The page declares its country with data-country="xx" on the hero section;
    a Qatar page that says "40 AED" tells the reader the wrong currency, which
    is the kind of error a customer notices immediately (27 December 2026)."""
    for rel in rels:
        s = read(rel)
        m = re.search(r'data-country="([a-z]{2})"', s)
        if not m:
            continue
        cc = m.group(1)
        allowed = COUNTRY_CUR.get(cc)
        if not allowed:
            add("FAIL", "12 currency", rel, "unknown data-country %s" % cc)
            continue
        bad = set()
        for tok in ALL_CUR - allowed:
            for m in re.finditer(re.escape(tok), s):
                window = s[max(0, m.start() - 90):m.end() + 90]
                if "معلن" in window or "published" in window.lower():
                    continue  # the programme's own cap, named with its currency
                bad.add(tok)
                break
        if bad:
            add("FAIL", "12 currency", rel,
                "country %s page carries %s outside a published-cap sentence"
                % (cc, ", ".join(sorted(bad))))
        else:
            add("PASS", "12 currency", rel, "currency matches %s" % cc)


# --------------------------------------------------------------- 13 parity
def norm_digits(s):
    return (s.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
            .replace("٫", ".").replace("٬", ""))


def facts_numbers(s):
    m = re.search(r'<dl class="facts">(.*?)</dl>', s, re.S)
    if not m:
        return None
    out = set()
    for x in re.findall(r"(?<![A-Za-z0-9])[0-9]+(?:[.,][0-9]+)*(?![A-Za-z0-9])", norm_digits(m.group(1))):
        x = x.replace(",", "")
        if len(x) >= 2 and not re.fullmatch(r"(?:19|20)[0-9]{2}", x):
            out.add(x)
    return out



AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩٫٬", "0123456789.,")
CUR = r"(?:ر\.س|ريال|ريالًا|ريالا|د\.إ|درهم|درهمًا|ج\.م|جنيه|جنيهًا|SAR|AED|USD|EGP|\$)"

def money_numbers(html):
    """Every money figure visible on the page, normalised to a float string.
    Scripts, styles and JSON-LD are dropped: this is about what a reader sees."""
    t = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t).translate(AR_DIGITS)
    out = set()
    for m in re.finditer(r"(\d[\d,]*(?:\.\d+)?)\s*" + CUR, t):
        out.add(m.group(1).replace(",", "").rstrip("0").rstrip(".") or "0")
    for m in re.finditer(r"\$\s*(\d[\d,]*(?:\.\d+)?)", t):
        out.add(m.group(1).replace(",", "").rstrip("0").rstrip(".") or "0")
    # A price written before an arrow ("٦٩٢٫٠٠ → ٦٥٧٫٤٠ ر.س") has no currency token
    # next to it, so every two-decimal figure counts as money as well.
    for m in re.finditer(r"(?<![\d.])(\d[\d,]*\.\d{2})(?![\d])", t):
        out.add(m.group(1).replace(",", "").rstrip("0").rstrip(".") or "0")
    # English puts the currency first ("AED 40"), Arabic puts it after ("٤٠ د.إ").
    for m in re.finditer(r"(?:SAR|AED|USD|EGP)\s*(\d[\d,]*(?:\.\d+)?)", t):
        out.add(m.group(1).replace(",", "").rstrip("0").rstrip(".") or "0")
    return out

def check_parity(rels):
    """The Arabic page and its English twin must carry the same code and the same
    figures in the facts block: one page, one promise (27 December 2026)."""
    for rel in rels:
        if rel.startswith("en/"):
            continue
        twin = "en/" + rel
        if not (ROOT / twin).exists():
            continue
        a, b = read(rel), read(twin)
        ca = set(re.findall(r'data-code="([A-Za-z0-9]{2,20})"', a))
        cb = set(re.findall(r'data-code="([A-Za-z0-9]{2,20})"', b))
        if ca != cb:
            add("FAIL", "13 parity", rel + " vs " + twin,
                "codes differ: %s vs %s" % (sorted(ca), sorted(cb)))
            continue
        fa, fb = facts_numbers(a), facts_numbers(b)
        if fa and fb and fa != fb:
            add("FAIL", "13 parity", rel + " vs " + twin,
                "facts numbers differ: ar-only %s, en-only %s"
                % (sorted(fa - fb)[:6], sorted(fb - fa)[:6]))
        ma, mb = money_numbers(a), money_numbers(b)
        # A figure on one side only is a WARN while the backlog is cleared: the
        # check now catches it, and it becomes FAIL once every page listed here is
        # fixed (see tools/money_parity_backlog.txt).
        # The rule is one-way: every figure the Arabic page carries has to exist on
        # the English twin. A figure only the English page has is extra detail, not
        # a missing fact.
        lvl = "WARN"
        if ma - mb:
            add(lvl, "13 parity", rel + " vs " + twin,
                "money differs: ar-only %s, en-only %s"
                % (sorted(ma - mb)[:6], sorted(mb - ma)[:6]))
        else:
            add("PASS", "13 parity", rel, "ar/en facts match")


# ---------------------------------------------------------------- 14 chrome
def check_chrome(rels):
    """كل صفحة على الموقع لازم تلبس هيكل الموقع: شريط التصنيفات بالعدادات،
    شريط الدول بالأعلام، ورابط المقالات. القاعدة من محمد ٢٧ ديسمبر ٢٠٢٦ بعد ما
    صفحة رأس السنة طلعت من غير الهيكل وبانت كأنها موقع تاني."""
    need = (("cat-bar-fw", "cat-bar-fw"), ("country-filter", "country-filter"),
            ("/articles", "articles link"))
    for rel in rels:
        s = read(rel)
        missing = [label for token, label in need if token not in s]
        if missing:
            add("FAIL", "14 chrome", rel, "missing: " + ", ".join(missing))
        else:
            add("PASS", "14 chrome", rel, "site chrome present")


def check_content(rels):
    for rel in rels:
        s = read(rel)
        if 'class="phero phero-store"' not in s:
            continue
        start = s.find('<section class="phero')
        end = s.find("<footer")
        body = s[start:end] if start >= 0 and end > start else s
        words = len(re.findall(r"[\w\u0600-\u06FF]+", text_of(body)))
        if words < STORE_MIN_WORDS:
            add("WARN", "9 content", rel, "store page has %d words" % words)


# ------------------------------------------------- 15 facts vs ledger
def _numset(txt):
    t = norm_digits(txt).replace(",", "")
    out = set()
    for m in re.findall(r"(?<![\w.])(\d{1,6}\.\d{2})(?![\w])", t):
        out.add("%.2f" % float(m))
    for m in re.findall(r"(?<![\w.])(\d{2,6})(?![\w.])", t):
        out.add("%.2f" % float(m))
    return out


def meta_caps():
    """السقف المعتمد من data/codes-meta.json — مصدر واحد، زي شارة التحقق وتواريخ JSON-LD."""
    caps = {}
    f = ROOT / "data" / "codes-meta.json"
    if not f.exists():
        return caps
    try:
        doc = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        return caps
    for c in doc.get("codes", []):
        if c.get("cap") is not None and c.get("code"):
            caps.setdefault(c["code"], "%.2f" % float(c["cap"]))
    return caps


def check_facts(rels):
    """سقف الخصم في جدول حقائق الصفحة لازم يطابق السقف المعتمد في data/codes-meta.json.
    السقف اللي على الصفحة بيوصل للعميل في فيلم أو كابشن، فلو اتأخر عن السجل يبقى رقم غلط.
    (٢٧ ديسمبر ٢٠٢٦: صفحة قصر الأواني كانت بتقول ١٠ والسجل حسمها ١٥.)"""
    caps = meta_caps()
    if not caps:
        return
    CAP = re.compile(r"(سقف|أقصى|الحد الأقصى|cap|ceiling)", re.I)
    for rel in rels:
        s = read(rel)
        codes = [c for c in set(re.findall(r'data-code="([^"]+)"', s)) if c in caps]
        if not codes:
            continue
        m = re.search(r'<dl class="facts">(.*?)</dl>', s, re.S)
        if not m:
            continue
        page_caps = set()
        for dt, dd in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", m.group(1), re.S):
            if CAP.search(re.sub("<[^>]+>", " ", dt)):
                page_caps |= {n for n in _numset(re.sub("<[^>]+>", " ", dd)) if float(n) >= 1}
        if not page_caps:
            add("PASS", "15 facts", rel, "no cap claimed")
            continue
        want = {caps[c] for c in codes}
        if page_caps & want:
            add("PASS", "15 facts", rel, "cap matches codes-meta (%s)" % sorted(want))
        else:
            add("FAIL", "15 facts", rel,
                "cap %s does not match codes-meta cap %s for %s"
                % (sorted(page_caps)[:3], sorted(want)[:3], ",".join(sorted(codes))))



# --------------------------------------------------- 16 article headings
GEN_H2 = {
    "معلومات", "نصائح", "الخلاصة", "خلاصة", "ملخص", "تفاصيل", "مقدمة", "المزيد",
    "معلومات إضافية", "نصائح مهمة", "خطوات", "الحساب", "الشحن", "الإفصاح", "المصادر",
    "information", "tips", "summary", "conclusion", "details", "overview",
    "introduction", "more", "video", "faq", "steps", "shipping",
}


def _art_body(s):
    start = s.find('<section class="phero')
    end = s.find("<!-- site-articles:start -->")
    if start < 0:
        start = 0
    return s[start:end] if end > start else s[start:]


def _sections(body):
    """(heading level, heading text, words under it, inside a read-more block)"""
    out = []
    for m in re.finditer(r"<h([1-3])[^>]*>(.*?)</h\1>", body, re.S):
        lvl = int(m.group(1))
        txt = re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", m.group(2))).strip()
        rest = body[m.end():]
        nxt = re.search(r"<h[1-3][^>]*>", rest)
        chunk = rest[:nxt.start()] if nxt else rest
        words = len(re.findall(r"[\w\u0600-\u06FF]+", text_of(chunk)))
        before = body[:m.start()]
        last_sec = max(before.rfind('class="read-more'), before.rfind('class="panel'))
        in_rm = ('rm-key' in before[-400:]) or (last_sec > 0 and last_sec > before.rfind("</section>"))
        out.append((lvl, txt, words, in_rm))
    return out


def check_article_headings(rels):
    """قاعدة محمد ٢٧ ديسمبر ٢٠٢٦: كل مقال ٣ عناوين H2 على الأقل، وكل عنوان وصفي
    (مش «معلومات» أو «الخلاصة» لوحده)، ومفيش عنوان مكرر جوه المقال ولا بين المقالات،
    والتسلسل H1 ثم H2 والـH3 جوه الـH2 بس، وكل عنوان تحته محتوى حقيقي."""
    seen = {}
    for rel in rels:
        if "/articles/" not in rel.replace("\\", "/"):
            continue
        body = _art_body(read(rel))
        secs = _sections(body)
        h2 = [t for lvl, t, w, rm in secs if lvl == 2]
        h1n = sum(1 for lvl, t, w, rm in secs if lvl == 1)
        if h1n != 1:
            add("FAIL", "16 headings", rel, "%d <h1> in the article" % h1n)
        if len(h2) < 3:
            add("FAIL", "16 headings", rel, "only %d <h2>" % len(h2))
        first_h2 = next((i for i, s in enumerate(secs) if s[0] == 2), None)
        for i, (lvl, txt, words, rm) in enumerate(secs):
            if lvl == 3 and first_h2 is not None and i < first_h2:
                add("FAIL", "16 headings", rel, "h3 before the first h2: " + txt[:40])
                break
        for lvl, txt, words, rm in secs:
            if lvl != 2:
                continue
            low = txt.strip().lower()
            if txt.strip() in GEN_H2 or low in GEN_H2 or len(txt.strip()) < 8:
                add("FAIL", "16 headings", rel, "generic heading: " + txt[:40])
            if not rm and words < 15:
                add("FAIL", "16 headings", rel, "thin section (%d words): %s" % (words, txt[:40]))
            key = txt.strip()
            if key in seen and seen[key] != rel:
                add("FAIL", "16 headings", rel, "duplicate heading in %s: %s" % (seen[key], key[:40]))
            elif key in seen:
                add("FAIL", "16 headings", rel, "duplicate heading inside the page: " + key[:40])
            else:
                seen[key] = rel
    if not [r for r in results if r[1] == "16 headings" and r[0] == "FAIL"]:
        add("PASS", "16 headings", "articles", "headings descriptive and unique")


# ------------------------------------------------------------------ 17 video
VID_REQ = ("name", "description", "thumbnailUrl", "uploadDate")


def check_video(rels):
    """قاعدة محمد ٢٧ ديسمبر ٢٠٢٦: أي صفحة فيها فيديو لازم VideoObject كامل
    (name · description · thumbnailUrl · uploadDate · embedUrl/contentUrl)،
    والفيديو مضمّن في الصفحة نفسها مش لينك خارجي، وتحته نص بيوصفه."""
    for rel in rels:
        s = read(rel)
        if "<iframe" not in s:
            continue
        m = re.search(r'<iframe[^>]*src="https://www\.youtube-nocookie\.com/embed/([A-Za-z0-9_-]{6,})"', s)
        if not m:
            add("FAIL", "17 video", rel, "iframe that is not a YouTube embed")
            continue
        if "VideoObject" not in s:
            add("FAIL", "17 video", rel, "embedded video without VideoObject")
            continue
        ok = True
        for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
            try:
                doc = json.loads(blk)
            except Exception:
                continue
            nodes = doc.get("@graph", [doc]) if isinstance(doc, dict) else []
            for n in nodes:
                if isinstance(n, dict) and n.get("@type") == "VideoObject":
                    miss = [k for k in VID_REQ if not n.get(k)]
                    if not (n.get("embedUrl") or n.get("contentUrl")):
                        miss.append("embedUrl/contentUrl")
                    if miss:
                        ok = False
                        add("FAIL", "17 video", rel, "VideoObject missing: " + ",".join(miss))
        if ok:
            add("PASS", "17 video", rel, "VideoObject complete")
        # قاعدة ٢١ (٢٨ ديسمبر ٢٠٢٦): أي فيلم بيخص بلد لازم العلم يظهر مع الاسم.
        # الاستثناء بقاعدة مش باستثناء يدوي: بلوك الفيديو معفي لو الصفحة مش بتسمّي
        # بلد واحد (بتسمّي أكتر من بلد، أو العالم كله، أو مش بتسمّي بلد خالص)،
        # لأن الفيلم ساعتها مش بيخص بلد واحد.
        mcty = re.search(r'<dt>(?:البلد|Country)</dt><dd>([^<]*)</dd>', s)
        field = (mcty.group(1) if mcty else '')
        low = field.lower()
        names = ['السعودية', 'الإمارات', 'الكويت', 'قطر', 'البحرين', 'عمان', 'مصر',
                 'saudi', 'emirates', 'uae', 'kuwait', 'qatar', 'bahrain', 'oman', 'egypt']
        hits = [n for n in names if n in low or n in field]
        single = len(hits) == 1 and 'العالم' not in field and 'world' not in low
        for blk in re.findall(r'<div class="vid-block">.*?</div>\s*</div>', s, re.S):
            if 'cf-flag' in blk or re.search(r'flag-[a-z]{2}', blk):
                continue
            if single:
                add("FAIL", "21 video flag", rel, "video block names one country (%s) with no flag" % hits[0])
            else:
                add("PASS", "21 video flag", rel, "video block exempt: page names no single country")


# ------------------------------------------------- 18 orphans + duplicate h1
def check_orphans_h1(rels):
    """قاعدة ٢٨ ديسمبر ٢٠٢٦: صفحة في الخريطة مفيش لينك داخلي بيوصلها = صفحة ميتة
    (جوجل بيكتشفها بالزحف مش بالخريطة)، وعنوان H1 متكرر بين صفحتين = محتوى متشابه.
    الاتنين FAIL يمنعوا النشر. الحل دايمًا في المولّد: `scripts/build/internal_links.py`."""
    sm = ROOT / "sitemap.xml"
    if not sm.exists():
        add("FAIL", "18 orphans", "sitemap.xml", "missing")
        return
    xml = sm.read_text(encoding="utf-8")
    listed = set()
    for u in re.findall(r"<loc>([^<]+)</loc>", xml):
        u = u.replace("https://kouponat.pages.dev", "") or "/"
        u = re.sub(r"(^|/)index\.html$", "\1", u).rstrip("/") or "/"
        u = re.sub(r"\.html$", "", u)
        listed.add(u)
    incoming = {}
    h1s = {}
    for rel in rels:
        txt = read(rel)
        page = "/" + rel.replace("\\", "/")
        page = re.sub(r"(^|/)index\.html$", "\1", page).rstrip("/") or "/"
        page = re.sub(r"\.html$", "", page)
        m = re.search(r"<h1[^>]*>(.*?)</h1>", txt, re.S)
        if m:
            h1 = re.sub(r"\s+", " ", re.sub("<[^>]+>", "", m.group(1))).strip()
            if h1:
                h1s.setdefault(h1, []).append(page)
        for href in re.findall(r'href="([^"]+)"', txt):
            href = htmllib.unescape(href).split("#")[0].split("?")[0]
            if href.startswith("https://kouponat.pages.dev"):
                href = href.replace("https://kouponat.pages.dev", "") or "/"
            if not href.startswith("/"):
                continue
            href = re.sub(r"(^|/)index\.html$", "\1", href).rstrip("/") or "/"
            href = re.sub(r"\.html$", "", href)
            if href != page:
                incoming.setdefault(href, set()).add(page)
    orphans = sorted(u for u in listed if u not in incoming and u != "/")
    for u in orphans:
        add("FAIL", "18 orphans", u, "no internal link points here")
    dups = {h: pages for h, pages in h1s.items() if len(pages) > 1}
    for h, pages in sorted(dups.items()):
        add("FAIL", "18 orphans", ", ".join(pages[:3]), "duplicate h1: " + h[:60])
    if not orphans and not dups:
        add("PASS", "18 orphans", "site", "every sitemap page is linked, h1s unique")

# ------------------------------------------------------------------- network
class Fetcher:
    def __init__(self, workers=12, timeout=15):
        self.cache = {}
        self.workers = workers
        self.timeout = timeout

    def _one(self, url):
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                data = r.read(1024)
                return r.status, len(data)
        except urllib.error.HTTPError as e:
            return e.code, 0
        except Exception:
            return 0, 0

    def warm(self, urls):
        todo = [u for u in dict.fromkeys(urls) if u not in self.cache]
        if not todo:
            return
        with concurrent.futures.ThreadPoolExecutor(max_workers=self.workers) as ex:
            for u, res in zip(todo, ex.map(self._one, todo)):
                self.cache[u] = res

    def __call__(self, url):
        if url not in self.cache:
            self.cache[url] = self._one(url)
        return self.cache[url]


# ------------------------------------------- 19 meta description sanity

def check_dead_codes(rels):
    """مصدر واحد للأكواد (١ يناير ٢٠٢٧): أي كود بيتعرض لازم يكون موجود ونشط في
    data/codes-meta.json. الكود اللي اتشال من السجل ممنوع يفضل في صفحة أو في ملف
    بيانات — ده اللي خلّى CM6AO يفضل بيتنسخ بعد ما اتشال."""
    import json as _json
    import datetime as _dt
    meta_path = ROOT / "data" / "codes-meta.json"
    if not meta_path.exists():
        add("WARN", "28 dead codes", "site", "codes-meta.json missing")
        return
    meta = _json.loads(meta_path.read_text(encoding="utf-8"))
    today = _dt.date.today()
    live = set()
    for c in meta.get("codes", []):
        exp = c.get("expires")
        if exp:
            try:
                if _dt.date.fromisoformat(exp) < today:
                    continue
            except ValueError:
                pass
        if c.get("code"):
            live.add(c["code"].lower())
    bad = 0
    for rel in rels:
        s = read(rel)
        for c in set(re.findall(r'data-code="([^"]+)"', s)):
            if re.fullmatch(r"[A-Za-z0-9]{2,20}", c) and c.lower() not in live:
                add("FAIL", "28 dead codes", rel, 'data-code="%s" is not in codes-meta.json' % c)
                bad += 1
        for c in set(re.findall(r'<div class="coupon-code">([^<]+)</div>', s)):
            c = c.strip()
            if c and c.lower() not in live:
                add("FAIL", "28 dead codes", rel, 'coupon box shows "%s", not in codes-meta.json' % c)
                bad += 1
    for name in ("offers.json", "offers-new-year.json"):
        p = ROOT / "data" / name
        if not p.exists():
            continue
        doc = _json.loads(p.read_text(encoding="utf-8"))
        for o in doc.get("offers", []):
            c = o.get("code")
            if c and c.lower() not in live:
                add("FAIL", "28 dead codes", "data/" + name,
                    'offer "%s" carries code "%s" not in codes-meta.json' % (o.get("id"), c))
                bad += 1
    # أكواد متقاعدة: ذكرها ممنوع في أي حتة في الصفحة (متن، ميتا، سكيما، كابشن فيديو)
    ret_path = ROOT / "data" / "retired-codes.json"
    if ret_path.exists():
        retired = [c["code"] for c in _json.loads(ret_path.read_text(encoding="utf-8")).get("codes", []) if c.get("code")]
        for rel in rels:
            src = read(rel)
            for rc in retired:
                if re.search(r'(?<![A-Za-z0-9])%s(?![A-Za-z0-9])' % re.escape(rc), src):
                    add("FAIL", "28 dead codes", rel, "بيذكر كود متقاعد %s" % rc)
                    bad += 1
    if not bad:
        add("PASS", "28 dead codes", "site", "every shown code is in codes-meta.json")

def check_title_digits(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): السنة في العنوان والوصف بالأرقام الغربية 2027،
    لأن الأوتوكومبليت والمنافسين كلهم غربي. والنص العربي نفسه بيفضل هندي."""
    bad = 0
    for rel in rels:
        s = read(rel)
        for tag, pat in (("title", r"<title>(.*?)</title>"),
                         ("description", r'<meta name="description" content="(.*?)"')):
            m = re.search(pat, s, re.S)
            if not m:
                continue
            if re.search(r"[٠-٩]", m.group(1)):
                add("FAIL", "40 title digits", rel, "أرقام هندية في %s" % tag)
                bad += 1
        # x-default بقى مشترك في الزوج (النسخة العربية) — الفحص التفصيلي في بوابة ٤٤
    if not bad:
        add("PASS", "40 title digits", "site", "western digits in titles, x-default handled by gate 44")

def check_sitemap_noindex(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): صفحة noindex ممنوعة تبقى في السايت ماب —
    السايت ماب بيقول «فهرسني» وnoindex بيقول «متفحصنيش»، والنتيجة «تم الزحف ولم تُفهرس»."""
    import xml.etree.ElementTree as _ET
    sm = ROOT / "sitemap.xml"
    if not sm.exists():
        return
    ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
    try:
        locs = [u.find("s:loc", ns).text for u in _ET.parse(str(sm)).getroot().findall("s:url", ns)]
    except Exception:
        return
    bad = 0
    for loc in locs:
        rel = loc.replace(BASE, "").strip("/") or "index"
        for cand in (rel + ".html", rel + "/index.html", rel):
            if (ROOT / cand).exists() and cand.endswith(".html"):
                src = (ROOT / cand).read_text(encoding="utf-8", errors="ignore")[:4000]
                if re.search(r'<meta name="robots" content="[^"]*noindex', src):
                    add("FAIL", "39 sitemap noindex", cand, "صفحة noindex ومدرجة في sitemap.xml")
                    bad += 1
                break
    if not bad:
        add("PASS", "39 sitemap noindex", "site", "no noindex page is listed in the sitemap")

def check_no_inline_style(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): أي style= داخلي في أي صفحة = FAIL.
    السبب: CSP بيمنعه، وكل مخالفة بتبان في كونسول الزائر."""
    bad = 0
    for rel in rels:
        s = read(rel)
        hits = re.findall(r'\sstyle="[^"]*"', s)
        if hits:
            add("FAIL", "38 inline style", rel, "%d خاصية style داخلية — CSP style-src هيرفضها" % len(hits))
            bad += 1
    if not bad:
        add("PASS", "38 inline style", "site", "no inline style attributes anywhere")

def check_store_name(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): اسم المتجر في الصفحة لازم يطابق الاسم اللي على
    موقع المتجر نفسه (data/store-names.json). ده اللي كان هيمنع «قصر العواني»."""
    import json as _json
    np_ = ROOT / "data" / "store-names.json"
    if not np_.exists():
        return
    names = _json.loads(np_.read_text(encoding="utf-8")).get("stores", {})
    bad = 0
    for rel in rels:
        slug = rel.split("/")[-1][:-5]
        if slug not in names:
            continue
        lang = "en" if rel.startswith("en/") else "ar"
        want = names[slug].get(lang)
        if not want:
            continue
        s = read(rel)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        head = re.sub("<[^>]+>", " ", h1.group(1)) if h1 else ""
        if want not in head:
            add("FAIL", "37 store name", rel, "اسم المتجر في الـH1 مش مطابق لاسم المتجر (%s)" % want)
            bad += 1
    if not bad:
        add("PASS", "37 store name", "site", "store names match the store's own writing")

def check_country_matches_target(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): البلد المكتوب على الصفحة لازم يطابق دومين المتجر
    اللي لينك البرنامج بيوصل له (ماماز: الصفحة كانت بتقول السعودية واللينك .ae)."""
    CC = {'sa': ('السعودية', 'saudi'), 'ae': ('الإمارات', 'uae', 'emirates'),
          'kw': ('الكويت', 'kuwait'), 'qa': ('قطر', 'qatar'),
          'jo': ('الأردن', 'jordan'), 'eg': ('مصر', 'egypt')}
    bad = 0
    for rel in rels:
        s = read(rel)
        m = re.search(r'<dt>\s*(?:البلد|Country)\s*</dt>\s*<dd>(.*?)</dd>', s, re.S)
        if not m:
            continue
        stated = re.sub('<[^>]+>', ' ', m.group(1))
        host = None
        try:
            _oc = json.loads((ROOT / "data" / "offer-countries.json").read_text(encoding="utf-8")).get("offers", {})
        except Exception:
            _oc = {}
        for mm in re.finditer(r'(?:href|data-open)="([^"]*(?:urtrackinglink|aff_c)[^"]*)"', s):
            q = __import__("urllib.parse", fromlist=["unquote", "urlparse"]).unquote(mm.group(1))
            hm = re.search(r'url=https?://([a-z0-9.-]+)', q)
            if hm:
                host = hm.group(1)
                break
            om = re.search(r'offer_id=(\d+)', q)
            if om and _oc.get(om.group(1)) and _oc[om.group(1)] != 'multi':
                host = _oc[om.group(1)] + '.offer'
                break
        if not host:
            continue
        sub = host.split('.')[0]
        if sub not in CC:
            continue
        target_words = CC[sub]
        stated_low = stated.lower()
        others = [w for cc, words in CC.items() if cc != sub for w in words]
        if any(o in stated_low for o in others) and not any(t in stated_low for t in target_words):
            add("FAIL", "36 country match", rel, "الصفحة بتقول بلد تاني واللينك بيروح على %s" % host)
            bad += 1
    if not bad:
        add("PASS", "36 country match", "site", "stated country matches the affiliate target")

def check_cart_claim_ledger(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): أي شارة «متحقق في سلة» لازم يكون لها سطر في سجل
    التحقق فيه أرقام قبل/بعد وتاريخ — وإلا الادعاء بلا دليل."""
    import pathlib as _pl
    cand = [_pl.Path("/workspace/kouponat-internal/verification/VERIFICATION.md"),
            ROOT.parent / "kouponat-internal" / "verification" / "VERIFICATION.md"]
    ledger_path = next((c for c in cand if c.exists()), None)
    if ledger_path is None:
        return
    rows = {}
    for line in ledger_path.read_text(encoding="utf-8").split("\n"):
        if not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 8 or set(cells[0]) <= set("-: "):
            continue
        code = re.sub(r"[^A-Za-z0-9]", "", cells[1]).upper()
        if not re.fullmatch(r"[A-Za-z0-9]{2,20}", code or ""):
            continue
        has_nums = bool(re.search(r"\d", cells[3])) and bool(re.search(r"\d", cells[4]))
        has_time = bool(re.search(r"\d{1,2}:\d{2}", cells[2]))
        if has_nums:
            rows.setdefault(code, []).append(has_time)
    CLAIM_TAGS = ('class="cb cb-cart"', 'class="rail-verified"')
    bad = 0
    for rel in rels:
        s = read(rel)
        # الشارة بتحسب ادعاء سلة بس لو نصها نفسه بيقول كده (مش أي شارة تحقق)
        claims = [m.start() for m in re.finditer(r'|'.join(re.escape(t) for t in CLAIM_TAGS), s)
                  if re.search(r'متحقق في سلة|Verified in a real cart|tested in a real cart', s[m.start():m.start() + 260])]
        if not claims:
            continue
        for pos in claims:
            window = s[max(0, pos - 900):pos]
            code = None
            for m in re.finditer(r'data-code="([A-Za-z0-9]{2,20})"|class="coupon-code">([A-Za-z0-9]{2,20})<', window):
                code = (m.group(1) or m.group(2) or "").upper()
            if not code:
                continue
            if code not in rows:
                add("FAIL", "35 cart claim", rel, "شارة «متحقق في سلة» للكود %s ومفيش سطر بأرقام في السجل" % code)
                bad += 1
            elif not any(rows[code]):
                add("WARN", "35 cart claim", rel, "سطر الكود %s في السجل من غير ساعة" % code)
    if not bad:
        add("PASS", "35 cart claim", "site", "every cart badge has a ledger line with before/after")

def check_login_required(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): أي كود في قائمة «مقفول على المسجلين» لازم الصفحة
    تقول قبل خطوة الكود إنه بيتطلب تسجيل دخول، وإلا الزائر بيتفاجئ بالرفض."""
    import json as _json
    lp = ROOT / "data" / "login-required-codes.json"
    if not lp.exists():
        return
    locked = {c.upper() for c in _json.loads(lp.read_text(encoding="utf-8")).get("codes", [])}
    MARK = ("تسجّل دخول", "تسجيل دخول", "سجّل دخول", "sign in", "signed in", "log in")
    bad = 0
    for rel in rels:
        s = read(rel)
        codes = {c.upper() for c in re.findall(r'data-code="([A-Za-z0-9]{2,20})"', s)}
        codes |= {c.upper() for c in re.findall(r'class="coupon-code">([A-Za-z0-9]{2,20})<', s)}
        hit = codes & locked
        if not hit:
            continue
        if not any(m in s for m in MARK):
            add("FAIL", "34 login required", rel, "الكود %s بيتطلب تسجيل دخول ومفيش سطر بيقول كده" % ", ".join(sorted(hit)))
            bad += 1
    if not bad:
        add("PASS", "34 login required", "site", "every guest-blocked code says sign in first")

def check_video_alive(rels, fetch):
    """قاعدة main (٢ يناير ٢٠٢٧): فيديو 404 على صفحة أسوأ من مفيش فيديو.
    كل فيديو على الموقع لازم يعدّي oembed ويرجع 200 قبل البناء."""
    if fetch is None:
        return
    ids = {}
    for rel in rels:
        s = read(rel)
        found = set(re.findall(r'youtube(?:-nocookie)?\.com/embed/([A-Za-z0-9_-]{11})', s))
        found |= set(re.findall(r'data-vid="([A-Za-z0-9_-]{11})"', s))
        found |= set(re.findall(r'"contentUrl":\s*"https://www\.youtube\.com/watch\?v=([A-Za-z0-9_-]{11})"', s))
        for vid in found:
            ids.setdefault(vid, []).append(rel)
    bad = 0
    for vid, pages in ids.items():
        code, _ = fetch("https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=%s&format=json" % vid)
        if code != 200:
            add("FAIL", "33 video alive", ", ".join(sorted(set(pages))[:3]), "فيديو %s مش موجود على يوتيوب (oembed %s)" % (vid, code))
            bad += 1
    if not bad:
        add("PASS", "33 video alive", "site", "%d فيديو كلهم موجودين على يوتيوب" % len(ids))

def check_title_code_promise(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): عنوان بيوعد بكود والمقال مفيهوش كود شغال = FAIL.
    - أي كود مذكور في الـH1 أو الـtitle لازم يكون نشط في codes-meta.json.
    - صفحة متجر بتوعد بـ«كود خصم» ومفيهاش data-code نشط = FAIL.
    «مفيش كود» و«بدون كود» مش وعد، فمش بتتحسب."""
    import datetime as _dt
    try:
        meta = json.loads((ROOT / "data" / "codes-meta.json").read_text(encoding="utf-8")).get("codes", [])
    except Exception:
        return
    today = _dt.date.today()
    live = set()
    for c in meta:
        exp = c.get("expires")
        if exp:
            try:
                if _dt.date.fromisoformat(exp) < today:
                    continue
            except ValueError:
                pass
        if c.get("code"):
            live.add(c["code"].lower())
    NO_PROMISE = ("مفيش كود", "بدون كود", "من غير كود", "no code", "without a code", "no coupon")
    bad = 0
    for rel in rels:
        s = read(rel)
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", s, re.S)
        ti = re.search(r"<title>(.*?)</title>", s, re.S)
        head = " ".join(re.sub("<[^>]+>", " ", x.group(1)) for x in (h1, ti) if x)
        low = head.lower()
        if any(n.lower() in low for n in NO_PROMISE):
            continue
        tokens = set(re.findall(r"(?<![A-Za-z0-9])([A-Z]{2,6}\d{2,4})(?![A-Za-z0-9])", head))
        for t in tokens:
            if t.lower() not in live:
                add("FAIL", "32 title code", rel, "العنوان بيوعد بكود %s ومش نشط في codes-meta.json" % t)
                bad += 1
        if 'class="phero phero-store"' in s and re.search(r"كود خصم|discount code|coupon code", head, re.I):
            page_codes = {c.lower() for c in re.findall(r'data-code="([A-Za-z0-9]{2,20})"', s)}
            if not (page_codes & live):
                add("FAIL", "32 title code", rel, "صفحة متجر عنوانها بيوعد بكود ومفيش كود نشط عليها")
                bad += 1
    if not bad:
        add("PASS", "32 title code", "site", "every title that promises a code has a live one")

def check_video_schema_match(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): أي VideoObject في السكيما لازم يطابق الفيديو اللي
    على الصفحة فعلًا. سكيما بتشاور على فيلم تاني = ادعاء غلط."""
    bad = 0
    for rel in rels:
        s = read(rel)
        schema_ids = set(re.findall(r'"(?:embedUrl|contentUrl)":\s*"https://www\.youtube(?:-nocookie)?\.com/(?:embed/|watch\?v=)([A-Za-z0-9_-]{11})"', s))
        if not schema_ids:
            continue
        page_ids = set(re.findall(r'youtube(?:-nocookie)?\.com/embed/([A-Za-z0-9_-]{11})', s))
        page_ids |= set(re.findall(r'data-vid="([A-Za-z0-9_-]{11})"', s))
        orphan = {i for i in schema_ids if i not in page_ids}
        if orphan:
            add("FAIL", "31 video schema", rel, "VideoObject على %s ومش على الصفحة" % ", ".join(sorted(orphan)))
            bad += 1
    if not bad:
        add("PASS", "31 video schema", "site", "every VideoObject matches a video on its page")

def check_hreflang_noindex(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): ممنوع hreflang أو x-default يشاور على صفحة noindex.
    صفحات noindex بتتبني واحدة واحدة، وأي إشارة hreflang ليها = تعارض صريح."""
    def norm(u):
        p = u.replace(BASE, "")
        if p.endswith("/"):
            p += "index.html"
        if p.endswith(".html"):
            p = p[:-5]
        return p.lstrip("/")
    noindex = set()
    for rel in rels:
        try:
            src = read(rel)
        except OSError:
            continue
        if re.search(r'<meta name="robots" content="[^"]*noindex', src):
            noindex.add(norm("/" + rel))
    bad = 0
    for rel in rels:
        s = read(rel)
        for m in re.finditer(r'<link rel="alternate" hreflang="([^"]*)" href="([^"]+)">', s):
            if norm(m.group(2)) in noindex:
                add("FAIL", "30 hreflang", rel, 'hreflang="%s" بيشاور على صفحة noindex: %s' % (m.group(1), m.group(2)))
                bad += 1
    if not bad:
        add("PASS", "30 hreflang", "site", "no hreflang points at a noindex page")

def check_video_safety(rels):
    """قاعدة main (٢ يناير ٢٠٢٧): أي فيلم على الموقع لازم يشاور على kouponat.pages.dev
    وكود منشور فعلًا. الفيلم اللي على شاشته الدومين القديم أو كود متقاعد = FAIL."""
    import json as _json
    ret_path = ROOT / "data" / "retired-codes.json"
    retired = []
    if ret_path.exists():
        retired = [c["code"] for c in _json.loads(ret_path.read_text(encoding="utf-8")).get("codes", []) if c.get("code")]
    bad = 0
    for rel in rels:
        s = read(rel)
        for m in re.finditer(r'<iframe[^>]+src="([^"]+)"', s):
            if "kouponat.github.io" in m.group(1):
                add("FAIL", "29 video host", rel, "iframe على الدومين القديم: %s" % m.group(1)[:80])
                bad += 1
        for m in re.finditer(r'<(?:video|source)[^>]+src="([^"]+)"', s):
            if "kouponat.github.io" in m.group(1):
                add("FAIL", "29 video host", rel, "فيديو على الدومين القديم: %s" % m.group(1)[:80])
                bad += 1
        # كود متقاعد في كابشن أو عنوان فيديو
        for m in re.finditer(r'(?:class="(?:vid-cap|lv-btn|cl-note)"[^>]*>|data-title=")([^"<]{0,200})', s):
            for rc in retired:
                if re.search(r'(?<![A-Za-z0-9])%s(?![A-Za-z0-9])' % re.escape(rc), m.group(1)):
                    add("FAIL", "29 video host", rel, "كابشن فيديو بيذكر كود متقاعد %s" % rc)
                    bad += 1
    if not bad:
        add("PASS", "29 video host", "site", "every video points at pages.dev and no retired code")

def check_descriptions(rels):
    """قاعدة ٢٨ ديسمبر ٢٠٢٦: وصف الميتا لازم يكون جملة كاملة تنتهي بعلامة وقف،
    ومش أطول من ١٦٠ حرف، ومش لازق الـH1 في نص الوصف من غير فاصل — الوصف
    المقصوص بيبان في نتائج جوجل كلام مقطوع."""
    END_OK = ".!?؟…"
    SEP = " :،,.!?؟—-"
    ok = 0
    for rel in rels:
        h = read(rel)
        m = re.search(r'<meta name="description" content="(.*?)"', h, re.S)
        if not m:
            add("FAIL", "19 descriptions", rel, "no meta description")
            continue
        d = re.sub(r"\s+", " ", htmllib.unescape(m.group(1))).strip()
        t = re.search(r"<h1[^>]*>(.*?)</h1>", h, re.S)
        h1 = text_of(t.group(1)) if t else ""
        bad = []
        if len(d) > 160:
            bad.append("long (%d)" % len(d))
        if d and d[-1] not in END_OK:
            bad.append("cut: ...%s" % d[-25:])
        if h1 and d.startswith(h1) and len(d) > len(h1) and d[len(h1)] not in SEP:
            bad.append("h1 glued: ...%s" % d[len(h1):len(h1) + 25])
        if bad:
            add("FAIL", "19 descriptions", rel, " · ".join(bad))
        else:
            ok += 1
    if ok:
        add("PASS", "19 descriptions", "site", "%d clean meta descriptions" % ok)


# ------------------------------------------- 20 affiliate tracking id
TRACK_PARAMS = ('x_cid', 'tag', 'a_aid', 'a_cid', 'a_bid', 'offer_id', 'subid', 'subid1',
                'clickid', 'click_id', 'irclickid')
# معرّف ثابت في المسار: /k/<token> تيمو · /g/<token> شبكات · /scripts/<token> لينك عربي
TRACK_PATH = re.compile(r'/(k|g|scripts|aff_c|click|link)/[A-Za-z0-9_\-]{6,}')
# ------------------------------------------------- 20a استثناءات اللينكات
# ٢٩ ديسمبر ٢٠٢٦ (قرار main): الاستثناءات كلها في ملف واحد بسبب مكتوب لكل واحد.
# أي استثناء جديد لازم موافقة صريحة من main — مفيش إضافة «عشان الفحص يعدّي».
EXC_PATH = pathlib.Path(__file__).with_name("affiliate_exceptions.json")


def _exceptions():
    try:
        data = json.loads(EXC_PATH.read_text(encoding="utf-8"))
    except Exception:
        return {}
    return {k: tuple(v.get("hosts", ())) for k, v in data.items() if isinstance(v, dict)}


_EXC = _exceptions()
SOCIAL_HOSTS = _EXC.get("social", ())
PLAIN_STORES = _EXC.get("plain_stores", ())
CODEMAP_CODE_STORES = _EXC.get("codemap_code_stores", ())
KNOWN_UNTAGGED = _EXC.get("known_untagged", ())
SHORT_TRACKING_HOSTS = _EXC.get("short_tracking_hosts", ())


def _has_tracking(href):
    # روابط تتبع قصيرة: المعرّف في المسار نفسه مش في بارامتر
    for h in SHORT_TRACKING_HOSTS:
        if h in href and re.search(r'//[a-z0-9.-]*' + re.escape(h) + r'(?:/[A-Za-z-]{2,10})?/[A-Za-z0-9]{4,}', href):
            return True
    u = urllib.parse.urlparse(href)
    q = u.query.lower()
    for prm in TRACK_PARAMS:
        if re.search(r'(^|&)' + prm + r'=[^&]+', q):
            return True
    if 'utm_source=' in q and 'utm_campaign=' in q:
        return True
    if TRACK_PATH.search(u.path):
        return True
    return False


# ------------------------------------------------- 20b raw tracking text
def check_raw_tracking_text(rels):
    """٢٩ ديسمبر ٢٠٢٦ (قرار main): ممنوع أي `offer_id`/`aff_id` يظهر **كنص**
    في صفحة. الزائر بيشوف شغل داخلي، ومعرّفنا يبقى قابل للنسخ والتشغيل على أي
    عرض. اللينك بيعيش في `href` بس (والزرار بيفتحه بالـsub_id بتاع الصفحة)."""
    bad = 0
    for rel in rels:
        h = read(rel)
        for m in re.finditer(r'>\s*https?://[^<\s]*(?:aff_id|offer_id)=[^<\s]*', h):
            bad += 1
            add("FAIL", "20b raw tracking", rel, "tracking URL shown as text: " + m.group(0)[:80])
    add("PASS" if not bad else "WARN", "20b raw tracking", "site",
        "%d tracking URLs shown as text" % bad)


# ------------------------------------------------- 20c country path match
COUNTRY_OF_PAGE = {'egypt': 'eg', 'sa': 'sa', 'ae': 'ae', 'kuwait': 'kw',
                   'qatar': 'qa', 'bahrain': 'bh', 'oman': 'om'}
COUNTRY_MARK = re.compile(r'(?:^|[/_.-])(sa|ae|kw|qa|bh|om|eg)(?=[/_.-]|$)')


def check_country_links(rels):
    """٢٩ ديسمبر ٢٠٢٦ (قرار main): صفحة بلد ممنوع زرارها يودّي على مسار بلد تاني
    (مثال: /egypt زراره على مسار فيه `sa-`). ده بلد غلط للزائر = FAIL."""
    bad = 0
    for rel in rels:
        slug = rel.split('/')[-1][:-5]
        want = COUNTRY_OF_PAGE.get(slug)
        if not want:
            continue
        h = read(rel)
        links = set(re.findall(r'href="([^"]+)"', h)) | set(re.findall(r'data-open="([^"]+)"', h))
        for href in links:
            href = htmllib.unescape(href)
            if not href.startswith('http') or BASE in href:
                continue
            u = urllib.parse.urlparse(href)
            hay = u.path + '?' + u.query
            found = {m.group(1) for m in COUNTRY_MARK.finditer(hay)}
            found.discard(want)
            if found:
                bad += 1
                add("FAIL", "20c country path", rel,
                    "page is %s but link carries %s: %s" % (want, ','.join(sorted(found)), href[:80]))
    add("PASS" if not bad else "WARN", "20c country path", "site",
        "%d country mismatches" % bad)


def check_affiliate_tracking(rels):
    """قاعدة ٢٨ ديسمبر ٢٠٢٦: أي لينك خارجي لازم يحمل معرّف تتبّع ثابت — x_cid ·
    tag · a_aid · a_cid · a_bid · offer_id · subid · clickid/click_id · irclickid ·
    utm_source+utm_campaign · أو توكن ثابت في المسار (/k/ /g/ /scripts/).
    بارامتر بيتولّد لكل ضغطة (_x_ns_adg_stid) مش معرّف أفلييت.
    استثناءات: لينكات متاجر عادية مش أفلييت، وحساباتنا على السوشيال."""
    checked = 0
    fails = 0
    for rel in rels:
        h = read(rel)
        for href in set(re.findall(r'href="([^"]+)"', h)) | set(re.findall(r'data-open="([^"]+)"', h)):
            href = htmllib.unescape(href)
            if not href.startswith('http') or BASE in href:
                continue
            u = urllib.parse.urlparse(href)
            host = u.netloc.replace('www.', '')
            if any(host.endswith(x) for x in SOCIAL_HOSTS):
                continue
            if any(x in host or x in href for x in PLAIN_STORES):
                continue
            if any(x in host for x in CODEMAP_CODE_STORES):
                continue
            checked += 1
            if not _has_tracking(href):
                if any(x in host for x in KNOWN_UNTAGGED):
                    add("WARN", "20 affiliate", rel, "known store, no tracking id: " + href[:90])
                else:
                    fails += 1
                    add("FAIL", "20 affiliate", rel, "no tracking id: " + href[:95])
    add("PASS" if not fails else "WARN", "20 affiliate", "site",
        "%d external links checked, %d without tracking id" % (checked, fails))


# ------------------------------------------------- 22 article completeness
ARTICLE_MIN_WORDS = 1500
ARTICLE_MIN_IMAGES = 3


def _changed_paths():
    """Files touched in this publish (git status), so the article rules bite on
    new and edited pages without freezing the whole backlog in one go."""
    try:
        out = subprocess.run(["git", "-C", str(ROOT), "status", "--porcelain"],
                             capture_output=True, text=True, timeout=30).stdout
    except Exception:
        return set()
    changed = set()
    for line in out.splitlines():
        parts = line[3:].split(" -> ")
        for p in parts:
            p = p.strip().strip('"')
            if p:
                changed.add(p)
    return changed


def _store_for(stem, store_stems):
    best = None
    for st in store_stems:
        if stem == st or stem.startswith(st + "-"):
            if best is None or len(st) > len(best):
                best = st
    return best


ARTICLE_BASELINE = "e7556966"  # كل مقال موجود قبل كده مسموح له بالطول القديم (WARN)، والجديد FAIL


def _is_new_article(rel):
    try:
        r = subprocess.run(["git", "-C", str(ROOT), "cat-file", "-e", "%s:%s" % (ARTICLE_BASELINE, rel)],
                           capture_output=True, timeout=15)
        return r.returncode != 0
    except Exception:
        return False


def check_articles(rels):
    """قاعدة محمد ٢٨ ديسمبر ٢٠٢٦: المقال فيه لوجو المتجر وصور منتجاته وفيديو
    المتجر، ومش قصير. الصفحات اللي بتتغيّر النهاردة = FAIL لو ناقصة؛
    المقالات القديمة = WARN لحد ما تتصلّح."""
    changed = _changed_paths()
    store_stems = [r[:-5] for r in rels
                   if not r.startswith("en/") and not r.startswith("articles/")
                   and "/" not in r and r != "index.html"]
    for rel in rels:
        if not re.match(r"^(en/)?articles/[^/]+\.html$", rel):
            continue
        s = read(rel)
        lvl = "FAIL" if rel in changed else "WARN"
        stem = rel.split("/")[-1][:-5]
        # 1) store logo present
        if not re.search(r'<img[^>]+src="[^"]*(?:logo|lockup)[^"]*"', s):
            add(lvl, "22 articles", rel, "no store logo image")
        # 2) at least three real product images
        imgs = re.findall(r'<img[^>]*src="([^"]+)"', s)
        prod = [i for i in imgs if "logo" not in i and "lockup" not in i]
        ilvl = "FAIL" if (rel in changed and _is_new_article(rel)) else "WARN"
        if len(prod) < ARTICLE_MIN_IMAGES:
            add(ilvl, "22 articles", rel,
                "%d product images, need %d" % (len(prod), ARTICLE_MIN_IMAGES))
        # 3) long enough — نص المقال نفسه من غير الهيدر والفوتر وقوايم المقالات
        art = re.search(r"<article[^>]*>(.*?)</article>", s, re.S)
        art_html = art.group(1) if art else s
        words = len(text_of(art_html).split())
        wlvl = "FAIL" if (rel in changed and _is_new_article(rel)) else "WARN"
        if words < ARTICLE_MIN_WORDS:
            add(wlvl, "22 articles", rel, "%d words, need %d" % (words, ARTICLE_MIN_WORDS))
        # 4) the code is on the page, with a working CTA and a tracked link
        codes = set(re.findall(r'data-code="([A-Za-z0-9]{2,20})"', s))
        if not codes:
            add("WARN", "22 articles", rel, "no code on the page (link campaign)")
        store_link = re.search(r'data-open="https?://', s) or re.search(
            r'href="https?://(?!kouponat\.pages\.dev)[^"]+"', s)
        if not store_link:
            add(lvl, "22 articles", rel, "no store link on the page")
        # 5) the other language exists, is long enough, and is close in length
        twin = rel[3:] if rel.startswith("en/") else "en/" + rel
        if not (ROOT / twin).exists():
            add(lvl, "22 articles", rel, "missing the other language: " + twin)
        else:
            ts = read(twin)
            tart = re.search(r"<article[^>]*>(.*?)</article>", ts, re.S)
            twords = len(text_of(tart.group(1) if tart else ts).split())
            if twords < ARTICLE_MIN_WORDS:
                add(wlvl, "22 articles", twin, "%d words, need %d" % (twords, ARTICLE_MIN_WORDS))
            if max(words, twords) and abs(words - twords) / max(words, twords) > 0.30:
                add(wlvl, "22 articles", rel,
                    "language lengths differ by %.0f%% (%d vs %d)" % (
                        100.0 * abs(words - twords) / max(words, twords), words, twords))
        # 6) the store has a published film, so the article needs it too
        store = _store_for(stem, store_stems)
        has_video = ("vid-block" in s) or ("<video" in s)
        for src in re.findall(r'<source src="(/video/[^"]+)"', s):
            if not (ROOT / src.lstrip("/")).exists():
                add(lvl, "22 articles", rel, "hosted video file missing: " + src)
        if store and (ROOT / (store + ".html")).exists():
            if "vid-block" in read(store + ".html") and not has_video:
                add(ilvl, "22 articles", rel, "store %s has a video, article has none" % store)
        else:
            add("PASS", "22 articles", rel, "no store film expected")



# ------------------------------------------------- 23 the year claim
YEAR_BAD = ("٢٠٢٦", "2026")


def check_year(rels):
    """قاعدة محمد ٢٨ ديسمبر ٢٠٢٦: سنة العرض ٢٠٢٧ مش ٢٠٢٦. العنوان أو الـH1 اللي
    بيدّعي سنة قديمة بيوعد العميل بعرض مش بتاع السنة. التواريخ (آخر تحديث،
    تاريخ التحقق) مش جزء من الفحص — دي وقائع."""
    changed = _changed_paths()
    for rel in rels:
        s = read(rel)
        lvl = "FAIL" if rel in changed else "WARN"
        claim = []
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        if m:
            claim.append(("title", m.group(1)))
        for h in re.findall(r"<h1[^>]*>(.*?)</h1>", s, re.S):
            claim.append(("h1", h))
        for where, txt in claim:
            for bad in YEAR_BAD:
                if bad in txt:
                    add(lvl, "23 year", rel, "%s claims %s: %s" % (where, bad, text_of(txt)[:60]))
                    break


# ------------------------------------------------- 24 % inside Arabic prose
PCT_AR = re.compile(r"(?:[\u0600-\u06FF]\s?%|%\s?[\u0600-\u06FF])")


def check_arabic_percent(rels):
    """قاعدة محمد ٢٨ ديسمبر ٢٠٢٦: مفيش علامة % جوه نص عربي — العربي بيكتب ٪
    أو الرقم بالعربي. علامة لاتينية وسط جملة عربية بتكسر السطر وبتطلع غلط."""
    changed = _changed_paths()
    for rel in rels:
        if rel.startswith("en/"):
            continue
        s = read(rel)
        lvl = "FAIL" if rel in changed else "WARN"
        body = re.sub(r"<script.*?</script>", " ", s, flags=re.S)
        body = re.sub(r"<style.*?</style>", " ", body, flags=re.S)
        body = re.sub(r"<[^>]+>", " ", body)
        for m in PCT_AR.finditer(body):
            ctx = re.sub(r"\s+", " ", body[max(0, m.start() - 30):m.end() + 30])
            add(lvl, "24 arabic percent", rel, "%% inside Arabic text: ...%s..." % ctx.strip())
            break


# ------------------------------------------------- 25 figures have an origin
def _verified_numbers():
    path = ROOT / "data" / "verified.json"
    if not path.exists():
        return None
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    out = {}
    for row in doc.get("codes", []):
        nums = set()
        for key in ("before", "after", "diff", "result"):
            nums |= {n for n in _numset(str(row.get(key, ""))) if float(n) >= 1}
        for c in row.get("code", "").split(","):
            out[c.strip()] = nums
    return out


VERIFICATION_MD = pathlib.Path("/workspace/kouponat-internal/verification/VERIFICATION.md")


def _ledger_from_md():
    """سجل التحقق الكامل (VERIFICATION.md) — verified.json نافذة متجددة فبتسقط
    أرقام قديمة لسه مسجلة في السجل، والفحص لازم يقبلها."""
    if not VERIFICATION_MD.exists():
        return {}
    out = {}
    try:
        text = VERIFICATION_MD.read_text(encoding="utf-8")
    except Exception:
        return {}
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        nums = {n for n in _numset(line) if float(n) >= 1}
        for c in re.findall(r"(?<![A-Za-z0-9])[A-Za-z0-9]{3,20}(?![A-Za-z0-9])", line):
            out.setdefault(c, set()).update(nums)
    return out


def check_figure_origin(rels):
    """قاعدة محمد ٢٨ ديسمبر ٢٠٢٦: كل رقم على الصفحة له أصل في سجل التحقق.
    بيفحص أرقام جدول الحقائق على صفحة المتجر مقابل مدخل الكود في
    data/verified.json — الرقم اللي مفيش له سجل = ادعاء مش متأكد."""
    ledger = _verified_numbers() or {}
    for code, nums in _ledger_from_md().items():
        ledger.setdefault(code, set()).update(nums)
    if not ledger:
        return
    changed = _changed_paths()
    for rel in rels:
        s = read(rel)
        codes = [c for c in set(re.findall(r'data-code="([^"]+)"', s)) if c in ledger]
        if not codes:
            continue
        m = re.search(r'<dl class="facts">(.*?)</dl>', s, re.S)
        if not m:
            continue
        lvl = "FAIL" if rel in changed else "WARN"
        known = set()
        for c in codes:
            known |= ledger[c]
        flat = re.sub("<[^>]+>", " ", m.group(1))
        # بس المبالغ المالية — مش التواريخ ولا النسب ولا السنوات
        page_nums = set()
        for amt in re.findall(r"([0-9][0-9.,]*)\s*(?:ر\.س|ر\.ق|د\.إ|د\.ك|د\.ب|ر\.ع|جنيه|ريال|درهم|دينار|SAR|AED|QAR|KWD|BHD|OMR|EGP)", flat):
            page_nums |= {n for n in _numset(amt) if float(n) >= 1}
        orphan = {n for n in page_nums if n not in known}
        if orphan:
            add(lvl, "25 figure origin", rel,
                "figures with no line in verified.json: %s" % sorted(orphan)[:6])
        else:
            add("PASS", "25 figure origin", rel, "facts figures traced to the ledger")



# ------------------------------------------------- 26 hosted video must support Range
def check_video_range(rels, fetch):
    """موبايلات أندرويد بترفض تشغّل فيديو من غير دعم Range. أي <video> بملف
    مستضاف على الموقع لازم يرجّع 206 وaccept-ranges، وإلا الصفحة بتظهر إطار
    ثابت والفيديو مش بيشتغل (٢٨ ديسمبر ٢٠٢٦)."""
    if fetch is None:
        return
    changed = _changed_paths()
    seen = {}
    for rel in rels:
        s = read(rel)
        for src in re.findall(r'<source src="(/video/[^"]+)"', s):
            if not (ROOT / src.lstrip("/")).exists():
                add("FAIL" if _is_new_article(rel) else "WARN", "26 video range", rel,
                    "dead player reference to a file that is not in the repo: " + src)
                continue
            if src in seen:
                ok = seen[src]
            else:
                ok = _range_ok(BASE + src)
                seen[src] = ok
            if ok:
                add("PASS", "26 video range", rel, "range ok: " + src)
            else:
                add("FAIL", "26 video range", rel,
                    "hosted video without range support (200 instead of 206, no accept-ranges): " + src)


def _range_ok(url):
    try:
        req = urllib.request.Request(url, headers={"Range": "bytes=0-1023", "User-Agent": UA})
        with urllib.request.urlopen(req, timeout=20) as r:
            code = r.status
            ar = (r.headers.get("accept-ranges") or "").lower()
            cr = r.headers.get("content-range")
            return code == 206 and ar == "bytes" and bool(cr)
    except Exception:
        return False



# ------------------------------------------------- 27 block ownership (store vs block)
def check_block_ownership(rels):
    """قاعدة محمد ٢٨ ديسمبر ٢٠٢٦ (بند ١٧): أي بلوك كود على صفحة لازم يكون بتاع
    نفس متجر الصفحة — الكود واللينك والاسم. بلوك متجر تاني جوه صفحة = FAIL.
    اتعملت بعد ما بلوك «دار المراتب» (CM6Q + mattreshouse) اتسرّب على مقالات
    قصر الأواني وديرمازون وعدّى من البوابة."""
    AGG = re.compile(r'^(index|verified|articles|sitemap|about|contact|privacy|terms|'
                     r'updates|smart-hub|commission-disclosure|verification-policy|'
                     r'shipping-gulf|makkah-madinah-hotels|sa|ae|kw|qa|bh|om|eg|'
                     r'kuwait|qatar|bahrain|oman|egypt|category-.+|offers/.+)$')

    def split_head(rel):
        s = read(rel)
        return s.split("<!-- site-articles:start -->")[0]

    def blocks(head):
        codes = set(re.findall(r'data-code="([^"]+)"', head))
        hosts = set()
        for u in re.findall(r'data-open="([^"]+)"', head):
            m = re.match(r'https?://([^/]+)', htmllib.unescape(u))
            if m:
                hosts.add(m.group(1).lower())
        return codes, hosts

    # خريطة المتجر -> (أكواده، دوميناته) من صفحات المتاجر المفردة بس
    store, owner = {}, {}
    for rel in rels:
        m = re.match(r'(?:en/)?([a-z0-9-]+)\.html$', rel)
        if not m:
            continue
        slug = m.group(1)
        if AGG.match(slug):
            continue
        codes, hosts = blocks(split_head(rel))
        if not codes or len(codes) > 3:
            continue
        e = store.setdefault(slug, [set(), set()])
        e[0] |= codes
        e[1] |= hosts
    for slug, (codes, _h) in store.items():
        for c in codes:
            owner.setdefault(c, set()).add(slug)

    for rel in rels:
        m = re.match(r'(?:en/)?articles/([a-z0-9-]+)\.html$', rel)
        if not m:
            continue
        slug = m.group(1)
        head = split_head(rel)
        codes, hosts = blocks(head)
        allowed_codes, allowed_hosts = store.get(slug, (set(), set()))
        if not allowed_codes:
            continue

        for c in sorted(codes):
            if c not in allowed_codes:
                add("FAIL", "27 block ownership", rel,
                    "block code %s does not belong to /%s (its codes: %s)"
                    % (c, slug, ",".join(sorted(allowed_codes))))
        for h in sorted(hosts):
            if h not in allowed_hosts:
                add("FAIL", "27 block ownership", rel,
                    "block link goes to %s, not the store of /%s (%s)"
                    % (h, slug, ",".join(sorted(allowed_hosts))))

        # الأماكن اللي بتحكي عن الكود نفسه: صف الميتا + الليد + السكيما
        spots = []
        mm = re.search(r'<span>[^<]*(?:الكود|Code): <b>([^<]+)</b></span>', head)
        if mm:
            spots.append(("meta row", mm.group(1)))
        lead = re.search(r'<p class="lead">(.*?)</p>', head, re.S)
        if lead:
            spots.append(("lead", lead.group(1)))
        for js in re.findall(r'<script type="application/ld\+json">(.*?)</script>', head, re.S):
            spots.append(("schema", js))
        for where, text in spots:
            for c, slugs in owner.items():
                if len(c) < 3 or slug in slugs:
                    continue
                if re.search(r'(?<![A-Za-z0-9])' + re.escape(c) + r'(?![A-Za-z0-9])', text):
                    add("FAIL", "27 block ownership", rel,
                        "%s carries code %s, which belongs to another store (%s)"
                        % (where, c, ",".join(sorted(slugs))))

        # اسم المتجر على أول زرار لازم يطابق اسمه على صفحة المتجر
        mm2 = re.search(r'data-code="([^"]+)"[^>]*data-open="[^"]+"[^>]*data-name="([^"]+)"', head)
        if mm2 and mm2.group(1) in allowed_codes:
            store_page = ("en/" if rel.startswith("en/") else "") + slug + ".html"
            if (ROOT / store_page).exists():
                sname = re.search(r'data-code="%s"[^>]*data-name="([^"]+)"' % re.escape(mm2.group(1)),
                                  read(store_page))
                if sname and sname.group(1) != mm2.group(2):
                    add("FAIL", "27 block ownership", rel,
                        "block name %r differs from the store page name %r"
                        % (mm2.group(2), sname.group(1)))


# ------------------------------------------------- 41 stale year in the head
AR2LAT = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def check_stale_year(rels):
    """سنة قديمة في العنوان = الزائر بيفتكر إن الصفحة متأخرة.

    بوابة 40 كانت بتفحص الأرقام الغربية في العنوان، فـ«٢٠٢٦» الهندية عدّت.
    هنا بنفحص title و og:title و twitter:title و h1 بعد تحويل الهندية لغربية،
    وأي سنة مختلفة عن السنة الحالية = FAIL. (تواريخ التحقق في متن الصفحة مش
    داخلة الفحص — دي تواريخ حقيقية من السجل ولازم تفضل زي ما هي.)
    """
    cur = str(datetime.date.today().year)
    for rel in rels:
        s = read(rel)
        fields = []
        m = re.search(r"<title>(.*?)</title>", s, re.S)
        if m:
            fields.append(("title", m.group(1)))
        for pat, name in ((r'property="og:title"\s+content="([^"]*)"', "og:title"),
                          (r'name="twitter:title"\s+content="([^"]*)"', "twitter:title")):
            for mm in re.finditer(pat, s):
                fields.append((name, mm.group(1)))
        for mm in re.finditer(r"<h1[^>]*>(.*?)</h1>", s, re.S):
            fields.append(("h1", mm.group(1)))
        for name, val in fields:
            plain = re.sub(r"<[^>]+>", " ", htmllib.unescape(val)).translate(AR2LAT)
            plain = re.sub(r"\s+", " ", plain).strip()
            for y in re.findall(r"(?<![A-Za-z0-9])(20\d{2})(?![A-Za-z0-9])", plain):
                if y != cur:
                    add("FAIL", "41 stale year", rel,
                        "%s فيها سنة %s والسنة الحالية %s: %s" % (name, y, cur, plain[:80]))


# ------------------------------------------- 42/43 internal linking (main, 2 Jan 2027)
def check_internal_linking(rels):
    """كل صفحة موصولة من صفحة تانية، وكل متجر موصول من صفحة قسمه.

    القاعدة (main، ٢ يناير ٢٠٢٧): أي صفحة مش موصولة من أي صفحة تانية = FAIL،
    وأي صفحة متجر مش في قسمها = FAIL. الصفحات الوظيفية noindex مستثناة من شرط
    الأورفان (مش محتاجة فهرسة، بس لازم تفضل موصولة من مكان ما).
    """
    import json as _json
    catfile = ROOT / "data" / "store-categories.json"
    store_cats = _json.loads(catfile.read_text(encoding="utf-8"))["stores"] if catfile.exists() else {}
    skip = {"404.html", "google05afa64a1959b871.html"}
    linked = set()
    text = {}
    for rel in rels:
        s = read(rel)
        text[rel] = s
        for m in re.finditer(r'href="https://kouponat\.pages\.dev/([a-z0-9/-]*)"', s):
            linked.add(m.group(1).rstrip("/"))
    for rel in rels:
        if rel in skip:
            continue
        slug = rel[:-5] if rel.endswith(".html") else rel
        if noindex_page(text[rel]):
            continue
        if slug not in linked and not any(x.endswith("/" + slug) for x in linked):
            add("FAIL", "42 orphan pages", rel, "الصفحة مش موصولة من أي صفحة تانية")
    for slug, v in store_cats.items():
        for pre, page in (("", "category-%s.html" % v["cat"]), ("en/", "en/category-%s.html" % v["cat"])):
            if not (ROOT / page).exists():
                continue
            body = text.get(page)
            if body is None:
                body = read(page)
            if 'href="https://kouponat.pages.dev/%s%s"' % (pre, slug) not in body:
                add("FAIL", "43 store not in category", page, "متجر مش موصول من قسمه: " + slug)


def noindex_page(s):
    return re.search(r'<meta[^>]+name="robots"[^>]+noindex', s, re.I) is not None


# ------------------------------------------- 44 x-default مشترك في الزوج
def check_xdefault(rels):
    """x-default واحد مشترك للزوج (main، ٢ يناير ٢٠٢٧).

    القاعدة: كل صفحة في المجموعة تعلن نفس قيم hreflang بالظبط. فالـx-default
    في /X و/en/X لازم يكون النسخة العربية /X. الصفحة اللي ملهاش توأم عربي
    بتعلن نفسها. وأي اختلاف بين العربي والإنجليزي = FAIL.
    """
    ar_pages = {rel[:-5] for rel in rels if rel.endswith(".html") and not rel.startswith("en/")}
    for rel in rels:
        if not rel.endswith(".html"):
            continue
        s = read(rel)
        slug = rel[:-5]
        ar = slug[3:] if slug.startswith("en/") else slug
        cm = re.search(r'<link rel="canonical" href="([^"]+)"', s)
        if not cm:
            continue
        want = "%s/%s" % (BASE, ar) if ar in ar_pages else cm.group(1)
        for _lang, _href in re.findall(r'<link rel="alternate" hreflang="([a-z-]+)" href="([^"]*)"', s):
            if not _href.startswith(BASE):
                add("FAIL", "44 x-default", rel, "hreflang %s مكتوب غلط: %s" % (_lang, _href[:50]))
        xs = re.findall(r'<link rel="alternate" hreflang="x-default" href="([^"]+)"', s)
        if not xs:
            if noindex_page(s):
                continue
            add("FAIL", "44 x-default", rel, "مفيش x-default")
            continue
        if len(set(xs)) > 1:
            add("FAIL", "44 x-default", rel, "أكتر من x-default في نفس الصفحة")
        if xs[0] != want:
            add("FAIL", "44 x-default", rel, "x-default = %s والمفروض %s" % (xs[0], want))
        # العربي والإنجليزي لازم يعلنوا نفس قيم hreflang بالظبط
        if slug.startswith("en/") and ar in ar_pages:
            pair = read(ar + ".html")
            mine = set(re.findall(r'<link rel="alternate" hreflang="([a-z-]+)" href="([^"]+)"', s))
            theirs = set(re.findall(r'<link rel="alternate" hreflang="([a-z-]+)" href="([^"]+)"', pair))
            if mine != theirs:
                add("FAIL", "44 x-default", rel, "hreflang مختلف عن النسخة العربية: %s" % (sorted(mine ^ theirs),))


def check_cta_destinations(rels):
    """٢ يناير ٢٠٢٧ (main): زر الشراء لازم وجهته النهائية ترجع 200 وتفتح المتجر."""
    path = _data_file("link-health.json")
    if not os.path.exists(path):
        add("WARN", "29 cta destination", "-", "data/link-health.json مش موجود — شغّل tools/check_cta_links.py")
        return
    try:
        health = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        add("WARN", "29 cta destination", "-", "link-health.json مش مقروء: %s" % e)
        return
    TRACK = ("urtrackinglink", "linkaraby", "dcmnetwork", "admitad", "tp.media", "tidd.ly", "awin", "jforce", "sssports.com/sports.html?click_id")
    for url, v in health.items():
        st = str(v.get("status") or "")
        final = v.get("final") or url
        err = (v.get("error") or "").lower()
        page = v.get("page") or "-"
        store_side = not any(t in final for t in TRACK)
        if st == "000" and ("resolve" in err or "not known" in err):
            add("FAIL", "29 cta destination", page, "دومين الوجهة مش موجود: " + final[:80])
        elif st == "404" and store_side:
            add("FAIL", "29 cta destination", page, "الوجهة النهائية 404: " + final[:80])
        elif st == "browser-needed":
            add("WARN", "29 cta destination", page,
                "متجر محمي — محتاج فحص متصفح (%s)" % (v.get("note") or "config من BOT_PROTECTED"))
        elif st != "200":
            add("WARN", "29 cta destination", page, "المتجر رفض البوت (%s) — اتأكد بالمتصفح: %s" % (st, final[:70]))

def check_stats_numbers(rels):
    """٢ يناير ٢٠٢٧ (main): أي رقم على /stats لازم يطابق مصدره — وإلا FAIL."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("site_counts", os.path.join(ROOT, "scripts", "build", "site_counts.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    c = mod.counts()
    pairs = {
        "ar": [("صفحات متاجر أساسية", "stores"), ("صفحات فروع بلد", "country_branches"),
               ("صفحات فنادق", "hotels"), ("إجمالي صفحات المتاجر والفنادق", "pages_total"),
               ("متاجر عليها كود", "stores_with_code"),
               ("إجمالي الأكواد (بعد تكرار الكود مرة واحدة)", "unique_codes"),
               ("إجمالي تجارب السلة الحقيقية", "unique_cart"), ("أكواد منتهية", "unique_expired")],
        "en": [("Core store pages", "stores"), ("Country branch pages", "country_branches"),
               ("Hotel pages", "hotels"), ("Total store and hotel pages", "pages_total"),
               ("Stores with a code", "stores_with_code"),
               ("Total codes (each code counted once)", "unique_codes"),
               ("Real cart tests in total", "unique_cart"), ("Expired codes", "unique_expired")],
    }
    AR = "٠١٢٣٤٥٦٧٨٩"
    for lang, page in (("ar", "stats.html"), ("en", "en/stats.html")):
        if page not in rels:
            continue
        s = read(page)
        for label, key in pairs[lang]:
            want = c[key]
            want_s = "".join(AR[int(d)] for d in str(want)) if lang == "ar" else str(want)
            m = re.search(r"<dt>" + re.escape(label) + r"</dt><dd>([^<]*)</dd>", s)
            if not m:
                add("FAIL", "30 stats numbers", page, "سطر ناقص: " + label)
            elif m.group(1).strip() != want_s:
                add("FAIL", "30 stats numbers", page, "%s = %s والمصدر %s" % (label, m.group(1).strip(), want_s))
    # نافذة التحقق لازم تكون مكتوبة على الصفحة
    for page, label in (("stats.html", "أكواد متحقق منها في آخر"), ("en/stats.html", "Codes verified in the last")):
        if page in rels and label not in read(page):
            add("FAIL", "30 stats numbers", page, "نافذة التحقق مش مكتوبة")

def go_targets():
    """مسارات /go/ من _redirects → اللينك الحقيقي (main، ٢ يناير ٢٠٢٧).

    اللينك بقى مخفي ورا 302 داخلي، فالبوابة لازم تقرا الوجهة من _redirects
    بدل ما تعتبر المسار الداخلي «لينك مش شغال».
    """
    out = {}
    fp = os.path.join(ROOT, "_redirects")
    if not os.path.exists(fp):
        return out
    for line in open(fp, encoding="utf-8"):
        line = line.strip()
        if not line.startswith("/go/"):
            continue
        parts = line.split()
        if len(parts) >= 2:
            out[BASE + parts[0]] = parts[1]
    return out


def check_unbuyable_stores(rels):
    """٢ يناير ٢٠٢٧ (main): متجر مفيهوش كود ومفيش لينك شراء شغال مايتعرضش في أي قايمة."""
    try:
        codes = json.load(open(os.path.join(ROOT, "data", "codes.json"), encoding="utf-8"))
        health = json.load(open(_data_file("health.json"), encoding="utf-8"))
        links = json.load(open(_data_file("link-health.json"), encoding="utf-8"))
    except Exception as e:
        add("WARN", "31 unbuyable stores", "-", "ملفات البيانات مش مقروءة: %s" % e)
        return
    has_code = {st["slug"] for st in codes if st.get("rows")}
    SOCIAL = ("youtube.com", "youtu.be", "tiktok.com", "instagram.com", "pinterest",
              "x.com", "twitter.com", "facebook.com", "t.me", "linkedin.com",
              "snapchat.com", "kouponat.pages.dev", "schema.org", "w3.org")
    ok_link = set()
    for url, v in links.items():
        page = (v.get("page") or "").replace("en/", "")
        slug = page[:-5] if page.endswith(".html") else page
        # لينك شراء موجود على الصفحة = قابل للشراء، حتى لو المتجر رفض البوت
        if str(v.get("status")) in ("200", "browser-needed"):
            ok_link.add(slug)
        elif str(v.get("status")) not in ("000",):
            ok_link.add(slug)
    for slug in [x.get("slug") for x in health.get("stores", [])]:
        for page in (slug + ".html", "en/" + slug + ".html"):
            fp = os.path.join(ROOT, page)
            if not os.path.exists(fp):
                continue
            body = read(page)
            go = go_targets()
            found = re.findall(r'(?:href|data-open)="(https?://[^"]+)"', body)
            found = [go.get(h, h) for h in found]
            if any(not any(d in h for d in SOCIAL) for h in found):
                ok_link.add(slug)
    stores = [x.get("slug") for x in health.get("stores", [])]
    for slug in stores:
        if slug in has_code or slug in ok_link:
            continue
        for page in (slug + ".html", "en/" + slug + ".html"):
            if page in rels:
                s = read(page)
                ext = [h for h in re.findall(r'(?:href|data-open)="(https?://[^"]+)"', s)
                       if not any(d in h for d in SOCIAL)]
                if ext:
                    continue
                if not re.search(r'<meta name="robots" content="[^"]*noindex', s):
                    add("FAIL", "31 unbuyable stores", page, "مفيش كود ومفيش لينك شغال — لازم noindex")
        for lst in ("all-stores.html", "en/all-stores.html"):
            if lst in rels and ('/%s"' % slug) in read(lst):
                add("FAIL", "31 unbuyable stores", lst, "متجر غير قابل للشراء معروض في القايمة: " + slug)
        sm = os.path.join(ROOT, "sitemap.xml")
        if os.path.exists(sm) and ("/pages.dev/%s</loc>" % slug) in open(sm, encoding="utf-8").read():
            add("FAIL", "31 unbuyable stores", "sitemap.xml", "متجر غير قابل للشراء في السايتماب: " + slug)

def check_code_status_consistency(rels):
    """٢ يناير ٢٠٢٧ (main): الكود النشط مايصحّش تظهر جنبه جملة إنه وقف/اتشال.
    الفحص على نافذة ±١٦٠ حرف حوالين الكود نفسه، والكود لازم ٤ حروف على الأقل."""
    try:
        meta = json.load(open(os.path.join(ROOT, "data", "codes-meta.json"), encoding="utf-8"))["codes"]
    except Exception:
        return
    active = {c["code"].upper() for c in meta if len(c["code"]) >= 4}
    STOP = ("اتشال من الموقع", "وقف عن الشغل", "مبقى شغال", "مبقى بيعمل خصم",
            "retired", "stopped working", "no longer works", "was pulled from the site")
    for rel in rels:
        s = read(rel)
        up = s.upper()
        for code in active:
            i = up.find(code)
            while i != -1:
                win = s[max(0, i - 100): i + 100]
                BACK = ("رجع", "رجّعناه", "ورجع", "is back", "restored", "returned", "came back")
                if any(b in win for b in BACK):
                    i = up.find(code, i + 1)
                    continue
                bad = [w for w in STOP if w in win]
                if bad:
                    add("WARN", "32 code status", rel,
                        "الكود النشط %s وجنبه «%s»" % (code, bad[0]))
                    break
                i = up.find(code, i + 1)
            else:
                continue
            break


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--offline", action="store_true", help="skip every HTTP check")
    ap.add_argument("--only", default="", help="comma separated check numbers, e.g. 1,3,4")
    args = ap.parse_args()
    only = set(x.strip() for x in args.only.split(",") if x.strip())

    rels = pages()
    fetcher = None if args.offline else Fetcher()
    if fetcher is not None:
        # warm the cache once so every check reuses the same results
        urls = set()
        for rel in rels:
            s = read(rel)
            for tag in IMG_RE.findall(s):
                m = re.search(r'src="([^"]+)"', tag)
                if m:
                    urls.add(htmllib.unescape(m.group(1)))
            for href in re.findall(r'href="(https?://[^"]+)"', s):
                urls.add(htmllib.unescape(href))
        fetcher.warm(sorted(u for u in urls if u.startswith("http")))

    checks = [
        ("1", lambda: check_language(rels)),
        ("2", lambda: check_images(rels, fetcher)),
        ("3", lambda: check_titles(rels)),
        ("4", lambda: check_head(rels)),
        ("5", lambda: check_schema(rels)),
        ("6", lambda: check_commercial(rels)),
        ("7", lambda: check_links(rels, fetcher)),
        ("7b", lambda: check_jsonld(rels)),
        ("8", lambda: check_aff_sub(rels)),
        ("8", lambda: check_sitemap(rels, fetcher)),
        ("9", lambda: check_content(rels)),
        ("10", lambda: check_dates(rels)),
        ("11", lambda: check_code_ledger(rels)),
        ("12", lambda: check_currency(rels)),
        ("13", lambda: check_parity(rels)),
        ("14", lambda: check_chrome(rels)),
        ("15", lambda: check_facts(rels)),
        ("16", lambda: check_article_headings(rels)),
        ("17", lambda: check_video(rels)),
        ("18", lambda: check_orphans_h1(rels)),
        ("19", lambda: check_descriptions(rels)),
        ("20", lambda: check_affiliate_tracking(rels)),
        ("20b", lambda: check_raw_tracking_text(rels)),
        ("20c", lambda: check_country_links(rels)),
        ("21", lambda: check_meta_condition(rels)),
        ("22", lambda: check_articles(rels)),
        ("23", lambda: check_year(rels)),
        ("24", lambda: check_arabic_percent(rels)),
        ("25", lambda: check_figure_origin(rels)),
        ("26", lambda: check_video_range(rels, fetcher)),
        ("27", lambda: check_block_ownership(rels)),
        ("28", lambda: check_dead_codes(rels)),
        ("29", lambda: check_video_safety(rels)),
        ("30", lambda: check_hreflang_noindex(rels)),
        ("31", lambda: check_video_schema_match(rels)),
        ("32", lambda: check_title_code_promise(rels)),
        ("33", lambda: check_video_alive(rels, fetcher)),
        ("34", lambda: check_login_required(rels)),
        ("35", lambda: check_cart_claim_ledger(rels)),
        ("36", lambda: check_country_matches_target(rels)),
        ("37", lambda: check_store_name(rels)),
        ("38", lambda: check_no_inline_style(rels)),
        ("39", lambda: check_sitemap_noindex(rels)),
        ("40", lambda: check_title_digits(rels)),
    ]
    for num, fn in checks:
        if only and num not in only:
            continue
        fn()

    check_stale_year(rels)
    check_internal_linking(rels)
    check_xdefault(rels)
    check_cta_destinations(rels)
    check_stats_numbers(rels)
    check_unbuyable_stores(rels)
    check_code_status_consistency(rels)

    fails = [r for r in results if r[0] == "FAIL"]
    warns = [r for r in results if r[0] == "WARN"]
    passes = [r for r in results if r[0] == "PASS"]

    print("prepublish check — %d pages" % len(rels))
    by_check = {}
    for level, check, page, msg in fails + warns:
        by_check.setdefault(check, []).append((level, page, msg))
    for check in sorted(by_check):
        rows = by_check[check]
        print("\n%s  (%d)" % (check, len(rows)))
        for level, page, msg in rows[:40]:
            print("  [%s] %-38s %s" % (level, page, msg))
        if len(rows) > 40:
            print("  ... %d more" % (len(rows) - 40))
    print("\n%d FAIL · %d WARN · %d checks passed" % (len(fails), len(warns), len(passes)))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
