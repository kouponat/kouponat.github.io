#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة «أكواد متحقق منها النهاردة» + مقال «أول طلب» — مولّدين من سجل التحقق.

المصدر الوحيد: verification/VERIFICATION.md في الريبو الداخلي. الصفحتين بيتولّدوا
من نفس البيانات، فمستحيل رقم في الصفحة يختلف عن رقم في الجدول.

  python3 scripts/build/verified.py            # يكتب الصفحات الأربع + data/verified.json
  python3 scripts/build/verified.py --dry      # يعرض اللي هيتكتب من غير كتابة

بيتنده من tools/publish.sh قبل الفحص، فالصفحة بتتحدث مع كل دفعة نشر.
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SITE = 'https://kouponat.pages.dev'
LEDGER = '/workspace/kouponat-internal/verification/VERIFICATION.md'
WINDOW_DAYS = 7
# أكواد اتشالت من الموقع بقرار، فمش بتظهر في الصفحات المولّدة حتى لو ليها سطر ناجح
EXCLUDE = {}  # C5M18 اتأكد إنه مسجّل على حساب كودماب (٢٧ ديسمبر) — مفيش استثناءات دلوقتي

CODES_META = {}
try:
    _cm = json.load(open(os.path.join(ROOT, 'data', 'codes-meta.json'), encoding='utf-8'))
    CODES_META = {c['code']: c for c in (_cm.get('codes') or [])}
except Exception:
    CODES_META = {}

CURRENCIES = [('ج.م', 'EGP'), ('ر.س', 'SAR'), ('د.إ', 'AED'), ('د.ك', 'KWD'),
              ('ر.ع', 'OMR'), ('د.ب', 'BHD'), ('ر.ق', 'QAR'), ('ريال', 'SAR'),
              ('درهم', 'AED'), ('دينار', 'KWD'), ('جنيه', 'EGP')]


def currency_of(text):
    for tok, iso in CURRENCIES:
        if tok in (text or ''):
            return iso
    return None

AR_D = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
AR_R = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
MONTHS = {'يناير': 1, 'فبراير': 2, 'مارس': 3, 'أبريل': 4, 'ابريل': 4, 'مايو': 5,
          'يونيو': 6, 'يوليو': 7, 'أغسطس': 8, 'سبتمبر': 9, 'أكتوبر': 10,
          'نوفمبر': 11, 'ديسمبر': 12}
AR_MONTH = {1: 'يناير', 2: 'فبراير', 3: 'مارس', 4: 'أبريل', 5: 'مايو', 6: 'يونيو',
            7: 'يوليو', 8: 'أغسطس', 9: 'سبتمبر', 10: 'أكتوبر', 11: 'نوفمبر', 12: 'ديسمبر'}


def clean(s):
    s = s.replace('**', '').replace('«', '').replace('»', '')
    return re.sub(r'\s+', ' ', s).strip()


def parse_date(cell):
    s = cell.translate(AR_D)
    m = re.search(r'(\d{4})-(\d{2})-(\d{2})', s)
    if m:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.search(r'(\d{1,2})\s+([\u0600-\u06FF]+)\s+(\d{4})', s)
    if m and m.group(2) in MONTHS:
        return datetime.date(int(m.group(3)), MONTHS[m.group(2)], int(m.group(1)))
    return None


def load_rows():
    rows = []
    for line in open(LEDGER, encoding='utf-8'):
        if not line.startswith('|'):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 8 or set(cells[0]) <= set('-: '):
            continue
        code = clean(cells[1])
        if not re.fullmatch(r'[A-Za-z0-9]{2,20}', code) or code in EXCLUDE:
            continue
        res = clean(cells[6])
        if not res.startswith('ناجح'):
            continue
        d = parse_date(cells[2])
        if not d:
            continue
        rows.append({'store': clean(cells[0]), 'code': code, 'date': d,
                     'before': clean(cells[3]), 'after': clean(cells[4]),
                     'diff': clean(cells[5]), 'result': res})
    return rows


