#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقال نون مصر بعد سحب كود 34MN8 — عربي وإنجليزي."""
import io
import json
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
TODAY = '2026-12-31'
SLUG = 'noon-egypt'
STORE_AR = 'نون مصر'
STORE_EN = 'noon Egypt'
SITE_STORE = 'https://www.noon.com/egypt-ar/'
LINK_AR = 'https://s.noon.com/Rp17jX5QPbA'
LINK_EN = 'https://s.noon.com/pyX65lPTPWs'
POSTER_AR = '/img/noon-egypt-1.jpg'
POSTER_EN = '/img/noon-egypt-1.jpg'

H1_AR = 'كود نون مصر 34MN8 وقف: إيه اللي حصل، وإزاي تتأكد من أي كود قبل ما تدفع'
H1_EN = 'noon Egypt code 34MN8 is retired: what happened and how to check any code before you pay'
TITLE_AR = 'كود نون مصر 34MN8 وقف — إيه البديل | الكود الصح'
TITLE_EN = 'noon Egypt code 34MN8 retired: what now'
DESC_AR = ('كود نون مصر 34MN8 اتشال ٣١ ديسمبر ٢٠٢٦ وبقى مش شغال. المقال بيقول إيه اللي حصل، وإزاي تشتري من نون '
           'من غيره، وإزاي تتأكد من أي كود قبل الدفع.')
DESC_EN = ('noon Egypt code 34MN8 was retired on 31 December 2026 and no longer works. What happened, how to shop '
           'noon without it, and how to check any code before you pay.')

FAQ = [
    ('كود 34MN8 لسه شغال؟',
     'Does 34MN8 still work?',
     'لأ. الكود وقف عن الشغل، وشلناه من الموقع في ٣١ ديسمبر ٢٠٢٦ ومبقى بيعمل خصم. شلناه من الصفحة والمقال في نفس اليوم.',
     'No. The code stopped working, and we took it off the site on 31 December 2026; it no longer discounts. We removed it from the page and the article the same day.'),
    ('فيه كود بديل لنون مصر؟',
     'Is there a replacement code for noon Egypt?',
     'مفيش كود عندنا دلوقتي. لما يبقى فيه كود متحقق في سلة مصرية حقيقية، هنكتبه على صفحة نون مصر في نفس اليوم.',
     'We have no code right now. When a code is checked in a real Egyptian cart, it goes on the noon Egypt page the same day.'),
    ('أشتري من نون إزاي من غير كود؟',
     'How do I shop noon without a code?',
     'عادي: بتدخل نون من اللينك، بتختار المنتج، وبتدفع على نون. الكود مش شرط للشراء، هو بس خصم إضافي لما يكون موجود.',
     'Normally: you open noon from the link, pick the product, and pay at noon. A code is not required to buy; it is only an extra discount when one exists.'),
    ('إزاي أتأكد إن كود شغال قبل ما أدفع؟',
     'How do I check a code works before paying?',
     'حط الكود في السلة أو صفحة الدفع، وبص على سطر الخصم: لو ظهر برقم يبقى شغال. لو مفيش سطر خصم، الكود مش شغال — ومتكمّلش الدفع على أمل إنه يشتغل بعدين.',
     'Enter the code in the cart or at checkout and look at the discount line: if it appears with a figure, the code works. If there is no discount line, it does not — and do not pay hoping it will apply later.'),
]


