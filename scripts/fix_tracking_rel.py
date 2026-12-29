#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""٢٩ ديسمبر ٢٠٢٦ — تقفيل تسريب اللينكات:
١) كل لينك أفلييت خارجي ياخد rel="sponsored nofollow noopener".
٢) أي رابط تتبّع معروض كنص (dd) بيتحوّل للينك متتبَّع بالـsub_id بتاع الصفحة،
   ومفيش offer_id/aff_id عريان يتنسخ من غير معرّف الصفحة.
"""
import glob
import html
import re

TRACK = re.compile(r'(aff_id=|offer_id=|sub_id1=|a_aid=|a_bid=|adref=|subid|utm_source=|chan=|tpo\.lv|urtrackinglink|linkarby|s\.noon\.com|adjust\.com)')
ANCHOR = re.compile(r'<a\b[^>]*>')
DD = re.compile(r'(<dd\b[^>]*>)(https?://[^<]+)(</dd>)')


def page_key(path):
    p = path.replace('\\', '/')
    lang = 'en' if p.startswith('en/') else 'ar'
    name = p.split('/')[-1][:-5]
    return name, lang


def tag_ok(url):
    return url.startswith('http') and bool(TRACK.search(html.unescape(url)))


def fix_rel(tag):
    m = re.search(r'\srel="([^"]*)"', tag)
    if m:
        toks = m.group(1).split()
        for t in ('sponsored', 'nofollow', 'noopener'):
            if t not in toks:
                toks.append(t)
        return tag[:m.start()] + ' rel="%s"' % ' '.join(toks) + tag[m.end():]
    return tag[:-1].rstrip() + ' rel="sponsored nofollow noopener">'


def tracked(url, slug, lang):
    u = html.unescape(url)
    if 'linkaraby.com' in u or 'a_aid=' in u:
        if 'chan=' in u:
            return None
        sep = '&' if '?' in u else '?'
        return u + sep + 'chan=%s-%s' % (slug, lang)
    if 'sub_id1=' in u:
        return None
    sep = '&' if '?' in u else '?'
    return u + sep + 'sub_id1=%s-%s' % (slug, lang)


changed_links = 0
changed_text = 0
files = sorted(glob.glob('*.html') + glob.glob('en/*.html') + glob.glob('articles/*.html') + glob.glob('en/articles/*.html'))
for f in files:
    s = open(f, encoding='utf-8').read()
    slug, lang = page_key(f)
    orig = s

    def sub_tag(m):
        global changed_links
        tag = m.group(0)
        hm = re.search(r'href="([^"]+)"', tag)
        if not hm or not tag_ok(hm.group(1)):
            return tag
        new = fix_rel(tag)
        if new != tag:
            changed_links += 1
        return new

    s = ANCHOR.sub(sub_tag, s)

    def sub_dd(m):
        global changed_text
        url = m.group(2)
        t = tracked(url, slug, lang)
        if not t:
            return m.group(0)
        changed_text += 1
        return m.group(1) + html.escape(t, quote=False).replace('&amp;', '&amp;') + m.group(3)

    s = DD.sub(sub_dd, s)
    if s != orig:
        open(f, 'w', encoding='utf-8').write(s)

print('links rel fixed:', changed_links)
print('raw text links tracked:', changed_text)
