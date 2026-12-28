import urllib.request, time, re

for path in ['/nazih', '/en/nazih', '/articles/nazih']:
    u = 'https://kouponat.pages.dev' + path + '?nocache=%d' % int(time.time())
    r = urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Cache-Control': 'no-cache'})
    h = urllib.request.urlopen(r, timeout=30).read().decode('utf-8')
    print(path, '| coupon-hint:', h.count('class="coupon-hint"'),
          '| ٢٨ ديسمبر:', h.count('٢٨ ديسمبر'), '| 28 December:', h.count('28 December'),
          '| 503/٥٠٣:', h.count('503') + h.count('٥٠٣'))
    m = re.search(r'<p class="lead">(.*?)</p>', h, re.S)
    print('   lead:', re.sub(r'\s+', ' ', m.group(1))[:130] if m else None)
