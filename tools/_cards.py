import re, os
os.chdir('/workspace/kv4')
for f in ['index.html', 'category-travel.html', 'articles.html', 'en/category-travel.html',
          'en/sa.html', 'en/egypt.html', 'articles/airalo.html']:
    s = open(f, encoding='utf-8').read()
    i = s.find('HAPPY50')
    print('==', f, '|', re.sub(r'\s+', ' ', s[max(0, i - 240):i + 130])[:340])
    print()