def hero(ar):
    if ar:
        lead = ('كود <b>34MN8</b> اللي كنا بنعرضه على نون مصر <b>وقف عن الشغل</b> — وشلناه من الموقع في ٣١ ديسمبر ٢٠٢٦. المقال ده '
                'بيقول إيه اللي حصل بالظبط، وإزاي تشتري من نون من غيره، وإزاي تتأكد من أي كود بنفسك قبل ما تدفع.')
        return ('<section class="phero small"><div class="wrap narrow">\n'
                '  <p class="crumbs"><a href="%s">الرئيسية</a> &larr; <a href="%s/articles">المقالات</a> &larr; %s</p>\n'
                '  <div class="phero-head"><h1>%s</h1></div>\n'
                '  <p class="meta-row"><span>نُشر: <time datetime="%s">٢٠٢٦-١٢-٣١</time></span>\n'
                '    <span>آخر تحديث: <time datetime="%s">٢٠٢٦-١٢-٣١</time></span>\n'
                '    <span>الحالة: <b>الكود وقف</b></span></p>\n'
                '  <p class="lead">%s</p>\n'
                '  <div class="hero-actions"><a class="btn" href="%s/%s">صفحة نون مصر</a>\n'
                '    <a class="btn btn-ghost" href="%s/articles">كل المقالات</a></div>\n'
                '</div></section>'
                % (SITE, SITE, STORE_AR, H1_AR, TODAY, TODAY, lead, SITE, SLUG, SITE))
    lead = ('The <b>34MN8</b> code we listed for noon Egypt has <b>stopped working</b> — and we took it off the site on '
            '31 December 2026. This article says what happened, how to shop noon without it, and how to check any code '
            'yourself before you pay.')
    return ('<section class="phero"><div class="wrap narrow">\n'
            '  <p class="crumbs"><a href="%s/en/">Home</a> &larr; <a href="%s/en/articles">Articles</a> &larr; %s</p>\n'
            '  <div class="phero-head"><h1>%s</h1></div>\n'
            '  <p class="meta-row"><span>Published: <time datetime="%s">2026-12-31</time></span>\n'
            '    <span>Last updated: <time datetime="%s">2026-12-31</time></span>\n'
            '    <span>Status: <b>code retired</b></span></p>\n'
            '  <p class="lead">%s</p>\n'
            '  <div class="hero-actions"><a class="btn" href="%s/en/%s">noon Egypt page</a>\n'
            '    <a class="btn btn-ghost" href="%s/en/articles">All articles</a></div>\n'
            '</div></section>'
            % (SITE, SITE, STORE_EN, H1_EN, TODAY, TODAY, lead, SITE, SLUG, SITE))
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
        lang_label = '<span class="ls-tgt" lang="en">English</span>'
    else:
        lang_label = '<span class="ls-tgt" lang="ar">عربي</span>'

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


def build_head(prefix, ar):
    s = prefix
    url = '%s/articles/%s' % (SITE, SLUG) if ar else '%s/en/articles/%s' % (SITE, SLUG)
    alt = '%s/en/articles/%s' % (SITE, SLUG) if ar else '%s/articles/%s' % (SITE, SLUG)
    h1 = H1_AR if ar else H1_EN
    desc = DESC_AR if ar else DESC_EN
    title = TITLE_AR if ar else TITLE_EN
    img = SITE + (POSTER_AR if ar else POSTER_EN)
    if ar:
        lang_label = '<span class="ls-tgt" lang="en">English</span>'
    else:
        lang_label = '<span class="ls-tgt" lang="ar">عربي</span>'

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






