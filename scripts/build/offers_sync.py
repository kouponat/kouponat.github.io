#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حقل الكود في كل ملفات البيانات بيتحسب من codes-meta.json وقت البناء.

المشكلة اللي الكوميت ده بيقفلها (١ يناير ٢٠٢٧): كود اتشال من codes-meta وفضل
بيتعرض في السلايدر، لأن offers.json وoffers-new-year.json وhealth.json كانوا
شايلين نسخة بإيد من نفس الكود. من هنا ورايح: مصدر واحد (codes-meta) والباقي مولّد.

- متجر ليه كود نشط  → code = الكود، والسلايد يفضل بكوده.
- متجر مالوش كود    → code يتشال، والسلايد يبقى layout=link (زرار يفتح المتجر، بدون نسخ).
"""
import datetime
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TODAY = datetime.date.today()

HEAD = {'ar': 'رابط شراء', 'en': 'Shopping link'}
DISC = {'ar': 'بدون كود خصم', 'en': 'no discount code'}
CTA = {'ar': 'افتح المتجر واشترِ', 'en': 'Open the store and shop'}
NOTE = {'ar': 'السعر نفسه اللي في المتجر', 'en': "The store's own price"}


def load(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f:
        return json.load(f)


def dump(name, doc):
    with open(os.path.join(ROOT, 'data', name), 'w', encoding='utf-8') as f:
        json.dump(doc, f, ensure_ascii=False, indent=1)


def active_codes():
    meta = load('codes-meta.json')
    out = {}
    for c in meta['codes']:
        exp = c.get('expires')
        if exp:
            try:
                if datetime.date.fromisoformat(exp) < TODAY:
                    continue
            except ValueError:
                pass
        if c.get('code'):
            out[c['slug']] = c['code']
            # بعض العروض بتستخدم شرطة في الـid والسجل بيكتبه ملزوق (qasr-alawani / qasralawani)
            out.setdefault(c['slug'].replace('-', ''), c['code'])
    return out


def sync_offers(name, codes):
    doc = load(name)
    changed = 0
    for o in doc.get('offers', []):
        slug = o.get('id')
        if not slug:
            continue
        code = codes.get(slug) or codes.get(str(slug).replace('-', ''))
        if code:
            if o.get('code') != code:
                o['code'] = code
                changed += 1
            if o.get('_layout_code'):
                o['layout'] = o.pop('_layout_code')
                changed += 1
        else:
            if 'code' in o:
                o.pop('code', None)
                changed += 1
            if o.get('layout') != 'link':
                o['_layout_code'] = o.get('layout', 'photo')
                o['layout'] = 'link'
                changed += 1
            o.setdefault('head_ar', HEAD['ar'])
            o.setdefault('head_en', HEAD['en'])
            o.setdefault('disc_ar', DISC['ar'])
            o.setdefault('disc_en', DISC['en'])
            o.setdefault('cta_ar', CTA['ar'])
            o.setdefault('cta_en', CTA['en'])
            o.setdefault('note_ar', NOTE['ar'])
            o.setdefault('note_en', NOTE['en'])
    dump(name, doc)
    return changed


def sync_health(codes):
    doc = load('health.json')
    changed = 0
    for s in doc['stores']:
        want = codes.get(s.get('slug'))
        if s.get('code') != want:
            s['code'] = want
            if want is None:
                s['verified_on'] = None
            changed += 1
    dump('health.json', doc)
    return changed


def main():
    codes = active_codes()
    n1 = sync_offers('offers.json', codes)
    n2 = sync_offers('offers-new-year.json', codes)
    n3 = sync_health(codes)
    print('offers_sync: codes=%d · offers=%d · new-year=%d · health=%d' % (len(codes), n1, n2, n3))


if __name__ == '__main__':
    main()
