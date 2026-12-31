# -*- coding: utf-8 -*-
import re

def _uniq(html, name):
    """كل عنوان h2 بياخد اسم المتجر — عناوين المقالات لازم تكون فريدة بين الصفحات."""
    def fix(m):
        inner = m.group(1)
        return m.group(0) if name in inner else '<h2>%s — %s</h2>' % (inner, name)
    return re.sub(r'<h2>(.*?)</h2>', fix, html, flags=re.S)

"""سيكشنات إضافية لمقالات سكولورا / لايفي / النجمة.

كل اللي هنا نصيحة شراء عامة أو حاجة شفناها بنفسنا. مفيش رقم شحن، ولا مدة توصيل،
ولا سياسة استرجاع منسوبة لمتجر — لأننا ما قرأناهاش من صفحة المتجر ومش هنخترعها.
"""


def extra_ar(st):
    name = st['store_ar']
    code = st['code']
    pct = st['pct_ar']
    out = []

    out.append('<h2>إزاي تختار المقاس قبل ما تكتب %s</h2>' % code)
    out.append(
        '<p>أغلب اللي بيرجّع طلب مش بسبب الخصم، بل بسبب المقاس. قبل ما تضيفي أي قطعة للسلة، خدي '
        'قياسين عندك: محيط الصدر أو الوسط، والطول من الكتف للأرض. بعدين افتحي صفحة المنتج نفسه وشوفي '
        'جدول المقاسات اللي المتجر منشوره — الجداول بتختلف من قطعة لقطعة، حتى جوه نفس المتجر، فمينفعش '
        'تعتمدي على مقاسك في متجر تاني.</p>'
        '<p>لو لقيتي نفسك بين مقاسين، خدي الأكبر في القطع اللي بتلبس تحت هدوم تانية، لأن الضيق مش بيتعدل، '
        'وخدي الأصغر في القطع الواسعة اللي بتتشال بحزام. ولو القطعة فيها أكمام استرتش، الوسع مش مشكلة زي '
        'القطعة اللي أكمامها قماش ثابت.</p>')

    out.append('<h2>الشحن والاسترجاع: من فين تعرفهم قبل الدفع</h2>')
    out.append(
        '<p>مدة الشحن ورسومه وسياسة الاسترجاع بتتغير من فترة لفترة، ومكتوبة على مسؤولية المتجر نفسه. '
        'إحنا مش بنكتب مدة ولا رسوم على صفحاتنا، لأننا مشوفناهاش في السلة اللي جربناها، ومش هنكتب رقمًا '
        'من عندنا. اللي تعمله: افتح صفحة «الشحن والتوصيل» و«الاستبدال والاسترجاع» في فوتر المتجر قبل ما '
        'تأكد الطلب، وشوف تلات حاجات: مدة التوصيل لمدينتك، رسوم الشحن، وهل الاسترجاع متاح على القطعة '
        'اللي بتشتريها ولا مستثنى.</p>'
        '<p>لو الاسترجاع متاح، اسأل نفسك سؤال واحد: هل هقدر أرجّع القطعة لو المقاس طلع غلط؟ لو الجواب '
        '«مش عارفة»، اقرا الشرط تاني قبل الدفع — بعد الدفع بيبقى الكلام أصعب.</p>')

    out.append('<h2>ستة أخطاء بتضيّع الخصم</h2>')
    out.append(
        '<ul>'
        '<li><b>الحرف الغلط في الكود:</b> بعض الأكواد فيها حرف O، وده بيتلخبط مع الصفر 0. لو الكود مش '
        'شغال، جرّب النسخة التانية من الحرف قبل ما تخرج من السلة.</li>'
        '<li><b>مسافة زيادة:</b> لو نسخت الكود ولسه فيه مسافة في الآخر، المتجر بيرفضه. امسح الخانة واكتبه '
        'بإيدك.</li>'
        '<li><b>مكان الكود الغلط:</b> خانة الكوبون غير خانة «كود الخصم» اللي في صفحة الدفع. الكود بيتكتب '
        'في الخانة اللي المتجر بيقولك إنها للكوبونات.</li>'
        '<li><b>سلة فيها عرض أقوى:</b> لو المتجر شغّال عرض تلقائي، ممكن الكود يتلغي أو يتطبق بدله. قارن '
        'الإجمالي قبل وبعد.</li>'
        '<li><b>الكود بعد الدفع:</b> الكود بيتكتب قبل تأكيد الطلب. بعد الدفع مفيش خانة تتحط فيها.</li>'
        '<li><b>نسيان تسجيل الدخول:</b> الكود بيتطلب في السلة، والسلة مربوطة بحسابك. سجّلي الدخول الأول '
        'عشان الطلب يتحسب لك صح.</li>'
        '</ul>')

    out.append('<h2>إزاي تتأكدي إن الخصم اتطبق فعلًا</h2>')
    out.append(
        '<p>قبل ما تدوسي «تأكيد الطلب»، افتحي ملخص السلة وشوفي سطر الخصم. لازم يكون فيه اسم الكود وقيمته '
        'بالنسبة %s، والإجمالي النهائي يكون أقل من الإجمالي قبل الكود. لو السطر مش موجود، أو القيمة أقل من '
        'المتوقع، الكود ما اتطبقش — امسحيه واكتبيه تاني، ولو لسه مش ظاهر سيبي السلة وارجعي بعد شوية.</p>'
        '<p>صوّري شاشة ملخص الطلب قبل الدفع. لو حصل خلاف بعدين على الخصم، الصورة دي هي اللي تنفعك.</p>' % pct)

    out.append('<h2>إمتى الكود مش هيبقى أحسن حاجة في السلة</h2>')
    out.append(
        '<p>الكود مش دايمًا أوفر حل. لو المتجر شغّال تخفيض موسمي على نفس القطع، ساعات التخفيض بيدي أكتر من '
        'الكود، وساعات الاتنين مش بيتجمعوا. القاعدة اللي بنمشي عليها: جرّب الاتنين في نفس السلة، وسيب '
        'اللي الإجمالي معاه أقل. متخليش حماس الكود يخليك تدفع أكتر.</p>'
        '<p>ولو الكود بيدي %s على الإجمالي، فقيمته بتكبر مع حجم السلة. لكن ده مش سبب إنك تشتري أكتر من اللي '
        'محتاجه — الفلوس اللي بتوفرها في طلب مش محتاجه مش توفير.</p>' % pct)

    out.append('<h2>قبل ما تدوسي تأكيد الطلب: تشك ليست</h2>')
    out.append(
        '<ul>'
        '<li>المقاس مظبوط على جدول المنتج نفسه، مش على مقاسك في متجر تاني.</li>'
        '<li>الكود <b>%s</b> مكتوب صح، من غير مسافات.</li>'
        '<li>سطر الخصم ظاهر بقيمة %s في ملخص السلة.</li>'
        '<li>عنوان التوصيل ورقم الجوال صح — ده أكتر حاجة بتأخر الطلبات.</li>'
        '<li>قريتِ مدة الشحن وسياسة الاسترجاع من صفحة المتجر.</li>'
        '<li>صوّرتي ملخص الطلب قبل الدفع.</li>'
        '</ul>' % (code, pct))

    for head, body in STORE_EXTRA_AR.get(st['slug'], []):
        out.append('<h2>%s</h2>' % head)
        out.append(body)

    out.append('<h2>إزاي تقراي صفحة المنتج قبل ما تضيفيها للسلة</h2>')
    out.append(
        '<p>صفحة المنتج فيها أربع حاجات لازم تقريها قبل السلة: القماش ونسبة الاسترتش، جدول المقاسات، ملاحظة '
        'المقاس على الموديل (طول الموديل والمقاس اللي لابسه)، وسياسة الاستبدال المكتوبة تحت. الحاجات دي بتفرق '
        'أكتر من الصور، لأن الصور بتتصور بإضاءة ومقاس مش دايمًا زي اللي هيوصلك.</p>'
        '<p>ولو الوصف مكتوب فيه «مبطن» أو «غير مبطن»، دي مش تفصيلة صغيرة: المبطن أتقل وأدفأ، وغير المبطن أخف '
        'في الحر. ولو الوصف بيقول «قصة واسعة»، المقاس الأصغر مش هيخليها ضيقة — هي هتفضل واسعة، فخدي مقاسك.</p>'
        '<p>وأخيرًا: لو الصور فيها سعر أو كتابة مش من المتجر نفسه، متعتمديش عليها. احنا بننشر صور من كتالوج '
        'المتجر أو من فيلمه، ومن غير أي سعر.</p>')

    out.append('<h2>لو الكود ما اشتغلش: خطوة بخطوة</h2>')
    out.append(
        '<p>أول حاجة: اتأكدي إنك في السلة مش في صفحة الدفع، وإن الخانة اللي بتكتبي فيها هي خانة الكوبون. تاني '
        'حاجة: امسحي الخانة واكتبي الكود بإيدك بدل النسخ، لأن المسافة اللي في آخر النص بترفض الكود. تالت حاجة: '
        'شوفي لو فيه عرض تلقائي شغال على السلة، لأنه ساعات بيلغي الكود.</p>'
        '<p>لو الكود لسه مش شغال، سيب السلة وارجع بعد شوية — بعض المتاجر بتوقف تطبيق الأكواد لفترة قصيرة. ولو '
        'فضل مش شغال، كلّم خدمة العملاء من صفحة المتجر واسألهم عن الكود بالاسم، ومتبعتلهمش بيانات حسابك.</p>')
    out.append('<h2>سؤال التوفير الحقيقي</h2>')
    out.append(
        '<p>قبل ما تحسبي إنك وفّرتي، احسبي حاجة واحدة: هل كنت هتشتري القطعة دي أصلًا لو مفيش كود؟ لو الجواب لأ، '
        'فاللي دفعته مش توفير، ده مصروف جديد. الكود أداة تخفيض على حاجة محتاجاها، مش سبب لشراء حاجة مش محتاجاها.</p>'
        '<p>ولو الجواب أيوه، فالتوفير الحقيقي هو الفرق بين السعر قبل الكود وبعده، مش نسبة الخصم. النسبة بتكبر '
        'مع السلة الكبيرة، والفلوس اللي بتتوفريها بتكبر مع السلة الصغيرة اللي محتاجاها فعلًا.</p>')
    out.append('<h2>عن %s: اللي بنعرفه واللي لأ</h2>' % name)
    out.append(
        '<p>اللي بنعرفه إن الكود <b>%s</b> بيدي %s على إجمالي الطلب، وإننا جربناه في سلة حقيقية يوم ٢٩ '
        'ديسمبر ٢٠٢٦ والأرقام مسجلة عندنا. واللي مش بنعرفه: سقف الخصم، تاريخ انتهاء الكود، ومدة الشحن — '
        'التلاتة دول مش معلنين على اللي شفناه، فمش بنكتبهم. الصفحة دي بتتحدث لما يبقى عندنا جديد، ومش '
        'بنكتب وعدًا مش مثبت.</p>' % (code, pct))
    return _uniq('\n'.join(out), name)


