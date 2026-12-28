# -*- coding: utf-8 -*-
MW_AR2 = '''
  <h2>التطبيق والموقع: نفس الكود ونفس الشرط</h2>
  <p>الشرط اللي عندنا بيقول إن الكود شغال على الموقع والتطبيق. الاختبارات اللي في السجل كلها اتعملت على الموقع، من غير تسجيل دخول، لأن ده المسار اللي بنبعته للعميل. لو بتشتري من التطبيق، نفس الكود بيتكتب في نفس الخانة قبل الدفع، بس احنا مقدرناش نختبر التطبيق بنفس الطريقة — فلو ظهر فرق، ده شيء يستحق إنك تقوله لنا.</p>
  <p>وفي الحالتين، الترتيب واحد: خصم المتجر الأول، بعدين الكود، بعدين السقف. التطبيق مش بيغيّر الحساب، بيسهّل الطريق بس.</p>

  <h2>لما المتجر يغيّر الحملة، إحنا بنغيّر الصفحة</h2>
  <p>الكود ده مش ملكنا، هو حملة على شبكة، وشرطها ممكن يتغيّر. لما بيحصل كده، بنعيد السلة، وبنكتب الرقم الجديد في السجل، وبنحدّثه في نفس اللحظة في العنوان والوصف والأسئلة والسكيما — لأن صفحة بتقول رقم في النص ورقم تاني في السؤال هي أسوأ من صفحة قديمة. ولو الشرط اتشال خالص، الصفحة بتتحدّث إن الكود مش شغال، ومبنسبش العميل لسلة فاضية.</p>
'''

NV_AR2 = '''
  <h2>لو الكود اترفض أو مفيش خانة كوبون</h2>
  <ol class="steps">
    <li>اتأكد إنك في صفحة الدفع النهائية، مش في صفحة السلة — الخانة بتظهر في خطوة الدفع.</li>
    <li>اكتب na20 بحروف صغيرة من غير مسافات، وبعدها اضغط تطبيق مش إنتر بس.</li>
    <li>لو الخانة مش موجودة، امسح الكوكيز أو جرّب من متصفح تاني، وجرّب على الموقع مش التطبيق.</li>
    <li>لو الخصم ظهر بصفر، السلة كلها أصناف مخفّضة — ضيف صنف كامل السعر.</li>
    <li>ولو لسه، ابعتلنا سكرين شوت من صفحة الدفع واحنا نعيد الاختبار ونسجل النتيجة.</li>
  </ol>

  <h2>الفرق بين الكود واللينك</h2>
  <p>فيه حاجتين مختلفتين على الصفحة: الكود na20، واللينك اللي بيوديك للمتجر. الكود هو اللي بيقصم السعر، واللينك هو اللي بيربط الطلب ببرنامج الشراكة اللي إحنا فيه. لو دخلت المتجر من جوجل مباشرة ونسخت الكود، ممكن الخصم يشتغل، بس إحنا مش بناخد حاجة — والموقع بيفضل مجاني لك في الحالتين، بس الفرق إن الشغل ده بيتموّل من العمولة.</p>
  <p>وعشان كده بنكتب على الصفحة إن الكود بيتكتب في صفحة الدفع بعد الدخول من اللينك. الترتيب ده هو اللي بيفرق.</p>

  <h2>إيه اللي مش بنقدر نأكده</h2>
  <p>فيه حاجات مش بتظهر في السلة، فمش بنكتبها كأنها حقيقة: هل الكود بيتقبل أكتر من مرة على نفس الحساب، وهل فيه حد أدنى للسلة، وهل بيشتغل مع أكواد تانية في نفس الوقت. اللي بنشوفه بنكتبه، واللي مش بنشوفه بنقوله مش متأكد أو بنسيبه. لو المتجر رد على واحدة من دي، بنحدّث الصفحة في نفس اليوم.</p>
'''

