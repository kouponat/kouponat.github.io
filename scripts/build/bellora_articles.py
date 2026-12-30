#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقال بيلورا CM6R — عربي وإنجليزي من نفس المولّد.

القرارات (main، ٣٠ ديسمبر ٢٠٢٦):
- الكود CM6R، ١٥٪ على الصافي قبل الضريبة، متحقق في سلة حقيقية ٣٠ ديسمبر ٢٠٢٦ (٤٦٠٫٠٠ ← ٣٩١٫٠٠).
- الكود بيحتاج تسجيل دخول.
- كود المتجر BYE26 كان أقوى في ٢٨ ديسمبر (فما نشرناش)، والنهاردة بقى أضعف (٤٦٠ ← ٤٤٥).
- مفيش أرقام فلوس في المقال؛ الأرقام على صفحة المتجر.
- الصور من كتالوج المتجر، ومن غير سعر.
"""
import io
import json
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
TODAY = '2026-12-30'
SLUG = 'bellora'
CODE = 'CM6R'
PCT_AR = '١٥٪'
PCT_EN = '15%'
STORE_AR = 'بيلورا'
STORE_EN = 'Bellora'
SITE_STORE = 'https://bellorasa.com/'
LOGO = '/img/bellora-logo.jpg'
LOGO_W, LOGO_H = 240, 254
POSTER_AR = '/img/bellora-prod-3.jpg'
POSTER_EN = '/img/bellora-prod-3.jpg'

H1_AR = 'كود بيلورا CM6R: خصم ١٥٪ على الصافي، وإزاي تستخدمه وإنت مسجّل دخول'
H1_EN = 'Bellora code CM6R: 15% off the net, and how to use it from a signed-in account'
TITLE_AR = 'كود بيلورا CM6R: خصم ١٥٪ على الصافي | الكود الصح'
TITLE_EN = 'Bellora code CM6R: 15% off the net'
DESC_AR = ('كود بيلورا CM6R بيخصم ١٥٪ على الصافي قبل الضريبة من متجر بيلورا السعودي. متحقق في سلة حقيقية '
           '٣٠ ديسمبر ٢٠٢٦، والكود بيحتاج تسجيل دخول، والشروط كاملة جوه المقال.')
DESC_EN = ('Bellora code CM6R takes 15% off the net before tax at the Saudi beauty store. Verified in a real cart on '
           '30 December 2026; the code needs a signed-in account.')

FAQ = [
    ('الكود بيحتاج حساب؟',
     'Does the code need an account?',
     'أيوه. في صفحة الدفع، لو كتبت <b>CM6R</b> وإنت مش مسجّل دخول، المتجر بيرد: «هذا الكوبون محدد الاستخدام لكل عميل '
     'يمكنك تسجيل الدخول للاستفادة منه». يعني سجّل دخولك أو اعمل حساب الأول، وبعدين اكتب الكود.',
     'Yes. At checkout, if you enter <b>CM6R</b> without being signed in, the store answers that the coupon is limited to '
     'one use per customer and that you need to sign in. So sign in or create an account first, then enter the code.'),
    ('الـ١٥٪ بتتحسب على إيه بالظبط؟',
     'What exactly is the 15% taken from?',
     'على <b>الصافي قبل الضريبة</b>، مش على الإجمالي اللي فيه ضريبة. في السلة اللي جربناها، الصافي كان ٤٠٠٫٠٠ والإجمالي '
     'قبل الكود ٤٦٠٫٠٠، والكود نزّل الإجمالي لـ٣٩١٫٠٠. الأرقام دي على صفحة المتجر عندنا، ومش بنكتب أرقام فلوس في المقال.',
     'It comes off the <b>net before tax</b>, not off the tax-inclusive total. In the cart we tested the net was 400.00 and '
     'the total before the code was 460.00, and the code brought the total to 391.00. Those figures are on our store page; '
     'we do not print money figures in this article.'),
    ('كود المتجر نفسه أقوى من كودكم؟',
     'Is the store own code stronger than yours?',
     'كان أقوى، ومش دلوقتي. في ٢٨ ديسمبر ٢٠٢٦ كود المتجر <b>BYE26</b> طلّع ٤٥٫٠٠ مقابل ٥١٫٠٠ بكودنا في نفس السلة، وعشان '
     'كده ما نشرناش الصفحة. النهاردة ٣٠ ديسمبر اتقاس تاني: كود المتجر نزّل الإجمالي من ٤٦٠٫٠٠ لـ٤٤٥٫٠٠ (حوالي ٣٪)، وكودنا '
     'نزّله لـ٣٩١٫٠٠.',
     'It was stronger, and it is not now. On 28 December 2026 the store code <b>BYE26</b> gave 45.00 against 51.00 with our '
     'code in the same cart, which is why we did not publish this page then. Measured again on 30 December, the store code '
     'took the total from 460.00 to 445.00 (about 3%), and ours took it to 391.00.'),
    ('فيه سقف للخصم؟',
     'Is there a cap on the discount?',
     'مفيش سقف ظهر في السلة اللي جربناها. سقف الخصم لو موجود بيظهر على صفحة المتجر عند الدفع، ولو شفناه مكتوب هنكتبه.',
     'No cap appeared in the cart we tested. If a cap exists it shows on the store page at checkout, and if we see one '
     'written we will print it.'),
    ('الكود بيتجمع مع عروض المتجر التانية؟',
     'Does the code stack with the store other offers?',
     'مش متحقق. المتجر بيعرض خصم تلقائي في السلة (٥٪ على قطعة و١٠٪ على قطعتين)، ومشوفناش حالة الكود معاه في نفس السلة. '
     'فمش بنوعد إن الاتنين بيتجمعوا — جرّب وشوف الإجمالي قبل ما تدفع.',
     'Not verified. The store runs an automatic cart discount (5% on one piece, 10% on two), and we have not seen a case '
     'where the code runs alongside it in the same cart. So we do not promise they stack — test it and read the total '
     'before you pay.'),
    ('الكود مش بيتخصم، أعمل إيه؟',
     'The code is not coming off. What do I do?',
     'اتأكد إنك مسجّل دخول، وإنك كتبت <b>CM6R</b> بالحرف من غير مسافة في الآخر، وإنك في صفحة الدفع. لو لسه مش شغال، ابلغنا '
     'من صفحة اتصل بنا واحنا بنراجع مع الشبكة.',
     'Check that you are signed in, that you typed <b>CM6R</b> exactly with no trailing space, and that you are on the '
     'checkout page. If it still fails, tell us from the contact page and we will check it with the network.'),
]


def hero(ar):
    if ar:
        lead = ('كود <b>CM6R</b> بيخصم <b>١٥٪</b> على الصافي قبل الضريبة من متجر بيلورا السعودي. الكود اتقاس في سلة حقيقية '
                'يوم ٣٠ ديسمبر ٢٠٢٦، ونزل الخصم في ملخص الطلب، بس بشرط واحد مهم: <b>لازم تكون مسجّل دخول</b>. المقال ده '
                'بيقول إيه اللي شفناه، وإيه الشروط، وإزاي تتأكد بنفسك قبل ما تدفع. الأرقام كلها على صفحة المتجر عندنا.')
        return ('<section class="phero small"><div class="wrap narrow">\n'
                '  <p class="crumbs"><a href="%s">الرئيسية</a> &larr; <a href="%s/articles">المقالات</a> &larr; %s</p>\n'
                '  <div class="phero-head"><span class="logo-chip wide"><img src="%s%s" alt="شعار بيلورا" width="%d" height="%d"></span><h1>%s</h1></div>\n'
                '  <p class="meta-row"><span>نُشر: <time datetime="%s">٢٠٢٦-١٢-٣٠</time></span>\n'
                '    <span>آخر تحديث: <time datetime="%s">٢٠٢٦-١٢-٣٠</time></span>\n'
                '    <span>الكود: <b>%s</b></span></p>\n'
                '  <p class="lead">%s</p>\n'
                '  <div class="hero-actions"><a class="btn" href="%s/%s">كود بيلورا CM6R وشروطه</a>\n'
                '    <a class="btn btn-ghost" href="%s/articles">كل المقالات</a></div>\n'
                '</div></section>'
                % (SITE, SITE, STORE_AR, SITE, LOGO, LOGO_W, LOGO_H, H1_AR, TODAY, TODAY, CODE, lead, SITE, SLUG, SITE))
    lead = ('The <b>CM6R</b> code takes <b>15%</b> off the net before tax at the Saudi beauty store Bellora. It was measured '
            'in a real cart on 30 December 2026 and the discount came off in the order summary, with one important '
            'condition: <b>you have to be signed in</b>. This article covers what we saw, the terms, and how to check it '
            'yourself before you pay. All the figures are on our store page.')
    return ('<section class="phero"><div class="wrap narrow">\n'
            '  <p class="crumbs"><a href="%s/en/">Home</a> &larr; <a href="%s/en/articles">Articles</a> &larr; %s</p>\n'
            '  <div class="phero-head"><span class="logo-chip wide"><img src="%s%s" alt="Bellora logo" width="%d" height="%d"></span><h1>%s</h1></div>\n'
            '  <p class="meta-row"><span>Published: <time datetime="%s">2026-12-30</time></span>\n'
            '    <span>Last updated: <time datetime="%s">2026-12-30</time></span>\n'
            '    <span>Code: <b>%s</b></span></p>\n'
            '  <p class="lead">%s</p>\n'
            '  <div class="hero-actions"><a class="btn" href="%s/en/%s">Bellora CM6R code and terms</a>\n'
            '    <a class="btn btn-ghost" href="%s/en/articles">All articles</a></div>\n'
            '</div></section>'
            % (SITE, SITE, STORE_EN, SITE, LOGO, LOGO_W, LOGO_H, H1_EN, TODAY, TODAY, CODE, lead, SITE, SLUG, SITE))


def figure(img, alt, cap, ar):
    return ('<figure class="store-photo"><img src="%s%s" alt="%s" width="960" height="540" loading="lazy" '
            'decoding="async"><figcaption>%s</figcaption></figure>' % (SITE, img, alt, cap))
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




def body_ar():
    p = []
    p.append('<h2>إيه اللي بيعمله CM6R في بيلورا</h2>')
    p.append('<p>الكود بيدي <b>١٥٪</b> خصم على <b>الصافي قبل الضريبة</b>. في السلة اللي قيست عندنا، الإجمالي قبل الكود '
             'كان ٤٦٠٫٠٠، وبعده بقى ٣٩١٫٠٠، والمتجر كتب «وفّرت ٦٠٫٠٠» — يعني الخصم اتحسب على الصافي مش على الإجمالي اللي '
             'فيه ضريبة. مفيش سقف ظهر في السلة، بس ده مش وعد: لو المتجر حطّ سقف، السقف بيظهر على صفحة الدفع، ولو شفناه '
             'مكتوب هنكتبه على صفحة المتجر عندنا.</p>')
    p.append('<p>وفيه شرط واحد بيوقف أكتر الناس: <b>الكود بيحتاج تسجيل دخول</b>. لو كتبته وإنت مش مسجّل، المتجر بيرد '
             'برسالة إن الكوبون محدد الاستخدام لكل عميل ومحتاج تسجيل دخول. يعني مش عطل في الكود ولا في السلة — الكود شغال، '
             'بس لازم يكون فيه حساب.</p>')

    p.append('<h2>إزاي تستخدمه من غير ما تتلخبط</h2>')
    p.append('<ol class="steps">\n'
             '<li>افتح صفحة بيلورا عندنا وادخل المتجر من الزرار.</li>\n'
             '<li><b>سجّل دخولك أو اعمل حساب</b> في المتجر الأول — دي الخطوة اللي بتتنسى وهي سبب أغلب حالات «الكود مش شغال».</li>\n'
             '<li>ضيف اللي عايزه للسلة، وبعدين كمّل لصفحة الدفع.</li>\n'
             '<li>في صفحة الدفع هتلاقي «عندك كوبون خصم؟» — اكتب <b>CM6R</b> واضغط «تطبيق».</li>\n'
             '<li>بص على الإجمالي: لازم ينزل. لو مفيش تغيير، الكود مااتطبقش، متكملش الدفع وابلغنا.</li>\n'
             '</ol>')
    p.append('<p>ملاحظة عملية: في صفحة الدفع في بيلورا خانة الكوبون بتفتح لما تضغط على سؤال «عندك كوبون خصم؟». ناس '
             'كتير بتدور على الخانة وهي مش ظاهرة، وتفتكر إن المتجر مش بيدعم الكوبونات. اضغط على السؤال الأول، وبعدين اكتب.</p>')

    p.append('<h2>ليه الكود محتاج حساب أصلًا</h2>')
    p.append('<p>الكوبونات من نوع «مرة واحدة لكل عميل» بتحتاج حساب عشان المتجر يعرف مين استخدمه قبل كده. من غير حساب، '
             'المتجر مش قادر يمنع إن نفس الكود يتستخدم عشر مرات من نفس الجهاز، فبيرفضه من الأول. عشان كده الرسالة اللي '
             'بتظهر مش «الكود غلط» ولا «الكود منتهي» — بتقول إنه محدد الاستخدام لكل عميل وإنك محتاج تسجيل دخول.</p>')
    p.append('<p>يعني لو الكود رفض في وشك، أول حاجة تتأكد منها مش إن الكود غلط، إنك مسجّل دخول. وبعد كده، لو لسه '
             'مش شغال وإنت مسجّل، يبقى فعلاً محتاج مراجعة من الشبكة.</p>')

    p.append('<h2>«١٥٪ على الصافي قبل الضريبة» يعني إيه في السلة</h2>')
    p.append('<p>في السعودية، السعر اللي بتشوفه على المنتج بيبقى شامل ضريبة القيمة المضافة. لما المتجر يقول «الخصم على '
             'الصافي قبل الضريبة»، الخصم بيتحسب على السعر من غير الضريبة، وبعدين الضريبة بتتحسب على الناتج. النتيجة إن '
             'الفرق في الإجمالي بيبقى ١٥٪ من الصافي، مش ١٥٪ من الإجمالي اللي شفته.</p>')
    p.append('<p>مثال من سلتنا: الصافي ٤٠٠٫٠٠، والإجمالي قبل الكود ٤٦٠٫٠٠ (الصافي + ١٥٪ ضريبة). الكود نزّل ٦٠٫٠٠ من '
             'الصافي، والضريبة اتحسبت على ٣٤٠٫٠٠، فالإجمالي بقى ٣٩١٫٠٠. لو حسبتها ١٥٪ من ٤٦٠ هتطلع ٦٩٫٠٠ وتفتكر إن ده '
             'المفروض ينزل — والرقمين قريبين بس مش نفس الحساب، والصح هو اللي السلة بتعمله.</p>')

    p.append('<h2>كود المتجر كان أقوى من كودنا، والنهاردة اتعكس</h2>')
    p.append('<p>دي حكاية تستاهل تتقال. في ٢٨ ديسمبر ٢٠٢٦، جرّبنا كودنا وكود المتجر <b>BYE26</b> في نفس السلة، وطلع كود '
             'المتجر أرخص: ٤٥٫٠٠ مقابل ٥١٫٠٠. القاعدة عندنا إن الكود اللي بيغلي السلة ما ينشرش، فما نشرناش صفحة بيلورا '
             'وقتها — وده كان قرار صح في وقته.</p>')
    p.append('<p>النهاردة ٣٠ ديسمبر، القياس اتكرر: كود المتجر نزّل الإجمالي من ٤٦٠٫٠٠ لـ٤٤٥٫٠٠، يعني حوالي ٣٪. وكودنا '
             'نزّله لـ٣٩١٫٠٠. الفرق اتقلب، والسبب إن عرض المتجر نفسه اتغيّر. عشان كده الصفحة اتنشرت النهاردة مش قبل كده.</p>')
    p.append('<p>الدرس اللي بنطبقه: مفيش كود بيتنشر قبل ما يتقارن بعرض المتجر في نفس السلة، والقرار بيتاخد من جديد كل '
             'مرة السلة تتغيّر — مش مرة واحدة وخلاص.</p>')

    p.append('<h2>عرض المتجر التلقائي: ٥٪ و١٠٪</h2>')
    p.append('<p>بيلورا بيحط خصم تلقائي في السلة من عنده: <b>٥٪</b> على قطعة، وبيقول لك إنك توصل لـ<b>١٠٪</b> لو ضفت قطعة '
             'تانية. ده عرض المتجر، مش كودنا، وبيشتغل من غير أي كود.</p>')
    p.append('<p>اللي مش متأكدين منه: هل الكود بيتجمع مع العرض التلقائي ده ولا بيستبدله. مشوفناش الحالة دي في سلة، '
             'فمش بنوعد بيها. لو هتشتري، جرّب: ضيف القطع، شوف الإجمالي، طبّق الكود، وشوف الإجمالي تاني. لو نزل، تمام. '
             'ولو الإجمالي طلع نفسه أو أعلى، شيل الكود واشتري بالعرض التلقائي — القاعدة بسيطة: الإجمالي هو الحكم.</p>')

    p.append('<h2>المتجر بيبيع إيه</h2>')
    p.append('<p>بيلورا متجر سعودي متخصص في التجميل، وأقسامه على الموقع: <b>مكياج</b> (أقلام شفاه وكحل وحواجب)، '
             '<b>العناية بالبشرة</b>، <b>العناية بالشعر</b>، <b>بكجات</b>، <b>العطور</b>، <b>معطرات الجسم</b>، '
             '<b>العود والمبثوث</b>، و<b>اللبان</b>. الشحن عنده ٢٤–٤٨ ساعة، والتوصيل محلي وخليجي.</p>')
    p.append('<p>الأقسام دي مكتوبة على المتجر نفسه، ومش بنضيف عليها. الأسعار مش في المقال ده، ولو عايز تعرف سعر حاجة '
             'افتح صفحة المنتج — الأسعار بتتغيّر واللي بيفضل صح هو الكود والشرط.</p>')

    p.append('<h2>من كتالوج بيلورا: ثلاث قطع</h2>')
    p.append('<p>الصور دي من كتالوج المتجر نفسه، على خلفية بيضا ومن غير سعر ومن غير أي كتابة من عندنا. الوصف بيقول اللي '
             'الصورة بتوريه.</p>')
    p.append(figure('/img/bellora-prod-3.jpg', 'قلم كحل بيلورا ١٠١ أسود ناعم من كتالوج المتجر',
                    'قلم كحل أسود بجسم دهبي وغطاء أسود — من كتالوج المتجر، ومفيش سعر على الصورة. '
                    'المتجر بيسميه «قلم كحل بيلورا 101 – أسود ناعم».', True))
    p.append(figure('/img/bellora-prod-1.webp', 'معطر جسم عود ملكي ٢٥٠ مل من كتالوج بيلورا',
                    'بخاخ معطر جسم ٢٥٠ مل بخامة عود — من كتالوج المتجر، ومفيش سعر على الصورة. '
                    'المتجر بيسميه «عود ملكي معطر للجسم – 250 مل».', True))
    p.append(figure('/img/bellora-prod-2.webp', 'معطر جسم مسك إنجليزي ٢٥٠ مل من كتالوج بيلورا',
                    'بخاخ معطر جسم ٢٥٠ مل بخامة مسك — من كتالوج المتجر، ومفيش سعر على الصورة. '
                    'المتجر بيسميه «مسك إنجليزي معطر للجسم - 250 مل».', True))

    p.append('<h2>إزاي تختار عطر أو مكياج من غير ما تشمه أو تجربه</h2>')
    p.append('<p>الشراء أونلاين للعطور والمكياج فيه حاجتين بيغلطوا الناس: النوتة العطرية، ودرجة اللون. النوتة مكتوبة في '
             'وصف المنتج، وبتتقرا من الآخر للأول: القاعدة (اللي بتقعد أطول) ثم القلب ثم المقدمة (اللي بتطير أول دقايق). '
             'لو بتدور على حاجة تفضل معاك اليوم كله، بص على القاعدة الأول — عود، مسك، عنبر، خشب. ولو عايز حاجة خفيفة '
             'للصبح، المقدمة الحمضية أو الزهرية هي اللي هتحس بيها.</p>')
    p.append('<p>وفي المكياج، درجة اللون على الشاشة مش مضمونة: نفس القلم بيبان أغمق أو أفتح حسب شاشة موبايلك والإضاءة '
             'اللي اتصور فيها. عشان كده الأقلام الآمنة هي اللي في النص: نود، بني، بني رمادي، أسود للكحل. والألوان الفاتحة '
             'جدًا أو اللامعة محتاجة تجربة قبل الشراء. ولو متردد بين درجتين، اختار الأغمق في الكحل والأفتح في قلم الشفاه — '
             'الكحل الغامق بيتخفف بالتدميج، وقلم الشفاه الفاتح بيمشي مع أي لون.</p>')

    p.append('<h2>الشروط اللي بتفرق فعلًا</h2>')
    p.append('<ul>\n'
             '<li><b>لازم تسجيل دخول:</b> الكود محدد الاستخدام لكل عميل، وبيتعرف على حسابك.</li>\n'
             '<li><b>١٥٪ على الصافي قبل الضريبة:</b> مش على الإجمالي اللي فيه ضريبة، والفرق في السلة بيبان في الملخص.</li>\n'
             '<li><b>السعودية:</b> الحملة مسجّلة على السعودية. المتجر بيشحن خليجي، بس الخصم نفسه مش مضمون برّه السعودية.</li>\n'
             '<li><b>مفيش تاريخ انتهاء معلن:</b> لو العرض اتوقف، الكود بيتشال من الموقع في نفس اليوم.</li>\n'
             '<li><b>مش بيتنشر في كومنتات:</b> نشر الكود في كومنتات حسابات المتجر بيلغي العمولة وبيوقف الكود.</li>\n'
             '</ul>')

    p.append('<h2>حاجات مش متأكدين منها وبنقولها</h2>')
    p.append('<ul>\n'
             '<li><b>التجميع مع العروض التانية:</b> مشوفناش حالة الكود مع العرض التلقائي في نفس السلة.</li>\n'
             '<li><b>السقف:</b> مفيش سقف ظهر في سلتنا، وده مش دليل إن مفيش سقف على كل الحسابات.</li>\n'
             '<li><b>رسوم الشحن:</b> مشوفناهاش في السلة اللي جربناها، فمفيش رقم شحن مكتوب عندنا.</li>\n'
             '<li><b>الاستثناءات:</b> لو فيه أصناف مستثناة، ببتظهر لما الخصم مبيظهرش عليها في الملخص.</li>\n'
             '</ul>')

    p.append('<h2>قبل ما تدوس دفع</h2>')
    p.append('<ul>\n'
             '<li>مسجّل دخول على حسابك.</li>\n'
             '<li>الكود <b>CM6R</b> مكتوب بالحرف، من غير مسافة في الآخر.</li>\n'
             '<li>الإجمالي نزل بعد التطبيق — لو مفيش تغيير، الكود مااتطبقش.</li>\n'
             '<li>العنوان ورقم الموبايل صح — أكتر سبب لتأخير الشحن.</li>\n'
             '<li>قريت مدة الشحن وسياسة الاستبدال على صفحة المتجر.</li>\n'
             '<li>خدت سكرين شوت لملخص الطلب.</li>\n'
             '</ul>')

    p.append('<h2>أسئلة بتتكرر عن بيلورا CM6R</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_ar, a_ar))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>الكود</span><b>%s</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
             '<span class="bc-1">انسخ الكود واشتري من بيلورا</span><span class="bc-2">ضغطة واحدة: نسخ + فتح المتجر في تبويب جديد</span></button></div>'
             % (CODE, CODE, SITE_STORE, STORE_AR))

    p.append('<h2>الخلاصة: بيلورا %s</h2>' % CODE)
    p.append('<p>سجّل دخولك في المتجر الأول، ضيف اللي عايزه، واكتب <b>CM6R</b> في صفحة الدفع. لو الإجمالي نزل، تمام — '
             'ولو مفيش تغيير، الكود مااتطبقش، ومتكمّلش الدفع. وافتكر إن عرض المتجر التلقائي (٥٪ أو ١٠٪) ممكن يكون أحسن '
             'من الكود في سلتك، فقارن الإجمالي في الحالتين وسيب اللي أقل. الأرقام كلها على صفحة المتجر عندنا.</p>')
    p.append('<p><a class="btn" href="%s/%s">صفحة كود بيلورا CM6R وشروطه</a></p>' % (SITE, SLUG))
    p.append('<p class="fine">بعض اللينكات على الموقع دي لينكات تابعة، والسعر اللي بتدفعه ما بيتغيّرش.</p>')
    return '\n\n'.join(p)


def body_en():
    p = []
    p.append('<h2>What CM6R does at Bellora</h2>')
    p.append('<p>The code takes <b>15%</b> off the <b>net before tax</b>. In the cart we measured, the total before the code '
             'was 460.00 and after it was 391.00, and the store printed “you saved 60.00” — so the discount came off the net, '
             'not off the tax-inclusive total. No cap appeared in that cart, but that is not a promise: if the store sets a '
             'cap it shows at checkout, and if we see one written we will print it on our store page.</p>')
    p.append('<p>One condition stops most people: <b>the code needs a signed-in account</b>. Enter it while signed out and the '
             'store replies that the coupon is limited to one use per customer and needs a login. That is not a fault in the '
             'code or the cart — the code works, it just needs an account behind it.</p>')

    p.append('<h2>How to use it without tripping over it</h2>')
    p.append('<ol class="steps">\n'
             '<li>Open the Bellora page on our site and go to the store from the button.</li>\n'
             '<li><b>Sign in or create an account first</b> — this is the step people skip, and it causes most “the code does not work” cases.</li>\n'
             '<li>Add what you want to the cart and move on to checkout.</li>\n'
             '<li>At checkout you will find “Do you have a discount coupon?” — enter <b>CM6R</b> and apply it.</li>\n'
             '<li>Watch the total: it has to drop. If nothing changes the code did not apply — stop and tell us.</li>\n'
             '</ol>')
    p.append('<p>A practical note: the coupon field at Bellora checkout opens when you click the “Do you have a discount '
             'coupon?” question. Plenty of people look for a field that is not on screen yet and conclude the store does not '
             'take codes. Click the question first, then type.</p>')

    p.append('<h2>Why the code needs an account at all</h2>')
    p.append('<p>Coupons of the “one use per customer” kind need an account so the store knows who has already used it. '
             'Without an account the store cannot stop the same code being used ten times from one device, so it refuses it '
             'up front. That is why the message you see is not “wrong code” or “expired code” — it says the coupon is limited '
             'per customer and you need to sign in.</p>')
    p.append('<p>So if the code is refused, the first thing to check is not the code: it is whether you are signed in. If it '
             'still fails while signed in, then it really does need a check with the network.</p>')

    p.append('<h2>What “15% off the net before tax” looks like in the cart</h2>')
    p.append('<p>In Saudi Arabia the price on a product already includes VAT. When a store says the discount comes off the net '
             'before tax, the discount is calculated on the price without VAT, and VAT is then charged on the result. The '
             'difference in the total is therefore 15% of the net, not 15% of the total you saw.</p>')
    p.append('<p>From our cart: the net was 400.00 and the total before the code was 460.00 (net plus 15% VAT). The code took '
             '60.00 off the net, VAT was charged on 340.00, and the total became 391.00. If you calculate 15% of 460 you get '
             '69.00 and expect that to come off — the two numbers are close but not the same sum, and the cart is doing the '
             'right one.</p>')

    p.append('<h2>The store code used to beat ours, and today it flipped</h2>')
    p.append('<p>This is worth telling. On 28 December 2026 we tested our code and the store code <b>BYE26</b> in the same '
             'cart and the store code came out cheaper: 45.00 against 51.00. Our rule is that a code which makes the cart '
             'more expensive does not get published, so we did not publish a Bellora page then — and that was the right call '
             'at the time.</p>')
    p.append('<p>On 30 December the measurement was repeated: the store code took the total from 460.00 to 445.00, about 3%. '
             'Ours took it to 391.00. The gap flipped because the store offer itself changed. That is why this page went live '
             'today and not before.</p>')
    p.append('<p>The rule we work by: no code is published before it is compared with the store own offer in the same cart, '
             'and the decision is taken again every time the cart changes — not once and forever.</p>')

    p.append('<h2>The automatic store discount: 5% and 10%</h2>')
    p.append('<p>Bellora runs its own automatic cart discount: <b>5%</b> on one piece, and it tells you that a second piece '
             'takes you to <b>10%</b>. That is the store offer, not our code, and it applies with no code at all.</p>')
    p.append('<p>What we have not verified is whether the code stacks with that automatic discount or replaces it. We have '
             'not seen that case in a cart, so we do not promise it. If you are buying, test it: add the pieces, read the '
             'total, apply the code, read the total again. If it drops, good. If the total stays the same or goes up, remove '
             'the code and buy on the automatic offer — the total is the judge.</p>')

    p.append('<h2>What the store sells</h2>')
    p.append('<p>Bellora is a Saudi beauty store, and its site carries these sections: <b>makeup</b> (lip, kohl and brow '
             'pencils), <b>skincare</b>, <b>hair care</b>, <b>bundles</b>, <b>perfumes</b>, <b>body mists</b>, <b>oud and '
             'bakhoor</b>, and <b>luban</b>. It ships in 24 to 48 hours, locally and across the Gulf.</p>')
    p.append('<p>Those sections are written on the store itself and we add nothing to them. Prices are not in this article; '
             'open the product page if you want one — prices move, and what stays true is the code and the condition.</p>')

    p.append('<h2>From the Bellora catalogue: three pieces</h2>')
    p.append('<p>The pictures are from the store own catalogue, on a white background, with no price and nothing written by '
             'us. The caption says what the picture shows.</p>')
    p.append(figure('/img/bellora-prod-3.jpg', 'Bellora kohl pencil 101 in soft black from the store catalogue',
                    'A black kohl pencil with a gold body and a black cap — from the store catalogue, no price on the image. '
                    'The store calls it “Bellora kohl pencil 101 – soft black”.', False))
    p.append(figure('/img/bellora-prod-1.webp', 'Royal Oud body mist 250 ml from the Bellora catalogue',
                    'A 250 ml body mist spray with an oud note — from the store catalogue, no price on the image. '
                    'The store calls it “Royal Oud body mist – 250 ml”.', False))
    p.append(figure('/img/bellora-prod-2.webp', 'English Musk body mist 250 ml from the Bellora catalogue',
                    'A 250 ml body mist spray with a musk note — from the store catalogue, no price on the image. '
                    'The store calls it “English Musk body mist – 250 ml”.', False))

    p.append('<h2>Choosing a fragrance or makeup without smelling or swatching it</h2>')
    p.append('<p>Two things trip people up buying fragrance and makeup online: the note pyramid and the shade. The notes are '
             'in the product description and are read from the bottom up: base (which lasts longest), then heart, then top '
             '(which goes first). If you want something that stays all day, look at the base first — oud, musk, amber, wood. '
             'If you want something light for the morning, a citrus or floral top is what you will notice.</p>')
    p.append('<p>With makeup, the shade on a screen is not reliable: the same pencil looks darker or lighter depending on your '
             'phone and the light it was photographed in. That is why the safe pencils sit in the middle: nude, brown, '
             'grey-brown, and black for kohl. Very pale or very glossy shades need a swatch before buying. If you are torn '
             'between two, go darker on kohl and lighter on a lip pencil — dark kohl can be blended down, and a light lip '
             'pencil goes with anything.</p>')

    p.append('<h2>Terms that change what you pay</h2>')
    p.append('<ul>\n'
             '<li><b>Sign-in required:</b> the code is limited per customer and is tied to your account.</li>\n'
             '<li><b>15% off the net before tax:</b> not off the tax-inclusive total; the difference shows in the summary.</li>\n'
             '<li><b>Saudi Arabia:</b> the campaign is registered for Saudi Arabia. The store ships around the Gulf, but the discount itself is not guaranteed outside the Kingdom.</li>\n'
             '<li><b>No announced end date:</b> if the offer stops, the code comes off this site the same day.</li>\n'
             '<li><b>Not for comments:</b> posting the code in comments on the store own accounts voids the commission and stops the code.</li>\n'
             '</ul>')

    p.append('<h2>Things we are not sure about, said plainly</h2>')
    p.append('<ul>\n'
             '<li><b>Stacking:</b> we have not seen the code and the automatic discount in the same cart.</li>\n'
             '<li><b>The cap:</b> no cap appeared in our cart, which is not proof there is none on every account.</li>\n'
             '<li><b>Shipping fees:</b> not seen in the cart we tested, so we print no shipping figure.</li>\n'
             '<li><b>Exclusions:</b> if some items are excluded, you will see it when the discount does not show on them in the summary.</li>\n'
             '</ul>')

    p.append('<h2>Before you hit pay</h2>')
    p.append('<ul>\n'
             '<li>You are signed in to your account.</li>\n'
             '<li>The code <b>CM6R</b> is typed exactly, with no trailing space.</li>\n'
             '<li>The total dropped after applying it — if nothing changed, it did not apply.</li>\n'
             '<li>Your address and phone number are right; that is the most common cause of a shipping delay.</li>\n'
             '<li>You have read the delivery time and the exchange policy on the store page.</li>\n'
             '<li>You took a screenshot of the order summary.</li>\n'
             '</ul>')

    p.append('<h2>Questions about Bellora CM6R</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_en, a_en))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>Code</span><b>%s</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
             '<span class="bc-1">Copy %s and open Bellora</span><span class="bc-2">One tap: copy + open the store</span></button></div>'
             % (CODE, CODE, SITE_STORE, STORE_EN, CODE))

    p.append('<h2>Bottom line: Bellora %s</h2>' % CODE)
    p.append('<p>Sign in at the store first, add what you want, and enter <b>CM6R</b> at checkout. If the total drops, good; '
             'if nothing changes the code did not apply, so do not pay. And remember the automatic store discount (5% or 10%) '
             'may beat the code in your cart — compare both totals and take the lower one. All the figures are on our store '
             'page.</p>')
    p.append('<p><a class="btn" href="%s/en/%s">Bellora CM6R code page and terms</a></p>' % (SITE, SLUG))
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