def page_for(code):
    """صفحة المتجر اللي شايلة الكود — اللينك بيتأخد من الصفحة نفسها، مش من قايمة مكتوبة."""
    for name in sorted(os.listdir(ROOT)):
        if not name.endswith('.html'):
            continue
        p = os.path.join(ROOT, name)
        s = open(p, encoding='utf-8').read()
        if 'class="phero phero-store"' not in s:
            continue
        if 'data-code="%s"' % code not in s:
            continue
        logo = re.search(r'<span class="logo-chip[^"]*"><img src="([^"]+)"[^>]*alt="([^"]*)"[^>]*width="(\d+)" height="(\d+)"', s)
        h1 = re.search(r'<h1>(.*?)</h1>', s, re.S)
        out = {'path': '/' + name[:-5], 'logo': logo.group(1) if logo else '',
               'logo_alt': logo.group(2) if logo else '',
               'w': logo.group(3) if logo else '', 'h': logo.group(4) if logo else '',
               'title': clean(re.sub('<[^>]+>', '', h1.group(1))) if h1 else '',
               'name_en': '', 'logo_en': '', 'logo_alt_en': '', 'w_en': '', 'h_en': ''}
        en = os.path.join(ROOT, 'en', name)
        if os.path.exists(en):
            e = open(en, encoding='utf-8').read()
            el = re.search(r'<span class="logo-chip[^"]*"><img src="([^"]+)"[^>]*alt="([^"]*)"[^>]*width="(\d+)" height="(\d+)"', e)
            if el:
                out.update({'logo_en': el.group(1), 'logo_alt_en': el.group(2),
                            'w_en': el.group(3), 'h_en': el.group(4),
                            'name_en': re.sub(r'\s+logo$', '', el.group(2)).strip()})
        return out
    return None


CAP_DT = re.compile(r'(سقف|أقصى|الحد الأقصى|أعلى قيمة)')


def page_terms(path):
    """(السقف المعلن، الحد الأدنى) من جدول الحقائق في صفحة المتجر — مفيش رقم مكتوب في القالب."""
    fn = os.path.join(ROOT, path.strip('/') + '.html')
    if not os.path.exists(fn):
        return '', ''
    h = open(fn, encoding='utf-8').read()
    m = re.search(r'<dl class="facts">(.*?)</dl>', h, re.S)
    if not m:
        return '', ''
    pairs = re.findall(r'<dt>(.*?)</dt>\s*<dd>(.*?)</dd>', m.group(1), re.S)
    cap = mn = ''
    for dt, dd in pairs:
        dt = clean(re.sub('<[^>]+>', '', dt)); dd = clean(re.sub('<[^>]+>', '', dd))
        if not cap and (CAP_DT.search(dt) or re.search(r'(سقف|أقصى)', dd)) and re.search(r'\d', dd.translate(AR_D)):
            cap = dd
        if not mn and 'أدنى' in dt and re.search(r'\d', dd.translate(AR_D)):
            mn = dd
    return cap[:110], mn[:80]


def build(today):
    rows = load_rows()
    keep = {}
    for r in rows:
        if (today - r['date']).days > WINDOW_DAYS or r['date'] > today:
            continue
        cur = keep.get(r['code'])
        if not cur or r['date'] >= cur['date']:
            keep[r['code']] = r
    items = []
    for code, r in keep.items():
        pg = page_for(code)
        if not pg:
            continue
        r = dict(r)
        r.update(pg)
        if not r.get('name_en') or re.search(r'[\u0600-\u06FF]', r.get('name_en') or ''):
            r['name_en'] = ' '.join(w.capitalize() for w in pg['path'].strip('/').split('-'))
        m = CODES_META.get(code, {})
        r['kind'] = m.get('kind') or 'cart'
        cap = m.get('cap')
        r['cap'] = cap
        r['currency'] = currency_of(page_terms(pg['path'])[0]) if cap is not None else None
        r['iso'] = r['date'].isoformat()
        r['date_ar'] = '%s %s %s' % (ar_num(r['date'].day), AR_MONTH[r['date'].month], ar_num(r['date'].year))
        items.append(r)
    items.sort(key=lambda x: (x['iso'], x['code']), reverse=True)
    return items


def ar_num(s):
    return str(s).translate(AR_R)


def head_foot(lang):
    src = 'azran.html' if lang == 'ar' else 'en/azran.html'
    s = open(os.path.join(ROOT, src), encoding='utf-8').read()
    i = s.index('<!-- site-chrome:start -->')
    return s[:i], s[s.index('<footer'):]



