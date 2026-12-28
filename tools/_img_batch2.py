# -*- coding: utf-8 -*-
"""دفعة ٢: صور منتجات ماماز اند باباز + نون مصر + ممزورلد (عربة وشنطة)."""

MP_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mamas-and-papas-1.png" alt="عربة أطفال Mamas and Papas بني من كتالوج المتجر" width="180" height="188" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mamas-and-papas-2.png" alt="طقم عربة وسرير Mamas and Papas أسود من كتالوج المتجر" width="76" height="65" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mamas-and-papas-3.png" alt="نظام سفر كامل Mamas and Papas مع شنطة من كتالوج المتجر" width="269" height="249" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج ماماز اند باباز، زي اللي على صفحة المتجر عندنا.</p>

'''

MP_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mamas-and-papas-1.png" alt="Brown Mamas and Papas pushchair from the store catalogue" width="180" height="188" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mamas-and-papas-2.png" alt="Black Mamas and Papas pushchair and carrycot set from the store catalogue" width="76" height="65" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mamas-and-papas-3.png" alt="Full Mamas and Papas travel system with bag from the store catalogue" width="269" height="249" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Mamas and Papas catalogue, the same ones on our store page.</p>

'''

NOON_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-noon-1.png" alt="عطر Lattafa Khamrah من كتالوج نون" width="485" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-noon-2.png" alt="هيدفون JBL أسود من كتالوج نون" width="369" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-noon-3.png" alt="طقم حلل جرانيت من كتالوج نون" width="508" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج نون، زي اللي على صفحة المتجر عندنا.</p>

'''

NOON_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-noon-1.png" alt="Lattafa Khamrah perfume from the noon catalogue" width="485" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-noon-2.png" alt="Black JBL headphones from the noon catalogue" width="369" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-noon-3.png" alt="Granite cookware set from the noon catalogue" width="508" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the noon catalogue, the same ones on our store page.</p>

'''

MW2_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mumzworld-1.png" alt="عربة أطفال Chicco حمراء من كتالوج ممزورلد" width="274" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mumzworld-2.png" alt="كريم Seba Med لالتهاب الحفاض من كتالوج ممزورلد" width="138" height="335" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mumzworld-3.png" alt="لعبة قرد قطيفة من كتالوج ممزورلد" width="360" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج ممزورلد، زي اللي على صفحة المتجر عندنا.</p>

'''

MW2_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mumzworld-1.png" alt="Red Chicco stroller from the Mumzworld catalogue" width="274" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mumzworld-2.png" alt="Seba Med nappy rash cream from the Mumzworld catalogue" width="138" height="335" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-mumzworld-3.png" alt="Plush monkey toy from the Mumzworld catalogue" width="360" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Mumzworld catalogue, the same ones on our store page.</p>

'''

JOBS = [
    ('articles/mamas-and-papas-code-checkout.html', '  <h2>الكود متجرَّب في السلة: ماماز اند باباز</h2>', MP_AR),
    ('en/articles/mamas-and-papas-code-checkout.html', '  <h2>Tested in three real carts</h2>', MP_EN),
    ('articles/noon-egypt.html', '  <h2>الحساب بالجنيه، خطوة خطوة</h2>', NOON_AR),
    ('en/noon-egypt.html', '  <h2>The arithmetic, in a real cart (27 December 2026)</h2>', NOON_EN),
    ('articles/mumzworld-stroller-and-bag.html', '  <h2>متى يكون طقم العربة والشنطة اختيارًا مناسبًا؟</h2>', MW2_AR),
    ('en/articles/mumzworld-stroller-and-bag.html', '  <h2>When a stroller and bag set makes sense</h2>', MW2_EN),
]

for path, anchor, block in JOBS:
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    assert 'mk-grid' not in s, path
    open(path, 'w', encoding='utf-8').write(s.replace(anchor, block + anchor))
    print('ok', path)