def extra_en(st):
    name = st['store_en']
    code = st['code']
    pct = st['pct_en']
    out = []

    out.append('<h2>Choosing your size before you apply %s</h2>' % code)
    out.append(
        '<p>Most returns come from sizing, not from the discount. Before you add anything to the cart, take two '
        'measurements: your chest or waist, and your length from shoulder to floor. Then open the product page and '
        'read the size chart the store publishes there. Charts differ from piece to piece, even inside the same '
        'store, so a size you know from another shop does not carry over.</p>'
        '<p>If you land between two sizes, take the larger one on anything worn under other clothes, because a tight '
        'fit cannot be fixed, and the smaller one on loose pieces you would belt anyway. Where the sleeves have '
        'stretch, width matters less than on a piece with fixed fabric sleeves.</p>')

    out.append('<h2>Shipping and returns: where to read them before you pay</h2>')
    out.append(
        '<p>Delivery times, shipping fees and return policies change from season to season and are the store\'s own '
        'responsibility. We print no time and no fee on our pages because we did not see them in the cart we tested, '
        'and we will not print a figure of our own. What to do: open the store\'s shipping and returns pages in the '
        'footer before you confirm the order and check three things — the delivery time to your city, the shipping '
        'fee, and whether returns are open on the exact piece you are buying.</p>'
        '<p>If returns are open, ask yourself one question: could I send this back if the size is wrong? If the answer '
        'is "I am not sure", read the condition again before you pay. After payment the conversation gets harder.</p>')

    out.append('<h2>Six mistakes that lose the discount</h2>')
    out.append(
        '<ul>'
        '<li><b>The wrong letter:</b> some codes contain the letter O, which is easily confused with a zero. If the '
        'code is rejected, try the other character before you leave the cart.</li>'
        '<li><b>A trailing space:</b> a copied code with a space at the end is rejected. Clear the field and type it.</li>'
        '<li><b>The wrong field:</b> a coupon field is not the same as a checkout discount field. Put the code where '
        'the store asks for coupons.</li>'
        '<li><b>A stronger promotion in the cart:</b> if the store is running an automatic sale, the code may be '
        'dropped or replaced. Compare the total before and after.</li>'
        '<li><b>Entering the code after paying:</b> the code goes in before you confirm. There is no field afterwards.</li>'
        '<li><b>Not signing in:</b> the code is applied in the cart, and the cart is tied to your account. Sign in '
        'first so the order is recorded against you.</li>'
        '</ul>')

    out.append('<h2>Checking that the discount actually applied</h2>')
    out.append(
        '<p>Before you press confirm, open the cart summary and look for the discount line. It should name the code and '
        'show %s, and the final total should be lower than the total before the code. If the line is missing, or the '
        'value is smaller than expected, the code did not apply: clear it, type it again, and if it still does not '
        'show, leave the cart and come back later.</p>'
        '<p>Take a screenshot of the order summary before paying. If there is a disagreement later about the discount, '
        'that screenshot is what helps you.</p>' % pct)

    out.append('<h2>When the code is not the best thing in the cart</h2>')
    out.append(
        '<p>The code is not always the cheapest route. When the store runs a seasonal markdown on the same pieces, the '
        'markdown sometimes beats the code, and sometimes the two do not stack. The rule we work by: try both in the '
        'same cart and keep whichever total is lower. Do not let the excitement of a code make you pay more.</p>'
        '<p>And if the code takes %s off the total, its value grows with the size of the cart — but that is not a '
        'reason to buy more than you need. Money saved on an order you did not need is not a saving.</p>' % pct)

    out.append('<h2>Before you confirm: a short checklist</h2>')
    out.append(
        '<ul>'
        '<li>The size matches the product page chart, not a size you know from another store.</li>'
        '<li>The code <b>%s</b> is typed correctly, with no spaces.</li>'
        '<li>The discount line shows %s in the cart summary.</li>'
        '<li>The delivery address and phone number are right — this is the most common cause of delay.</li>'
        '<li>You have read the shipping time and the return policy on the store page.</li>'
        '<li>You have a screenshot of the order summary.</li>'
        '</ul>' % (code, pct))

    for head, body in STORE_EXTRA_EN.get(st['slug'], []):
        out.append('<h2>%s</h2>' % head)
        out.append(body)

    out.append('<h2>Reading a product page before you add to cart</h2>')
    out.append(
        '<p>Four things on a product page matter more than the photos: the fabric and its stretch, the size chart, the '
        'note on the model (their height and the size they wear), and the exchange policy written underneath. Photos are '
        'shot with lighting and on a fit that will not always match what arrives.</p>'
        '<p>If the description says lined or unlined, that is not a detail: lined is heavier and warmer, unlined is lighter '
        'in heat. And if it says the cut is loose, sizing down will not make it fitted; it will still be loose, so take '
        'your size.</p>')
    out.append('<h2>About %s: what we know and what we do not</h2>' % name)
    out.append(
        '<p>What we know is that the code <b>%s</b> takes %s off the order total, and that we tested it in a real cart '
        'on 29 December 2026 with the figures recorded on our side. What we do not know: the discount cap, the expiry '
        'date and the delivery time — none of the three was published in what we saw, so we do not print them. This '
        'page is updated when there is something new, and we do not publish a promise we have not tested.</p>' % (code, pct))
    return _uniq('\n'.join(out), name)


