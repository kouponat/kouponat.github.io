#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
يبني صفحات العروض الموسمية: offers/<id>.html و en/offers/<id>.html

المصادر:
  data/occasions.json      — المناسبات والتواريخ والنصوص والألوان (المفتاح: active)
  data/season-offers.json  — قواعد اختيار المتاجر + أساس التحقق لكل متجر
  data/codes-meta.json     — تصنيف كل كود (kind) وتاريخ تحققه (verified_on)
  index.html / en/index.html — كروت الأكواد + الهيدر + الفوتر (عشان الصفحة تبقى
                               متطابقة مع الموقع ومتحدثة معاه أول ما الأكواد تتغير)

الاستخدام:
  python3 scripts/occasions/build.py            # يبني كل مناسبة حالتها live أو ready
  python3 scripts/occasions/build.py new-year   # مناسبة واحدة بس
"""
import html as htmllib
import json, os, re, sys, datetime

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'build')))
import chrome  # مكوّن الهيكل: شريط التصنيفات + شريط الدول + قسم المقالات

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://kouponat.pages.dev'
TODAY = datetime.date.today().isoformat()

AR_DIGITS = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
MONTHS_AR = ['يناير', 'فبراير', 'مارس', 'أبريل', 'مايو', 'يونيو',
             'يوليو', 'أغسطس', 'سبتمبر', 'أكتوبر', 'نوفمبر', 'ديسمبر']


def ar(s):
    return str(s).translate(AR_DIGITS)


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def write(p, s):
    full = os.path.join(ROOT, p)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, 'w', encoding='utf-8') as f:
        f.write(s)
    print('  كتب', p, '(', len(s), 'بايت )')


# ---------- استخراج أجزاء من صفحات الموقع ----------
def extract_block(html, start_re):
    """يرجّع نص أول عنصر يطابق start_re بمطابقة الوسوم المتداخلة."""
    m = re.search(start_re, html)
    if not m:
        return ''
    tag = m.group(1)
    depth = 0
    for t in re.finditer(r'<(/?)%s\b[^>]*?(/?)>' % tag, html[m.start():]):
        if t.group(2) == '/':
            continue
        depth += -1 if t.group(1) == '/' else 1
        if depth == 0:
            return html[m.start():m.start() + t.end()]
    return ''


def code_cards(html):
    """list of dict(slug, code, html) لكروت الأكواد في الصفحة."""
    out = []
    for m in re.finditer(r'<div class="code-card cc-([\w\-]+)">', html):
        depth, end = 0, None
        for t in re.finditer(r'<(/?)div\b[^>]*?(/?)>', html[m.start():]):
            if t.group(2) == '/':
                continue
            depth += -1 if t.group(1) == '/' else 1
            if depth == 0:
                end = m.start() + t.end()
                break
        if not end:
            continue
        block = html[m.start():end]
        cm = re.search(r'<p class="cc-code"[^>]*>([^<]+)</p>', block)
        out.append({'slug': m.group(1),
                    'code': (cm.group(1).strip() if cm else ''),
                    'html': block})
    return out


def set_span(block, cls, new_inner):
    return re.sub(r'(<span class="%s"[^>]*>)(.*?)(</span>)' % cls,
                  lambda m: m.group(1) + new_inner + m.group(3),
                  block, count=1, flags=re.S)


HEAD = """<!doctype html>
<html lang="{lang}" dir="{dir}" class="season-page">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://gc.zgo.at https://emrldtp.cc; style-src 'self'; img-src 'self' data: https://i.ytimg.com https://kouponat.goatcounter.com https://emrldtp.cc; connect-src 'self' https://kouponat.goatcounter.com https://emrldtp.cc; frame-src https://www.youtube-nocookie.com; font-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="{theme}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="ar" href="{alt_ar}">
<link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="alternate" hreflang="x-default" href="{alt_ar}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{site_name}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="{locale}">
<link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/style.css?v={cssv}">
<link rel="stylesheet" href="/season.css?v={seasonv}">
</head>
<body class="">
"""

TAIL = """<script src="/app.js?v={jsv}" defer></script>
<script src="/season.js?v={seasonv}" defer></script>
<script data-goatcounter="https://kouponat.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def over_bar(en, name, year):
    """شريط «انتهى الموسم» — مخفي في الصفحة، وبيظهره season.js بعد نهاية النافذة."""
    if en:
        txt = (f'<strong>The {name} {year} season has ended.</strong> This page stays up as an archive: '
               'only codes that are still valid are shown. ')
        link = '<a href="https://kouponat.pages.dev/en/">The latest offers and codes →</a>'
    else:
        txt = (f'<strong>انتهى موسم {name} {year}.</strong> الصفحة باقية كأرشيف: '
               'الأكواد الظاهرة هي اللي لسه صالحة بس. ')
        link = '<a href="https://kouponat.pages.dev/">أحدث العروض والأكواد ←</a>'
    return ('<div class="season-over-bar" id="season-over" role="status" hidden>'
            f'<div class="sob-in">{txt}{link}</div></div>\n')