def _clip_desc(d, hi=160, lo=140):
    """قاعدة السيو: الوصف بين ١٤٠ و١٦٠ حرف. الصفحات المولّدة هنا بتتكتب في كل نشر،
    فأي قص لازم يحصل في السكربت نفسه مش في الـHTML."""
    d = re.sub(r"\s+", " ", d).strip()
    if len(d) <= hi:
        return d
    cut = d[:hi]
    i = cut.rfind(" ")
    out = (cut[:i] if i >= lo else cut).rstrip(" —-،,:")
    return out if out and out[-1] in ".!?؟…" else out + "."


def head(lang, title, desc, base, ld):
    desc = _clip_desc(desc)
    h, f = head_foot(lang)
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, h, flags=re.S)
    old = re.search(r'<meta name="description" content="([^"]*)">', h).group(1)
    h = h.replace(old, desc)
    h = h.replace('https://kouponat.pages.dev/en/azran', SITE + '/en/' + base)
    h = h.replace('https://kouponat.pages.dev/azran', SITE + '/' + base)
    h = re.sub(r'<script type="application/ld\+json">.*?</script>',
               '<script type="application/ld+json">%s</script>'
               % json.dumps(ld, ensure_ascii=False, indent=1), h, flags=re.S)
    return h, f


def en_num(s):
    s = s.translate(AR_D).replace('\u066b', '.').replace('\u066c', '')
    s = re.sub(r'[\u0600-\u06FF]+', '', s)
    s = re.sub(r'\(\s*\)', '', s)
    return re.sub(r'\s+', ' ', s).strip(' ,')


STALE_DAYS = 30


def stale(it):
    """قاعدة ٢٩ ديسمبر ٢٠٢٦: أي سعر عدّى عليه ٣٠ يوم يتشال من الكارت.
    السعر من غير تاريخ = ممنوع، والسعر القديم = بيبقى غلط."""
    d = it.get('date')
    if not isinstance(d, datetime.date):
        d = parse_date(str(d)) if d else None
    if not d:
        return True
    return (datetime.date.today() - d).days > STALE_DAYS


def card(it, lang):
    if lang == 'ar':
        name = it['store']
        src = it['logo']; alt = it['logo_alt'] or name; w = it['w']; h = it['h']
        price = ('%s ← %s' % (it['before'], it['after'])
                 if re.search(r'\d', it['after'].translate(AR_D))
                 else '%s · %s' % (it['before'], it['diff']))
        date = 'تحقق %s' % it['date_ar']
        cta = 'الصفحة والكود'
    else:
        name = it['name_en'] or it['store']
        src = it['logo_en'] or it['logo']; alt = it['logo_alt_en'] or name
        w = it['w_en'] or it['w']; h = it['h_en'] or it['h']
        b, a = en_num(it['before']), en_num(it['after'])
        price = ('%s to %s' % (b, a) if (b and a) else
                 '%s (%s)' % (b, en_num(it['diff'])) if b else 'checked in a real cart')
        date = 'Verified %s' % it['date']
        cta = 'Page and code'
    if stale(it):
        price = 'شوف السعر الحالي على المتجر' if lang == 'ar' else 'Check the current price at the store'
    logo = ('<img src="%s" alt="%s" width="%s" height="%s" loading="lazy" decoding="async">'
            % (src, alt, w, h)) if src else ''
    cap, mn = page_terms(it['path'])
    same_total = it['before'].translate(AR_D) == it['after'].translate(AR_D)
    if lang == 'ar':
        if same_total:
            note = ('كاش باك مش خصم: إجمالي السلة ما بينزلش، والكاش باك بيرجع على الحساب'
                    + (' — السقف المعلن: %s.' % cap if cap else ' — والشرط على صفحة المتجر.'))
        elif cap:
            note = 'السقف/الشرط المعلن: %s — والسلة الحقيقية أعطت %s.' % (cap, it['diff'])
        elif mn:
            note = 'الحد الأدنى المعلن: %s — والسلة أعطت %s.' % (mn, it['diff'])
        else:
            note = 'مفيش سقف أو حد أدنى معلن عندنا لهذا الكود — الشرط على صفحة المتجر.'
    else:
        c, m2 = en_num(cap), en_num(mn)
        if same_total:
            note = ('Cashback, not a discount: the cart total does not drop and the cashback returns to the account'
                    + (' — declared cap %s.' % c if c else ' — the condition is on the store page.'))
        elif c:
            note = 'Declared cap or condition: %s — the real cart gave %s.' % (c, en_num(it['diff']))
        elif m2:
            note = 'Declared minimum: %s — the cart gave %s.' % (m2, en_num(it['diff']))
        else:
            note = 'No cap or minimum is published on our side for this code — the condition is on the store page.'
    return ('<a class="vcard" href="%s%s">%s'
            '<span class="vcard-txt"><b>%s</b>'
            '<span class="vcard-price">%s</span>'
            '<span class="vcard-meta">%s &middot; %s</span></span>'
            '<span class="vcard-code">%s</span></a>'
            '<p class="vcard-note">%s</p>'
            % (SITE if lang == 'ar' else SITE + '/en', it['path'], logo,
               name, price, date, cta, it['code'], note))


