# خطة المحتوى — كوبونات الخليج

آخر تحديث: 2026-12-21

## القاعدة

كل مقال بيتكتب حوالين **كود متجر واحد**، لأن البحث اللي بنقدر نكسبه هو البحث بالكود نفسه:
المنافسين بيستهدفوا «كود خصم مينيسو» بأكوادهم (M50, ANA, ARAB3)، ومحدش بيستهدف CM6AO أو CM6IF أو CM6L.
فكل مقال لازم يحمل في العنوان والوصف والـ schema الكودَ نفسه، ويجاوب سؤال حقيقي بيسأله اللي شاف الكود.

شروط أي مقال قبل النشر:

- شروط المتجر الحقيقية بس: النسبة، الحد الأدنى والأقصى، البلد، التاريخ، الاستثناءات. مفيش رقم ولا تاريخ مخترع.
- اللي مش منشور في الشروط، بنقول إنه مش منشور.
- صورة منتج واحدة على الأقل من المتجر (من `img/`، أصلها صورة منتج من المتجر).
- فيديو المتجر من قناة يوتيوب (بيتحدّث أوتوماتيك من `scripts/sync_videos.py` — أي مقال جديد لازم يتضاف في `data/videos.json` تحت `articles`).
- لينكات داخلية: صفحة المتجر + الدليل الكامل لنفس المتجر + المقالات التانية.
- نفس الـ structured data بتاع الموقع: Article + BreadcrumbList + FAQPage + VideoObject.
- CSP زي ما هو (مفيش سكربت أو ستايل أو صورة من دومين بره المسموح).
- مفيش نشر قبل ما الصفحة تتشاف على الموقع الحقيقي.

## مين بيملك الاستعلام

استعلام «كود خصم [متجر] [كود]» بيملكه **صفحة المتجر** (`/noon.html` وأخواتها): هي اللي فيها الكود في
العنوان والـ H1 وزر النسخ ولينك الأفلييت. المقال في `/articles/` بيستهدف نية تانية (إزاي تستخدم الكود،
إيه اللي تشتريه، الأقسام والفروع) وبيفتح بجملة فيها لينك بكلمة «كود خصم [متجر] [كود]» لصفحة المتجر.
ممنوع أي صفحة تانية تحط العبارة دي في عنوانها أو H1 أو نص لينك ليها، وأي مقال جديد يلتزم بالقاعدة دي.

## المنشور

| المقال | المتجر | الكود | الرابط |
| --- | --- | --- | --- |
| صفحة الكود والشروط (صاحب الاستعلام) | نون | ARWA2014 | /noon.html |
| إزاي تستخدم الكود وحساب الكاش باك | نون | ARWA2014 | /articles/noon.html |
| صفحة الكود والشروط (صاحب الاستعلام) | مينيسو | CM6AO | /miniso.html |
| دليل الشراء من مينيسو | مينيسو | CM6AO | /articles/miniso.html |
| الكود مش شغال؟ الأسباب والحل | مينيسو | CM6AO | /articles/miniso-code-not-working.html |
| الشحن المجاني والكميات | نخيل العجوة | CM6L | /articles/nakeel-cm6l-shipping.html |
| الشروط: المنشور وغير المنشور | ناتشورال تاتش | CM6IF | /articles/natural-touch-cm6if-terms.html |
| صفحة الكود والشروط (صاحب الاستعلام) | نخيل العجوة | CM6L | /nakeel-aljwa.html |
| دليل شراء العجوة | نخيل العجوة | CM6L | /articles/nakeel-aljwa.html |
| صفحة الكود والشروط (صاحب الاستعلام) | ناتشورال تاتش | CM6IF | /natural-touch.html |
| دليل الشراء من ناتشورال تاتش | ناتشورال تاتش | CM6IF | /articles/natural-touch.html |

## اللي جاي بالترتيب

0. **قبل أي حاجة: الكود لازم يكون متجرَّب في السلة.** الكود اللي في قائمة برنامج الأفلييت مش دليل إنه شغال؛
   اتشال كودين من الموقع النهاردة بسبب ده. ممنوع نكتب مقال جديد على كود مش متأكدين إنه بيشتغل.

1. **كود خصم نون ARWA2014: الكاش باك إمتى يوصل وإزاي تتابعه** — مسموح، بشرط: اللي نون بتنشره بس.
   لو الشروط مش بتقول إمتى الكاش باك بيوصل، المقال يقول إن التوقيت مش منشور وبيشرح إزاي تشوفه في حسابك.
   ممنوع رقم أيام، وممنوع رقم من مدونة أو منتدى. (/articles/noon-arwa2014-cashback.html)
2. **كود خصم نخيل العجوة CM6L للضيافة والهدايا** — بعد التأكد إن CM6L متجرَّب في السلة. (/articles/nakeel-cm6l-gifting.html)

### موقوف لحد نتيجة اختبار السلة

- **CM6IF (ناتشورال تاتش)**: ✅ متجرَّب في السلة 2026-12-21: طلب 24.99 ريال، خصم 2.50، الإجمالي 22.49
  (10% بالظبط)، والمتجر أكّد إن الكوبون اتطبق، واشتغل على منتج عليه خصم أصلاً. مسموح نبني عليه.
- **CM6AO (مينيسو)**: نفس القاعدة، ممنوع أي حاجة جديدة عليه لحد التأكيد.

إيقاع النشر: مقال جديد كل ٦–٨ ساعات على الأكثر، مش دفعة واحدة.

## تحديث الدوريات

- نون ARWA2014 بينتهي 31 ديسمبر 2026 — قبل التاريخ ده، المقالات وصفحة المتجر لازم تتحدّث أو الكود يتشال.
- مينيسو CM6AO لحد 12 يونيو 2027.
- نخيل العجوة CM6L لحد 18 ديسمبر 2027.
- ناتشورال تاتش CM6IF من غير تاريخ منشور.
- كل مقال جديد يتضاف في: `index.html`، `articles.html`، `sitemap.xml`، `data/videos.json`، وقائمة «مقالات تانية» في المقالات القديمة.
- صور المنتجات الحالية ٣ لكل متجر؛ لما نضيف مقالات جديدة نجيب صور منتجات إضافية من المتجر نفسه.

## أفكار لسه محتاجة تحقق

- كاش باك نون: توقيت الوصول — محتاج مصدر رسمي.
- كودات جديدة من برنامج الأفلييت لأي متجر — أول ما توصل، صفحة المتجر + مقال.
- المقارنة بين الأكواد الأربعة في مقال واحد — بس بعد ما يبقى لكل كود صفحة قوية.

## دفعة أكواد لينك عربي (2026-12-20)

١٦ كود صادر من برنامج المتجر نفسه في وصف الحملة على لينك عربي، وكل واحد ليه صفحة متجر بكوده ولينك التتبع بتاعه:

| المتجر | الكود | الخصم | البلد | الصفحة |
| --- | --- | --- | --- | --- |
| إل جي السعودية | SJAL30 | 10% | السعودية | /lg.html |
| ماماز اند باباز | ADM45 | 15% | السعودية والإمارات والكويت | /mamas-and-papas.html |
| مترو برازيل | WALEED10 | 10% | جميع دول العالم | /metro-brazil.html |
| نزيه | ADM62 | 10% | السعودية | /nazih.html |
| كوفي بريت | CB10 | 10% | السعودية والخليج | /cafe-britt.html |
| بلندز | AMD-008 | 10% | السعودية والخليج | /blends.html |
| برفيوم كو | AD15 | 10% | السعودية والخليج | /perfume-co.html |
| السكر ستور | LA11 | 5% | السعودية والخليج | /sukkar-store.html |
| سكون | LA1 | 5% | السعودية | /sukon.html |
| سمارت هب | LA1 | 5% | السعودية | /smart-hub.html |
| شنطتي | LA | 5% | السعودية | /shantati.html |
| لوشا | LA | 5% | جميع دول العالم | /lusha.html |
| مصاغات الأربش | Link | 5% | جميع دول العالم | /alarbash.html |
| ناتفِيتا | LA01 | 5% | السعودية والخليج | /natvita.html |
| فندق الحياة ان | LA | 5% | السعودية | /alhayah-in.html |
| منصة سلة | S45ZG5LE | 10% شهري / 20% سنوي | غير مذكورة | /salla.html |

قاعدة إلزامية من وصف كل حملة: الكود ما ينفعش ينشر لوحده، لازم يتفتح مع لينك التتبع وإلا الطلب ما يتحسبش.
وممنوع نشر الكود أو اللينك على حسابات المتجر نفسها، وممنوع جوجل أدز بأي كلمة.

### اللي ناقص في الدفعة دي

1. تلاتة من الـ19 ملهمش بانر على الحساب، فملهمش لينك تتبع لسه: بشتي LA2020، ديرمازون C55، شركة سالا G944GOV. محتاجين deeplink من البانل.
2. مقال لكل متجر من الستاشر، بسؤال مختلف عن «كود خصم [المتجر] [الكود]» اللي صفحة المتجر بتملكه.
3. صور منتجات: مواقع المتاجر بتمنع السحب المباشر، فلازم براوزر يجمعها وتتحفظ محلياً (الـ CSP بيمنع الصور من دومين بره).
4. ٨ متاجر من الستاشر شعارهم في البرنامج بكسل فاضي، فبيظهر اسم المتجر كبلاتة نص لحد ما نجيب الشعار.

## حالة الدفعة (آخر تحديث 2026-12-20 21:00)

