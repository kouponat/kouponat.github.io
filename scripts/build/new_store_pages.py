#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني صفحتي المتجرين الجديدين: SCULORA (CM61) و Laafii (CM6O).
المصدر: لوحة كودماب ٢٩ ديسمبر ٢٠٢٦ (الكود مفعّل على حسابنا).
مفيش سعر ومفيش سقف مش متحقق ومفيش رقم مش من مصدره.
"""
import io, os, re, json

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'

STORES = [
    {
        'slug': 'sculora',
        'code': 'CM61',
        'pct': 10,
        'ar_name': 'سكولورا',
        'en_name': 'SCULORA',
        'site': 'https://sculorawear.com/',
        'logo': '/img/sculora-logo.png', 'logo_w': 240, 'logo_h': 133,
        'logo_alt_ar': 'شعار سكولورا وير',
        'logo_alt_en': 'SCULORA logo',
        'cat_ar': 'أزياء نسائية ومشدات', 'cat_en': 'shapewear and women fashion',
        'video': '/video/sculora-ar.mp4',
        'prods': [
            ('/img/sculora-prod-1.png', 'مشد سكولورا اليومي بخصر مرتفع من كتالوج المتجر'),
            ('/img/sculora-prod-2.png', 'قطعة من كتالوج سكولورا — مشد بخصر مرتفع'),
        ],
        'prods_en': [
            ('/img/sculora-prod-1.png', 'SCULORA high-waist daily shapewear from the store catalogue'),
            ('/img/sculora-prod-2.png', 'SCULORA high-waist shapewear from the store catalogue'),
        ],
        'cart': ('١٢٩٫٠٠', '١١٦٫١٠', '١٢٫٩٠', '129.00', '116.10', '12.90'),
        'verified': True, 'iso': '2026-12-29',
        'vd_ar': '٢٩ ديسمبر ٢٠٢٦', 'vd_en': '29 December 2026',
        'login': True,
    },
    {
        'slug': 'laafii',
        'code': 'CM6O',
        'pct': 15,
        'ar_name': 'لايفي',
        'en_name': 'Laafii',
        'site': 'https://laafii.com/',
        'logo': '/img/laafii-logo.png', 'logo_w': 240, 'logo_h': 240,
        'logo_alt_ar': 'شعار لايفي',
        'logo_alt_en': 'Laafii logo',
        'cat_ar': 'أزياء ومجوهرات وإكسسوارات', 'cat_en': 'fashion, jewellery and accessories',
        'video': '/video/laafii-ar.mp4',
        'prods': [],
        'cart': ('٤٢١٫٣٦', '٣٥٨٫١٦', '٦٣٫٢٠', '421.36', '358.16', '63.20'),
        'verified': True, 'iso': '2026-12-29',
        'vd_ar': '٢٩ ديسمبر ٢٠٢٦', 'vd_en': '29 December 2026',
        'login': True,
    },
    {
        'slug': 'alnjmah',
        'code': 'CM6O',
        'pct': 10,
        'ar_name': 'عبايات النجمة',
        'en_name': 'Alnijmah Abayas',
        'site': 'https://alnjmahsa.com/',
        'logo': '/img/alnjmah-logo.png', 'logo_w': 240, 'logo_h': 140,
        'logo_alt_ar': 'شعار عبايات النجمة',
        'logo_alt_en': 'Alnijmah Abayas logo',
        'cat_ar': 'عبايات وأزياء نسائية', 'cat_en': 'abayas and women fashion',
        'video': '',
        'prods': [],
        'cart': ('٢٩٦٫٠٠', '٢٦٦٫٤٠', '٢٩٫٦٠', '296.00', '266.40', '29.60'),
        'verified': True, 'iso': '2026-12-29',
        'vd_ar': '٢٩ ديسمبر ٢٠٢٦', 'vd_en': '29 December 2026',
        'login': True,
    },
    {
        'slug': 'eseven-store',
        'code': 'CM6X',
        'pct': 12,
        'ar_name': 'ايسيفن استور',
        'en_name': 'Eseven Store',
        'site': 'https://eseven-store.com/',
        'logo': '/img/eseven-logo.png', 'logo_w': 240, 'logo_h': 171,
        'logo_alt_ar': 'شعار ايسيفن استور',
        'logo_alt_en': 'ESEVEN STORE logo',
        'cat_ar': 'أحذية رياضية وكاجوال', 'cat_en': 'sports and casual shoes',
        'video': '',
        'prods': [],
        'cart': ('٤٣٠٫٠٠', '٣٧٨٫٤٠', '٥١٫٦٠', '430.00', '378.40', '51.60'),
        'login': False,
        'verified': True,
        'vd_ar': '٣٠ ديسمبر ٢٠٢٦', 'vd_en': '30 December 2026',
        'exp_ar': '٣٠ ديسمبر ٢٠٢٦ → ٣٠ ديسمبر ٢٠٢٧', 'exp_en': '30 December 2026 → 30 December 2027',
        'terms_ar': ['أقل خصم ١٫٠٠ ر.س، وأقصى خصم ١٠٠٠٫٠٠ ر.س.', 'شحن مجاني مع الكود.', 'الكود **بيستبعد المنتجات المخفّضة** — الخصم بيظهر على القطع بسعرها الكامل.'],
        'terms_en': ['Minimum discount 1.00 SAR, maximum 1000.00 SAR.', 'Free shipping with the code.', 'The code **excludes discounted items** — the discount shows on full-price pieces.'],
        'about_ar': 'ايسيفن استور متجر سعودي، وأغلب اللي في كتالوجه أحذية: أحذية رياضية وكاجوال رجالية ونسائية (أون كلاود وأسيكس وألو وأير ماكس وكعوب). '
                    'وفيه أقسام تانية على الموقع غير الأحذية — مش بنأكد إن فيها منتجات فعلية، واللي تشوفه في المتجر وقتها هو المرجع. '
                    'الصفحة دي بتخص كود الخصم بتاعه على كودماب، ومكتوب فيها الكود وشروطه من غير أي أرقام أسعار.',
        'about_en': 'Eseven Store is a Saudi store, and most of its catalogue is shoes: men’s and women’s sports and casual pairs (On Cloud, Asics, Alo, Air Max, heels). '
                    'The site also carries other sections beyond shoes — we do not claim they hold live products, and what you see in the store at the time is the reference. '
                    'This page covers its CodeMap discount code: the code and its terms, with no prices.',
        'note_ar': 'المتجر نفسه عنده عرض «٩٪ لو اشتريت قطعتين أو أكثر» — كودنا ١٢٪ أعلى منه، والكود بيتحسب على الطلب.',
        'note_en': 'The store runs its own “9% when you buy two or more” offer. Our code is 12% and is higher, and it is calculated on the order.',
    },
    {
        'slug': 'metal-art',
        'code': 'CM6Y',
        'pct': 10,
        'ar_name': 'فن المعادن',
        'en_name': 'Metal Art',
        'site': 'https://metalartshops.com/',
        'logo': '/img/metalart-logo.png', 'logo_w': 240, 'logo_h': 240,
        'logo_alt_ar': 'شعار فن المعادن',
        'logo_alt_en': 'Metal Art logo',
        'cat_ar': 'ديكور معدني ولوحات', 'cat_en': 'metal wall art and decor',
        'video': '',
        'prods': [],
        'cart': ('', '', '', '', '', ''),
        'login': False,
        'verified': False,
        'vd_ar': '', 'vd_en': '',
        'exp_ar': '٣٠ ديسمبر ٢٠٢٦ → ٣٠ ديسمبر ٢٠٢٧', 'exp_en': '30 December 2026 → 30 December 2027',
        'terms_ar': ['أقل خصم ١٠٫٠٠ ر.س، وأقصى خصم ١٠٠٠٠٫٠٠ ر.س.', 'مفيش شحن مجاني مع الكود.', 'الكود **مش بيستبعد المنتجات المخفّضة** — بيشتغل عليها كمان.', 'حد الشخص ١٠٠٠ استخدام.'],
        'terms_en': ['Minimum discount 10.00 SAR, maximum 10000.00 SAR.', 'No free shipping with the code.', 'The code **does not exclude discounted items** — it applies to them too.', 'Limit of 1000 uses per person.'],
        'note_ar': 'الكود **CM6Y** مستخدم عندنا كمان على تفاصل ستور بنسبة مختلفة — دي صفحة فن المعادن بنسبتها هي (١٠٪)، والنسبتين مش بيتجمعوا ومش بيتنقلوا بين المتجرين.',
        'note_en': 'The same **CM6Y** code is also used on our Tfasel Stor page at a different rate. This is the Metal Art page with its own rate (10%); the two rates do not combine and do not carry across stores.',
    },
    {
        'slug': 'bellora',
        'code': 'CM6R',
        'pct': 15,
        'ar_name': 'بيلورا',
        'en_name': 'Bellora',
        'site': 'https://bellorasa.com/',
        'logo': '/img/bellora-logo.jpg', 'logo_w': 240, 'logo_h': 254,
        'logo_alt_ar': 'شعار بيلورا',
        'logo_alt_en': 'Bellora logo',
        'cat_ar': 'مكياج وعطور وعناية بالبشرة', 'cat_en': 'makeup, fragrance and skincare',
        'video': '',
        'prods': [
            ('/img/bellora-prod-3.jpg', 'قلم كحل بيلورا ١٠١ – أسود ناعم، صورة من كتالوج المتجر'),
            ('/img/bellora-prod-1.webp', 'معطر جسم عود ملكي ٢٥٠ مل، صورة من كتالوج المتجر'),
            ('/img/bellora-prod-2.webp', 'معطر جسم مسك إنجليزي ٢٥٠ مل، صورة من كتالوج المتجر'),
        ],
        'prods_en': [
            ('/img/bellora-prod-3.jpg', 'Bellora kohl pencil 101 in soft black, picture from the store catalogue'),
            ('/img/bellora-prod-1.webp', 'Royal Oud body mist 250 ml, picture from the store catalogue'),
            ('/img/bellora-prod-2.webp', 'English Musk body mist 250 ml, picture from the store catalogue'),
        ],
        'cart': ('٤٦٠٫٠٠', '٣٩١٫٠٠', '٦٩٫٠٠', '460.00', '391.00', '69.00'),
        'login': True,
        'verified': True,
        'iso': '2026-12-30',
        'vd_ar': '٣٠ ديسمبر ٢٠٢٦', 'vd_en': '30 December 2026',
        'exp_ar': '', 'exp_en': '',
        'terms_ar': ['الكود **بيحتاج تسجيل دخول**: سجّل دخولك الأول، بعدين اكتب الكود في صفحة الدفع.',
                     'الخصم **١٥٪ على الصافي قبل الضريبة**، ومفيش سقف اشتغل في السلة اللي جربناها.'],
        'terms_en': ['The code **needs a signed-in account**: sign in first, then enter the code at checkout.',
                     'The discount is **15% on the net before tax**, and no cap applied in the cart we tested.'],
        'about_ar': 'بيلورا متجر سعودي متخصص في التجميل: مكياج (أقلام شفاه وكحل وحواجب)، عناية بالبشرة والشعر، عطور، معطرات جسم، عود ومبثوث، ولبان. '
                    'الشحن عنده ٢٤–٤٨ ساعة، والتوصيل محلي وخليجي. الصفحة دي بتخص كود الخصم بتاعه، ومكتوب فيها الكود وشروطه من غير أي أرقام أسعار.',
        'about_en': 'Bellora is a Saudi beauty store: makeup (lip, kohl and brow pencils), skincare and hair care, perfumes, body mists, oud and bakhoor, and luban. '
                    'It ships in 24 to 48 hours, locally and across the Gulf. This page covers its discount code: the code and its terms, with no prices.',
        'note_ar': 'كود المتجر نفسه `BYE26` كان أقوى من كودنا في ٢٨ ديسمبر ٢٠٢٦ فما نشرناش. النهاردة اتقاس تاني: ٤٦٠٫٠٠ ← ٤٤٥٫٠٠ بكود المتجر (حوالي ٣٪)، و٤٦٠٫٠٠ ← ٣٩١٫٠٠ بكودنا. مفيش اختبار عندنا بيقول إن الكود بيتجمع مع عروض المتجر التانية، فمش بنوعد بده.',
        'note_en': 'The store own code `BYE26` beat ours on 28 December 2026, so we did not publish then. Measured again today: 460.00 to 445.00 with the store code (about 3%), and 460.00 to 391.00 with ours. We have no test showing the code stacks with the store other promotions, so we do not promise that.',
    },
]

AR_D = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def ar(n):
    return str(n).translate(AR_D)


def head(st, lang):
    slug = st['slug']
    if lang == 'ar':
        name, pct = st['ar_name'], ar(st['pct'])
        title = 'كود خصم %s %s ٢٠٢٧ — خصم %s٪' % (name, st['code'], pct)
        desc = ('كود %s بيخصم %s٪ على %s من %s في السعودية. مفعّل على حسابنا في كودماب ٢٩ ديسمبر ٢٠٢٦.'
                ) % (st['code'], pct, st['cat_ar'], name)
        canon = '%s/%s' % (SITE, slug)
        alt = '%s/en/%s' % (SITE, slug)
        lang_attr, dir_attr = 'ar', 'rtl'
        site_name = 'الكود الصح'
    else:
        name, pct = st['en_name'], str(st['pct'])
        title = '%s Code %s 2027 — %s%% Off' % (name, st['code'], pct)
        desc = ('Code %s takes %s%% off %s at %s in Saudi Arabia. Active on our CodeMap account, checked 29 December 2026.'
                ) % (st['code'], pct, st['cat_en'], name)
        canon = '%s/en/%s' % (SITE, slug)
        alt = '%s/%s' % (SITE, slug)
        lang_attr, dir_attr = 'en', 'ltr'
        site_name = 'Al-Koud Al-Sahih'
    return '''<!doctype html>
<html lang="%(lang)s" dir="%(dir)s">
<head>
<meta charset="utf-8">
<script src="/redir.js"></script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="%(desc)s">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://gc.zgo.at https://emrldtp.cc https://*.mailerlite.com https://www.google.com https://www.gstatic.com; style-src 'self' https://*.mlcdn.com 'unsafe-inline'; img-src 'self' data: https://i.ytimg.com https://kouponat.goatcounter.com https://emrldtp.cc; connect-src 'self' https://kouponat.goatcounter.com https://emrldtp.cc https://*.mailerlite.com https://www.google.com https://www.gstatic.com; frame-src https://www.youtube-nocookie.com https://www.google.com https://*.mailerlite.com; font-src 'self' https://*.mlcdn.com; object-src 'none'; base-uri 'none'; form-action 'self' https://*.mailerlite.com">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#14356b">
<meta property="og:type" content="website">
<meta property="og:site_name" content="%(site_name)s">
<meta property="og:title" content="%(title)s">
<meta property="og:description" content="%(desc)s">
<meta property="og:url" content="%(canon)s">
<meta property="og:image" content="%(site)s/img/og-default.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="%(canon)s">
<link rel="alternate" hreflang="ar" href="%(ar)s">
<link rel="alternate" hreflang="en" href="%(en)s">
<link rel="alternate" hreflang="x-default" href="%(ar)s">
<link rel="icon" href="/img/favicon-180.png" type="image/png">
<link rel="stylesheet" href="/style.css?v=%(cssv)s">
%(jsonld)s
</head>
<body class="">
<!-- site-chrome:start -->
<!-- site-chrome:end -->
''' % {'lang': lang_attr, 'dir': dir_attr, 'title': title, 'desc': desc, 'site_name': site_name,
       'canon': canon, 'ar': '%s/%s' % (SITE, slug), 'en': '%s/en/%s' % (SITE, slug),
       'site': SITE, 'cssv': CSSV, 'jsonld': jsonld(st, lang)}


def faq_items(st, lang):
    code = st['code']
    if lang == 'ar':
        return [('الكود بيشتغل على كل المنتجات؟',
                 'على المنتجات اللي المتجر بيعتبرها مش داخلة في عروض تانية. لو منتج مش بياخد الكود، الخصم مش هيظهر في السلة.'),
                ('فيه تاريخ انتهاء للكود؟',
                 'مفيش تاريخ انتهاء معلن على لوحة كودماب النهاردة. لو العرض اتوقف، الكود بيتشال من الصفحة في نفس اليوم.'),
                ('ينفع أستخدمه في مصر أو الإمارات؟',
                 'لأ. الحملة مسجّلة على السعودية. لو الشحن لبلد تاني متاح عند المتجر، الخصم نفسه مش مضمون برّه السعودية.'),
                ('الكود مش بيتخصم، أعمل إيه؟',
                 'اتأكدي إنك كتبتيه بالحرف %s من غير مسافات، وإنك في صفحة الدفع. لو لسه مش شغال، ابعتي لنا من صفحة اتصل بنا.' % code)]
    return [('Does the code work on everything?',
             'On the products the store does not treat as already discounted. If a product does not take the code, the discount will not appear in the cart.'),
            ('Is there an end date?',
             'No end date is announced on the CodeMap dashboard today. If the offer stops, the code comes off this page the same day.'),
            ('Can I use it in Egypt or the UAE?',
             'No. The campaign is registered for Saudi Arabia. Even if the store ships elsewhere, the discount itself is not guaranteed outside Saudi Arabia.'),
            ('The discount does not apply — what now?',
             'Check that you typed %s exactly, with no spaces, and that you are on the checkout page. If it still fails, message us from the contact page.' % code)]


def jsonld(st, lang):
    slug = st['slug']
    home = '%s/' % SITE if lang == 'ar' else '%s/en' % SITE
    country = '%s/sa' % SITE if lang == 'ar' else '%s/en/sa' % SITE
    name = st['ar_name'] if lang == 'ar' else st['en_name']
    url = '%s/%s' % (SITE, slug) if lang == 'ar' else '%s/en/%s' % (SITE, slug)
    graph = [
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية' if lang == 'ar' else 'Home', 'item': home},
            {'@type': 'ListItem', 'position': 2, 'name': 'السعودية' if lang == 'ar' else 'Saudi Arabia', 'item': country},
            {'@type': 'ListItem', 'position': 3, 'name': ('كود خصم %s' % name) if lang == 'ar' else ('%s coupon code' % name), 'item': url}]},
        {'@type': 'WebPage', '@id': url + '#page', 'url': url,
         'name': ('كود خصم %s %s' % (name, st['code'])) if lang == 'ar' else ('%s coupon code %s' % (name, st['code'])),
         'inLanguage': lang, 'isPartOf': {'@id': '%s/#site' % SITE}},
        {'@type': 'FAQPage', '@id': url + '#faq',
         'mainEntity': [{'@type': 'Question', 'name': q,
                         'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq_items(st, lang)]},
    ]
    return '<script type="application/ld+json">%s</script>' % json.dumps(
        {'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)


def coupon(st, lang):
    slug, code = st['slug'], st['code']
    if lang == 'ar':
        name, pct = st['ar_name'], ar(st['pct'])
        btn = 'انسخ الكود واشتري من %s' % name
        btn2 = 'ضغطة واحدة: نسخ + فتح المتجر في تبويب جديد'
        lbl = 'كود الخصم'
        bar = '<span class="cb cb-cart">متحقق في سلة حقيقية · 2026-12-29</span><span class="cs cs-hi">%s</span><span class="ci" tabindex="0" role="button" aria-label="شروط العرض">i<span class="ci-body">مفيش تاريخ انتهاء معلن<br>السلة: %s ← %s<br>آخر تحقق: 2026-12-29</span></span>' % (pct, st['cart'][0], st['cart'][1])
        exp = ('<p class="coupon-hint coupon-exp"><b>تاريخ الانتهاء:</b> مفيش تاريخ انتهاء معلن — لو العرض اتوقف هنشيل الكود في نفس اليوم.</p>'
               '<p class="coupon-hint coupon-exp"><b>متحقق في سلة حقيقية ٢٩ ديسمبر ٢٠٢٦:</b> %s ← %s، خصم %s.</p>' % (st['cart'][0], st['cart'][1], st['cart'][2]))
        rep = 'الكود مش شغال؟ أبلغنا'
        hint = '<p class="coupon-hint">يُنسخ الكود بمجرد الضغط، ويُفتح المتجر في تبويب جديد.</p>'
    else:
        name, pct = st['en_name'], str(st['pct'])
        btn = 'Copy the code and shop at %s' % name
        btn2 = 'One tap: the code is copied and the store opens in a new tab'
        lbl = 'Discount code'
        bar = '<span class="cb cb-cart">Verified in a real cart · 2026-12-29</span><span class="cs cs-hi">%s</span><span class="ci" tabindex="0" role="button" aria-label="Offer terms">i<span class="ci-body">No announced end date<br>Cart: %s to %s<br>Last checked: 2026-12-29</span></span>' % (pct, st['cart'][3], st['cart'][4])
        exp = ('<p class="coupon-hint coupon-exp"><b>End date:</b> none announced — if the offer stops, the code comes off this page the same day.</p>'
               '<p class="coupon-hint coupon-exp"><b>Checked in a real cart on 29 December 2026:</b> %s to %s, a %s discount.</p>' % (st['cart'][3], st['cart'][4], st['cart'][5]))
        rep = 'Code not working? Tell us'
        hint = '<p class="coupon-hint">The code is copied as soon as you tap, and the store opens in a new tab.</p>'
    from urllib.parse import quote_plus
    if st.get('login'):
        login_html = ('<p class="lk-order"><b>سجّل دخولك الأول، بعدين الكود.</b><span>سجّل دخولك في المتجر (أو اعمل حساب جديد) الأول، '
                      'وبعدين اكتب الكود — الكود بيشتغل مرة واحدة لكل حساب. واستخدم زرار «انسخ الكود» فوق عشان يوصلك بالحرف الصح.</span></p>') if lang == 'ar' else (
                      '<p class="lk-order"><b>Sign in first, then the code.</b><span>Sign in at the store (or create a new account) first, '
                      'then enter the code — it works once per account. Use the copy button above so you get it character for character.</span></p>')
    else:
        login_html = ''
    return '''  <div class="coupon"><p class="coupon-lbl">%s</p>
  <div class="coupon-code">%s</div><div class="cbar">%s</div><button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s"><span class="bc-1">%s</span><span class="bc-2">%s</span></button><a class="report-code" href="/contact?store=%s&amp;code=%s">%s</a>
  %s
  %s
  %s
</div>''' % (lbl, code, bar, code, st['site'], name, btn, btn2,
             quote_plus(name), code, rep, exp, hint, login_html)


def body(st, lang):
    slug, code = st['slug'], st['code']
    if lang == 'ar':
        name, pct, cat = st['ar_name'], ar(st['pct']), st['cat_ar']
        h1 = 'كود خصم %s %s ٢٠٢٧ — خصم %s٪ على %s' % (name, code, pct, cat)
        lead = ('كود <b>%s</b> بيخصم <b>%s٪</b> على طلبك من %s في السعودية. الكود مفعّل على حسابنا في كودماب ومتأكدين منه '
                'في سلة حقيقية ٢٩ ديسمبر ٢٠٢٦، وطريقة التتبّع في كودماب بالكود نفسه — يعني مفيش لينك خاص ولا حاجة تتحط في السلة '
                'غير الكود. سقف الخصم والشروط التفصيلية بتظهر على صفحة المتجر عند الدفع، وبنكتب هنا بس اللي شفناه بعيننا.'
                ) % (code, pct, name)
        meta = '<p class="meta-row"><span>الكود من لوحة كودماب ٢٩ ديسمبر ٢٠٢٦</span><span>آخر تحديث <b>٢٠٢٦-١٢-٢٩</b></span></p>'
        crumbs = ('<p class="crumbs"><a href="%s/">الرئيسية</a> &larr; <a href="%s/sa">السعودية</a> &larr; كود خصم %s '
                  '<a class="lang-switch" href="%s/en/%s" hreflang="en" lang="en"><span class="ls-tgt" lang="en">English</span></a></p>'
                  % (SITE, SITE, name, SITE, slug))
        vcap = '<p class="cap">الفيلم من حسابنا على السوشيال — بيشرح الكود خطوة بخطوة.</p>'
        vlabel = 'فيديو: كود %s من %s' % (code, name)
        h2_use = 'إزاي تستخدم الكود من غير ما يضيع منك'
        steps = ['<li>افتحي صفحة المتجر من الزرار فوق، واختاري اللي عايزاه.</li>',
                 '<li>في صفحة السلة أو الدفع هتلاقي خانة «كود الخصم» — الصقي <b>%s</b> واضغطي «تطبيق».</li>',
                 '<li>اتأكدي إن الخصم ظهر في ملخص الطلب قبل ما تكمّلي الدفع. لو مظهرش، متكمّليش وابلغينا.</li>',
                 '<li>الكود مرة واحدة لكل طلب، ومش بيتجمع مع كود تاني في نفس السلة.</li>']
        steps = ''.join(s % code if '%s' in s else s for s in steps)
        h2_terms = 'شروط لازم تعرفيها قبل ما تكمّلي'
        terms = ['الخصم <b>%s٪</b> على قيمة الطلب، والسقف (لو فيه) بيظهر على صفحة المتجر عند الدفع — مش بنكتب رقم مش شايفينه.' % pct,
                 'الحملة على <b>السعودية</b>؛ الشحن والاستبدال بشرط المتجر نفسه.',
                 'الكود مش بيتنشر في كومنتات على حسابات المتجر — كودماب بيلغي العمولة في الحالة دي، والكود بيبقى مش مفعّل.',
                 'لو الكود رفض، ابعتي لنا رسالة من صفحة <a href="%s/contact">اتصل بنا</a> واحنا بنراجع مع كودماب.' % SITE]
        h2_about = 'المتجر بيبيع إيه'
        about = st.get('about_ar') or ('%s متجر سعودي متخصص في %s. الصفحة دي بتخص كود الخصم بتاعه على كودماب، ومكتوب فيها الكود وشروطه من غير أي '
                 'أرقام أسعار — الأسعار بتتغيّر، واللي بيتبقى صح هو الكود والشرط.' % (name, cat))
        h2_faq = 'أسئلة بتتكرر'
        faq = [('الكود بيشتغل على كل المنتجات؟',
                'على المنتجات اللي المتجر بيعتبرها مش داخلة في عروض تانية. لو منتج مش بياخد الكود، الخصم مش هيظهر في السلة — وقتها الكود شغال بس المنتج مستثنى.'),
               ('فيه تاريخ انتهاء للكود؟',
                'مفيش تاريخ انتهاء معلن على لوحة كودماب النهاردة. لو العرض اتوقف، الكود بيتشال من الصفحة في نفس اليوم.'),
               ('ينفع أستخدمه في مصر أو الإمارات؟',
                'لأ. الحملة مسجّلة على السعودية. لو الشحن لبلد تاني متاح عند المتجر، الخصم نفسه مش مضمون برّه السعودية.'),
               ('الكود مش بيتخصم، أعمل إيه؟',
                'اتأكدي إنك كتبتيه بالحرف <b>%s</b> من غير مسافات، وإنك في صفحة الدفع. لو لسه مش شغال، ابعتي لنا من صفحة اتصل بنا.' % code)]
    else:
        name, pct, cat = st['en_name'], str(st['pct']), st['cat_en']
        h1 = '%s Coupon Code %s 2027 — %s%% Off %s' % (name, code, pct, cat.title())
        lead = ('Code <b>%s</b> takes <b>%s%%</b> off your order at %s in Saudi Arabia. The code is active on our CodeMap '
                'account and was checked in a real cart on 29 December 2026. CodeMap tracks by the code itself, so there is no '
                'special link and nothing but the code goes in the cart. The discount cap and the full terms are on the '
                'store page at checkout; we only print what we have seen ourselves.') % (code, pct, name)
        meta = '<p class="meta-row"><span>Code from the CodeMap dashboard, 29 December 2026</span><span>Last updated <b>2026-12-29</b></span></p>'
        crumbs = ('<p class="crumbs"><a href="%s/en">Home</a> &larr; <a href="%s/en/sa">Saudi Arabia</a> &larr; %s coupon code '
                  '<a class="lang-switch" href="%s/%s" hreflang="ar" lang="ar"><span class="ls-tgt" lang="ar">عربي</span></a></p>'
                  % (SITE, SITE, name, SITE, slug))
        vcap = '<p class="cap">The film is from our own social account and walks through the code.</p>'
        vlabel = 'Video: %s code at %s' % (code, name)
        h2_use = 'How to use the code without losing it'
        steps = ('<li>Open the store from the button above and pick what you want.</li>'
                 '<li>In the cart or at checkout you will find a discount code field. Paste <b>%s</b> and apply it.</li>'
                 '<li>Check that the discount appears in the order summary before you pay. If it does not, stop and tell us.</li>'
                 '<li>One code per order, and it does not stack with another code in the same cart.</li>') % code
        h2_terms = 'Terms worth knowing before you pay'
        terms = ['The discount is <b>%s%%</b> off the order value; any cap shows on the store page at checkout — we do not print a figure we have not seen.' % pct,
                 'The campaign covers <b>Saudi Arabia</b>; shipping and returns follow the store own terms.',
                 'The code must not be posted in comments on the store own accounts — CodeMap voids the commission in that case and the code stops working.',
                 'If the code is rejected, message us from the <a href="%s/en/contact">contact page</a> and we will check with CodeMap.' % SITE]
        h2_about = 'What the store sells'
        about = st.get('about_en') or (('%s is a Saudi store focused on %s. This page covers its CodeMap discount code: the code and its terms, with '
                 'no prices at all — prices move, and what stays true is the code and the condition.') % (name, cat))
        h2_faq = 'Common questions'
        faq = [('Does the code work on everything?',
                'On the products the store does not treat as already discounted. If a product does not take the code, the discount simply will not appear in the cart — the code still works, that product is excluded.'),
               ('Is there an end date?',
                'No end date is announced on the CodeMap dashboard today. If the offer stops, the code comes off this page the same day.'),
               ('Can I use it in Egypt or the UAE?',
                'No. The campaign is registered for Saudi Arabia. Even if the store ships elsewhere, the discount itself is not guaranteed outside Saudi Arabia.'),
               ('The discount does not apply — what now?',
                'Check that you typed <b>%s</b> exactly, with no spaces, and that you are on the checkout page. If it still fails, message us from the contact page.' % code)]
    videoblock = ('<h2>%s</h2>\n  <video controls preload="metadata" poster="%s%s" width="960" height="540" playsinline>\n'
                  '    <source src="%s%s" type="video/mp4">\n  </video>\n  %s' % (vlabel, SITE, st['logo'], SITE, st['video'], vcap)) if st.get('video') else ''
    prodcap = ('صور من كتالوج المتجر — من غير أي سعر.' if lang == 'ar' else 'Images from the store catalogue — no prices.')
    plist = st.get('prods_en', st['prods']) if lang == 'en' else st['prods']
    prods = ''.join('<a class="panel prod" href="%s"><img src="%s%s" alt="%s" width="720" height="360" loading="lazy" decoding="async"></a>'
                    % (st['site'], SITE, p, a) for p, a in plist)
    prodblock = ('<div class="prod-grid">%s</div><p class="cap">%s</p>' % (prods, prodcap)) if prods else ''
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    terms_html = ''.join('<li>%s</li>' % t for t in terms)
    return '''<section class="phero phero-store" data-store="%(slug)s"><div class="wrap narrow">
  %(crumbs)s
  <div class="phero-head"><span class="logo-chip"><img src="%(site)s%(logo)s" alt="%(logo_alt)s" width="%(lw)s" height="%(lh)s" loading="lazy" decoding="async"></span><h1>%(h1)s</h1>
  </div>
  %(meta)s
  <p class="lead">%(lead)s</p>
  %(coupon)s
</div></section>

<section class="wrap narrow">
  %(videoblock)s

  <h2>%(h2_use)s</h2>
  <ol class="steps">%(steps)s</ol>

  <h2>%(h2_terms)s</h2>
  <ul>%(terms)s</ul>

  <h2>%(h2_about)s</h2>
  <p>%(about)s</p>
  %(prodblock)s

  <h2>%(h2_faq)s</h2>
  %(faq)s
</section>

<section class="wrap store-blocks">
<!-- store-blocks:start -->
<!-- store-blocks:end -->
</section>

<div class="wrap narrow">
<!-- code-ledger:start -->
<!-- code-ledger:end -->
</div>
<!-- site-articles:start -->
<!-- site-articles:end -->
</body>
</html>
''' % {'slug': slug, 'crumbs': crumbs, 'site': SITE, 'logo': st['logo'], 'logo_alt': st['logo_alt_ar'] if lang == 'ar' else st['logo_alt_en'],
       'lw': st['logo_w'], 'lh': st['logo_h'], 'h1': h1, 'meta': meta, 'lead': lead, 'coupon': coupon(st, lang),
       'videoblock': videoblock, 'h2_use': h2_use, 'steps': steps,
       'h2_terms': h2_terms, 'terms': terms_html, 'h2_about': h2_about, 'about': about,
       'prodblock': prodblock, 'h2_faq': h2_faq, 'faq': faq_html}



def apply_facts(html, st, lang):
    """يظبط الشارة وتاريخ الانتهاء والشروط من بيانات المتجر — بدل النص الثابت."""
    if lang == 'ar':
        vd = st.get('vd_ar', '')
        badge_ok = 'متحقق في سلة حقيقية · %s' % (vd or st.get('iso', ''))
        badge_no = 'غير متحقق — لسه مااتجربش في سلة'
        exp = st.get('exp_ar', '')
        terms = st.get('terms_ar', [])
        note = st.get('note_ar', '')
    else:
        vd = st.get('vd_en', '')
        badge_ok = 'Verified in a real cart · %s' % (vd or st.get('iso', ''))
        badge_no = 'Not verified yet — no real cart run'
        exp = st.get('exp_en', '')
        terms = st.get('terms_en', [])
        note = st.get('note_en', '')
    # التاريخ: بدل النص الثابت ٢٩ ديسمبر في القالب
    if st.get('verified'):
        html = html.replace('2026-12-29', st.get('iso', '2026-12-30'))
        html = html.replace('٢٩ ديسمبر ٢٠٢٦', st.get('vd_ar') or '٢٩ ديسمبر ٢٠٢٦')
        # تاريخ التحقق في الليد الإنجليزي والميتا لازم يطابق تاريخ سلة المتجر
        vd_en = st.get('vd_en') or '29 December 2026'
        html = html.replace('was checked today, 29 December 2026', 'was checked in a real cart on %s' % (vd_en or '29 December 2026'))
        html = html.replace('Code from the CodeMap dashboard, 29 December 2026',
                            'Code from the CodeMap dashboard, %s' % vd_en)
    # قرار main ٢٩ ديسمبر: كود لايفي وعبايات النجمة بيتعرض بحروف صغيرة (cm6o)
    if st.get('code', '').upper() == 'CM6O':
        html = html.replace('CM6O', 'cm6o')
    if st.get('verified'):
        html = html.replace('متحقق في سلة حقيقية · 2026-12-29', badge_ok)
        html = html.replace('Verified in a real cart · 2026-12-29', badge_ok)
    if not st.get('verified'):
        html = html.replace('متحقق في سلة حقيقية · 2026-12-29', 'غير متحقق — لسه مااتجربش في سلة')
        html = html.replace('Verified in a real cart · 2026-12-29', 'Not verified yet — no real cart run')
        html = html.replace('٢٩ ديسمبر ٢٠٢٦', '')
        html = html.replace('2026-12-29', '')
        # شيل سطر السلة من الـtooltip
        html = re.sub(r'<br>\s*(?:Cart|السلة):[^<]*', '', html)
        html = re.sub(r'<p class="coupon-hint coupon-exp"><b>(?:متحقق في سلة حقيقية|Checked in a real cart on)[^<]*</b>.*?</p>', '', html, flags=re.S)
        # مش متحقق: ممنوع جملة بتقول إن الكود اتشاف في سلة، وممنوع «آخر تحديث» فاضي
        html = re.sub(r'(Last updated|آخر تحديث) <b>\s*</b>', r'\1 <b>2026-12-30</b>', html)
        html = re.sub(r'الكود مفعّل على حسابنا في كودماب ومتأكدين منه[^،]{0,30}،',
                      'الكود مفعّل على حسابنا في كودماب بتاريخ ٣٠ ديسمبر ٢٠٢٦، ولسه مااتجربش في سلة حقيقية عندنا،', html, count=1)
        html = html.replace('The code is active on our CodeMap account and was checked today, 29 December 2026.',
                            'The code is active on our CodeMap account as of 30 December 2026, and we have not tested it '
                            'in a real cart yet.')
    if exp:
        html = html.replace('مفيش تاريخ انتهاء معلن<br>', 'تاريخ الانتهاء: %s<br>' % exp)
        html = html.replace('No announced end date<br>', 'End date: %s<br>' % exp)
        html = re.sub(r'<b>تاريخ الانتهاء:</b> مفيش تاريخ انتهاء معلن[^<]*',
                      '<b>تاريخ الانتهاء:</b> %s' % exp, html)
        html = re.sub(r'<b>End date:</b> none announced[^<]*', '<b>End date:</b> %s' % exp, html)
        # الـFAQ كان بيقول «مفيش تاريخ انتهاء معلن» في نفس الصفحة اللي فيها تاريخ انتهاء — تناقض
        html = html.replace('مفيش تاريخ انتهاء معلن على لوحة كودماب النهاردة. لو العرض اتوقف، الكود بيتشال من الصفحة في نفس اليوم.',
                            'الكود مسجّل على لوحة كودماب بصلاحية: %s. لو العرض اتوقف قبل كده، الكود بيتشال من الصفحة في نفس اليوم.' % exp)
        html = html.replace('No end date is announced on the CodeMap dashboard today. If the offer stops, the code comes off this page the same day.',
                            'The code is listed on the CodeMap dashboard with a validity from %s. If the offer stops earlier, the code comes off this page the same day.' % exp)
    if terms:
        extra = ''.join('<li>%s</li>' % t.replace('**', '') for t in terms)
        html = html.replace('</ul>', extra + '</ul>', 1)
    if note:
        para = '<p class="coupon-hint">%s</p>' % note.replace('**', '')
        html = html.replace('<h2>%s</h2>' % ('المتجر بيبيع إيه' if lang == 'ar' else 'What the store sells'), para + '<h2>%s</h2>' % ('المتجر بيبيع إيه' if lang == 'ar' else 'What the store sells'), 1)
    return html

CSSV = 'x'
m = re.search(r'<link rel="stylesheet" href="/style\.css\?v=([0-9a-f]+)"', io.open(os.path.join(ROOT, 'clarks.html'), encoding='utf-8').read())
if m:
    CSSV = m.group(1)

n = 0
for st in STORES:
    for lang, rel in (('ar', st['slug'] + '.html'), ('en', 'en/' + st['slug'] + '.html')):
        html = apply_facts(head(st, lang) + body(st, lang), st, lang)
        io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(html)
        n += 1
print('wrote %d pages' % n)
