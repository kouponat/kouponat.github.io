#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يضمن إن صفحة المقالات بتسرد كل مقال موجود فعلًا.

قاعدة main ٣٠ ديسمبر ٢٠٢٦: /articles و/en/articles لازم يسردوا كل حاجة،
مش جزء — الصفحات اللي مش متسردة مالهاش لينكات داخلة غير من الشريط.

السكربت idempotent: بيضيف الكروت الناقصة بس، وبيسيب الموجود زي ما هو.
"""
import glob
import io
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'


def strip_tags(s):
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()
    return s


def article_facts(path, ar):
    s = io.open(path, encoding='utf-8').read()
    h1 = re.search(r'<h1>(.*?)</h1>', s, re.S)
    title = strip_tags(h1.group(1)) if h1 else ''
    lead = re.search(r'<p class="lead">(.*?)</p>', s, re.S)
    desc = strip_tags(lead.group(1)) if lead else ''
    if len(desc) > 170:
        desc = desc[:167].rsplit(' ', 1)[0] + '…'
    code = re.search(r'الكود:\s*<b>([^<]+)</b>', s) or re.search(r'Code:\s*<b>([^<]+)</b>', s)
    logo = re.search(r'<span class="logo-chip wide"><img[^>]+alt="([^"]*)"', s)
    store = logo.group(1) if logo else ''
    store = store.replace('شعار ', '').strip()
    store = re.sub(r'\s+(logo|Logo)$', '', store).strip()
    code_word = 'كود ' if ar else 'code '
    key_bits = [b for b in (store, (code_word + code.group(1)) if code else '') if b]
    key = ' · '.join(key_bits) if key_bits else ('دليل شراء' if ar else 'Buying guide')
    return title, desc, key


def add_cards(index_path, art_dir, url_prefix, ar):
    s = io.open(index_path, encoding='utf-8').read()
    have = set(re.findall(r'href="[^"]*/articles/([a-z0-9-]+)"', s))
    files = sorted(glob.glob(os.path.join(art_dir, '*.html')))
    missing = []
    for f in files:
        slug = os.path.basename(f)[:-5]
        if slug not in have:
            missing.append((slug, f))
    if not missing:
        print('%s: كل المقالات متسردة (%d)' % (index_path, len(have)))
        return 0
    cards = []
    for slug, f in missing:
        title, desc, key = article_facts(f, ar)
        if not title:
            continue
        more = 'اقرأ المقال ←' if ar else 'Read the article →'
        cards.append('<a class="art-card" href="%s%s/%s"><span class="art-key">%s</span>\n'
                     '    <h2>%s</h2><p>%s</p><span class="art-more">%s</span></a>'
                     % (SITE, url_prefix, slug, key, title, desc, more))
    # آخر كارت موجود — بنحط بعده
    last = None
    for m in re.finditer(r'<a class="art-card" href="[^"]+">.*?</span></a>', s, re.S):
        last = m
    if last is None:
        print('%s: مفيش كروت خالص — محتاج تدخل يدوي' % index_path)
        return 1
    out = s[:last.end()] + '\n    ' + '\n    '.join(cards) + s[last.end():]
    io.open(index_path, 'w', encoding='utf-8').write(out)
    print('%s: اتضاف %d كارت (%s)' % (index_path, len(cards), ', '.join(c[0] for c in missing)))
    return 0


def main():
    rc = add_cards(os.path.join(ROOT, 'articles.html'), os.path.join(ROOT, 'articles'), '/articles', True)
    rc |= add_cards(os.path.join(ROOT, 'en/articles.html'), os.path.join(ROOT, 'en/articles'), '/en/articles', False)
    return rc


if __name__ == '__main__':
    raise SystemExit(main())