**صفحات المتاجر:** 16 صفحة كود + صفحة نمشي NMS79. كلها فيها الكود، ونص برنامج المتجر بالحرف،
وحساب الخصم على أمثلة، وأسباب إن الكود ما يتحسبش، وأسئلة شائعة، ومكان فيديو فاضي، وبيانات منظمة.
- صور منتجات حقيقية: mamas-and-papas، metro-brazil، perfume-co، sukkar-store، alarbash (صور مجموعات)،
  shantatii، natvita، lusha، smart-hub (صور أقسام مش منتجات).
- من غير صور: lg، nazih، cafe-britt، blends، sukon، alhayah-in، salla.
  السبب: lg و nazih و salla بيرجعوا 403 لأي طلب، sukon.sa و alhayahin.sa مش بيردّوا،
  و blends و cafe-britt مالهمش غير لوجو وبانرات مش واضحة.
- شعارات: 8 متاجر شعارهم في البرنامج بكسل فاضي، فبيظهر اسم المتجر كبلاتة نص.

**المقالات:** 11 مقال جديد + 5 قديم = 16، كلهم في articles.html والهوم والـ sitemap.
الجديد: namshi، lg، mamas-and-papas، metro-brazil، sukkar-store، perfume-co، nazih، natvita، blends، cafe-britt، salla.

**فيديوهات:** مفيش أي فيديو متضمّن. الأماكن جاهزة، والمصدر هيكون يوتيوب من قناة الموقع نفسها.

**مفتوح:**
1. تذكرة لينك عربي عن الأكواد الستة المشكوك فيها (LA ×3، Link، LA1 ×2) — بوابة الدعم محتاجة تسجيل دخول تاني.
2. Deeplink لتلاتة حملات ملهمش بانر: بشتي LA2020، ديرمازون C55، شركة سالا G944GOV.
3. صور لـ 7 متاجر لسه من غير صور.
4. أربع مقالات ناقصة لو حبينا مقال لكل صفحة: سكون، سمارت هب، الأربش، الحياة ان.

## 2026-12-20 late
- 18 store pages live: 16 code pages + bshti (LA2020) + dermazon (C55). Sitemap 49 URLs.
- Deeplinks generated on LinkAraby: بشتي https://bshti.com/?a_aid=664d0203263e9&a_cid=8b95f0eb ; ديرمازون https://www.dermazonestore.com/?a_aid=664d0203263e9&a_cid=6afaa00a
- شركة سالا (G944GOV) blocked: generator says salaentertainment.com is not among LinkAraby's offers; the request form (bit.ly/DeeplinkRequest) is a Google Form restricted to LinkAraby's org. No link, no page.
- The six doubtful codes (لوشا LA, شنطتي LA, فندق الحياة ان LA, مصاغات الأربش Link, سكون LA1, سمارت هب LA1) were re-read live in the campaigns list on 2026-12-20 21:01 EET and read exactly like that; they are not truncated. Ticket sent to affiliate@linkaraby.com from mnour.fm@gmail.com, subject «تأكيد صلاحية ٦ أكواد خصم», gmail id 1a294d0506117ed7. No follow-up to be sent.
- Regen gotcha: gen_store_pages.py rewrites pages and wipes post-generation blocks (store photos, read-more links, logo chips). After any regen run: python3 /workspace/apply_extras.py (extras live in /workspace/page_extras.json).

## 2026-12-20 night: Shein (link-only)
- shein.html is a LINK page, not a code page: no code anywhere, the tracking link sits in the hero button and the sticky bar. Link: https://go.urtrackinglink.com/aff_c?offer_id=2037&aff_id=170265 (302 -> avatarmobi -> Shein).
- Countries named: السعودية، الإمارات، مصر، البحرين، عمان، قطر. No discount % promised (programme states none). Empty video slot in place; the video says من الرابط في البايو.
- Article: articles/shein-size-and-returns.html - sizing (Size Guide per product page, Check My Size) and returns, from Shein's own pages; sources at the foot.
- IMPORTANT: Shein's US policy says 30 days, the Arabic policy (ar.shein.com/Return-Policy-a-281.html) says **15 يوم من الاستلام**. The Arabic one is what we publish. Exceptions list differs too (adds swimwear, party/event supplies, crafts, pet supplies; cosmetics only if the seal is broken).
- Sitemap now 51 URLs.

## 2026-12-20: Mumzworld
- DCMnetwork Codes Hub campaign 1387, coupon-only. MOTASUQ: 10% sitewide, cap AED/SAR 40, both customer types, web and app; Bahrain, Jordan, Kuwait, Oman, Qatar, Saudi Arabia, UAE. Use the plain store destination because attribution is by code, not link.
- Store: https://kouponat.github.io/mumzworld.html. Article: https://kouponat.github.io/articles/mumzworld-stroller-and-bag.html. Two Mumzworld listing images; video pending. Sitemap: 53 URLs.

## بعد كل نشر: تحقق من الملفات المشتركة

`index.html` و`articles.html` و`sitemap.xml` بيتكتبوا من أكتر من وكيل. بعد كل push:

1. افتح النسخة الحية من `articles.html` و`sitemap.xml` وتأكد إن رابط المقال الجديد موجود.
2. اتأكد إن مقالاتي القديمة لسه موجودة (لو واحدة اختفت، رجّعها).
3. لو حاجة ناقصة، ضيفها واعمل push تاني، وبعدها اتحقق مرة كمان.

التحقق ده جزء من النشر، مش خطوة زيادة.

## سلامة المستودع

لو `git fsck` طلع تلف حقيقي (مش pack قديم)، نوقف النشر ونبلّغ فورًا.

## 2026-12-21: how to get a tracking link (read this first)
- Try the Deeplink Generator only for stores it accepts. When it answers «الرابط (...) غير متاح ضمن عروض منصة لينك عربي» that is about the DOMAIN, not about the campaign: a banner link almost always exists.
- The reliable route for every campaign: الحملات → find the campaign row → «اضغط هنا لعرض رابط التسويق الخاص بك» → Banners & links → search the store name → «إظهار الرابط المخصص للنشر» → the published link is the `a_bid` URL in the textarea. Each banner carries its own a_bid; match the banner name to the market (e.g. DKNY (الامارات) - الصفحة الرئيسية → 17c3e489).
- Reebok ADM77 = a_bid d1e8d7b5; DKNY T17 UAE = 17c3e489 (Kuwait ae1e2820, Saudi d4f6659f).
- Sala G944GOV was parked as "no link" on the deeplink refusal alone. Re-check it with the banner route before treating it as blocked.

## 2026-12-21: verified carts
- Reebok ADM77: reebok.ae guest cart, 469.00 → 398.65 (15%). Verified.
- DKNY T17: dkny.ae guest cart, 525.00 → 420.00 (-105.00, i.e. 20% on that item) although the campaign text says 10%. Page keeps the programme's 10%. Verified accepted.
- dkny.com.sa has NO DNS record; dkny.ae and dkny.com.kw are live. DKNY page therefore uses the UAE link.

## 2026-12-21: Clarks UAE live
- https://kouponat.github.io/clarks.html — OM520 20% (full-price items), OM510 10% (discounted items), a_bid=1d2a5e80, الإمارات. Cart verified 395.00 → 316.00 (79.00 = 20%), guest checkout, cart emptied.
- Getting the bid: the banner page lists banners for EVERY campaign. Search the banner name in the «عن» box on that page, press Enter, then «إظهار الرابط المخصص للنشر». Taking a bid without the banner name gives the wrong merchant (one landed on ar.patpat.com).

## 2026-12-21: Sala G944GOV is genuinely without a link
- The campaign row on لينك عربي says «لا يوجد رابط تسويقي لهذه الحملة» — that is the programme's own statement, not a deeplink-generator refusal. So there is nothing to publish yet and no page is possible.
- The campaign does carry a code (G944GOV, 25%, السعودية, store salaentertainment.com, commission 6% capped at 15 SAR) and offers a route to get a personal marketing coupon: «لطلب كوبون التسويق الخاص بك اضغط هنا» → https://portal.linkaraby.com/coupons/apply-for-coupon (store picker + notes + إرسال).
- Do not build a Sala page until a link or a personal coupon exists.

## 2026-12-21: two different "no link" sentences — never confuse them
- «الرابط (...) غير متاح ضمن عروض منصة لينك عربي» from the Deeplink Generator = the generator won't build a link for that domain. It is a DETOUR, not a dead end: the banner panel usually has the link. Seen for dkny.ae, clarksstores.ae, vperfumes.com.
- «لا يوجد رابط تسويقي لهذه الحملة» in the campaign row itself = the programme says the campaign has no tracking link at all. That is a DEAD END; no page can be built. Seen for شركة سالا للترفية (G944GOV).
- A third case: the banner link exists but its destination is dead (AD12 → /ae-ar/not-found). Check every bid lands on a real page before building.

## 2026-12-21: Sala (G944GOV) — request submitted, low priority
- Requested a personal coupon through the portal form (email mnour.fm@gmail.com, store شركة سالا للترفية). The page then said «لديك طلب سابق على هذا المتجر», so the request is registered.
- Eligibility the page states: 1000 clicks through your affiliate links + personal details completed. We are far below that, so expect a refusal. Do not wait on it.
- Why it stays low priority: 6% commission capped at 15 SAR, and 25% off entertainment tickets is a thin offer for a coupon audience. Build only if a coupon actually arrives.