def build_verified(items, today, lang):
    n = len(items)
    stores = len({i.get('path') or i['code'] for i in items})
    if lang == 'ar':
        title = 'أكواد شغالة النهاردة ٢٠٢٧ — متحقق منها في سلة حقيقية'
        if len(title) > 60:
            title = 'أكواد شغالة النهاردة: متحقق منها في آخر ٧ أيام'
        desc = ('%d كود اتأكدنا منهم في سلة حقيقية في آخر ٧ أيام، بتاريخ كل واحد جنبه. '
                'الصفحة بتتولد من سجل التحقق بتاعنا وبتتحدث مع كل نشر.' % n)
        url, alt = SITE + '/verified', SITE + '/en/verified'
        h1 = 'أكواد شغالة النهاردة — كلها متحقق منها في آخر ٧ أيام'
        lead = ('الصفحة دي مش قايمة منسوخة: كل كود تحت <b>اتجرب في سلة حقيقية</b> وبنكتب تاريخ تجربته جنبه، '
                'والكود اللي عدّى عليه أكتر من ٧ أيام بيتشال من الصفحة تلقائيًا. آخر تحديث: <b>%s</b>.'
                % ('%s %s %s' % (ar_num(today.day), AR_MONTH[today.month], ar_num(today.year))))
        stat = 'دلوقتي: <b>%s كود</b> في <b>%s متجر</b>، وكل واحد فيهم بتاريخه.' % (ar_num(n), ar_num(stores))
        empty = 'مفيش كود متحقق في آخر ٧ أيام. الصفحة بتتحدث مع أول تجربة جديدة.'
        how = ('<h2>إزاي بتتحقق الأكواد عندنا</h2><ol class="steps">'
               '<li>بنفتح المتجر وبنحط منتج في سلة حقيقية بسعر معروف.</li>'
               '<li>بنكتب الكود وبنشوف الخصم ظهر ولا لأ، وبناخد صورة للشاشة.</li>'
               '<li>بنكتب السطر في سجل التحقق بالرقمين (قبل وبعد) والتاريخ، والصفحة دي بتقرا من السجل ده مباشرة.</li>'
               '</ol><p>كود من غير سطر في السجل مش بيتكتب على الموقع، حتى لو المتجر نفسه بيقول إنه شغال.</p>')
    else:
        title = 'Codes Working Today 2027: Verified in the Last 7 Days'
        desc = ('%d codes checked in a real cart within the last 7 days, each with its verification date. '
                'The page is generated from our verification ledger on every publish.' % n)
        url, alt = SITE + '/en/verified', SITE + '/verified'
        h1 = 'Codes working today — every one checked in a real cart in the last 7 days'
        lead = ('This page is not a copied list: every code below was <b>tested in a real cart</b> and carries '
                'its test date, and anything older than 7 days drops off automatically. Last updated: <b>%s</b>.'
                % today.isoformat())
        stat = 'Right now: <b>%d codes</b> across <b>%d stores</b>, each with its date.' % (n, stores)
        empty = 'No code has been verified in the last 7 days. The page updates with the next test.'
        how = ('<h2>How we verify</h2><ol class="steps">'
               '<li>We open the store and put a known-price item in a real cart.</li>'
               '<li>We enter the code, watch whether the discount lands, and capture the screen.</li>'
               '<li>We write the row in the verification ledger with both figures and the date, and this page reads that ledger directly.</li>'
               '</ol><p>A code without a ledger row never appears on the site, even when the store itself says it works.</p>')
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'CollectionPage', '@id': url, 'url': url, 'name': title,
         'description': desc, 'inLanguage': lang, 'dateModified': today.isoformat(),
         'mainEntity': {'@type': 'ItemList', 'numberOfItems': n,
                        'itemListElement': [{'@type': 'ListItem', 'position': k + 1,
                                             'name': (it['store'] if lang == 'ar' else (it['name_en'] or it['store'])),
                                             'url': SITE + it['path']}
                                            for k, it in enumerate(items)]}},
        {'@type': 'BreadcrumbList', '@id': url + '#crumbs', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية' if lang == 'ar' else 'Home',
             'item': SITE + ('/' if lang == 'ar' else '/en/')},
            {'@type': 'ListItem', 'position': 2,
             'name': 'أكواد متحقق منها' if lang == 'ar' else 'Verified codes', 'item': url}]}]}
    h, f = head(lang, title, desc, 'verified', ld)
    body = ('\n<section class="phero small"><div class="wrap narrow">\n'
            '  <p class="crumbs"><a href="%s">%s</a> &larr; %s <a class="lang-switch" href="%s" hreflang="%s" lang="%s"><span class="ls-tgt" lang="%s">%s</span></a></p>\n'
            '  <h1>%s</h1>\n  <p class="lead">%s</p>\n  <p class="meta-row"><span>%s</span></p>\n'
            '</div></section>\n<div class="wrap narrow">\n'
            % (SITE + ('/' if lang == 'ar' else '/en/'), 'الرئيسية' if lang == 'ar' else 'Home',
               'أكواد متحقق منها' if lang == 'ar' else 'Verified codes',
               (SITE + '/en/verified') if lang == 'ar' else (SITE + '/verified'),
               'en' if lang == 'ar' else 'ar', 'en' if lang == 'ar' else 'ar',
               'en' if lang == 'ar' else 'ar', 'English' if lang == 'ar' else 'عربي',
               h1, lead, stat))
    body += ('<div class="vgrid">' + ''.join(card(i, lang) for i in items) + '</div>\n') if items else ('<p>%s</p>\n' % empty)
    body += how
    body += '\n<p class="fine">%s</p>\n</div>\n' % ('بعض اللينكات على الموقع لينكات تابعة، والسعر اللي بتدفعه مش بيتغيّر.'
                                                    if lang == 'ar' else
                                                    'Some links on this site are affiliate links. The price you pay does not change.')
    return h + body + f