def bg_html(occ):
    """خلفية المناسبة للهيرو الثابت: <picture> بمقاسين + الصورة الديسكتوب كـ img."""
    bg = occ.get('bg') or {}
    if not bg.get('desk'):
        return ''
    mob = ''
    if bg.get('mob'):
        mob = '<source media="(max-width:720px)" srcset="%s"' % bg['mob']
        if bg.get('mw'):
            mob += ' width="%s" height="%s"' % (bg['mw'], bg.get('mh', ''))
        mob += '>'
    return ('<div class="sb-bg" aria-hidden="true"><picture>' + mob
            + '<img src="%s" alt="" width="%s" height="%s" fetchpriority="high" decoding="async">'
              '</picture></div>\n' % (bg['desk'], bg.get('dw', ''), bg.get('dh', '')))


def bg_style(occ):
    """object-position لكل مقاس، على السكشن نفسه."""
    bg = occ.get('bg') or {}
    if not bg.get('pos'):
        return ''
    css = '--sb-pos:%s' % bg['pos']
    if bg.get('pos_mob'):
        css += ';--sb-pos-mob:%s' % bg['pos_mob']
    return ' style="%s"' % css



# ---------- السلايدر: نفس مكوّن الرئيسية (app.js + style.css) ببيانات الموسم ----------
# السلايد بياخد صورة المتجر من قواعد .ds-life3 في style.css، فمفيش سلايد لمتجر
# مالوش صورة عندنا. الأرقام كلها من كارت الصفحة نفسه، مش مكتوبة هنا.
SLUG_KEY = {'qasralawani': 'qasr-alawani'}


def text_of(fragment):
    t = re.sub(r'<[^>]+>', ' ', fragment)
    return re.sub(r'\s+', ' ', htmllib.unescape(t)).strip()


def card_parts(block):
    def one(pat):
        m = re.search(pat, block, re.S)
        return text_of(m.group(1)) if m else ''
    logo = re.search(r'<span class="cc-logo"><img src="([^"]+)"', block)
    op = re.search(r'data-open="([^"]*)"', block)
    return {
        'name': one(r'<p class="cc-name"[^>]*>(.*?)</p>'),
        'code': one(r'<p class="cc-code"[^>]*>(.*?)</p>'),
        'badge': one(r'<span class="cc-badge-sm"[^>]*>(.*?)</span>'),
        'chips': [text_of(c) for c in re.findall(r'<span class="cc-chip"[^>]*>(.*?)</span>', block, re.S)],
        'logo': htmllib.unescape(logo.group(1)) if logo else '',
        'open': htmllib.unescape(op.group(1)) if op else '',
        'basis': one(r'<p class="cc-basis">.*?<span>(.*?)</span>'),
    }


def offer_text(p, en):
    """سطر العرض على السلايد = شارة الكارت + شرائحه. لو العرض كاش باك (شارة بس
    من غير رقم)، الرقم والسقف بيتاخدوا من سطر التحقق نفسه — نفس أرقام الكارت."""
    chips = []
    for c in p['chips']:
        if c and c not in chips:
            chips.append(c)
    if chips and chips[0] == p['badge']:
        chips = chips[1:]
    bits = (chips if any('%' in c for c in chips) else [p['badge']] + chips)
    s = ' · '.join([b for b in bits if b])
    cash = ('cashback' in p['badge'].lower()) or ('كاش باك' in p['badge'])
    if cash and not any('%' in c for c in p['chips']):
        m = re.search(r'\(([^)]*%[^)]*)\)', p['basis'])
        if m:
            s += ' · ' + m.group(1)
        else:
            for seg in p['basis'].split('·'):
                if '%' in seg:
                    s += ' · ' + seg.strip()
                    break
    return s


def photo_keys():
    css = read('style.css')
    return set(re.findall(r'ds-life3\[data-store="([\w-]+)"\]\s*\.ds-photo', css))


