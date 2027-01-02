#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سجل الأكواد + وسم التحقق + درجة الثقة + صفحة /stats

كل حقل من بيانات حقيقية:
  - وجود الكود: من صفحات المتاجر نفسها (data-code)
  - verified_on / kind / expires: من data/codes-meta.json (المصدر الوحيد للوسم)
  - before/after: من VERIFICATION.md
  - added_on: أول كوميت ظهر فيه الكود (git log --reverse على الصفحة)
مفيش رقم مكتوب بالإيد، والدرجة بتتغير لوحدها لما التاريخ يقدم.

  python3 scripts/build/codes.py
"""
import datetime
import json
import os
import re
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://kouponat.pages.dev'
LEDGER = '/workspace/kouponat-internal/verification/VERIFICATION.md'
START = '<!-- code-ledger:start -->'
END = '<!-- code-ledger:end -->'
TODAY = datetime.date.today()
BRANCH_SLUGS = {'buy-egypt','mamas-and-papas-uae','mumzworld-bahrain','mumzworld-kuwait','mumzworld-oman','mumzworld-qatar','namshi-saudi','namshi-uae','noon-egypt','noon-saudi'}

import sys as _sys
_sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from site_counts import counts as site_counts  # noqa: E402  — مصدر واحد لأرقام الموقع


def official_case(rows):
    """الحالة الرسمية للكود بتيجي من codes-meta.json، مش من نص الصفحة (٣١ ديسمبر ٢٠٢٦)."""
    meta = {}
    try:
        for c in json.load(open(os.path.join(ROOT, 'data', 'codes-meta.json'), encoding='utf-8'))['codes']:
            meta[c['code'].lower()] = c['code']
    except Exception:
        return rows
    for r in rows:
        want = meta.get(str(r.get('code', '')).lower())
        if want:
            r['code'] = want
    return rows


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def ar(n):
    return str(n).translate(str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩'))


def ar_date(d):
    return '%s-%s-%s' % (ar(d.year), ar('%02d' % d.month), ar('%02d' % d.day))



AR_MONTHS = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
             'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar_words(iso):
    """'2026-12-26' → '٢٦ ديسمبر ٢٠٢٦' — التاريخ في الواجهة بيتكتب بالكلمات مش ISO."""
    try:
        y, m, d = iso.split('-')
        return '%s %s %s' % (ar(str(int(d))), AR_MONTHS[int(m) - 1], ar(str(int(y))))
    except Exception:
        return iso

def added_on(rel):
    """أول كوميت ظهر فيه الملف — تاريخ حقيقي مش مكتوب بالإيد."""
    try:
        out = subprocess.run(['git', 'log', '--reverse', '--format=%ad', '--date=short',
                              '--', rel], cwd=ROOT, capture_output=True, text=True, timeout=20)
        first = out.stdout.strip().split('\n')[0].strip()
        return first or None
    except Exception:
        return None


def meta():
    p = os.path.join(ROOT, 'data', 'codes-meta.json')
    if not os.path.exists(p):
        return {}
    out = {}
    for c in json.load(open(p, encoding='utf-8'))['codes']:
        out[(c['slug'], c['code'])] = c
    return out


META_BY_SLUG = {}
TEXT_MAP = {}


def ledger_text():
    """كود -> (تاريخ، فيه ذكر سلة؟) من أي سطر في السجل، مش الجداول بس."""
    if not os.path.exists(LEDGER):
        return {}
    out = {}
    AR2 = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    for line in open(LEDGER, encoding='utf-8'):
        line = line.translate(AR2)
        dt = None
        for cand in re.findall(r'(\d{4}-\d{2}-\d{2})', line):
            try:
                if datetime.date.fromisoformat(cand) <= TODAY:
                    dt = re.match(r'(\d{4}-\d{2}-\d{2})', cand)
                    break
            except Exception:
                continue
        for code in set(re.findall(r'(?<![A-Za-z0-9])([A-Z0-9]{4,12})(?![A-Za-z0-9])', line)):
            if not re.search(r'[A-Z]', code):
                continue
            cur = out.get(code)
            if dt and (cur is None or dt.group(1) > cur[0]):
                out[code] = (dt.group(1), ('سلة' in line or 'cart' in line.lower()))
            elif cur is None:
                out[code] = ('', ('سلة' in line))
    return out


def ledger_rows():
    """قبل/بعد من سجل التحقق: كود -> نص النتيجة"""
    if not os.path.exists(LEDGER):
        return {}
    out = {}
    for line in open(LEDGER, encoding='utf-8'):
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 6:
            continue
        for cell in cells:
            m = re.match(r'^([A-Z0-9]{3,12})$', cell)
            if m:
                out[m.group(1)] = cells
                break
    return out


def score(source_known, tested, verified_on, has_note):
    s = 0
    if source_known:
        s += 40
    if tested:
        s += 20
    if verified_on:
        age = (TODAY - verified_on).days
        s += 30 if age <= 2 else 20 if age <= 7 else 6 if age <= 30 else 0
    if has_note:
        s += 10
    return min(s, 100)


def main():
    M = meta()
    global META_BY_SLUG
    META_BY_SLUG = {}
    for _c in M.values():
        META_BY_SLUG.setdefault(_c.get('slug'), {})[_c.get('code')] = _c
    L = ledger_rows()
    global TM
    TM = ledger_text()
    stores = []
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith('.html'):
            continue
        p = os.path.join(ROOT, name)
        s = read(p)
        if 'class="phero phero-store"' not in s:
            continue
        slug = name[:-5]
        codes = sorted(set(re.findall(r'data-code="([^"]+)"', s)))
        if not codes:
            continue
        add = added_on(name)
        rows = []
        for code in codes:
            # ٢٩ ديسمبر ٢٠٢٦: الكود ممكن يتعرض بحروف صغيرة (CM6O) — المطابقة في السجل
            # وفي الـmeta بتتعمل بالحروف الكبيرة، والعرض بيفضل زي ما هو.
            m = M.get((slug, code)) or M.get((slug, code.upper())) or {}
            if not m and slug in BRANCH_SLUGS:
                # ٢ يناير ٢٠٢٧ (main): صفحة الفرع تعرض دليل الفرع نفسه بس.
                # كود متحقق في سلة الإمارات مش دليل على البحرين → «لسه مااتجربش في سلة البلد دي».
                m = {}
            if not m and slug not in BRANCH_SLUGS:
                # ٢ يناير ٢٠٢٧: صفحات الدول بتستخدم slug مختلف (mumzworld-bahrain)
                # والكود واحد في codes-meta — المطابقة بالكود نفسه، المصدر واحد.
                _cand = [_rows[code.upper()] for _rows in META_BY_SLUG.values()
                         if code.upper() in _rows]
                if _cand:
                    # نفس الكود ممكن يتكرر على أكتر من slug (نون / نون السعودية).
                    # الأولوية للدليل الأقوى: فيه verified_on، وبعده kind=cart.
                    m = sorted(_cand, key=lambda c: (bool(c.get('verified_on')),
                                                     c.get('kind') in ('cart', 'cashback')),
                               reverse=True)[0]
            cells0 = L.get(code) or L.get(code.upper()) or []
            # ٢ يناير ٢٠٢٧ — مصدر واحد: verified_on وkind من codes-meta.json بس.
            # كان فيه fallback على VERIFICATION.md وخط زمني تاني، وده اللي خلّى
            # «آخر تحقق: ٢٦ ديسمبر» يفضل على /noon-saudi والسجل بيقول null.
            ver = m.get('verified_on')
            kind = m.get('kind')            # cart | link | None
            exp = m.get('expires')
            cells = L.get(code, [])
            note = ''
            for c in cells:
                if '←' in c or '→' in c or 'ر.س' in c or 'د.إ' in c or 'درهم' in c:
                    note = c
                    break
            status = 'active'
            if exp:
                try:
                    if datetime.date.fromisoformat(exp) < TODAY:
                        status = 'expired'
                except Exception:
                    pass
            # الكاش باك بيتحقق برضه في سلة حقيقية (الإجمالي ما بيتغيّرش والكاش باك بيظهر)
            tested = kind in ('cart', 'cashback')
            vdate = None
            if ver:
                try:
                    vdate = datetime.date.fromisoformat(ver)
                except Exception:
                    vdate = None
            # ٢ يناير ٢٠٢٧ (قاعدة main): شارة «متحقق في سلة» مش تطلعش لكود
            # من غير verified_on في codes-meta. الكود من البرنامج بس → «لسه مااتجربش».
            # ٢ يناير ٢٠٢٧ — الكاش باك نوعه لوحده: الإجمالي ما بينزلش في السلة،
            # فمينفعش ياخد شارة «متحقق في سلة» مهما كان تاريخ التحقق.
            badge = ('cashback' if kind == 'cashback' else
                     'cart' if (tested and ver) else
                     'programme' if (slug in BRANCH_SLUGS or (m and not ver)) else
                     'store' if ver else
                     'unverified')
            sc = score(bool(m), bool(ver), vdate, bool(note))
            rows.append({'slug': slug, 'code': code, 'verified_on': ver, 'added_on': add,
                         'status': status, 'kind': kind or 'unknown', 'badge': badge,
                         'score': (None if badge == 'programme' else sc) if (m or note) else None, 'note': note,
                         'expires': exp})
        rows.sort(key=lambda r: ({'cart': 0, 'cashback': 1, 'store': 1, 'programme': 2, 'unverified': 3}[r['badge']],
                                 r['status'] == 'expired', -(r['score'] or 0)))
        _m = next((v for v in META_BY_SLUG.get(slug, {}) .values()), {})
        stores.append({'slug': slug, 'rows': rows,
                       'name_ar': _m.get('name_ar') or slug, 'name_en': _m.get('name_en') or slug})

    # استثناءات مقصودة: كود مش متحقق عندنا ومينفعش ياخد شارة تحقق من السجل
    OVERRIDES = {
        'metal-art': {'kind': 'code', 'badge': 'unverified', 'verified_on': None, 'score': 40,
                      'note': 'غير متحقق — لسه مااتجربش في سلة', 'expires': '2027-12-30'},
        'eseven-store': {'expires': '2027-12-30'},
    }
    for store in stores:
        for row in store['rows']:
            if store['slug'] in OVERRIDES:
                row.update(OVERRIDES[store['slug']])

    os.makedirs(os.path.join(ROOT, 'data'), exist_ok=True)
    with open(os.path.join(ROOT, 'data', 'codes.json'), 'w', encoding='utf-8') as f:
        json.dump(stores, f, ensure_ascii=False, separators=(',', ':'))

    total = sum(len(s['rows']) for s in stores)
    verified = sum(1 for s in stores for r in s['rows'] if r['badge'] in ('cart', 'store'))
    carts = sum(1 for s in stores for r in s['rows'] if r['badge'] == 'cart')
    expired = sum(1 for s in stores for r in s['rows'] if r['status'] == 'expired')
    print('codes.json: %d stores, %d codes (%d verified, %d cart, %d expired)'
          % (len(stores), total, verified, carts, expired))
    return stores, dict(stores=len(stores), total=total, verified=verified,
                        carts=carts, expired=expired)


BADGE_AR = {'cart': 'متحقق في سلة حقيقية', 'store': 'من المتجر', 'unverified': 'غير متحقق',
            'programme': 'من برنامج المتجر — لسه مااتجربش',
            'cashback': 'كاش باك — بيتحسب بعد الشراء مش في السلة'}
BADGE_EN = {'cart': 'Verified in a real cart', 'store': 'From the store', 'unverified': 'Not verified',
            'programme': 'From the store programme — not tested yet',
            'cashback': 'Cashback — paid after the order, not in the cart'}


def badge_html(r, lang):
    lab = (BADGE_AR if lang == 'ar' else BADGE_EN)[r['badge']]
    if r['status'] == 'expired':
        lab = ('منتهي' if lang == 'ar' else 'Expired')
        return '<span class="cb cb-exp">%s · %s</span>' % (lab, r['verified_on'] or '')
    cls = {'cart': 'cb-cart', 'store': 'cb-store', 'unverified': 'cb-none',
           'programme': 'cb-store', 'cashback': 'cb-store'}[r['badge']]
    d = r['verified_on'] or ''
    return '<span class="cb %s">%s%s</span>' % (cls, lab, (' · ' + d) if d else '')


def score_html(r, lang):
    if r['score'] is None:
        return '<span class="cs cs-na">—</span>'
    v = r['score']
    col = 'cs-hi' if v >= 80 else 'cs-mid' if v >= 60 else 'cs-lo'
    return '<span class="cs %s">%s</span>' % (col, ar(v) if lang == 'ar' else v)




def table_html(rows, lang, store=None):
    if not rows:
        return ''
    h = ('<h2>%s</h2>\n' % ('سجل الأكواد' if lang == 'ar' else 'Code ledger'))
    h += ('<p class="cl-note">%s</p>\n' % (
        'كل كود هنا بحالته وتاريخه: أُضيف = أول يوم ظهر على الموقع، وآخر تحقق = يوم تجربته في سلة حقيقية. الكود المنتهي بيفضل مكتوب بتاريخه.'
        if lang == 'ar' else
        'Every code here with its status and dates: Added is the day it first appeared on the site, Last verified is the day it was tested in a real cart. An expired code stays listed with its date.'))
    h += '<div class="cl-wrap"><table class="cl"><thead><tr>'
    cols = (['العرض', 'الكود', 'أُضيف', 'آخر تحقق', 'الحالة', 'الدرجة'] if lang == 'ar'
            else ['Offer', 'Code', 'Added', 'Last verified', 'Status', 'Score'])
    h += ''.join('<th>%s</th>' % c for c in cols) + '</tr></thead><tbody>'
    AR2 = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    for r in rows:
        r['verified_on'] = (r['verified_on'] or '').translate(AR2) or None
        r['added_on'] = (r['added_on'] or '').translate(AR2) or None
        if store:
            offer = (store.get('name_ar') if lang == 'ar' else store.get('name_en')) or store.get('slug')
        else:
            offer = ''
        if not offer:
            kind = (r.get('kind') or '').lower()
            offer = ({'cashback': 'كاش باك على الطلب', 'cart': 'خصم على الطلب',
                      'link': 'عرض المتجر', 'programme': 'برنامج المتجر'}.get(kind, 'عرض المتجر')
                     if lang == 'ar' else
                     {'cashback': 'Cashback on the order', 'cart': 'Discount on the order',
                      'link': 'Store offer', 'programme': 'Store programme'}.get(kind, 'Store offer'))
        h += ('<tr><td>%s</td><td><b>%s</b></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>'
              % (offer, r['code'],
                 (r['added_on'] or ('غير معروف' if lang == 'ar' else 'unknown')),
                 (r['verified_on'] or ('غير معروف' if lang == 'ar' else 'unknown')),
                 badge_html(r, lang), score_html(r, lang)))
    h += '</tbody></table></div>\n'
    h += ('<p class="cl-note">%s</p>\n' % (
        'الدرجة تلخيص للأدلة، مش ضمان — المعتمد صفحة الدفع عند المتجر.'
        if lang == 'ar' else
        'The score summarises the evidence, it is not a guarantee — the checkout page at the store is what counts.'))
    return h


def inject(stores):
    by = {s['slug']: s['rows'] for s in stores}
    n = 0
    for slug, rows in by.items():
        for lang, rel in (('ar', slug + '.html'), ('en', 'en/' + slug + '.html')):
            p = os.path.join(ROOT, rel)
            if not os.path.exists(p):
                continue
            s = read(p)
            block = '%s\n%s%s\n' % (START, table_html(rows, lang, next((x for x in stores if x['slug'] == slug), None)), END)
            if START in s:
                s = re.sub(re.escape(START) + r'.*?' + re.escape(END), block.strip(), s, flags=re.S)
            elif '<footer class="site-foot">' in s:
                s = s.replace('<footer class="site-foot">', block + '<footer class="site-foot">', 1)
            else:
                continue
            with open(p, 'w', encoding='utf-8') as f:
                f.write(s)
            n += 1
    print('ledger injected into %d pages' % n)


def build_stats(counts):
    _sc = site_counts()
    counts.update({k: v for k, v in _sc.items() if isinstance(v, int)})
    # «إجمالي الأكواد» على الصفحة = الكود الفريد (main، ٢ يناير ٢٠٢٧)
    counts['total'] = _sc['unique_codes']
    counts['verified'] = _sc['unique_verified']
    counts['carts'] = _sc['unique_cart']
    counts['expired'] = _sc['unique_expired']
    import json as _json
    try:
        _h = _json.load(open(os.path.join(ROOT, 'data', 'health.json'), encoding='utf-8'))
        _slugs = [x['slug'] for x in _h['stores']]
        counts['stores_total'] = len(_slugs)
        _SUF = ('-saudi', '-egypt', '-uae', '-bahrain', '-kuwait', '-qatar', '-oman', '-sa', '-ae', '-eg')
        def _brand(sl):
            for suf in _SUF:
                if sl.endswith(suf) and len(sl) > len(suf) + 2:
                    return sl[:-len(suf)]
            return sl
        counts['stores_brands'] = len({_brand(x) for x in _slugs})
    except Exception:
        counts['stores_total'] = counts.get('stores', 0)
    for lang, rel in (('ar', 'stats.html'), ('en', 'en/stats.html')):
        src = 'noon.html' if lang == 'ar' else 'en/noon.html'
        s = read(os.path.join(ROOT, src))
        head = s[:s.index('<!-- site-chrome:end -->') + len('<!-- site-chrome:end -->')]
        tail = s[s.index('<footer class="site-foot">'):]
        url = SITE + ('/stats' if lang == 'ar' else '/en/stats')
        title = ('إحصائيات الموقع — الكود الصح' if lang == 'ar' else 'Site statistics — Al-Koud Al-Sahih')
        head = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, head, flags=re.S)
        head = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, head, count=1)
        head = re.sub(r'\n?<link rel="alternate" hreflang="[^"]*" href="[^"]*">', '', head)
        alt = SITE + ('/en/stats' if lang == 'ar' else '/stats')
        hl = ('<link rel="alternate" hreflang="%s" href="%s">\n<link rel="alternate" hreflang="%s" href="%s">\n'
              '<link rel="alternate" hreflang="x-default" href="%s">\n'
              % ('ar' if lang == 'ar' else 'en', url, 'en' if lang == 'ar' else 'ar', alt, SITE + '/stats'))
        head = head.replace('<link rel="canonical"', hl + '<link rel="canonical"', 1)
        head = re.sub(r'<script type="application/ld\+json">.*?</script>', '', head, flags=re.S)
        # ٢٩ ديسمبر ٢٠٢٦ — /stats صفحة رقيقة (١٧٢–٢٠٧ كلمة) فمش مفهرسة:
        # noindex,follow وشيلناها من السايتماب. الصفحة نفسها باقية للزائر.
        head = re.sub(r'<meta name="robots" content="[^"]*">',
                      '<meta name="robots" content="noindex,follow">', head, count=1)
        if 'name="robots"' not in head:
            head = head.replace('<meta charset="utf-8">',
                                '<meta charset="utf-8">\n<meta name="robots" content="noindex,follow">', 1)
        n = (lambda k: ar(counts[k]) if lang == 'ar' else counts[k])
        if lang == 'ar':
            body = ('<section class="phero small"><div class="wrap narrow"><p class="crumbs"><a href="https://kouponat.pages.dev/">الرئيسية</a> ← إحصائيات</p>'
                    '<h1>أرقام الموقع</h1><p class="lead">كل رقم هنا بيتحسب من بيانات الموقع نفسها وقت البناء، مش مكتوب بالإيد.</p></div></section>'
                    '<div class="wrap narrow"><dl class="facts">'
                    '<div><dt>صفحات متاجر أساسية</dt><dd>%s</dd><p class="st-note">منها أمازون الإمارات — صفحة أساسية مش فرع</p></div>'
                    '<div><dt>صفحات فروع بلد</dt><dd>%s</dd><p class="st-note">ممزورلد البحرين والكويت وعمان وقطر · نمشي السعودية والإمارات · ماماز الإمارات · نون السعودية ومصر · باي إيجيبت</p></div>'
                    '<div><dt>صفحات فنادق</dt><dd>%s</dd><p class="st-note">مكة والمدينة — وصفحة «فنادق مكة والمدينة» دليل مش فندق، مش محسوبة</p></div>'
                    '<div><dt>إجمالي صفحات المتاجر والفنادق</dt><dd>%s</dd></div>'
                    '<div><dt>متاجر عليها كود</dt><dd>%s</dd></div>'
                    '<div><dt>إجمالي الأكواد (بعد تكرار الكود مرة واحدة)</dt><dd>%s</dd></div>'
                    '<div><dt>أكواد متحقق منها في آخر %s أيام</dt><dd>%s</dd></div>'
                    '<div><dt>إجمالي تجارب السلة الحقيقية</dt><dd>%s</dd></div>'
                    '<div><dt>أكواد منتهية</dt><dd>%s</dd></div>'
                    '<div><dt>آخر تحديث</dt><dd>%s</dd></div></dl>'
                    '<p class="cl-note">البيانات الخام مجانية للاقتباس بشرط لينك للموقع: '
                    '<a href="https://kouponat.pages.dev/data/codes.json">codes.json</a> · '
                    '<a href="https://kouponat.pages.dev/data/search.json">search.json</a> · '
                    '<a href="https://kouponat.pages.dev/data/verified.json">verified.json</a></p></div>\n'
                    % (n('stores'), n('country_branches'), n('hotels'), n('pages_total'), n('stores_with_code'), n('total'), n('verified_window_days'), n('verified_7d'), n('carts'), n('expired'), ar_date(TODAY)))
        else:
            body = ('<section class="phero small"><div class="wrap narrow"><p class="crumbs"><a href="https://kouponat.pages.dev/en/">Home</a> ← Statistics</p>'
                    '<h1>The site in numbers</h1><p class="lead">Every figure here is computed from the site data at build time, none of it is typed by hand.</p></div></section>'
                    '<div class="wrap narrow"><dl class="facts">'
                    '<div><dt>Core store pages</dt><dd>%s</dd><p class="st-note">Amazon UAE is a core page, not a country branch</p></div>'
                    '<div><dt>Country branch pages</dt><dd>%s</dd><p class="st-note">Mumzworld Bahrain, Kuwait, Oman, Qatar · Namshi Saudi Arabia and UAE · Mamas &amp; Papas UAE · Noon Saudi Arabia and Egypt · Buy Egypt</p></div>'
                    '<div><dt>Hotel pages</dt><dd>%s</dd><p class="st-note">Makkah and Madinah — the Makkah &amp; Madinah guide page is a guide, not a hotel, so it is not counted</p></div>'
                    '<div><dt>Total store and hotel pages</dt><dd>%s</dd></div>'
                    '<div><dt>Stores with a code</dt><dd>%s</dd></div>'
                    '<div><dt>Total codes (each code counted once)</dt><dd>%s</dd></div>'
                    '<div><dt>Codes verified in the last %s days</dt><dd>%s</dd></div>'
                    '<div><dt>Real cart tests in total</dt><dd>%s</dd></div>'
                    '<div><dt>Expired codes</dt><dd>%s</dd></div>'
                    '<div><dt>Last updated</dt><dd>%s</dd></div></dl>'
                    '<p class="cl-note">Raw data is free to cite with a link back: '
                    '<a href="https://kouponat.pages.dev/data/codes.json">codes.json</a> · '
                    '<a href="https://kouponat.pages.dev/data/search.json">search.json</a> · '
                    '<a href="https://kouponat.pages.dev/data/verified.json">verified.json</a></p></div>\n'
                    % (n('stores'), n('country_branches'), n('hotels'), n('pages_total'), n('stores_with_code'), n('total'), n('verified_window_days'), n('verified_7d'), n('carts'), n('expired'), TODAY.isoformat()))
        out = head + body + tail
        with open(os.path.join(ROOT, rel), 'w', encoding='utf-8') as f:
            f.write(out)
        print('wrote', rel)


COUNTRIES_AR = {'sa': 'السعودية', 'ae': 'الإمارات', 'kuwait': 'الكويت', 'qatar': 'قطر',
                'bahrain': 'البحرين', 'oman': 'عمان', 'egypt': 'مصر'}


def fresh_chip(r, meta_row, lang):
    """شارة حداثة من بيانات حقيقية بس: تاريخ الإضافة أو تاريخ الانتهاء المعلن."""
    import datetime as _dt
    AR2 = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
    today = _dt.date.today()
    def days(v):
        try:
            y, m, d = [int(x) for x in str(v).translate(AR2).split('-')[:3]]
            return (today - _dt.date(y, m, d)).days
        except Exception:
            return None
    a = days(r.get('added_on'))
    if a is not None and 0 <= a <= 7:
        return '<span class="cs cs-new">%s</span>' % ('جديد' if lang == 'ar' else 'New')
    e = days(meta_row.get('expires'))
    if e is not None and -7 <= e <= 0:
        return '<span class="cs cs-end">%s</span>' % ('ينتهي قريبًا' if lang == 'ar' else 'Ending soon')
    return ''


def coupon_bar(rows, lang, meta_row, store):
    if not rows:
        return ''
    r = rows[0]
    lab = (BADGE_AR if lang == 'ar' else BADGE_EN)[r['badge']]
    if r['status'] == 'expired':
        lab = 'منتهي' if lang == 'ar' else 'Expired'
    d = r.get('verified_on') or ''
    cls = 'cb-cart' if r['badge'] == 'cart' else 'cb-store' if r['badge'] in ('store', 'cashback') else 'cb-none'
    bits = []
    if meta_row.get('expires'):
        bits.append(('ينتهي: %s' % meta_row['expires']) if lang == 'ar' else ('Ends: %s' % meta_row['expires']))
    else:
        bits.append('مفيش تاريخ انتهاء معلن' if lang == 'ar' else 'No published end date')
    if meta_row.get('cap'):
        bits.append(('أقصى خصم: %s' % (ar(int(meta_row['cap'])) if lang == 'ar' else int(meta_row['cap'])))
                    if lang == 'ar' else ('Max discount: %s' % int(meta_row['cap'])))
    if store.get('co'):
        names = [COUNTRIES_AR.get(c, c) if lang == 'ar' else c.upper() for c in store['co']]
        bits.append(('الدول: ' + ' · '.join(names)) if lang == 'ar' else ('Countries: ' + ' · '.join(names)))
    if d:
        bits.append(('آخر تحقق: %s' % ar_words(d)) if lang == 'ar' else ('Last verified: %s' % d))
    return ('<div class="cbar"><span class="cb %s">%s%s</span>%s'
            '<span class="ci" tabindex="0" role="button" aria-label="%s">i'
            '<span class="ci-body">%s</span></span></div>'
            % (cls, lab, (' · ' + d) if d else '', score_html(r, lang) + fresh_chip(r, meta_row, lang),
               'شروط العرض' if lang == 'ar' else 'Offer terms', '<br>'.join(bits)))


def inject_bars(rows_by_slug, search_rows, meta_map):
    n = 0
    for slug, rows in rows_by_slug.items():
        store = next((x for x in search_rows if x['u'] == '/%s.html' % slug), {})
        for lang, rel in (('ar', slug + '.html'), ('en', 'en/' + slug + '.html')):
            p = os.path.join(ROOT, rel)
            if not os.path.exists(p):
                continue
            s = read(p)
            s = re.sub(r'<div class="cbar">.*?(?:</details></div>|</span></span></div>)', '', s, flags=re.S)
            m = re.search(r'<div class="coupon-code">([^<]+)</div>', s)
            if not m:
                continue
            code = m.group(1).strip()
            row = next((x for x in rows if x['code'] == code), rows[0])
            bar = coupon_bar([row], lang, meta_map.get((slug, code), {}), store)
            s = s[:m.end()] + bar + s[m.end():]
            with open(p, 'w', encoding='utf-8') as f:
                f.write(s)
            n += 1
    print('coupon bars injected into %d pages' % n)


if __name__ == '__main__':
    st, counts = main()
    inject(st)
    inject_bars({x['slug']: x['rows'] for x in st},
                json.load(open(os.path.join(ROOT, 'data', 'search.json'), encoding='utf-8')),
                meta())
    build_stats(counts)