def build_first_order(items, today, lang):
    n = len(items)
    if lang == 'ar':
        title = 'كود أول طلب ٢٠٢٧: ليه بيدي خصم أكتر من أي كود تاني'
        desc = ('كود أول طلب بيخصم أكتر من الكود العادي في أغلب المتاجر، لأن المتجر بيدفع عشان يكسب عميل جديد. '
                'شرح الشرط، والأخطاء اللي بتخلي الكود يترفض.')
        url, alt = SITE + '/articles/first-order', SITE + '/en/articles/first-order'
        h1 = 'كود أول طلب: ليه بيدي خصم أكتر، وإزاي تستخدمه صح'
    else:
        title = 'First Order Codes 2027: why they give more, and how'
        desc = ("A first-order code usually beats the store's regular code, because the store is paying to win "
                "a new customer. The condition, the mistakes that get it rejected, and verified codes.")
        url, alt = SITE + '/en/articles/first-order', SITE + '/articles/first-order'
        h1 = 'First-order codes: why they give more, and how to use one properly'
    ld = {'@context': 'https://schema.org', '@graph': [
        {'@type': 'Article', '@id': url, 'url': url, 'headline': title, 'description': desc,
         'inLanguage': lang, 'datePublished': today.isoformat(), 'dateModified': today.isoformat(),
         'author': {'@type': 'Organization', 'name': 'الكود الصح' if lang == 'ar' else 'Al-Koud Al-Sah'},
         'publisher': {'@type': 'Organization', 'name': 'الكود الصح' if lang == 'ar' else 'Al-Koud Al-Sah'}},
        {'@type': 'BreadcrumbList', '@id': url + '#crumbs', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية' if lang == 'ar' else 'Home',
             'item': SITE + ('/' if lang == 'ar' else '/en/')},
            {'@type': 'ListItem', 'position': 2, 'name': 'المقالات' if lang == 'ar' else 'Articles',
             'item': SITE + ('/articles' if lang == 'ar' else '/en/articles')},
            {'@type': 'ListItem', 'position': 3, 'name': 'أول طلب' if lang == 'ar' else 'First order', 'item': url}]}]}
    h, f = head(lang, title, desc, 'articles/first-order', ld)
    cards = ''.join(card(i, lang) for i in items)
    if lang == 'ar':
        body = AR_ARTICLE % (h1, today.isoformat(), ar_num(n), cards)
    else:
        body = EN_ARTICLE % (h1, today.isoformat(), n, cards)
    return h + body + f


