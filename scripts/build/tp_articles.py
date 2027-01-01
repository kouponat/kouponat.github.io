#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""مقالات عروض Travelpayouts: Yesim · Kiwitaxi · Tiqets (عربي وإنجليزي).

قرار main ٣١ ديسمبر ٢٠٢٦. مفيش أسعار، وكل معلومة عن المتجر منسوبة لصفحته وقت الفتح.
"""
import io
import json
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
TODAY = '2026-12-31'

A = {}

A['yesim'] = {
    'images': [('img/tp-yesim-1.webp', 'باقة الشرق الأوسط من ييزيم — صورة المنتج من صفحة الباقة', 'Yesim Middle East plan, product image from the plan page'), ('img/tp-yesim-2.webp', 'باقة أوروبا من ييزيم — صورة المنتج من صفحة الباقة', 'Yesim Europe plan, product image from the plan page'), ('img/tp-yesim-3.webp', 'باقة أفريقيا من ييزيم — صورة المنتج من صفحة الباقة', 'Yesim Africa plan, product image from the plan page')],
    'faq_h_ar': 'أسئلة عن ييزيم وeSIM', 'faq_h_en': 'Questions about Yesim and eSIM',
    'name_ar': 'ييزيم', 'name_en': 'Yesim',
    'link': 'https://yesim.tpo.lv/cl1Gqxty',
    'code': 'YESIMX',
    'title_ar': 'eSIM للسفر: إزاي تشتري بيانات لمصر والخليج وتفعّلها',
    'title_en': 'Travel eSIM: buying data for Egypt and the Gulf',
    'desc_ar': ('دليل شراء eSIM للسفر: ليه بديل التجوال، اللي بتشتريه بالظبط، خطوات التفعيل، والكود الرسمي YESIMX.'),
    'desc_en': ('A travel eSIM buying guide: why it beats roaming, what you actually buy, activation steps, and the store code YESIMX.'),
    'h1_ar': 'eSIM للسفر: إزاي تشتري بيانات لمصر والخليج وتفعّلها قبل ما تسافر',
    'h1_en': 'Travel eSIM: buying data for Egypt and the Gulf before you fly',
    'lead_ar': ('الـeSIM بقى أشهر طريقة لبيانات السفر لسبب بسيط: بتشتريه وانت في بيتك، وبيشتغل أول ما توصل. المقال ده '
                'بيقول إيه اللي بتشتريه بالظبط، وإيه اللي يتوقف عليه إنه يشتغل، وإزاي تفعّله على تليفونك قبل السفر.'),
    'lead_en': ('An eSIM has become the usual way to get travel data for one simple reason: you buy it at home and it '
                'works when you land. This article says what you are actually buying, what decides whether it works, '
                'and how to install it before you fly.'),
    'sections_ar': [
        ('ليه eSIM بدل التجوال أو شريحة من المطار', [
            'التجوال بيشتغل من غير أي مجهود، وده السبب الوحيد اللي بيخلي الناس تختاره. المشكلة إن السعر بيتحدد من شركة '
            'الشبكة اللي انت عليها، وممكن تكتشفه بعد ما ترجع من السفر. الـeSIM مختلف في حاجة واحدة: إنت بتشتري باقة '
            'بسعر معروف قبل السفر، وبتحطها على تليفونك قبل ما تسافر، فمفيش مفاجآت.',
            'والشريحة من المطار ليها مشكلة تانية: بتضيع وقت في صالة الوصول، ومحتاج جوازك ومكان بيع شريحة شغال، ولو '
            'وصلت بالليل ممكن تلاقي كل حاجة مقفولة. الـeSIM بيخلص من البيت في دقايق.',
        ]),
        ('إيه اللي بتشتريه بالظبط', [
            'الـeSIM شريحة <b>رقمية</b>: ملف بيتحمّل على تليفونك، وبيتعامل زي أي شريحة تانية. ييزيم بيبيع باقات بيانات '
            'للسفر، ومنها باقة <b>الشرق الأوسط</b> اللي بتغطي مصر والإمارات والسعودية والكويت، وبتشتغل كشريحة واحدة بعدة '
            'بلدان مع تبديل تلقائي بين الشبكات.',
            'وفي تفاصيل على صفحة الباقة بتفرق قبل الشراء: الباقة <b>بيانات بس</b>، يعني مفيش رقم تليفون ولا مكالمات عادية، '
            'والمشاركة (hotspot) مسموحة من غير رسوم إضافية. والصفحة بتقول إن التفعيل لازم يحصل خلال ١٨٠ يوم من الشراء، '
            'وإن مدة الباقة بتبدأ من أول اتصال بشبكة مدعومة.',
        ]),
        ('الكود الرسمي: YESIMX', [
            'المتجر عنده كود على أول عملية شراء: <b>YESIMX</b>. الكود ده <b>مش متجرب في سلة عندنا</b>، وبنقولها صريحة: '
            'اللي بيقرر هو السلة. لو الكود اتطبق، هتلاقي سطر خصم ظاهر في ملخص الطلب قبل الدفع. لو مش ظاهر، متكملش الدفع '
            'وتستنى، لأن الدفع من غير سطر خصم معناه إنك دفعت السعر الكامل.',
            'وفيه نقطة تانية: الكود لوحده مش بيتحسبلنا. اللينك هو اللي بيخلّي الطلب يوصلنا، فدوس على لينك الشراء الأول '
            'وبعدين حط الكود.',
        ]),
        ('الخطوات قبل السفر', [
            'أول حاجة: اتأكد إن تليفونك بيدعم eSIM. ده مش تفصيلة صغيرة، لأنه لو التليفون مش بيدعمها مفيش حل بعد الشراء. '
            'تاني حاجة: اتأكد إن البلد اللي مسافرها داخل في تغطية الباقة اللي بتشتريها، وده مكتوب على صفحة الباقة.',
            'بعد الشراء، نزّل الـeSIM على التليفون واتبع خطوات التثبيت، وسيبها متوقفة لحد ما تسافر. لما توصل، فعّل خط '
            'البيانات من الإعدادات وشوف الشبكة اتوصلت. ولو محتاج بيانات زيادة، الصفحة بتقول إن فيه إمكانية شحن الباقة.',
        ]),
        ('حاجات لازم تعرفها قبل ما تدفع', [
            'الباقة بيانات بس، فلو محتاج رقم لمكالمات محلية أو رسائل بنك، الـeSIM مش هيديك ده. المكالمات هتكون عن طريق '
            'تطبيقات زي واتساب على النت.',
            'والدفع بيحصل على موقع ييزيم، وبياناتك هناك. إحنا بنوصلك للمتجر بلينك تتبّع، والسعر اللي بتدفعه هو سعر المتجر '
            'من غير أي زيادة من عندنا.',
        ]),
    ],
    'sections_en': [
        ('Why an eSIM instead of roaming or an airport SIM', [
            'Roaming works with no effort, and that is the only reason people pick it. The problem is that the price is '
            'set by your own carrier and can land after you get home. An eSIM differs in one thing: you buy a plan at a '
            'known price before the trip and install it before you fly, so there is no surprise.',
            'An airport SIM has a second problem: it costs time in arrivals, needs your passport and an open shop, and a '
            'late-night landing can leave everything shut. An eSIM is done at home in minutes.',
        ]),
        ('What you are actually buying', [
            'An eSIM is a <b>digital</b> SIM: a profile installed on your phone that behaves like any other SIM. Yesim '
            'sells travel data plans, including a <b>Middle East</b> plan covering Egypt, the UAE, Saudi Arabia and '
            'Kuwait, working as one SIM across several countries with automatic network switching.',
            'A few details on the plan page matter before buying: the plan is <b>data only</b>, so no phone number and no '
            'regular calls, and hotspot use is allowed at no extra cost. The page also says activation has to happen '
            'within 180 days of purchase, and the plan starts at the first connection to a supported network.',
        ]),
        ('The store code: YESIMX', [
            'The store has a code for a first purchase: <b>YESIMX</b>. We have <b>not tested it in a cart</b>, and we say '
            'that plainly: the cart decides. If the code applies, you will see a discount line in the order summary '
            'before payment. If it does not, do not pay, because paying without a discount line means you paid full price.',
            'One more thing: the code on its own is not counted to us. The link is what makes the order reach us, so '
            'press the store link first and then use the code.',
        ]),
        ('The steps before you fly', [
            'First: check that your phone supports eSIM. That is not a small detail, because if it does not, there is no '
            'fix after purchase. Second: check that the country you are flying to is inside the coverage of the plan you '
            'are buying, which is written on the plan page.',
            'After purchase, install the eSIM and follow the install steps, and leave it switched off until you travel. '
            'On arrival, turn the data line on and check that the network connects. If you need more data, the page says '
            'the plan can be topped up.',
        ]),
        ('What to know before you pay', [
            'The plan is data only, so if you need a number for local calls or bank messages, an eSIM will not give you '
            'that. Calls happen over apps such as WhatsApp, on the data connection.',
            'Payment happens on the Yesim site and your details stay there. We take you to the store through a tracked '
            'link, and the price you pay is the store price with nothing added by us.',
        ]),
    ],
    'faq_ar': [('الكود YESIMX متحقق في سلة عندكم؟', 'لأ، وبنقولها صريحة في المقال وفي الصفحة. ده كود المتجر الرسمي، والسلة هي اللي بتقرر.'),
               ('الـeSIM بيشتغل في مصر والخليج؟', 'باقة الشرق الأوسط على الموقع بتغطي مصر والإمارات والسعودية والكويت. اتأكد من الباقة وبلدك قبل الشراء.'),
               ('بيحتاج تليفون معين؟', 'أيوه: تليفون بيدعم eSIM ومش مقفول على شبكة.'),
               ('بيشتغل مكالمات؟', 'الباقة بيانات بس، والمكالمات بتتم عن طريق تطبيقات زي واتساب.'),
               ('لو مشيت على بلد تانية في نفس الرحلة؟', 'الباقة نفسها بتغطي أكتر من بلد وبتنقل تلقائيًا بين الشبكات حسب صفحة الباقة.')],
    'faq_en': [('Is YESIMX tested in your cart?', 'No, and we say so plainly in the article and on the page. It is the store official code, and the cart decides.'),
               ('Does the eSIM work in Egypt and the Gulf?', 'The Middle East plan covers Egypt, the UAE, Saudi Arabia and Kuwait. Check the plan and your country before buying.'),
               ('Does it need a specific phone?', 'Yes: an eSIM-capable phone that is not carrier-locked.'),
               ('Can I make calls?', 'The plan is data only, and calls go through apps such as WhatsApp.'),
               ('What if I move between countries on the same trip?', 'The plan covers more than one country and switches networks automatically, per the plan page.')],
}

A['kiwitaxi'] = {
    'images': [('img/tp-kiwitaxi-1.webp', 'حجز التوصيل من البيت قبل السفر — صورة من صفحة كيوي تاكسي', 'Booking the transfer from home, image from the Kiwitaxi page'), ('img/tp-kiwitaxi-2.webp', 'الوصول للعربية بعد اللقاء في المطار — صورة من صفحة كيوي تاكسي', 'Walking to the car after the airport meeting, image from the Kiwitaxi page'), ('img/tp-kiwitaxi-3.webp', 'السواق بيستناك بلوحة اسمك — صورة من صفحة كيوي تاكسي', 'The driver waiting with your name, image from the Kiwitaxi page')],
    'faq_h_ar': 'أسئلة عن توصيل المطار', 'faq_h_en': 'Questions about airport transfers',
    'name_ar': 'كيوي تاكسي', 'name_en': 'Kiwitaxi',
    'link': 'https://kiwitaxi.tpo.lv/tzvW7i9f',
    'code': None,
    'title_ar': 'توصيل المطار: إزاي تحجزه قبل السفر وتسيبك من المفاصلة',
    'title_en': 'Airport transfers: how to book before you fly',
    'desc_ar': ('دليل حجز توصيل المطار مقدمًا: السعر الثابت، نقطة اللقاء، وقت الانتظار، والإلغاء، ومدن مصر والخليج المغطاة.'),
    'desc_en': ('A guide to booking an airport transfer ahead: fixed fare, meeting point, waiting time, cancellation, and the covered cities.'),
    'h1_ar': 'توصيل المطار: إزاي تحجزه قبل السفر وتسيبك من المفاصلة',
    'h1_en': 'Airport transfers: how to book before you fly and skip the haggling',
    'lead_ar': ('التوصيل من المطار هو أول حاجة بتحصل بعد الهبوط، ولو مش محجوز مقدمًا بيبقى أغلى وأبطأ وأكتر حاجة بتوتر '
                'في الرحلة. المقال ده بيقول إيه اللي بيتقفل وقت الحجز، وإيه اللي تراجعه قبل ما تدفع.'),
    'lead_en': ('The ride from the airport is the first thing that happens after landing, and if it is not booked ahead it '
                'is the most expensive, slowest and most stressful part of the trip. This article says what gets fixed at '
                'booking, and what to check before you pay.'),
    'sections_ar': [
        ('المشكلة مع التوصيل غير المحجوز', [
            'لما تنزل من صالة الوصول، إنت مش في وضع بيفاوض: فيه شنط في إيدك، وممكن يكون معاك أطفال، والبدائل مش واضحة. '
            'ده بالظبط الوضع اللي فيه السعر بيرتفع، لأن العرض بيجيلك من واحد شافك واقف مش من منصة بتقارن.',
            'الحجز المقدم بيقلب الترتيب: السعر بيتقفل وانت في بيتك، والسواق بيستناك، وانت مش مضطر تقرر وانت تعبان.',
        ]),
        ('إيه اللي بيتقفل وقت الحجز', [
            'المنصة بتقول على صفحتها إن السعر اللي بتشوفه هو اللي بتدفعه، من غير رسوم مخفية، وإن الحجز ممكن قبل الرحلة '
            'بـ١٦ ساعة. وده الرقم اللي بيفرق: لو رحلتك بكرة الصبح، لازم تحجز قبلها بيوم على الأقل.',
            'وبتحدد وقت الحجز: نوع العربية، عدد الركاب والحقائب، وأي خدمة إضافية زي كرسي أطفال أو مياه أو محطة زيادة. '
            'والسواق بيستناك بلوحة اسمك من أول ما تنزل، وبيوصللك شنطك للعربية.',
        ]),
        ('لو الطيارة اتأخرت', [
            'التأخير مش حالة استثنائية، هو السبب الأول للقلق في التوصيل. المنصة بتقول إن فيه <b>٩٠ دقيقة انتظار</b> من غير '
            'رسوم لو الطيارة اتأخرت، ودعم ٢٤ ساعة. عشان ده يشتغل صح، اكتب رقم رحلة الطيران في الحجز عشان يتابعوا الهبوط '
            'الفعلين مش الوقت اللي كتبته.',
        ]),
        ('الغردقة وشرم ودبي وأبوظبي', [
            'المنصة بتغطي مدن كتير، ومنها في منطقتنا: <b>الغردقة وشرم الشيخ ودبي وأبوظبي</b>. ولو مدينتك مش موجودة في '
            'المنصة، يبقى مش مغطاة، ومفيش فايدة إنك تحجز لمطار تاني وتستنى.',
            'وفي كل مدينة، نقطة اللقاء هي أهم حاجة في التأكيد: بعض المطارات ليها أكتر من صالة وصول، ورقم صالة الوصول '
            'اللي مكتوب في التأكيد هو اللي بيمنع اللف حول المبنى.',
        ]),
        ('قبل ما تدفع', [
            'اقرا شرط الإلغاء وإعادة الجدولة لنوع الحجز بتاعك، لأن الشروط بتختلف. والسعر النهائي: هل فيه رسوم إضافية في '
            'الطريق زي مواقف أو رسوم طريق؟ لو مش واضح، اسأل الدعم قبل الدفع.',
            'والدفع بيحصل على المنصة، وإحنا بنوصلك ليها بلينك تتبّع. السعر اللي بتدفعه هو سعر المنصة من غير أي زيادة من عندنا.',
        ]),
    ],
    'sections_en': [
        ('The problem with an unbooked transfer', [
            'When you walk out of arrivals you are not in a position to negotiate: you are holding bags, maybe with kids, '
            'and the alternatives are not clear. That is exactly the situation where the price goes up, because the offer '
            'comes from someone who saw you standing there, not from a platform comparing options.',
            'Booking ahead flips the order: the fare is fixed while you are at home, the driver is waiting, and you are '
            'not deciding while exhausted.',
        ]),
        ('What gets fixed at booking', [
            'The platform says on its page that the fare you see is the fare you pay, with no hidden fees, and that you can '
            'book from 16 hours before the trip. That number matters: if your flight is tomorrow morning, you need to book '
            'at least a day ahead.',
            'At booking you set the car type, the passenger and luggage count, and any extra such as a child seat, water or '
            'an extra stop. The driver waits with your name on a sign from the moment you land and helps with the bags.',
        ]),
        ('If the flight is late', [
            'Delays are not the exception; they are the first reason people worry about a transfer. The platform says there '
            'are <b>90 minutes of waiting</b> at no charge if the flight is late, plus 24/7 support. For that to work, put '
            'the flight number in the booking so the actual landing is tracked, not the time you typed.',
        ]),
        ('Hurghada, Sharm, Dubai and Abu Dhabi', [
            'The platform covers many cities, including in our region: <b>Hurghada, Sharm, Dubai and Abu Dhabi</b>. If your '
            'city is not on the platform, it is not covered, and booking to another airport will not help.',
            'In every city the meeting point is the most important line in the confirmation: some airports have more than '
            'one arrivals hall, and the hall written in the confirmation is what stops you circling the building.',
        ]),
        ('Before you pay', [
            'Read the cancellation and rescheduling terms for your booking type, because they differ. And the final fare: '
            'are there extra charges on the way such as parking or road tolls? If it is not clear, ask support before paying.',
            'Payment happens on the platform, and we take you there through a tracked link. The price you pay is the '
            'platform price with nothing added by us.',
        ]),
    ],
    'faq_ar': [('فيه كود خصم؟', 'لأ. الحجز نفسه هو العرض، والسعر بيتقفل وقت الحجز.'),
               ('أحجز قبلها بـكام؟', 'المنصة بتقول من ١٦ ساعة قبل الرحلة.'),
               ('لو الطيارة اتأخرت؟', '٩٠ دقيقة انتظار من غير رسوم حسب المنصة، واكتب رقم الرحلة في الحجز.'),
               ('بيغطي مصر؟', 'الغردقة وشرم الشيخ من المدن المغطاة، واكتب مدينتك في المنصة للتأكيد.'),
               ('ألغي إزاي؟', 'فيه إعادة جدولة وخيارات إلغاء، وشروطها حسب نوع الحجز ومكتوبة قبل الدفع.')],
    'faq_en': [('Is there a discount code?', 'No. The booking itself is the offer, and the fare is fixed at booking.'),
               ('How far ahead can I book?', 'The platform says from 16 hours before the trip.'),
               ('What if the flight is late?', '90 minutes of waiting at no charge per the platform, with the flight number in the booking.'),
               ('Does it cover Egypt?', 'Hurghada and Sharm are among the covered cities; enter your city on the platform to confirm.'),
               ('How do I cancel?', 'There is rescheduling and there are cancellation options, with terms by booking type, shown before payment.')],
}

A['tiqets'] = {
    'images': [('img/tp-tiqets-1.jpg', 'برج خليفة في دبي — صورة المعلم من كتالوج تيقيتس', 'Burj Khalifa in Dubai, attraction image from Tiqets'), ('img/tp-tiqets-2.jpg', 'جلوبال فيليج في دبي — صورة المعلم من كتالوج تيقيتس', 'Global Village in Dubai, attraction image from Tiqets'), ('img/tp-tiqets-3.jpg', 'سفاري الصحراء في دبي — صورة الجولة من كتالوج تيقيتس', 'Desert safari in Dubai, tour image from Tiqets')],
    'faq_h_ar': 'أسئلة عن تذاكر دبي', 'faq_h_en': 'Questions about Dubai tickets',
    'name_ar': 'تيقيتس', 'name_en': 'Tiqets',
    'link': 'https://tiqets.tpo.lv/GsQeUvbC',
    'code': None,
    'title_ar': 'تذاكر معالم دبي: إزاي تختار الوقت وتتفادى الطابور',
    'title_en': 'Dubai attraction tickets: picking the time slot',
    'desc_ar': ('دليل شراء تذاكر معالم دبي: الوقت المحدد، اللي مشمول في التذكرة، شرط الإلغاء، وأول المعالم في القايمة.'),
    'desc_en': ('A guide to buying Dubai attraction tickets: timed entry, what the ticket includes, cancellation terms, and the top attractions.'),
    'h1_ar': 'تذاكر معالم دبي: إزاي تختار الوقت وتتفادى الطابور',
    'h1_en': 'Dubai attraction tickets: how to pick the time and skip the queue',
    'lead_ar': ('في دبي، أكبر فرق بين يوم حلو ويوم متعب هو التوقيت. المعالم الكبيرة بتشتغل بمواعيد، والتذكرة المسبقة '
                'بتقفل الوقت قبل ما تسافر. المقال ده بيقول إيه اللي تراجعه قبل ما تشتري تذكرة أي معلم.'),
    'lead_en': ('In Dubai, the biggest difference between a good day and a tiring one is timing. Big attractions run timed '
                'entry, and a ticket bought ahead locks the slot before you travel. This article says what to check before '
                'buying a ticket for any attraction.'),
    'sections_ar': [
        ('ليه التذكرة المسبقة مش مسألة سعر', [
            'الناس بتشتري التذاكر مقدمًا وهي فاكرة إن المكسب في السعر. المكسب الحقيقي في <b>الوقت</b>: المعالم اللي بتشتغل '
            'بمواعيد بتبيع عدد محدد كل فترة، واللي بيوصل من غير تذكرة بياخد اللي فاضل، وممكن ميفضلش حاجة في اليوم اللي إنت فيه.',
            'وفي نفس الوقت، التذكرة المسبقة بتخليك تدخل بباركود من غير طابور شباك التذاكر. في معلم زي برج خليفة، الطابور '
            'ده هو اللي بياكل ساعة من يومك.',
        ]),
        ('إيه اللي في صفحة دبي على المنصة', [
            'صفحة دبي بتقسم المعالم لمجموعات: طبيعة وحياة برية، ألعاب وترفيه، جولات في المدينة، رحلات مراكب، وأكل وشرب. '
            'والقايمة بتتغير مع الوقت، فالأرقام اللي بتشوفها هي أرقام اللحظة اللي فتحت فيها الصفحة.',
            'وأول المعالم في القايمة برج خليفة، وجلوبال فيليج، وسفاري الصحراء. وكل واحد فيهم مختلف في نوع التذكرة: '
            'برج خليفة وقت محدد، وسفاري الصحراء رحلة بمواعيد وتشمل حاجات تانية حسب العرض.',
        ]),
        ('اللي تراجعه قبل ما تشتري أي تذكرة', [
            'أول حاجة: التذكرة بتدخل من أنهي مدخل، لأن بعض المعالم ليها أكتر من مدخل والتذكرة بتتكتب على واحد بس. '
            'تاني حاجة: اللي مشمول — دخول بس، ولا فيه مرشد أو نقل أو أكل.',
            'تالت حاجة: شرط الإلغاء. بعض التذاكر نهائية ومش بترجع، وده مكتوب على صفحة التذكرة قبل الدفع. رابع حاجة: هل '
            'التذكرة بتشتغل من الموبايل ولا لازم تتطبع، وهل فيه شرط لبس أو سن أو هوية في المكان.',
        ]),
        ('التخطيط ليوم فيه أكتر من معلم', [
            'لو يومك فيه أكتر من معلم، الوقت هو اللي بيحدد الترتيب. ابدأ بالمعلم اللي وقته محدود وقفل تذكرته الأول، '
            'وسيب الجولات الحرة في النص. وفي دبي، المسافات بين المناطق أطول مما تتوقع، فمتخططش معلمين متباعدين في نفس '
            'النص ساعة.',
            'والأسعار مش مكتوبة عندنا في أي صفحة، لأنها بتتغير مع المواسم والعروض. السعر الحالي بتشوفه على المنصة قبل الدفع.',
        ]),
        ('حاجات مش بنعرفها وبنقولها', [
            'إحنا مش بنضمن توفّر وقت معين في يوم معين، ومش بنقول إن التذكرة أرخص من شباك المعلم نفسه. اللي بنقوله إن التذكرة '
            'بتقفل وقت، وده اللي بيفرق في يومك.',
            'ولو التذكرة اللي عايزها مش متاحة، جرب تاريخ تاني أو معلم تاني في نفس المنطقة بدل ما تلف. والدفع بيحصل على '
            'المنصة، وإحنا بنوصلك ليها بلينك تتبّع والسعر ما بيتغيّرش.',
        ]),
    ],
    'sections_en': [
        ('Why a ticket bought ahead is not about price', [
            'People buy tickets in advance thinking the win is the price. The real win is <b>the time</b>: attractions with '
            'timed entry sell a fixed number per slot, and someone who arrives without a ticket takes whatever is left, '
            'which can be nothing on the day you are there.',
            'A ticket bought ahead also gets you in with a barcode instead of the ticket-office queue. At a place like the '
            'Burj Khalifa, that queue is the hour it takes out of your day.',
        ]),
        ('What the Dubai page shows', [
            'The Dubai page groups attractions into nature and wildlife, games and entertainment, city tours, cruises and '
            'boat tours, and food and drinks. The list changes over time, so the numbers you see are the numbers at the '
            'moment you opened the page.',
            'The top of the list is the Burj Khalifa, Global Village and desert safaris. Each works differently: the Burj '
            'Khalifa is timed entry, while a desert safari is a scheduled trip that includes other things depending on the '
            'offer.',
        ]),
        ('What to check before buying any ticket', [
            'First: which entrance the ticket uses, because some attractions have more than one and the ticket is tied to '
            'one of them. Second: what is included, entry only, or a guide, transport or food as well.',
            'Third: the cancellation terms. Some tickets are final and non-refundable, and it says so on the ticket page '
            'before payment. Fourth: does the ticket work from the phone or need printing, and is there a dress code, age '
            'limit or ID requirement at the venue.',
        ]),
        ('Planning a day with more than one attraction', [
            'If your day holds more than one attraction, the time decides the order. Start with the one that has a fixed '
            'slot and lock that ticket first, then put the flexible tours in between. In Dubai, distances between areas '
            'are longer than they look, so do not plan two far-apart attractions in the same hour.',
            'We print no prices on any page, because they move with seasons and offers. The current price is on the '
            'platform before you pay.',
        ]),
        ('What we cannot promise about Dubai tickets', [
            'We do not guarantee a specific slot on a specific day, and we do not claim a ticket is cheaper than the '
            'attraction box office. What we say is that a ticket locks a time, and that is what changes your day.',
            'If the ticket you want is not available, try another date or another attraction in the same area instead of '
            'going round in circles. Payment happens on the platform, we take you there through a tracked link, and the '
            'price does not change.',
        ]),
    ],
    'faq_ar': [('فيه كود خصم؟', 'لأ، مفيش كود. التذكرة بتتشرى من المنصة والسعر ظاهر قبل الدفع.'),
               ('أختار الوقت إزاي؟', 'المعلم اللي بيشتغل بمواعيد بيعرض الأوقات المتاحة وقت الحجز.'),
               ('التذكرة بترجع؟', 'بيختلف حسب التذكرة، والشرط مكتوب على صفحتها قبل الدفع.'),
               ('دبي بس؟', 'الصفحة اللي بنوصلك ليها معالم دبي. المنصة عندها مدن تانية، بس اللي بنتكلم عنه هنا دبي.'),
               ('فيه أسعار عندكم؟', 'لأ. مفيش سعر مكتوب على أي صفحة، والسعر الحالي على المنصة.')],
    'faq_en': [('Is there a discount code?', 'No. The ticket is bought on the platform, and the price is shown before you pay.'),
               ('How do I pick the time?', 'An attraction with timed entry shows the available slots at booking.'),
               ('Is the ticket refundable?', 'It differs by ticket, and the term is written on its page before payment.'),
               ('Dubai only?', 'The page we link to is Dubai attractions. The platform covers other cities, but Dubai is what this page is about.'),
               ('Do you show prices?', 'No. No price is printed on any page; the current price is on the platform.')],
}


# أقسام إضافية من ملف بيانات (عشان النص يفضل في مكان واحد بعيد عن الكود)
_extra_path = os.path.join(ROOT, 'data', 'tp_articles_extra.json')
if os.path.exists(_extra_path):
    _extra = json.load(io.open(_extra_path, encoding='utf-8'))
    for _slug, _langs in _extra.items():
        if _slug in A:
            A[_slug]['sections_ar'] = A[_slug]['sections_ar'] + _langs.get('ar', [])
            A[_slug]['sections_en'] = A[_slug]['sections_en'] + _langs.get('en', [])

def build(store, slug, ar):
    name = store['name_ar'] if ar else store['name_en']
    link = store['link']
    title = store['title_ar'] if ar else store['title_en']
    desc = store['desc_ar'] if ar else store['desc_en']
    h1 = store['h1_ar'] if ar else store['h1_en']
    lead = store['lead_ar'] if ar else store['lead_en']
    url = '%s/articles/%s' % (SITE, slug) if ar else '%s/en/articles/%s' % (SITE, slug)
    alt = '%s/en/articles/%s' % (SITE, slug) if ar else '%s/articles/%s' % (SITE, slug)
    sections = store['sections_ar'] if ar else store['sections_en']
    faq = store['faq_ar'] if ar else store['faq_en']
    figs = []
    for src, cap_ar, cap_en in store.get('images', []):
        alt = cap_ar if ar else cap_en
        figs.append('<figure class="store-photo"><img src="%s/%s" alt="%s" width="836" height="904" loading="lazy" decoding="async">'
                    '<figcaption>%s</figcaption></figure>' % (SITE, src, alt, alt))
    chunks = []
    for idx, (h2, paras) in enumerate(sections):
        chunks.append('<h2>%s</h2>' % h2)
        chunks.extend('<p>%s</p>' % x for x in paras)
        if figs and idx == 0:
            chunks.append(figs.pop(0))
        elif figs and idx == len(sections) // 2:
            chunks.append(figs.pop(0))
    chunks.extend(figs)
    body = '\n'.join(chunks)
    if store['code']:
        code_html = ('<div class="code-cta"><p class="code-cta-k"><span>%s</span><b>%s</b></p>'
                     '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
                     '<span class="bc-1">%s</span><span class="bc-2">%s</span></button>'
                     '<p class="lk-order"><b>%s</b><span>%s</span></p></div>'
                     % (('كود المتجر على أول عملية شراء' if ar else 'Store code for a first purchase'), store['code'],
                        store['code'], link, name,
                        ('انسخ الكود وافتح المتجر' if ar else 'Copy the code and open the store'),
                        ('ضغطة واحدة: نسخ + فتح المتجر' if ar else 'One tap: copy and open the store'),
                        ('دوس على لينك الشراء الأول، وبعدين حط الكود.' if ar else 'Press the store link first, then use the code.'),
                        ('الكود لوحده مش بيتحسبلنا، واللينك هو اللي بيخلّي الطلب يوصلنا.' if ar else 'The code on its own is not counted to us; the link is what makes the order reach us.')))
    else:
        code_html = ('<p class="store-art"><a class="btn-coupon" href="%s" target="_blank" rel="sponsored noopener nofollow" data-name="%s">'
                     '<span class="bc-1">%s</span><span class="bc-2">%s</span></a></p>'
                     % (link, name, ('افتح %s' % name) if ar else ('Open %s' % name),
                        ('بيفتح المتجر في تبويب جديد' if ar else 'Opens the store in a new tab')))
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    store_link = ('<p class="store-art"><a class="btn-ghost" href="%s/%s">%s</a></p>'
                  % (SITE, slug, ('صفحة %s على الموقع' % name) if ar else ('The %s page' % name)))
    crumbs = ('<p class="crumbs"><a href="%s/">الرئيسية</a> &larr; <a href="%s/articles">المقالات</a> &larr; %s</p>'
              % (SITE, SITE, name)) if ar else \
             ('<p class="crumbs"><a href="%s/en/">Home</a> &larr; <a href="%s/en/articles">Articles</a> &larr; %s</p>'
              % (SITE, SITE, name))
    meta = ('<p class="meta-row"><span>نُشر: <time datetime="%s">٢٠٢٦-١٢-٣١</time></span>'
            '<span>آخر تحديث: <time datetime="%s">٢٠٢٦-١٢-٣١</time></span>'
            '<span>النوع: <b>%s</b></span></p>' % (TODAY, TODAY, ('كود متجر' if store['code'] else 'لينك بدون كود'))) if ar else \
           ('<p class="meta-row"><span>Published: <time datetime="%s">2026-12-31</time></span>'
            '<span>Last updated: <time datetime="%s">2026-12-31</time></span>'
            '<span>Type: <b>%s</b></span></p>' % (TODAY, TODAY, ('store code' if store['code'] else 'link, no code')))
    hero = ('<section class="phero small"><div class="wrap narrow">\n  %s\n'
            '  <div class="phero-head"><h1>%s</h1></div>\n  %s\n  <p class="lead">%s</p>\n</div></section>\n'
            '<div class="wrap narrow">\n%s\n' % (crumbs, h1, meta, lead, code_html))
    faq_h = (store.get('faq_h_ar', 'أسئلة بتتكرر') if ar else store.get('faq_h_en', 'Common questions'))
    tail_html = ('\n<h2>%s</h2>\n%s\n%s\n</div>\n</article>\n' % (faq_h, faq_html, store_link))
    graph = [
        {'@type': 'Article', '@id': url, 'url': url, 'headline': h1, 'description': desc,
         'inLanguage': 'ar' if ar else 'en', 'datePublished': TODAY, 'dateModified': TODAY,
         'author': {'@type': 'Organization', 'name': 'الكود الصح' if ar else 'Al-Koud Al-Sahih'},
         'publisher': {'@type': 'Organization', 'name': 'الكود الصح' if ar else 'Al-Koud Al-Sahih', 'url': SITE},
         'isPartOf': {'@id': SITE + '/#site'}},
        {'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in faq]},
    ]
    ld = '<script type="application/ld+json">%s</script>' % json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
    return {'title': title, 'desc': desc, 'url': url, 'alt': alt, 'h1': h1, 'ld': ld,
            'html': hero + body + tail_html}


def apply_head(s, info, ar):
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % info['title'], s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % info['desc'], s, count=1)
    for prop in ('og:title', 'twitter:title'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop), lambda m: m.group(1) + info['h1'] + m.group(2), s, count=1)
    for prop in ('og:description', 'twitter:description'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop), lambda m: m.group(1) + info['desc'] + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + info['url'] + m.group(2), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % info['url'], s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">', '<link rel="alternate" hreflang="ar" href="%s">' % (info['url'] if ar else info['alt']), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', '<link rel="alternate" hreflang="en" href="%s">' % (info['alt'] if ar else info['url']), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', '<link rel="alternate" hreflang="x-default" href="%s">' % (info['url'] if ar else info['alt']), s, count=1)
    s = re.sub(r'<a class="lang-switch" href="[^"]*" hreflang="[a-z-]+" lang="[a-z]+">.*?</a>',
               '<a class="lang-switch" href="%s" hreflang="%s" lang="%s"><span class="ls-tgt" lang="%s">%s</span></a>'
               % (info['alt'], 'en' if ar else 'ar', 'en' if ar else 'ar', 'en' if ar else 'ar', 'English' if ar else 'عربي'),
               s, count=1, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema\.org".*?</script>', info['ld'], s, count=1, flags=re.S)
    return s


def main():
    for slug, store in A.items():
        for ar, base in ((True, 'articles/zukhrf.html'), (False, 'en/articles/zukhrf.html')):
            src = io.open(os.path.join(ROOT, base), encoding='utf-8').read()
            cut = src.index('<section class="phero')
            tail = src.index('<!-- site-articles:start -->')
            prefix, suffix = src[:cut], src[tail:]
            info = build(store, slug, ar)
            out = apply_head(prefix, info, ar) + info['html'] + suffix
            rel = ('articles/%s.html' % slug) if ar else ('en/articles/%s.html' % slug)
            io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(out)
            txt = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', out, flags=re.S)
            txt = re.sub(r'<[^>]+>', ' ', txt)
            print('wrote', rel, len(out), 'words~', len(txt.split()))


if __name__ == '__main__':
    main()
