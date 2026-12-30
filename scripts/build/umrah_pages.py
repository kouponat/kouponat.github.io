#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحتا فنادق مكة والمدينة (٢٩ ديسمبر ٢٠٢٦).
لينك أجودا متتبَّع، مفيش كود، مفيش سعر، مفيش وعد بخصم — الصفحة بتشرح إزاي
الزائر يختار الفندق والتواريخ بنفسه على أجودا.
"""
import io
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'

CITIES = [
    {
        'slug': 'makkah-hotels',
        'ar': 'مكة المكرمة',
        'en': 'Makkah',
        # ٢٩ ديسمبر ٢٠٢٦: url_id مختلف للعربي والإنجليزي — 23034 إنجليزي، 23035 عربي
        'link_ar': 'https://go.urtrackinglink.com/aff_c?offer_id=252&amp;aff_id=170265&amp;url_id=23035&amp;aff_sub=umrah-makkah',
        'link_en': 'https://go.urtrackinglink.com/aff_c?offer_id=252&amp;aff_id=170265&amp;url_id=23034&amp;aff_sub=umrah-makkah',
        'areas': ['العزيزية', 'أجياد', 'المسفلة', 'الششة', 'الرصيفة'],
        'areas_en': ['Al Aziziyah', 'Ajyad', 'Al Mesfalah', 'Al Shisha', 'Al Rusaifah'],
        'train': 'قطار الحرمين السريع بيوصّل جدة ومكة، ومحطة مكة في الرصيفة — مفيدة لو جاي من جدة أو من المدينة.',
    },
    {
        'slug': 'madinah-hotels',
        'ar': 'المدينة المنورة',
        'en': 'Madinah',
        # المدينة: 23036 إنجليزي، 23037 عربي
        'link_ar': 'https://go.urtrackinglink.com/aff_c?offer_id=252&amp;aff_id=170265&amp;url_id=23037&amp;aff_sub=umrah-madinah',
        'link_en': 'https://go.urtrackinglink.com/aff_c?offer_id=252&amp;aff_id=170265&amp;url_id=23036&amp;aff_sub=umrah-madinah',
        'areas': ['المنطقة المركزية', 'قرب باب السلام', 'العوالي', 'قباء', 'الحرة الشرقية'],
        'areas_en': ['Central Area', 'Bab Al Salam area', 'Al Awali', 'Quba', 'Al Harra Al Sharqiyah'],
        'train': 'قطار الحرمين بيوقف في محطة المدينة المنورة، والمسافة للمنطقة المركزية قصيرة بالعربية.',
    },
]


def cssv():
    m = re.search(r'<link rel="stylesheet" href="/style\.css\?v=([0-9a-f]+)"',
                  io.open(os.path.join(ROOT, 'clarks.html'), encoding='utf-8').read())
    return m.group(1) if m else 'x'


CSSV = cssv()


def page(c, lang):
    slug = c['slug']
    ar = lang == 'ar'
    city = c['ar'] if ar else c['en']
    link = c['link_ar'] if ar else c['link_en']
    url = '%s/%s' % (SITE, slug) if ar else '%s/en/%s' % (SITE, slug)
    alt = '%s/en/%s' % (SITE, slug) if ar else '%s/%s' % (SITE, slug)
    home = SITE + '/' if ar else SITE + '/en'
    if ar:
        title = 'فنادق %s — اختار الفندق والتواريخ' % city
        desc = ('صفحة بحث فنادق %s على أجودا: تختار الفندق والتواريخ بنفسك، وتشوف السعر النهائي على أجودا قبل الحجز.'
                % city)
        h1 = 'فنادق %s — اختار الفندق والتواريخ اللي تناسبك' % city
        lead = ('الصفحة دي مش قايمة فنادق بأسماء وأسعار: الزرار تحت بيفتح <b>نتايج البحث على أجودا</b> لفنادق %s، '
                'وانت بتفلتر بنفسك حسب القرب من الحرم والسعر والتقييم. السعر اللي بتشوفه على أجودا هو السعر، '
                'وإحنا مش بنحدده ومش بنضيف عليه حاجة.') % city
        btn = 'شوف فنادق %s' % city
        btn2 = 'يفتح نتايج أجودا في تبويب جديد — تختار الفندق والتواريخ'
        why = 'ليه الناس بتدور على فندق قريب من الحرم'
        why_txt = ('المسافة من الحرم هي اللي بتحكم اليوم كله: الصلوات الخمس، والرجوع للفندق للراحة بينهم. '
                   'الفندق القريب بيوفّر وقت ومشاوير، وممكن يكون أغلى — والقرار بيرجع لك انت وحاجتك.')
        areas_h = 'المناطق اللي بتتكرر في %s' % city
        areas_txt = ('الأحياء دي هي اللي بتظهر أكتر في نتايج البحث، وكل واحد ليه طابع مختلف في القرب والسعر: ')
        checkin_h = 'تسجيل الدخول والخروج'
        checkin_txt = ('مواعيد تسجيل الدخول والخروج بتختلف من فندق لفندق، وبتظهر مكتوبة في صفحة الفندق على أجودا قبل ما تدفع. '
                       'لو وصولك بدري أو مشيك متأخر، فيه فنادق بتقبل تسليم الشنط قبل التسجيل — اسأل الفندق نفسه من صفحته.')
        trans_h = 'الوصول والتنقل'
        trans_txt = c['train']
        how_h = 'إزاي تستخدم الصفحة'
        how = ['دوس على الزرار اللي فوق — بيفتح نتايج فنادق %s على أجودا في تبويب جديد.' % city,
               'حدّد التواريخ وعدد الأفراد من الفلاتر، ولو عايز فندق قريب من الحرم رتّب حسب المسافة.',
               'افتح صفحة الفندق واقرا شروط الإلغاء ومواعيد الدخول قبل ما تدفع.',
               'السعر النهائي والضرائب بتظهر على أجودا في صفحة الدفع — إحنا مش بنعرض سعر هنا لأن الأسعار بتتغير كل يوم.']
        faq = [('فيه كود خصم على الصفحة دي؟', 'لأ. اللينك لينك حجز عادي بدون كود، وبيوصل لنفس أسعار أجودا. مفيش خصم إضافي من عندنا.'),
               ('السعر بيزيد بسبب اللينك؟', 'لأ. اللي بيدفع الزائر على أجودا هو نفس السعر، والفرق إن احنا بناخد عمولة من أجودا على الحجز.'),
               ('أقدر أحجز من غير حساب؟', 'أيوه، أجودا بتسمح بالحجز كضيف في أغلب الفنادق، وبعض الفنادق بتطلب حساب — ده بيظهر في صفحة الدفع.'),
               ('إزاي أتأكد إن الفندق قريب من الحرم؟', 'من صفحة الفندق على أجودا فيه مسافة مكتوبة وموقع على الخريطة. اتأكد منها بنفسك قبل الحجز، لأن أوصاف «قريب من الحرم» بتختلف من فندق لفندق.')]
        facts = [('نوع الصفحة', 'بحث فنادق على أجودا'), ('الكود', 'مفيش كود — لينك بدون كود'),
                 ('السعر', 'بيظهر على أجودا وقت البحث'), ('الحجز', 'على أجودا مباشرة')]
        art_h = 'اقرا كمان'
        note = 'الصفحة دي فيها لينك أفلييت لأجودا: لو حجزت منه بناخد عمولة، والسعر اللي تدفعه مش بيتغير.'
    else:
        title = '%s Hotels — Pick Your Hotel and Dates' % city
        desc = ('Agoda hotel search for %s: choose the hotel and dates yourself and see the final price on Agoda before you book.' % city)
        h1 = '%s hotels — pick the hotel and dates that suit you' % city
        lead = ('This page is not a list of hotels with prices: the button below opens <b>Agoda search results</b> for %s hotels, '
                'and you filter by distance to the Haram, price and rating yourself. The price you see on Agoda is the price; '
                'we do not set it and we do not add anything to it.') % city
        btn = 'See %s hotels' % city
        btn2 = 'Opens Agoda results in a new tab — you choose the hotel and dates'
        why = 'Why people look for a hotel near the Haram'
        why_txt = ('Distance from the Haram shapes the whole day: the five prayers, and walking back to rest between them. '
                   'A closer hotel saves time and walking and may cost more — the choice is yours and depends on your trip.')
        areas_h = 'Areas that keep coming up in %s' % city
        areas_txt = 'These districts show up most in search results, and each one differs in distance and price: '
        checkin_h = 'Check-in and check-out'
        checkin_txt = ('Check-in and check-out times differ from hotel to hotel, and they are written on the hotel page on Agoda before you pay. '
                       'If you arrive early or leave late, some hotels hold your bags before check-in — ask the hotel from its page.')
        trans_h = 'Getting there and getting around'
        trans_txt = ('The Haramain high-speed train connects Jeddah and Makkah, and the Makkah station is in Al Rusaifah — useful if you come from Jeddah or Madinah.'
                     if slug == 'makkah-hotels' else
                     'The Haramain train stops at Madinah station, and the central area is a short taxi ride from it.')
        how_h = 'How to use this page'
        how = ['Tap the button above — it opens %s hotel results on Agoda in a new tab.' % city,
               'Set the dates and the number of guests in the filters, and sort by distance if you want a hotel near the Haram.',
               'Open the hotel page and read the cancellation terms and check-in times before you pay.',
               'The final price and taxes appear on Agoda at checkout — we do not show a price here because prices change every day.']
        faq = [('Is there a discount code on this page?', 'No. The link is a normal booking link with no code, and it lands on the same Agoda prices. There is no extra discount from us.'),
               ('Does the link raise the price?', 'No. You pay the same price on Agoda; the difference is that we earn a commission from Agoda when you book.'),
               ('Can I book without an account?', 'Yes, Agoda allows guest booking at most hotels, and a few hotels ask for an account — that shows at checkout.'),
               ('How do I check a hotel is close to the Haram?', 'The hotel page on Agoda shows a distance and a map location. Check it yourself before booking, because "close to the Haram" means different things at different hotels.')]
        facts = [('Page type', 'Hotel search on Agoda'), ('Code', 'No code — plain link'),
                 ('Price', 'Shown on Agoda when you search'), ('Booking', 'Directly on Agoda')]
        art_h = 'Read next'
        note = 'This page carries an Agoda affiliate link: if you book through it we earn a commission, and the price you pay does not change.'

    areas = ' · '.join(c['areas'] if ar else c['areas_en'])
    jsonld = {
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'BreadcrumbList', 'itemListElement': [
                {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية' if ar else 'Home', 'item': home},
                {'@type': 'ListItem', 'position': 2, 'name': 'فنادق %s' % city if ar else '%s hotels' % city, 'item': url}]},
            {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': title, 'inLanguage': lang,
             'isPartOf': {'@id': SITE + '/#site'}},
            {'@type': 'FAQPage', '@id': url + '#faq', 'mainEntity': [
                {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
        ],
    }
    import json as _json
    head = '''<!doctype html>
<html lang="%s" dir="%s">
<head>
<meta charset="utf-8">
<script src="/redir.js"></script>
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%s</title>
<meta name="description" content="%s">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://gc.zgo.at https://emrldtp.cc; style-src 'self'; img-src 'self' data: https://i.ytimg.com https://kouponat.goatcounter.com https://emrldtp.cc; connect-src 'self' https://kouponat.goatcounter.com https://emrldtp.cc; frame-src https://www.youtube-nocookie.com; font-src 'self'; object-src 'none'; base-uri 'none'; form-action 'none'">
<meta name="referrer" content="strict-origin-when-cross-origin">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta name="theme-color" content="#14356b">
<meta property="og:type" content="website">
<meta property="og:site_name" content="%s">
<meta property="og:title" content="%s">
<meta property="og:description" content="%s">
<meta property="og:url" content="%s">
<link rel="canonical" href="%s">
<link rel="alternate" hreflang="ar" href="%s/%s">
<link rel="alternate" hreflang="en" href="%s/en/%s">
<link rel="alternate" hreflang="x-default" href="%s/%s">
<link rel="icon" href="/img/favicon-180.png" type="image/png">
<link rel="stylesheet" href="/style.css?v=%s">
<script type="application/ld+json">%s</script>
</head>
<body class="">
<!-- site-chrome:start -->
<!-- site-chrome:end -->
''' % (lang, 'rtl' if ar else 'ltr', title, desc, 'الكود الصح' if ar else 'Al-Koud Al-Sahih',
       title, desc, url, url, SITE, slug, SITE, slug, SITE, slug, CSSV,
       _json.dumps(jsonld, ensure_ascii=False))

    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    how_html = ''.join('<li>%s</li>' % s for s in how)
    facts_html = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in facts)
    video = '/video/makkah-ar.mp4' if ar else '/video/makkah-en.mp4'
    video_block = ('<h2>%s</h2>\n  <div class="vwrap"><video muted playsinline preload="none" poster="%s/img/makkah-poster-%s.jpg" width="960" height="540">\n'
                   '    <source src="%s%s" type="video/mp4">\n  </video>'
                   '<button class="vplay" type="button" aria-label="%s"><span>\u25b6</span></button></div>\n  <p class="cap">%s</p>'
                   % ('فيديو: فنادق مكة والمدينة' if ar else 'Video: Makkah and Madinah hotels',
                      SITE, 'ar' if ar else 'en', SITE, video,
                      'شغّل الفيديو' if ar else 'Play the video',
                      'الفيلم بيشرح الطريقة — الصوت بيشتغل لما تدوس تشغيل.' if ar
                      else 'The film walks through it — sound starts when you press play.'))
    other = 'madinah-hotels' if slug == 'makkah-hotels' else 'makkah-hotels'
    other_city = 'المدينة المنورة' if slug == 'makkah-hotels' else 'مكة المكرمة'
    other_city_en = 'Madinah' if slug == 'makkah-hotels' else 'Makkah'
    if ar:
        sibling = ('<h2>%s كمان</h2>\n  <p><a class="btn" href="%s/%s">شوف فنادق %s</a> — نفس الطريقة: '
                   'تختار الفندق والتواريخ على أجودا.</p>' % (other_city, SITE, other, other_city))
    else:
        sibling = ('<h2>%s too</h2>\n  <p><a class="btn" href="%s/en/%s">See %s hotels</a> — same way: '
                   'you pick the hotel and dates on Agoda.</p>' % (other_city_en, SITE, other, other_city_en))
    _sw_href = (SITE + '/en/' + slug) if ar else (SITE + '/' + slug)
    _sw_hl = 'en' if ar else 'ar'
    _sw_lab = 'English' if ar else 'عربي'
    _sw = ('<a class="lang-switch" href="%s" hreflang="%s" lang="%s"><span class="ls-tgt" lang="%s">%s</span></a>'
           % (_sw_href, _sw_hl, _sw_hl, _sw_hl, _sw_lab))
    crumbs = ('<p class="crumbs"><a href="%s">%s</a> &larr; %s %s</p>' %
              (home, 'الرئيسية' if ar else 'Home', ('فنادق %s' % city) if ar else ('%s hotels' % city), _sw))
    body = '''<section class="phero"><div class="wrap narrow">
  %s
  <div class="phero-head"><h1>%s</h1></div>
  <p class="lead">%s</p>
  <div class="coupon">
    <a class="btn-coupon" href="%s" target="_blank" rel="sponsored nofollow noopener" data-name="Agoda %s"><span class="bc-1">%s</span><span class="bc-2">%s</span></a>
    <p class="coupon-hint">%s</p>
  </div>
</div></section>

<section class="wrap narrow">
  <h2>%s</h2>
  <p>%s</p>
  <h2>%s</h2>
  <p>%s<b>%s</b>.</p>
  <h2>%s</h2>
  <p>%s</p>
  <h2>%s</h2>
  <p>%s</p>
  <h2>%s</h2>
  <ol class="steps">%s</ol>
  <h2>%s</h2><dl class="facts">%s</dl>
  %s
  <h2>%s</h2>
  %s
  %s
</section>

<section class="wrap store-blocks">
<!-- store-blocks:start -->
<!-- store-blocks:end -->
</section>

<!-- site-articles:start -->
<!-- site-articles:end -->
</body>
</html>
''' % (crumbs, h1, lead, link, city, btn, btn2, note, video_block,
       why, why_txt,
       areas_h, areas_txt, areas,
       checkin_h, checkin_txt,
       trans_h, trans_txt,
       how_h, how_html,
       'التفاصيل' if ar else 'Details', facts_html,
       'أسئلة شائعة' if ar else 'Common questions', faq_html, sibling)
    return head + body


n = 0
for c in CITIES:
    for lang, rel in (('ar', c['slug'] + '.html'), ('en', 'en/' + c['slug'] + '.html')):
        io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(page(c, lang))
        n += 1
print('wrote %d pages' % n)
