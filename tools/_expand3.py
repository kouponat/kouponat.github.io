# -*- coding: utf-8 -*-
MW_AR4 = '''
  <h2>أسئلة وصلتنا من ناس جربت</h2>
  <p>أكتر سؤال بيوصلنا: «الكود اشتغل قبل كده ووقف». في أغلب الحالات اللي شفناها، السلة اتغيّرت مش الكود — صنف جديد اتضاف من قسم مستثنى، أو السلة كبرت ووصلت للسقف فبقى الخصم ثابت. جرّب ترجّع السلة زي ما كانت المرة اللي اشتغل فيها، ولو الخصم رجع يبقى الكود سليم.</p>
  <p>وسؤال تاني: «ينفع أستخدمه مع كود تاني؟». مفيش عندنا اختبار لده، فمش بنجاوب عليه بيقين. اللي بنقدر نقوله إن الكود بيتكتب لوحده في خانة واحدة، وإننا مجربناش نضيف اتنين مع بعض.</p>
'''

NV_AR4 = '''
  <h2>ليه na20 مش كود تاني</h2>
  <p>على ناتفيتا فيه أكتر من كود بيدور، ومنها كود لينك عربي LA01. اللي شفناه في السلة إن LA01 مش هو اللي بيشتغل، وإن na20 هو اللي بينزل بالخصم. عشان كده الصفحة بتاعة الكود هنا بتتكلم عن na20 بس، ومفيش كود تاني مكتوب على إنه شغال من غير ما نختبره.</p>
  <p>ولو لقيت كود تاني على موقع تاني بيقول إنه بيخصم على ناتفيتا، مش معناه إنه غلط — معناه إننا مجربناهوش. اللي بنكتبه هو اللي جرّبناه في سلة حقيقية، وسجلناه بتاريخه.</p>

  <h2>لو المتجر غيّر النسبة بكرة</h2>
  <p>النسبة والسقف مش ملكنا، هم شرط المتجر، وممكن يتغيّروا. لما بيحصل كده، بنعيد السلة، وبنكتب الرقم الجديد في سجل التحقق، وبنحدّثه في نفس اللحظة في العنوان والوصف والأسئلة والسكيما. الصفحة اللي بتقول ٢٠٪ في النص ورقم تاني في السؤال هي أسوأ من صفحة قديمة، عشان كده التحديث بيتم في نفس الدفعة.</p>
'''

EN_NV4 = '''
  <h2>Why na20 and not another code</h2>
  <p>More than one code circulates for Natvita, including the LinkAraby code LA01. What the cart showed is that LA01 is not the one that works, and na20 is the one that takes the money off. That is why this page talks about na20 only, and no other code is written here as working without being tested.</p>
  <p>If you find another code somewhere else claiming to discount Natvita, it is not necessarily wrong — it just has not been tested by us. What we publish is what we ran in a real cart and logged with its date.</p>
'''

import re


def patch(path, add, anchor):
    s = open(path, encoding='utf-8').read()
    assert s.count(anchor) == 1, (path, s.count(anchor))
    open(path, 'w', encoding='utf-8').write(s.replace(anchor, add + anchor))


patch('articles/mumzworld-exclusions.html', MW_AR4, '  <h2>أسئلة شائعة</h2>')
patch('articles/natvita-discounted-items.html', NV_AR4, '  <h2>أسئلة عن كود ناتفيتا</h2>')
patch('en/articles/natvita-discounted-items.html', EN_NV4, '  <h2>Natvita code questions</h2>')
print('ok')