AR_ARTICLE = """
<section class="phero small"><div class="wrap narrow">
  <p class="crumbs"><a href="https://kouponat.pages.dev/">الرئيسية</a> &larr; <a href="https://kouponat.pages.dev/articles">المقالات</a> &larr; أول طلب</p>
  <h1>%s</h1>
  <p class="lead">لو بتشتري من متجر لأول مرة، اكتب كود «أول طلب» قبل أي كود تاني. أغلب المتاجر بتدي العميل الجديد خصم أعلى من العميل القديم، لأنها بتدفع مرة واحدة عشان تكسبه. الفرق إن الكود مش دايمًا شغال: له شرط واحد واضح، وغلطة واحدة بتخليه يترفض.</p>
  <p class="meta-row"><span>آخر تحديث <b>%s</b></span><span>%s كود متحقق</span></p>
</div></section>
<div class="wrap narrow">
  <h2>يعني إيه «أول طلب» بالظبط</h2>
  <p>أول طلب = أول عملية شراء مكتملة على حسابك في المتجر ده. مش أول زيارة، ومش أول حاجة تحطها في السلة — الشراء لازم يكتمل. ولو عندك حساب قديم في نفس المتجر، أو اشتريت منه قبل كده، فإنت مش عميل جديد عليه مهما عملت بحساب تاني بإيميل مختلف: المتجر بيربط العنوان أو رقم الموبايل أو الكارت.</p>
  <h2>ليه الكود بيدي أكتر</h2>
  <p>المتجر بيحسبها كده: عميل جديد = تكلفة اكتساب مرة واحدة، فبيسمح لنفسه يخصم أكثر. العميل اللي بيشتري للمرة الخامسة مش محتاج إغراء بنفس القوة. عشان كده تلاقي كود أول طلب ٢٠٪ أو ٣٠٪، والكود العادي ١٠٪. الرقمين مش دايمًا موجودين، واللي إحنا متأكدين منه هو اللي جربناه في سلة حقيقية — وده اللي في القايمة تحت.</p>
  <h2>الغلطات اللي بتخلي الكود يترفض</h2>
  <ul>
    <li><b>حساب قديم.</b> الكود بيتفعّل على الحساب الجديد بس، وأول ما تدخل بحساب قديم بيرفضه أو بيختفي من الخانة.</li>
    <li><b>الكود في المكان الغلط.</b> بعض المتاجر بتحط خانة الكود في صفحة السلة، وبعضها في خطوة الدفع، وبعضها في آخر خطوة قبل التأكيد.</li>
    <li><b>كود تاني مفعّل.</b> لو حطيت كود قبل كده، الكود الجديد مش بيتجمع معاه في الغالب — بيتشال أو بيترفض.</li>
    <li><b>منتجات مستثناة.</b> العروض والتخفيضات والباقات غالبًا بره حساب الكود.</li>
  </ul>
<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/mamas-and-papas-lyft1.jpg" alt="عربة أطفال من كتالوج ماماز اند باباز" width="600" height="800" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/noon-airfryer.webp" alt="قلاية هوائية من كتالوج نون" width="660" height="900" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/dermazon-p1.jpg" alt="واقي شمس من كتالوج ديرمازون" width="1080" height="1080" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">منتجات من كتالوجات المتاجر اللي جرّبنا فيها أكواد أول طلب — من غير أي سعر.</p>

  <h2>الأكواد اللي اتأكدنا منها في سلة حقيقية</h2>
  <p>القايمة دي بتتولد من سجل التحقق بتاعنا، وبتتحدث مع كل نشر. كل كود جنبه تاريخ تجربته، والكود اللي عدّى عليه أكتر من ٧ أيام بيختفي منها.</p>
  <div class="vgrid">%s</div>
  <h2>إزاي تتأكد إن الخصم اتطبق</h2>
  <ol class="steps">
    <li>قبل ما تدوس «تأكيد الطلب»، افتح ملخص الطلب وشوف سطر الخصم بالسالب.</li>
    <li>اتأكد إن الرقم اللي نزل هو نفس النسبة اللي مكتوبة على صفحة الكود.</li>
    <li>لو الخصم مش ظاهر، متكملش. جرب تشيل كود تاني، أو شوف المنتج مستثنى، أو راجع إن الحساب جديد فعلًا.</li>
  </ol>
  <p class="more-link"><a href="https://kouponat.pages.dev/verified">كل الأكواد المتحقق منها في آخر ٧ أيام &larr;</a></p>
  <p class="fine">بعض اللينكات على الموقع لينكات تابعة، والسعر اللي بتدفعه مش بيتغيّر.</p>
</div>
"""

