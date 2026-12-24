#!/usr/bin/env python3
"""Build egypt.html from the same chrome as the other country pages."""
import io, os, re

ROOT = '/workspace/kouponat-fix'
kw = open(os.path.join(ROOT, 'kuwait.html'), encoding='utf-8').read()

# --- reuse head chrome (everything from <!doctype> to </head>), rebuild the variable parts
head = kw.split('</head>')[0]
# swap title/description/canonical/og/twitter/ld/json
TITLE = 'كوبونات مصر وأكواد خصم متاجرها ٢٠٢٦ | كوبونات الخليج'
DESC = ('متاجر تذكر مصر في صفحة الشحن أو في نطاق حملتها ٢٠٢٦: شي إن وديرمازون وإيوا وأجودا وإيرالو. '
        'لا كود منشور لمصر على هذه الصفحة، فكل بطاقة رابط، وما لا تذكره صفحة المتجر لا نكتبه.')
URL = 'https://kouponat.pages.dev/egypt'
OG = 'https://kouponat.pages.dev/img/og/egypt.jpg'

def sub1(pattern, repl, s, flags=0):
    out, n = re.subn(pattern, repl, s, count=1, flags=flags)
    assert n == 1, pattern
    return out

head = sub1(r'<title>.*?</title>', '<title>' + TITLE + '</title>', head, re.S)
head = sub1(r'<meta name="description" content="[^"]*">',
            '<meta name="description" content="' + DESC + '">', head)
head = sub1(r'<link rel="canonical" href="[^"]*">',
            '<link rel="canonical" href="' + URL + '">', head)
head = sub1(r'<meta property="og:title" content="[^"]*">',
            '<meta property="og:title" content="' + TITLE + '">', head)
head = sub1(r'<meta property="og:description" content="[^"]*">',
            '<meta property="og:description" content="' + DESC + '">', head)
head = sub1(r'<meta property="og:url" content="[^"]*">',
            '<meta property="og:url" content="' + URL + '">', head)
head = sub1(r'<meta property="og:image" content="[^"]*">',
            '<meta property="og:image" content="' + OG + '">', head)
head = sub1(r'<meta name="twitter:image" content="[^"]*">',
            '<meta name="twitter:image" content="' + OG + '">', head)
head = sub1(r'<meta name="twitter:title" content="[^"]*">',
            '<meta name="twitter:title" content="' + TITLE + '">', head)
head = sub1(r'<meta name="twitter:description" content="[^"]*">',
            '<meta name="twitter:description" content="' + DESC + '">', head)

import json
ld = {"@context": "https://schema.org", "@graph": [
    {"@type": "CollectionPage", "@id": URL + "#page", "url": URL,
     "name": "كوبونات مصر", "description": DESC, "inLanguage": "ar",
     "isPartOf": {"@id": "https://kouponat.pages.dev/#website"}},
    {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": "https://kouponat.pages.dev/"},
        {"@type": "ListItem", "position": 2, "name": "كوبونات مصر", "item": URL}]},
    {"@type": "ItemList", "name": "متاجر تذكر مصر", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "url": "https://kouponat.pages.dev/" + s}
        for i, (n, s) in enumerate([
            ("شي إن", "shein"), ("ديرمازون", "dermazon"), ("إيوا", "eyewa"),
            ("أجودا", "agoda"), ("Airalo", "airalo")])]}]}
head = re.sub(r'<script type="application/ld\+json">.*?</script>',
              '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>',
              head, count=1, flags=re.S)

B = 'https://kouponat.pages.dev'