def body_ar():
    p = []
    p.append('<h2>إيه اللي حصل بالظبط</h2>')
    p.append('<p>كنا بنعرض كود <b>34MN8</b> على صفحة نون مصر، وكان متحقق في سلات مصرية حقيقية: ١٠٪ للعميل الجديد '
             'بسقف ٥٠٫٠٠ ج.م، و٥٪ للعميل الراجع بسقف ٢٥٫٠٠ ج.م. الكود كان مسجّل على حسابنا عند الشبكة اللي بتديره.</p>')
    p.append('<p>في ٣١ ديسمبر ٢٠٢٦ الكود وقف عن الشغل، وشلناه من الموقع في نفس اليوم. معنى ده إن الكود بقى <b>مش بيعمل خصم</b>: لو كتبته في '
             'السلة، مفيش سطر خصم هيظهر. مش عطل مؤقت ولا مشكلة في حسابك — الكود نفسه مبقى مفعّل.</p>')
    p.append('<p>القرار عندنا بسيط ومكتوب في القواعد: <b>مفيش صفحة تفضل تعرض كود مش شغال</b>. شلنا الكود من صفحة نون '
             'مصر ومن المقال في نفس اليوم، والصفحة بقت دليل شراء من نون بلينك مباشر. مفيش صفحة اتشالت — الصفحة موجودة، '
             'بس مفيش عليها كود.</p>')

    p.append('<h2>يعني مش هتقدر تشتري من نون؟</h2>')
    p.append('<p>لأ، الشراء عادي جدًا. الكود مش شرط للشراء، هو بس خصم إضافي لما يكون موجود. بتدخل نون من اللينك، بتختار '
             'المنتج، وبتدفع على نون — نفس الخطوات بالحرف من غير خانة الكود.</p>')
    p.append('<p>اللي بيتغيّر إنك مش هتاخد الخصم الإضافي ده. ولو نون عنده عرض تلقائي في السلة (زي خصم على فئة معينة أو '
             'شحن مجاني فوق مبلغ)، العرض ده بيفضل شغال لأنه من نون نفسه ومش مرتبط بكود.</p>')

    p.append('<h2>إزاي تتأكد إن أي كود شغال قبل ما تدفع</h2>')
    p.append('<p>دي أهم حاجة في المقال. الطريقة واحدة على أي متجر تقريبًا:</p>')
    p.append('<ol class="steps">\n'
             '<li><b>حط المنتج في السلة الأول</b>، لأن بعض المتاجر مش بتقبل الكود على سلة فاضية أو على صفحة المنتج.</li>\n'
             '<li><b>وصل لصفحة السلة أو الدفع</b>، واكتب الكود في خانته بالحرف من غير مسافة في الآخر.</li>\n'
             '<li><b>بص على سطر الخصم</b> في ملخص الطلب. لو ظهر برقم، الكود شغال. لو مفيش سطر خصم، الكود مش شغال — حتى لو '
             'المتجر قبل الكود من غير رسالة خطأ.</li>\n'
             '<li><b>قارن الإجمالي</b> قبل الكود وبعده. لو الإجمالي ما اتغيّرش، يبقى مفيش خصم فعلًا.</li>\n'
             '<li><b>لو الكود بيستبدل عرض المتجر</b>، جرّب من غيره وشوف الإجمالي: ساعات الكود بيشيل عرض أقوى منه.</li>\n'
             '</ol>')
    p.append('<p>وفي حالة نون تحديدًا، الكود نوعه مختلف: نون كاش باك مش خصم فوري على السلة. يعني حتى لو الكود شغال، '
             'مش هتلاقي سطر خصم في الملخص — الكاش باك بيرجع لك بعد الشراء حسب شروط البرنامج. ده كان مكتوب على الصفحة '
             'من الأول، وعشان كده الكود ماكانش بيتقاس بسلة زي باقي الأكواد.</p>')

    p.append('<h2>ليه الأكواد بتتشال أصلًا</h2>')
    p.append('<p>الأكواد مش ملكنا: بتيجي من الشبكة، والشبكة بتشيلها لأسباب كتير — انتهاء حملة، تغيير في شروط المتجر، '
             'أو إن المتجر قرر إنه مش عايز كود على فئة معينة. لما ده يحصل، الكود بيفضل مكتوب على مواقع كتير كأنه شغال، '
             'والعميل بيضيع وقته في سلة بلا فايدة.</p>')
    p.append('<p>عشان كده عندنا قاعدة إن أي كود بيتقارن في سلة حقيقية قبل ما يتنشر، وبيتشال في نفس اليوم اللي بيتوقف '
             'فيه. ده بيخلي الصفحات أقل عددًا، بس اللي فيها بيشتغل فعلًا.</p>')

    p.append('<h2>البدائل اللي بتوفر فعلًا على نون</h2>')
    p.append('<p>من غير كود، فيه حاجات بتوفر في نون بشكل تلقائي: العروض الموسمية اللي نون بينزلها على أقسام كاملة، '
             'والخصم التلقائي على السلة لما يكون فيه، والشحن المجاني فوق مبلغ معين، وكوبونات البنوك لو بتدفع ببطاقة '
             'عندها عرض. دي كلها حاجات مالكهاش علاقة بينا — بتلاقيها على نون نفسه وفي تطبيق البنك.</p>')
    p.append('<p>وأهم من كل ده: <b>قارن سعر المنتج قبل العرض وبعده</b>. فيه عروض بترفع السعر الأصلي قبل ما تحط خصم، '
             'فالنتيجة إنك بتدفع نفس السعر أو أكتر. القاعدة: الإجمالي اللي بتدفعه هو الحكم، مش النسبة المكتوبة.</p>')

    p.append('<h2>لو انت في مصر وبتشتري من نون لأول مرة</h2>')
    p.append('<p>حاجتين بيفرقوا في التجربة: <b>البائع</b> — نون نفسه ولا بائع تالت؟ البائع التالت بيغيّر مدة الشحن '
             'وسياسة الاسترجاع. و<b>العنوان</b> — اكتبه بالتفصيل مع رقم موبايل شغال، لأن أغلب تأخيرات التوصيل سببها '
             'العنوان مش المتجر.</p>')
    p.append('<p>ولو المنتج غالي، بص على سياسة الاسترجاع قبل الدفع: فيه أصناف مستثناة من الاسترجاع (مستحضرات تجميل، '
             'ملابس داخلية، أجهزة مفتوحة). ومعرفة الاستثناءات قبل الدفع بتوفر مشكلة بعديه.</p>')

    p.append('<h2>الدفع والشحن والفاتورة على نون</h2>')
    p.append('<p>الدفع على نون بيتم بأكتر من طريقة: بطاقة، أو دفع عند الاستلام في بعض المناطق، أو محفظة إلكترونية. '
             'الطريقة المتاحة بتظهر لك في صفحة الدفع حسب المدينة والمنتج والبائع، ومش كل الطرق متاحة لكل طلب. لو طريقة '
             'معينة مش ظاهرة، معناها إنها مش متاحة للطلب ده مش إن الموقع واقف.</p>')
    p.append('<p>الشحن بيتحدد حسب البائع والمدينة: نون نفسه بيشحن أسرع من بائع تالت في الغالب، وبعض المنتجات بتاخد '
             'أيام أكتر لأنها بتتجهز من مستودع تاني. المدة المتوقعة بتظهر قبل الدفع، ولو مش ظاهرة اسأل خدمة العملاء قبل '
             'ما تدفع.</p>')
    p.append('<p>والفاتورة: نون بيبعت فاتورة إلكترونية على بريدك بعد الشراء. احتفظ بيها لو هترجع منتج، لأنها بتسهل '
             'العملية وبتبقى مطلوبة في حالات كتير. ولو بتشتري باسم شركة، اتأكد إنك محتاج فاتورة ضريبية واختار الطريقة '
             'الصح قبل الدفع.</p>')

    p.append('<h2>إزاي بنختار الأكواد اللي بننشرها</h2>')
    p.append('<p>بناخد الكود من الشبكة، وبنشوفه على صفحة البرنامج عندنا، وبعدين بنحاول نجرّبه في سلة حقيقية. لو الكود '
             'بيخصم فعلًا، بنكتبه مع النسبة والسقف والشرط. ولو مش ظاهر في السلة، بنكتب ده صريح بدل ما نخترع رقم.</p>')
    p.append('<p>وبعد النشر، بنراجع الأكواد بشكل دوري. الكود اللي بيتوقف بيتشال في نفس اليوم، والكود اللي بيغيّر شروطه '
             'بيتحدّث. ده مش مثالية — ده الفرق بين صفحة بتوفر فلوس فعلًا وصفحة بتضيع وقت.</p>')

    p.append('<h2>أسئلة بتتكرر</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_ar, a_ar))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>المتجر</span><b>نون مصر</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
             '<span class="bc-1">افتح نون مصر</span><span class="bc-2">بيفتح المتجر في تبويب جديد — من غير كود</span></button></div>'
             % (LINK_AR, STORE_AR))

    p.append('<h2>الخلاصة</h2>')
    p.append('<p>34MN8 وقف، ومفيش كود بديل عندنا دلوقتي. الشراء من نون عادي من غيره، واللي بيفرق فعلًا إنك تراجع '
             'الإجمالي في صفحة الدفع قبل ما تدفع، وتتأكد من البائع وسياسة الاسترجاع. ولو رجع كود لنون مصر واتأكد في سلة '
             'حقيقية، هنكتبه على صفحة نون مصر في نفس اليوم.</p>')
    p.append('<p><a class="btn" href="%s/%s">صفحة نون مصر</a></p>' % (SITE, SLUG))
    p.append('<p class="fine">بعض اللينكات على الموقع دي لينكات تابعة، والسعر اللي بتدفعه ما بيتغيّرش.</p>')
    return '\n\n'.join(p)


