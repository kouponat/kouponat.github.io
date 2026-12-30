#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقال ايسيفن استور CM6X — عربي وإنجليزي، من نفس المولّد.

قرار main ٣٠ ديسمبر ٢٠٢٦:
- الكود CM6X، ١٢٪، متحقق في سلة حقيقية ٣٠ ديسمبر ٢٠٢٦.
- **مفيش أي رقم فلوس في المقال** — لا سعر ولا مبلغ توفير. الأرقام على صفحة المتجر.
- الشروط زي صفحة المتجر.
- الفيلم العربي في المقال العربي بس، والإنجليزي في الإنجليزي بس.
- فن المعادن ممنوع ياخد مقال لحد ما الكود يتحقق في سلة.

كل جملة هنا من صفحة المتجر أو من بيانات كودماب (verification/VERIFICATION.md، ٣٠ ديسمبر ٢٠٢٦).
"""
import io
import json
import os
import re
import sys

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
TODAY = '2026-12-30'
SLUG = 'eseven-store'
CODE = 'CM6X'
PCT_AR = '١٢٪'
PCT_EN = '12%'
STORE_AR = 'ايسيفن استور'
STORE_EN = 'Eseven Store'
SITE_STORE = 'https://eseven-store.com/'
LOGO = '/img/eseven-logo.png'
LOGO_W, LOGO_H = 240, 171
POSTER_AR = '/img/eseven-poster-ar.jpg'
POSTER_EN = '/img/eseven-poster-en.jpg'
VIDEO_AR = '/video/eseven-ar.mp4'
VIDEO_EN = '/video/eseven-en.mp4'
EXP_AR = '٣٠ ديسمبر ٢٠٢٦ → ٣٠ ديسمبر ٢٠٢٧'
EXP_EN = '30 December 2026 → 30 December 2027'

H1_AR = 'كود ايسيفن استور CM6X: خصم ١٢٪ على الطلب، وإزاي تتأكد إنه اتطبق'
H1_EN = 'Eseven Store code CM6X: 12% off the order, and how to check it applied'
TITLE_AR = 'كود ايسيفن استور CM6X: خصم ١٢٪ على الطلب | الكود الصح'
TITLE_EN = 'Eseven Store code CM6X: 12% off the order'
DESC_AR = ('كود ايسيفن استور CM6X بيخصم ١٢٪ على إجمالي طلبك في السعودية. متحقق في سلة حقيقية ٣٠ ديسمبر ٢٠٢٦، '
           'والشروط والاستثناءات وإزاي تتأكد من الخصم قبل الدفع.')
DESC_EN = ('The Eseven Store code CM6X takes 12% off your order in Saudi Arabia, verified in a real cart on '
           '30 December 2026.')

FAQ = [
    ('الكود بيشتغل على المنتجات المخفّضة؟',
     'Does the code work on discounted items?',
     'لأ. الكود بيستبعد المنتجات المخفّضة، والخصم بيظهر على القطع بسعرها الكامل. لو القطعة اللي في سلتك عليها تخفيض، '
     'مش هتلاقي خصم عليها في الملخص — ده مش عطل في الكود، ده شرط العرض.',
     'No. The code excludes discounted items, and the discount shows on full-price pieces. If the piece in your cart '
     'is already marked down, you will not see a discount on it in the summary. That is the offer condition, not a fault in the code.'),
    ('فيه تاريخ انتهاء للكود؟',
     'Is there an end date for the code?',
     'الكود مسجّل على لوحة كودماب بصلاحية من ٣٠ ديسمبر ٢٠٢٦ لحد ٣٠ ديسمبر ٢٠٢٧. لو العرض اتوقف قبل كده، الكود بيتشال من '
     'الموقع في نفس اليوم.',
     'The code is listed on the CodeMap dashboard with a validity from 30 December 2026 to 30 December 2027. If the offer '
     'stops earlier, the code comes off this site the same day.'),
    ('ينفع أستخدمه في مصر أو الإمارات؟',
     'Can I use it in Egypt or the UAE?',
     'لأ. الحملة مسجّلة على السعودية. لو المتجر بيشحن لبلد تاني، الخصم نفسه مش مضمون برّه السعودية.',
     'No. The campaign is registered for Saudi Arabia. Even if the store ships to another country, the discount itself is '
     'not guaranteed outside Saudi Arabia.'),
    ('الكود مش بيتخصم، أعمل إيه؟',
     'The code is not coming off. What do I do?',
     'اتأكد إنك كتبت <b>CM6X</b> بالحرف من غير مسافات، وإن القطعة مش داخلة في تخفيض، وإنك في صفحة السلة أو الدفع. لو لسه '
     'مش شغال، ابلغنا من صفحة اتصل بنا واحنا بنراجع مع كودماب.',
     'Check that you typed <b>CM6X</b> exactly, with no spaces, that the piece is not already discounted, and that you are '
     'in the cart or checkout. If it still does not apply, tell us from the contact page and we check it with CodeMap.'),
]


def prefix_suffix(ar):
    src = os.path.join(ROOT, 'articles/dermazon.html' if ar else 'en/articles/dermazon.html')
    lines = io.open(src, encoding='utf-8').read().split('\n')
    cut_head = next(i for i, l in enumerate(lines) if l.startswith('<section class="phero'))
    cut_tail = next(i for i, l in enumerate(lines) if l.startswith('<!-- article-related'))
    return '\n'.join(lines[:cut_head]), '\n'.join(lines[cut_tail:])


def ldjson(ar):
    url = '%s/articles/%s' % (SITE, SLUG) if ar else '%s/en/articles/%s' % (SITE, SLUG)
    h1 = H1_AR if ar else H1_EN
    desc = DESC_AR if ar else DESC_EN
    graph = [
        {"@type": "Article", "@id": url + "#article", "url": url, "headline": h1, "description": desc,
         "inLanguage": "ar" if ar else "en", "datePublished": TODAY, "dateModified": TODAY,
         "author": {"@type": "Organization", "name": "الكود الصح" if ar else "Al-Koud Al-Sahih", "url": SITE + "/"},
         "publisher": {"@type": "Organization", "name": "الكود الصح" if ar else "Al-Koud Al-Sahih", "url": SITE + "/"},
         "mainEntityOfPage": {"@id": url},
         "about": {"@type": "Thing", "name": STORE_AR if ar else STORE_EN},
         "image": SITE + (POSTER_AR if ar else POSTER_EN)},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية" if ar else "Home", "item": SITE + ("/" if ar else "/en/")},
            {"@type": "ListItem", "position": 2, "name": "المقالات" if ar else "Articles",
             "item": SITE + ("/articles" if ar else "/en/articles")},
            {"@type": "ListItem", "position": 3, "name": STORE_AR if ar else STORE_EN, "item": url}]},
        {"@type": "VideoObject", "name": ("%s %s" % (STORE_AR, CODE)) if ar else ("%s %s" % (STORE_EN, CODE)),
         "description": desc, "thumbnailUrl": SITE + (POSTER_AR if ar else POSTER_EN), "uploadDate": TODAY,
         "contentUrl": SITE + (VIDEO_AR if ar else VIDEO_EN), "inLanguage": "ar" if ar else "en"},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": (q_ar if ar else q_en),
             "acceptedAnswer": {"@type": "Answer", "text": re.sub(r'<[^>]+>', '', (a_ar if ar else a_en))}}
            for q_ar, q_en, a_ar, a_en in FAQ]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def build_head(prefix, ar):
    s = prefix
    url = '%s/articles/%s' % (SITE, SLUG) if ar else '%s/en/articles/%s' % (SITE, SLUG)
    alt = '%s/en/articles/%s' % (SITE, SLUG) if ar else '%s/articles/%s' % (SITE, SLUG)
    h1 = H1_AR if ar else H1_EN
    desc = DESC_AR if ar else DESC_EN
    title = TITLE_AR if ar else TITLE_EN
    img = SITE + (POSTER_AR if ar else POSTER_EN)
    if ar:
        lang_label = ('<span class="ls-cur" lang="ar">العربية</span><span class="ls-sep">/</span>'
                      '<span class="ls-alt" lang="en">English</span>')
    else:
        lang_label = ('<span class="ls-cur" lang="en">English</span><span class="ls-sep">/</span>'
                      '<span class="ls-alt" lang="ar">العربية</span>')

    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, s, count=1)
    for prop in ('og:title', 'twitter:title'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop),
                   lambda m: m.group(1) + h1 + m.group(2), s, count=1)
    for prop in ('og:description', 'twitter:description'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop),
                   lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), s, count=1)
    for prop in ('og:image', 'twitter:image'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop),
                   lambda m: m.group(1) + img + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:image:width" content=")\d+(")', lambda m: m.group(1) + '960' + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:image:height" content=")\d+(")', lambda m: m.group(1) + '540' + m.group(2), s, count=1)

    def _ld(m):
        return '<script type="application/ld+json">%s</script>' % ldjson(ar)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema\.org", "@graph": \[\{"@type": "Article".*?</script>',
               _ld, s, count=1, flags=re.S)

    s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">',
               '<link rel="alternate" hreflang="ar" href="%s">' % (url if ar else alt), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">',
               '<link rel="alternate" hreflang="en" href="%s">' % (alt if ar else url), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">',
               '<link rel="alternate" hreflang="x-default" href="%s">' % (alt if ar else url), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, s, count=1)
    s = re.sub(r'<a class="lang-switch" href="[^"]*" hreflang="[a-z-]+" lang="[a-z]+">.*?</a>',
               '<a class="lang-switch" href="%s" hreflang="%s" lang="%s">%s</a>'
               % (alt, 'en' if ar else 'ar', 'en' if ar else 'ar', lang_label), s, count=1, flags=re.S)
    return s


def video_block(ar):
    if ar:
        post, vid = POSTER_AR, VIDEO_AR
        play, cap = 'شغّل الفيديو', 'فيلم المتجر &middot; السعودية'
    else:
        post, vid = POSTER_EN, VIDEO_EN
        play, cap = 'Play the video', 'Store film &middot; Saudi Arabia'
    return ('<div class="vid-block vwrap"><video muted playsinline preload="none" poster="%s%s" width="960" height="540">\n'
            '  <source src="%s%s" type="video/mp4">\n</video>'
            '<button class="vplay" type="button" aria-label="%s"><span>&#9654;</span></button>'
            '<p class="vid-cap">%s</p></div>' % (SITE, post, SITE, vid, play, cap))


def figure(img, alt, cap, ar):
    return ('<figure class="store-photo"><img src="%s%s" alt="%s" width="960" height="540" loading="lazy" '
            'decoding="async"><figcaption>%s</figcaption></figure>' % (SITE, img, alt, cap))


def hero(ar):
    if ar:
        lead = ('كود <b>CM6X</b> بيخصم <b>١٢٪</b> على إجمالي طلبك من ايسيفن استور في السعودية. جربناه في سلة سعودية حقيقية '
                'يوم ٣٠ ديسمبر ٢٠٢٦، ونزل الخصم في ملخص الطلب قبل الدفع. المقال ده بيقول إيه اللي شفناه، والشروط اللي '
                'بيتوقف عليها الخصم، وإزاي تتأكد بنفسك قبل ما تدفع. الأرقام بالتفصيل — الإجمالي قبل وبعد — على صفحة '
                'المتجر عندنا، ومفيش أرقام فلوس في المقال ده.')
        return ('<section class="phero small"><div class="wrap narrow">\n'
                '  <p class="crumbs"><a href="%s">الرئيسية</a> &larr; <a href="%s/articles">المقالات</a> &larr; %s</p>\n'
                '  <div class="phero-head"><span class="logo-chip wide"><img src="%s%s" alt="شعار ايسيفن استور" width="%d" height="%d"></span><h1>%s</h1></div>\n'
                '  <p class="meta-row"><span>نُشر: <time datetime="%s">٢٠٢٦-١٢-٣٠</time></span>\n'
                '    <span>آخر تحديث: <time datetime="%s">٢٠٢٦-١٢-٣٠</time></span>\n'
                '    <span>الكود: <b>%s</b></span></p>\n'
                '  <p class="lead">%s</p>\n'
                '  <div class="hero-actions"><a class="btn" href="%s/%s">كود ايسيفن استور CM6X وشروطه</a>\n'
                '    <a class="btn btn-ghost" href="%s/articles">كل المقالات</a></div>\n'
                '</div></section>'
                % (SITE, SITE, STORE_AR, SITE, LOGO, LOGO_W, LOGO_H, H1_AR, TODAY, TODAY, CODE, lead, SITE, SLUG, SITE))
    lead = ('The <b>CM6X</b> code takes <b>12%</b> off your order total at Eseven Store in Saudi Arabia. We tested it in a '
            'real Saudi cart on 30 December 2026 and the discount came off in the order summary before payment. This '
            'article covers what we saw, the terms the discount depends on, and how to confirm it yourself before you pay. '
            'The figures — the total before and after — are on our store page; there are no money figures in this article.')
    return ('<section class="phero"><div class="wrap narrow">\n'
            '  <p class="crumbs"><a href="%s/en/">Home</a> &larr; <a href="%s/en/articles">Articles</a> &larr; %s</p>\n'
            '  <div class="phero-head"><span class="logo-chip wide"><img src="%s%s" alt="Eseven Store logo" width="%d" height="%d"></span><h1>%s</h1></div>\n'
            '  <p class="meta-row"><span>Published: <time datetime="%s">2026-12-30</time></span>\n'
            '    <span>Last updated: <time datetime="%s">2026-12-30</time></span>\n'
            '    <span>Code: <b>%s</b></span></p>\n'
            '  <p class="lead">%s</p>\n'
            '  <div class="hero-actions"><a class="btn" href="%s/en/%s">Eseven Store CM6X code and terms</a>\n'
            '    <a class="btn btn-ghost" href="%s/en/articles">All articles</a></div>\n'
            '</div></section>'
            % (SITE, SITE, STORE_EN, SITE, LOGO, LOGO_W, LOGO_H, H1_EN, TODAY, TODAY, CODE, lead, SITE, SLUG, SITE))


def body_ar():
    p = []
    p.append(video_block(True))

    p.append('<h2>إيه اللي بيعمله CM6X في ايسيفن استور</h2>')
    p.append('<p>الكود بيدي <b>١٢٪</b> على قيمة الطلب. في تجربتنا ظهر في ملخص الطلب قبل صفحة الدفع، ونزل بالنسبة كاملة من أول '
             'مرة كتبناه فيها، من غير ما نضطر نكتبه تاني. التتبّع في كودماب بالكود نفسه، يعني مفيش لينك خاص لازم تدخل منه — '
             'بتدخل المتجر عادي وبتكتب الكود في السلة.</p>')
    p.append('<p>حاجتين مش عارفينهم وبنقولهم: مش عارفين هل الـ١٢٪ بتتحسب قبل الشحن ولا بعده، ومش عارفين هل فيه حد أدنى للسلة '
             'غير الحد الأدنى للخصم المكتوب في بيانات العرض. الاتنين دول بيبانوا في ملخص الطلب قبل الدفع، وده المكان الصح '
             'إنك تشوفهم فيه.</p>')

    p.append('<h2>إزاي تستخدم الكود من غير ما يضيع منك</h2>')
    p.append('<ol class="steps">\n'
             '<li>افتح صفحة ايسيفن استور عندنا وادخل المتجر منها.</li>\n'
             '<li>اختار اللي عايزه وضيفه للسلة.</li>\n'
             '<li>في صفحة السلة أو الدفع هتلاقي خانة «كود الخصم» — اكتب <b>CM6X</b> واضغط «تطبيق».</li>\n'
             '<li>بص على ملخص الطلب: لازم يظهر سطر خصم باسم الكود وقيمته ١٢٪، والإجمالي يبقى أقل من اللي قبله.</li>\n'
             '</ol>')
    p.append('<p>لو سطر الخصم مش ظاهر، متكملش الدفع. امسح الخانة واكتب الكود بإيدك — النسخ ساعات بيجيب مسافة في الآخر '
             'والمتجر بيرفضها — وتأكد إنك في السلة مش في صفحة تانية. ولو لسه مش شغال، ابلغنا من صفحة اتصل بنا واحنا '
             'بنراجع مع كودماب.</p>')

    p.append('<h2>الشروط اللي بتفرق فعلًا</h2>')
    p.append('<ul>\n'
             '<li><b>المنتجات المخفّضة مستثناة:</b> الكود بيشتغل على القطع بسعرها الكامل. لو القطعة اللي عايزها عليها '
             'تخفيض، الخصم مش هيظهر عليها — وده أهم شرط في الصفحة دي.</li>\n'
             '<li><b>مرة واحدة لكل طلب:</b> ومش بيتجمع مع كود تاني في نفس السلة.</li>\n'
             '<li><b>السعودية بس:</b> الحملة مسجّلة على السعودية. لو المتجر بيشحن لبلد تاني، الخصم نفسه مش مضمون برّه '
             'السعودية.</li>\n'
             '<li><b>شحن مجاني مع الكود:</b> مكتوب كده في بيانات العرض على كودماب.</li>\n'
             '<li><b>أقل خصم وأقصى خصم:</b> الاتنين معلنين ومكتوبين على صفحة المتجر عندنا، ومش بنكتب أرقام فلوس في '
             'المقال ده.</li>\n'
             '<li><b>الصلاحية:</b> على لوحة كودماب الكود من ٣٠ ديسمبر ٢٠٢٦ لحد ٣٠ ديسمبر ٢٠٢٧. لو العرض اتوقف قبل كده، '
             'الكود بيتشال من الموقع في نفس اليوم.</li>\n'
             '<li><b>مش بيتنشر في كومنتات:</b> كودماب بيلغي العمولة لو الكود اتنشر في كومنتات حسابات المتجر، والكود '
             'بيبقى مش مفعّل.</li>\n'
             '</ul>')

    p.append('<h2>المتجر ده بيبيع إيه: ايسيفن استور</h2>')
    p.append('<p>ايسيفن استور متجر سعودي، وأغلب اللي في كتالوجه <b>أحذية</b>: أحذية رياضية وكاجوال رجالية ونسائية — أون '
             'كلاود وأسيكس وألو وأير ماكس وكعوب. فيه أقسام تانية على الموقع غير الأحذية، بس مش بنأكد إن فيها منتجات '
             'فعلية؛ اللي تشوفه في المتجر وقتها هو المرجع. الأسعار بالريال، والبيع داخل السعودية.</p>')

    p.append('<h2>رياضي ولا كاجوال: إزاي تختار للاستخدام</h2>')
    p.append('<p>الاختيار بين الاتنين مش ذوق، ده استخدام. الحذاء الرياضي معمول للمشي والحركة الطويلة: نعله أطرى وبيستحمل '
             'الوقوف والخطو، وخامته شبك بتتنفس، وعيبه إنه أقل رسمية مع اللبس المرتب. الحذاء الكاجوال نعله أمسك وأثقل، وخامته '
             'جلد أو صوف، ومناسب للبس اليومي والشغل اللي فيه مشي قليل، وعيبه إنه بيتعب الرجل في المشي الطويل لو نعله مش مريح.</p>')
    p.append('<p>لو هتشتري قطعة واحدة، فكر في أكتر حاجة هتلبسها: مشي كتير يبقى رياضي، وجلوس ومكتب ومشاوير قصيرة يبقى '
             'كاجوال. ولو عندك حذاء رياضي أبيض نضيف وعايز حاجة تلبسها مع بنطلون قماش، الكاجوال بيدي شكل أنضف، والرياضي '
             'الغامق بيدي شكل أهدى من الأبيض في اللبس اليومي.</p>')

    p.append('<h2>عرض المتجر نفسه ٩٪ — وكودنا ١٢٪</h2>')
    p.append('<p>المتجر عنده عرض خاص بيه: <b>٩٪</b> لو اشتريت قطعتين أو أكثر. ده كلام المتجر عن عرضه، مش تجربة منّا. '
             'كودنا بيدي <b>١٢٪</b> على الطلب، وده أعلى من الـ٩٪. بس فيه فرق مهم: عرض المتجر بيشتغل على قطعتين، والكود '
             'بيشتغل على طلب واحد حتى لو فيه قطعة واحدة. ولو عايز تجرب الاتنين، جرّبهم في نفس السلة وشوف الإجمالي مع '
             'مين أقل — مش كل المتاجر بتخلي العرض التلقائي والكود يشتغلوا مع بعض.</p>')

    p.append('<h2>من كتالوج ايسيفن استور: ثلاث قطع</h2>')
    p.append('<p>الصور دي من كتالوج ايسيفن استور نفسه، مش من فيلم من تصميمنا: كل صورة على خلفية بيضا، من غير سعر ومن '
             'غير أي كتابة من عندنا. الوصف بيقول اللي الصورة بتوريه، والاسم اللي في المتجر مكتوب جنبه.</p>')
    p.append(figure('/img/eseven-prod-1.jpg', 'حذاء ماراثون للجري أسود من كتالوج ايسيفن استور',
                    'حذاء ماراثون للجري بخامة شبكية ونعل سميك — من كتالوج المتجر، ومفيش سعر على الصورة. '
                    'المتجر بيسميه «حذاء ماراثون للجري 450 اسود غامق».', True))
    p.append(figure('/img/eseven-prod-2.jpg', 'حذاء جري رمادي بنعل شفاف من كتالوج ايسيفن استور',
                    'حذاء جري بخامة شبكية محبوكة ونعل شفاف — من كتالوج المتجر، ومفيش سعر على الصورة. '
                    'المتجر بيسميه «حذاء الجري ييزي بوست 350 v2».', True))
    p.append(figure('/img/eseven-prod-3.jpg', 'حذاء رياضي بنعل هوائي من كتالوج ايسيفن استور',
                    'حذاء رياضي بنعل هوائي وخامات مختلطة — من كتالوج المتجر، ومفيش سعر على الصورة. '
                    'المتجر بيسميه «حذاء نايك إير ماكس 1».', True))

    p.append('<h2>إمتى الكود مش هيبقى أحسن حاجة في السلة</h2>')
    p.append('<p>بما إن الكود بيستبعد المخفّض، السلة اللي كلها قطع مخفّضة هتطلع بنفس السعر قبل الكود وبعده. قبل ما تفرح '
             'بالنسبة، بص على سطر الخصم في الملخص: لو الخصم صفر أو السطر مش موجود، يبقى مفيش حاجة اتخصمت. وساعات تخفيض '
             'المتجر الموسمي بيدي أكتر من ١٢٪، وساعتها الكود مش أحسن حاجة. القاعدة: جرّب في نفس السلة وسيب اللي الإجمالي '
             'معه أقل.</p>')

    p.append('<h2>إزاي تختار مقاس الحذاء من غير ما تجربه</h2>')
    p.append('<p>الحذاء من أكتر الحاجات اللي بترجع في المتاجر أونلاين، والسبب غالبًا المقاس مش الموديل. قبل ما تضيف أي قطعة للسلة، اعمل حاجة واحدة: حط ورقة على الأرض، وقف عليها وحط كعبك على الحيطة، وعلّم عند أطول صباع، وقيس المسافة بالسنتيمتر. بعدين افتح صفحة المنتج نفسه وشوف جدول المقاسات اللي المتجر منشوره، وقارن الطول بالسنتيمتر مش بالمقاس اللي بتلبسه في ماركة تانية.</p>')
    p.append('<p>سبب إن المقارنة بالسنتيمتر أهم: المقاس الأوروبي والأمريكي والبريطاني بيتحولوا لبعض بشكل مش دقيق، ونفس الرقم في ماركة تانية ممكن يطلع أضيق أو أوسع. كمان خد بالك من حاجتين: قيس رجلك في آخر اليوم (الرجل بتتورم شوية)، وزوّد نص سنتيمتر لو هتلبس شراب تخين في الشتا. ولو بين مقاسين، في الأحذية الرياضية خد الأكبر، وفي الكاجوال اللي بتتفك من قدام خد الأقرب لطول رجلك.</p>')

    p.append('<h2>إزاي تقرا صفحة المنتج قبل ما تضيفها للسلة</h2>')
    p.append('<p>في صفحة الحذاء أربع حاجات أهم من الصور: المقاسات المتاحة فعليًا وقتها، الخامة (شبك ولا جلد ولا صوف)، نوع النعل (رياضي أو كاجوال)، وهل القطعة مقاس رجالي ولا نسائي — لأن نفس الشكل بيتعمل في الاتنين بمقاسات مختلفة. الصور بتتصور بإضاءة ومقاس مش دايمًا زي اللي هيوصلك، والوصف أدق.</p>')
    p.append('<p>ولو الصورة فيها سعر أو كتابة مش من المتجر، متعتمدش عليها. الصور اللي في المقال ده كلها من كتالوج المتجر نفسه، ومفيش سعر على أي واحدة فيها.</p>')

    p.append('<h2>حاجات مش متأكدين منها</h2>')
    p.append('<ul>\n'
             '<li><b>الاستثناءات:</b> مبني على تجربة واحدة وعلى شرط «المخفّض مستثنى» المكتوب في بيانات العرض، مش على '
             'قائمة رسمية من المتجر.</li>\n'
             '<li><b>الشحن:</b> مدة الشحن ورسومه مشوفناهاش في السلة اللي جربناها، فمفيش مدة ولا رسوم مكتوبة عندنا.</li>\n'
             '<li><b>الاسترجاع:</b> شرط المتجر نفسه، ومقدرناش نتأكد منه في التجربة.</li>\n'
             '<li><b>بلاد تانية:</b> مش مجربينها، والحملة على السعودية.</li>\n'
             '<li><b>أكتر من استخدام:</b> جربناه مرة واحدة على سلة واحدة، ومفيش وعد مكتوب.</li>\n'
             '</ul>')

    p.append('<h2>لو الكود ما اشتغلش: خطوة بخطوة</h2>')
    p.append('<p>أول حاجة: اتأكد إنك في السلة أو صفحة الدفع، وإن الخانة اللي بتكتب فيها هي خانة كود الخصم. تاني حاجة: امسح الخانة واكتب <b>CM6X</b> بإيدك بدل النسخ، لأن مسافة في آخر النص بترفض الكود. تالت حاجة: شوف القطعة اللي في سلتك — لو عليها تخفيض، الخصم مش هيظهر عليها وده شرط العرض مش عطل. رابع حاجة: لو سلتك فيها أكتر من قطعة، جرّب تشيل المخفّض وتشوف هل الخصم ظهر على الباقي.</p>')
    p.append('<p>ولو لسه مش شغال بعد الأربع خطوات، ابلغنا من صفحة اتصل بنا بالكود واسم المتجر، ومتبعتلناش بيانات حسابك ولا رقم كارت. واحنا بنراجع مع كودماب.</p>')

    p.append('<h2>الشحن والاسترجاع: من فين تعرفهم</h2>')
    p.append('<p>مدة الشحن ورسومه وسياسة الاسترجاع من مسؤولية المتجر، وبتتغير من فترة لفترة. إحنا مش بنكتب مدة ولا رسوم، لأننا مشوفناهاش في السلة اللي جربناها ومش هنكتب رقم من عندنا. اللي تعمله: افتح صفحة الشحن والاسترجاع في فوتر المتجر قبل ما تأكد الطلب، وشوف تلات حاجات — مدة التوصيل لمدينتك، رسوم الشحن، وهل الاستبدال متاح على الحذاء نفسه ولا مستثنى.</p>')
    p.append('<p>وحاجة تخص الأحذية بالتحديد: الاستبدال غالبًا بشرط إن الحذاء ما اتلبسش بره، فجرّبه في البيت على سجادة الأول. ولو المقاس غلط، متستناش — الاستبدال أسهل لما الكارتونة والمقاس لسه زي ما وصلوا.</p>')

    p.append('<h2>قبل ما تدوس تأكيد الطلب: تشك ليست</h2>')
    p.append('<ul>\n'
             '<li>المقاس متطابق مع جدول صفحة المنتج، مش مع مقاسك في ماركة تانية.</li>\n'
             '<li>الكود <b>CM6X</b> مكتوب صح، من غير مسافات.</li>\n'
             '<li>سطر الخصم ظاهر بقيمة ١٢٪ في ملخص الطلب.</li>\n'
             '<li>القطع المخفّضة في سلتك معروف إنها مستثناة من الكود.</li>\n'
             '<li>عنوان التوصيل ورقم الجوال صح — ده أكتر حاجة بتأخر الطلبات.</li>\n'
             '<li>قريت مدة الشحن وسياسة الاستبدال من صفحة المتجر.</li>\n'
             '<li>صوّرت ملخص الطلب قبل الدفع.</li>\n'
             '</ul>')

    p.append('<h2>أسئلة شائعة عن ايسيفن استور CM6X</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_ar, a_ar))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>الكود</span><b>%s</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
             '<span class="bc-1">انسخ %s وافتح ايسيفن استور</span><span class="bc-2">ضغطة واحدة: نسخ + فتح المتجر</span></button></div>'
             % (CODE, CODE, SITE_STORE, STORE_AR, CODE))

    p.append('<h2>الخلاصة: ايسيفن استور %s</h2>' % CODE)
    p.append('<p>ادخل المتجر من صفحتنا، ضيف اللي عايزه، واكتب <b>CM6X</b> في السلة قبل الدفع. لو سطر الخصم مش ظاهر بقيمة '
             '١٢٪، الكود ما اتطبقش — ولو القطعة مخفّضة، الخصم مش هيظهر عليها أصلًا. الأرقام كلها — الإجمالي قبل وبعد '
             'والسقف — على صفحة المتجر عندنا.</p>')
    p.append('<p><a class="btn" href="%s/%s">صفحة كود ايسيفن استور %s وشروطه</a></p>' % (SITE, SLUG, CODE))
    p.append('<p class="fine">بعض اللينكات على الموقع لينكات تابعة، والسعر اللي بتدفعه مش بيتغيّر.</p>')
    return '\n\n'.join(p)


def body_en():
    p = []
    p.append(video_block(False))

    p.append('<h2>What CM6X does at Eseven Store</h2>')
    p.append('<p>The code takes <b>12%</b> off the order value. In our run it appeared in the order summary before the '
             'payment page and came off in full the first time we entered it, with no second attempt. Tracking on CodeMap '
             'is by the code itself, so there is no special link to enter through: you open the store as usual and type '
             'the code at the cart.</p>')
    p.append('<p>Two things we do not know, and we say so: whether the 12% is calculated before or after shipping, and '
             'whether there is a minimum cart value beyond the minimum discount recorded in the offer data. Both show up '
             'in the order summary before payment, which is the right place to check them.</p>')

    p.append('<h2>Using the code without losing it</h2>')
    p.append('<ol class="steps">\n'
             '<li>Open our Eseven Store page and enter the store from there.</li>\n'
             '<li>Pick what you want and add it to the cart.</li>\n'
             '<li>On the cart or checkout page you will find a discount code field — type <b>CM6X</b> and press apply.</li>\n'
             '<li>Read the order summary: a discount line should name the code and show 12%, and the total should be lower '
             'than it was before.</li>\n'
             '</ol>')
    p.append('<p>If the discount line is missing, do not pay. Clear the field and type the code by hand — a copy often '
             'carries a trailing space, which the store rejects — and check that you are in the cart rather than another '
             'page. If it still does not apply, tell us from the contact page and we check it with CodeMap.</p>')

    p.append('<h2>The terms that actually matter</h2>')
    p.append('<ul>\n'
             '<li><b>Discounted items are excluded:</b> the code works on pieces at their full price. If the piece you want '
             'is already marked down, no discount will show on it — this is the most important condition on this page.</li>\n'
             '<li><b>One use per order:</b> and it does not stack with another code in the same cart.</li>\n'
             '<li><b>Saudi Arabia only:</b> the campaign is registered for Saudi Arabia. Even if the store ships elsewhere, '
             'the discount itself is not guaranteed outside the country.</li>\n'
             '<li><b>Free shipping with the code:</b> that is what the offer data on CodeMap says.</li>\n'
             '<li><b>Minimum and maximum discount:</b> both are published and written on our store page, and we print no '
             'money figures in this article.</li>\n'
             '<li><b>Validity:</b> on the CodeMap dashboard the code runs from 30 December 2026 to 30 December 2027. If the '
             'offer stops earlier, the code comes off this site the same day.</li>\n'
             '<li><b>Not for comments:</b> CodeMap cancels the commission if the code is posted in the store\'s comment '
             'sections, and the code stops working.</li>\n'
             '</ul>')

    p.append('<h2>What the store sells: Eseven Store</h2>')
    p.append('<p>Eseven Store is a Saudi store, and most of its catalogue is <b>shoes</b>: men\'s and women\'s sports and '
             'casual pairs — On Cloud, Asics, Alo, Air Max and heels. The site carries other sections beyond shoes, but we '
             'do not claim they hold live products; what you see in the store at the time is the reference. Prices are in '
             'riyals and it sells inside Saudi Arabia.</p>')

    p.append('<h2>Sports or casual: choosing by use</h2>')
    p.append('<p>The choice between the two is not taste, it is use. A sports shoe is built for walking and long movement: '
             'a softer sole that takes standing and stepping, and a mesh upper that breathes. Its cost is that it is less '
             'formal with a tidy outfit. A casual shoe has a firmer, heavier sole and a leather or wool upper, and suits '
             'everyday wear and a working day with little walking; its cost is that it tires the foot on a long walk if the '
             'sole is not comfortable.</p>')
    p.append('<p>If you are buying one pair, think about what you will wear most: a lot of walking means sports, sitting at a '
             'desk and short errands means casual. And if you already own a clean white trainer and want something to wear '
             'with a tailored trouser, the casual pair looks tidier, while a dark trainer looks quieter than white for '
             'everyday wear.</p>')

    p.append('<h2>The store\'s own 9% offer — and our 12%</h2>')
    p.append('<p>The store runs an offer of its own: <b>9%</b> when you buy two items or more. That is the store speaking '
             'about its own promotion, not a test of ours. Our code gives <b>12%</b> on the order, which is higher. One '
             'difference matters: the store offer needs two items, while the code works on a single order even with one '
             'piece in it. If you want to compare, try both in the same cart and keep the lower total — not every store '
             'lets an automatic promotion and a code work together.</p>')

    p.append('<h2>From the Eseven Store catalogue: three pieces</h2>')
    p.append('<p>These pictures come from the Eseven Store catalogue itself, not from a film we produced: each one on a '
             'white background, with no price and no wording of ours. The caption says what the picture shows, and the '
             'name the store lists it under sits next to it.</p>')
    p.append(figure('/img/eseven-prod-1.jpg', 'A black marathon running shoe from the Eseven Store catalogue',
                    'A marathon running shoe with a mesh upper and a thick sole — from the store catalogue, with no price on '
                    'the picture. The store lists it as "Marathon running shoe 450, dark black".', False))
    p.append(figure('/img/eseven-prod-2.jpg', 'A grey running shoe with a translucent sole from the Eseven Store catalogue',
                    'A running shoe with a knitted mesh upper and a translucent sole — from the store catalogue, with no '
                    'price on the picture. The store lists it as "Yeezy Boost 350 v2 running shoe".', False))
    p.append(figure('/img/eseven-prod-3.jpg', 'A trainer with an air sole from the Eseven Store catalogue',
                    'A trainer with an air sole and mixed materials — from the store catalogue, with no price on the '
                    'picture. The store lists it as "Nike Air Max 1".', False))

    p.append('<h2>When the code is not the best thing in the cart</h2>')
    p.append('<p>Because the code excludes discounted items, a cart made entirely of marked-down pieces comes out at the same '
             'total before and after the code. Before you enjoy the percentage, read the discount line in the summary: if it '
             'is zero or missing, nothing came off. And a seasonal store markdown sometimes beats 12%, in which case the code '
             'is not the best route. The rule: try both in the same cart and keep the lower total.</p>')

    p.append('<h2>Choosing a shoe size without trying it on</h2>')
    p.append('<p>Shoes are one of the most returned categories online, and the cause is usually the size rather than the model. Before '
             'you add anything to the cart, do one thing: put a sheet of paper on the floor, stand on it with your heel against '
             'the wall, mark the tip of your longest toe and measure the distance in centimetres. Then open the product page and '
             'read the size chart the store publishes there, and compare centimetres rather than the size you wear in another brand.</p>')
    p.append('<p>Centimetres matter because EU, US and UK sizes do not convert cleanly, and the same number in another brand can '
             'come out narrower or wider. Two more things: measure late in the day, when the foot is a little fuller, and add '
             'half a centimetre if you wear thick socks in winter. Between two sizes, take the larger one on sports shoes and '
             'the closer one on casual pairs that open at the front.</p>')

    p.append('<h2>Reading a product page before you add to cart</h2>')
    p.append('<p>Four things on a shoe page matter more than the photos: the sizes actually available at the time, the material '
             '(mesh, leather or wool), the sole type (sports or casual), and whether the piece is a men\'s or a women\'s cut — the '
             'same shape is made in both, in different sizing. Photos are shot with lighting and on a fit that will not always '
             'match what arrives; the description is more reliable.</p>')
    p.append('<p>If a picture carries a price or writing that did not come from the store, do not rely on it. Every picture in this '
             'article comes from the store\'s own catalogue, and none of them carries a price.</p>')

    p.append('<h2>What we have not confirmed</h2>')
    p.append('<ul>\n'
             '<li><b>Exclusions:</b> based on one run and on the "discounted items excluded" condition in the offer data, not '
             'on an official list from the store.</li>\n'
             '<li><b>Shipping:</b> we did not see the delivery time or fee in the cart we tested, so we print neither.</li>\n'
             '<li><b>Returns:</b> the store\'s own policy, and we could not confirm it in the test.</li>\n'
             '<li><b>Other countries:</b> not tested, and the campaign is registered for Saudi Arabia.</li>\n'
             '<li><b>More than one use:</b> we used it once on one cart, and no written promise exists.</li>\n'
             '</ul>')

    p.append('<h2>If the code does not work: step by step</h2>')
    p.append('<p>First: check that you are in the cart or checkout and that the field you are typing in is the discount code '
             'field. Second: clear it and type <b>CM6X</b> by hand instead of pasting, because a trailing space gets the code '
             'rejected. Third: look at the piece in your cart — if it is already discounted, no discount will show on it, and '
             'that is the offer condition rather than a fault. Fourth: if the cart holds several pieces, remove the discounted '
             'one and see whether the discount appears on the rest.</p>')
    p.append('<p>If it still does not work after those four steps, tell us from the contact page with the code and the store name, '
             'and do not send us your account details or card number. We check it with CodeMap.</p>')

    p.append('<h2>Shipping and returns: where to read them</h2>')
    p.append('<p>Delivery times, shipping fees and the return policy are the store\'s responsibility and change from season to '
             'season. We print no time and no fee because we did not see them in the cart we tested, and we will not print a '
             'figure of our own. What to do: open the shipping and returns pages in the store footer before you confirm the '
             'order and check three things — the delivery time to your city, the shipping fee, and whether exchange is open on '
             'the exact pair.</p>')
    p.append('<p>One point specific to shoes: exchange usually requires that the pair has not been worn outside, so try them at '
             'home on a carpet first. And do not wait if the size is wrong — an exchange is easier while the box and the sizing '
             'are as they arrived.</p>')

    p.append('<h2>Before you confirm: a short checklist</h2>')
    p.append('<ul>\n'
             '<li>The size matches the product page chart, not a size you know from another brand.</li>\n'
             '<li>The code <b>CM6X</b> is typed correctly, with no spaces.</li>\n'
             '<li>The discount line shows 12% in the order summary.</li>\n'
             '<li>You know that discounted pieces in your cart are excluded from the code.</li>\n'
             '<li>The delivery address and phone number are right — this is the most common cause of delay.</li>\n'
             '<li>You have read the shipping time and the exchange policy on the store page.</li>\n'
             '<li>You have a screenshot of the order summary.</li>\n'
             '</ul>')

    p.append('<h2>Questions about Eseven Store CM6X</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_en, a_en))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>Code</span><b>%s</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
             '<span class="bc-1">Copy %s and open Eseven Store</span><span class="bc-2">One tap: copy + open the store</span></button></div>'
             % (CODE, CODE, SITE_STORE, STORE_EN, CODE))

    p.append('<h2>Bottom line: Eseven Store %s</h2>' % CODE)
    p.append('<p>Enter the store from our page, add what you want, and type <b>CM6X</b> at the cart before you pay. If the '
             'discount line does not show 12%, the code did not apply — and if the piece is already discounted, no discount '
             'will show on it at all. All the figures — the total before and after, and the cap — are on our store page.</p>')
    p.append('<p><a class="btn" href="%s/en/%s">Eseven Store %s code page and terms</a></p>' % (SITE, SLUG, CODE))
    p.append('<p class="fine">Some links on this site are affiliate links, and the price you pay does not change.</p>')
    return '\n\n'.join(p)


def main():
    for ar in (True, False):
        prefix, suffix = prefix_suffix(ar)
        head = build_head(prefix, ar)
        mid = ('<article class="art-main">\n' + hero(ar) + '\n<div class="wrap narrow article-body">\n\n'
               + (body_ar() if ar else body_en()) + '\n\n</div>\n</article>\n'
               '<!-- site-articles:start -->\n\n<!-- site-articles:end -->\n')
        out = head + '\n' + mid + suffix
        rel = ('articles/%s.html' % SLUG) if ar else ('en/articles/%s.html' % SLUG)
        io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(out)
        words = len(re.sub(r'<[^>]+>', ' ', out).split())
        print('wrote', rel, len(out), 'words~', words)


if __name__ == '__main__':
    main()