CARDS = [
    dict(page='shein', logo='img/shein-logo.svg', logo_w=200, logo_h=96, alt='شعار شي إن',
         name='شي إن', line='بدون كود — الرابط فقط',
         note='تشحن وتشغّل عروضها في السعودية والإمارات ومصر والبحرين وعمان وقطر',
         verify='<span class="rail-verified">صفحة المتجر · آخر تحديث <span class="rv-date">٢٠٢٦-١٢-٢٠</span></span>',
         foot='<span class="rc-nocode">رابط المتجر بدون كود</span>'),
    dict(page='dermazon', logo='img/dermazon-logo.webp', logo_w=200, logo_h=96, alt='شعار ديرمازون',
         name='ديرمازون', line='رابط المتجر بدون كود',
         note='صفحة الشحن تذكر مصر والكويت وعمان وقطر والبحرين والعراق والأردن، وتستثني الإمارات والسعودية',
         verify='<span class="rail-verified"><span class="rv-tick" aria-hidden="true">✓</span>تحقق من موقع المتجر</span>',
         foot='<span class="rc-nocode">رابط المتجر بدون كود</span>'),
    dict(page='eyewa', logo=None, name='إيوا Eyewa',
         line='نظارات طبية وشمسية — بدون كود منشور',
         note='صفحة الشحن: «We deliver across all major cities in the GCC region and Egypt»',
         verify='<span class="rail-verified"><span class="rv-tick" aria-hidden="true">✓</span>تحقق من صفحة الشحن</span>',
         foot='<a class="show-code" href="https://dorinebeaumont.com/g/5brfq9vg0ia4d1f33c52b7da7466f8/?ulp=https%3A%2F%2Fwww.eyewa.com%2Fsa-en%2F" target="_blank" rel="sponsored nofollow noopener">شوف العرض</a>'),
    dict(page='agoda', logo='img/agoda-logo.svg', logo_w=140, logo_h=72, alt='شعار أجودا',
         name='أجودا', line='حجز فنادق — بدون كود',
         note='الحملة مسجّلة على مصر إضافة إلى دول الخليج · الحجز من الرابط الرسمي، والسعر نفسه',
         verify='<span class="rail-verified"><span class="rv-tick" aria-hidden="true">✓</span>تحقق من صفحة الحملة</span>',
         foot='<a class="show-code" href="https://go.urtrackinglink.com/aff_c?offer_id=252&amp;aff_id=170265" target="_blank" rel="sponsored nofollow noopener">شوف العرض</a>'),
    dict(page='airalo', logo='img/airalo-logo.webp', logo_w=236, logo_h=68, alt='شعار Airalo',
         name='Airalo', line='شرائح eSIM للسفر — بدون كود',
         note='مصر في قائمة البلاد · الشراء من الرابط الرسمي',
         verify='<span class="rail-verified"><span class="rv-tick" aria-hidden="true">✓</span>تحقق من صفحة المتجر</span>',
         foot='<a class="show-code" href="https://go.urtrackinglink.com/aff_c?offer_id=799&amp;aff_id=170265" target="_blank" rel="sponsored nofollow noopener">شوف العرض</a>'),
]

def thumb(c):
    if c.get('logo'):
        inner = ('<span class="logo-plate"><img src="%s/%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async"></span>'
                 % (B, c['logo'], c['alt'], c['logo_w'], c['logo_h']))
    else:
        inner = '<span class="logo-plate"><span class="mark">إيوا</span></span>'
    return '<div class="thumb">%s</div>' % inner

cards = '\n'.join(
    '''<div class="rail-card">
  <a class="rc-link" href="{B}/{page}">
  {thumb}
  <div class="rail-body"><h3>{name}</h3>
    <p class="rail-line">{line}</p>
    <span class="rail-note">{note}</span>    {verify}
  </div></a>
  <div class="rc-foot">{foot}</div>
</div>'''.format(B=B, page=c['page'], thumb=thumb(c), name=c['name'], line=c['line'],
                 note=c['note'], verify=c['verify'], foot=c['foot'])
    for c in CARDS)

