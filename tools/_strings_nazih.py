import re, json

files = ['nazih.html', 'en/nazih.html', 'articles/nazih.html']
pats = [r'نزيه متاح من الرابط أدناه[^<]*', r'لا يوجد كود على الصفحة الآن[^<]*',
        r'لا يوجد كود يعمل الآن[^<]*', r'افتح المتجر من الرابط الموجود[^<]*',
        r'الرابط هنا يفتح المتجر[^"<]*', r'تعرض الصفحة رابط المتجر بدون كود[^"<]*',
        r'Nazih is available through the link below[^<]*', r'No working code right now[^<]*',
        r'The link opens the store through the programme[^<]*',
        r'the store link only[^"<]*', r'is not published and the page carries[^"<]*',
        r'"availability": "[^"]*"']
for f in files:
    s = open('/workspace/kv4/' + f, encoding='utf-8').read()
    print('=====', f)
    for p in pats:
        for m in re.finditer(p, s):
            print('   [%s] %s' % (p[:22], re.sub(r'\s+', ' ', m.group(0))[:150]))
    # anchors
    for m in re.finditer(r'<a class="btn-coupon"[^>]*2ee85612[^>]*>.*?</a>', s, re.S):
        print('   ANCHOR:', re.sub(r'\s+', ' ', m.group(0))[:230])
