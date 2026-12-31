// عدّاد نسخ الأكواد — Cloudflare Worker (٢٩ ديسمبر ٢٠٢٦)
//
//   GET /hit?k=<store>:<code>     يزوّد العدّاد ويسجّل آخر وقت نسخ
//   GET /counts?keys=a:b,c:d      يرجّع { "a:b": { n, last } }
//
// التخزين: KV namespace واحد (COUNTS). مفيش أي بيانات شخصية — بنعدّ النسخ بس.
// لو الـKV مش مربوط، الـWorker بيرجّع 503 والموقع بيخفي السطر (ممنوع رقم تقديري).

const CORS = {
  'Access-Control-Allow-Origin': 'https://kouponat.pages.dev',
  'Access-Control-Allow-Methods': 'GET,OPTIONS',
  'Access-Control-Max-Age': '86400',
  'Content-Type': 'application/json; charset=utf-8',
  'Cache-Control': 'no-store',
};

function json(obj, status = 200) {
  return new Response(JSON.stringify(obj), { status, headers: CORS });
}

// مفتاح نظيف: حروف وأرقام وشرطة ونقطتين بس
function cleanKey(raw) {
  const k = (raw || '').trim().toLowerCase();
  return /^[a-z0-9._-]{1,40}:[a-z0-9._-]{1,40}$/.test(k) ? k : null;
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (request.method === 'OPTIONS') return new Response(null, { status: 204, headers: CORS });
    if (request.method !== 'GET') return json({ error: 'method' }, 405);
    if (!env.COUNTS) return json({ error: 'kv not bound' }, 503);

    if (url.pathname === '/hit') {
      const key = cleanKey(url.searchParams.get('k'));
      if (!key) return json({ error: 'bad key' }, 400);
      const nKey = 'n:' + key;
      const tKey = 't:' + key;
      const prev = parseInt((await env.COUNTS.get(nKey)) || '0', 10) || 0;
      const n = prev + 1;
      const now = Date.now();
      // كتابتين لكل نسخ — KV المجاني ١٠٠٠ كتابة يوميًا، كافية للحركة الحالية
      await Promise.all([env.COUNTS.put(nKey, String(n)), env.COUNTS.put(tKey, String(now))]);
      return json({ k: key, n, last: now });
    }

    if (url.pathname === '/counts') {
      const raw = (url.searchParams.get('keys') || '').split(',').slice(0, 40);
      const keys = raw.map(cleanKey).filter(Boolean);
      if (!keys.length) return json({});
      const out = {};
      await Promise.all(keys.map(async (k) => {
        const [n, t] = await Promise.all([env.COUNTS.get('n:' + k), env.COUNTS.get('t:' + k)]);
        const num = parseInt(n || '0', 10) || 0;
        if (num > 0) out[k] = { n: num, last: parseInt(t || '0', 10) || 0 };
      }));
      return json(out);
    }

    return json({ error: 'not found' }, 404);
  },
};
