#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Local build guard: the same rules the site guard checks, run against the repo
before anything is published, so a broken card or a truncated date never ships.

Fails (exit 1) on any finding.  Run: python3 tools/guard_local.py
"""
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
CATS = ["baby", "beauty", "dining", "electronics", "fashion", "grocery", "home", "jewellery", "travel"]
NAV = {'en', 'sa', 'ae', 'kw', 'qa', 'bh', 'om', 'eg', 'articles', 'about', 'contact', 'verified',
       'updates', 'terms', 'privacy', 'commission-disclosure', 'disclosure', 'search', 'changelog',
       'bahrain', 'egypt', 'kuwait', 'oman', 'qatar', 'sitemap', 'verification-policy',
       'makkah-hotels', 'madinah-hotels', 'index'}
MONTHS = "يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر"


def ar2lat(s):
    return s.translate(str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789'))


def lines_of(h):
    b = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', h, flags=re.S)
    b = re.sub(r'<[^>]+>', '\n', b)
    return [re.sub(r'\s+', ' ', html.unescape(x)).strip() for x in b.split('\n')]



# متاجر بتشتغل في أكتر من بلد: كارت بعملة واحدة ليها = معلومة ناقصة ومضللة
MULTI_COUNTRY = {
    'namshi': ('نمشي', 'Namshi'),
    'mumzworld': ('ممزورلد', 'Mumzworld'),
    'mamas-and-papas': ('ماماز اند باباز', 'Mamas'),
    'dkny': ('دي كي إن واي', 'DKNY'),
    'noon': ('نون', 'noon'),
}
CURRENCIES = ('ريال', 'درهم', 'دينار', 'ريال قطري', 'SAR', 'AED', 'KWD', 'QAR', 'BHD', 'OMR')


def _is_noindex(slug):
    """صفحة مخفية (noindex) — متجر مفيهوش كود ولا لينك شراء، مش معروض في القوايم."""
    for pth in (slug + '.html', 'en/' + slug + '.html'):
        fp = ROOT / pth
        try:
            if fp.exists() and 'noindex' in fp.read_text(encoding='utf-8')[:3000]:
                return True
        except Exception:
            pass
    return False


def check_cards(h, rel):
    """كارت متجر متعدد البلدان لازم يسمّي العملتين أو ما يسمّي عملة خالص."""
    out = []
    for slug, names in MULTI_COUNTRY.items():
        for m in re.finditer(r'<h3>([^<]+)</h3>\s*<p class="rail-line">([^<]*)</p>', h):
            store, line = m.group(1).strip(), m.group(2).strip()
            if not any(n in store for n in names):
                continue
            found = {c for c in CURRENCIES if c in line}
            # «ريال» جزء من «ريال قطري» فبنحسب الاتنين واحد
            if 'ريال قطري' in found:
                found.discard('ريال')
            if len(found) == 1:
                out.append("%s: كارت %s بعملة واحدة «%s»" % (rel, store, line[:70]))
    return out

def check_page(path):
    out = []
    h = path.read_text(encoding='utf-8')
    rel = path.relative_to(ROOT).as_posix()
    for ln in (x for x in lines_of(h) if x):
        for m in re.finditer(r'\d{1,2}\s+(?:%s)\s+(\d{1,4})' % MONTHS, ln):
            if len(ar2lat(m.group(1))) != 4:
                out.append("%s: سنة مقطوعة «%s»" % (rel, m.group(0)))
        ws = ln.split()
        for i in range(len(ws) - 1):
            if len(ws[i]) > 2 and ws[i] == ws[i + 1]:
                out.append("%s: كلمة مكررة «%s %s»" % (rel, ws[i], ws[i + 1]))
        if re.search(r'\d{1,2}\s+(?:%s)\s+\d{3,4}\s+\d{4}-\d{2}-\d{2}' % MONTHS, ln):
            out.append("%s: تاريخين متلاصقين «%s»" % (rel, ln[:80]))
        if 'السعودية' in ln and 'درهم' in ln and 'الإمارات' not in ln:
            out.append("%s: سعودي بعملة درهم «%s»" % (rel, ln[:80]))
        if 'الإمارات' in ln and 'ريال' in ln and 'السعودية' not in ln:
            out.append("%s: إماراتي بعملة ريال «%s»" % (rel, ln[:80]))
    out += check_cards(h, rel)
    m = re.search(r'"@type":\s*"ItemList".*?\]\}', h, re.S)
    if m:
        il = set(re.findall(r'kouponat\.pages\.dev/([a-z0-9\-]+)"', m.group(0)))
        stops = ['كيف تستخدم الكود', 'ما في هذا القسم', 'How to use the code', 'How this section works', 'أسئلة شائعة']
        ends = [h.find(x) for x in stops if h.find(x) > 0]
        end = min(ends) if ends else len(h)
        start = max(h.rfind('متاجر ', 0, end), h.rfind('Stores', 0, end), 0)
        cards = {c for c in re.findall(r'kouponat\.pages\.dev/([a-z0-9\-]+)"', h[start:end])
                 if c not in NAV and not c.startswith('category-')}
        # ٢ يناير ٢٠٢٧: الصفحات المخفية (noindex — متجر مفيهوش كود ولا لينك شراء)
        # مش لازم تكون في الـItemList، لأنها مش معروضة في القوايم أصلًا.
        cards = {c for c in cards if not _is_noindex(c)}
        if cards - il:
            out.append("%s: ItemList ناقصة متاجر %s" % (rel, sorted(cards - il)))
        if il - cards:
            out.append("%s: ItemList فيها متاجر مش في الصفحة %s" % (rel, sorted(il - cards)))
    return out


def check_css():
    out = []
    css = (ROOT / 'style.css').read_text(encoding='utf-8')
    for m in re.finditer(r'([^{}]{0,240})\{([^{}]*opacity\s*:\s*0[^{}]*)\}', css):
        sel = m.group(1).strip()
        if not sel or '::' in sel.split(',')[0][-12:]:
            continue
        gate = any(k in sel for k in ['html.js', 'codes-anim', 'reveal', 'is-in', '.anim'])
        component = any(k in sel for k in ['.toast', '.modal', '.dialog', '.sheet', '.menu'])
        if gate and not component:
            out.append("style.css: محتوى مخفي خلف كلاس JS -> «%s»" % sel[:90])
    return out



def check_code_case():
    """كل كود على الموقع لازم يطابق الحالة الرسمية في codes-meta.json بالحرف.

    العميل بينسخ الكود زي ما هو، والسلة ممكن تكون حساسة لحالة الحروف، فكود
    بحروف مختلفة = عمولة وثقة على المحك (٣١ ديسمبر ٢٠٢٦).
    """
    import json
    out = []
    meta = json.loads((ROOT / 'data' / 'codes-meta.json').read_text(encoding='utf-8'))['codes']
    official = {}
    for c in meta:
        official[c['code'].lower()] = c['code']
    pages = sorted(ROOT.glob('*.html')) + sorted((ROOT / 'en').glob('*.html')) + \
        sorted((ROOT / 'articles').glob('*.html')) + sorted((ROOT / 'en' / 'articles').glob('*.html')) + \
        sorted((ROOT / 'offers').glob('*.html')) + sorted((ROOT / 'en' / 'offers').glob('*.html'))
    # عناوين الفيديوهات والكابشن بتتكتب في ملفات البيانات كمان، مش في HTML بس
    pages += [p for p in sorted((ROOT / 'data').glob('*.json')) if p.name != 'codes-meta.json']
    for p in pages:
        if not p.exists():
            continue
        # سجل التغييرات بيتولّد من رسايل الكوميت، وبيقتبس أحيانًا حالة قديمة للحرف
        # (زي سطر توحيد CM6O→cm6o) — تاريخ مش كود معروض للزائر.
        if p.name == 'changelog.html':
            continue
        text = p.read_text(encoding='utf-8')
        # السلاجات في الـURLs فيها نص شبيه بالكود (cafe-britt-cf25-cart-test) — مش كود معروض
        stripped = re.sub(r'https?://[^\s"\'<>]+', ' ', text)
        for tok in set(re.findall(r'\b[A-Za-z0-9]{3,12}\b', stripped)):
            want = official.get(tok.lower())
            if want and tok != want:
                out.append("%s: كود بحروف مختلفة «%s» بدل «%s»" % (p.relative_to(ROOT).as_posix(), tok, want))
    return out


def check_badge_contradiction():
    """صفحة بتقول «متحقق في سلة حقيقية» و«لسه مااتجربش» في نفس الوقت = تناقض يفقد الثقة."""
    out = []
    claims = ['مااتجربش في سلة', 'لسه مااتجرب', 'not been tested in a cart', 'have not tested it in a cart']
    badges = ['متحقق في سلة حقيقية', 'Checked in a real cart', 'Verified in a real cart']
    pages = sorted(ROOT.glob('*.html')) + sorted((ROOT / 'en').glob('*.html')) + \
        sorted((ROOT / 'articles').glob('*.html')) + sorted((ROOT / 'en' / 'articles').glob('*.html'))
    for p in pages:
        t = p.read_text(encoding='utf-8')
        if any(c in t for c in claims) and any(b in t for b in badges):
            out.append("%s: بادج «متحقق» مع جملة «لسه مااتجربش»" % p.relative_to(ROOT).as_posix())
    return out

def main():
    findings = check_css()
    findings += check_code_case()
    pages = []
    for c in CATS:
        pages.append(ROOT / ('category-%s.html' % c))
        pages.append(ROOT / 'en' / ('category-%s.html' % c))
    for p in pages:
        if p.exists():
            findings += check_page(p)
    if findings:
        print("FAIL — %d finding(s) over %d pages" % (len(findings), len(pages)))
        for f in findings[:60]:
            print(" -", f)
        return 1
    print("OK — %d pages clean" % len(pages))
    return 0


if __name__ == '__main__':
    sys.exit(main())
