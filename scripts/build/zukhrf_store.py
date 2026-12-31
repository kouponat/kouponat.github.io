#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحة متجر زخرف (zukhrf.com) — عربي وإنجليزي. عرض لينك بدون كود.

قرار main ٣٠ ديسمبر ٢٠٢٦: مفيش كود، مفيش تجربة سلة، مفيش أرقام أسعار.
اللينك: لينك عربي بـa_aid وa_cid وchan=<slug>-<lang>.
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

TITLE_AR = 'زخرف: سجاد وشراشف صلاة فاخرة — المتجر والشرط | الكود الصح'
TITLE_EN = 'Zukhrf: prayer rugs and prayer garments'
DESC_AR = ('زخرف علامة سعودية للسجاد وشراشف الصلاة. الصفحة بتوصلك للمتجر بلينك مباشر، وإيه اللي تراجعه '
           'قبل ما تطلب.')
DESC_EN = ('Zukhrf is a Saudi brand for rugs and prayer garments. A direct link to the store, and what to check '
           'before you order.')

FAQ = [
    ('فيه كود خصم لزخرف؟', 'Is there a Zukhrf discount code?',
     'لأ. مفيش كود عندنا للمتجر ده. الشراء بلينك مباشر، والسعر هو سعر المتجر.',
     'No. There is no code from us for this store. You buy through a direct link, and the price is the store price.'),
    ('بتقبضوا إزاي من الصفحة دي؟', 'How do you earn from this page?',
     'بلينك تتبّع: لو اشتريت من الزرار، المتجر بيدفع لنا عمولة. السعر اللي بتدفعه ما بيتغيّرش.',
     'Through a tracked link: if you buy from the button, the store pays us a commission. The price you pay does not change.'),
    ('الشحن والاستبدال مسؤوليتكم؟', 'Are shipping and returns your responsibility?',
     'لأ. الشحن والاستبدال والدفع كلهم على المتجر. إحنا بنوصلك للمتجر بس، وأي مشكلة في الطلب بتتحل مع المتجر.',
     'No. Shipping, returns and payment are all the store. We only take you to the store, and any order issue is handled with the store.'),
    ('فيه أسعار على الصفحة؟', 'Are there prices on the page?',
     'لأ. مفيش سعر مكتوب عندنا، لأن الأسعار بتتغيّر. السعر الحالي بتشوفه في صفحة المنتج على المتجر.',
     'No. We print no price because prices move. The current price is on the product page at the store.'),
]


def head(ar, prefix):
    url = '%s/%s' % (SITE, SLUG) if ar else '%s/en/%s' % (SITE, SLUG)
    alt = '%s/en/%s' % (SITE, SLUG) if ar else '%s/%s' % (SITE, SLUG)
    title = TITLE_AR if ar else TITLE_EN
    desc = DESC_AR if ar else DESC_EN
    h1 = ('زخرف: سجاد وشراشف صلاة فاخرة' if ar else 'Zukhrf: luxury prayer rugs and prayer garments')
    graph = [
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': h1, 'description': desc,
         'inLanguage': 'ar' if ar else 'en', 'dateModified': TODAY,
         'isPartOf': {'@id': SITE + '/#site'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية' if ar else 'Home',
             'item': SITE + ('/' if ar else '/en/')},
            {'@type': 'ListItem', 'position': 2, 'name': 'السعودية' if ar else 'Saudi Arabia',
             'item': SITE + ('/sa' if ar else '/en/sa')},
            {'@type': 'ListItem', 'position': 3, 'name': STORE_AR if ar else STORE_EN, 'item': url}]},
        {'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': (q_ar if ar else q_en),
             'acceptedAnswer': {'@type': 'Answer', 'text': (a_ar if ar else a_en)}}
            for q_ar, q_en, a_ar, a_en in FAQ]},
    ]
    ld = '<script type="application/ld+json">%s</script>' % json.dumps(
        {'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
    s = prefix
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, s, count=1)
    for prop in ('og:title', 'twitter:title'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop),
                   lambda m: m.group(1) + h1 + m.group(2), s, count=1)
    for prop in ('og:description', 'twitter:description'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop),
                   lambda m: m.group(1) + desc + m.group(2), s, count=1)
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
    return s


