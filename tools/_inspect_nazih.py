import re

for f in ['nazih.html', 'en/nazih.html', 'articles/nazih.html']:
    s = open('/workspace/kv4/' + f, encoding='utf-8').read()
    print('=====', f, len(s))
    for m in re.finditer(r'<a[^>]*2ee85612[^>]*>.*?</a>', s, re.S):
        print('  A:', re.sub(r'\s+', ' ', m.group(0))[:220])
    txt = re.sub(r'<script.*?</script>', '', s, flags=re.S)
    seen = set()
    for m in re.finditer(r'[^<>]{0,130}(الرابط|رابط|the link|link)[^<>]{0,130}', txt):
        t = re.sub(r'\s+', ' ', m.group(0)).strip()
        if len(t) > 50 and t not in seen:
            seen.add(t)
            print('  T:', t[:200])