EN_ARTICLE = """
<section class="phero small"><div class="wrap narrow">
  <p class="crumbs"><a href="https://kouponat.pages.dev/en/">Home</a> &larr; <a href="https://kouponat.pages.dev/en/articles">Articles</a> &larr; First order</p>
  <h1>%s</h1>
  <p class="lead">If you are buying from a store for the first time, use the first-order code before any other. Most stores give a new customer a bigger discount than a returning one, because they pay once to win you. The catch is that the code is not always live: it has one clear condition, and one mistake gets it rejected.</p>
  <p class="meta-row"><span>Last updated <b>%s</b></span><span>%d verified codes</span></p>
</div></section>
<div class="wrap narrow">
  <h2>What "first order" actually means</h2>
  <p>A first order is the first completed purchase on your account at that store. Not the first visit, and not the first item you drop in the cart — the purchase has to complete. If you already have an older account there, or you have bought before, you are not a new customer to that store however you register: stores link the address, the phone number or the card.</p>
  <h2>Why the code gives more</h2>
  <p>The store does the maths: a new customer is a one-off acquisition cost, so it can afford a deeper cut. Someone on their fifth order does not need the same incentive. That is why a first-order code shows 20%% or 30%% while the regular code sits at 10%%. Both figures are not always available; what we are sure of is what we tested in a real cart, and that is the list below.</p>
  <h2>Mistakes that get the code rejected</h2>
  <ul>
    <li><b>An old account.</b> The code activates on a new account only; sign in with an old one and it is refused or vanishes from the field.</li>
    <li><b>The code in the wrong place.</b> Some stores put the field in the cart, some at checkout, some at the last step before confirming.</li>
    <li><b>Another code already applied.</b> If a code is already in, the new one usually will not stack — it is dropped or refused.</li>
    <li><b>Excluded items.</b> Sale items, bundles and outlet lines usually sit outside the code.</li>
  </ul>
<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/mamas-and-papas-lyft1.jpg" alt="A stroller from the Mamas &amp; Papas catalogue" width="600" height="800" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/noon-airfryer.webp" alt="An air fryer from the noon catalogue" width="660" height="900" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/dermazon-p1.jpg" alt="A sunscreen from the Dermazon catalogue" width="1080" height="1080" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Products from the catalogues of stores where we tested first-order codes — no prices shown.</p>

  <h2>Codes we checked in a real cart</h2>
  <p>This list is generated from our verification ledger and refreshed on every publish. Each code carries its test date, and anything older than 7 days drops off.</p>
  <div class="vgrid">%s</div>
  <h2>Confirming the discount landed</h2>
  <ol class="steps">
    <li>Before you confirm the order, open the order summary and look for the negative discount line.</li>
    <li>Check that the amount matches the percentage written on the code page.</li>
    <li>If no discount shows, do not continue. Remove any other code, check the item is not excluded, and confirm the account really is new.</li>
  </ol>
  <p class="more-link"><a href="https://kouponat.pages.dev/en/verified">Every code verified in the last 7 days &larr;</a></p>
  <p class="fine">Some links on this site are affiliate links. The price you pay does not change.</p>
</div>
"""


def main():
    dry = '--dry' in sys.argv
    today = datetime.date.today()
    items = build(today)
    print('verified in window: %d codes' % len(items))
    if dry:
        for i in items:
            print(' ', i['code'], i['store'], i['iso'], i['path'])
        return
    out = [('verified.html', build_verified(items, today, 'ar')),
           ('en/verified.html', build_verified(items, today, 'en')),
           ('articles/first-order.html', build_first_order(items, today, 'ar')),
           ('en/articles/first-order.html', build_first_order(items, today, 'en'))]
    for rel, html in out:
        open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(html)
        print('wrote', rel)
    json.dump({'generated': today.isoformat(), 'window_days': WINDOW_DAYS,
               'codes': [{k: (v if k != 'date' else v.isoformat()) for k, v in i.items()}
                         for i in items]},
              open(os.path.join(ROOT, 'data/verified.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    print('wrote data/verified.json')


if __name__ == '__main__':
    main()
