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
SLUG = 'noon-egypt'
STORE_AR = 'نون مصر'
STORE_EN = 'noon Egypt'
SITE_STORE = 'https://www.noon.com/egypt-ar/'
LINK_AR = 'https://s.noon.com/QmKpUbycRrQ'
LINK_EN = 'https://s.noon.com/QmKpUbycRrQ'

TITLE_AR = 'نون مصر: الشراء من نون بدون كود خصم | الكود الصح'
TITLE_EN = 'noon Egypt: shopping noon without a code'
DESC_AR = ('نون مصر بدون كود خصم: كود 34MN8 اتشال ٣١ ديسمبر ٢٠٢٦، والصفحة بقت دليل شراء من نون '
           'بلينك مباشر وإيه اللي تراجعه قبل الدفع.')
DESC_EN = ('noon Egypt without a discount code: 34MN8 was retired on 31 December 2026. A guide to buying '
           'from noon through a direct link and what to check before you pay.')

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
        h1 = 'نون مصر: الشراء من نون بدون كود خصم'
        lead = ('كود <b>34MN8</b> اللي كنا بنعرضه على نون مصر <b>اتشال</b> — الشبكة سحبته في ٣١ ديسمبر ٢٠٢٦. '
                'الصفحة دي بقت دليل شراء من نون مصر بلينك مباشر، من غير كود ومن غير وعود بخصم.')
        crumbs = ('<p class="crumbs"><a href="%s/">الرئيسية</a> &larr; <a href="%s/egypt">مصر</a> &larr; %s '
                  '<a class="lang-switch" href="%s/en/%s" hreflang="en" lang="en"><span class="ls-tgt" lang="en">English</span></a></p>'
                  % (SITE, SITE, STORE_AR, SITE, SLUG))
        meta = '<p class="meta-row"><span>لينك بدون كود</span><span>آخر تحديث <b>٢٠٢٦-١٢-٣١</b></span></p>'
        fine = '<p class="fine">لو اشتريت من الرابط اللي فوق، الشراء بيتم عن طريقنا — والسعر هو نفسه سعر نون، من غير أي زيادة.</p>'
        btn = ('<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
               '<span class="bc-1">افتح نون مصر</span><span class="bc-2">بيفتح المتجر في تبويب جديد — من غير كود</span></button>' % (LINK_AR, STORE_AR))
        facts = [('الكود', 'مفيش كود خصم من عندنا لنون مصر دلوقتي — 34MN8 اتشال ٣١ ديسمبر ٢٠٢٦'),
                 ('السعر', 'نفس سعر نون — مفيش زيادة من عندنا'),
                 ('الطلب', 'على نون مباشرة، والدفع والشحن هناك'),
                 ('التوصيل', 'بتحدده نون حسب المدينة، وبيظهر قبل الدفع'),
                 ('الاسترجاع', 'سياسة نون نفسها، ومكتوبة على موقعهم')]
        steps = ['اضغط زر «افتح نون مصر» فوق.', 'اختار القسم أو ابحث عن المنتج اللي عايزه.',
                 'اتأكد من البائع (نون نفسه ولا بائع تالت) قبل ما تكمل.', 'راجع الإجمالي والشحن في صفحة الدفع، وأكمل الطلب على نون.']
        h2_facts, h2_steps, h2_about, h2_before, h2_faq = 'باختصار', 'طريقة الشراء', 'إيه اللي حصل للكود', 'قبل ما تدفع', 'أسئلة بتتكرر'
        about = ('<p>كنا بنعرض كود <b>34MN8</b> على صفحة نون مصر، وكان متحقق في سلات مصرية حقيقية. الشبكة اللي بتدير الكود '
                 '(DCM) سحبته في ٣١ ديسمبر ٢٠٢٦، والكود بقى مش شغال — فشلناه من الموقع في نفس اليوم بدل ما نسيب صفحة '
                 'بتعرض كود مش بيعمل حاجة.</p>'
                 '<p>الصفحة بقت دليل شراء من نون مصر: بنوصلك للمتجر بلينك، والشراء والدفع والشحن كلهم على نون. لو رجع كود '
                 'تاني لنون مصر واتأكد في سلة، هنكتبه هنا في نفس اليوم.</p>')
        before = ['<li>البائع: نون نفسه ولا بائع تالت؟ ده بيفرق في الشحن والاسترجاع.</li>',
                  '<li>الشحن والتوصيل لمدينتك، وبيظهر في صفحة الدفع.</li>',
                  '<li>سعر المنتج قبل وبعد أي عرض تلقائي من نون.</li>',
                  '<li>سياسة الاسترجاع للمنتج ده تحديدًا — فيه أصناف مستثناة.</li>',
                  '<li>إنك بتدفع على نون، ومفيش أي بيانات دفع بتوصلنا.</li>']
        faq = [('فيه كود خصم لنون مصر؟', 'مفيش كود من عندنا دلوقتي. الكود القديم 34MN8 اتشال ٣١ ديسمبر ٢٠٢٦ وبقى مش شغال.'),
               ('ليه شلتوه؟', 'لأن الشبكة سحبته من حسابنا، والكود مش بيعمل خصم. إحنا مش بنسيب كود مش شغال على الموقع.'),
               ('هيرجع كود تاني؟', 'لو رجع كود واتأكد في سلة حقيقية، هنكتبه على الصفحة دي في نفس اليوم.'),
               ('بتكسبوا إزاي من الصفحة دي؟', 'بلينك تتبّع: لو اشتريت من الزرار، نون بيدفع لنا عمولة. السعر اللي بتدفعه ما بيتغيّرش.')]
        art = '<p class="store-art"><a class="btn-ghost" href="%s/articles/%s">اقرأ: إزاي تتأكد من أي كود قبل ما تدفع</a></p>' % (SITE, SLUG)
    else:
        h1 = 'noon Egypt: shopping noon without a discount code'
        lead = ('The <b>34MN8</b> code we used to list for noon Egypt has been <b>pulled</b> — the network retired it on '
                '31 December 2026. This page is now a guide to shopping noon Egypt through a direct link, with no code '
                'and no discount promises.')
        crumbs = ('<p class="crumbs"><a href="%s/en">Home</a> &larr; <a href="%s/en/egypt">Egypt</a> &larr; %s '
                  '<a class="lang-switch" href="%s/%s" hreflang="ar" lang="ar"><span class="ls-tgt" lang="ar">عربي</span></a></p>'
                  % (SITE, SITE, STORE_EN, SITE, SLUG))
        meta = '<p class="meta-row"><span>Link, no code</span><span>Last updated <b>2026-12-31</b></span></p>'
        fine = '<p class="fine">If you buy from the link above, the purchase comes through us — and the price is the noon price, with nothing added.</p>'
        btn = ('<button class="btn-coupon" type="button" data-coupon data-open="%s" data-name="%s">'
               '<span class="bc-1">Open noon Egypt</span><span class="bc-2">Opens the store in a new tab — no code</span></button>' % (LINK_EN, STORE_EN))
        facts = [('Code', 'no discount code from us for noon Egypt right now — 34MN8 was retired on 31 December 2026'),
                 ('Price', 'the noon price — nothing added by us'),
                 ('Ordering', 'on noon, and payment and delivery happen there'),
                 ('Delivery', 'set by noon for your city, and shown before payment'),
                 ('Returns', 'noon own policy, published on its site')]
        steps = ['Press the “Open noon Egypt” button above.', 'Pick a section or search for the product you want.',
                 'Check the seller (noon itself or a third-party seller) before you continue.', 'Review the total and delivery on the payment page, then finish the order at noon.']
        h2_facts, h2_steps, h2_about, h2_before, h2_faq = 'In short', 'How to buy', 'What happened to the code', 'Before you pay', 'Common questions'
        about = ('<p>We used to list the <b>34MN8</b> code on the noon Egypt page, and it had been checked in real Egyptian '
                 'carts. The network that runs the code (DCM) retired it on 31 December 2026 and it no longer works — so we '
                 'took it off the site the same day rather than keep a page showing a code that does nothing.</p>'
                 '<p>The page is now a guide to shopping noon Egypt: we take you to the store through a link, and buying, '
                 'payment and delivery all happen at noon. If another code comes back and is checked in a cart, it goes on '
                 'this page the same day.</p>')
        before = ['<li>The seller: noon itself or a third party? It changes delivery and returns.</li>',
                  '<li>Delivery to your city, shown on the payment page.</li>',
                  '<li>The price before and after any automatic noon offer.</li>',
                  '<li>The return policy for that specific item — some categories are excluded.</li>',
                  '<li>That you pay at noon, and no payment data reaches us.</li>']
        faq = [('Is there a noon Egypt discount code?', 'None from us right now. The old 34MN8 code was retired on 31 December 2026 and no longer works.'),
               ('Why did you remove it?', 'Because the network pulled it from our account and it no longer discounts. We do not leave a dead code on the site.'),
               ('Will another code come?', 'If one comes back and is checked in a real cart, it goes on this page the same day.'),
               ('How do you earn from this page?', 'Through a tracked link: if you buy from the button, noon pays us a commission. The price you pay does not change.')]
        art = '<p class="store-art"><a class="btn-ghost" href="%s/en/articles/%s">Read: how to check any code before you pay</a></p>' % (SITE, SLUG)

    facts_html = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, v) for k, v in facts)
    steps_html = ''.join('<li>%s</li>' % x for x in steps)
    before_html = ''.join(before)
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    return ('''<section class="phero phero-store" data-store="noon-egypt">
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
''' % {'crumbs': crumbs, 'h1': h1, 'lead': lead, 'meta': meta, 'fine': fine,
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