STORE_EXTRA_AR = {
    'sculora': [
        ('مشد بخصر مرتفع ولا كامل الجسم؟',
         '<p>الخصر المرتفع بيغطي من تحت الصدر لحد الفخذ، ومناسب تحت الفساتين والبناطيل الواسعة، ومش بيبان تحت '
         'هدوم ضيقة كتير. المشد الكامل بيغطي الجسم كله وبيبقى أنسب تحت الفساتين المفتوحة من الضهر أو الضيقة، '
         'بس أتقل في اللبس وبيحتاج مقاس أدق.</p>'
         '<p>لو أول مرة تجربي مشد، ابدئي بالخصر المرتفع: أسهل في الاختيار وأقل إحراجًا تحت الهدوم. لو محتاجة شكل '
         'أنعم تحت فستان مناسب، الكامل أحسن.</p>'),
        ('إمتى يبان المشد تحت الهدوم وإمتى لأ',
         '<p>المشد بيبان تحت الهدوم لما يكون أفتح أو أغمق من لون القطعة اللي فوقه، أو لما يكون فيه خط عند الطرف. '
         'الحل مش إنك تشتري مقاس أصغر — الحل إنك تختاري لون قريب من لون الهدوم اللي فوقه وخامة ناعمة مش سميكة.</p>'
         '<p>تحت فستان فاتح اللون الغامق بيبان، وتحت هدوم غامقة الفاتح بيبان. القاعدة: نفس الدرجة، مش نفس اللون.</p>'),
        ('العناية بالمشد عشان يعيش أطول',
         '<p>المشد بيتلف من الغسيل الغلط أسرع من أي حاجة تانية. اغسليه بإيدك أو في برنامج ناعم بمية باردة، ومن '
         'غير منعّم قوي لأنه بيفكك الاسترتش. متعصرهوش في الغسالة، وخففه في الظل مش في الشمس المباشرة.</p>'
         '<p>ولو الاسترتش خف بعد شهور، ده مش عيب في المتجر — دي طبيعة الخامة. وقطعتين بالتبادل بيعيشوا أطول من '
         'قطعة واحدة بتتغسل كل يوم.</p>'),
    ],
    'laafii': [
        ('عباية مناسبات ولا عباية يومي؟',
         '<p>الفرق مش في السعر، الفرق في القماش والتطريز. عباية اليومي قماش أبسط وأخف وبتتحرك معاكي في المشاوير '
         'الطويلة. عباية المناسبات فيها تفاصيل: تطريز أو شريط أو قماش لامع، وبتتلبس مرات أقل.</p>'
         '<p>لو بتشتري قطعة واحدة، خدي اليومي: بتتلبس أكتر وبتحتاج عناية أقل. ولو عندك مناسبة قريبة، خدي '
         'المناسبات بس اختاري قماش ينغسل في البيت مش محتاج تنظيف جاف.</p>'),
        ('إزاي تنسّقي إكسسوار مع العباية',
         '<p>العباية السودة البسيطة بتستحمل أي إكسسوار، والعباية اللي فيها تطريز أو نقش بتحتاج إكسسوار أهدى عشان '
         'الشكل ما يبقاش مزحوم. القاعدة: لو العباية فيها تفصيلة، خلي الإكسسوار سادة. ولو العباية سادة، الإكسسوار '
         'هو اللي بيتكلم.</p>'
         '<p>ولو بتشتري هدية، الإكسسوار أسهل من العباية: مش محتاج مقاس.</p>'),
        ('قبل ما تختاري القطعة: ثلاث أسئلة',
         '<p>الأول: هتتلبس كام مرة في الشهر؟ لو أقل من مرتين، يمكن تكون مش أحسن شراء. التاني: القماش ينغسل في '
         'البيت ولا محتاج تنظيف جاف؟ التالت: عندك حاجة شبيهة؟ السلة بتكبر بسرعة، والخصم مش سبب كافي.</p>'),
    ],
    'alnjmah': [
        ('بشت ولا ربع كلوش ولا نص كلوش؟',
         '<p>دي أسماء بتتكرر في كتالوج العبايات ومعناها مختلف: <b>البشت</b> عباية واسعة مفتوحة من قدام على طريقة '
         'البشت المبطّن، بتمشي معاكي في المناسبات. <b>ربع كلوش</b> واسع من تحت بشكل بسيط ومناسب لليومي والحركة '
         'الكتير. <b>نص كلوش</b> أوسع من ربع كلوش وبيعطي شكل أقوى في الصور والمشي.</p>'
         '<p>ولو مش متأكدة، اقراي وصف القطعة على صفحة المنتج: المتجر بيكتب نوع القصة والقماش، والوصف أدق من اسم '
         'الموديل.</p>'),
        ('إزاي تختاري الطول المناسب',
         '<p>الطول بيتحدد بالطول الكلي للعباية، مش بمقاسك في الهدوم العادية. قيسي طولك من الكتف للأرض وقارنيه '
         'بطول القطعة في جدول المتجر. الفرق اللي بيبان في الصور كتير بيكون فرق طول مش فرق مقاس.</p>'
         '<p>ولو هتلبسيها بكعب زوّدي الطول اللي محتاجاه، ولو بحذاء مسطح الطول الزيادة بيتوسّخ بسرعة.</p>'),
        ('التطريز والقماش: إيه اللي يعيش',
         '<p>التطريز الكمبيوتر بيعيش أطول من اليدوي في الغسيل المتكرر، والقماش المبطن بيحافظ على الشكل أكتر من '
         'الخفيف بس بيبقى أتقل في الصيف. ولو الجو حر، الخفيف غير المبطّن أريح.</p>'
         '<p>واغسلي العباية المطرزة على الناحية المقلوبة وبمية باردة عشان الخيط ما يتفككش.</p>'),
    ],
}