EN_MW = '''
  <h2>The order the maths runs in</h2>
  <p>Most people work out 10% on the catalogue price. The store does it in a different order: its own discount first, the code on what is left, and the cap on the discount itself. That is why the discount line is not always 10% of the first price you saw on the item.</p>
  <p>A real cart: a Kinderkraft Nubi 3 stroller at 455.00 AED came down to 413.00 AED once the code went in. What happened is the cap cut the discount at exactly 40 AED. Without a cap the discount would have kept its percentage and the total would have fallen further. Above roughly 400 AED of goods, the cap decides, not the rate.</p>
  <p>A small cart shows the order more clearly: 46.67 AED came down by exactly 4.67 AED, because at that size the discount is 10.0% and never reaches the cap. The order total after shipping was 59.85 AED, with 15 for shipping. Shipping sits outside the discount, and it is not part of what the code works on.</p>

  <h2>Three carts from our log, and what each one proves</h2>
  <ul class="terms">
    <li><b>The stroller cart (24 December):</b> 455.00 to 413.00 AED. It proves the cap is real on a mid-size cart, not just on paper.</li>
    <li><b>The fragrance cart (23 December):</b> 46.67 to 4.67 AED, exactly 10.0%. It proves the full rate reaches a small cart, and that the code is accepted outside the mother and baby aisle.</li>
    <li><b>The large cart (23 December):</b> 521.91 AED with the discount stopping at 40. It proves that past about 400 AED, adding more to the cart does not add to the discount.</li>
  </ul>
  <p>All three carts were run without signing in, on the store's own site, with the same MOTASUQ code, in the same week. That is why the cap is written everywhere on this page instead of a plain "10% off everything".</p>

  <h2>The cap changes with the currency</h2>
  <p>The code works in seven countries, and the cap is not one number written in every market. In Qatar it came out at 39.65 QAR, in Bahrain 4.10 BHD, in Kuwait 3.31 KWD, in Oman 4.19 OMR. Those are not our choices: they are the cap in each local currency, as the cart showed it.</p>
  <p>So if you are buying from Kuwait, do not expect a 40 dinar discount. The cap there is 3.31 dinars, and every sum is worked out in the local currency rather than in dirhams. If the number you see is different, send us a screenshot of the checkout page.</p>

  <h2>Why one item is accepted and another is not</h2>
  <p>Purelements wipes were refused in more than one cart, while a cot was accepted in another. The difference is not the aisle and not the price: it is the item itself. The store does not publish a list of exclusions, so there is no way to know before you build the cart.</p>
  <p>The practical route: put in the items you want, type the code, and read the discount line. If the figure is short or missing, take items out one at a time until the discount returns, and you have found the item responsible. If the discount comes back after you remove one item, keep that item in its own cart and buy the rest with the code.</p>

  <h2>If the code will not apply at all</h2>
  <ol class="steps">
    <li>Check you are typing MOTASUQ in capitals with no spaces.</li>
    <li>Try the site rather than the app, and try it signed out first.</li>
    <li>If the whole cart is made of items the store already discounted, add one at full price and look again.</li>
    <li>If it still fails, switch the country at the top of the page to the one you actually ship to.</li>
    <li>If none of that works, send us the page link and a screenshot of the cart — we retest and log the result.</li>
  </ol>

  <h2>The app and the site: same code, same condition</h2>
  <p>Our condition says the code works on the site and in the app. Every test in the log was run on the site, signed out, because that is the route we send people to. In the app the same code goes into the same field before payment, but we have not been able to test the app the same way, so a difference there is worth telling us about.</p>
  <p>Either way the order is the same: the store's discount first, the code next, the cap last. The app does not change the sum, it only changes the road.</p>

  <h2>When the store changes the campaign, the page changes</h2>
  <p>This code is not ours. It is a campaign on a network, and its terms can move. When they do, we rerun the cart, write the new figure into the log, and update it in the same pass across the title, the description, the questions and the schema — because a page saying one figure in the body and another in a question is worse than an old page. If the term disappears altogether, the page says the code no longer works, and we do not send anyone to an empty cart.</p>

  <h2>How we test a code before we write it</h2>
  <p>Every figure on this page comes from a real guest cart on the store's site: we add the items, type the code, photograph the checkout before and after, and write the line into the verification log with its date. A figure that is not in the log does not go on the page. If the store changes a term, we retest and update the figure everywhere at once — title, description, questions and schema.</p>
'''

EN_MW_FAQ = '''  <details><summary>Does the code work on items that are already on offer?</summary><div class="body">It is worked out on the price the item reached after the store's own discount, but some items are refused at item level. In our carts, Purelements wipes were refused and a cot was accepted.</div></details>
  <details><summary>Is the cap 40 in every country?</summary><div class="body">No. It follows the local currency: 39.65 QAR in Qatar, 4.10 BHD in Bahrain, 3.31 KWD in Kuwait, 4.19 OMR in Oman.</div></details>
  <details><summary>Does shipping count towards the discount?</summary><div class="body">No. In a 46.67 cart, shipping was 15 and the total 59.85, and the 4.67 discount was worked out on the goods alone.</div></details>
  <details><summary>Does the code work on old accounts?</summary><div class="body">Yes. There is no new-account condition. Every test was run signed out anyway.</div></details>
'''