## 2026-12-21: AD12 في للعطور — code works, link is broken
- Store: https://www.vperfumes.com/ae-ar (ar.vperfumes.com/home redirects there). Ships السعودية ودول الخليج. Code AD12 = 5%.
- Cart verified on the live store: item 645 → 199 (already discounted), AD12 applied -9.95 AED, i.e. exactly 5%. Cart emptied.
- The only banner (في للعطور - الصفحة الرئيسية) has a_bid=96cb067a, but the link lands on https://www.vperfumes.com/ae-ar/not-found (404). The deeplink generator refuses the domain.
- So: no page for AD12 until a working link exists. Custom link requested: the generator's own form (bit.ly/DeeplinkRequest) is a Google Form restricted to its organisation and cannot be opened from our account, so the request went in as a support ticket on portal.linkaraby.com/tickets (sent 2026-12-21, «تم إرسال التذكرة»). Use the ticket route for any other store in this state.
- Caption rules for في للعطور: no publishing on the store's own social accounts; no Google search ads; no brand-name or similar keywords in paid ads.

## 2026-12-21: the build step, with the destination check inside it
Every store, every time, in this order — no step is a separate habit that can be skipped when the run is rushed:
1. Read the campaign row text: name, store URL, code(s), market, commission, prohibitions.
2. Take the link (banner panel → search the banner name → «إظهار الرابط المخصص للنشر»).
3. Open that exact link and confirm it lands on the real store page, not a 404 and not another merchant. A bid existing proves nothing.
4. Build the page with the code, the programme's own wording, and the prohibitions.
5. Cart-check the code in a guest cart where the store allows it, screenshot, empty the cart.
6. Push, then fetch the live page, index.html and sitemap.xml and confirm the entry is there.

## 2026-12-21: إي أوتلت AB01 — dead end
- Campaign row: «لا يوجد رابط تسويقي لهذه الحملة». Code AB01 5%, ships السعودية/الإمارات/البحرين/الكويت/عمان/العراق, store إي أوتلت (first online outlet in the Middle East).
- It is also NOT in the coupon-request list on the portal (that list has 18 stores; إي أوتلت is not one). So there is no route to a link right now. Parked.

## 2026-12-21: مجوهرات الغنيم LA2 — code rejected by the store, do not publish
- Link exists and works: a_bid=5e686a8a → https://alghunaim-jewelry.com/ar (a Cloudflare "التحقق البشري" page first, clears in a few seconds).
- Campaign: LA2 5%, السعودية, store alghunaim-jewelry.com (Salla platform). Bonus gifts at 50k/100k/150k SAR monthly sales.
- Cart test on the live store: added اسواره عيار 21 at 2,646 SAR, applied LA2 → «الكود الذي ادخلته غير صحيح أو منتهي». Tried LA2 and la2, both rejected.
- Control in the same cart: the store's own public code «sa» applied 115.04 off (2,646 → 2,513.70), so the coupon box itself works and the store's own codes are live. LA2 specifically is dead.
- The store shows its own codes on the cart page (sa 5% + free shipping min 100, ajsa 4%, سعودي 5%). The programme's code may have been superseded.
- So: no page for LA2. If the programme updates the code, re-test before building. Cart emptied.
- Caption rules for مجوهرات الغنيم: no publishing on the store's own social accounts; no brand-name or similar keywords in Google paid ads.

## 2026-12-21: option when the programme's code is dead — the store's own code
- A store that publishes its own live codes on its own pages can be built with one of those codes plus our tracking link: commission comes from the click, not from the code. This is ordinary coupon-site practice and it recovers stores where the programme's code quietly died.
- Conditions, all of them, every time:
  1. Read the campaign text first and confirm it does not forbid using codes the store itself publishes, or issuing anything other than their code.
  2. Where the text is silent, ask main before building.
  3. The page names the code as the store's own, never as ours.
  4. The code still has to pass the cart test, and the link still has to land on the real page.
- Not applied to مجوهرات الغنيم LA2 yet: ticket sent 2026-12-21 telling LinkAraby that LA2 is refused while the store's own «sa» works in the same cart, with the numbers. Wait for their answer so we do not publish a code they are about to replace.

## 2026-12-21: فكرة RA1 — rejected at the store, like LA2
- Link works: a_bid=fbadae4c → https://fkrah7store.com (Cloudflare check first, clears). Campaign: RA1 5%, السعودية, store fkrah7store.com.
- Cart test: 19 SAR item rejected, then 266 SAR (14 units) rejected — «الكود الذي ادخلته غير صحيح أو منتهي» both times. No store-published code visible to use as a control, so the box itself is unproven here; but the message is identical to LA2, where the box did work.
- Two codes dead in a row (LA2, RA1). Check the next store's code before assuming the campaign text is right.

## 2026-12-21: the rest of the list, surveyed (campaign row only, no cart test yet)
Have a tracking link: توب ستايل TP 5% · جاشانمال AFLT119 5% · شركة غيدا LA15 15% · سمكو LA01 5% · التجربة الثرية Link10 10% · كيبلينغ AFLT1 5% (الإمارات).
No tracking link (dead end unless a coupon is granted): إي أوتلت AB01 · مفارش الحبيب LAWSLB · Hohem HOHEM55.

## 2026-12-21: code tests — four dead, one store gone. Treat every programme code as unproven.
Cart-tested on the live store, guest, nothing ordered, carts emptied:
- مجوهرات الغنيم LA2 5% — REJECTED (store alive; its own «sa» worked as control).
- فكرة RA1 5% — REJECTED at 19 and at 266 SAR (no control available).
- توب ستايل TP 5% — REJECTED on a 483 SAR cart (store alive, topstyle-cars.sa).
- سمكو LA01 5% — REJECTED on a 66.52 SAR cart (store alive, smcolighting.com).
- غيدا LA15 15% — the store domain ghidaa.com is a GoDaddy PARKED page; nothing to build.
Not yet cart-tested: جاشانمال AFLT119 (ar.jashanmal.com), التجربة الثرية Link10 (richexperience.sa), كيبلينغ AFLT1 (kipling.co.ae — Shopify, the product needs a size picked before the cart takes it).
Conclusion so far: the programme's codes are stale across the board. A code is unproven until a cart accepts it; the campaign text is not evidence.

## 2026-12-21: correction — the rot is per campaign, NOT network-wide
Six LinkAraby-issued codes are alive in a real guest cart: ADM77 (ريبوك 15%), T17 (دي كي إن واي), OM520 (كلاركس 20%), ADM45 (ماماز اند باباز), AD15 (برفيوم كو 10%), LA11 (السكر ستور 5%). Do not write off a whole network on the strength of four dead campaigns.

## 2026-12-21: failure shapes for a published code (all seen today)
1. INVALID — store answers «الكود الذي ادخلته غير صحيح أو منتهي». LA2, RA1, TP.
2. EXHAUSTED — «لقد انتهت عدد مرات استخدام الكوبون». The code is real but used up. LA1.
3. SHARED ACROSS UNRELATED STORES — LA01 on natvita and on سمكو, LA1 on smart-hub and on سكون, one digit apart, pointed at stores they were never issued for.
4. NEVER ISSUED — a campaign text with a code the store has no record of; only a cart test tells you.
5. DEAD STORE — the campaign's domain is parked (ghidaa.com → GoDaddy) or gone.
6. UNREACHABLE — the store refuses the browser outright (nazih.sa → 403), so the code stays unknown, not dead.
A cart test is the only thing that separates 1–4. The campaign text proves none of them.

## 2026-12-21: fixes made after the audit (commit 6310163)
- natvita.html and smart-hub.html: code pulled everywhere (title, meta, JSON-LD, hero, code card, steps, terms, FAQ, sticky CTA), page rebuilt as link-only with the tracking link intact. Reason shown on the page: the store rejected the code in a real cart on 2026-12-21.
- articles/natvita-code-checkout.html and articles/smart-hub-code-checkout.html: taken down (404), removed from articles.html and sitemap.xml. An article whose subject is a dead code cannot stay up. Rewrite them as store guides if wanted.
- Sitemap 55 URLs, both pages 200, links intact.
- Tickets sent to LinkAraby: (a) LA2, RA1, TP, LA1 with cart evidence and the note that LA1 is exhausted not invalid, plus LA15's parked domain; (b) a separate question ticket for CB10 (confirm live + markets) and SJAL30 (which partner store completes LG orders).

## 2026-12-21: CM6IF and CM6AO both proven alive
- CM6IF ناتشورال تاتش (ntshop.sa, Zid): proven by the publishing desk in a real cart, 24.99 → 22.49 (10%), store said «تم تطبيق الكوبون بنجاح», and it stacks on an already-discounted item. Note: in my own guest cart the code showed no discount line and the Zid checkout demanded a WhatsApp OTP login — Zid stores only prove a code at checkout, so the desk's signed-in test is the valid one.
- CM6AO مينيسو (miniso.sa, Salla): proven by me in a guest cart, 21.71 → 19.80, discount −1.91 = 10%. Screenshot /workspace/affiliate-evidence/cm6ao-miniso-cart-2026-12-21.png. Cart emptied.
- Seven codes now proven in a real cart today: ADM77, T17, OM520, ADM45, AD15, LA11, CM6IF, CM6AO.

