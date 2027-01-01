#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""الصفحة الأم: دليل فنادق مكة والمدينة — عربي وإنجليزي.

بتربط صفحتي مكة والمدينة، وبتشرح الفرق بين المناطق وإمتى تحجز.
مفيش أسعار، ومفيش ادعاء إننا شركة حجوزات: إحنا بنرشد ونوصّل لأجودا.
"""
import io
import json
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
SLUG = 'makkah-madinah-hotels'
TODAY = '2026-12-31'

AR = {
    'title': 'فنادق مكة والمدينة: دليل اختيار الفندق والمنطقة',
    'desc': ('دليل اختيار فندق في مكة والمدينة: المناطق والقرب من الحرم والمسجد النبوي، إمتى تحجز، وإيه اللي تراجعه قبل الدفع.'),
    'h1': 'فنادق مكة والمدينة: دليل اختيار الفندق والمنطقة',
    'lead': ('اختيار فندق في مكة أو المدينة مش بحث عن أرخص سعر، هو قرار عن <b>المسافة</b> ووقت التنقل. الدليل ده بيشرح '
             'المناطق في المدينتين، وإمتى تحجز، وإيه اللي تراجعه قبل الدفع — وبعدها بتختار الفندق والتواريخ بنفسك على أجودا.'),
    'sections': [
        ('المدينتان مختلفتان في القرار', [
            'في مكة، المسافة من الحرم هي اللي بتحكم اليوم: الصلوات الخمس والرجوع للفندق بينها. القرب بيوفر وقت ومشي، '
            'وبيرفع السعر في المواسم. وفي المدينة، المسجد النبوي هو نقطة القرار، والمنطقة المركزية حواليه هي الأقرب.',
            'الفرق التاني إن مكة بتستقبل أعداد أكبر في المواسم، والطلب فيها بيتغير بسرعة في رمضان والحج. المدينة أهدى، '
            'بس بتتزحم بعد الحج ورمضان برضه.']),
        ('المناطق في مكة', [
            'أجياد والمسفلة أقرب للحرم من الجنوب والمشي منهم ممكن. جبل عمر منطقة حديثة شمال غرب الحرم فيها أبراج فنادق، '
            'والمشي منها قصير. العزيزية أبعد وبتعتمد على نقل للحرم، والرصيفة فيها محطة قطار الحرمين.']),
        ('المناطق في المدينة', [
            'المنطقة المركزية حول المسجد النبوي هي الأقرب، وفيها فنادق على درجات مختلفة. قباء جنوب وفيها مسجد قباء، '
            'والعوالي أبعد جنوبًا، وسيد الشهداء شمال. المناطق دي أرخص في الغالب وبتحتاج مواصلات للمسجد.']),
        ('إمتى تحجز', [
            'رمضان أعلى موسم في المدينتين، والعشر الأواخر هي الأزحم. وفي مكة بيضاف موسم الحج بتنظيمه المختلف. '
            'القاعدة: كل ما تاريخك معروف، احجز بدري، لأن الاختيار بيقل قبل الموسم مش السعر بس.']),
        ('إيه اللي إحنا بنعمله وإيه اللي مش بنعمله', [
            'إحنا مش شركة حجوزات ومش بنستقبل دفعات: إحنا بنرشدك للاختيار وبنوصلك لصفحة البحث على أجودا، والحجز والدفع '
            'بيتم هناك. السعر اللي بتدفعه هو سعر أجودا، ومفيش أي زيادة من عندنا.']),
    ],
    'faq': [
        ('فيه أسعار على الصفحة؟', 'لأ. مفيش سعر مكتوب، لأن أسعار الفنادق بتتغير يوميًا. السعر الحالي بتشوفه على أجودا وقت البحث.'),
        ('إحنا بنحجز نيابة عنك؟', 'لأ. إحنا بنرشد ونوصّل. الحجز والدفع على أجودا، وكل تفاصيل الحجز بتتم هناك.'),
        ('إزاي أعرف إن الفندق قريب؟', 'المسافة مكتوبة في صفحة الفندق على أجودا، ومعاها موقع على الخريطة. اقراها هي مش اسم المنطقة.'),
        ('أبدأ بأنهي صفحة؟', 'لو رايح مكة ابدأ بصفحة فنادق مكة، ولو رايح المدينة ابدأ بصفحة فنادق المدينة، والاتنين فيهم نفس الطريقة.'),
    ],
    'links': [('فنادق مكة المكرمة', SITE + '/makkah-hotels'), ('فنادق المدينة المنورة', SITE + '/madinah-hotels')],
    'note': 'الصفحتين فيهم لينكات أفلييت لأجودا: لو حجزت منها بناخد عمولة، والسعر اللي تدفعه مش بيتغير.',
}

EN = {
    'title': 'Makkah and Madinah hotels: how to choose the area',
    'desc': ('A guide to choosing a hotel in Makkah and Madinah: the districts, distance to the Haram and the Prophet\u2019s Mosque, when to book, and what to check.'),
    'h1': 'Makkah and Madinah hotels: how to choose the area',
    'lead': ('Choosing a hotel in Makkah or Madinah is not a search for the lowest price, it is a decision about <b>distance</b> and travel time. This guide covers the districts in both cities, when to book, and what to check before paying. Then you pick the hotel and dates yourself on Agoda.'),
    'sections': [
        ('The two cities decide differently', [
            'In Makkah, distance from the Haram shapes the day: the five prayers and walking back to rest between them. Closer saves time and walking and costs more in season. In Madinah, the Prophet\u2019s Mosque is the anchor, and the central area around it is the closest.',
            'The second difference is volume: Makkah takes far larger numbers in season, and demand moves fast in Ramadan and Hajj. Madinah is calmer, but it fills after Hajj and in Ramadan too.']),
        ('The districts in Makkah', [
            'Ajyad and Al Mesfalah are closest from the south, and walking from them is possible. Jabal Omar is a newer district north-west of the Haram with hotel towers and a short walk. Al Aziziyah is further out and relies on transport, and Al Rusaifah holds the Haramain train station.']),
        ('The districts in Madinah', [
            'The central area around the Prophet\u2019s Mosque is the closest, with hotels across the range. Quba is south and holds Quba Mosque, Al Awali is further south, and Sayed al-Shuhada is north. Those are usually cheaper and need transport to the mosque.']),
        ('When to book', [
            'Ramadan is the highest season in both cities, and the last ten nights are the busiest. In Makkah, the Hajj season adds a different arrangement. The rule: the earlier your dates are fixed, the earlier you book, because choice shrinks before the season does.']),
        ('What we do, and what we do not', [
            'We are not a booking company and we do not take payments: we guide the choice and take you to the Agoda search page, where booking and payment happen. The price you pay is the Agoda price, with nothing added by us.']),
    ],
    'faq': [
        ('Are there prices on this page?', 'No. No price is printed because hotel prices move daily. The current price is on Agoda when you search.'),
        ('Do you book on my behalf?', 'No. We guide and link. Booking and payment happen on Agoda, and every booking detail stays there.'),
        ('How do I check a hotel is close?', 'The distance is written on the hotel page on Agoda, with a map location. Read that rather than the district name.'),
        ('Which page do I start with?', 'Going to Makkah, start with the Makkah hotels page; going to Madinah, start with the Madinah page. Both work the same way.'),
    ],
    'links': [('Makkah hotels', SITE + '/en/makkah-hotels'), ('Madinah hotels', SITE + '/en/madinah-hotels')],
    'note': 'Both pages carry Agoda affiliate links: if you book through them we earn a commission, and the price you pay does not change.',
}


def build(ar, prefix):
    d = AR if ar else EN
    url = '%s/%s' % (SITE, SLUG) if ar else '%s/en/%s' % (SITE, SLUG)
    alt = '%s/en/%s' % (SITE, SLUG) if ar else '%s/%s' % (SITE, SLUG)
    graph = [
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': d['h1'], 'description': d['desc'],
         'inLanguage': 'ar' if ar else 'en', 'dateModified': TODAY, 'isPartOf': {'@id': SITE + '/#site'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية' if ar else 'Home', 'item': SITE + ('/' if ar else '/en/')},
            {'@type': 'ListItem', 'position': 2, 'name': 'فنادق مكة والمدينة' if ar else 'Makkah and Madinah hotels', 'item': url}]},
        {'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in d['faq']]},
    ]
    ld = '<script type="application/ld+json">%s</script>' % json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
    s = prefix
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % d['title'], s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % d['desc'], s, count=1)
    for prop in ('og:title', 'twitter:title'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop), lambda m: m.group(1) + d['h1'] + m.group(2), s, count=1)
    for prop in ('og:description', 'twitter:description'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop), lambda m: m.group(1) + d['desc'] + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">', '<link rel="alternate" hreflang="ar" href="%s">' % (url if ar else alt), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', '<link rel="alternate" hreflang="en" href="%s">' % (alt if ar else url), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', '<link rel="alternate" hreflang="x-default" href="%s">' % (url if ar else alt), s, count=1)
    s = re.sub(r'<a class="lang-switch" href="[^"]*" hreflang="[a-z-]+" lang="[a-z]+">.*?</a>',
               '<a class="lang-switch" href="%s" hreflang="%s" lang="%s"><span class="ls-tgt" lang="%s">%s</span></a>'
               % (alt, 'en' if ar else 'ar', 'en' if ar else 'ar', 'en' if ar else 'ar', 'English' if ar else 'عربي'),
               s, count=1, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema\.org".*?</script>', ld, s, count=1, flags=re.S)

    secs = ''.join('<h2>%s</h2>\n  %s\n' % (h, ''.join('<p>%s</p>' % x for x in ps)) for h, ps in d['sections'])
    links = ''.join('<p class="store-art"><a class="btn" href="%s">%s</a></p>' % (u, t) for t, u in d['links'])
    faq = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in d['faq'])
    crumbs = ('<p class="crumbs"><a href="%s/">الرئيسية</a> &larr; فنادق مكة والمدينة</p>' % SITE) if ar else \
             ('<p class="crumbs"><a href="%s/en/">Home</a> &larr; Makkah and Madinah hotels</p>' % SITE)
    body = ('''<section class="phero"><div class="wrap narrow">
  %s
  <div class="phero-head"><h1>%s</h1></div>
  <p class="lead">%s</p>
</div></section>
<section class="wrap narrow">
  <h2>%s</h2>
  %s
  <h2>%s</h2>
  %s
  %s
  <p class="fine">%s</p>
</section>
''' % (crumbs, d['h1'], d['lead'],
       'ابدأ من هنا' if ar else 'Start here', links,
       'أسئلة شائعة' if ar else 'Common questions', secs, faq, d['note']))
    return s, body


def main():
    for ar, base in ((True, 'airalo.html'), (False, 'en/airalo.html')):
        src = io.open(os.path.join(ROOT, base), encoding='utf-8').read()
        cut = src.index('<section class="phero')
        tail = src.index('<!-- site-articles:start -->')
        prefix, suffix = src[:cut], src[tail:]
        head, body = build(ar, prefix)
        rel = ('%s.html' % SLUG) if ar else ('en/%s.html' % SLUG)
        io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(head + body + suffix)
        print('wrote', rel)


if __name__ == '__main__':
    main()