def build_slides(ar_sel, en_sel):
    keys = photo_keys()
    en_by = {c['slug']: c for c in en_sel}
    out = []
    for c in ar_sel:
        slug = c['slug']
        key = SLUG_KEY.get(slug, slug)
        if key not in keys:
            continue
        a = card_parts(c['html'])
        e = card_parts(en_by[slug]['html']) if slug in en_by else a
        out.append({
            'id': key,
            'layout': 'photo',
            'name_ar': a['name'], 'name_en': e['name'] or a['name'],
            'logo': a['logo'],
            'code': a['code'],
            'pct_ar': offer_text(a, False), 'pct_en': offer_text(e, True),
            'note_ar': a['basis'], 'note_en': e['basis'] or a['basis'],
            'open': a['open'],
        })
    return out


def slider_html(occ_id, en):
    label = 'Top deals' if en else 'أقوى العروض'
    prev = 'Previous offer' if en else 'العرض السابق'
    nxt = 'Next offer' if en else 'العرض التالي'
    pick = 'Choose an offer' if en else 'اختيار العرض'
    return ('<section class="deals-slider is-v2" id="top-deals" data-src="/data/offers-%s.json" hidden '
            'aria-roledescription="carousel" aria-label="%s">\n'
            ' <div class="ds-track" id="ds-track"></div>\n'
            ' <button class="ds-arrow ds-prev" type="button" aria-label="%s">\u2039</button>\n'
            ' <button class="ds-arrow ds-next" type="button" aria-label="%s">\u203a</button>\n'
            ' <div class="ds-dots" id="ds-dots" role="tablist" aria-label="%s"></div>\n'
            '</section>\n') % (occ_id, label, prev, nxt, pick)


