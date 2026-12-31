#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""صفحات عروض Travelpayouts: Yesim (eSIM) · Kiwitaxi (توصيل مطار) · Tiqets (تذاكر معالم).

قرار main ٣١ ديسمبر ٢٠٢٦. اللينكات والـsub id زي ما جت بالحرف (اللينك نفسه شايل sub_id).
مفيش أسعار على أي صفحة. Yesim عليه كود YESIMX (كود المتجر الرسمي، مش متجرب في سلة عندنا).
"""
import io
import json
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
TODAY = '2026-12-31'

STORES = {
    'yesim': {
        'name_ar': 'ييزيم', 'name_en': 'Yesim',
        'link': 'https://yesim.tpo.lv/cl1Gqxty',
        'code': 'YESIMX',
        'title_ar': 'eSIM للسفر من ييزيم: مصر والخليج والتفعيل',
        'title_en': 'Yesim eSIM: Egypt and Gulf travel data',
        'desc_ar': ('eSIM للسفر من ييزيم: بيانات رقمية تغطي مصر والإمارات والسعودية والكويت، وخطوات التفعيل قبل السفر.'),
        'desc_en': ('Yesim travel eSIM: a digital plan covering Egypt, the UAE, Saudi Arabia and Kuwait, and how to activate it.'),
        'h1_ar': 'eSIM للسفر: بيانات في مصر والخليج من غير شريحة ولا تجوال',
        'h1_en': 'Travel eSIM: data in Egypt and the Gulf without a local SIM or roaming',
        'lead_ar': ('الـeSIM شريحة بيانات <b>رقمية</b> بتتحمّل على تليفونك قبل السفر، وبتشتغل أول ما توصل من غير ما تدور على '
                    'شريحة في المطار. ييزيم بيبيع باقات سفر من ضمنها باقة <b>الشرق الأوسط</b> اللي بتغطي مصر والإمارات '
                    'والسعودية والكويت، وفيه كود المتجر <b>YESIMX</b> على أول عملية شراء.'),
        'lead_en': ('An eSIM is a <b>digital</b> data plan you install on your phone before you fly, and it starts working '
                    'when you land, without hunting for a SIM at the airport. Yesim sells travel plans, including a '
                    '<b>Middle East</b> plan covering Egypt, the UAE, Saudi Arabia and Kuwait, and the store has a code, '
                    '<b>YESIMX</b>, for a first purchase.'),
        'facts_ar': [('النوع', 'شريحة بيانات رقمية (eSIM) للسفر — بيانات بس، مفيش رقم تليفون ولا مكالمات'),
                     ('التغطية', 'باقة الشرق الأوسط تغطي مصر والإمارات والسعودية والكويت'),
                     ('التحميل', 'بيتثبت على التليفون قبل السفر، وبيتفعّل عند الوصول'),
                     ('الشريحة الفعلية', 'محتاج تليفون بيدعم eSIM ومش مقفول على شبكة'),
                     ('السعر', 'بيظهر على موقع ييزيم حسب الباقة والمدة — مفيش سعر مكتوب عندنا'),
                     ('الكود', 'YESIMX — كود المتجر الرسمي على أول عملية شراء')],
        'facts_en': [('Type', 'a digital travel data plan (eSIM): data only, no phone number, no calls'),
                     ('Coverage', 'the Middle East plan covers Egypt, the UAE, Saudi Arabia and Kuwait'),
                     ('Install', 'installed on the phone before you fly, and it activates on arrival'),
                     ('Hardware', 'you need an eSIM-capable phone that is not carrier-locked'),
                     ('Price', 'shown on the Yesim site by plan and duration, and we print no price here'),
                     ('Code', 'YESIMX, the store code for a first purchase')],
        'steps_ar': ['اتأكد إن تليفونك بيدعم eSIM (من الإعدادات أو من صفحة الجهاز عند الشركة).',
                     'افتح صفحة ييزيم من الزر فوق، واختار باقة الشرق الأوسط.',
                     'اختار مدة الباقة وحجم البيانات اللي يناسب رحلتك.',
                     'قبل الدفع، اكتب الكود YESIMX في خانة الكود لو الخانة ظاهرة، واتأكد إن الخصم اتطبق في الملخص.',
                     'بعد الشراء، نزّل الـeSIM على تليفونك واتبع خطوات التثبيت قبل السفر.',
                     'عند الوصول، فعّل خط البيانات من إعدادات الشريحة وشوف الشبكة اتوصلت.'],
        'steps_en': ['Check that your phone supports eSIM (in settings, or on the phone model page at your carrier).',
                     'Open the Yesim page from the button above and pick the Middle East plan.',
                     'Choose the duration and data size that fit your trip.',
                     'Before paying, enter YESIMX in the code field if it appears, and confirm the discount shows in the summary.',
                     'After purchase, install the eSIM on your phone and follow the install steps before you fly.',
                     'On arrival, switch the data line on and check that the network connects.'],
        'about_ar': ('<p>ييزيم بيعرض باقات بيانات للسفر بمدد مختلفة، من باقة أيام قليلة لحد باقات أطول، وبيقول على صفحته إن '
                     'الباقة بتتفعّل أول ما تتوصل بشبكة مدعومة، وإن التفعيل لازم يحصل خلال ١٨٠ يوم من الشراء.</p>'
                     '<p>ومن الحاجات اللي بتفرق فعليًا في السفر: الباقة بيانات بس، يعني مفيش رقم تليفون ولا مكالمات عادية — '
                     'المكالمات بتتم عن طريق تطبيقات زي واتساب. وفي نفس الوقت، المشاركة (hotspot) مسموحة من غير رسوم إضافية '
                     'حسب صفحة الباقة، وده بيفرق لو معاك لابتوب أو حد تاني محتاج نت.</p>'),
        'about_en': ('<p>Yesim lists travel data plans in different durations, from a few days to longer ones, and its plan '
                     'page says the plan starts when it connects to a supported network, and that activation has to happen '
                     'within 180 days of purchase.</p>'
                     '<p>Two things matter in practice: the plan is data only, so there is no phone number and no regular '
                     'calls, and calls happen over apps such as WhatsApp. And hotspot use is allowed at no extra cost on '
                     'the plan page, which matters if you are carrying a laptop or travelling with someone else.</p>'),
        'before_ar': ['<li>التليفون بيدعم eSIM فعلًا؟ ده أول شرط، ومفيش استرجاع بيمنع المشكلة دي.</li>',
                      '<li>البلد اللي مسافرها داخل في تغطية الباقة اللي بتشتريها؟</li>',
                      '<li>مدة الباقة كافية لأيام الرحلة، ولا هتحتاج تشحن بيانات زيادة؟</li>',
                      '<li>الباقة بيانات بس: لو محتاج رقم لمكالمات محلية، الـeSIM مش هيديك ده.</li>',
                      '<li>الدفع بيحصل على موقع ييزيم، وبياناتك هناك — مفيش حاجة بتوصلنا.</li>'],
        'before_en': ['<li>Does your phone actually support eSIM? That is the first condition, and it is not something a refund fixes later.</li>',
                      '<li>Is the country you are flying to inside the coverage of the plan you are buying?</li>',
                      '<li>Does the duration cover the whole trip, or will you need a top-up?</li>',
                      '<li>The plan is data only: if you need a number for local calls, an eSIM will not give you that.</li>',
                      '<li>Payment happens on the Yesim site and your details stay there; nothing reaches us.</li>'],
        'faq_ar': [('الكود YESIMX بيشتغل على إيه؟', 'كود المتجر على أول عملية شراء. بيظهر في خانة الكود قبل الدفع، '
                                                  'ولو الخصم مش ظاهر في الملخص متكملش الدفع.'),
                   ('الكود متحقق في سلة عندكم؟', 'لأ. ده كود المتجر الرسمي وبنقوله بصراحة: مش متجرب في سلة عندنا، '
                                              'واللي بيدخل السلة هو اللي يقرر.'),
                   ('الـeSIM بيشتغل في مصر والخليج؟', 'باقة الشرق الأوسط على موقع ييزيم بتغطي مصر والإمارات والسعودية والكويت. '
                                                  'اتأكد من اسم الباقة وبلدك قبل الشراء.'),
                   ('بيحتاج شريحة فعلية؟', 'لأ، الـeSIM بيتثبت رقميًا. بس لازم تليفون بيدعم eSIM ومش مقفول على شبكة.'),
                   ('بيشتغل مكالمات؟', 'الباقة بيانات بس. المكالمات بتبقى عن طريق تطبيقات زي واتساب.'),
                   ('بتكسبوا إزاي من الصفحة دي؟', 'بلينك تتبّع: لو اشتريت من الزرار، ييزيم بيدفع لنا عمولة. السعر اللي بتدفعه ما بيتغيّرش.')],
        'faq_en': [('What does the YESIMX code work on?', 'It is the store code for a first purchase. It appears in the code field before payment, and if the discount does not show in the summary, do not pay.'),
                   ('Is the code tested in your cart?', 'No. It is the store official code and we say so plainly: we have not tested it in a cart, and the cart is what decides.'),
                   ('Does the eSIM work in Egypt and the Gulf?', 'The Middle East plan on the Yesim site covers Egypt, the UAE, Saudi Arabia and Kuwait. Check the plan name and your country before buying.'),
                   ('Do I need a physical SIM?', 'No, the eSIM installs digitally. You do need an eSIM-capable phone that is not carrier-locked.'),
                   ('Can I make calls?', 'The plan is data only. Calls go through apps such as WhatsApp.'),
                   ('How do you earn from this page?', 'Through a tracked link: if you buy from the button, Yesim pays us a commission. The price you pay does not change.')],
    },
    'kiwitaxi': {
        'name_ar': 'كيوي تاكسي', 'name_en': 'Kiwitaxi',
        'link': 'https://kiwitaxi.tpo.lv/tzvW7i9f',
        'code': None,
        'title_ar': 'توصيل المطار مقدمًا: الغردقة وشرم ودبي',
        'title_en': 'Airport transfers: Hurghada, Sharm, Dubai',
        'desc_ar': ('حجز توصيل المطار قبل السفر: سعر ثابت وقت الحجز، استقبال بلوحة اسمك، وانتظار ٩٠ دقيقة لو الطيارة اتأخرت.'),
        'desc_en': ('Airport transfer booked before you fly: fare fixed at booking, meet and greet, 90 minutes free waiting.'),
        'h1_ar': 'توصيل المطار: تحجز قبل السفر بسعر ثابت',
        'h1_en': 'Airport transfers: booked before you fly, at a fare fixed then',
        'lead_ar': ('توصيل المطار اللي بتحجزه قبل السفر مختلف عن اللي بتتفق عليه وانت واقف في صالة الوصول: السعر بيتقفل وقت '
                    'الحجز، والسواق بيستناك بلوحة اسمك، وفيه وقت انتظار لو الطيارة اتأخرت. كيوي تاكسي منصة حجز توصيلات، '
                    'وبتغطي مدن منها <b>الغردقة وشرم الشيخ ودبي وأبوظبي</b>.'),
        'lead_en': ('A transfer you book before you fly is different from one you agree on while standing in arrivals: the '
                    'fare is fixed at booking, the driver waits with your name on a sign, and there is waiting time if the '
                    'flight is late. Kiwitaxi is a transfer booking platform covering cities including '
                    '<b>Hurghada, Sharm, Dubai and Abu Dhabi</b>.'),
        'facts_ar': [('النوع', 'حجز توصيل مطار مقدمًا — مش كود خصم'),
                     ('السعر', 'بيتقفل وقت الحجز، وبيظهر على المنصة قبل الدفع'),
                     ('التغطية', 'مدن منها الغردقة وشرم الشيخ ودبي وأبوظبي'),
                     ('الاستقبال', 'السواق بيستناك بلوحة اسمك، وبيوصلك للعربية'),
                     ('التأخير', 'انتظار ٩٠ دقيقة من غير رسوم لو الطيارة اتأخرت'),
                     ('الإلغاء', 'إعادة جدولة وخيارات إلغاء مرنة حسب نوع الحجز')],
        'facts_en': [('Type', 'an airport transfer booked in advance, not a discount code'),
                     ('Price', 'fixed at booking and shown on the platform before you pay'),
                     ('Coverage', 'cities including Hurghada, Sharm, Dubai and Abu Dhabi'),
                     ('Meeting', 'the driver waits with your name on a sign and walks you to the car'),
                     ('Delays', '90 minutes of waiting at no charge if your flight is late'),
                     ('Cancellation', 'rescheduling and flexible cancellation depending on the booking type')],
        'steps_ar': ['افتح المنصة من الزر فوق.', 'اكتب مدينة الوصول ونقطة الاستلام (المطار) والعنوان اللي رايح له.',
                     'حدد التاريخ ووقت الوصول وعدد الركاب والحقائب.', 'اختار نوع العربية اللي يناسبكم، وشوف السعر النهائي.',
                     'ضيف أي خدمة محتاجها (كرسي أطفال، مياه، محطة زيادة) قبل الدفع.', 'ادفع واحتفظ بتأكيد الحجز — فيه نقطة اللقاء بالتفصيل.'],
        'steps_en': ['Open the platform from the button above.', 'Enter the arrival city, the pickup point (the airport) and where you are going.',
                     'Set the date, arrival time, passengers and luggage.', 'Pick the car type that fits, and read the final fare.',
                     'Add any service you need (child seat, water, an extra stop) before you pay.', 'Pay and keep the confirmation: it carries the meeting point details.'],
        'about_ar': ('<p>المنصة بتقول على صفحتها إن الحجز ممكن قبل الرحلة بـ١٦ ساعة، وإن السعر اللي بتشوفه هو اللي بتدفعه من '
                     'غير رسوم مخفية، وإن السواق بيستناك بلوحة اسمك وبيستقبلك من أول ما تنزل. وفي حالة تأخير الطيارة، '
                     'فيه ٩٠ دقيقة انتظار من غير رسوم.</p>'
                     '<p>وفيه خيارات إضافية بتتحدد قبل الدفع زي كرسي الأطفال أو مياه أو محطة زيادة، ودعم ٢٤ ساعة. الحاجات دي '
                     'مهمة في التوصيل أكتر من أي حاجة تانية، لأنك بتحجزها وانت لسه في بلدك مش وانت واقف في المطار.</p>'),
        'about_en': ('<p>The platform says on its page that you can book from 16 hours before the trip, that the fare you '
                     'see is the fare you pay with no hidden fees, and that the driver meets you with your name on a sign '
                     'from the moment you land. If the flight is late, there are 90 minutes of waiting at no charge.</p>'
                     '<p>Extras are chosen before payment, such as a child seat, water or an extra stop, and support runs '
                     '24/7. Those details matter more in a transfer than anywhere else, because you set them while still '
                     'at home rather than standing in the airport.</p>'),
        'before_ar': ['<li>نقطة اللقاء مكتوبة في التأكيد؟ في مطارات كتير فيه أكتر من صالة وصول.</li>',
                      '<li>وقت الوصول اللي كتبته هو وقت هبوط الطيارة، ولا وقت خروجك من الجوازات؟</li>',
                      '<li>عدد الحقائب مظبوط؟ العربية بتتحدد على الأساس ده.</li>',
                      '<li>السعر نهائي ولا فيه رسوم إضافية في الطريق (مواقف، رسوم طريق)؟</li>',
                      '<li>الإلغاء وإعادة الجدولة: اقرا شروط نوع الحجز قبل الدفع.</li>'],
        'before_en': ['<li>Is the meeting point written in the confirmation? Many airports have more than one arrivals hall.</li>',
                      '<li>Is the arrival time you entered the landing time, or the time you clear passport control?</li>',
                      '<li>Is the luggage count right? The car is assigned on that basis.</li>',
                      '<li>Is the fare final, or are there extra charges on the way (parking, road tolls)?</li>',
                      '<li>Cancellation and rescheduling: read the terms for your booking type before paying.</li>'],
        'faq_ar': [('فيه كود خصم لكيوي تاكسي؟', 'لأ، مفيش كود. الحجز نفسه هو العرض، والسعر بيتقفل وقت الحجز.'),
                   ('بيغطي مصر والخليج؟', 'مدن منها الغردقة وشرم الشيخ ودبي وأبوظبي. اكتب مدينتك في المنصة ولو مش موجودة يبقى مش مغطاة.'),
                   ('لو الطيارة اتأخرت؟', 'المنصة بتقول إن فيه ٩٠ دقيقة انتظار من غير رسوم. اكتب رقم رحلة الطيران في الحجز عشان يتابعوها.'),
                   ('بدفع إمتى؟', 'الدفع بيحصل وقت الحجز على المنصة، والسعر ظاهر قبل الدفع.'),
                   ('ينفع ألغي؟', 'فيه إعادة جدولة وخيارات إلغاء، وشروطها بتختلف حسب نوع الحجز — اقراها قبل الدفع.'),
                   ('بتكسبوا إزاي من الصفحة دي؟', 'بلينك تتبّع: لو حجزت من الزرار، المنصة بتدفع لنا عمولة. السعر اللي بتدفعه ما بيتغيّرش.')],
        'faq_en': [('Is there a Kiwitaxi discount code?', 'No, there is no code. The booking itself is the offer, and the fare is fixed at booking.'),
                   ('Does it cover Egypt and the Gulf?', 'Cities including Hurghada, Sharm, Dubai and Abu Dhabi. Enter your city on the platform, and if it is not there, it is not covered.'),
                   ('What if the flight is late?', 'The platform says there are 90 minutes of waiting at no charge. Put your flight number in the booking so it can be tracked.'),
                   ('When do I pay?', 'Payment happens at booking on the platform, and the fare is shown before you pay.'),
                   ('Can I cancel?', 'There is rescheduling and there are cancellation options, and the terms differ by booking type: read them before paying.'),
                   ('How do you earn from this page?', 'Through a tracked link: if you book from the button, the platform pays us a commission. The price you pay does not change.')],
    },
    'tiqets': {
        'name_ar': 'تيقيتس', 'name_en': 'Tiqets',
        'link': 'https://tiqets.tpo.lv/GsQeUvbC',
        'code': None,
        'title_ar': 'تذاكر معالم دبي من تيقيتس: برج خليفة',
        'title_en': 'Dubai attraction tickets from Tiqets',
        'desc_ar': ('تذاكر معالم دبي من تيقيتس: برج خليفة وجلوبال فيليج وسفاري الصحراء، مع اختيار الوقت قبل الوصول.'),
        'desc_en': ('Dubai attraction tickets from Tiqets: Burj Khalifa, Global Village and desert safaris, with a time slot.'),
        'h1_ar': 'تذاكر معالم دبي: اختار الوقت قبل ما توصل',
        'h1_en': 'Dubai attraction tickets: choose your time before you arrive',
        'lead_ar': ('تذاكر المعالم بتتشرى قبل السفر لسبب واحد: <b>الوقت</b>. في أماكن زي برج خليفة بتختار سlot زمني، ولو '
                    'وصلت من غير تذكرة ممكن تلاقي أقرب وقت متاح مش اللي إنت عايزه. تيقيتس منصة تذاكر بتعرض معالم دبي '
                    'وجولاتها، والتذكرة بتوصلك على تليفونك.'),
        'lead_en': ('Attraction tickets get bought before the trip for one reason: <b>the time slot</b>. Places such as the '
                    'Burj Khalifa work on timed entry, and arriving without a ticket can leave you with whatever slot is '
                    'left rather than the one you wanted. Tiqets is a ticket platform listing Dubai attractions and tours, '
                    'and the ticket arrives on your phone.'),
        'facts_ar': [('النوع', 'منصة تذاكر معالم وجولات — مفيش كود خصم'),
                     ('المدينة', 'دبي: برج خليفة وجلوبال فيليج وسفاري الصحراء وجولات المدينة'),
                     ('التوقيت', 'أماكن كتير بتشتغل بوقت محدد، فبتختار الـslot وقت الحجز'),
                     ('التذكرة', 'بتوصلك على تليفونك، وبتتدخل بباركود عند المدخل'),
                     ('السعر', 'بيظهر على المنصة حسب المعلم والتاريخ — مفيش سعر مكتوب عندنا'),
                     ('الإلغاء', 'بيختلف من تذكرة لتانية، ومكتوب على صفحة كل تذكرة')],
        'facts_en': [('Type', 'an attractions and tours ticket platform, not a discount code'),
                     ('City', 'Dubai: Burj Khalifa, Global Village, desert safaris and city tours'),
                     ('Timing', 'many attractions run timed entry, so you choose the slot when booking'),
                     ('Ticket', 'it arrives on your phone and is scanned at the entrance'),
                     ('Price', 'shown on the platform by attraction and date, and we print no price here'),
                     ('Cancellation', 'it differs by ticket and is written on each ticket page')],
        'steps_ar': ['افتح صفحة دبي من الزر فوق.', 'اختار المعلم اللي عايزه (برج خليفة أو جلوبال فيليج أو جولة).',
                     'حدد التاريخ والوقت المتاح.', 'اقرا اللي مشمول في التذكرة: الدخول بس ولا فيه مرشد أو نقل.',
                     'اقرا شرط الإلغاء والتعديل للتذكرة دي تحديدًا.', 'ادفع، ونزّل التذكرة على تليفونك قبل اليوم.'],
        'steps_en': ['Open the Dubai page from the button above.', 'Pick the attraction you want (Burj Khalifa, Global Village, or a tour).',
                     'Choose the date and an available time.', 'Read what the ticket includes: entry only, or a guide and transport as well.',
                     'Read the cancellation and change terms for that specific ticket.', 'Pay, and download the ticket to your phone before the day.'],
        'about_ar': ('<p>صفحة دبي على المنصة بتقسم المعالم لمجموعات: طبيعة وحياة برية، ألعاب وترفيه، جولات في المدينة، '
                     'رحلات مراكب، وأكل وشرب. وأول المعالم في القايمة برج خليفة، وجلوبال فيليج، وسفاري الصحراء.</p>'
                     '<p>وميزة التذاكر المسبقة مش السعر، هي إنك بتقفل الوقت. المعالم اللي بتشتغل بمواعيد بتحجز عدد محدد كل '
                     'نص ساعة، وده اللي بيفرق في يومك: بدل ما توصل وتستنى، إنت داخل في الوقت اللي اخترته.</p>'),
        'about_en': ('<p>The Dubai page groups attractions into nature and wildlife, games and entertainment, city tours, '
                     'cruises and boat tours, and food and drinks. The top of the list is the Burj Khalifa, Global Village '
                     'and desert safaris.</p>'
                     '<p>The point of a pre-bought ticket is not the price, it is the time. Attractions with timed entry sell '
                     'a fixed number per slot, and that is what changes your day: instead of arriving and waiting, you '
                     'enter at the time you chose.</p>'),
        'before_ar': ['<li>التاريخ والوقت اللي اخترتهم مطابقين ليومك فعلًا؟</li>',
                      '<li>التذكرة بتدخل من أنهي مدخل؟ بعض المعالم ليها أكتر من مدخل.</li>',
                      '<li>فيه شرط لبس أو سن أو هوية في المكان ده؟</li>',
                      '<li>التذكرة بتشتغل من الموبايل ولا لازم تتطبع؟</li>',
                      '<li>شرط الإلغاء: بعض التذاكر نهائية، وده مكتوب على صفحتها.</li>'],
        'before_en': ['<li>Do the date and time you picked match your day?</li>',
                      '<li>Which entrance does the ticket use? Some attractions have more than one.</li>',
                      '<li>Is there a dress code, age limit or ID requirement at this place?</li>',
                      '<li>Does the ticket work from the phone, or does it need printing?</li>',
                      '<li>The cancellation terms: some tickets are final, and it says so on the ticket page.</li>'],
        'faq_ar': [('فيه كود خصم لتيقيتس؟', 'لأ، مفيش كود. التذكرة بتتشرى من المنصة، والسعر ظاهر قبل الدفع.'),
                   ('التذكرة بتوصل إزاي؟', 'بتوصلك على تليفونك بعد الدفع، وبتتدخل بباركود عند المدخل.'),
                   ('ينفع أختار الوقت؟', 'أماكن كتير في دبي بتشتغل بوقت محدد، وبتختار الـslot وقت الحجز لو متاح.'),
                   ('ينفع ألغي؟', 'بيختلف حسب التذكرة، ومكتوب على صفحة كل تذكرة قبل الدفع.'),
                   ('دبي بس؟', 'الصفحة اللي بنوصلك ليها هي معالم دبي. المنصة عندها مدن تانية، بس اللي بنتكلم عنه هنا دبي.'),
                   ('بتكسبوا إزاي من الصفحة دي؟', 'بلينك تتبّع: لو اشتريت من الزرار، المنصة بتدفع لنا عمولة. السعر اللي بتدفعه ما بيتغيّرش.')],
        'faq_en': [('Is there a Tiqets discount code?', 'No, there is no code. The ticket is bought on the platform, and the price is shown before you pay.'),
                   ('How does the ticket arrive?', 'It arrives on your phone after payment and is scanned at the entrance.'),
                   ('Can I pick the time?', 'Many Dubai attractions run timed entry, and you choose the slot at booking when one is available.'),
                   ('Can I cancel?', 'It differs by ticket, and it is written on each ticket page before you pay.'),
                   ('Dubai only?', 'The page we link to is Dubai attractions. The platform covers other cities, but Dubai is what this page is about.'),
                   ('How do you earn from this page?', 'Through a tracked link: if you buy from the button, the platform pays us a commission. The price you pay does not change.')],
    },
}


def head(store, slug, ar, prefix):
    url = '%s/%s' % (SITE, slug) if ar else '%s/en/%s' % (SITE, slug)
    alt = '%s/en/%s' % (SITE, slug) if ar else '%s/%s' % (SITE, slug)
    title = store['title_ar'] if ar else store['title_en']
    desc = store['desc_ar'] if ar else store['desc_en']
    h1 = store['h1_ar'] if ar else store['h1_en']
    graph = [
        {'@type': 'WebPage', '@id': url + '#page', 'url': url, 'name': h1, 'description': desc,
         'inLanguage': 'ar' if ar else 'en', 'dateModified': TODAY, 'isPartOf': {'@id': SITE + '/#site'}},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'الرئيسية' if ar else 'Home', 'item': SITE + ('/' if ar else '/en/')},
            {'@type': 'ListItem', 'position': 2, 'name': 'المقالات' if ar else 'Articles', 'item': SITE + ('/articles' if ar else '/en/articles')},
            {'@type': 'ListItem', 'position': 3, 'name': store['name_ar'] if ar else store['name_en'], 'item': url}]},
        {'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
            for q, a in (store['faq_ar'] if ar else store['faq_en'])]},
    ]
    ld = '<script type="application/ld+json">%s</script>' % json.dumps(
        {'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False)
    s = prefix
    s = re.sub(r'<title>.*?</title>', '<title>%s</title>' % title, s, count=1)
    s = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % desc, s, count=1)
    for prop in ('og:title', 'twitter:title'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop), lambda m: m.group(1) + h1 + m.group(2), s, count=1)
    for prop in ('og:description', 'twitter:description'):
        s = re.sub(r'(<meta (?:property|name)="%s" content=")[^"]*(")' % re.escape(prop), lambda m: m.group(1) + desc + m.group(2), s, count=1)
    s = re.sub(r'(<meta property="og:url" content=")[^"]*(")', lambda m: m.group(1) + url + m.group(2), s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="%s">' % url, s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="ar" href="[^"]*">', '<link rel="alternate" hreflang="ar" href="%s">' % (url if ar else alt), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="en" href="[^"]*">', '<link rel="alternate" hreflang="en" href="%s">' % (alt if ar else url), s, count=1)
    s = re.sub(r'<link rel="alternate" hreflang="x-default" href="[^"]*">', '<link rel="alternate" hreflang="x-default" href="%s">' % (url if ar else alt), s, count=1)
    s = re.sub(r'<a class="lang-switch" href="[^"]*" hreflang="[a-z-]+" lang="[a-z]+">.*?</a>',
               '<a class="lang-switch" href="%s" hreflang="%s" lang="%s"><span class="ls-tgt" lang="%s">%s</span></a>'
               % (alt, 'en' if ar else 'ar', 'en' if ar else 'ar', 'en' if ar else 'ar', 'English' if ar else 'عربي'),
               s, count=1, flags=re.S)
    s = re.sub(r'<script type="application/ld\+json">\{"@context": "https://schema\.org".*?</script>', ld, s, count=1, flags=re.S)
    return s


def body(store, slug, ar):
    name = store['name_ar'] if ar else store['name_en']
    link = store['link']
    btn_label = ('افتح %s' % name) if ar else ('Open %s' % name)
    btn_sub = ('بيفتح المتجر في تبويب جديد' if ar else 'Opens the store in a new tab')
    if store['code']:
        btn_sub = ('بيفتح المتجر في تبويب جديد — والكود %s تحت' % store['code']) if ar else ('Opens the store in a new tab, code %s below' % store['code'])
    crumbs = ('<p class="crumbs"><a href="%s/">الرئيسية</a> &larr; <a href="%s/articles">المقالات</a> &larr; %s '
              '<a class="lang-switch" href="%s/en/%s" hreflang="en" lang="en"><span class="ls-tgt" lang="en">English</span></a></p>'
              % (SITE, SITE, name, SITE, slug)) if ar else \
             ('<p class="crumbs"><a href="%s/en/">Home</a> &larr; <a href="%s/en/articles">Articles</a> &larr; %s '
              '<a class="lang-switch" href="%s/%s" hreflang="ar" lang="ar"><span class="ls-tgt" lang="ar">عربي</span></a></p>'
              % (SITE, SITE, name, SITE, slug))
    meta = ('<p class="meta-row"><span>رابط تتبّع رسمي</span><span>آخر تحديث <b>٢٠٢٦-١٢-٣١</b></span></p>' if ar
            else '<p class="meta-row"><span>Official tracked link</span><span>Last updated <b>2026-12-31</b></span></p>')
    fine = ('<p class="fine">لو اشتريت من الرابط اللي فوق، الشراء بيتم عن طريقنا — والسعر هو نفسه سعر المتجر، من غير أي زيادة.</p>' if ar
            else '<p class="fine">If you buy from the link above, the purchase comes through us, and the price is the store price with nothing added.</p>')
    btn = ('<a class="btn-coupon" href="%s" target="_blank" rel="sponsored noopener nofollow" data-name="%s">'
           '<span class="bc-1">%s</span><span class="bc-2">%s</span></a>' % (link, name, btn_label, btn_sub))
    code_box = ''
    if store['code']:
        code_box = ('<div class="code-cta"><p class="code-cta-k"><span>%s</span><b>%s</b></p>'
                    '<button class="btn-coupon" type="button" data-coupon data-code="%s" data-open="%s" data-name="%s">'
                    '<span class="bc-1">%s</span><span class="bc-2">%s</span></button>'
                    '<p class="lk-order"><b>%s</b><span>%s</span></p></div>'
                    % (('كود المتجر على أول عملية شراء' if ar else 'Store code for a first purchase'), store['code'],
                       store['code'], link, name,
                       ('انسخ الكود وافتح المتجر' if ar else 'Copy the code and open the store'),
                       ('ضغطة واحدة: نسخ + فتح المتجر' if ar else 'One tap: copy and open the store'),
                       ('دوس على لينك الشراء الأول، وبعدين حط الكود.' if ar else 'Press the store link first, then use the code.'),
                       ('الكود لوحده مش بيتحسبلنا، واللينك هو اللي بيخلّي الطلب يوصلنا.' if ar
                        else 'The code on its own is not counted to us; the link is what makes the order reach us.')))
    facts = store['facts_ar'] if ar else store['facts_en']
    facts_html = ''.join('<dt>%s</dt><dd>%s</dd>' % (k, v) for k, v in facts)
    steps = store['steps_ar'] if ar else store['steps_en']
    steps_html = ''.join('<li>%s</li>' % x for x in steps)
    before = store['before_ar'] if ar else store['before_en']
    before_html = ''.join(before)
    faq = store['faq_ar'] if ar else store['faq_en']
    faq_html = ''.join('<details><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    about = store['about_ar'] if ar else store['about_en']
    lead = store['lead_ar'] if ar else store['lead_en']
    h1 = store['h1_ar'] if ar else store['h1_en']
    h2 = ('باختصار', 'الخطوات', 'إيه اللي بتشتريه بالظبط', 'قبل ما تدفع', 'أسئلة بتتكرر') if ar else \
         ('In short', 'The steps', 'What you are actually buying', 'Before you pay', 'Common questions')
    art = ('<p class="store-art"><a class="btn-ghost" href="%s/articles/%s">%s</a></p>'
           % (SITE, slug, 'اقرا الدليل الكامل' if ar else 'Read the full guide'))
    return ('''<section class="phero phero-store" data-store="%(slug)s">
<div class="wrap">
  %(crumbs)s
  <div class="phero-head"><h1>%(h1)s</h1></div>
  <p class="lead">%(lead)s</p>
  %(meta)s
  %(fine)s
</div>
</section>
<div class="wrap narrow">
  <p class="store-art">%(btn)s</p>
  %(code_box)s
  %(art)s
  <h2>%(h2_0)s</h2>
  <dl class="facts">%(facts)s</dl>
  <h2>%(h2_1)s</h2>
  <ol class="steps">%(steps)s</ol>
  <h2>%(h2_2)s</h2>
  %(about)s
  <h2>%(h2_3)s</h2>
  <ul>%(before)s</ul>
  <h2>%(h2_4)s</h2>
  %(faq)s
</div>
''' % {'slug': slug, 'crumbs': crumbs, 'h1': h1, 'lead': lead, 'meta': meta, 'fine': fine, 'btn': btn,
       'code_box': code_box, 'art': art, 'h2_0': h2[0], 'facts': facts_html, 'h2_1': h2[1], 'steps': steps_html,
       'h2_2': h2[2], 'about': about, 'h2_3': h2[3], 'before': before_html, 'h2_4': h2[4], 'faq': faq_html})


def main():
    for slug, store in STORES.items():
        for ar, base in ((True, 'airalo.html'), (False, 'en/airalo.html')):
            src = io.open(os.path.join(ROOT, base), encoding='utf-8').read()
            cut = src.index('<section class="phero phero-store"')
            tail = src.index('<!-- site-articles:start -->')
            prefix, suffix = src[:cut], src[tail:]
            out = head(store, slug, ar, prefix) + body(store, slug, ar) + suffix
            rel = ('%s.html' % slug) if ar else ('en/%s.html' % slug)
            io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8').write(out)
            print('wrote', rel, len(out))


if __name__ == '__main__':
    main()
