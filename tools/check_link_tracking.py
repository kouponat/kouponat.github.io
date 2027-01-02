#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""بوابة اللينكات — ٤ شروط بتفشل البناء (main، ٢ يناير ٢٠٢٧).

(أ) offer_id مش في جدول البرامج (tools/add_subids.py: OFFERS).
(ب) aff_sub بره صيغة site-<slug الصفحة>-<lang الصفحة>.
(ج) نفس offer_id متسجل لمتجرين مختلفين — الصفحة بتخص متجر غير اللي البرنامج بيخصه.
(د) دومين الوجهة (url=) مش دومين المتجر.

الاستثناءات من tools/affiliate_exceptions.json بس، وبسبب مكتوب.
"""
import json
import pathlib
import re
import sys
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
def _offers():
    """جدول البرامج من add_subids.py بالنص — من غير استيراد (الاستيراد بينفّذ السكربت)."""
    src = (ROOT / 'tools' / 'add_subids.py').read_text(encoding='utf-8')
    block = re.search(r'OFFERS\s*=\s*\{(.*?)\}', src, re.S)
    return dict(re.findall(r"'([^']+)'\s*:\s*'([^']+)'", block.group(1))) if block else {}


OFFERS = _offers()

DOMAINS = {
    'hm': ['hm.com'], 'adidas': ['adidas.', 'hm.com'], 'aivi': ['aivi.com'],
    'agoda': ['agoda.com'], 'asos': ['asos.com'], 'menakart': ['menakart.com'],
    'mamas-and-papas': ['mamasandpapas.com'], 'deliveroo': ['deliveroo.'],
    'shein': ['shein.com'], 'next': ['next.co.uk', 'next.ae', 'next.sa'],
    'nike': ['nike.com', 'nike.ae', 'nike.sa', 'nike.com.sa', 'nike.com.eg'], 'sun-and-sand': ['sunandsand.com'],
    'the-luxury-closet': ['theluxurycloset.com'], 'under-armour': ['underarmour.'],
    'victorias-secret': ['victoriamistore.', 'victoriassecret.'],
}
LINK = re.compile(r'(?:href|data-open|data-url)="([^"]*go\.urtrackinglink\.com[^"]*)"')


def exceptions():
    p = ROOT / 'tools' / 'affiliate_exceptions.json'
    try:
        d = json.loads(p.read_text(encoding='utf-8'))
    except Exception:
        return {}
    return d.get('tracking_slug_overrides') or {}


def main():
    overrides = exceptions()
    fails = []
    seen_offer = {}
    pages = 0
    for p in sorted(ROOT.rglob('*.html')):
        rel = str(p.relative_to(ROOT))
        if rel.startswith(('.git', 'downloads')):
            continue
        s = p.read_text(encoding='utf-8', errors='replace')
        if 'go.urtrackinglink.com' not in s:
            continue
        pages += 1
        stem = p.stem
        slug = re.sub(r'^(en/)?(articles/)?', '', rel)[:-5].replace('en/', '')
        lang = 'en' if rel.startswith('en/') else 'ar'
        store_slug = p.stem
        for url in LINK.findall(s):
            url = url.replace('&amp;', '&')
            q = dict(x.split('=', 1) for x in url.split('?', 1)[1].split('&') if '=' in x)
            offer = q.get('offer_id', '')
            aff = urllib.parse.unquote(q.get('aff_sub', ''))
            tgt = urllib.parse.unquote(q.get('url', ''))
            host = urllib.parse.urlparse(tgt).netloc.replace('www.', '')
            # (أ)
            if offer not in OFFERS:
                fails.append((rel, 'أ', 'offer_id %s مش في جدول البرامج' % offer))
                continue
            prog = OFFERS[offer]
            is_store_page = store_slug in set(OFFERS.values())
            if not is_store_page:
                # صفحات القوايم/الدول: البارامتر بتاع المتجر صاحب الكارت، مش الصفحة
                continue
            # (ب)
            want = 'site-%s-%s' % (store_slug, lang)
            # قاعدة ٢ يناير ٢٠٢٧ (main): صفحة المتجر ممكن يكون فيها صف بلد صريح،
            # فالشكل المقبول كمان site-<slug>-<cc>-<lang> (مثال site-hm-sa-ar).
            country_ok = re.fullmatch(r'site-%s-[a-z]{2}-%s' % (re.escape(store_slug), lang), aff)
            if aff != want and not country_ok and (store_slug, prog) not in overrides:
                fails.append((rel, 'ب', 'aff_sub=%s والمفروض %s' % (aff, want)))
            # (ج) البرنامج بتاع متجر تاني
            if prog != store_slug and (store_slug, prog) not in overrides:
                fails.append((rel, 'ج', 'offer_id %s متسجل لـ%s والصفحة لـ%s' % (offer, prog, store_slug)))
            # (د)
            doms = DOMAINS.get(store_slug) or DOMAINS.get(prog) or []
            if host and doms and not any(d in host for d in doms):
                fails.append((rel, 'د', 'الوجهة %s مش دومين %s' % (host, store_slug)))
    for rel, code, msg in fails[:40]:
        print('FAIL [%s] %-40s %s' % (code, rel, msg))
    print('%d صفحة فيها لينك DCM · %d مخالفة' % (pages, len(fails)))
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
