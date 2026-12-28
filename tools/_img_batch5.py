# -*- coding: utf-8 -*-
"""دفعة ٥: نون مصر EN + نخل الجوة EN + شي إن EN."""

NE = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/en-noon-airfryer.jpg" alt="Nutricook Essentials Vision air fryer from the noon catalogue" width="900" height="1110" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/en-noon-smartwatch.jpg" alt="Round AMOLED smartwatch from the noon catalogue" width="900" height="1110" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-noon-3.png" alt="Granite cookware set from the noon catalogue" width="508" height="420" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Product shots from the noon catalogue, the same ones on our store page.</p>

'''

NK = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/hero-nakeel-aljwa-1.png" alt="Al-Aliyah Ajwa dates box from the Nakeel Al Ajwa catalogue" width="440" height="311" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">A product shot from the Nakeel Al Ajwa catalogue, the same one on our store page.</p>

'''

SH = '''<div class="mk-grid">
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/shein-guide-2.jpg" alt="SHEIN app size guide screen" width="750" height="1334" loading="lazy" decoding="async"></div>
  <div class="mk-shot"><img src="https://kouponat.pages.dev/img/shein-g5.png" alt="SHEIN app fit finder asking for hip shape" width="750" height="1334" loading="lazy" decoding="async"></div>
</div>
<p class="vid-cap">Screens from SHEIN's own size tools in the app, the same ones on our store page.</p>

'''

JOBS = [
    ('en/articles/noon-egypt.html', '  <h2>When noon rejects the code</h2>', NE),
    ('en/articles/nakeel-aljwa.html', '  <h2>How to choose the quantity and the packaging</h2>', NK),
    ('en/articles/shein-size-and-returns.html', '  <h2>Check My Size: a helper, not a replacement</h2>', SH),
]

for path, anchor, block in JOBS:
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    assert 'mk-grid' not in s, path
    open(path, 'w', encoding='utf-8').write(s.replace(anchor, block + anchor))
    print('ok', path)
