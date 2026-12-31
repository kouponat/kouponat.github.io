import re, os
os.chdir('/workspace/kv4')
js = open('app.js', encoding='utf-8').read()
for m in re.finditer(r'data-expires', js):
    print('...', re.sub(r'\s+', ' ', js[max(0, m.start() - 260):m.end() + 260]))
    print()
print('=== cards ===')
for f in ['index.html', 'category-travel.html', 'articles.html', 'en/articles.html', 'en/index.html',
          'category-travel.html', 'en/category-travel.html', 'en/sa.html', 'en/egypt.html']:
    if not os.path.exists(f):
        continue
    s = open(f, encoding='utf-8').read()
    print('%-24s HAPPY50:%d data-expires:%d' % (f, s.count('HAPPY50'), s.count('data-expires')))