def build_page(occ, cards, header, footer, cssv, jsv, seasonv, lang):
    en = lang == 'en'
    name = occ['name_en'] if en else occ['name_ar']
    year = occ['year_en'] if en else occ['year_ar']
    copy = occ['copy']
    title_txt = copy['title_en'] if en else copy['title_ar']
    sub = copy['sub_en'] if en else copy['sub_ar']
    note = copy['note_en'] if en else copy['note_ar']
    path_ar, path_en = occ['offers_ar'], occ['offers_en']
    canonical = SITE + (path_en if en else path_ar)
    n = len(cards)
    nn = str(n) if en else ar(n)
    ttl = (f"{title_txt} — {nn} verified codes | Al-Koud Al-Sahih" if en
           else f"{title_txt} — {nn} متجرًا متحققًا في سلة | الكود الصح")
    desc = f"{title_txt}. {sub} " + (
        f"{n} stores, each with the basis of its check." if en
        else f"{nn} متجرًا، وجنب كل كود أساس التحقق بتاعه.")
    if len(desc) > 300:
        desc = desc[:297].rstrip() + '…'

    facts = []
    if en:
        facts += [f'<span class="sh-fact"><b>{nn}</b> stores</span>',
                  '<span class="sh-fact">Cart-tested codes</span>',
                  f'<span class="sh-fact">{name} {year}</span>']
    else:
        facts += [f'<span class="sh-fact"><b>{nn}</b> متجرًا</span>',
                  '<span class="sh-fact">أكواد متحققة في سلة</span>',
                  f'<span class="sh-fact">{name} {year}</span>']

    hero = f"""<section class="season-hero{' has-bg' if bg_html(occ) else ''}" data-occasion="{occ['id']}"{bg_style(occ)}>
{bg_html(occ)}  <div class="wrap">
    <p class="sh-kicker">{name} {year} · {'Store offers' if en else 'عروض المتاجر'}</p>
    <h1>{title_txt}</h1>
    <p class="sh-sub">{sub}</p>
    <p class="sh-facts">{''.join(facts)}</p>
  </div>
</section>
"""

    if en:
        note_html = (f'<strong>These are the stores’ own offers.</strong> {note} '
                     'Every code below shows the basis of its check: a real cart test, or the store’s own programme. '
                     'A code we cannot stand behind is not on this page.')
        how_title = 'How to use the code'
        steps = [
            ('Copy the code', 'Press the button on the card: the code is copied and the store opens in a new tab.'),
            ('Put the item in the cart', 'The code is entered at checkout, not in the cart.'),
            ('Paste it in the coupon box', 'The discount shows in the order summary before you pay. If it does not show, do not complete the order.'),
        ]
        how_extra = 'A cashback code does not change the cart total: the amount comes back to you after the purchase, under the store’s terms.'
        back = f'<a href="{SITE}/">All stores and codes</a> · <a href="{SITE}/articles">Guides and cart tests</a>'
    else:
        note_html = (f'<strong>هذه عروض المتاجر نفسها.</strong> {note} '
                     'ومع كل كود أساس التحقق الخاص به: تجربة سلة حقيقية، أو برنامج المتجر نفسه. '
                     'وأي كود لا نستطيع الوقوف وراءه لا يظهر في هذه الصفحة.')
        how_title = 'كيف تستخدم الكود'
        steps = [
            ('انسخ الكود', 'اضغط الزر في الكارت: يُنسخ الكود ويُفتح المتجر في تبويب جديد.'),
            ('أضف المنتج إلى السلة', 'الكود يُدخل في صفحة الدفع، لا في السلة.'),
            ('الصقه في خانة الكوبون', 'يظهر الخصم في ملخص الطلب قبل الدفع. إذا لم يظهر، لا تُكمل الطلب.'),
        ]
        how_extra = 'كود الكاش باك لا يغيّر إجمالي السلة: المبلغ يعود إليك بعد الشراء حسب شروط المتجر.'
        back = f'<a href="{SITE}/">كل المتاجر والأكواد</a> · <a href="{SITE}/articles">المقالات وتجارب السلة</a>'

    steps_html = ''.join(f'<li><b>{a}</b><span>{b}</span></li>' for a, b in steps)
    warn_ico = ('<svg class="sn-ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
                '<path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                'd="M12 3.5 2.8 20h18.4L12 3.5Z"/>'
                '<path fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" '
                'd="M12 9.6v4.6M12 17.2h.01"/></svg>')

    return (HEAD.format(lang='en' if en else 'ar', dir='ltr' if en else 'rtl',
                        title=ttl, desc=desc, theme='#0b2247', canonical=canonical,
                        alt_ar=SITE + path_ar, alt_en=SITE + path_en,
                        site_name='Al-Koud Al-Sahih' if en else 'الكود الصح',
                        locale='en_US' if en else 'ar_SA',
                        cssv=cssv, seasonv=seasonv)
            + header + '\n' + chrome.bar_html('en' if en else 'ar') + '\n'
            + over_bar(en, name, year) + hero
            + slider_html(occ['id'], en)
            + '<div class="season-note"><div class="sn-in">' + warn_ico
            + f'<p>{note_html}</p></div></div>\n'
            + '<section class="codes-sec" id="codes" aria-labelledby="codes-h"><div class="wrap">'
            + f'<div class="codes-head"><h2 id="codes-h">{("Verified codes" if en else "الأكواد المتحققة")}</h2><span class="codes-n" id="codes-n">{nn} {("codes" if en else "كودًا")}</span></div>'
            + f'<p class="codes-sub">{sub}</p>'
            + '<div class="codes-grid">' + '\n'.join(c['html'] for c in cards) + '</div>'
            + '</div></section>\n'
            + f'<section class="wrap"><div class="panel reveal"><h2 class="mt0">{how_title}</h2>'
              f'<ol class="season-steps">{steps_html}</ol><p class="codes-note">{how_extra}</p></div>'
            + f'<p class="codes-note">{back}</p></div>\n'
            + chrome.articles_html('en' if en else 'ar') + '\n'
            + footer + '\n'
            + TAIL.format(jsv=jsv, seasonv=seasonv))


