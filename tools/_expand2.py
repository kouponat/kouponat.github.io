# -*- coding: utf-8 -*-
MW_AR3 = '''
  <h2>تشيك ليست قبل ما تدوس دفع</h2>
  <ol class="steps">
    <li>السلة فيها صنف واحد على الأقل بسعره الكامل، مش كله عروض.</li>
    <li>الكود مكتوب MOTASUQ كابيتال، وخانة الكود اتطبّق عليها مش سايبها.</li>
    <li>سطر الخصم ظاهر برقم، والرقم مش أكبر من ٤٠ في الإمارات ولا من سقف البلد اللي بتشحن له.</li>
    <li>البلد اللي فوق في المتجر هو البلد اللي العنوان فيه فعلاً.</li>
    <li>الشحن محسوب بره الخصم، فلو الإجمالي مش نازل بنسبة كبيرة، شوف الخصم لوحده مش الإجمالي.</li>
  </ol>
  <p>لو الخمسة دول تمام والخصم لسه مش ظاهر، المشكلة في صنف مش في الكود. ده اللي بنقوله لكل حد بيسأل، وده اللي طلع من السلات اللي اختبرناها.</p>

  <h2>إمتى بنكتب الكود على الصفحة أصلاً</h2>
  <p>مش كل كود بيوصلنا بيتكتب. الكود لازم يعدّي على سلة حقيقية الأول، والرقم يطلع متسق مع اللي المتجر بيقوله، والسقف يبان. لو الكود بيرفض كل السلات، أو بيشتغل على صنف واحد بس ومش عارفين السبب، مش بنكتبه كأنه شغال على كل حاجة. الصفحة دي موجودة لأن الكود اشتغل، ومكتوب فيها الحدود اللي وقف عندها — مش لأننا حبينا نكتب مقال.</p>
'''

NV_AR3 = '''
  <h2>تشيك ليست قبل الدفع</h2>
  <ol class="steps">
    <li>فيه صنف واحد على الأقل بسعره الكامل، ومش كله أصناف مخفّضة.</li>
    <li>الكود مكتوب na20 بحروف صغيرة، وخانة الكوبون اتطبّق عليها.</li>
    <li>سطر الخصم ظاهر برقم، والرقم مش أكبر من ١٩٠.</li>
    <li>الشحن مش داخل في وعاء الخصم، فبص على سطر الخصم لوحده.</li>
    <li>داخل المتجر من لينك لينك عربي الموجود في صفحة الكود، مش من بحث جوجل.</li>
  </ol>

  <h2>إمتى بنكتب الكود على الصفحة</h2>
  <p>الكود بيتكتب بعد ما يعدّي على سلة حقيقية، والرقم يطلع متسق مع اللي المتجر بيقوله. لو الكود بيرفض كل السلات، أو شغال على صنف واحد بس ومش فاهمين ليه، مش بنكتبه كأنه شغال على كل حاجة. والصفحة دي موجودة لأن الكود اشتغل فعلاً، وفيها الحدود اللي وقف عندها — السقف ١٩٠، والأصناف المخفّضة المستثناة.</p>
  <p>ولو الشرط اتغيّر بكرة، الرقم اللي هنا هيتغيّر معاه في نفس اليوم، في العنوان والوصف والأسئلة والسكيما. مفيش نسخة قديمة بتفضل شغالة في مكان وننسى التاني.</p>
'''

EN_NV3 = '''
  <h2>A checklist before you pay</h2>
  <ol class="steps">
    <li>At least one item is at its full price, not a cart of sale items only.</li>
    <li>The code is typed na20 in lower case, and the coupon field has been applied.</li>
    <li>The discount line shows a figure, and that figure is not above 190.</li>
    <li>Shipping is outside the discount, so read the discount line rather than the total.</li>
    <li>You came into the store through the LinkAraby link on the code page, not from a search.</li>
  </ol>
'''

import re


def patch(path, add, anchor):
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    open(path, 'w', encoding='utf-8').write(s.replace(anchor, add + anchor))


patch('articles/mumzworld-exclusions.html', MW_AR3, '  <h2>أسئلة شائعة</h2>')
patch('articles/natvita-discounted-items.html', NV_AR3, '  <h2>أسئلة عن كود ناتفيتا</h2>')
patch('en/articles/natvita-discounted-items.html', EN_NV3, '  <h2>Natvita code questions</h2>')
print('topups patched')