STORE_EXTRA_EN = {
    'sculora': [
        ('High waist or full body?',
         '<p>A high-waist piece covers from under the chest to the thigh, works under dresses and wide trousers, and '
         'stays hidden under most fitted clothes. A full-body piece covers everything and suits open-back or tight '
         'dresses better, but it is heavier to wear and needs a more precise size.</p>'
         '<p>If it is your first shaper, start with the high waist: easier to size and easier to hide. If you need a '
         'smoother line under a fitted dress, the full body does more.</p>'),
        ('When a shaper shows under clothes',
         '<p>A shaper shows when it is lighter or darker than the piece above it, or when its edge creates a line. The '
         'fix is not a smaller size: pick a shade close to the garment above and a smooth rather than thick fabric.</p>'
         '<p>Under a light dress a dark shaper shows; under dark clothes a light one does. Same tone, not the exact colour.</p>'),
    ],
    'laafii': [
        ('Occasion abaya or everyday abaya?',
         '<p>The difference is fabric and detail, not price. An everyday abaya is usually a simpler, lighter cloth that '
         'moves with you through a long day. An occasion abaya carries detail: embroidery, trim or a sheen, and gets '
         'worn far less often.</p>'
         '<p>If you are buying one piece, take the everyday one: it gets worn more and needs less care. If an occasion is '
         'close, take the dressier one but choose a fabric that washes at home rather than one that needs dry cleaning.</p>'),
        ('Matching accessories to an abaya',
         '<p>A plain black abaya carries any accessory; an abaya with embroidery or a print needs quieter pieces so the '
         'look is not crowded. The rule: if the abaya has detail, keep the accessory plain. If the abaya is plain, the '
         'accessory is what speaks.</p>'
         '<p>And if you are buying a gift, accessories are easier than an abaya: no size to get wrong.</p>'),
    ],
    'alnjmah': [
        ('Bisht, quarter flare or half flare?',
         '<p>These names repeat across abaya catalogues and mean different things: a <b>bisht</b> is a wide abaya open at '
         'the front in the manner of a lined cloak, made for occasions. A <b>quarter flare</b> widens gently at the hem '
         'and suits everyday movement. A <b>half flare</b> is wider than a quarter flare and gives a stronger line in '
         'photos and in motion.</p>'
         '<p>If you are unsure, read the product description: the store states the cut and the fabric there, and the '
         'description is more reliable than the model name.</p>'),
        ('Choosing the right length',
         '<p>Length comes from the total length of the abaya, not from your usual clothing size. Measure from shoulder to '
         'floor and compare it with the length in the store chart. What looks like a size difference in photos is often '
         'a length difference.</p>'
         '<p>If you will wear heels, add the height they give you. If you will wear flats, extra length drags and picks '
         'up dirt quickly.</p>'),
    ],
}