def body(ar):
    if ar:
        h1 = 'زخرف: سجاد وشراشف صلاة فاخرة'
        lead = ('زخرف علامة سعودية متخصصة في <b>السجاد والهدايا وشراشف الصلاة الفاخرة</b>. الصفحة دي بتوصلك للمتجر '
                'بلينك مباشر، وبتقول إيه اللي تراجعه قبل ما تطلب. <b>مفيش كود خصم هنا</b>، ومفيش أسعار مكتوبة عندنا.')
        crumbs = ('<p class="crumbs"><a href="%s/">الرئيسية</a> &larr; <a href="%s/sa">السعودية</a> &larr; %s '
                  '<a class="lang-switch" href="%s/en/%s" hreflang="en" lang="en"><span class="ls-tgt" lang="en">English</span></a></p>'
                  % (SITE, SITE, STORE_AR, SITE, SLUG))
        meta = '<p class="meta-row"><span>رابط الشراء الرسمي</span><span>آخر تحديث <b>٢٠٢٦-١٢-٣٠</b></span></p>'
        fine = ('<p class="fine">لو اشتريت من الرابط اللي فوق، الشراء بيتم عن طريقنا — والسعر هو نفسه سعر زخرف، من غير أي زيادة.</p>')
        btn = ('<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
               '<span class="bc-1">افتح متجر زخرف</span><span class="bc-2">بيفتح المتجر في تبويب جديد — من غير كود</span></button>' % (LINK_AR, STORE_AR))
        facts = [('النوع', 'لينك مباشر بدون كود خصم'), ('السعر', 'نفس سعر المتجر — مفيش زيادة من عندنا'),
                 ('البيع', 'سجاد وهدايا وشراشف صلاة'), ('الطلب', 'على المتجر مباشرة، والدفع هناك'),
                 ('الشحن والاستبدال', 'مسؤولية المتجر، ومكتوبين على صفحته')]
        steps = ['اضغط زر «افتح متجر زخرف» فوق.', 'اختار القطعة من أقسام المتجر (سجاد · هدايا · شراشف صلاة).',
                 'اقرا المقاس بالسنتيمتر ونوع الظهر في صفحة المنتج.', 'اقرا الشحن والاستبدال قبل الدفع، وأكمل الطلب على المتجر.']
        h2_facts, h2_steps, h2_about, h2_before, h2_faq = 'باختصار', 'طريقة الطلب', 'المتجر بيبيع إيه', 'قبل ما تدفع', 'أسئلة بتتكرر'
        about = ('<p>زخرف بيقدّم نفسه كعلامة سعودية للسجاد والهدايا وشراشف الصلاة الفاخرة. كتالوجه بيعرض سجاد صلاة '
                 'بتصميمات مختلفة، وأطقم فيها سجادة مع ثوب صلاة مطرز، وهدايا من نفس العائلة. الأقسام دي مكتوبة على '
                 'المتجر نفسه.</p>'
                 '<p>إحنا مش بنبيع ومش بنشحن ومش بنستلم فلوس. الصفحة دي بتوصلك للمتجر، والشراء والدفع والشحن كلهم هناك.</p>')
        before = ['<li>المقاس بالسنتيمتر، مش في اسم المنتج.</li>', '<li>نوع الظهر: مانع للانزلاق ولا قماش عادي.</li>',
                  '<li>مدة الشحن ورسومه لمدينتك من صفحة الشحن.</li>', '<li>سياسة الاستبدال، ولو هدية خد بالك من الوقت.</li>',
                  '<li>هل الطقم فيه الثوب ولا السجادة بس.</li>']
        faq = [(q_ar, a_ar) for q_ar, q_en, a_ar, a_en in FAQ]
        art = ('<p class="store-art"><a class="btn-ghost" href="%s/articles/%s">اقرأ الدليل الكامل: إزاي تختار سجادة صلاة</a></p>' % (SITE, SLUG))
    else:
        h1 = 'Zukhrf: luxury prayer rugs and prayer garments'
        lead = ('Zukhrf is a Saudi brand for <b>rugs, gifts and luxury prayer garments</b>. This page takes you to the '
                'store through a direct link and covers what to check before you order. <b>There is no discount code '
                'here</b>, and we print no prices.')
        crumbs = ('<p class="crumbs"><a href="%s/en">Home</a> &larr; <a href="%s/en/sa">Saudi Arabia</a> &larr; %s '
                  '<a class="lang-switch" href="%s/%s" hreflang="ar" lang="ar"><span class="ls-tgt" lang="ar">عربي</span></a></p>'
                  % (SITE, SITE, STORE_EN, SITE, SLUG))
        meta = '<p class="meta-row"><span>Official store link</span><span>Last updated <b>2026-12-30</b></span></p>'
        fine = '<p class="fine">If you buy from the link above, the purchase comes through us — and the price is the Zukhrf price, with nothing added.</p>'
        btn = ('<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
               '<span class="bc-1">Open the Zukhrf store</span><span class="bc-2">Opens the store in a new tab — no code</span></button>' % (LINK_EN, STORE_EN))
        facts = [('Type', 'direct link, no discount code'), ('Price', 'the store price — nothing added by us'),
                 ('Sells', 'rugs, gifts and prayer garments'), ('Ordering', 'on the store, and payment happens there'),
                 ('Shipping and returns', 'the store responsibility, published on its site')]
        steps = ['Press the “Open the Zukhrf store” button above.', 'Pick the piece from the store sections (rugs · gifts · prayer garments).',
                 'Read the size in centimetres and the backing on the product page.', 'Read shipping and returns before paying, then finish the order at the store.']
        h2_facts, h2_steps, h2_about, h2_before, h2_faq = 'In short', 'How to order', 'What the store sells', 'Before you pay', 'Common questions'
        about = ('<p>Zukhrf presents itself as a Saudi brand for rugs, gifts and luxury prayer garments. Its catalogue '
                 'shows prayer rugs in different designs, sets that pair a rug with an embroidered prayer garment, and '
                 'gifts from the same family. Those sections are written on the store itself.</p>'
                 '<p>We do not sell, ship or take money. This page takes you to the store, and buying, payment and delivery '
                 'all happen there.</p>')
        before = ['<li>The size in centimetres, which is not in the product name.</li>', '<li>The backing: anti-slip or plain fabric.</li>',
                  '<li>Delivery time and fee for your city, from the shipping page.</li>', '<li>The exchange policy, and if it is a gift watch the timing.</li>',
                  '<li>Whether the set includes the garment or is the rug only.</li>']
        faq = [(q_en, a_en) for q_ar, q_en, a_ar, a_en in FAQ]
        art = ('<p class="store-art"><a class="btn-ghost" href="%s/en/articles/%s">Read the full guide: choosing a prayer rug</a></p>' % (SITE, SLUG))

    facts_html = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in facts)
    steps_html = ''.join('<li>%s</li>' % x for x in steps)
    before_html = ''.join(before)
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    return ('''<section class="phero phero-store" data-store="%(slug)s">
<div class="wrap">
  %(crumbs)s
  <div class="phero-head"><h1>%(h1)s</h1></div>
  <p class="lead">%(lead)s</p>
  %(meta)s
  %(fine)s
</div>
</section>
<div class="wrap narrow">
  <p class="store-art">%(btn)s</p>
  %(art)s
  <h2>%(h2_facts)s</h2>
  <dl class="facts">%(facts)s</dl>
  <h2>%(h2_steps)s</h2>
  <ol class="steps">%(steps)s</ol>
  <h2>%(h2_about)s</h2>
  %(about)s
  <h2>%(h2_before)s</h2>
  <ul>%(before)s</ul>
  <h2>%(h2_faq)s</h2>
  %(faq)s
</div>
''' % {'slug': SLUG, 'crumbs': crumbs, 'h1': h1, 'lead': lead, 'meta': meta, 'fine': fine,
       'btn': btn, 'art': art, 'h2_facts': h2_facts, 'facts': facts_html, 'h2_steps': h2_steps,
       'steps': steps_html, 'h2_about': h2_about, 'about': about, 'h2_before': h2_before,
       'before': before_html, 'h2_faq': h2_faq, 'faq': faq_html})


def main():
    for ar, base in ((True, 'airalo.html'), (False, 'en/airalo.html')):
        src = io.open(os.path.join(ROOT, base), encoding='utf-8').read()
        cut = src.index('<section class="phero phero-store"')
        tail = src.index('<!-- site-articles:start -->')
        prefix, suffix = src[:cut], src[tail:]
        out = head(ar, prefix) + body(ar) + suffix
        rel = ('%s.html' % SLUG) if ar else ('en/%s.html' % SLUG)
        io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(out)
        print('wrote', rel, len(out))


if __name__ == '__main__':
    main()
