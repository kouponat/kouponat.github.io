#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""فحص أزرار الشراء: الوجهة النهائية بعد كل التحويلات (٢ يناير ٢٠٢٧، قاعدة main).

بيكتب data/link-health.json: لكل رابط شراء → كود الوجهة النهائية والدومين وتاريخ الفحص.
prepublish_check بيفشل لو الوجهة 404 أو الدومين مش موجود، وبيحذّر لو المتجر رفض البوت (403/202).
"""
import glob
import json
import os
import re
import subprocess
import datetime

def _data_file(name):
    """health/link-health مش منشورين: مكانهم kouponat-internal/data (main، ٢ يناير ٢٠٢٧)."""
    local = os.path.join('/workspace', 'kouponat-internal', 'data', name)
    if os.path.exists(local):
        return local
    return os.path.join(ROOT, 'data', name)


ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SOC = ('youtube.com', 'tiktok.com', 'instagram.com', 'pinterest', 'x.com', 't.me',
       'facebook', 'twitter', 'kouponat.pages.dev', 'schema.org', 'w3.org')
UA = ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 '
      '(KHTML, like Gecko) Chrome/131.0 Safari/537.36')


# متاجر معروفة بحماية البوت: curl بيدّي 403/404 مضلّل، والدليل متصفح حقيقي.
# الفحص بيهم بيتخطى في curl وبيتطلب دليل متصفح في data/link-health-browser.json.
BOT_PROTECTED = {
    'hm': 'config-h', 'shein': 'config-h', 'adidas': 'config-a', 'jumia': 'config-a',
    'nazih': 'config-a', 'the-luxury-closet': 'config-a', 'amazon-ae': 'config-a',
    'sun-and-sand': 'config-a', 'next': 'config-a', 'victorias-secret': 'config-a',
}


def go_targets():
    """مسارات /go/ من _redirects → الوجهة الحقيقية (main، ٢ يناير ٢٠٢٧).

    اللينك الخام مابقاش في HTML، فالبوابة تقرا الوجهة من _redirects وتفحصها،
    بدل ما تعتبر المسار الداخلي «مش لينك شراء» وتسيب الصفحة من غير فحص.
    """
    out = {}
    fp = os.path.join(ROOT, '_redirects')
    if not os.path.exists(fp):
        return out
    for line in open(fp, encoding='utf-8'):
        line = line.strip()
        if not line.startswith('/go/'):
            continue
        parts = line.split()
        if len(parts) >= 2:
            out['https://kouponat.pages.dev' + parts[0]] = parts[1]
    return out


def browser_evidence():
    path = os.path.join(ROOT, 'data', 'link-health-browser.json')
    if not os.path.exists(path):
        return {}
    try:
        return json.load(open(path, encoding='utf-8'))
    except Exception:
        return {}


def main():
    # كاش ٢٠ ساعة: الفحص الكامل بياخد ~٩٠ ثانية، مش لازم كل نشر
    out_path = _data_file('link-health.json')
    if os.path.exists(out_path):
        age = (datetime.datetime.now() - datetime.datetime.fromtimestamp(os.path.getmtime(out_path))).total_seconds()
        if age < 20 * 3600 and '--force' not in os.sys.argv:
            print('link-health fresh (%.1f h) — skipped' % (age / 3600))
            return
    out = {}
    files = sorted(glob.glob(os.path.join(ROOT, '*.html'))) + sorted(glob.glob(os.path.join(ROOT, 'en', '*.html')))
    for p in files:
        s = open(p, encoding='utf-8').read()
        if 'data-code=' not in s and 'btn-coupon' not in s and 'show-code' not in s:
            continue
        # ٢ يناير ٢٠٢٧: زرار الشراء ممكن يبني اللينك بالجافاسكربت في data-open — لازم يتقرا
        hrefs = [h.replace('&amp;', '&') for h in re.findall(r'(?:href|data-open)="(https?://[^"]+)"', s)]
        _go = go_targets()
        hrefs = [_go.get(h, h) for h in hrefs]
        cta = next((h for h in hrefs if not any(d in h for d in SOC)), None)
        if not cta or cta in out:
            continue
        slug = os.path.basename(p)[:-5]
        if slug in BOT_PROTECTED:
            ev = browser_evidence().get(slug) or {}
            if ev.get('status') == '200' and ev.get('verified_at'):
                out[cta] = {'status': '200', 'final': ev.get('final', cta),
                            'browser': True, 'config': ev.get('config'),
                            'page': os.path.relpath(p, ROOT), 'checked_at': ev['verified_at']}
            else:
                out[cta] = {'status': 'browser-needed', 'final': cta, 'page': os.path.relpath(p, ROOT),
                            'checked_at': datetime.datetime.now().isoformat(timespec='seconds'),
                            'note': 'متجر محمي — محتاج فحص متصفح على %s' % BOT_PROTECTED[slug]}
            continue
        try:
            r = subprocess.run(['curl', '-sSL', '-A', UA, '-m', '20', '-o', '/dev/null',
                                '-w', '%{http_code} %{url_effective}', cta],
                               capture_output=True, text=True, timeout=30)
            txt = (r.stdout or '').strip()
            code, _, final = txt.partition(' ')
            err = (r.stderr or '').strip()
            if not code or code == '000':
                out[cta] = {'status': '000', 'final': final or cta, 'error': err[:120]}
            else:
                out[cta] = {'status': code, 'final': final}
        except Exception as e:
            out[cta] = {'status': '000', 'final': cta, 'error': str(e)[:120]}
        out[cta]['page'] = os.path.relpath(p, ROOT)
        out[cta]['checked_at'] = datetime.datetime.now().isoformat(timespec='seconds')
    json.dump(out, open(_data_file('link-health.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    bad = {k: v for k, v in out.items() if v['status'] not in ('200',)}
    print('checked %d purchase links | non-200: %d' % (len(out), len(bad)))
    for k, v in bad.items():
        print('  %-18s %s -> %s' % (v['page'], v['status'], v['final'][:90]))


if __name__ == '__main__':
    main()