def body_en():
    p = []
    p.append('<h2>What actually happened</h2>')
    p.append('<p>We listed the <b>34MN8</b> code on the noon Egypt page, and it had been checked in real Egyptian carts: '
             '10% for a new customer capped at 50.00 EGP, and 5% for a returning one capped at 25.00 EGP. The code was '
             'registered on our account with the network that runs it.</p>')
    p.append('<p>On 31 December 2026 the code stopped working, and we took it off the site the same day. That means the code no longer '
             '<b>discounts anything</b>: type it in a cart and no discount line appears. It is not a temporary fault and '
             'not a problem with your account — the code itself is no longer active.</p>')
    p.append('<p>Our rule here is simple and written down: <b>no page keeps showing a code that does not work</b>. We '
             'removed it from the noon Egypt page and from this article the same day, and the page became a guide to '
             'shopping noon through a direct link. No page was deleted — the page is there, it just carries no code.</p>')

    p.append('<h2>So can you still buy from noon?</h2>')
    p.append('<p>Of course. A code is not required to buy; it is only an extra discount when one exists. You open noon '
             'from the link, pick the product, and pay at noon — the same steps without a code field.</p>')
    p.append('<p>What changes is that you do not get that extra discount. And if noon is running an automatic cart offer '
             '(a category discount, free delivery above a threshold), that still applies, because it comes from noon and '
             'is not tied to a code.</p>')

    p.append('<h2>How to check any code works before you pay</h2>')
    p.append('<p>This is the important part. The method is the same on almost any store:</p>')
    p.append('<ol class="steps">\n'
             '<li><b>Put the product in the cart first</b>, because some stores do not accept a code on an empty cart or from the product page.</li>\n'
             '<li><b>Go to the cart or checkout</b> and type the code exactly, with no trailing space.</li>\n'
             '<li><b>Look at the discount line</b> in the order summary. If it appears with a figure, the code works. If there is no discount line, it does not — even if the store accepted the code without an error.</li>\n'
             '<li><b>Compare the total</b> before and after. If the total has not moved, nothing was discounted.</li>\n'
             '<li><b>If the code replaces the store offer</b>, try without it and read the total: sometimes a code removes a stronger store discount.</li>\n'
             '</ol>')
    p.append('<p>With noon specifically the code is a different type: it is cashback, not an instant cart discount. So '
             'even while it was active there was no discount line in the summary — the cashback came back after the '
             'purchase under the programme terms. That was written on the page from the start, and it is why the code was '
             'never measured in a cart like the others.</p>')

    p.append('<h2>Why codes get pulled at all</h2>')
    p.append('<p>The codes are not ours: they come from the network, and the network retires them for many reasons — a '
             'campaign ending, a change in the store terms, or the store deciding it does not want a code on a category. '
             'When that happens the code stays written on plenty of sites as if it still worked, and the customer wastes '
             'time on a cart that goes nowhere.</p>')
    p.append('<p>That is why our rule is that every code is compared in a real cart before it goes up, and comes off the '
             'same day it stops. It leaves us with fewer pages, but the ones we have actually work.</p>')

    p.append('<h2>What actually saves money at noon without a code</h2>')
    p.append('<p>Without a code, several things discount at noon on their own: seasonal offers across whole categories, '
             'an automatic cart discount when one is running, free delivery above a set amount, and bank card offers if '
             'you pay with an eligible card. None of those are ours — you find them on noon itself and in your bank app.</p>')
    p.append('<p>And more important than any of it: <b>compare the product price before and after the offer</b>. Some '
             'offers lift the original price before applying a discount, so you end up paying the same or more. The rule: '
             'the total you pay is the judge, not the percentage on the banner.</p>')

    p.append('<h2>First time buying from noon in Egypt</h2>')
    p.append('<p>Two things decide the experience: <b>the seller</b> — noon itself or a third party? A third-party seller '
             'changes delivery time and the return policy. And <b>the address</b> — write it in full with a working mobile '
             'number, because most delivery delays come from the address rather than the store.</p>')
    p.append('<p>For an expensive item, read the return policy before paying: some categories are excluded from returns '
             '(cosmetics, underwear, opened electronics). Knowing the exclusions before you pay saves a problem after.</p>')

    p.append('<h2>Paying, delivery and invoices at noon</h2>')
    p.append('<p>Payment at noon runs through more than one method: card, cash on delivery in some areas, or an '
             'e-wallet. What is available shows at checkout depending on your city, the product and the seller, and not '
             'every method is offered on every order. If a method is missing, it is not available for that order rather '
             'than the site being down.</p>')
    p.append('<p>Delivery depends on the seller and the city: noon itself usually ships faster than a third-party seller, '
             'and some items take longer because they are prepared from another warehouse. The expected window appears '
             'before payment; if it does not, ask support before paying.</p>')
    p.append('<p>On invoices: noon sends an electronic invoice to your email after the purchase. Keep it if you may '
             'return something, because it makes the process easier and is often required. Buying for a company? Check '
             'whether you need a tax invoice and pick the right option before paying.</p>')

    p.append('<h2>How we choose the codes we publish</h2>')
    p.append('<p>We take the code from the network, see it on our programme page, and then try it in a real cart. If it '
             'actually discounts, we publish it with the percentage, the cap and the condition. If it does not show in '
             'the cart, we say so plainly instead of inventing a figure.</p>')
    p.append('<p>After publishing we review codes regularly. A code that stops comes off the same day, and a code whose '
             'terms change gets updated. That is not perfectionism — it is the difference between a page that saves money '
             'and a page that wastes time.</p>')

    p.append('<h2>Questions about the retired code</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_en, a_en))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>Store</span><b>noon Egypt</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
             '<span class="bc-1">Open noon Egypt</span><span class="bc-2">Opens the store in a new tab — no code</span></button></div>'
             % (LINK_EN, STORE_EN))

    p.append('<h2>The short version</h2>')
    p.append('<p>34MN8 is retired and we have no replacement code right now. Shopping noon works without one, and what '
             'really matters is that you read the total at checkout before paying and check the seller and the return '
             'policy. If a code for noon Egypt comes back and is checked in a real cart, it goes on the noon Egypt page '
             'the same day.</p>')
    p.append('<p><a class="btn" href="%s/en/%s">noon Egypt page</a></p>' % (SITE, SLUG))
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
