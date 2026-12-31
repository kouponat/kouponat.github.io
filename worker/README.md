# عدّاد نسخ الأكواد — تشغيل مرة واحدة

الملفات جاهزة في الريبو. محتاجة تتنشر **مرة واحدة** على حساب Cloudflare بتاع الموقع، وبعد كده كل حاجة تلقائية.

## ١) اعمل KV namespace

من لوحة Cloudflare: **Workers & Pages → KV → Create namespace** باسم `coupon-counts`.
أو من الطرفية:

```bash
npx wrangler kv namespace create coupon-counts
```

هيطلع لك `id` — حطه في `wrangler.toml` مكان `REPLACE_WITH_KV_ID`.

## ٢) انشر الـWorker

```bash
cd worker
npx wrangler deploy
```

هيطلع لك لينك زي `https://coupon-counts.<account>.workers.dev`.

## ٣) فعّل العدّاد على الموقع

افتح `app.js` وحط اللينك في الثابت:

```js
var COUNTER_URL = ''; // ← حط هنا لينك الـWorker
```

وبعدها `tools/deploy.sh` عادي. لحد ما اللينك يتحط، **سطر العدّاد ما يظهرش خالص** على أي صفحة — مفيش رقم تقديري ولا صفر.

## اللي الـWorker بيرجّعه

- `GET /hit?k=noon:ARWA2014` → `{ "k": "noon:ARWA2014", "n": 12, "last": 1766... }`
- `GET /counts?keys=noon:ARWA2014,asos:` → `{ "noon:ARWA2014": { "n": 12, "last": 1766... } }`

المفاتيح اللي عدّادها صفر مش بترجع خالص، فالموقع ما بيعرضش سطر فاضي.

## التكلفة

KV المجاني: ١٠٠٬٠٠٠ قراءة و١٬٠٠٠ كتابة في اليوم. كل نسخ = كتابتين. يعني ~٥٠٠ نسخة يوميًا على الخطة المجانية — كافية بمراحل، ولو زادت الخطة المدفوعة بـ٥ دولار.
