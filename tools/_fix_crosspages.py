# -*- coding: utf-8 -*-
"""إصلاح بلوك دار المراتب اللي اتسرّب على مقالات قصر الأواني وديرمازون (عربي وإنجليزي):
- شيل زرار الكوبون الغلط (CM6Q + mattreshouse)
- تصحيح كود الميتا
- ليد صح بدل ليد المرتبة
- JSON-LD FAQ = نفس الأسئلة الظاهرة على الصفحة
"""
import re, json, sys

def fix(path, code, lead_old, lead_new, faq_desc_fixes=()):
    s = open(path, encoding='utf-8').read()
    orig = s

    # 1) شيل بلوك الـcode-cta اللي فيه CM6Q
    m = re.search(r'\s*<div class="code-cta">\s*<p class="code-cta-k"><span>[^<]*</span><b>CM6Q</b></p>.*?</div>', s, re.S)
    if m:
        s = s[:m.start()] + s[m.end():]

    # 2) كود الميتا
    s = s.replace('<b>CM6Q</b>', '<b>%s</b>' % code, 1)

    # 3) الليد
    if lead_old in s:
        s = s.replace(lead_old, lead_new, 1)

    for old, new in faq_desc_fixes:
        if old in s:
            s = s.replace(old, new)

    # 4) FAQ في JSON-LD = الأسئلة الظاهرة
    pairs = re.findall(r'<details><summary>(.*?)</summary><div class="body">(.*?)</div></details>', s, re.S)
    assert pairs, ('no visible faq', path)
    ent = [{"@type": "Question", "name": q.strip(),
            "acceptedAnswer": {"@type": "Answer", "text": a.strip()}} for q, a in pairs]
    m = re.search(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    d = json.loads(m.group(1))
    for node in d['@graph']:
        if node.get('@type') == 'FAQPage':
            node['mainEntity'] = ent
    s = s[:m.start()] + '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>' + s[m.end():]

    head = s.split('<!-- site-articles:start -->')[0]
    assert 'CM6Q' not in head, ('CM6Q left', path)
    assert 'mattress' not in head and 'مرتبة' not in head, ('mattress left', path)
    open(path, 'w', encoding='utf-8').write(s)
    print('ok', path, len(orig), '->', len(s))

# ---- قصر الأواني عربي
fix('articles/qasralawani.html', '8AFR',
    'المرتبة من الحاجات اللي صعب ترجّعها بعد ما تجربها، فقرار الشراء أونلاين بيتحسم قبل الدفع: درجة الليونة، المقاس، وإيه اللي تراجعه في صفحة المنتج. الدليل ده بيمشي على التلاتة، وفي آخره كود CM6Q اللي يخصم ٥٪ من إجمالي السلة.',
    'كود قصر الأواني 8AFR يخصم ١٠٪ على إجمالي الطلب، بحد أقصى ١٥٫٠٠ ريال، ومن غير حد أدنى. جرّبناه في سلة ضيف حقيقية يوم ٢٤ ديسمبر ٢٠٢٦ ونزل الإجمالي بالنسبة كاملة، والسقف اتأكد في سلة رابعة يوم ٢٦ ديسمبر: دفاية بـ١٨٩٫٠٠ ر.س نزلت لـ١٧٤٫٠٠. الدليل ده بيشرح الكود وشروطه، وإيه اللي مش متأكدين منه.',
    [('والسقف ١٠٫٠٠ حسب شروط البرنامج على أدميتاد', 'والسقف ١٥٫٠٠ ريال'),
])


# ---- قصر الأواني إنجليزي
fix('en/articles/qasralawani.html', '8AFR',
    'A mattress is hard to undo once you have slept on it, so the decision happens before you pay: firmness, size, and what the product page actually tells you. This guide covers all three, and the CM6Q code that takes 5% off the cart total comes at the end.',
    'Qasr Alawani code 8AFR takes 10% off the order total, capped at 15.00 SAR, with no minimum basket. We tested it in a real guest cart on 24 December 2026 and the total dropped by the full percentage, and the cap was confirmed in a fourth cart on 26 December: a 189.00 SAR heater came down to 174.00. This guide covers what the code does, its terms, and what we could not confirm.')

# ---- ديرمازون عربي
fix('articles/dermazon.html', 'C55',
    'المرتبة من الحاجات اللي صعب ترجّعها بعد ما تجربها، فقرار الشراء أونلاين بيتحسم قبل الدفع: درجة الليونة، المقاس، وإيه اللي تراجعه في صفحة المنتج. الدليل ده بيمشي على التلاتة، وفي آخره كود CM6Q اللي يخصم ٥٪ من إجمالي السلة.',
    'كود ديرمازون C55 يخصم ٥٪ على إجمالي الطلب، وبيتقبل في صفحة الدفع. جرّبناه في سلة سعودية حقيقية يوم ٢٦ ديسمبر ٢٠٢٦: باقة مومز باث ×٢ بـ٦٩٢٫٠٠ ر.س نزلت لـ٦٥٧٫٤٠ بخصم ٣٤٫٦٠. والشرط المهم إن الشراء يبدأ من لينك لينك عربي اللي في صفحتنا.')

# ---- ديرمازون إنجليزي
fix('en/articles/dermazon.html', 'C55',
    'A mattress is hard to undo once you have slept on it, so the decision happens before you pay: firmness, size, and what the product page actually tells you. This guide covers all three, and the CM6Q code that takes 5% off the cart total comes at the end.',
    'Dermazon code C55 takes 5% off the order total and is accepted at checkout. We tested it in a real Saudi cart on 26 December 2026: two Mum\'s Bath packs at 692.00 SAR came down to 657.40, a 34.60 discount. The order has to start from the LinkAraby link on our page.')

print('done')