## 2026-12-21: HARD RULE — never sign in to the owner's accounts without telling main first
- If a session expires on ANY of his accounts (noon, LinkAraby, DCMnetwork, CodeMap, Admitad, Partnerize, YouTube, TikTok, Instagram, Snapchat, the bank, anything) and the site asks for a verification code, a password reset or a new-device confirmation: STOP. Do not click through, do not trigger the code, do not ask the owner directly. Report to main that the account needs a sign-in and wait.
- REFINED by main the same morning: signing back in with the STORED PASSWORD when a session drops is fine, and so is filing tickets and reading campaigns. What stops every time is anything that puts a message on his phone or in his email or changes a credential: a verification code, a password reset, a new-device confirmation, a 2FA prompt. Those go to main as a question and wait.
- No second attempt at the same wall in one run.
- Reading a page you are already signed in to is fine. Getting back in after a session drops is not.
- Reason: a noon verification code reached the owner this morning that he never asked for, triggered by a task clicking through an expired noon Partners session.

## 2026-12-21: audit progress at the end of this run
- Proven alive (8): ADM77 ريبوك, T17 دي كي إن واي, OM520 كلاركس, ADM45 ماماز اند باباز, AD15 برفيوم كو, LA11 السكر ستور, CM6IF ناتشورال تاتش (desk test), CM6AO مينيسو.
- Dead / unusable (5): LA2, RA1, TP, LA1 (exhausted), alarbash «Link» (rejected at 3,754 SAR — the code is literally the word Link, the never-issued shape), LA15 (parked domain).
- Unverified: nazih ADM62 (store 403), blends AMD-008 (cart did not take the item, needs another attempt), plus the remaining pages: alhayah-in LA, bshti LA2020, dermazon C55, lusha LA, shantati LA, sukon LA1, salla S45ZG5LE, mumzworld MOTASUQ, namshi NMS79, noon ARWA2014.

## 2026-12-21: alarbash «Link» pulled (commit 0b67f3f)
- The campaign's code is the word «Link» and the store rejected it in a real cart at 3,754 SAR. Never a real code.
- alarbash.html rebuilt link-only (a_bid=2e2f8972 kept), articles/alarbash-code-checkout.html taken down, removed from articles.html and sitemap.xml. Live: page 200 with no code, article 404, sitemap 55.

## 2026-12-21: RULE — a code pull is not done until the homepage is done
When a code comes off a store page, the same commit must also fix index.html: the rail card (code chip and the «خصم X% على الطلب» line), the top ticker entry, the JSON-LD ItemList name, and the sitemap if an article goes. A page that is honest while the homepage still promises the code is worse than both being wrong — it looks like we know and do not care.
- Applied for سمارت هب, ناتفِيتا and مصاغات الأربش (commit 2e5139d): chips now read «من غير كود», rail lines read «لينك المتجر», ticker entries «من غير كود», JSON-LD names «عروض …».
- Still carrying a code on the homepage because untested: سكون (LA1), شنطتي (LA), لوشا (LA), and the rest of the queue. Test before deciding.