def main():
    only = sys.argv[1] if len(sys.argv) > 1 else None
    occ_doc = json.loads(read('data/occasions.json'))
    sel = json.loads(read('data/season-offers.json'))
    codes = json.loads(read('data/codes-meta.json'))['codes']
    meta = {c['slug']: c for c in codes}
    meta_by_code = {str(c.get('code', '')).strip().lower(): c for c in codes}
    ar_html, en_html = read('index.html'), read('en/index.html')
    cssv = re.search(r'style\.css\?v=([\w]+)', ar_html).group(1)
    jsv = re.search(r'app\.js\?v=([\w]+)', ar_html).group(1)
    seasonv = datetime.datetime.now().strftime('%Y%m%d%H%M')
    ar_cards = code_cards(ar_html)
    en_cards = {c['slug']: c for c in code_cards(en_html)}
    header_ar = extract_block(ar_html, r'<(header)\b[^>]*class="site-head"[^>]*>')
    footer_ar = extract_block(ar_html, r'<(footer)\b[^>]*class="site-foot"[^>]*>')
    header_en = extract_block(en_html, r'<(header)\b[^>]*class="site-head"[^>]*>')
    footer_en = extract_block(en_html, r'<(footer)\b[^>]*class="site-foot"[^>]*>')

    def m_of(slug, code):
        return meta.get(slug) or meta_by_code.get(str(code).strip().lower()) or {}

    def include_card(card):
        if card['slug'] in sel['include'].get('also', []):
            return True
        m = m_of(card['slug'], card['code'])
        return (m.get('kind') in sel['include'].get('kinds', [])) and bool(m.get('verified_on'))

    selected = [c for c in ar_cards if include_card(c)]
    print('متاجر داخلة الصفحة:', len(selected), [c['slug'] for c in selected])
    print('متاجر مستبعدة:', [c['slug'] for c in ar_cards if not include_card(c)])

    def annotate(slug, html, en, code=''):
        m = m_of(slug, code)
        cash = slug in sel.get('cashback', [])
        basis = sel.get('basis', {}).get(slug, {}).get('en' if en else 'ar')
        if not basis:
            d = m.get('verified_on') or ''
            if d:
                dt = datetime.date.fromisoformat(d)
                d = (dt.strftime('%d %b %Y') if en
                     else ar(f'{dt.day} {MONTHS_AR[dt.month - 1]} {dt.year}'))
            basis = (f'Real cart test · {d}' if en else f'سلة حقيقية · {d}')
        # نوع العرض: كارت الكاش باك بياخد تنبيه واضح إن المبلغ مبيتخصمش من السلة،
        # وباقي الكروت شارة الخصم الموجودة أصلًا في الكارت كفاية (مفيش تكرار للشارة)
        h = html
        # سطر التحقق: بلوك مقروء بدل السطر الصغير المزنوق، والرابط لوحده تحتيه
        fm = re.search(r'<p class="cc-foot">(.*?)</p>', h, re.S)
        if fm:
            foot = fm.group(1)
            report = re.search(r'<a class="cc-report".*?</a>', foot, re.S)
            report = report.group(0) if report else ''
            block = (f'<p class="cc-basis"><span class="cc-ok" aria-hidden="true">✓</span>'
                     f'<span>{basis}</span></p>')
            if report:
                block += f'<p class="cc-foot">{report}</p>'
            h = h[:fm.start()] + block + h[fm.end():]
        if cash:
            note_txt = sel['cashback_note']['en' if en else 'ar']
            i = h.rfind('</div>')
            h = h[:i] + f'<p class="cc-cb">{note_txt}</p>' + h[i:]
        exp = (m.get('expires') or '').strip()
        if exp:
            h = h.replace('class="code-card cc-' + slug + '"',
                          f'class="code-card cc-{slug}" data-expires="{exp}"', 1)
        return {'slug': slug, 'html': h}

    built = []
    for occ in occ_doc['occasions']:
        if only and occ['id'] != only:
            continue
        if occ.get('status') not in ('live', 'ready'):
            continue
        ar_sel = [annotate(c['slug'], c['html'], False, c['code']) for c in selected]
        en_sel = [annotate(s, en_cards[s]['html'], True, en_cards[s]['code'])
                  for s in (c['slug'] for c in selected) if s in en_cards]
        slides = build_slides(ar_sel, en_sel)
        write(f"data/offers-{occ['id']}.json",
              json.dumps({'offers': slides}, ensure_ascii=False, indent=1) + '\n')
        print('  سلايدات:', len(slides), [x['id'] for x in slides])
        write(f"offers/{occ['id']}.html",
              build_page(occ, ar_sel, header_ar, footer_ar, cssv, jsv, seasonv, 'ar'))
        write(f"en/offers/{occ['id']}.html",
              build_page(occ, en_sel, header_en, footer_en, cssv, jsv, seasonv, 'en'))
        built.append(occ['id'])

    if built:
        sm = read('sitemap.xml')
        for oid in built:
            for url in (f'{SITE}/offers/{oid}', f'{SITE}/en/offers/{oid}'):
                sm = re.sub(r'\s*<url><loc>%s</loc>.*?</url>' % re.escape(url), '', sm, flags=re.S)
                entry = (f'\n  <url><loc>{url}</loc><lastmod>{TODAY}</lastmod>'
                         f'<changefreq>daily</changefreq><priority>0.8</priority></url>')
                sm = sm.replace('</urlset>', entry + '\n</urlset>')
        write('sitemap.xml', sm)
    print('خلص:', built)


if __name__ == '__main__':
    main()
