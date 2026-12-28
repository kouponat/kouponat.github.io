# -*- coding: utf-8 -*-
"""٢٨ ديسمبر ٢٠٢٦: نزيه (nazih.sa) بيرد ٥٠٣ وصفحة مش صفحته.
شيل لينك المتجر من التلات صفحات، سيب المحتوى، وحُط سطر واضح بالحالة."""
import re

DOWN_AR = ('<p class="coupon-hint"><strong>المتجر واقف مؤقتًا.</strong> فحصنا nazih.sa يوم ٢٨ ديسمبر ٢٠٢٦ '
           'وهو بيرد خطأ ٥٠٣ وصفحة مش صفحة المتجر، فشلنا اللينك من الصفحة. مفيش كود متاح لحد ما المتجر يرجع '
           'ونفحصه تاني.</p>')
DOWN_EN = ('<p class="coupon-hint"><strong>The store is down right now.</strong> We checked nazih.sa on '
           '28 December 2026: it returns a 503 and a page that is not the store, so the link is removed '
           'from this page. No code is available until the store comes back and we test again.</p>')

EDITS = {
    'nazih.html': [
        (r'<a class="btn-coupon" href="https://www\.linkaraby\.com/scripts/2xch8l8dq0\?a_aid=664d0203263e9&a_bid=2ee85612"[^>]*>.*?</a>', DOWN_AR),
        ('نزيه متاح من الرابط أدناه. الكود الذي كان على برنامج المتجر أُزيل من الصفحة لأنه لم يتأكد في سلة حقيقية. تعرض الصفحة الآن المتجر والرابط فقط، وهذا أوضح من كود لم يتأكد.',
         'المتجر واقف مؤقتًا. الكود الذي كان على برنامج المتجر أُزيل من الصفحة لأنه لم يتأكد في سلة حقيقية، واللينك اتشال كمان يوم ٢٨ ديسمبر ٢٠٢٦ لأن المتجر بيرد خطأ ٥٠٣. مفيش لينك ومفيش كود لحد ما يرجع ونفحصه تاني.'),
        ('لا يوجد كود على الصفحة الآن، والرابط يفتح المتجر في تبويب جديد.',
         'مفيش كود على الصفحة، ومفيش لينك للمتجر لحد ما يرجع.'),
        ('لا يوجد كود يعمل الآن — الصفحة تعرض رابط المتجر فقط',
         'لا يوجد كود يعمل الآن — والمتجر واقف مؤقتًا'),
        ('افتح المتجر من الرابط الموجود في الصفحة، وإذا ظهر عندك كود على صفحة المتجر نفسه فاستخدمه.',
         'المتجر واقف مؤقتًا: فحصنا nazih.sa يوم ٢٨ ديسمبر ٢٠٢٦ وردّ خطأ ٥٠٣، فشلنا اللينك. أول ما يرجع نفحص الكود تاني ونرجّع الاتنين.'),
        ('الرابط هنا يفتح المتجر، ويُحسب الطلب لنا من الضغطة.',
         'المتجر واقف مؤقتًا، فشلنا لينكه من الصفحة يوم ٢٨ ديسمبر ٢٠٢٦ لحد ما يرجع.'),
        ('تعرض الصفحة رابط المتجر بدون كود حتى يتأكد أحد الأكواد.',
         'الصفحة بدون لينك للمتجر مؤقتًا لأنه بيرد خطأ ٥٠٣.'),
    ],
    'en/nazih.html': [
        (r'<a class="btn-coupon" href="https://www\.linkaraby\.com/scripts/2xch8l8dq0\?a_aid=664d0203263e9&amp;a_bid=2ee85612"[^>]*>.*?</a>', DOWN_EN),
        ('Nazih is available through the link below. The code the store\'s programme listed was removed from this page because it was never confirmed in a real cart. The page now shows the store and the link only, which is clearer than a code we could not confirm.',
         'The store is down right now. The code the store\'s programme listed was removed from this page because it was never confirmed in a real cart, and the link came off too on 28 December 2026 because the store returns a 503. No link and no code until it comes back and we test again.'),
        ('No working code right now. The page carries the store link only',
         'No working code right now — and the store is down'),
        ('The link opens the store through the programme, and we earn a commission on the order.',
         'The store link is off this page while the store is down.'),
        ('is not published and the page carries the store link only.',
         'is not published, and the store link is off the page while the store returns a 503.'),
    ],
    'articles/nazih.html': [
        (r'<a class="btn-coupon" href="https://www\.linkaraby\.com/scripts/2xch8l8dq0\?a_aid=664d0203263e9&a_bid=2ee85612"[^>]*>.*?</a>', DOWN_AR),
    ],
}

for f, edits in EDITS.items():
    p = '/workspace/kv4/' + f
    s = open(p, encoding='utf-8').read()
    for old, new in edits:
        if old.startswith('<a class='):
            n = len(re.findall(old, s, re.S))
            s2 = re.sub(old, new, s, flags=re.S)
        else:
            n = s.count(old)
            s2 = s.replace(old, new)
        if n == 0:
            print('!! NOT FOUND in %s: %s' % (f, old[:70]))
        s = s2
    s = s.replace('"availability": "https://schema.org/InStock"', '"availability": "https://schema.org/OutOfStock"')
    open(p, 'w', encoding='utf-8').write(s)
    left = len(re.findall(r'2ee85612', s))
    print('%s: tracking links left = %d' % (f, left))
