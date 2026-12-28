import re, os
os.chdir('/workspace/kv4')
p = 'articles/nazih.html'
s = open(p, encoding='utf-8').read()
s = s.replace('<span>الكود: <b>رابط مباشر</b></span>', '<span>الكود: <b>مفيش كود معروض</b></span>')
s = s.replace('<p class="code-cta-k"><span>الشراء</span><b>رابط مباشر</b></p>',
              '<p class="code-cta-k"><span>الشراء</span><b>متشال مؤقتًا</b></p>')
s = s.replace('<h2 class="mb6">صفحة نزيه رابط مباشر</h2>',
              '<h2 class="mb6">صفحة نزيه — المتجر واقف مؤقتًا</h2>')
open(p, 'w', encoding='utf-8').write(s)
print('left "رابط مباشر":', s.count('رابط مباشر'))

p2 = 'en/articles/nazih.html'
s2 = open(p2, encoding='utf-8').read()
for a, b in (('>Direct link<', '>No code shown<'), ('Code: <b>Direct link</b>', 'Code: <b>No code shown</b>')):
    s2 = s2.replace(a, b)
open(p2, 'w', encoding='utf-8').write(s2)
print('EN direct link left:', s2.lower().count('direct link'))
