#!/usr/bin/env python3
"""فحص صحة المتاجر — يكتب data/health.json.

بيقرا كل صفحة متجر من HTML، ويطلّع منها:
  - لينك المتجر اللي الزرار بيروحه (data-open أو href بتاع btn-coupon)
  - الكود المنشور وحالته من data/verified.json
  - آخر تاريخ تحقق
وبيجرّب اللينك نفسه (HTTP) عشان يعرف لو المتجر بيرد ولا لأ.

بيتشغّل من GitHub Action كل ٦ ساعات. مش جزء من publish.sh عن قصد:
الفحص بيعمل طلبات شبكة كتير، والنشر لازم يفضل سريع.
"""
import concurrent.futures as cf
import datetime as dt
import glob
import json
import os
import re
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
UA = ('Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/122.0 Safari/537.36')
TRACK = re.compile(r'(a_aid=|admitad_uid=|sub_id1=|aff_id=|chan=|clickref=|utm_source=|tag=|tpo\.lv|s\.noon\.com)')
# متاجر كودماب أوفلاين: الاحتساب بالكود اللي العميل بيكتبه، مش باللينك
CODE_ATTRIBUTED = {
    'qasralawani.com', 'mattreshouse.com', 'locabeautysa.com', 'ntshop.sa',
    'ajwa.com.sa', 'tfaselstor.com', 'flat-foot.com', 'miniso.sa', 'khedab.com',
}
# استثناءات محمد المسجّلة: متاجر مش أفلييت، لينكها العادي مقصود
NON_AFFILIATE = {'mumzworld.com', 'namshi.com', 'noon.com'}


def store_pages():
    """slug -> {'ar': path, 'en': path} لكل صفحة متجر."""
    out = {}
    for path in glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, 'en', '*.html')):
        try:
            s = open(path, encoding='utf-8').read()
        except OSError:
            continue
        if 'class="phero phero-store"' not in s:
            continue
        rel = os.path.relpath(path, ROOT)
        lang = 'en' if rel.startswith('en/') else 'ar'
        slug = os.path.basename(rel)[:-5]
        out.setdefault(slug, {'ar': None, 'en': None})[lang] = rel
    return out


def link_of(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'data-open="([^"]+)"', s)
    if not m:
        m = re.search(r'class="btn-coupon"[^>]*href="([^"]+)"', s)
    return m.group(1).replace('&amp;', '&') if m else None


def host_of(url):
    return re.sub(r'^https?://', '', url or '').split('/')[0].replace('www.', '')


def check(url):
    """(http_status or None, error or None)."""
    if not url:
        return None, 'no link'
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'ar,en;q=0.8'})
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            return r.status, None
    except urllib.error.HTTPError as e:
        return e.code, 'http error'
    except Exception as e:  # مهلة أو DNS أو حجب
        return None, type(e).__name__


def main():
    verified = {}
    vpath = os.path.join(ROOT, 'data', 'verified.json')
    if os.path.exists(vpath):
        for row in json.load(open(vpath, encoding='utf-8')).get('codes', []):
            p = (row.get('path') or '').lstrip('/').replace('.html', '')
            if p:
                verified.setdefault(p, row)

    pages = store_pages()
    jobs = {}
    with cf.ThreadPoolExecutor(max_workers=8) as pool:
        for slug, langs in pages.items():
            src = langs['ar'] or langs['en']
            url = link_of(os.path.join(ROOT, src))
            jobs[slug] = pool.submit(check, url)

    stores = []
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
    for slug in sorted(pages):
        src = pages[slug]['ar'] or pages[slug]['en']
        url = link_of(os.path.join(ROOT, src))
        http, err = jobs[slug].result()
        v = verified.get(slug, {})
        attribution = (
            'tracked' if url and TRACK.search(url)
            else 'code' if host_of(url) in CODE_ATTRIBUTED
            else 'none' if host_of(url) in NON_AFFILIATE
            else 'unknown'
        )
        if http is None:
            status = 'unverified'
        elif http < 400:
            status = 'ok'
        elif http in (401, 403, 429, 503):
            # حجب من CDN أو حدّ معدل: مش دليل إن اللينك باظ
            status = 'unverified'
        elif http in (404, 410):
            status = 'broken'
        elif http >= 500:
            status = 'unverified'
        else:
            status = 'broken'
        stores.append({
            'status': status,
            'slug': slug,
            'name': v.get('store'),
            'langs': [l for l in ('ar', 'en') if pages[slug][l]],
            'link': url,
            'attribution': attribution,
            'http': http,
            'ok': bool(http and http < 400),
            'error': err,
            'code': v.get('code'),
            'verified_on': v.get('date'),
            'checked_at': now,
        })

    out = {
        'generated_at': now,
        'count': len(stores),
        'ok': sum(1 for s in stores if s['ok']),
        'unverified': [s['slug'] for s in stores if s['status'] == 'unverified'],
        'broken': [s['slug'] for s in stores if s['status'] in ('broken', 'no_link')],
        'stores': stores,
    }
    dest = os.path.join(ROOT, 'data', 'health.json')
    with open(dest, 'w', encoding='utf-8') as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=False)
        fh.write('\n')
    print('health: %d stores, %d ok, unverified: %s, broken: %s' % (
        out['count'], out['ok'], ', '.join(out['unverified']) or 'none', ', '.join(out['broken']) or 'none'))


if __name__ == '__main__':
    main()
