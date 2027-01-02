#!/usr/bin/env python3
"""يضمن إن كل لينك DCM (go.urtrackinglink.com) شايل aff_sub=site-<المتجر>-<اللغة>.

بيتطبّق بعد كل المولّدات وقبل البوابة، عشان الصفحات المولّدة ترجع تتصلّح.
"""
import pathlib
import re
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
ATTRS = re.compile(r'((?:href|data-open|data-url)=")([^"]*go\.urtrackinglink\.com[^"]*)(")')

# أسماء المتاجر من sub_id1 / من دومين الهدف / من offer_id
OFFERS = {
    '2020': 'aivi', '1945': 'hm', '252': 'agoda', '1903': 'asos',
    '1584': 'menakart', '1638': 'mamas-and-papas', '1690': 'deliveroo',
    '2037': 'shein', '2009': 'next', '2010': 'next', '1907': 'nike',
    '1924': 'nike', '1925': 'nike', '1926': 'nike', '1579': 'sun-and-sand',
    '1913': 'the-luxury-closet', '1580': 'under-armour', '1648': 'victorias-secret',
}
# 'adidas' متجر على نفس برنامج اتش اند ام (offer_id=1945) بس بتتبّع منفصل
# (قرار main ٢ يناير ٢٠٢٧: aff_sub/sub_id1 = adidas-*). لازم يفضل معروف هنا
# وإلا السكربت بيرجّع اللينك لـhm في كل بناء.
KNOWN = set(OFFERS.values()) | {'adidas'}


def params(url):
    q = url.split('?', 1)[1] if '?' in url else ''
    return dict(x.split('=', 1) for x in q.split('&') if '=' in x)


def store_of(p, path):
    sub = p.get('sub_id1', '')
    if sub:
        base = re.sub(r'-(ar|en)$', '', sub)
        if base in KNOWN:
            return base
    offer = p.get('offer_id', '')
    if offer in OFFERS:
        return OFFERS[offer]
    tgt = p.get('url')
    if tgt:
        host = urllib.parse.urlparse(urllib.parse.unquote(tgt)).netloc.replace('www.', '')
        if host:
            return host.split('.')[0]
    return path.stem


def fix(m, path):
    head, url, tail = m.group(1), m.group(2), m.group(3)
    amp = '&amp;' if '&amp;' in url else '&'
    plain = url.replace('&amp;', '&')
    lang = 'en' if 'en' in path.parts[:-1] else 'ar'
    store = store_of(params(plain), path)
    value = f'site-{store}-{lang}'
    plain = re.sub(r'&aff_sub=[^&]*', '', plain)
    new = plain + amp + 'aff_sub=' + value
    return head + new + tail


changed = total = 0
for path in sorted(ROOT.rglob('*.html')):
    if '.git' in path.parts:
        continue
    text = path.read_text(encoding='utf-8', errors='replace')
    new, n = ATTRS.subn(lambda m: fix(m, path), text)
    total += n
    if new != text:
        path.write_text(new, encoding='utf-8')
        changed += 1
print(f'add_subids: {total} DCM links across {changed} changed files')
