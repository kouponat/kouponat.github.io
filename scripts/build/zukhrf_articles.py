#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة ومقال زخرف (zukhrf.com) — عربي وإنجليزي، عرض لينك بدون كود.

قرار main ٣٠ ديسمبر ٢٠٢٦:
- عرض **لينك بس، مفيش كود** — فمفيش تجربة سلة، ومفيش أي كلام عن كود أو نسبة أو سعر.
- لينك التتبّع من لينك عربي: a_aid=664d0203263e9 · a_cid=8b1f2ab1 · chan=<slug>-<lang>.
- الصور من كتالوج المتجر، ومن غير سعر.
"""
import io
import json
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
TODAY = '2026-12-30'
SLUG = 'zukhrf'
STORE_AR = 'زخرف'
STORE_EN = 'Zukhrf'
SITE_STORE = 'https://zukhrf.com/'
LINK_AR = 'https://zukhrf.com?a_aid=664d0203263e9&a_cid=8b1f2ab1&chan=zukhrf-ar'
LINK_EN = 'https://zukhrf.com?a_aid=664d0203263e9&a_cid=8b1f2ab1&chan=zukhrf-en'
POSTER_AR = '/img/zukhrf-rug-3.jpg'
POSTER_EN = '/img/zukhrf-rug-3.jpg'

H1_AR = 'زخرف: سجاد وشراشف صلاة فاخرة — دليل الشراء قبل ما تطلب'
H1_EN = 'Zukhrf: luxury prayer rugs and prayer garments — a buying guide'
TITLE_AR = 'زخرف: سجاد وشراشف صلاة فاخرة | دليل الشراء | الكود الصح'
TITLE_EN = 'Zukhrf prayer rugs and prayer garments: buying guide'
DESC_AR = ('زخرف علامة سعودية للسجاد وشراشف الصلاة. دليل لاختيار سجادة صلاة مناسبة، وإيه اللي تراجعه قبل '
           'ما تطلب — من غير أسعار.')
DESC_EN = ('Zukhrf is a Saudi brand for rugs and prayer garments. A guide to choosing a prayer rug and what to '
           'check before you order — no prices.')

FAQ = [
    ('المتجر فيه كود خصم؟',
     'Does the store have a discount code?',
     'مفيش كود خصم عندنا للمتجر ده. التعامل معاه بلينك تتبّع، وبنقبض عمولتنا من المتجر نفسه، والسعر اللي بتدفعه هو '
     'سعر المتجر بالحرف.',
     'There is no discount code from us for this store. We work through a tracked link and the store pays us, and the '
     'price you pay is the store price exactly.'),
    ('الصور في الصفحة منين؟',
     'Where do the pictures come from?',
     'من كتالوج المتجر نفسه، وفيها علامة المتجر المائية. مفيش سعر على أي صورة، ومفيش أي كتابة أو تصميم من عندنا عليها.',
     'From the store own catalogue, carrying its watermark. There is no price on any of them and nothing written or '
     'designed by us on top.'),
    ('إزاي أعرف إن السجادة مناسبة ليا؟',
     'How do I know a prayer rug suits me?',
     'الطول هو الفيصل. السجادة القياسية بتكون حوالي ٦٧×١٠٥ سم، وده بيكفي لشخص متوسط الطول. لو طويل أو بتسجد بمساحة '
     'أكبر، دور على مقاس أطول. ولو هتستخدمها على أرضية صلبة زي البلاط، السماكة بتفرق في الركبة.',
     'Length decides it. A standard rug is around 67 by 105 cm, which suits an average adult. If you are tall or want '
     'more room in sujud, look for a longer size. On a hard floor like tile, thickness is what your knees feel.'),
    ('إزاي أطلب؟',
     'How do I order?',
     'من زرار المتجر فوق، بياخدك على المتجر مباشرة. تختار القطعة والمقاس، وتكمل الطلب على المتجر — الدفع والشحن '
     'بيتموا هناك، ومفيش أي بيانات دفع بتوصلنا.',
     'From the store button above, which takes you straight to the store. You pick the piece and the size and finish '
     'the order there — payment and shipping happen on the store, and no payment data reaches us.'),
]


def hero(ar):
    if ar:
        lead = ('زخرف علامة سعودية متخصصة في <b>السجاد والهدايا وشراشف الصلاة الفاخرة</b>. الصفحة دي بتقول إيه اللي '
                'المتجر بيبيعه، وإيه اللي تختاره بناءً عليه، وإيه اللي تراجعه قبل ما تطلب. <b>مفيش كود خصم هنا</b> — '
                'التعامل بلينك للمتجر، والسعر هو سعر المتجر.')
        return ('<section class="phero small"><div class="wrap narrow">\n'
                '  <p class="crumbs"><a href="%s">الرئيسية</a> &larr; <a href="%s/articles">المقالات</a> &larr; %s</p>\n'
                '  <div class="phero-head"><h1>%s</h1></div>\n'
                '  <p class="meta-row"><span>نُشر: <time datetime="%s">٢٠٢٦-١٢-٣٠</time></span>\n'
                '    <span>آخر تحديث: <time datetime="%s">٢٠٢٦-١٢-٣٠</time></span>\n'
                '    <span>النوع: <b>لينك بدون كود</b></span></p>\n'
                '  <p class="lead">%s</p>\n'
                '  <div class="hero-actions"><a class="btn" href="%s/%s">صفحة زخرف على موقعنا</a>\n'
                '    <a class="btn btn-ghost" href="%s/articles">كل المقالات</a></div>\n'
                '</div></section>'
                % (SITE, SITE, STORE_AR, H1_AR, TODAY, TODAY, lead, SITE, SLUG, SITE))
    lead = ('Zukhrf is a Saudi brand focused on <b>rugs, gifts and luxury prayer garments</b>. This page covers what the '
            'store carries, how to choose from it, and what to check before you order. <b>There is no discount code here</b> '
            '— you go through the store link, and the price is the store price.')
    return ('<section class="phero"><div class="wrap narrow">\n'
            '  <p class="crumbs"><a href="%s/en/">Home</a> &larr; <a href="%s/en/articles">Articles</a> &larr; %s</p>\n'
            '  <div class="phero-head"><h1>%s</h1></div>\n'
            '  <p class="meta-row"><span>Published: <time datetime="%s">2026-12-30</time></span>\n'
            '    <span>Last updated: <time datetime="%s">2026-12-30</time></span>\n'
            '    <span>Type: <b>link, no code</b></span></p>\n'
            '  <p class="lead">%s</p>\n'
            '  <div class="hero-actions"><a class="btn" href="%s/en/%s">Zukhrf page on our site</a>\n'
            '    <a class="btn btn-ghost" href="%s/en/articles">All articles</a></div>\n'
            '</div></section>'
            % (SITE, SITE, STORE_EN, H1_EN, TODAY, TODAY, lead, SITE, SLUG, SITE))


def figure(img, alt, cap):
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
    p.append('<h2>إيه اللي في متجر زخرف</h2>')
    p.append('<p>زخرف بيقدّم نفسه على إنه علامة سعودية للسجاد والهدايا وشراشف الصلاة الفاخرة. اللي بيظهر في كتالوجه '
             'ثلاث حاجات أساسية: <b>سجاد صلاة</b> بتصميمات مختلفة، <b>أطقم سجادة مع ثوب صلاة مطرز</b> بتتباع مع بعض، '
             'و<b>هدايا</b> من نفس العائلة. الأقسام دي مكتوبة على المتجر نفسه، واللي بنكتبه هنا مبني عليها وعلى الصور '
             'اللي في كتالوجهم.</p>')
    p.append('<p>المتجر سعودي، والتواصل معاه مباشر من بياناته المعلنة على الموقع. إحنا مش بنبيع ومش بنشحن ومش بنستلم '
             'فلوس: الصفحة دي بتوصلك للمتجر، والشراء والدفع والشحن كلهم هناك.</p>')

    p.append('<h2>مفيش كود خصم — وإيه معنى ده بالنسبة لك</h2>')
    p.append('<p>خلينا نكون واضحين من الأول: <b>مفيش كود خصم لزخرف</b> على موقعنا. التعامل مع المتجر ده بلينك، '
             'والعمولة بتيجي من المتجر نفسه، والسعر اللي بتدفعه هو سعر المتجر بالحرف — مفيش زيادة علينا ولا خصم مخفي.</p>')
    p.append('<p>وعشان مفيش كود، مفيش «جربت السلة» ولا «الكود نزل كذا» في الصفحة دي. أي رقم عن تجربة سلة على المتجر '
             'ده مش موجود عندنا، فمش بنكتبه. اللي عندنا هو اللي تشوفه بنفسك: الصور والوصف ومعلومات المتجر المعلنة.</p>')

    p.append('<h2>إزاي تختار سجادة صلاة: خمس حاجات بتفرق</h2>')
    p.append('<p><b>١) الطول قبل العرض.</b> المقاس الشائع للسجادة حوالي ٦٧×١٠٥ سم، وده بيكفي شخص متوسط الطول. لو طولك '
             'أكبر من المتوسط أو بتحب مساحة أوسع في السجود، دوّر على مقاس أطول. العرض أقل أهمية من الطول في السجادة، '
             'لأن اللي بيتحكم في راحتك هو المسافة اللي بتسجد فيها.</p>')
    p.append('<p><b>٢) السماكة والحشو.</b> على البلاط أو الأرضية الصلبة، السجادة الرفيعة بتوجع الركبة بعد شوية. '
             'السماكة المتوسطة (حوالي ٨ مم) بتدّي توازن كويس بين الراحة وإن السجادة تفضل ثابتة، والأسماك الزيادة بتريح '
             'أكتر بس بتكون أتقل في الطي والحمل.</p>')
    p.append('<p><b>٣) ظهر السجادة.</b> لو بتصلي على بلاط لامع، الظهر اللي فيه مادة مانعة للانزلاق بيفرق. الظهر القماشي '
             'العادي بيعمل كويس على السجاد، وبينزلق على البلاط. اسأل على النوع ده تحديدًا لو دي أول سجادة ليك.</p>')
    p.append('<p><b>٤) التصميم.</b> فيه تصميمات هندسية بحدود ملونة، وتصميمات بقوس المحراب، وتصميمات سودا بزخارف ذهبية. '
             'التصميم ذوق، بس فيه حاجة عملية: السجاد الغامق بيبيّن الغبار أسرع، والفاتح بيبيّن أي أثر ماء. لو هتستخدمها '
             'كل يوم، الغامق بيتحمل أكتر بصريًا.</p>')
    p.append('<p><b>٥) الشراشف (الفرشة).</b> لو السجادة فيها شراشف على الأطراف، دي بتتحرك في الغسيل وبتتشابك. اغسلها في '
             'كيس غسيل أو بإيدك، ولو حطيتها في الغسالة خليها على برنامج لطيف ومن غير عصر قوي.</p>')

    p.append('<h2>الثوب المطرز: إمتى تختاره وإمتى تختار السجادة لوحدها</h2>')
    p.append('<p>الطقم اللي فيه سجادة وثوب صلاة مطرز بيتظبط مرة واحدة بدل ما تشتري حاجتين من مكانين. الثوب (الشرشف) '
             'بيغطي الجسم في الصلاة، وميزته إنه قطعة واحدة بتتلبس بسرعة، وعيبه إن المقاس لازم يكون مناسب فعلًا — ثوب '
             'طويل أو ضيق بيبقى مزعج في السجود.</p>')
    p.append('<p>لو بتشتري هدية لحد مش متأكد من مقاسه، السجادة لوحدها أأمن من الطقم: مفيش مقاس لبس فيها، والاختيار بيبقى '
             'في التصميم بس. ولو عارف المقاس، الطقم بيبقى هدية أكمل.</p>')

    p.append('<h2>من كتالوج زخرف: ثلاث قطع</h2>')
    p.append('<p>الصور دي من كتالوج المتجر نفسه، وفيها علامة المتجر المائية. مفيش سعر على أي صورة، ومفيش أي كتابة أو '
             'تصميم من عندنا عليها.</p>')
    p.append(figure('/img/zukhrf-rug-1.jpg', 'سجادة صلاة كحلي بحدود هندسية وشراشف فاتحة من كتالوج زخرف',
                    'سجادة صلاة كحلي غامق بحدود هندسية ملونة وشراشف فاتحة — من كتالوج المتجر، ومفيش سعر على الصورة.', ))
    p.append(figure('/img/zukhrf-rug-2.jpg', 'سجادة صلاة بتصميم قوس المحراب بلون أزرق فاتح من كتالوج زخرف',
                    'سجادة صلاة بتصميم قوس المحراب وزخارف نباتية بأزرق فاتح وبيج — من كتالوج المتجر، ومفيش سعر على الصورة.'))
    p.append(figure('/img/zukhrf-rug-3.jpg', 'سجادة صلاة سودا بزخارف ذهبية وشراشف كريمي من كتالوج زخرف',
                    'سجادة صلاة سودا بزخارف ذهبية في النص وحدود مزخرفة وشراشف كريمي — من كتالوج المتجر، ومفيش سعر على الصورة.'))

    p.append('<h2>قبل ما تطلب: اللي تراجعه على صفحة المتجر</h2>')
    p.append('<ul>\n'
             '<li><b>المقاس بالسنتيمتر</b> مكتوب في صفحة المنتج، مش في اسم المنتج.</li>\n'
             '<li><b>نوع الظهر</b> — مانع للانزلاق ولا قماش عادي.</li>\n'
             '<li><b>مدة الشحن ورسومه</b> لمدينتك: دي حاجة المتجر، وبتتغير، فاقراها في صفحة الشحن قبل الدفع.</li>\n'
             '<li><b>سياسة الاستبدال</b>: هل بتقبل الاستبدال لو المقاس مش مناسب، وهل السجادة لازم تكون في تغليفها.</li>\n'
             '<li><b>هل الطقم فيه الثوب ولا السجادة بس</b>: بعض الأطقم اسمها «طقم» وفيها السجادة والثوب، وبعضها سجادة بس.</li>\n'
             '</ul>')

    p.append('<h2>حاجات مش بنعرفها ومش بنخترعها</h2>')
    p.append('<p>مفيش عندنا أسعار، ولا مدة شحن مقاسة، ولا تجربة سلة على المتجر ده، ولا معلومة عن المخزون. الأرقام دي '
             'بتتغير عند المتجر، واللي بيفضل صح هو إنك تقراها في صفحة المنتج والشحن قبل ما تدفع. الصفحة دي بتوصلك '
             'للمتجر، والباقي مسؤولية المتجر.</p>')

    p.append('<h2>السجادة في البيت: مكانها وتخزينها</h2>')
    p.append('<p>السجادة اللي بتتسند على حيطة أو بتتحط في ركن ثابت بتعيش أطول من اللي بتتفرد وتتطبق كل يوم. لو هتطبقها، '
             'اطبقها من غير ما تطبق الشراشف جوه، ولو هتخزنها فترة طويلة حطها في كيس قماش مش بلاستيك — البلاستيك بيحبس '
             'الرطوبة وبيطلع ريحة مع الوقت.</p>')
    p.append('<p>وفي الصيف، السجادة اللي بتقعد في الشمس المباشرة بتفقد لونها سنة سنة، والغامق بيبان فيه الفرق أكتر من '
             'الفاتح. مكانها في البيت بعيد عن الشمس المباشرة بيحافظ على لونها أطول.</p>')
    p.append('<p>لو عندك أطفال أو ضيوف كتير، السجادة الغامقة بتستحمل الاستخدام اليومي أحسن من الفاتحة، والفاتحة محتاجة '
             'غسيل أكتر. ده مش رأي في الشكل، ده فرق في عدد الغسلات في السنة.</p>')

    p.append('<h2>أربع أخطاء بتتكرر قبل الشراء</h2>')
    p.append('<p><b>الأولى:</b> الشراء بالشكل من غير ما تقرا المقاس، وبعدها تكتشف إن السجادة قصيرة. <b>التانية:</b> '
             'تشتري طقم هدية لمقاس مش معروف. <b>التالتة:</b> تفترض إن كل الأطقم فيها ثوب، وبعضها سجادة بس. '
             '<b>الرابعة:</b> تطلب من غير ما تقرا سياسة الاستبدال، وده بيوجع أكتر لما تكون هدية والوقت ضيق.</p>')

    p.append('<h2>السجادة والثوب: مقاسات وأقمشة بالتفصيل</h2>')
    p.append('<p>السجاد اللي في المتاجر الخليجية بيتعمل غالبًا من خامتين: الصوف أو خليط من الأكريليك والصوف، وفيه أنواع '
             'من الحرير الصناعي للقطع الفاخرة. الصوف بيتحمل وبيبقى دافي في الشتا، والأكريليك أرخص وبيتشطف أسهل، والحرير '
             'الصناعي بيلمع وبيبان فخم بس بيزحلق أكتر على البلاط. الخامة مكتوبة في وصف المنتج، ولو مش مكتوبة اسأل المتجر '
             'قبل ما تطلب — الخامة هي اللي بتحدد عمر السجادة أكتر من التصميم.</p>')
    p.append('<p>الثوب المطرز بيتعمل من قماش خفيف عشان يتلبس فوق الهدوم، والتطريز بيكون على الأكمام أو الصدر. القطعة '
             'الواحدة أسهل في اللبس، والقطعتين (إزار وغطاء راس) بتدّي تغطية أوسع. لو الثوب هدية، التطريز هو اللي بيفرق '
             'شكليًا، والمقاس هو اللي بيفرق في الاستخدام.</p>')
    p.append('<p>وفي المقاسات: السجادة القياسية ٦٧×١٠٥ سم، وفيه مقاسات أطول للأشخاص الطوال أو اللي بيحبوا مساحة أكبر. '
             'الثوب بيتقاس بالطول من الكتف للأرض، والطول الزيادة بيتشحط في السجود. لو بين مقاسين، خد الأطول في الثوب '
             'والأقصر مش مشكلة في السجادة.</p>')

    p.append('<h2>السجادة كهدية: إمتى تنجح وإمتى تبقى مشكلة</h2>')
    p.append('<p>السجادة هدية كويسة لأنها بتستخدم كل يوم ومش مرتبطة بذوق اللبس. بتنجح أكتر في مناسبات معينة: هدية عريس، '
             'أو هدية لوالدين، أو هدية رمضان. وفي الحالات دي التصميم الكلاسيكي أأمن من التصميم العصري الجريء، لأن '
             'الكلاسيكي بيمشي مع أي ديكور.</p>')
    p.append('<p>والمشكلة بتبقى في حاجتين: المقاس والوقت. لو الهدية لمناسبة قريبة، الشحن ممكن يبقى أطول من الوقت اللي '
             'عندك، ولو المقاس مش مناسب الاستبدال بياخد وقت كمان. الحل إنك تطلب بدري، وتسأل المتجر عن مدة الشحن لمدينة '
             'اللي هتستلم فيها قبل ما تدفع.</p>')
    p.append('<p>ولو مش عارف ذوق الشخص، التصميم الغامق بحدود بسيطة هو الاختيار الأأمن — بيمشي في بيت تقليدي وفي بيت '
             'حديث، ومش بيحتاج ديكور معين عشان يبان حلو.</p>')

    p.append('<h2>إزاي تحافظ على السجادة سنة ورا سنة</h2>')
    p.append('<p>أول حاجة: متغسلهاش في الغسالة إلا لو المتجر قال إن ده مسموح. السجاد اللي فيه وبر أو شراشف بيتشعّب في '
             'الغسيل العادي. التنضيف الجاف بالفرشاة الناعمة بيكفي معظم الوقت، والبقع تتشال بمية فاترة وقطعة قماش من غير '
             'فرك قوي.</p>')
    p.append('<p>تاني حاجة: الهوا. سجادة بتتقفل في درج أو كيس بلاستيك بتطلع ريحة بعد شهور. افتحها في الهوا كل فترة، '
             'وبعيد عن الشمس المباشرة. وتالت حاجة: التبديل — لو عندك أكتر من سجادة، بدّل بينهم كل فترة، ده بيوزع '
             'الاستهلاك وبيخلي كل واحدة تعيش أطول.</p>')

    p.append('<h2>سؤال المقاس اللي بيتكرر</h2>')
    p.append('<p>أكتر سؤال بيوصلنا عن السجاد أونلاين هو: «أعرف المقاس إزاي وأنا مش شايفها؟». الطريقة العملية إنك تقيس '
             'حاجة عندك بتستخدمها فعلًا — سجادة قديمة، أو مساحة في الأوضة — وتحط المقاس جنب مقاس المنتج بالسنتيمتر. '
             'ولو المساحة اللي عندك صغيرة، السجادة الأطول مش هتفرش كويس وهتتطبق من طرفها، وده بيبوّظ شكلها وبيقصّر عمرها. '
             'قيس المكان الأول، وبعدين اختار المقاس — مش العكس. ولو لسه متردد، المقاس القياسي هو الأأمن لأنه بيناسب أغلب المساحات والأطوال.</p>')

    p.append('<h2>أسئلة بتتكرر</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_ar, a_ar))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>المتجر</span><b>زخرف</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
             '<span class="bc-1">افتح متجر زخرف</span><span class="bc-2">بيفتح المتجر في تبويب جديد — من غير كود</span></button></div>'
             % (LINK_AR, STORE_AR))

    p.append('<h2>الخلاصة</h2>')
    p.append('<p>زخرف متجر سعودي للسجاد والهدايا وشراشف الصلاة، والتعامل معاه بلينك من غير كود. قبل ما تطلب: حدد الطول '
             'اللي يناسبك، واتأكد من نوع الظهر، واقرا الشحن والاستبدال على صفحة المتجر. ولو بتشتري هدية، السجادة لوحدها '
             'أأمن من الطقم لما تكون مش متأكد من المقاس.</p>')
    p.append('<p><a class="btn" href="%s/%s">صفحة زخرف على موقعنا</a></p>' % (SITE, SLUG))
    p.append('<p class="fine">بعض اللينكات على الموقع دي لينكات تابعة، والسعر اللي بتدفعه ما بيتغيّرش.</p>')
    return '\n\n'.join(p)


def body_en():
    p = []
    p.append('<h2>What Zukhrf carries</h2>')
    p.append('<p>Zukhrf presents itself as a Saudi brand for rugs, gifts and luxury prayer garments. Its catalogue shows '
             'three main things: <b>prayer rugs</b> in different designs, <b>sets that pair a rug with an embroidered '
             'prayer garment</b>, and <b>gifts</b> from the same family. Those sections are written on the store itself, '
             'and everything here is built on them and on the pictures in its catalogue.</p>')
    p.append('<p>The store is Saudi and its contact details are published on its site. We do not sell, ship or take money: '
             'this page takes you to the store, and the buying, payment and delivery all happen there.</p>')

    p.append('<h2>No discount code, and what that means for you</h2>')
    p.append('<p>Let us be clear from the start: <b>there is no Zukhrf discount code</b> on our site. We work with this '
             'store through a link, the store pays the commission, and the price you pay is the store price exactly — '
             'nothing added on our side and no hidden discount.</p>')
    p.append('<p>And because there is no code, there is no “we tested the cart” and no “the code took off X” on this page. '
             'We have no cart measurement for this store, so we do not print one. What we have is what you can see for '
             'yourself: the pictures, the description, and the store published information.</p>')

    p.append('<h2>Choosing a prayer rug: five things that matter</h2>')
    p.append('<p><b>1) Length before width.</b> A common prayer rug is about 67 by 105 cm, which suits an average adult. '
             'If you are taller than average or want more room in sujud, look for a longer size. Width matters less than '
             'length here, because what decides your comfort is the space you prostrate into.</p>')
    p.append('<p><b>2) Thickness and padding.</b> On tile or any hard floor a thin rug starts to hurt your knees. A medium '
             'thickness (around 8 mm) balances comfort with the rug staying flat, and thicker rugs are kinder but heavier '
             'to fold and carry.</p>')
    p.append('<p><b>3) The backing.</b> On polished tile an anti-slip backing makes a real difference. A plain fabric back '
             'is fine on carpet and slides on tile. Ask about that specifically if this is your first rug.</p>')
    p.append('<p><b>4) The design.</b> There are geometric borders, mihrab-arch designs, and black rugs with gold '
             'ornament. Design is taste, but there is a practical side: dark rugs show dust sooner and light ones show '
             'any water mark. For daily use, dark holds up better visually.</p>')
    p.append('<p><b>5) The fringe.</b> If the rug has fringe on the ends, it moves in the wash and tangles. Wash it in a '
             'laundry bag or by hand, and if it goes in the machine use a gentle cycle with no hard spin.</p>')

    p.append('<h2>The embroidered garment: when to take the set and when to take the rug alone</h2>')
    p.append('<p>A set with a rug and an embroidered prayer garment sorts two things out at once instead of buying from '
             'two places. The garment covers the body in prayer, its advantage is that it is one piece you put on quickly, '
             'and its drawback is that the size has to be right — a garment that is too long or too tight is awkward in '
             'sujud.</p>')
    p.append('<p>If you are buying a gift for someone whose size you do not know, the rug alone is the safer choice: there '
             'is no clothing size in it and the choice is only about design. If you do know the size, the set makes a '
             'more complete gift.</p>')

    p.append('<h2>From the Zukhrf catalogue: three pieces</h2>')
    p.append('<p>These pictures are from the store own catalogue and carry its watermark. There is no price on any of '
             'them and nothing written or designed by us on top.</p>')
    p.append(figure('/img/zukhrf-rug-1.jpg', 'Navy prayer rug with geometric borders and light fringe from the Zukhrf catalogue',
                    'A dark navy prayer rug with coloured geometric borders and light fringe — from the store catalogue, '
                    'no price on the picture.'))
    p.append(figure('/img/zukhrf-rug-2.jpg', 'Prayer rug with a mihrab arch design in light blue from the Zukhrf catalogue',
                    'A prayer rug with a mihrab arch and floral ornament in light blue and beige — from the store '
                    'catalogue, no price on the picture.'))
    p.append(figure('/img/zukhrf-rug-3.jpg', 'Black prayer rug with gold ornament and cream fringe from the Zukhrf catalogue',
                    'A black prayer rug with gold ornament in the centre and ornate borders, with cream fringe — from the '
                    'store catalogue, no price on the picture.'))

    p.append('<h2>Before you order: what to check on the store page</h2>')
    p.append('<ul>\n'
             '<li><b>The size in centimetres</b>, which sits on the product page rather than in the product name.</li>\n'
             '<li><b>The backing</b> — anti-slip or plain fabric.</li>\n'
             '<li><b>Delivery time and fee</b> for your city: that is the store own business and it changes, so read the shipping page before paying.</li>\n'
             '<li><b>The exchange policy</b>: whether a size that does not suit you can be exchanged, and whether the rug must still be in its packaging.</li>\n'
             '<li><b>Whether the set includes the garment</b>: some sets are rug plus garment, others are the rug only.</li>\n'
             '</ul>')

    p.append('<h2>What we do not know, and will not invent</h2>')
    p.append('<p>We have no prices, no measured delivery time, no cart test at this store and no stock information. Those '
             'move at the store, and what stays true is that you read them on the product and shipping pages before you '
             'pay. This page gets you to the store; the rest is the store responsibility.</p>')

    p.append('<h2>The rug at home: where it lives and how to store it</h2>')
    p.append('<p>A rug that leans against a wall or sits in one fixed corner lasts longer than one that is spread and '
             'folded every day. If you do fold it, fold it without folding the fringe inside, and for long storage use a '
             'cloth bag rather than plastic — plastic traps moisture and starts to smell over time.</p>')
    p.append('<p>In summer, a rug left in direct sun loses colour year by year, and dark rugs show the difference more '
             'than light ones. Keeping it out of direct sun keeps the colour longer.</p>')
    p.append('<p>With children or a lot of guests, a dark rug takes daily use better than a light one, and a light rug '
             'needs washing more often. That is not a view on looks; it is a difference in how many washes a year.</p>')

    p.append('<h2>Four mistakes people repeat before buying</h2>')
    p.append('<p><b>First:</b> buying on looks without reading the size, then finding the rug is short. <b>Second:</b> '
             'buying a gift set for a size you do not know. <b>Third:</b> assuming every set includes the garment, when '
             'some are the rug only. <b>Fourth:</b> ordering without reading the exchange policy, which hurts most when '
             'the rug is a gift and time is short.</p>')

    p.append('<h2>The rug and the garment: sizes and fabrics in detail</h2>')
    p.append('<p>Prayer rugs sold in the Gulf are usually wool or an acrylic-wool blend, with some luxury pieces in '
             'synthetic silk. Wool wears well and feels warm in winter, acrylic is cheaper and washes more easily, and '
             'synthetic silk looks rich but slides more on tile. The fabric is written in the product description — and if '
             'it is not, ask the store before ordering, because the fabric decides how long the rug lasts far more than the '
             'design does.</p>')
    p.append('<p>The embroidered garment is made from a light cloth so it goes over clothes, with the embroidery on the '
             'sleeves or the chest. A one-piece is quicker to put on; a two-piece (wrapper and head cover) gives wider '
             'coverage. If the garment is a gift, the embroidery is what shows and the size is what decides whether it is '
             'actually used.</p>')
    p.append('<p>On sizes: a standard rug is 67 by 105 cm, with longer versions for taller people or for more room. A '
             'garment is measured by length from shoulder to floor, and extra length bunches up in sujud. Between two '
             'sizes, go longer on the garment; on the rug the shorter one is not a problem.</p>')

    p.append('<h2>The rug as a gift: when it works and when it becomes a problem</h2>')
    p.append('<p>A rug makes a good gift because it is used daily and is not tied to clothing taste. It works best on '
             'specific occasions: a wedding, for parents, or in Ramadan. In those cases a classic design is safer than a '
             'bold modern one, because classic sits with any interior.</p>')
    p.append('<p>Where it goes wrong is size and timing. For a gift with a fixed date, delivery can take longer than the '
             'time you have, and if the size is wrong an exchange takes longer still. The fix is to order early and to ask '
             'the store for the delivery time to the city where it will be received before you pay.</p>')
    p.append('<p>If you do not know the person taste, a dark rug with simple borders is the safest pick — it works in a '
             'traditional home and a modern one, and does not need a particular interior to look right.</p>')

    p.append('<h2>Keeping the rug good year after year</h2>')
    p.append('<p>First: do not machine wash it unless the store says that is allowed. Rugs with pile or fringe fray in a '
             'normal cycle. Dry brushing handles most of it, and stains come out with lukewarm water and a cloth, without '
             'hard rubbing.</p>')
    p.append('<p>Second: air. A rug sealed in a drawer or a plastic bag starts to smell after months. Air it out now and '
             'then, out of direct sun. Third: rotation — if you own more than one rug, swap them every so often; it spreads '
             'the wear and keeps each one going longer.</p>')

    p.append('<h2>Common questions</h2>')
    for q_ar, q_en, a_ar, a_en in FAQ:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_en, a_en))

    p.append('<div class="code-cta"><p class="code-cta-k"><span>Store</span><b>Zukhrf</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
             '<span class="bc-1">Open the Zukhrf store</span><span class="bc-2">Opens the store in a new tab — no code</span></button></div>'
             % (LINK_EN, STORE_EN))

    p.append('<h2>Bottom line</h2>')
    p.append('<p>Zukhrf is a Saudi store for rugs, gifts and prayer garments, and we work with it through a link, no code. '
             'Before you order: settle the length you need, check the backing, and read shipping and exchange on the store '
             'page. And if it is a gift, the rug alone is safer than the set when you do not know the size.</p>')
    p.append('<p><a class="btn" href="%s/en/%s">Zukhrf page on our site</a></p>' % (SITE, SLUG))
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
