# -*- coding: utf-8 -*-
"""دفعة ٤: صور لوشا + مترو برازيل."""

LU_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/lusha-p1.jpg" alt="جهاز إزالة الشعر بالضوء النبضي من كتالوج لوشا" width="500" height="500" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/lusha-p2.jpg" alt="رأس الجهاز المنفصل من كتالوج لوشا" width="500" height="500" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج لوشا، زي اللي على صفحة المتجر عندنا.</p>

'''

LU_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/lusha-p1.jpg" alt="Pulsed-light hair removal device from the Lusha catalogue" width="500" height="500" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/lusha-p2.jpg" alt="Detachable head for the device from the Lusha catalogue" width="500" height="500" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Lusha catalogue, the same ones on our store page.</p>

'''

MB_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/metro-brazil-p1.webp" alt="Seamless high-waist shaper short from the Metro Brazil catalogue" width="959" height="1198" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/metro-brazil-p2.jpg" alt="Seamless panty from the Metro Brazil catalogue" width="880" height="1100" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Metro Brazil catalogue, the same ones on our store page.</p>

'''

JOBS = [
    ('articles/lusha-five-percent-cart-test.html', '  <h2>التجربتان بالأرقام: لوشا LA</h2>', LU_AR),
    ('en/articles/lusha-five-percent-cart-test.html', '  <h2>The two tests in numbers</h2>', LU_EN),
    ('en/articles/metro-brazil-code-checkout.html', '  <h2>Why the size controls the code</h2>', MB_EN),
]

for path, anchor, block in JOBS:
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    assert 'mk-grid' not in s, path
    open(path, 'w', encoding='utf-8').write(s.replace(anchor, block + anchor))
    print('ok', path)