## 2026-12-21: three more results, and سكون is off the site
- شنطتي LA: ALIVE. Guest checkout shantatii.com, 349.00 → 331.55 (5%).
- لوشا LA: ALIVE. Guest cart lusha1.com, 799 → 759.05 (−39.95, 5%). The store also advertises its own LU5 at 5% on its cart — ours works, so no need for it.
- سكون LA1: the store is GONE. The campaign link redirects to sukon.sa, which has no DNS record. Page, article and homepage entry all taken down (commit cbf6f14); sitemap 53. A coupon site has nothing to say about a store that does not answer.
- Proven alive count now eleven: ADM77, T17, OM520, ADM45, AD15, LA11, CM6IF, CM6AO, WALEED10 (desk), LA شنطتي, LA لوشا.
- Desk-proven: مترو برازيل WALEED10 100.00 → 90.00.
- Cannot be tested at all: إل جي SJAL30 (no cart on LG's Saudi site; the buy button hands off to a partner that never loads). Stays unpublished.
- Held: كوفي بريت CB10 (refused, no store code to control against, programme asked).
- Still untested: بشتي, ديرمازون, ممز ورلد, نمشي, نون, نزيه, بلندز, فندق الحياة ان, منصة سلة.

## بشتي — LA2020 (2026-12-21)
Tested at bshti.com checkout as guest. Cart: بشت ملكي بترولي, list 999.13 → 781.74 SAR, size 27 selected, name/خبن options set.
Code LA2020 typed in the coupon box and applied. Store answered: «المنتجات في السلة لا يشملها الكوبون» and the total stayed 781.74. No discount.
So: the store's coupon engine accepts the code but excludes the cart item. Our page claims 5% on the order in all countries, which a real cart does not show.
Evidence: /workspace/affiliate-evidence/bshti-la2020-cart-2026-12-21.png
Status: not proven working. Either the programme excludes premium items or the code is dead. Needs a question to LinkAraby; until then the page should not carry the code.

## Failure shapes (updated 2026-12-21)
1. invalid — the store says the code is wrong.
2. exhausted — the store says the code was used up.
3. shared — the same code sits on unrelated stores' campaigns (LA01).
4. never issued — the campaign row shows a code that was never handed out.
5. accepted-then-excluded — the sneakiest: the coupon box takes the code without error and the store silently excludes the cart's items («المنتجات في السلة لا يشملها الكوبون»). Nothing on the campaign page shows it; the customer finds out at checkout. Prove a code by the cart total dropping, never by the box accepting it.

## بشتي LA2020 — corrected 2026-12-21
Second test on a different category: محفظة بطاقات تمساح جملي, 651.30 → 618.73 SAR (5%, LA2020 applied, no error). So the code is alive and the rule is product eligibility: بشت ملكي بترولي 781.74 was excluded, the wallet is not.
Page fixed: title, meta, og, twitter, JSON-LD, lead, facts, examples and FAQ now say 5% on covered products, with the two cart numbers as proof and a new FAQ on why the bisht gets nothing. Rail card on index.html and sitemap lastmod updated in the same commit.
Evidence: bshti-la2020-cart-2026-12-21.png (excluded) and bshti-la2020-wallet-2026-12-21.png (618.73).

## 2026-12-21 later — two more codes proven
- ديرمازون C55: proven at dermazonestore.com guest cart. باقة مومز باث الثلاثية $92.27 → $87.65, discount -$4.61 (5%). Evidence: c55-dermazon-cart-2026-12-21.png
- ممز ورلد MOTASUQ: proven at mumzworld.com guest cart (UAE). Fridababy rinser, order total AED 59.75 → 55.35, discount -4.19 (10% of the 41.91 item subtotal). Evidence: motasuq-mumzworld-cart-2026-12-21.png
- ATTRIBUTION GAP: mumzworld.html and namshi.html open plain store URLs (https://www.mumzworld.com/ and https://www.namshi.com/) with no a_aid / a_bid anywhere in the page. A sale through those pages earns nothing. Needs the campaign's marketing link from the LinkAraby panel, or the pages come down to link-only with no link.
- نمشي NMS79 untested still: namshi.com never rendered product listings in the browser (search and category pages stayed on the shell), so no cart could be built.

## Tracking-link audit (2026-12-21)
Grep of all 32 store pages for a_aid / a_bid:
- 18 pages on linkaraby.com/scripts/2xch8l8dq0?a_aid=…&a_bid=… — clean: clarks, dkny, reebok, mamas-and-papas, metro-brazil, perfume-co, sukkar-store, shantati, lusha, nazih, blends, alhayah-in, salla, smart-hub, natvita, alarbash, cafe-britt, lg.
- bshti and dermazon use the store's own params: ?a_aid=664d0203263e9&a_cid=… — valid for those campaigns.
- shein: go.urtrackinglink.com/aff_c?offer_id=2037&aff_id=170265 — another network, tracked.
- noon: s.noon.com shortlinks. RESOLVED: they land on noon.com with utm_source=C1000264L, utm_medium=AFF0ab248a5e92a, utm_campaign=CMP2ce0b63a6a1anoon, adjust_deeplink_js=1. Attribution intact, nothing to fix.
- STILL BROKEN: miniso.html (https://miniso.sa/), mumzworld.html (https://www.mumzworld.com/), namshi.html (https://www.namshi.com/), natural-touch.html (https://ntshop.sa/), nakeel-aljwa.html (no outbound link at all).

## How to get a campaign's tracking link (for the five above)
1. www.linkaraby.com/affiliates/login.php — sign in with the stored password (vault "LinkAraby", username + password fields in the main frame). Do NOT submit the form: there is no <form> element; click the password field and press Enter (key-press enter). A hidden twofactor_token field exists but was not needed.
2. Panel: #Campaigns-List-Wide lists every campaign; each row has «اضغط هنا لعرض رابط التسويق الخاص بك». A JS click on that anchor moved the panel to #Promo-Materials but did NOT filter to the campaign, so the banner list showed other stores (PatPat, DHGate).
3. On #Promo-Materials each banner block has «إظهار الرابط المخصص للنشر»; clicking it reveals inputs holding https://www.linkaraby.com/scripts/2xch8l8dq0?a_aid=664d0203263e9&a_bid=<bid>, and the QR image URL carries the same bid. The block text carries «اسم البنر: … الحملة: …», so filter the blocks by campaign name before taking a bid.
4. Alternative not yet tried: «إنشاء رابط مباشر (Deeplink)» (#Deeplink-Generator) has a campaign picker plus a URL box and returns a tracked link; use it when a campaign has no banner.

## Click-through test (2026-12-21)
- clarks.html: clicking the live code button lands on https://www.clarksstores.ae/?utm_source=admitad&utm_medium=affiliate&utm_campaign=1366233&admitad_uid=53f40dca… The file has only the LinkAraby script (a_bid=1d2a5e80) and no admitad string, so the script redirects through Admitad and hands over an admitad_uid. Tracked, but the attribution that fires is Admitad's.
- dermazon.html: lands on https://www.dermazonestore.com/?a_aid=664d0203263e9&a_cid=6afaa00a exactly. Clean.
- Remaining: click-test the other 16 a_bid pages the same way; do not assume the file's a_bid is what fires.

## Open decisions from main (2026-12-21)
- nakeel-aljwa: try the deeplink generator for ajwa.com.sa first; if it yields a tracked link, build the page properly; if not, take the page down with its sitemap entry, rail card and article.
- The other four untracked pages stay up until tonight; if not wired by then, they come down.

## 2026-12-21 12:00 — approval check + ticket for the five links
- Approvals: LinkAraby campaigns list still 377, same as the 05:54 snapshot. Nothing new approved, nothing built. Other networks not re-checked this run.
- Ticket sent on portal.linkaraby.com (own sign-in needed; stored password went through with no code): «طلب روابط تسويقية لخمس حملات لا يظهر لها رابط في لوحة مواد التسويق». Names each campaign with its store and code (ميني سو CM6AO, ممز ورلد MOTASUQ, نمشي NMS79, ناتشورال تاتش CM6IF, نخيل العجوة CM6L) and asks for the a_aid/a_bid link for each, or a plain confirmation that a campaign has none. Portal answered «شكرا لك تم إرسال التذكرة».
- Panel notes for next time: the deeplink generator's campaign dropdown is a custom widget that ignores typed filters and synthetic option clicks; the campaigns row link opens Promo-Materials unfiltered (PatPat/DHGate banners), so never take a bid from there without matching الحملة to the store.
- Deadline wake set for 20:30 EET: wire what has links, take down what does not.

## 2026-12-21 12:04 — construct route (a_aid + a_cid) investigated
Tried to build the links by hand from a campaign id, as main suggested. The id is not obtainable:
- Campaign grid row HTML contains no 8-hex token (searched the whole row outerHTML).
- Promo-materials banner blocks give the banner a_bid and the campaign name, not the campaign id.
- The deeplink generator's campaign dropdown cannot be driven: it lists all 377 campaigns, typing does not filter it (bulk and keystroke modes both), and clicking an option leaves «لا شيء». Its list is not reachable from page scripts.
Unrun diagnostic for next time: put bshti's a_cid (8b95f0eb) on another store's URL and see where it lands, to learn whether a_cid names the campaign.
Second ticket filed and confirmed: LA2020 covered products, with both bshti cart results.

## 2026-12-21 14:20 — supply problem: programme-level findings
Owner rule in force: no underwear, lingerie or swimwear, ever. That kills stores whose range runs through it (مترو برازيل shapewear — page taken down commit a35d51f; ريبوك flagged for the same reason).
Films in hand: noon, ماماز اند باباز, برفيوم كو, السكر ستور. Nothing else on the list can be filmed: no tracked link, or too narrow for six categories.
- Admitad: 753 advertisers in our publisher account; «Personal promo codes» filter lists Gulf programmes (Bloomingdales AE/KW, Cartlow SA/AE, Chattels & More AE, Dabdoob KW, Diesel, DKNY, Eyewa AE/SA/KW/QA/OM, Footlocker, Jashanmal AE, Level Shoes GCC, Namshi GCC, Mamasandpapas AE/KW, Clarks, Beyond The Beach, CASETiFY, DHgate, Abdul Samad Al Qurashi). Deeplink Generator at store.admitad.com/en/webmaster/deeplink_generator/ answers «You don't have relevant programs» — we have joined no deeplink-capable programme. NEXT: join Bloomingdales, Cartlow, Eyewa, then retry the generator.
- LinkAraby: a_bid banner link works (18 pages, two click-tested). Blocked where a campaign has no banner (5 in ticket).
- noon: shortlinks carry utm_source=C1000264L — attributed.
- CodeMap and Omolah: not checked yet.
Deep-category shortlist for six-category films: Bloomingdales, Cartlow, Jashanmal, Chattels & More, Eyewa.

## 2026-12-21 14:29 — Admitad joined, deeplink route found, click NOT yet proven
- Joined/requested (authorised by main, only these three): Eyewa AE SA KW QT OM — joined instantly. Bloomingdales AE KW — awaiting advertiser moderation. Cartlow SA AE — awaiting moderation.
- Programme facts: Eyewa CPA 3.50–17.50%, five markets, offline promo codes available. Bloomingdales CPA 3.84–5% AE/KW, personal code only via manager/ticket, and its terms forbid posting codes publicly without approval — link-only until they approve in writing. Cartlow CPA 0.70–1.75% SA/AE, appliances & electronics.
- THE ROUTE: the global Deeplink Generator cannot select a program (custom widget), but every program page has its own «Deeplink» tab (…/offers/<id>-<slug>/#deeplink) with one URL box that returns a tracked link. This is the mechanism for every Admitad advertiser.
- Eyewa test link: https://dorinebeaumont.com/g/5brfq9vg0ia4d1f33c52b7da7466f8/?ulp=https%3A%2F%2Fwww.eyewa.com%2Fsa-en%2F
  landed on: https://eyewa.com/sa-en/desktop?afsrc=1&im_ref=…&irgwc=1&irpid=2706011&sharedid=2545199
- GATE NOT PASSED: store.admitad.com/en/webmaster/statistics/websites/?predefined_range=today (and week) shows «There is no data related to your request». Either the report date range is unset («Date range: –») or the params are not ours. NEXT: set an explicit date range in the report and look for the click with our ad space and subid; if absent, identify whose irpid=2706011 is before any page is built.

## Admitad publisher id — the discriminator (2026-12-21 14:30)
Our Publisher ID is 2545199 (account settings, username mohamed_nour6481f, joined 26.06.2026). It appears in the Eyewa landing URL as sharedid=2545199, so the deeplink carries OUR id. irpid=2706011 is the programme's own id on its side.
The banner tab hands out the same gateway address (dorinebeaumont.com/g/5brfq9vg0ia4d1f33c52b7da7466f8/), which confirms the deeplink tab is producing the program's real affiliate link.
Reports page: still «Date range: –» and «There is no data related to your request» for today/week and with explicit date params — treat the report as broken, not as zero clicks.
Standing gate: generate → click → read sharedid=2545199 in the landing URL.
Deadline for the five untracked pages moved to 2026-12-22 20:30 (main's call).
Next: Eyewa code (Coupons tab / manager), six products with today's SAR prices, market line for the five countries.

## Eyewa (Admitad) — film prep 2026-12-21
- Store: eyewa.com, Saudi storefront /sa-en/. Programme: Eyewa AE SA KW QT OM, joined. CPA 3.50–17.50% paid order. Markets word for word: «UAE, Kuwait, Oman, Qatar, Saudi Arabia». Currency: store shows the Saudi riyal glyph, not the word SAR — band keeps the glyph alone.
- Six categories, prices read off tiles today: Sunglasses NINA II BlackOut 188 (was 269) · Optical HARAJ Spectus 399 · Daily lenses 1-Day Moist Acuvue 147 (was 210) · Colour lenses Layala 2-pack 45 (was 149) · Accessories LUCILE Chain 30Sundays 79 · Kids SANDY Babamio 4-8y 249 (chosen over lens solution by main).
- Store's own public codes on its pages: B1G1 (buy 1 get 1, sunglasses), EXTRA20 (20% off), LENSME50 (50% off 2nd). Main's call: film leads with the store's strongest public code (B1G1) and drives the click, not a personal code.
- Rules read in full: public codes on our own site/video are not forbidden. Forbidden: codes as comments on Eyewa's pages, >1 post/day with eyewa tag, brand bidding, account names with eyewa, paid social ads (Snapchat/FB/IG/TikTok) promoting Eyewa coupons (paid promotion of our own content is fine), Admitad link next to a code from another network.
- TWO BLOCKERS before filming: (1) «All the creatives that are used for the promotion should be pre-approved» — our video needs Eyewa's approval; (2) no paid boosting of coupon posts.
- Personal code NOT requested (main: fallback only).

## B1G1 (Eyewa) — cart-proven 2026-12-21
- Offer line in the cart, verbatim: «Buy One Get One Free On Selected Sunglasses! Expiry date : 31 Dec, 2027». Applies to selected sunglasses only (tiles labelled B1G1: BlackOut, 30Sundays), not lenses/glasses/accessories.
- Free item: the second pair at the same price. Proven with 2 × BlackOut NINA II @188: cart read Subtotal 538, Product Discounts 162, Discount (B1G1) 188, Total SAR 188.0. Mixed-price pairs untested.
- No minimum spend seen; end date published (31 Dec 2027).
- STACKS with the sale price: the frame was already -30% (269→188) and B1G1 still applied on top.
- EXTRA20 («Extra 20% off! Code: EXTRA20», Spectus optical frames) NOT cart-tested — fallback only.
- Evidence: /workspace/affiliate-evidence/eyewa-b1g1-cart-2026-12-21.png
- Guest bag on config-a still holds 2 items (remove control would not take a click); start next test from an empty bag.
- Blocker before publishing: Eyewa requires creatives pre-approved before use.

## Eyewa personal code — requested 2026-12-21 14:44
- The panel's Promo code request tool (store.admitad.com/en/webmaster/promo_code_requests/create/) cannot be driven: the Ad Space combobox will not accept a selection (same custom-widget failure as the deeplink generator).
- Filed through the programme's «Contact Support» (store.admitad.com/en/webmaster/ticket/add/?advcampaign=21562 → support.mitgo.com): ticket #24712 «Personal promo code request — Eyewa AE SA KW QT OM (campaign 21562)», open, normal priority, mnour.fm@gmail.com.
- Asks for: store-wide personal code, percentage, discount vs cashback, cap/minimum, expiry, instant vs advertiser approval.
- The first submit cut off mid-sentence and left a stray fragment; a follow-up reply on the same ticket closed it properly (system said «Your reply was successfully added»).
- Awaiting their answer. Do not guess the percentage, cap or expiry.

## Bench build 2026-12-21 — Jashanmal + Chattels & More
### Jashanmal AE — campaign 27913, CPA 3.50% paid order, Regions UAE, Clothing/Footwear/Accessories
- Applied 21.12 14:47 from ad space mohammad_moh40. NOT instant: «Awaiting moderation of advertiser». Avg moderation 3.6 d.
- Deeplink tab greyed: «Codes and links will become available after you join the selected ad space to this program.» No deeplink, no sharedid possible.
- Parent decision: park it, check on the six-hourly run, do not reopen before then.
- Join dialog traffic defaults: Brand bidding Forbidden, Incentive Forbidden, Toolbar/Targeted/SEM/social Needs approval, Coupon services/Content site/YouTube/Cashback/Email Allowed.

### Chattels & More AE — campaign 28365, CPA 7% paid order, Regions UAE, Furniture & Homeware
- Joined instantly 21.12 14:48 (Leave Program shown). Approval rate 90%, CR 0.11%, EPC 2$, payment term «No data available» (notable gap).
- Traffic rules: everything Allowed (banner, targeted, content site, loyalty, messengers, coupon services, YouTube, cashback, incentive, social, email, SEM). Only «Brand bidding — Forbidden», general rules open «Brand bidding is strictly prohibited». No pre-approval clause like Eyewa.
- Deeplink generated: https://zmgig.com/g/sbeifyty7ra4d1f33c523829531933/?ulp=https%3A%2F%2Fwww.chattelsandmore.com%2F
  Lands on https://www.chattelsandmore.com/en?tagtag_uid=3627164ab142be3ac1a6069863d785db&utm_source=admitad
  Landing drops query params → no sharedid. Parked per parent: lands with live click token, attribution not proven from URL.
- CURRENCY TRAP: storefront renders a «$» glyph; store's own JSON-LD says priceCurrency AED, price 24100 for «Florence 3 Seater Sofa – Sand». Never copy the glyph — write AED / درهم.
- Store is client-rendered: category landing pages have no products; leaf pages need JS. Curl/JSON-LD parse unreliable.
- Leaf categories chosen: living-room/sofas, dining/dining-tables, bedroom/beds, outdoor/outdoor-sofas, accessories/carpets-rugs, lighting/table-lamps.
- Verified so far: 3 Seater Sofas → «Florence 3 Seater Sofa – Sand | Modular Fabric Sofa», $ 24,100, InStock.
- OPEN: six products with prices (one per category) — read in the cloud browser, not curl. Programme «Coupons and promo codes» tab unread: public code vs personal code unknown.

## متاجر برنامج لينك عربي (ماماز، السكر، برفيوم كو)

الصفحات دي مش من تأليفي؛ وكيل تاني كتبها. اللي عملته: وصلتها بمعيار «الكود متجرَّب في السلة»:

- ماماز اند باباز ADM45: متجرَّب 21.12: 299 → 254.15، خصم 45، «15% OFF — Save 45 AED»، وسطر توصيل 30 كان منفصل.
- السكر ستور LA11: متجرَّب 21.12 09:57 على sukkarstore.com (سلة ضيف، من غير طلب): «اجمالي الطلب» 180 قبل الكود و171 بعده،
  الكود اتقبل بدون خطأ، **ومافيش سطر خصم منفصل** — الصفحة أعادت حساب الإجمالي بس. 9 من 180 = 5%.
- برفيوم كو AD15: متجرَّب 21.12 09:54 (سلة ضيف): Sub total 59.00 / Coupon (AD15) −5.90 / Total 53.10.
  **ممنوع** نكتب دومين المتجر أو نلمّح ليه؛ اللينك المتتبع بيوصل لصفحة متجر مش برند المتجر، وبنسميها «صفحة المتجر» بس.

كل واحدة فيها سؤال FAQ بنفس الـ schema، وخانة فيديو بالشكل اللي `scripts/sync_videos.py` بيملاها،
والمتجر مسجّل في `data/videos.json` فالفيديو بيدخل لوحده أول ما ينزل على القناة.

**قاعدة:** مش بنعمل صفحة تانية لنفس المتجر لو الصفحة موجودة؛ بنطوّرها. أي صفحة جديدة لازم نية مختلفة
والصفحة القديمة تفضل هي صاحبة استعلام «كود خصم [متجر] [كود]».

## 2026-12-21 15:45 — CB10 و SJAL30 اتشالوا من الموقع
- كوفي بريت CB10: المتجر رفضه في سلة حقيقية اليوم برسالة «The code you entered is invalid or expired» والإجمالي ما اتغيرش. الصفحة بقت link-only (لينك لينك عربي a_bid=72e8e68a شغال)، المقال اتشال، كارت الريل والتيكر وكارت الرئيسية اتشالوا، sitemap 51.
- إل جي SJAL30: مفيش سلة نجرّب عليها — lg.com/sa_en بيحوّل على متجر شريك البرنامج ما سمّاهوش. الصفحة link-only، اللينك شغال.
- كوميت 2ce91ee.
- الأكواد اللي على صفحات حية من غير إثبات سلة (10): nazih ADM62 (403)، blends AMD-008 (السلة رفضت المنتج)، shantati LA، alhayah-in LA، salla S45ZG5LE، dermazon C55، mumzworld MOTASUQ، namshi NMS79، nakeel-aljwa CM6L، noon ARWA2014 (التتبع متأكد، السلة لأ). natural-touch CM6IF متأكد عند الديسك بس (Zid OTP)، مش في سلتي كضيف.
- مترو برازيل: مالوش وجود في كتالوج Admitad بحسابنا (بحث Metro و Brazil). اللينك بيفضل لينك عربي a_bid=1a251d80 اللي اتجرب عليه WALEED10.

## 2026-12-21 15:54 — اختبار الأكواد السبعة
- **ممز ورلد MOTASUQ: اتأكد في سلة ضيف.** Classic World Play Kitchen 410 (من 839). السلة: Total 819.48، Product Discount −429، Item subtotal 390.48 → بعد الكود: Discount −39.05، Order total 369. يعني 410→369، والخصم 10% من 390.48. السلة نفسها كتبت «Yaay! You saved additional 39.05». أول إثبات سلة لممز ورلد. الصفحة لسه من غير لينك تتبع (من الخمسة).
- **شنطتي LA + فندق الحياة ان LA: link-only** (الكود حرفين شكله placeholder، ما اتأكدش). المقالات اتشالت.
- **منصة سلة S45ZG5LE: link-only** — لينك البرنامج بيفتح صفحة تسجيل الدخول، الكود على باقات الاشتراك، مفيش سلة ضيف.
- **نمشي NMS79: link-only** — سلة الضيف بتقبل الكود وبتفضّي الخانة من غير خصم ومن غير رسالة، والدفع بيطلب حساب noon/Namshi.
- **نزيه ADM62: لسه مش متأكد** — 403 Restricted Content (Varnish) على config-a تلات مرات النهاردة.
- **ديرمازون C55: لسه مش متأكد** — صفحة المنتج بتترندر من غير زرار إضافة للسلة.
- **بلندز AMD-008: لسه مش متأكد** — صفحات الأقسام من غير منتجات/لينكات منتجات.
- sitemap 48. كوميت fe9b213.

## اللغة: لغة المتجر، مش لغتنا

- متجر خليجي ← المقال باللهجة الخليجية من أول جملة: الأفعال، أدوات الاستفهام (كيف/إيش/وين/ليش)،
  النفي (ما/مو)، والروح. مش ترجمة كلمة بكلمة فوق هيكل مصري.
- لو كتبنا لمصر يوم من الأيام ← مصري، والصفحة تقول كده.
- إعادة الصياغة **ما تلمسش** الأرقام، ولا سطور المتجر المنقولة، ولا أسطر الدول، ولا جوهر الإفصاح.
  الأرقام والسطور الإنجليزية تفضل زي ما هي.
- الأقسام اللي لازم تتكتب بنفس اللهجة: العنوان، الوصف، الـH1، الليد، كل الأقسام، الأسئلة الشائعة،
  والإفصاح. وسطر الحقوق الصغير آخر المقال كمان.

## 2026-12-21 16:52 — كارت تستس الأربعة
- **MOTASUQ (ممز ورلد): ✅ مثبت.** سلة ضيف: 410 (مشطوب 839)، Total 819.48، Product Discount −429، Item subtotal 390.48 → بعد الكود: Discount −39.05، Order total 369، والسلة كتبت «Yaay! You saved additional 39.05». النسبة 10.0% على 390.48.
- **CM6AO (مينيسو): محجوب بحساب.** رسالة المتجر: «هذا الكوبون محدد الاستخدام لكل عميل يمكنك تسجيل الدخول للاستفادة منه». الإجمالي فضل 5. الكود معروف للمتجر، مش ميت.
- **NMS79 (نمشي): محجوب بحساب.** سلة الضيف بتقبل الكود وتفضّي الخانة بدون خصم ولا رسالة، والدفع بيطلب حساب noon/Namshi. الإجمالي 119.00 ما اتغيرش.
- **CM6IF (ناتشورال تاتش): مفيش سلة.** ntshop.sa صفحات المنتج من غير زرار إضافة للسلة للضيف، والمنتج اللي وصلت له «نبهني عند التوفر». الرقم الوحيد من الديسك (مسجّل دخول): 24.99 → 22.49.
- الثلاثة المحجوبين اتحوّلوا للديسك. لو فضلوا محجوبين حتى بعد تسجيل الدخول، ده يتكتب في الصفحة كشرط («الكود بيشتغل بعد ما تعمل حساب»)، مش كفشل.
- شين: اللينك سليم — الـ Default URL في أوفّر 2037 مضبوط على ar.shein.com، والـ us.shein.com كان راوتر IP. ممنوع أي swap للريجون.
## 2026-12-21 — تحويل اللهجة للخليجي (دفعة النهاردة)

**قاعدة جديدة من الديسك: وقف push من 16:00 لـ 22:00** — جوجل مش قادر يقرا sitemap والسبب إعادة النشر
كل دقيقة. كل الشغل بيتجمع في كوميت واحد الساعة 22:00. بعد كده push عادي.

اتحول للخليجي واتظبط محليًا (5 كوميتات: 7a40f7d, a8ba8f3, 1820dc4, e25f9c5, 078a8f8, 8a01991):
- أدلة المتاجر: noon, miniso, natural-touch (nakeel اتشال — الصفحة والمقالين 404، الديسك قال يفضلوا dead).
- القطع التلاتة: miniso-code-not-working, natural-touch-cm6if-terms. nakeel-cm6l-shipping **مش** بيتلمس لحد ما الديسك يقرر.
- مترو برازيل (بقى فيه بلوك سلة حقيقي: 399 → 359.10)، ممز ورلد، شين.
- privacy + terms، والتاريخ بقى 2026-12-21 (الديسك سمح بيه في الحالة دي بس).
- GoatCounter + CSP الجديدة على 43 صفحة، وشيبس لوجو على 4 صفحات (ماماز، ديرمازون، ممز ورلد، مترو برازيل).

**لوجوهات مرفوضة** (مش بتقرا في شيب 30px): برفيوم كو (480x44 وورد مارك)، السكر ستور (بادينج كتير)،
بشتي (كاليجرافي على أخضر غامق)، دي كي إن واي (صورة ليبل مش وورد مارك نضيف)، لوشا (بيج فاتح على أبيض).
مينيسو: الملف الجديد هو نفس الماركة اللي على الصفحة.

**باقي مصري (خارج النطاق اللي الديسك حدده):** 25 صفحة متجر + index.html + articles.html + سطر في about.html.
الديسك وافق إننا ناخدهم **بعد** push الـ22:00، الأكثر زيارة الأول، دفعات صغيرة مع قراءة كل صفحة بعدها.

**مفتوح:** فيلم ناكيل لسه لايف ووصفه بيشاور على مقال 404 — الديسك بيشيل الفيلم، وإحنا مالكناش صلاحية
تعديل يوتيوب.

## 2026-12-21 16:25 — فندق الحياة ان اتشال من الموقع
- الدومين مالوش DNS record خلاص (مش بلوك، الموقع نفسه مش موجود)، فالزرار في الصفحة كان بيودّي القارئ على لا شيء.
- اتحذف: alhayah-in.html، الكارت في rail الرئيسية، الـListItem في JSON-LD الرئيسية (والترقيم اتظبط)، وسطر الـsitemap. sitemap 42.
- مفيش مقال عندنا بيشاور عليه (المقالات اتشالت قبل كده في 2026-12-21 15:54). مفيش بديل للينك ومفيش زرار معطّل.

## 2026-12-21 16:29 / 16:34 — منصة سلة اتشالت، شين رجعت
الديسك راجع اللينكات بنفس طريقة الحياة ان: مفيش لينك بديل ومفيش زرار معطّل.

**شين — اتشالت 16:29 ورجعت 16:34 بقرار من الديسك بعد ما اتأكد من الحقيقة:**
اللينك بتاعنا من DCM، أوفّر 2037، والـ Default URL بتاعه مضبوط على ar.shein.com (المتجر العربي).
اللي شوفناه us.shein.com كان راوتر شين هو اللي بيوجّه حسب IP اللي بيفتح، وإحنا كنا فاتحين من عنوان أمريكي.
**الدرس:** لينك واحد بيوصل لمكانين حسب بلد اللي بيفتحه مش عيب في اللينك. قبل ما نقول إن لينك غلط،
نتأكد من ناحية مين اللي بيفتحه.
- اللي رجع: shein.html، articles/shein-size-and-returns.html، الكارت في articles.html، الكارت في rail الرئيسية،
  الـListItem في JSON-LD، سطرين sitemap، وشيب «شين · من غير كود» في الماركي.

**منصة سلة — اتشالت وفضلت مشالة:**
زرار الصفحة كان بيوصل على شاشة تسجيل دخول بائع في سلة. سلة مش متجر، هي منصة بيفتح عليها الناس متاجر،
وبرنامجها بيدفع مقابل تسجيل التجار مش مقابل shoppers بيستخدموا كود.
- اتحذف: salla.html، الكارت في rail الرئيسية (وشعارها)، الـListItem في JSON-LD، وسطر في sitemap.
- مفيش مقال عندنا بيشاور عليها.
- لو الديسك حب زاوية B2B بعدين، دي صفحة تانية وقرار تاني، ومش هتدخل من باب صفحة كوبون.

**فندق الحياة ان — فضلت مشالة:** الدومين مالوش DNS خالص، مفيش تفسير تاني.

**اللي فضل زي ما هو في نفس الفحص:** لينكي نون، ساب دومين Zid على برفيوم كو، كلاركس وريبوك من بواباتهم، ونزيه (403 لطلب آلي مش دليل إن القارئ مش قادر يفتح).

sitemap بقى 41 URL.

## 2026-12-21 16:44 — نخيل العجوة: مستنية اختبار السلة، مش في بوش الـ22:00
الديسك قرر: الصفحة والمقالين متطلعش في بوش الـ22:00، وتبقى كوميت منفصل مستني على فرع `nakeel-pending`.
السبب إن قاعدة «مفيش نسبة على الموقع من غير سلة» اتحطت النهاردة بعد AD15، ولو اتكسرت أول مرة تبقى مش قاعدة.
الكود CM6L صالح لحد 18 ديسمبر 2027، فمفيش استعجال.

**اللي اتعمل وبيقف مستني:**
- ajwa.com.sa اتأكد إنه المتجر نفسه (فوتر «2026 نخيل العجوة»، أرقام سعودية، سلة، أسعار عجوة المدينة والعالية).
- الصفحة رجعت بلينك حقيقي على ajwa.com.sa، والكود CM6L، وسطر إفصاح زي ممز ورلد + إن الكود هو اللي يحمل الإحالة (في الصفحة والـFAQ والـschema).
- الصفحتين والمقالين اتحوّلوا للخليجي وقت الإرجاع. الأرقام زي ما هي: 10%، من 1 إلى 200 ريال، 18 ديسمبر 2026 → 18 ديسمبر 2027، السعودية، شحن مجاني.
- شعار المتجر مش بيتقري في شيب 132×46 (مربع صغير)، فمشيل من الهيدر؛ في كارت الهوم بليت 220×100 بيقرا ففضل.

**شرط الدخول:** نتيجة سلة على CM6L. طلعت 10% ⇒ تدخل أول بوش بعد كده. طلعت غير كده ⇒ يتصلّح الرقم. مفيش نتيجة ⇒ تفضل مستنية.

**تحديث 16:45 — نخيل العجوة داخلة الـ22:00:** نتيجة السلة وصلت من الديسك: عجوة العالية كيلو 112.17 ريال، الكوبون نزّل 11.22، الإجمالي 100.95 — يعني 10% بالظبط على ajwa.com.sa، وعمولة 7%. الفرع `nakeel-pending` اندمج في main، والصفحة بقى فيها بلوك «الكود بيسوى كام على طلب حقيقي؟» بأرقام السلة دي، وسؤال في الـFAQ والـschema بنفس الأرقام.

## 2026-12-21 22:20 — قاعدة الأرقام: عربي-هندي جوه أي جملة عربية
الديسك طلب إن أي رقم جوه جملة عربية يبقى ٠١٢٣٤٥٦٧٨٩، على كل الموقع مش الكروت بس. الأكواد وأسماء الموديلات تفضل لاتيني لأنها رموز مش أرقام.

**اتطبق:** 573 موضع في 44 صفحة (الصفحات + المقالات + الـtitles + الـmeta description + الـog + نص بديل الصور). الفاصلة العشرية بقت ٫ والألف بقت ٬، وعلامة النسبة بقت ٪.
**استثنينا:** أكواد الخصم (ARWA2014، CM6L، WALEED10، OM510…)، موديل عربة «فليب إكس تي 3»، ورسالة الخطأ «403 Restricted Content»، وأي رقم ملزوق بحروف لاتينية.
**ما اتلمسش:** JSON-LD، sitemap.xml (ISO لاتيني)، href/src، datetime، og:url.
**بادج آخر تحديث** بيحوّل الأرقام وقت العرض في app.js، فبقى ٢٠٢٦-١٢-٢١ زي النص الثابت.

**شعار ماماز اند باباز:** الـwebp القديم مكانش الشعار أصلاً (خربشة)، والـsvg هو الوردمارك الحقيقي. الكارت بقى على الـsvg، والملف القديم اتشال.

## 2026-12-21 22:40 — عناوين المقالات على الكلمة اللي الناس بتكتبها
بحثت في اقتراحات جوجل العربي (com.sa وae، hl=ar) على ٦٠+ عبارة. النتيجة: «كود خصم [متجر]» هي الصيغة الغالبة على «كوبون خصم»، و«كوبون» لوحدها أضعف وبتميل لمتاجر تانية.

**تصحيحات إملائية طلعت من البحث (مهمة):**
- شين = شي ان في البحث. «كود خصم شين» بيرجع اقتراحات «شي ان» كلها. اتصلحت في مقال المقاسات، ولازم تصلح في صفحة المتجر بكرة.
- ممز ورلد = ممزورلد (كلمة واحدة). اتصلحت في مقال العربة، ولازم في صفحة المتجر بكرة.
- مينيسو: مفيش حجم بحث لكلمة مينيسو في الخصومات؛ الناس بتكتب miniso لاتيني. العناوين بقت «كود خصم miniso».
- السكر ستور ونخيل العجوة: صفر اقتراحات لكلمة كود خصم. سبنا الاسم زي ما هو، والمقالين اتفرقوا بالنيات (شحن / اختيار) بدل ما الاتنين يستهدفوا نفس العبارة.

**اتعمل:** ١٣ مقال، title وH1 متطابقين، كلهم ≤٦٢ حرف، الكلمة الأساسية أول العنوان، وصف الميتا اتكتب تاني على نفس الكلمة. الـslug ما اتلمسش. الكود اتشال من العناوين وسابناها لصفحات المتاجر (قاعدة إن صفحة المتجر هي اللي تملك «كود خصم [متجر] [الكود]»).
**كمان:** روابط المقالات المتقاطعة والليستة في articles.html والـJSON-LD headline/description اتحدّثوا مع العناوين الجديدة.
**مش اتلمس:** الـ٢٥ صفحة متجر، وسطر الإفصاح.

## 2026-12-21 22:47 — تصنيفات المتاجر + الصف اللي بيتحرك + ميني سو
**تصنيفات:** ٨ صفحات تصنيف بلينكاتها (fashion, electronics, beauty, grocery, baby, jewellery, dining, home)، بار تصنيفات فوق صف المتاجر، ولابل تصنيف تحت كل كارت. المتجر ممكن يكون في أكتر من تصنيف. سايت ماب بقى ٥٢ URL.
- لوشا طلعت **متجر أجهزة ليزر إزالة الشعر** (lusha1.com) مش أزياء، فنقلته لجمال وعطور.
- **نزيه (nazih.sa) متجر عناية بالشعر والبشرة والأظلام، مش ذهب ومجوهرات** — صفحة المتجر عندنا بتقول ذهب، وده غلط لازم يتصلح بكرة.
**الصف بيتحرك:** تراك مكرر مرتين، أنيميشن CSS على transform بس (مفيش JS loop)، ١٦٥ ثانية لدورة نص التراك = حوالي ٤٨ بكسل/ثانية، بيقف على hover وfocus ولمسة، وبيحترم prefers-reduced-motion. كل الكروت فضلت في الـDOM.
**ميني سو:** الاسم الرسمي من miniso.sa هو «ميني سو MINISO»، و«كود خصم ميني سو» عندها اقتراحات أكتر من «كود خصم miniso» (الكويت، السعودية، ٢٠٢٦، أول طلب). اتصلح في الصفحة والمقالين والعناوين، والعنوان بقى فيه الصيغتين.
**أسماء باقية للبكرة:** السكر ستور = «متجر السكر» (sukkarstore.com)، سمارت هب = «سمارت هب 1»، ناتفِيتا = «ناتفيتا» بدون كسرة، شي ان رسمي «شي إن» (بس بنكتب «شي ان» عشان البحث).

## 2026-12-21 23:10 — البالِت الكحلي والعنبري على كل الموقع
اتنقل الموقع كله من الطيني للكحلي + العنبري: خلفية #f1f3f7، كارت أبيض، نص #0f1a2c، ثانوي #46536b، أساسي #14356b، زرار #f0b23c بنص كحلي غامق (أبيض على العنبري كان بيفشل AA).
- اتحوّل ~٤٠ لون مكتوب بالإيد في style.css + الـ52 theme-color + اللوجو lockup-light.svg + خلفية الهيدر (rgba).
- ألوان التصنيفات التمانية: تنتة فاتحة لكل واحد + درجة غامقة للنص والأيقونة، والمحدد كحلي غامق بنص أبيض.
- بار التصنيفات بقى marquee زي سطر المتاجر: تراك مكرر، transform، ٢٧ بكسل/ثانية (٤٢ ثانية للدورة)، بيقف على hover/focus/لمسة، وبيحترم prefers-reduced-motion.
- التباين اتقاس بالأرقام: نص ١٥٫٧، ثانوي ٧٫٠، زرار ٩٫٣، هيرو ١٢٫٠، بادج ٧٫٠، وكل تصنيف بين ٦٫١ و٨٫٨ — كله فوق AA.

## 2026-12-21 23:20 — طبقة التحويل (بحث، تحقق، مودال الكود، عدّادات التصنيفات)
- **مراجعة الصفحات:** الـ٢٥ متجر كلهم لهم صفحة حقيقية (٢٥ ملف)، وكل كروت الرئيسية (٥٠ كارت = ٢٥ + نسخة التراك) بتوصل لصفحة المتجر مش للتاجر. صفر لينك خارجي على الكارت.
- **بحث فوري** فوق شرايط التصنيفات: بيدوّر بالاسم والكود والتصنيف، بيوقف حركة سطر المتاجر وهو بيفلتر، وبيخفي نسخة التراك، والحالة الفاضية «مفيش متجر بالاسم ده، جرّب اسم تاني».
- **سطر تحقق على كل كارت** «✓ تم التحقق · آخر تحديث <تاريخ>» متولّد من `dateModified` بتاع صفحة المتجر نفسها، مش مكتوب بالإيد.
- **مودال الكود:** الكارت مبقاش يعرض الكود؛ زرار «اظهر الكود» بيفتح مودال فيه اللوجو والاسم والكود في صندوق منقّط و«انسخ الكود وتسوّق» ثم «تم النسخ ✓». المتاجر بدون كود بقى مكتوب عليها «لينك المتجر بدون كود».
- **عدّادات التصنيفات** على الشرائط: أزياء ٨، إلكترونيات ٤، جمال ٨، سوبرماركت ٥، أمومة ٢، مجوهرات ٢، مطاعم ٣، المنزل ٣ — الشرائط فضلت لينكات لصفحات التصنيف زي ما هي.
- **مفتوح:** H1 صفحات المتاجر. القاعدة القديمة «كود خصم [متجر] [كود]» في العنوان، وطلب النهاردة «كود خصم <المتجر> ٢٠٢٦» — محتاج قرار قبل ما يتغيّر ٢٥ صفحة.

## 2026-12-21 23:15 — IndexNow + تفاصيل طبقة التحويل
- ملف مفتاح IndexNow في الجذر: `c2001ef97493d6cf8b37db6b2d549e27.txt` (٣٢ بايت، مفيش سطر زيادة)، لايف بـ`text/plain; charset=utf-8`. جاهز لتقديم الـ٥٢ رابط لبينج من غير حساب.
- كوميتات النهاردة بعد البالِت: `a3a7bde` (بحث + سطر تحقق + مودال + عدّادات)، `0967934` (حالة المودال لو النسخ فشل)، `7ecac27` (مهلة ١٫٥ ثانية قبل ما يتحول لـ«انسخه يدوي»)، `ebf6e7a` (مفتاح IndexNow).
- ملاحظة للمتصفح: الـclipboard في متصفح الأتمتة بيهنج (الوعد ما بيخلصش)، فالحالة الناجحة اتأكدت بستَب. على متصفح حقيقي بضغطة مستخدم المفروض تحل فورًا.
- الموقع ساكن من ٢٣:١٥ لحد فحص الفهرسة الصبح.

## 2026-12-21 23:25 — سنة في الـH1 والـtitle، والكود خرج من العنوان
- قرار محمد: «شيل الكود، حط السنة» — الكود مكانه بلوك العرض مش العنوان.
- ٢٤ صفحة متجر: H1 بقى «كود خصم <المتجر> ٢٠٢٦» (الكود اتشال)، وصفحات اللينكات بقت «عروض <المتجر> ٢٠٢٦».
- السنة متولّدة من تاريخ البناء (scripts/update_titles.py) مش مكتوبة بالإيد، وملفوفة في span data-year، وapp.js بيحدّثها لو تقويم الجهاز اتغيّر — والـHTML نفسه شايل السنة عشان جوجل يقراها من غير JS.
- الـtitle وog:title وtwitter:title بقوا مطابقين للـH1، واللي كان فوق ٦٠ حرف اتقصّر (٥ صفحات).
- JSON-LD name: الكود اتشال، السنة بالأرقام اللاتينية.
- شين اتسابت زي ما هي (مفيش كود ومفيش «عروض» في العنوان).
- لسه: سطر «N أكواد متحققة · آخر تحديث» في هيرو صفحات المتاجر — مع دفعة الخليجي بكرة.