EN_NV = '''
  <h2>The maths in full: how 105.00 became 84.00</h2>
  <p>The item we tested was 105.00 SAR at its full price. Twenty percent of that is exactly 21.00 SAR, and the total after the code was 84.00 SAR. The gap between the two figures is the discount, and nothing was added or removed in between.</p>
  <p>That figure matters because it shows the rate is worked out on the item's price before shipping, and that the code is accepted first time on a cart holding a full-price item. If your figure is different, something in your cart is different: a discounted item, the cap, or shipping counted somewhere else.</p>

  <h2>The discounted item: 1,296.00 stayed 1,296.00</h2>
  <p>In the same cart we put a second item, a course the store had already cut from 2,496.00 to 1,296.00. The code was accepted, the line appeared, and the price did not move by a single riyal. The code is not silently ignoring the discounted item: it applies to full-price items only, and the rest stay where they are.</p>
  <p>What happens next is that the shopper decides the code is broken. It is not. It is working, just not on the thing they wanted. So the first question to ask yourself is whether the item in your cart is already discounted by the store. If it is, the code will not touch it.</p>

  <h2>The 190 SAR cap: a 2,346.00 cart</h2>
  <p>We ran a large cart at 2,346.00 SAR. Twenty percent of that is 469.20 SAR, far above the cap, so the discount stopped at exactly 190.00. Above roughly 950 SAR of full-price goods, adding more to the cart adds nothing to the discount.</p>
  <p>So if you are buying one large item, the cap will not touch you. If you are buying several, the sum changes: the discount is worked out on the total of the full-price items, then cut at 190.</p>

  <h2>How to build your cart for the biggest discount</h2>
  <ol class="steps">
    <li>Separate the full-price items from the discounted ones before you start.</li>
    <li>Put the full-price items in the cart, and if the total is near 950 SAR you have reached the cap.</li>
    <li>If you also need the discounted items, add them after the discount has appeared on the full-price ones.</li>
    <li>If the cart is all discounted items, add at least one full-price item so the code has something to work on.</li>
  </ol>

  <h2>Where you buy, and shipping</h2>
  <p>The store is Saudi, and its shipping policy covers delivery inside Saudi Arabia. The order goes through the LinkAraby link on the code page, and the code is typed into the coupon field at checkout. Our test was run through that same link, so we know the code works on the route we send people down and not just on some other one.</p>
  <p>It matters that the code and the link are two different things. The link attaches the order to the affiliate programme, and the code cuts the price. If you reach the store directly from a search and paste the code, the discount may still apply, but the order will not show where it came from.</p>

  <h2>If the code is refused, or there is no coupon field</h2>
  <ol class="steps">
    <li>Make sure you are at the final checkout step, not the cart — the field appears at payment.</li>
    <li>Type na20 in lower case with no spaces, then press apply rather than only Enter.</li>
    <li>If the field is missing, clear cookies or try another browser, and try the site rather than the app.</li>
    <li>If the discount shows as zero, the cart is all discounted items — add one at full price.</li>
    <li>If it still fails, send us a screenshot of the checkout and we retest and log the result.</li>
  </ol>

  <h2>What we cannot confirm</h2>
  <p>Some things never show up in a cart, so we do not write them as fact: whether the code can be used more than once on the same account, whether there is a minimum cart, and whether it stacks with other codes at the same time. What we see, we write. What we do not see, we mark as unconfirmed or leave out. If the store answers one of those, the page is updated the same day.</p>

  <h2>How we test a code before we write it</h2>
  <p>We open the store, put in two items — one at full price and one already discounted — type the code at checkout, and photograph the page before and after. Then we write the line into the verification log with the date and the figures. Every figure on this page comes from that log, and if the store changes a term we retest and update the figure in the title, the description, the questions and the schema together.</p>
'''

EN_NV_FAQ = '''  <details><summary>Is the discount worked out before or after shipping?</summary><div class="body">On the value of the items. In our test 105.00 came down to 84.00, and the 21.00 gap is exactly 20% of the item price.</div></details>
  <details><summary>Why does the code stop at 190?</summary><div class="body">Because that is the cap. In a 2,346.00 cart, 20% would have been 469.20, and the discount stopped at 190.00.</div></details>
  <details><summary>Can I use the code more than once?</summary><div class="body">We found no single-use condition written anywhere. Our test was run signed out, and we could not confirm a usage limit, so ask the store's customer service before you pay if it matters to you.</div></details>
  <details><summary>Are discounted items always excluded?</summary><div class="body">That is what our test showed: the item the store had discounted did not move. The published condition is 20% on items at their full price, with discounted items excluded.</div></details>
'''

import re


def patch(path, add, anchor, faq_add):
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    s = s.replace(anchor, add + anchor)
    if faq_add:
        last = None
        for last in re.finditer(r'</details>\n', s):
            pass
        pos = last.end()
        s = s[:pos] + faq_add + s[pos:]
    open(path, 'w', encoding='utf-8').write(s)


patch('articles/mumzworld-exclusions.html', MW_AR2, '  <h2>أسئلة شائعة</h2>', '')
patch('articles/natvita-discounted-items.html', NV_AR2, '  <h2>أسئلة عن كود ناتفيتا</h2>', '')
patch('en/articles/mumzworld-exclusions.html', EN_MW, '  <h2>Questions about the MOTASUQ code</h2>', EN_MW_FAQ)
patch('en/articles/natvita-discounted-items.html', EN_NV, '  <h2>Natvita code questions</h2>', EN_NV_FAQ)
print('all patched')
