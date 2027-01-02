#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحتا فنادق مكة والمدينة (٢٩ ديسمبر ٢٠٢٦).
لينك أجودا متتبَّع، مفيش كود، مفيش سعر، مفيش وعد بخصم — الصفحة بتشرح إزاي
الزائر يختار الفندق والتواريخ بنفسه على أجودا.
"""
import hashlib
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
    # بصمة style.css نفسها — مش من صفحة تانية، عشان ما ترجعش 'x'.
    try:
        with open(os.path.join(ROOT, 'style.css'), 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()[:8]
    except Exception:
        return 'x'


CSSV = cssv()


GUIDE = {
 ('makkah-hotels', 'ar'): [
   ('المناطق: إيه الفرق بينها فعليًا', [
     'أجياد والمسفلة أقرب حاجة للحرم من ناحية الجنوب، والمشي منهم للحرم ممكن، وده اللي بيخليهم أغلى في المواسم. '
     'جبل عمر منطقة حديثة شمال غرب الحرم، فيها أبراج فنادق كبيرة، والمشي منها للحرم قصير.',
     'العزيزية أبعد، وفنادقها بتعتمد على باصات أو سيارات للحرم، وده بيقلل السعر وبيزود وقت التنقل. '
     'الرصيفة منطقة فيها محطة قطار الحرمين، ومفيدة لو جاي بالقطار، لكنها مش أقرب نقطة للحرم.']),
   ('إمتى تحجز: المواسم اللي بتفرق', [
     'رمضان هو أعلى موسم في مكة، والعشر الأواخر منه بتتزحم أكتر من أي وقت تاني، والحجز فيها بيبدأ قبلها بشهور. '
     'وموسم الحج له تنظيم مختلف تمامًا، والفنادق في مرحلة الحج بتشتغل بترتيب مختلف عن باقي السنة.',
     'وبره المواسم الدينية، الإجازات المدرسية والعطل الرسمية بترفع الطلب. القاعدة العملية: كل ما تاريخك معروف، '
     'احجز بدري، لأن الاختيار بيقل قبل الموسم مش السعر بس.']),
   ('أنواع الفنادق في مكة وإزاي تختار', [
     'فيه أبراج فنادق كبيرة قريبة من الحرم، وفنادق أصغر في الأحياء المجاورة، وشقق فندقية. الاختيار بيعتمد على '
     'عدد الأفراد، ومدة الإقامة، وهل معاك كبار سن أو أطفال.',
     'لو معاك كبار سن، القرب من الحرم أهم من أي حاجة تانية، لأنه بيقلل المشي والتنقل. ولو المجموعة كبيرة، '
     'الشقق الفندقية بتديك مساحة أكبر ومطبخ، بس بتبعد عن الحرم في الغالب.']),
   ('قبل ما تحجز: خمس حاجات تتأكد منها', [
     'المسافة الفعلية من الحرم مكتوبة في صفحة الفندق، واقراها هي مش اسم المنطقة. راجع شروط الإلغاء، لأن بعض '
     'الأسعار غير قابلة للاسترجاع. راجع مواعيد الدخول والخروج لو وصولك بدري أو مشيك متأخر.',
     'راجع هل الفندق بيوفّر نقل للحرم ولا لأ، ولو مش بيوفّر، احسب تكلفة المواصلات في ميزانيتك. وأخيرًا راجع '
     'تقييمات النزلاء عن النظافة والخدمة، لأن دي اللي بتفرق في إقامة عدة أيام.']),
   ('العائلات وكبار السن', [
     'لو مسافر مع عائلة، اطلب غرف متجاورة أو عائلية من ملاحظات الحجز، وراجع إن الفندق بيسمح بالأطفال في نفس الغرفة. '
     'ولو معاك كرسي متحرك، راجع إمكانية الوصول في صفحة الفندق قبل الدفع، لأن مش كل الفنادق مجهزة.',
     'ولكبار السن، القرب من الحرم بيوفر مجهود كبير، وده أهم من أي ميزة تانية في الفندق.']),
 ],
 ('makkah-hotels', 'en'): [
   ('The districts: what actually differs', [
     'Ajyad and Al Mesfalah are the closest to the Haram from the south, and walking from them is possible, which is what makes them more expensive in peak seasons. Jabal Omar is a newer district north-west of the Haram with large hotel towers, and a short walk to the Haram.',
     'Al Aziziyah is further out, and its hotels rely on shuttles or cars to the Haram, which lowers the price and adds travel time. Al Rusaifah holds the Haramain train station, useful if you arrive by train, but it is not the closest point to the Haram.']),
   ('When to book: the seasons that matter', [
     'Ramadan is the highest season in Makkah, and the last ten nights are the busiest of all, with booking starting months ahead. The Hajj season runs on a completely different arrangement, and hotels work to a different pattern during it.',
     'Outside the religious seasons, school holidays and public holidays raise demand. The practical rule: the earlier your dates are fixed, the earlier you book, because choice shrinks before the season does, not just the price.']),
   ('Hotel types and how to choose', [
     'There are large towers close to the Haram, smaller hotels in the neighbouring districts, and hotel apartments. The choice depends on the group size, the length of stay, and whether you are travelling with older people or children.',
     'With older travellers, proximity to the Haram beats anything else, because it cuts walking and transfers. With a large group, hotel apartments give more space and a kitchen, but they usually sit further from the Haram.']),
   ('Before you book: five checks', [
     'The actual distance to the Haram is written on the hotel page, so read that rather than the district name. Read the cancellation terms, because some rates are non-refundable. Check check-in and check-out times if you arrive early or leave late.',
     'Check whether the hotel runs a shuttle to the Haram, and if not, count transport cost into your budget. Finally, read guest reviews on cleanliness and service, because those decide a stay of several nights.']),
   ('Families and older travellers', [
     'Travelling with family, ask for adjoining or family rooms in the booking notes, and check that the hotel allows children in the same room. With a wheelchair, check accessibility on the hotel page before paying, because not every hotel is equipped.',
     'For older travellers, being close to the Haram saves real effort, and that matters more than any other feature of the hotel.']),
 ],
 ('madinah-hotels', 'ar'): [
   ('المنطقة المركزية: الأقرب للمسجد النبوي', [
     'المنطقة المركزية حول المسجد النبوي هي أقرب نقطة، والمشي منها للمسجد ممكن، وفيها فنادق على درجات مختلفة. '
     'الفنادق اللي على أطراف المنطقة المركزية أبعد شوية لكنها أقرب من الأحياء التانية.',
     'قباء جنوب المدينة وفيها مسجد قباء، والعوالي أبعد جنوبًا، وسيد الشهداء شمال. المناطق دي أرخص في الغالب، '
     'بس بتحتاج مواصلات للمسجد النبوي.']),
   ('إمتى تحجز: المواسم والزحمة', [
     'رمضان أعلى موسم في المدينة كمان، والعشر الأواخر بتتزحم. وبعد الحج، بييجي عدد كبير من المعتمرين والحجاج '
     'للمدينة، فالفنادق القريبة من المسجد بتتعبى بسرعة.',
     'ولو تاريخك مرن، الأسبوع وسط الشهر أقل زحمة من نهايته في الغالب. وكل ما تحجز بدري، الاختيار بيبقى أوسع '
     'خصوصًا في الفنادق المطلة على المسجد.']),
   ('أنواع الفنادق في المدينة', [
     'فيه فنادق مطلة على المسجد النبوي مباشرة، وفنادق في المنطقة المركزية بمشي قصير، وفنادق أبعد بتوفّر نقل. '
     'والفرق بينهم في الغالب في المسافة والخدمة، مش في المدينة نفسها.',
     'والشقق الفندقية خيار كويس للعائلات الكبيرة اللي بتقعد أيام، بس لازم تتأكد من المسافة والمواصلات قبل الحجز.']),
   ('قبل ما تحجز: خمس حاجات تتأكد منها', [
     'المسافة من المسجد النبوي مكتوبة في صفحة الفندق، واقراها هي. راجع شروط الإلغاء. راجع مواعيد الدخول والخروج. '
     'راجع هل فيه نقل للمسجد ولا لأ. وراجع تقييمات النزلاء.',
     'ولو رايح في رمضان أو بعد الحج، احجز بدري جدًا، لأن الطلب في الفترات دي أعلى من المعروض في المنطقة المركزية.']),
   ('العائلات وكبار السن', [
     'لو معاك كبار سن، المنطقة المركزية بتوفر مجهود كبير لأن المشي للمسجد قصير. ولو معاك أطفال، راجع إن الفندق '
     'بيسمح بغرفة عائلية، واسأل عن المصعد لو الغرف في أدوار عليا.',
     'ولو معاك مجموعة كبيرة، الشقق الفندقية بتديك مساحة أكبر، بس احسب وقت التنقل في المقابل.']),
 ],
 ('madinah-hotels', 'en'): [
   ('The central area: closest to the Prophet’s Mosque', [
     'The central area around the Prophet’s Mosque is the closest point, walking distance, and it holds hotels across the range. Hotels on the edge of the central area are a little further out but still closer than other districts.',
     'Quba is south of the city and holds Quba Mosque, Al Awali is further south, and Sayed al-Shuhada is north. Those districts are usually cheaper, but they need transport to the mosque.']),
   ('When to book: seasons and crowds', [
     'Ramadan is the highest season in Madinah too, and the last ten nights are the busiest. After Hajj, a large number of pilgrims come to Madinah, and hotels close to the mosque fill quickly.',
     'If your dates are flexible, mid-month is usually quieter than the end. And the earlier you book, the wider the choice, especially for hotels facing the mosque.']),
   ('Hotel types in Madinah', [
     'There are hotels facing the Prophet’s Mosque directly, hotels in the central area a short walk away, and hotels further out that provide transport. The difference is mostly distance and service, not the city itself.',
     'Hotel apartments suit larger families staying several days, but check the distance and the transport before booking.']),
   ('Before you book: five checks', [
     'The distance to the Prophet’s Mosque is written on the hotel page, so read that. Read the cancellation terms. Check check-in and check-out times. Check whether there is a shuttle to the mosque. And read guest reviews.',
     'If you are going in Ramadan or after Hajj, book very early, because demand in those periods is higher than the supply in the central area.']),
   ('Families and older travellers', [
     'With older travellers, the central area saves real effort because the walk to the mosque is short. With children, check that the hotel allows a family room, and ask about the lift if the rooms are on upper floors.',
     'With a large group, hotel apartments give more space, but count the travel time against that.']),
 ],
}


def page(c, lang):
    slug = c['slug']
    ar = lang == 'ar'
    city = c['ar'] if ar else c['en']
    link = c['link_ar'] if ar else c['link_en']
    url = '%s/%s' % (SITE, slug) if ar else '%s/en/%s' % (SITE, slug)
    alt = '%s/en/%s' % (SITE, slug) if ar else '%s/%s' % (SITE, slug)
    home = SITE + '/' if ar else SITE + '/en/'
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
<meta name="viewport" content="width=device-width,initial-scale=1">
<script src="/redir.js"></script>
<title>%s</title>
<meta name="description" content="%s">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' https://gc.zgo.at https://emrldtp.cc https://assets.mailerlite.com https://www.google.com https://www.gstatic.com; style-src 'self' https://assets.mlcdn.com; img-src 'self' data: https://i.ytimg.com https://kouponat.goatcounter.com https://emrldtp.cc; connect-src 'self' https://kouponat.goatcounter.com https://emrldtp.cc https://assets.mailerlite.com; frame-src https://www.youtube-nocookie.com https://www.google.com; font-src 'self' https://assets.mlcdn.com; object-src 'none'; base-uri 'none'; form-action 'self' https://assets.mailerlite.com">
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
    guide_html = ''.join('<h2>%s</h2>\n  %s\n' % (h, ''.join('<p>%s</p>' % x for x in ps))
                         for h, ps in GUIDE.get((slug, lang), []))
    hub_link = ('<p class="store-art"><a class="btn-ghost" href="%s/makkah-madinah-hotels">%s</a></p>'
                % (SITE, 'دليل فنادق مكة والمدينة' if ar else 'The Makkah and Madinah hotel guide')) if ar else \
               ('<p class="store-art"><a class="btn-ghost" href="%s/en/makkah-madinah-hotels">%s</a></p>'
                % (SITE, 'The Makkah and Madinah hotel guide'))
    guide_html = hub_link + guide_html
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
       'التفاصيل' if ar else 'Details', facts_html, guide_html,
       'أسئلة شائعة' if ar else 'Common questions', faq_html, sibling)
    return head + body


n = 0
for c in CITIES:
    for lang, rel in (('ar', c['slug'] + '.html'), ('en', 'en/' + c['slug'] + '.html')):
        io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(page(c, lang))
        n += 1
print('wrote %d pages' % n)
