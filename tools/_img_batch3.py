# -*- coding: utf-8 -*-
"""دفعة ٣: صور منتجات خضاب + عزران."""

KH_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/khedab-p1.jpg" alt="ماسك السدر بالبروتين والأعشاب من كتالوج خضاب" width="399" height="500" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/khedab-p2.jpg" alt="ماسك السدر بالكافيين والكولاجين من كتالوج خضاب" width="400" height="499" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/khedab-p3.jpg" alt="مجموعة السدر الطبيعية من كتالوج خضاب" width="375" height="500" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج خضاب، زي اللي على صفحة المتجر عندنا.</p>

'''

KH_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/khedab-p1.jpg" alt="Protein and herbs sidr mask from the Khedab catalogue" width="399" height="500" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/khedab-p2.jpg" alt="Caffeine and collagen sidr mask from the Khedab catalogue" width="400" height="499" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/khedab-p3.jpg" alt="Natural sidr gift set from the Khedab catalogue" width="375" height="500" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Khedab catalogue, the same ones on our store page.</p>

'''

AZ_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/azran-2kg.jpg" alt="عبوتين عسل سدر جبلي من كتالوج عزران" width="720" height="720" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/azran-6kg.jpg" alt="طقم عسل سدر جبلي بشريطة من كتالوج عزران" width="720" height="720" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج عزران، زي اللي على صفحة المتجر عندنا.</p>

'''

AZ_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/azran-2kg.jpg" alt="Two jars of mountain sidr honey from the Azran catalogue" width="720" height="720" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/azran-6kg.jpg" alt="Ribboned mountain sidr honey set from the Azran catalogue" width="720" height="720" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Azran catalogue, the same ones on our store page.</p>

'''

JOBS = [
    ('articles/khedab.html', '  <h2>إيش بيبيع خضاب؟</h2>', KH_AR),
    ('en/articles/khedab.html', '  <h2>What Khedab sells</h2>', KH_EN),
    ('articles/azran.html', '  <h2>إيش بيبيع عزران؟</h2>', AZ_AR),
    ('en/articles/azran.html', '  <h2>What Azran sells</h2>', AZ_EN),
]

for path, anchor, block in JOBS:
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    assert 'mk-grid' not in s, path
    open(path, 'w', encoding='utf-8').write(s.replace(anchor, block + anchor))
    print('ok', path)
