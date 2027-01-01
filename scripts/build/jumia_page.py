#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يبني /jumia و /en/jumia — صفحة لينك شراء لجوميا مصر (بدون كود).

المواصفات: jumia-page-spec.md من main ٣١ ديسمبر ٢٠٢٦.
الهيكل (head + chrome + footer) متاخد من صفحة لينك موجودة عشان يفضل نفس الشكل،
والمحتوى مبني من المواصفات. مفيش كود، مفيش سعر، مفيش اسم شبكة، مفيش JSON-LD من نوع Offer.
"""
import io
import json
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
LINK = 'https://jforce.jumia.com.eg/s/1EDVe9e'
DATE_AR = '٢٠٢٦-١٢-٣١'

FAQ_AR = [
    ('هل فيه كود خصم جوميا؟',
     'لأ. الحملة دي لينك شراء مش كود. لو حطيت كود خصم في السلة، الطلب مش بيتحسب لنا بيه عمولة، فالأفضل تكمّل من غير كود.'),
    ('هل بسعر أعلى لما أشتري من اللينك؟',
     'لأ. بتدفع نفس السعر اللي جوميا بتعرضه. إحنا بناخد عمولتنا من جوميا، مش منك.'),
    ('إمتى بتتحسب العمولة؟',
     'بعد ما الطلب يتسلّم وتخلص فترة الإرجاع: ١٤ يوم للملابس والأزياء، و٣٠ يوم للأجهزة الكهربائية.'),
]
FAQ_EN = [
    ('Is there a Jumia discount code?',
     'No. This campaign is a buy link, not a code. If you enter a promo code in the cart, the order does not count for us, so it is better to check out without one.'),
    ('Do I pay more when I buy through the link?',
     'No. You pay the price Jumia shows. Our commission comes from Jumia, not from you.'),
    ('When is the commission counted?',
     'After the order is delivered and the return window closes: 14 days for clothing and fashion, 30 days for electrical appliances.'),
]

DETAILS_AR = [
    ('نوع العرض', 'لينك شراء (بدون كود خصم)'),
    ('السعر', 'نفس سعر جوميا — بدون زيادة مننا'),
    ('البلد', 'مصر'),
    ('طريقة الحساب', 'الطلب لازم يبدأ من اللينك اللي في الصفحة دي'),
    ('مدة العرض', 'مفتوح، مفيش تاريخ انتهاء منشور'),
]
DETAILS_EN = [
    ('Offer type', 'Buy link (no discount code)'),
    ('Price', 'The same Jumia price, with nothing added by us'),
    ('Country', 'Egypt'),
    ('How the order is counted', 'The order has to start from the link on this page'),
    ('Offer period', 'Open-ended, with no published end date'),
]

STEPS_AR = [
    'اضغط زر «افتح جوميا واشترِ» فوق.',
    'هيتفتح موقع جوميا الرسمي في تبويب جديد.',
    'اختار المنتجات اللي عايزها وضيفها للسلة.',
    'كمّل الطلب على جوميا عادي.',
    '<b>متكتبش كود خصم في السلة</b> — الطلب اللي فيه كود خصم أو اللي جاي من عرض Flash Sale مش بيتحسب لنا بيه عمولة.',
]
STEPS_EN = [
    'Tap the "Open Jumia and shop" button above.',
    'The official Jumia site opens in a new tab.',
    'Pick what you want and add it to the cart.',
    'Check out on Jumia as usual.',
    '<b>Do not enter a promo code in the cart</b> — an order that uses a promo code, or comes from a Flash Sale item, does not count for us.',
]

TERMS_AR = [
    'مفيش كود خصم على جوميا في الحملة دي، والصفحة دي لينك شراء بس.',
    'إحنا بناخد عمولة من جوميا على الطلبات اللي بتبدأ من اللينك هنا، والسعر اللي بتدفعه هو سعر جوميا نفسه.',
    '<b>العمولة مش بتتضاف على الطلبات اللي بتستخدم كود خصم ترويجي أو اللي جاية من عروض Flash Sale</b> — دي قاعدة من جوميا نفسها، وعلشان كده بنقولك متستخدمش كود.',
    'العمولة بتوصلنا من جوميا في صورة <b>قسائم شراء (Voucher) جوه جوميا، مش كاش</b>، والقسيمة صلاحيتها ٤٥ يوم.',
    'الأسعار والإتاحة بتتغير على جوميا في أي وقت، والسعر النهائي هو اللي في صفحة الدفع.',
    'الإرجاع والاستبدال بسياسة جوميا، مش مننا.',
    'الدفع بيتم على جوميا مباشرة، وإحنا مش بناخد أي بيانات دفع.',
]
TERMS_EN = [
    'There is no discount code for Jumia in this campaign; this page is a buy link only.',
    'We earn a commission from Jumia on orders that start from the link here, and the price you pay is Jumia\'s own.',
    '<b>No commission is paid on orders that use a promotional code or that come from Flash Sale offers</b> — that is Jumia\'s own rule, which is why we tell you not to use a code.',
    'The commission reaches us as <b>Jumia vouchers inside Jumia, not cash</b>, and each voucher is valid for 45 days.',
    'Prices and availability change on Jumia at any time, and the final price is the one on the checkout page.',
    'Returns and exchanges follow Jumia\'s policy, not ours.',
    'Payment happens on Jumia directly, and we never see your payment details.',
]


def head_for(lang):
    if lang == 'ar':
        title = 'جوميا مصر — اشترِ من لينك الشراء | الكود الصح'
        desc = ('صفحة لينك شراء لجوميا مصر: مفيش كود خصم هنا. بتشتري من اللينك بالسعر نفسه، '
                'وإحنا بناخد عمولة من جوميا.')
        canon, alt = SITE + '/jumia', SITE + '/en/jumia'
    else:
        title = 'Jumia Egypt — Buy Through Our Link | AlKod AlSah'
        desc = ('A buy-link page for Jumia Egypt: no discount code here. You shop through the link '
                'at the same price, and we earn a commission from Jumia.')
        canon, alt = SITE + '/en/jumia', SITE + '/jumia'
    faq = FAQ_AR if lang == 'ar' else FAQ_EN
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "الرئيسية" if lang == 'ar' else "Home", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "جوميا مصر" if lang == 'ar' else "Jumia Egypt", "item": canon}]},
        {"@type": "WebPage", "@id": canon, "url": canon, "name": title,
         "inLanguage": lang, "dateModified": '2026-12-31',
         "isPartOf": {"@id": SITE + '/#website'}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    ]}
    return title, desc, canon, alt, json.dumps(schema, ensure_ascii=False)


def build(lang):
    src = (ROOT + '/temu.html') if lang == 'ar' else (ROOT + '/en/temu.html')
    s = io.open(src, encoding='utf-8').read()
    title, desc, canon, alt, schema = head_for(lang)
    self_url = SITE + ('/jumia' if lang == 'ar' else '/en/jumia')

    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1, flags=re.S)
    s = re.sub(r'(<meta name="description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<link rel="canonical" href=")[^"]*(")', lambda m: m.group(1) + self_url + m.group(2), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">', '<link rel="alternate" hreflang="ar" href="%s/jumia">' % SITE, s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', '<link rel="alternate" hreflang="en" href="%s/en/jumia">' % SITE, s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', '<link rel="alternate" hreflang="x-default" href="%s/en/jumia">' % SITE, s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + self_url + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + title + m.group(2), s, count=1)
    s = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'<script type="application/ld\+json">.*?</script>', '<script type="application/ld+json">%s</script>' % schema, s, count=1, flags=re.S)

    if lang == 'ar':
        h1 = 'جوميا مصر — لينك الشراء'
        lead = ('جوميا مصر مفيهاش كود خصم في الحملة دي، فمفيش كود هنا. اللينك اللي تحت بينقلك على موقع جوميا الرسمي، '
                'وبتشتري منه بالسعر نفسه، وإحنا بناخد عمولة من جوميا على الشراء من غير ما تدفع انت أكتر.')
        badge = 'لينك شراء · بدون كود · آخر تحديث %s' % DATE_AR
        cta = 'افتح جوميا واشترِ'
        under = 'يفتح موقع جوميا في تبويب جديد.'
        h = ['تفاصيل العرض', 'طريقة الشراء', 'شروط وملاحظات', 'أسئلة شائعة']
        details, steps, terms, faq = DETAILS_AR, STEPS_AR, TERMS_AR, FAQ_AR
    else:
        h1 = 'Jumia Egypt — Buy Through Our Link'
        lead = ('Jumia Egypt has no discount code in this campaign, so there is no code here. The link below '
                'takes you to the official Jumia site. You buy at the same price, and we earn a commission '
                'from Jumia at no extra cost to you.')
        badge = 'Buy link · no code · last updated 2026-12-31'
        cta = 'Open Jumia and shop'
        under = 'Opens the Jumia site in a new tab.'
        h = ['Offer details', 'How to buy', 'Terms and notes', 'Common questions']
        details, steps, terms, faq = DETAILS_EN, STEPS_EN, TERMS_EN, FAQ_EN

    rows = ''.join('<tr><th>%s</th><td>%s</td></tr>' % (k, v) for k, v in details)
    steps_html = ''.join('<li>%s</li>' % x for x in steps)
    terms_html = ''.join('<li>%s</li>' % x for x in terms)
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    links = ('<p><a href="%s/egypt">%s</a> · <a href="%s/commission-disclosure">%s</a></p>'
             % (SITE, 'مصر' if lang == 'ar' else 'Egypt', SITE,
                'إفصاح العمولة' if lang == 'ar' else 'Commission disclosure'))

    body = f'''<section class="phero phero-store"><div class="wrap narrow">
  <div class="phero-head"><h1>{h1}</h1></div>
  <p class="lead">{lead}</p>
  <p class="rail-note">{badge}</p>
  <p class="cta-row"><a class="btn btn-coupon" href="{LINK}" target="_blank" rel="sponsored nofollow noopener">{cta}</a></p>
  <p class="cl-note">{under}</p>
</div></section>
<div class="wrap narrow">
  <h2>{h[0]}</h2>
  <div class="cl-wrap"><table class="cl"><tbody>{rows}</tbody></table></div>
  <h2>{h[1]}</h2>
  <ol>{steps_html}</ol>
  <h2>{h[2]}</h2>
  <ul>{terms_html}</ul>
  <h2>{h[3]}</h2>
  {faq_html}
  {links}
</div>
'''
    i = s.find('<section class="phero')
    j = s.find('<footer class="site-foot">')
    s = s[:i] + body + s[j:]
    out = (ROOT + '/jumia.html') if lang == 'ar' else (ROOT + '/en/jumia.html')
    io.open(out, 'w', encoding='utf-8').write(s)
    print('wrote', out)


build('ar')
build('en')
