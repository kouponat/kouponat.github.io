# `build.py` معطّل (١ يناير ٢٠٢٧)

`scripts/occasions/build.py` اتحوّل لـ`build.py.disabled` بأمر main بعد ما ظهر إنه:

1. بيكتب `<head>` من قالبه، فبيمسح ميتا تحقق بنترست (`p:domain_verify`) وبيضيّق الـCSP.
2. بيعيد بناء `sitemap.xml` من عنده، فبينزّل روابط `/offers/new-year` و`/en/offers/new-year` من الخريطة.
3. بيكتب عنوان أطول من المسموح، فالبوابة (`prepublish_check`) بترفض الصفحتين: `long (219)` و`long (192)`.

الصفحات المنشورة (`offers/new-year.html` و`en/offers/new-year.html`) بتتعدّل بإيد لحد ما يتصلح، ومصدر الأرقام لسه `data/offers-new-year.json`.

الإصلاح اللي اتعمل جوه الملف المعطّل: دالة `preserve_head()` بتاخد الـCSP وميتا التحقق من الصفحة القديمة بدل قالب البيلد. اللي لسه ناقص قبل ما يتشغّل تاني: عنوان في حدود الطول، والخريطة تتحدّث بـ`scripts/build/sitemap_lastmod.py` مش ببيلد منفصل.