body = '''<body class="">
<header class="site-head" id="top"><div class="wrap">
  <a class="brand" href="{B}/" aria-label="كوبونات الخليج — أكواد خصم متاجر السعودية والإمارات"><img class="brand-lockup" src="{B}/img/lockup-light.svg" alt="كوبونات الخليج" width="1647" height="382"></a>
  <nav class="head-nav">
    <a href="{B}/">المتاجر</a><a href="{B}/articles">المقالات</a><a href="{B}/about">عن الموقع</a>
  </nav>
</div></header>
<section class="hero cat-hero"><div class="wrap">
  <p class="crumbs"><a href="{B}/">الرئيسية</a> ← كوبونات مصر</p>
  <h1>كوبونات مصر وأكواد الخصم</h1>
  <p class="hero-sub">المتاجر التي تذكر مصر في صفحة الشحن أو في نطاق حملتها، لا حسب تخمين. لا كود منشور لمصر على هذه الصفحة، فكل بطاقة هنا رابط، وما لا تذكره صفحة المتجر لا نكتبه.</p>
</div></section>
<div class="wrap" id="stores"><div class="rail-head"><h2>متاجر تذكر مصر</h2></div></div>
<div class="cat-grid">
{cards}
</div>
<div class="wrap narrow"><section class="panel reveal"><h2 class="mt0">الشحن والعملة في مصر</h2>
<p>العملة: الجنيه المصري (ج.م). كل متجر يحاسبك بعملة موقعه، والسعر النهائي يظهر في صفحة الدفع.</p>
<h3>ما تنشره المتاجر عن مصر</h3>
<ul class="terms"><li><strong>ديرمازون</strong> — سياسة الشحن تذكر مصر بالاسم مع الكويت وعمان وقطر والبحرين والعراق والأردن، وتستثني الإمارات والسعودية</li><li><strong>إيوا</strong> — صفحة الشحن تقول: «We deliver across all major cities in the GCC region and Egypt»، ومعها جدول رسوم لكل بلد</li><li><strong>شي إن</strong> — تشحن وتشغّل عروضها في السعودية والإمارات ومصر والبحرين وعمان وقطر</li><li><strong>أجودا</strong> — الحملة مسجّلة على مصر إضافة إلى دول الخليج، والحجز يتم من رابطها الرسمي</li><li><strong>Airalo</strong> — شرائح eSIM، ومصر في قائمة البلاد</li></ul>
<h3>رسوم الشحن إلى مصر</h3>
<p>لا ننشر رقمًا لرسوم الشحن إلى مصر: صفحات الشحن التي راجعناها تذكر مصر بلا جدول رسوم نستطيع نقله بالجنيه. الرسوم تظهر في صفحة الدفع عند المتجر.</p>
<h3>ملاحظة على هذه الصفحة</h3>
<p>نون له متجر في مصر، لكن كود نون غير مسجّل عليه ويُرفض هناك، فلم نضع له بطاقة هنا. ولا نكتب متجرًا في هذه الصفحة إلا إذا ذكر مصر بنفسه في صفحة الشحن أو في نطاق حملته.</p>
<h3>أسئلة شائعة</h3>
<ul class="terms"><li><strong>هل يوجد كود خصم يعمل في مصر؟</strong> لا كود منشور لمصر على هذه الصفحة. المتاجر التي تذكر مصر هنا تعمل بالرابط، والسعر الذي تدفعه هو سعر المتجر نفسه.</li><li><strong>هل يشحن ديرمازون إلى مصر؟</strong> نعم، سياسة الشحن تذكر مصر بالاسم، وتستثني الإمارات والسعودية.</li><li><strong>لماذا عدد المتاجر هنا أقل من صفحات الخليج؟</strong> لأن الصفحة تعرض فقط ما تذكره صفحة شحن المتجر أو نطاق حملته؛ ما لا يُذكر لا يُكتب.</li></ul>
</section></div>
<div class="wrap narrow">
  <section class="panel reveal"><h2 class="mt0">كيف تستخدم الرابط</h2>
  <p>اضغط على البطاقة: تفتح صفحة المتجر عندنا، ومنها الرابط الرسمي في تبويب جديد. أضف ما تريده في السلة، وراجع رسوم الشحن إلى مصر في صفحة الدفع قبل أن تؤكد الطلب. السعر الذي تدفعه هو سعر المتجر نفسه.</p></section>
</div>
'''.format(B=B, cards=cards)

foot = kw.split('<footer class="site-foot">')[1]
foot = '<footer class="site-foot">' + foot
# add Egypt to the footer country line
OLD = ('كوبونات حسب الدولة: <a href="https://kouponat.pages.dev/kuwait">الكويت</a> · '
       '<a href="https://kouponat.pages.dev/qatar">قطر</a> · '
       '<a href="https://kouponat.pages.dev/bahrain">البحرين</a> · '
       '<a href="https://kouponat.pages.dev/oman">عمان</a>')
NEW = OLD + ' · <a href="https://kouponat.pages.dev/egypt">مصر</a>'
assert OLD in foot
foot = foot.replace(OLD, NEW)

out = head + '</head>\n' + body + foot
open(os.path.join(ROOT, 'egypt.html'), 'w', encoding='utf-8').write(out)
print('wrote egypt.html', len(out), 'bytes')
