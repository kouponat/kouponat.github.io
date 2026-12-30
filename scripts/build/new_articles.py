#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقالات سكولورا / لايفي / عبايات النجمة — عربي وإنجليزي.

كل رقم هنا من سطر في verification/VERIFICATION.md (سجل ٢٩ ديسمبر ٢٠٢٦):
سكولورا CM61 ١٢٩٫٠٠ ← ١١٦٫١٠ · لايفي CM6O ٤٢١٫٣٦ ← ٣٥٨٫١٦ · النجمة CM6O ٢٩٦٫٠٠ ← ٢٦٦٫٤٠.
مفيش سقف خصم ومفيش تاريخ انتهاء، لأن الاتنين مش معلنين — مكتوب كده صريح.
التتبّع بكودماب بالكود نفسه (مفيش لينك تتبّع في اللوحة) — قرار main ٢٩ ديسمبر.
"""
import io, os, re, json, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from new_articles_extra import extra_ar, extra_en

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
TODAY = '2026-12-29'

STORES = [
    {
        'slug': 'sculora',
        'code': 'CM61',
        'pct_ar': '١٠٪', 'pct_en': '10%',
        'name_ar': 'سكولورا', 'name_en': 'SCULORA',
        'store_ar': 'سكولورا', 'store_en': 'SCULORA',
        'logo': '/img/sculora-logo.png', 'logo_w': 240, 'logo_h': 133,
        'logo_alt_ar': 'شعار سكولورا وير', 'logo_alt_en': 'SCULORA logo',
        'site': 'https://sculorawear.com/',
        'video': '/video/sculora-ar.mp4',
        'poster': '/img/sculora-poster.jpg',
        'video_en': '/video/sculora-en.mp4',
        'poster_en': '/img/sculora-poster-en.jpg',
        'prods': [
            ('/img/sculora-prod-1.png', 'مشد سكولورا اليومي بخصر مرتفع من كتالوج المتجر',
             'SCULORA high-waist daily shapewear from the store catalogue',
             'مشد بخصر مرتفع', 'High-waist shapewear',
             'القطعة اللي جربناها في السلة — مقاس S، بتلبس تحت الفستان وبتظبط شكل الجسم من غير خياطة.',
             'The piece we tested in the cart — size S, worn under a dress to smooth the silhouette without tailoring.'),
            ('/img/sculora-prod-2.png', 'قطعة ثانية من كتالوج سكولورا — مشد بخصر مرتفع',
             'Another SCULORA high-waist shapewear piece from the store catalogue',
             'قطعة ثانية من نفس العائلة', 'Another piece from the same range',
             'نفس عائلة المشدات بخصر مرتفع، بأطوال مختلفة حسب اللي بتحتاجه تحت الهدوم.',
             'Same high-waist family, in different lengths depending on what you need under your clothes.'),
            ('/img/sculora-poster.jpg', 'إطار من فيلم سكولورا — المشد على الجسم تحت الفستان',
             'A frame from the SCULORA film — the shaper worn under a dress',
             'إطار من فيلم المتجر', 'A frame from the store film',
             'لقطة من فيلم سكولورا نفسه بتوري شكل المشد تحت الفستان — الصورة من المتجر مش من عندنا.',
             'A shot from the SCULORA film itself showing the shaper under a dress — the image comes from the store, not from us.'),
        ],
        'cart_ar': ('١٢٩٫٠٠', '١١٦٫١٠', '١٢٫٩٠'),
        'cart_en': ('129.00', '116.10', '12.90'),
        'cat_ar': 'المشدات والأزياء النسائية',
        'cat_en': 'shapewear and women fashion',
        'what_ar': ('سكولورا متجر سعودي متخصص في المشدات والأزياء النسائية: مشدات بخصر مرتفع، وأطقم تلبس تحت الهدوم، '
                    'وقطع أساسية للاستخدام اليومي. المتجر بيبيع داخل السعودية، والأسعار بالريال.'),
        'what_en': ('SCULORA is a Saudi store focused on shapewear and women fashion: high-waist bodysuits, pieces worn under '
                    'clothes, and everyday basics. It sells inside Saudi Arabia and prices are in riyals.'),
        'prod_head_ar': 'من الكتالوج: القطعة اللي جربناها',
        'prod_head_en': 'From the catalogue: the piece we tested',
        'extra_ar': '',
        'extra_en': '',
        'faq': [
            ('هل الكود بيتجمع مع عروض المتجر؟',
             'Do the code and the store sale stack?',
             'جرّبناه على سلة مفيهاش عرض تاني وقت التجربة، فنزل ١٠٪ كاملة. مشوفناش حالة التجمع، فمش بنأكدها.',
             'We tested it on a cart with no other promotion at the time, and the full 10% came off. We did not see a stacked case, so we do not confirm one.'),
            ('إيه أقصى خصم ممكن؟',
             'What is the maximum discount?',
             'مفيش سقف معلن على كارت الكود ولا ظهر في السلة اللي جربناها. عشان كده مفيش رقم مكتوب عندنا.',
             'No cap is published on the coupon card, and none appeared in the cart we tested. That is why no figure is written on our page.'),
            ('الكود ينفع أكتر من مرة؟',
             'Can the code be used more than once?',
             'مش متحقق. جربناه مرة واحدة على سلة واحدة، ومش بنكتب وعدًا مش مثبت.',
             'Not verified. We used it once on one cart, and we do not publish a promise we have not tested.'),
        ],
    },
    {
        'slug': 'laafii',
        'code': 'CM6O',
        'pct_ar': '١٥٪', 'pct_en': '15%',
        'name_ar': 'لايفي', 'name_en': 'Laafii',
        'store_ar': 'لايفي', 'store_en': 'Laafii',
        'logo': '/img/laafii-logo.png', 'logo_w': 240, 'logo_h': 240,
        'logo_alt_ar': 'شعار لايفي', 'logo_alt_en': 'Laafii logo',
        'site': 'https://laafii.com/',
        'video': '/video/laafii-ar.mp4',
        'poster': '/img/laafii-poster.jpg',
        'video_en': '/video/laafii-en.mp4',
        'poster_en': '/img/laafii-poster-en.jpg',
        'prods': [
            ('/img/laafii-poster.jpg', 'إطار من فيلم لايفي — قطعة من المتجر',
             'A frame from the Laafii film — a piece from the store',
             'من فيلم المتجر', 'From the store film',
             'لقطة من فيلم لايفي اللي المتجر نفسه منشوره — الصورة من المتجر، ومفيش سعر عليها.',
             'A shot from the Laafii film the store itself published — the image comes from the store and carries no price.'),
            ('/img/laafii-film-4.jpg', 'إطار تاني من فيلم لايفي',
             'A second frame from the Laafii film',
             'إطار تاني من الفيلم', 'Another frame from the film',
             'لقطة تانية من نفس الفيلم بتوري قطعة تانية — بنستخدمها لأن صفحات الكتالوج مقفولة علينا.',
             'A second shot from the same film showing another piece — we use it because the catalogue pages are closed to us.'),
            ('/img/laafii-film-8.jpg', 'إطار تالت من فيلم لايفي',
             'A third frame from the Laafii film',
             'إطار تالت من الفيلم', 'A third frame from the film',
             'لقطة تالتة من الفيلم. كل الصور اللي على الصفحة من المتجر نفسه، مفيش صورة مولّدة ولا سعر مكتوب.',
             'A third shot from the film. Every picture on this page comes from the store itself: none is generated and none carries a price.'),
        ],
        'cart_ar': ('٤٢١٫٣٦', '٣٥٨٫١٦', '٦٣٫٢٠'),
        'cart_en': ('421.36', '358.16', '63.20'),
        'cat_ar': 'الأزياء والمجوهرات والإكسسوارات والهدايا',
        'cat_en': 'fashion, jewellery, accessories and gifts',
        'what_ar': ('لايفي متجر سعودي بيجمع الأزياء والمجوهرات والإكسسوارات والهدايا في مكان واحد: عبايات وأطقم، '
                    'وقطع صغيرة تصلح هدية. الأسعار بالريال، والبيع داخل السعودية.'),
        'what_en': ('Laafii is a Saudi store that puts fashion, jewellery, accessories and gifts in one place: abayas and sets, '
                    'plus small pieces that work as gifts. Prices are in riyals and it sells inside Saudi Arabia.'),
        'prod_head_ar': 'من المتجر: ثلاث لقطات', 'prod_head_en': 'From the store: three shots',
        'extra_ar': ('<h2>ليه صور المنتجات إطارات من الفيلم</h2>\n'
                     '<p>صفحات كتالوج لايفي بترجع «ليس لديك صلاحية» لما بنفتحها من غير حساب، فمش بننشر صور منتجات مش قادرين نفتحها. '
                     'اللوجو والفيلم اللي فوق من المتجر نفسه، وباقي الصفحة مبنية على اللي شفناه في السلة الحقيقية.</p>\n'),
        'extra_en': ('<h2>Why the product pictures are frames from the film</h2>\n'
                     '<p>Laafii catalogue pages return a permission error when opened without an account, so we do not publish '
                     'product pictures we cannot open. The logo and the film above come from the store itself; the rest of the '
                     'page is built on what we saw in the real cart.</p>\n'),
        'faq': [
            ('الكود بحروف كبيرة ولا صغيرة؟',
             'Is the code upper case or lower case?',
             'الحرف الرابع في الكود هو O مش صفر. بنكتبه بحروف صغيرة CM6O لأن الصفر مش موجود في النسخة الصغيرة، '
             'فمستحيل يتلخبط. الكود بالحروف الكبيرة والنسخة الصغيرة بيشتغلوا في السلة.',
             'The fourth character is the letter O, not a zero. We show it in lower case as CM6O because lower case has no zero '
             'to confuse it with. Both the upper case and the lower case version worked in the cart.'),
            ('الكود بيشتغل على العبايات؟',
             'Does the code work on abayas?',
             'أيوه، السلة اللي جربناها كانت عباية، ونزلت ١٥٪ كاملة.',
             'Yes. The cart we tested held an abaya and the full 15% came off.'),
            ('إيه أقصى خصم أو تاريخ الانتهاء؟',
             'What is the cap or the expiry date?',
             'الاتنين مش معلنين: مفيش سقف على كارت الكود، ومفيش تاريخ انتهاء مكتوب. عشان كده مفيش رقم من عندنا.',
             'Neither is published: no cap on the coupon card and no expiry date written. So we print no figure of our own.'),
        ],
    },
    {
        'slug': 'alnjmah',
        'code': 'CM6O',
        'pct_ar': '١٠٪', 'pct_en': '10%',
        'name_ar': 'عبايات النجمة', 'name_en': 'Alnijmah Abayas',
        'store_ar': 'عبايات النجمة', 'store_en': 'Alnijmah Abayas',
        'logo': '/img/alnjmah-logo.png', 'logo_w': 240, 'logo_h': 140,
        'logo_alt_ar': 'شعار عبايات النجمة', 'logo_alt_en': 'Alnijmah Abayas logo',
        'site': 'https://alnjmahsa.com/',
        'video': '/video/najma-ar.mp4',
        'poster': '/img/najma-poster.jpg',
        'video_en': '/video/najma-en.mp4',
        'poster_en': '/img/najma-poster-en.jpg',
        'prods': [
            ('/img/alnjmah-prod-1.jpg', 'عباية سوداء نص كلوش شيفون مطبوعة بنقش الساكورا وشريط ملون — من كتالوج المتجر',
             'Black half-flare chiffon abaya printed with sakura and a coloured trim — from the store catalogue',
             'عباية نص كلوش بنقش الساكورا', 'Half-flare abaya with a sakura print',
             'من كتالوج المتجر: عباية شيفون بنقش ساكورا وشريط ملون عند الطرف.',
             'From the store catalogue: a chiffon abaya with a sakura print and a coloured trim at the hem.'),
            ('/img/alnjmah-prod-2.jpg', 'عباية بشت شيفون مبطن بتطريز كمبيوتر مرجاني أحمر — من كتالوج المتجر',
             'Lined chiffon bisht abaya with red coral computer embroidery — from the store catalogue',
             'عباية بشت بتطريز مرجاني', 'Bisht abaya with coral embroidery',
             'من الكتالوج: عباية بشت مبطنة، بتطريز كمبيوتر بلون مرجاني.',
             'From the catalogue: a lined bisht abaya with computer embroidery in coral.'),
            ('/img/alnjmah-prod-3.jpg', 'عباية ربع كلوش شيفون مطبوع مبطن بأكمام استرتش — من كتالوج المتجر',
             'Printed lined quarter-flare chiffon abaya with stretch sleeves — from the store catalogue',
             'عباية ربع كلوش بأكمام استرتش', 'Quarter-flare abaya with stretch sleeves',
             'من الكتالوج: ربع كلوش مطبوع، مبطن، وأكمام استرتش.',
             'From the catalogue: printed quarter-flare, lined, with stretch sleeves.'),
        ],
        'cart_ar': ('٢٩٦٫٠٠', '٢٦٦٫٤٠', '٢٩٫٦٠'),
        'cart_en': ('296.00', '266.40', '29.60'),
        'cat_ar': 'العبايات والأزياء النسائية',
        'cat_en': 'abayas and women fashion',
        'what_ar': ('عبايات النجمة متجر سعودي للعبايات والأزياء النسائية المحتشمة: عبايات يومية، وعبايات مناسبات، '
                    'وأطقم معاها طرح. الأسعار بالريال، والبيع داخل السعودية.'),
        'what_en': ('Alnijmah Abayas is a Saudi store for abayas and modest women fashion: everyday abayas, occasion abayas '
                    'and sets with matching scarves. Prices are in riyals and it sells inside Saudi Arabia.'),
        'prod_head_ar': 'من كتالوج المتجر: ثلاث قطع', 'prod_head_en': 'From the store catalogue: three pieces',
        'extra_ar': ('<h2>نفس الكود على متجرين: النسبة بتتغير</h2>\n'
                     '<p>الكود <b>CM6O</b> مكتوب على كارت واحد عندنا، لكنه بيدي <b>١٥٪</b> في لايفي و<b>١٠٪</b> في عبايات النجمة. '
                     'النسبة بتتحدد عند المتجر اللي بتشتري منه، مش عند الكود. في السلة اللي جربناها هنا نزل ١٠٪ بالظبط: '
                     '٢٩٦٫٠٠ ر.س بقت ٢٦٦٫٤٠ ر.س. لو جيت من صفحة لايفي وانت فاكر إنك هتاخد ١٥٪ هنا، هتتفاجئ — عشان كده بنكتبها صريحة.</p>\n'),
        'extra_en': ('<h2>The same code at two stores: the percentage changes</h2>\n'
                     '<p>The code <b>CM6O</b> sits on one coupon card of ours, but it gives <b>15%</b> at Laafii and <b>10%</b> at '
                     'Alnijmah Abayas. The store you buy from sets the percentage, not the code. In the cart we tested here '
                     'exactly 10% came off: 296.00 SAR became 266.40 SAR. If you arrive from the Laafii page expecting 15% here, '
                     'you would be surprised — which is why we spell it out.</p>\n'),
        'faq': [
            ('ليه النسبة ١٠٪ مش ١٥٪ زي لايفي؟',
             'Why 10% here and not 15% like Laafii?',
             'لأن النسبة بتتحدد عند المتجر. نفس الكود CM6O جربناه في السلة هنا ونزل ١٠٪، وجربناه في لايفي ونزل ١٥٪. '
             'الاتنين مسجلين في سجل التحقق عندنا.',
             'Because the store sets the percentage. The same CM6O code came off at 10% in the cart here and at 15% at Laafii. '
             'Both runs are recorded in our verification log.'),
            ('الكود بحروف كبيرة ولا صغيرة؟',
             'Is the code upper case or lower case?',
             'الحرف الرابع O مش صفر، والكود مكتوب بالحروف الكبيرة زي ما الشبكة أصدرته: CM6O.',
             'The fourth character is O, not a zero, and the code is written in upper case as the network issued it: CM6O.'),
            ('إيه أقصى خصم أو تاريخ الانتهاء؟',
             'What is the cap or the expiry date?',
             'مفيش سقف معلن ومفيش تاريخ انتهاء مكتوب على الكارت، فمفيش رقم من عندنا.',
             'No published cap and no expiry date on the card, so no figure of our own.'),
        ],
    },
]


def num(n):
    return n


def video_block(st, ar):
    vid = st['video'] if ar else st.get('video_en', '')
    post = st['poster'] if ar else st.get('poster_en', '')
    if not vid or not post:
        return ''
    alt = 'فيديو المتجر' if ar else 'Store film'
    cap = 'فيلم المتجر &middot; السعودية' if ar else 'Store film &middot; Saudi Arabia'
    play = 'شغّل الفيديو' if ar else 'Play the video'
    return ('<div class="vid-block vwrap"><video muted playsinline preload="none" poster="%s%s" width="960" height="540">\n'
            '  <source src="%s%s" type="video/mp4">\n</video>'
            '<button class="vplay" type="button" aria-label="%s"><span>&#9654;</span></button>'
            '<p class="vid-cap">%s</p></div>\n'
            % (SITE, post, SITE, vid, play, cap))


def prod_grid(st, ar):
    if not st['prods']:
        return ''
    out = ['<div class="prod-grid">']
    for p in st['prods']:
        img, alt_ar, alt_en, n_ar, n_en, l_ar, l_en = p
        alt = alt_ar if ar else alt_en
        nm = n_ar if ar else n_en
        ln = l_ar if ar else l_en
        out.append('<div class="prod-card"><img src="%s%s" alt="%s" width="720" height="720" loading="lazy" decoding="async">'
                   '<p class="prod-name">%s</p><p class="prod-line">%s</p></div>' % (SITE, img, alt, nm, ln))
    out.append('</div>')
    return '\n'.join(out) + '\n'


def body_ar(st):
    c0, c1, cd = st['cart_ar']
    p = []
    p.append('<p>كود <b>%s</b> يخصم %s على إجمالي طلبك من %s. جرّبناه في سلة سعودية حقيقية يوم ٢٩ ديسمبر ٢٠٢٦: '
             'الإجمالي %s ر.س نزل إلى %s ر.س، بخصم %s ر.س. الكود بيتكتب في السلة، والشرط إنك تبدأ من صفحة المتجر عندنا '
             'عشان تعرف الشروط قبل ما تدفع.</p>'
             % (st['code'], st['pct_ar'], st['store_ar'], c0, c1, cd))
    p.append(video_block(st, True))
    p.append('<h2>إيه اللي يعمله %s في %s بالظبط</h2>' % (st['code'], st['store_ar']))
    p.append('<p>%s على قيمة الطلب، بيتحسب على إجمالي السلة. في تجربتنا ظهر في ملخص السلة قبل صفحة الدفع، '
             'ونزل بالنسبة كاملة على أول تطبيق للكود. الحد الأدنى للخصم وسقفه مش معلنين على كارت الكود ولا في السلة، '
             'فمفيش رقم مكتوب عندنا.</p>' % st['pct_ar'])
    p.append('<h2>إزاي تبدأ الشراء من %s صح</h2>' % st['store_ar'])
    p.append('<ul>\n'
             '<li>افتحي صفحة %s عندنا وادخلي المتجر منها.</li>\n'
             '<li>سجّلي الدخول أو أنشئي حسابًا الأول؛ الكود بيتطلب في السلة، والحساب بيمشي مع الطلب.</li>\n'
             '<li>ضيفي اللي عايزاه للسلة، وبعدين اكتبي <b>%s</b> في خانة الكود واضغطي تطبيق.</li>\n'
             '<li>اتأكدي إن سطر الخصم ظاهر بالنسبة %s قبل ما تأكدي الطلب. لو السطر مش ظاهر، الكود ما اتطبقش.</li>\n'
             '</ul>' % (st['store_ar'], st['code'], st['pct_ar']))
    p.append('<h2>المتجر ده بيبيع إيه: %s</h2>' % st['store_ar'])
    p.append('<p>%s</p>' % st['what_ar'])
    if st['prods']:
        p.append('<h2>%s</h2>' % st['prod_head_ar'])
        p.append(prod_grid(st, True))
    if st['extra_ar']:
        p.append(st['extra_ar'].rstrip())
    p.append('<h2>اللي مش متأكدين منه في %s</h2>' % st['store_ar'])
    p.append('<ul>\n'
             '<li><b>الشحن:</b> مشوفناهوش في السلة اللي جربناها، فمش بنكتب مدة ولا رسوم.</li>\n'
             '<li><b>سقف الخصم:</b> غير معلن على كارت الكود ولا في السلة.</li>\n'
             '<li><b>تاريخ الانتهاء:</b> مفيش تاريخ انتهاء معلن — ومش بنكتب تاريخًا من عندنا.</li>\n'
             '<li><b>الاستثناءات:</b> مبني على تجربة واحدة، مش على قائمة رسمية من المتجر.</li>\n'
             '</ul>')
    p.append(extra_ar(st))
    p.append('<h2>أسئلة شائعة عن %s %s</h2>' % (st['store_ar'], st['code']))
    for q_ar, q_en, a_ar, a_en in st['faq']:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_ar, a_ar))
    p.append('<div class="code-cta"><p class="code-cta-k"><span>الكود</span><b>%s</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
             '<span class="bc-1">انسخي %s وافتحي %s</span><span class="bc-2">ضغطة واحدة: نسخ + فتح المتجر</span></button></div>'
             % (st['code'], st['code'], st['site'], st['store_ar'], st['code'], st['store_ar']))
    p.append('<h2>الخلاصة: %s %s</h2>' % (st['store_ar'], st['code']))
    p.append('<p>ادخلي المتجر من صفحتنا، ضيفي اللي عايزاه، واكتبي %s في السلة قبل الدفع. لو سطر الخصم مش ظاهر بقيمة %s، '
             'الكود ما اتطبقش — وجربي تاني قبل ما تأكدي الطلب.</p>' % (st['code'], st['pct_ar']))
    p.append('<p><a class="btn" href="%s/%s">صفحة كود %s %s</a></p>' % (SITE, st['slug'], st['store_ar'], st['code']))
    return '\n\n'.join([x for x in p if x])


def body_en(st):
    c0, c1, cd = st['cart_en']
    p = []
    p.append('<p>The code <b>%s</b> takes %s off your order at %s. We tested it in a real Saudi cart on 29 December 2026: '
             'a %s SAR total came down to %s SAR, a %s SAR discount. The code goes in at the cart, and the one condition is '
             'that you start from our store page so you know the terms before you pay.</p>'
             % (st['code'], st['pct_en'], st['store_en'], c0, c1, cd))
    p.append(video_block(st, False))
    p.append('<h2>What %s actually does at %s</h2>' % (st['code'], st['store_en']))
    p.append('<p>%s off the order value, calculated on the cart total. In our run it showed in the cart summary before '
             'checkout and came off in full on the first application. Neither a minimum nor a cap is published on the coupon '
             'card or in the cart, so no figure is printed here.</p>' % st['pct_en'])
    p.append('<h2>How to buy from %s the right way</h2>' % st['store_en'])
    p.append('<ul>\n'
             '<li>Open our %s page and enter the store from there.</li>\n'
             '<li>Sign in or create an account first; the code is entered in the cart and the account travels with the order.</li>\n'
             '<li>Add what you want to the cart, then type <b>%s</b> in the code field and apply it.</li>\n'
             '<li>Check that the discount line shows %s before you confirm. If the line is missing, the code did not apply.</li>\n'
             '</ul>' % (st['store_en'], st['code'], st['pct_en']))
    p.append('<h2>What the store sells: %s</h2>' % st['store_en'])
    p.append('<p>%s</p>' % st['what_en'])
    if st['prods']:
        p.append('<h2>%s</h2>' % st['prod_head_en'])
        p.append(prod_grid(st, False))
    if st['extra_en']:
        p.append(st['extra_en'].rstrip())
    p.append('<h2>What we have not confirmed about %s</h2>' % st['store_en'])
    p.append('<ul>\n'
             '<li><b>Shipping:</b> not seen in the cart we tested, so we print no time and no fee.</li>\n'
             '<li><b>Discount cap:</b> not published on the coupon card or in the cart.</li>\n'
             '<li><b>Expiry:</b> no expiry date is announced, and we do not print a date of our own.</li>\n'
             '<li><b>Exclusions:</b> based on one run, not on an official list from the store.</li>\n'
             '</ul>')
    p.append(extra_en(st))
    p.append('<h2>Questions about %s %s</h2>' % (st['store_en'], st['code']))
    for q_ar, q_en, a_ar, a_en in st['faq']:
        p.append('<details><summary>%s</summary><div class="body">%s</div></details>' % (q_en, a_en))
    p.append('<div class="code-cta"><p class="code-cta-k"><span>Code</span><b>%s</b></p>'
             '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
             '<span class="bc-1">Copy %s and open %s</span><span class="bc-2">One tap: copy + open the store</span></button></div>'
             % (st['code'], st['code'], st['site'], st['store_en'], st['code'], st['store_en']))
    p.append('<h2>Bottom line: %s %s</h2>' % (st['store_en'], st['code']))
    p.append('<p>Enter the store from our page, add what you want, and put %s in at the cart before you pay. If the discount '
             'line does not show %s, the code did not apply — try again before you confirm.</p>' % (st['code'], st['pct_en']))
    p.append('<p><a class="btn" href="%s/en/%s">%s %s code page</a></p>' % (SITE, st['slug'], st['store_en'], st['code']))
    return '\n\n'.join([x for x in p if x])


def hero(st, ar):
    c0, c1, cd = st['cart_ar'] if ar else st['cart_en']
    if ar:
        h1 = 'كود خصم %s %s: %s على الطلب' % (st['store_ar'], st['code'], st['pct_ar'])
        lead = ('كود %s يخصم %s على إجمالي طلبك من %s، ومتحقق في سلة حقيقية يوم ٢٩ ديسمبر ٢٠٢٦: '
                '%s ر.س نزلت إلى %s ر.س. الكود بيتكتب في السلة، والشروط تحت.' % (st['code'], st['pct_ar'], st['store_ar'], c0, c1))
        return ('<section class="phero small"><div class="wrap narrow">\n'
                '  <p class="crumbs"><a href="%s">الرئيسية</a> &larr; <a href="%s/articles">المقالات</a> &larr; %s</p>\n'
                '  <div class="phero-head"><span class="logo-chip wide"><img src="%s%s" alt="%s" width="%d" height="%d"></span><h1>%s</h1></div>\n'
                '  <p class="meta-row"><span>نُشر: <time datetime="%s">٢٠٢٦-١٢-٢٩</time></span>\n'
                '    <span>آخر تحديث: <time datetime="%s">٢٠٢٦-١٢-٢٩</time></span>\n'
                '    <span>الكود: <b>%s</b></span></p>\n'
                '  <p class="lead">%s</p>\n'
                '  <div class="hero-actions"><a class="btn" href="%s/%s">كود %s %s وشروطه</a>\n'
                '    <a class="btn btn-ghost" href="%s/articles">كل المقالات</a></div>\n'
                '</div></section>'
                % (SITE, SITE, st['store_ar'], SITE, st['logo'], st['logo_alt_ar'], st['logo_w'], st['logo_h'], h1,
                   TODAY, TODAY, st['code'], lead, SITE, st['slug'], st['store_ar'], st['code'], SITE))
    h1 = '%s code %s: %s off your order' % (st['store_en'], st['code'], st['pct_en'])
    lead = ('The %s code takes %s off your order at %s, verified in a real cart on 29 December 2026: '
            '%s SAR came down to %s SAR. The code goes in at the cart; the terms are below.'
            % (st['code'], st['pct_en'], st['store_en'], c0, c1))
    return ('<section class="phero"><div class="wrap narrow">\n'
            '  <p class="crumbs"><a href="%s/en/">Home</a> &larr; <a href="%s/en/articles">Articles</a> &larr; %s</p>\n'
            '  <div class="phero-head"><span class="logo-chip wide"><img src="%s%s" alt="%s" width="%d" height="%d"></span><h1>%s</h1></div>\n'
            '  <p class="meta-row"><span>Published: <time datetime="%s">2026-12-29</time></span>\n'
            '    <span>Last updated: <time datetime="%s">2026-12-29</time></span>\n'
            '    <span>Code: <b>%s</b></span></p>\n'
            '  <p class="lead">%s</p>\n'
            '  <div class="hero-actions"><a class="btn" href="%s/en/%s">%s %s code and terms</a>\n'
            '    <a class="btn btn-ghost" href="%s/en/articles">All articles</a></div>\n'
            '</div></section>'
            % (SITE, SITE, st['store_en'], SITE, st['logo'], st['logo_alt_en'], st['logo_w'], st['logo_h'], h1,
               TODAY, TODAY, st['code'], lead, SITE, st['slug'], st['store_en'], st['code'], SITE))


def ldjson(st, ar):
    if ar:
        url = '%s/articles/%s' % (SITE, st['slug'])
        alt = '%s/en/articles/%s' % (SITE, st['slug'])
        h1 = 'كود خصم %s %s: %s على الطلب' % (st['store_ar'], st['code'], st['pct_ar'])
        c0, c1 = st['cart_ar'][0], st['cart_ar'][1]
        desc = ('كود %s يخصم %s على إجمالي طلبك من %s، متحقق في سلة حقيقية يوم ٢٩ ديسمبر ٢٠٢٦: %s ر.س نزلت إلى %s ر.س.'
                % (st['code'], st['pct_ar'], st['store_ar'], c0, c1))
        graph = [
            {"@type": "Article", "@id": url + "#article", "url": url, "headline": h1, "description": desc,
             "inLanguage": "ar", "datePublished": TODAY, "dateModified": TODAY,
             "author": {"@type": "Organization", "name": "الكود الصح", "url": SITE + "/"},
             "publisher": {"@type": "Organization", "name": "الكود الصح", "url": SITE + "/"},
             "mainEntityOfPage": {"@id": url}, "about": {"@type": "Thing", "name": st['store_ar']},
             "image": SITE + st['logo']},
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "الرئيسية", "item": SITE + "/"},
                {"@type": "ListItem", "position": 2, "name": "المقالات", "item": SITE + "/articles"},
                {"@type": "ListItem", "position": 3, "name": st['store_ar'], "item": url}]},
            {"@type": "FAQPage", "mainEntity": [
                {"@type": "Question", "name": q_ar, "acceptedAnswer": {"@type": "Answer", "text": a_ar}}
                for q_ar, q_en, a_ar, a_en in st['faq']]},
        ]
        if st['video']:
            graph.append({"@type": "VideoObject", "name": "%s %s" % (st['store_ar'], st['code']),
                          "description": desc, "thumbnailUrl": SITE + st['poster'],
                          "uploadDate": TODAY, "contentUrl": SITE + st['video'], "inLanguage": "ar"})
        return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)
    url = '%s/en/articles/%s' % (SITE, st['slug'])
    h1 = '%s code %s: %s off your order' % (st['store_en'], st['code'], st['pct_en'])
    c0, c1 = st['cart_en'][0], st['cart_en'][1]
    desc = ('The %s code takes %s off your order at %s, verified in a real cart on 29 December 2026: %s SAR came down to %s SAR.'
            % (st['code'], st['pct_en'], st['store_en'], c0, c1))
    graph = [
        {"@type": "Article", "@id": url + "#article", "url": url, "headline": h1, "description": desc,
         "inLanguage": "en", "datePublished": TODAY, "dateModified": TODAY,
         "author": {"@type": "Organization", "name": "Al-Koud Al-Sahih", "url": SITE + "/"},
         "publisher": {"@type": "Organization", "name": "Al-Koud Al-Sahih", "url": SITE + "/"},
         "mainEntityOfPage": {"@id": url}, "about": {"@type": "Thing", "name": st['store_en']},
         "image": SITE + st['logo']},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/en/"},
            {"@type": "ListItem", "position": 2, "name": "Articles", "item": SITE + "/en/articles"},
            {"@type": "ListItem", "position": 3, "name": st['store_en'], "item": url}]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q_en, "acceptedAnswer": {"@type": "Answer", "text": a_en}}
            for q_ar, q_en, a_ar, a_en in st['faq']]},
    ]
    if st.get('video_en'):
        graph.append({"@type": "VideoObject", "name": "%s %s" % (st['store_en'], st['code']),
                      "description": desc, "thumbnailUrl": SITE + st['poster_en'],
                      "uploadDate": TODAY, "contentUrl": SITE + st['video_en'], "inLanguage": "en"})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def prefix_suffix(ar):
    src = os.path.join(ROOT, 'articles/dermazon.html' if ar else 'en/articles/dermazon.html')
    html = io.open(src, encoding='utf-8').read()
    lines = html.split('\n')
    if ar:
        cut_head = next(i for i, l in enumerate(lines) if l.startswith('<section class="phero'))
        cut_tail = next(i for i, l in enumerate(lines) if l.startswith('<!-- article-related'))
    else:
        cut_head = next(i for i, l in enumerate(lines) if l.startswith('<section class="phero'))
        cut_tail = next(i for i, l in enumerate(lines) if l.startswith('<!-- article-related'))
    return '\n'.join(lines[:cut_head]), '\n'.join(lines[cut_tail:])


def build_head(prefix, st, ar):
    s = prefix
    url = '%s/articles/%s' % (SITE, st['slug']) if ar else '%s/en/articles/%s' % (SITE, st['slug'])
    alt = '%s/en/articles/%s' % (SITE, st['slug']) if ar else '%s/articles/%s' % (SITE, st['slug'])
    if ar:
        h1 = 'كود خصم %s %s: %s على الطلب' % (st['store_ar'], st['code'], st['pct_ar'])
        desc = 'كود %s يخصم %s على إجمالي طلبك من %s، متحقق في سلة حقيقية يوم ٢٩ ديسمبر ٢٠٢٦.' % (st['code'], st['pct_ar'], st['store_ar'])
        title = '%s | الكود الصح' % h1
        lang_href = alt
        lang_label = '<span class="ls-cur" lang="ar">العربية</span><span class="ls-sep">/</span><span class="ls-alt" lang="en">English</span>'
    else:
        h1 = '%s code %s: %s off your order' % (st['store_en'], st['code'], st['pct_en'])
        desc = 'The %s code takes %s off your order at %s, verified in a real cart on 29 December 2026.' % (st['code'], st['pct_en'], st['store_en'])
        title = h1
        lang_href = alt
        lang_label = '<span class="ls-cur" lang="en">English</span><span class="ls-sep">/</span><span class="ls-alt" lang="ar">العربية</span>'

    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, s, count=1)
    s = re.sub(r'(<meta property="og:title" content=")[^"]*(")', lambda m: m.group(1) + h1 + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), s, count=1)
    s = re.sub(r'(<meta name="twitter:title" content=")[^"]*(")', lambda m: m.group(1) + h1 + m.group(2), s, count=1)
    s = re.sub(r'(<meta name="twitter:description" content=")[^"]*(")', lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:image" content=")[^"]*(")', lambda m: m.group(1) + SITE + st['logo'] + m.group(2), s, count=1)
    s = re.sub(r'(<meta name="twitter:image" content=")[^"]*(")', lambda m: m.group(1) + SITE + st['logo'] + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:image:width" content=")\d+(")', lambda m: m.group(1) + str(st['logo_w']) + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:image:height" content=")\d+(")', lambda m: m.group(1) + str(st['logo_h']) + m.group(2), s, count=1)
    # JSON-LD بتاع المقال (أول بلوك فيه Article)
    def _ld(m):
        return '<script type="application/ld+json">%s</script>' % ldjson(st, ar)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema\.org", "@graph": \[\{"@type": "Article".*?</script>', _ld, s, count=1, flags=re.S)
    # hreflang + canonical
    s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">', '<link rel="alternate" hreflang="ar" href="%s">' % (url if ar else alt), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', '<link rel="alternate" hreflang="en" href="%s">' % (alt if ar else url), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', '<link rel="alternate" hreflang="x-default" href="%s">' % (alt if ar else url), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, s, count=1)
    # مفتاح اللغة في الهيدر
    s = re.sub(r'<a class="lang-switch" href="[^"]*" hreflang="[a-z-]+" lang="[a-z]+">.*?</a>',
               '<a class="lang-switch" href="%s" hreflang="%s" lang="%s">%s</a>'
               % (lang_href, 'en' if ar else 'ar', 'en' if ar else 'ar', lang_label), s, count=1, flags=re.S)
    return s


def main():
    for ar in (True, False):
        prefix, suffix = prefix_suffix(ar)
        for st in STORES:
            head = build_head(prefix, st, ar)
            mid = ('<article class="art-main">\n' + hero(st, ar) + '\n<div class="wrap narrow article-body">\n\n'
                   + (body_ar(st) if ar else body_en(st)) + '\n\n</div>\n</article>\n'
                   '<!-- site-articles:start -->\n\n<!-- site-articles:end -->\n')
            out = head + '\n' + mid + suffix
            rel = ('articles/%s.html' % st['slug']) if ar else ('en/articles/%s.html' % st['slug'])
            path = os.path.join(ROOT, rel)
            io.open(path, 'w', encoding='utf-8').write(out)
            print('wrote', rel, len(out))


if __name__ == '__main__':
    main()
