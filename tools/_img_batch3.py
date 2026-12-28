# -*- coding: utf-8 -*-
PC_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-perfume-co-1.png" alt="عطر Perfume Co. Liberty من كتالوج المتجر" width="353" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-perfume-co-2.png" alt="عطر Perfume Co. Billionaire من كتالوج المتجر" width="342" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-perfume-co-3.png" alt="معطر جو Perfume Co. Lobby من كتالوج المتجر" width="316" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج برفيوم كو، زي اللي على صفحة المتجر عندنا.</p>

'''

PC_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-perfume-co-1.png" alt="Perfume Co. Liberty scent from the store catalogue" width="353" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-perfume-co-2.png" alt="Perfume Co. Billionaire scent from the store catalogue" width="342" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-perfume-co-3.png" alt="Perfume Co. Lobby home scent from the store catalogue" width="316" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Perfume Co. catalogue, the same ones on our store page.</p>

'''

QA_AR = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-qasralawani-1.png" alt="غلاية كهربائية بيضاء من كتالوج قصر اللواني" width="350" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-qasralawani-2.png" alt="طقم فناجين قهوة أبيض بحرف ذهبي من كتالوج قصر اللواني" width="480" height="206" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-qasralawani-3.png" alt="ماكينة قهوة Braun من كتالوج قصر اللواني" width="318" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">صور منتجات من كتالوج قصر اللواني، زي اللي على صفحة المتجر عندنا.</p>

'''

QA_EN = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-qasralawani-1.png" alt="White electric kettle from the Qasr Alawani catalogue" width="350" height="420" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-qasralawani-2.png" alt="White coffee cup set with a gold rim from the Qasr Alawani catalogue" width="480" height="206" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-qasralawani-3.png" alt="Braun coffee maker from the Qasr Alawani catalogue" width="318" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the Qasr Alawani catalogue, the same ones on our store page.</p>

'''

JOBS = [
    ('articles/perfume-co-code-checkout.html', '  <h2>ماذا يمنح الكود بالضبط: برفيوم كو</h2>', PC_AR),
    ('en/articles/perfume-co-code-checkout.html', '  <h2>What the code gives you, exactly</h2>', PC_EN),
    ('articles/qasralawani.html', '  <h2>إيه اللي بيعمله كود 8AFR بالظبط</h2>', QA_AR),
    ('en/qasralawani.html', '  <h2>Details</h2>', QA_EN),
]

for path, anchor, block in JOBS:
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    assert 'mk-grid' not in s, path
    open(path, 'w', encoding='utf-8').write(s.replace(anchor, block + anchor))
    print('ok', path)
