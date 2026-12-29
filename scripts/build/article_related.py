"""At least three in-body internal links per article (main, 28 Dec 2026).

Each article gets a related block inside the body: its store page plus two other
articles. Idempotent, marker based.
"""
import glob
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
MARK = '<!-- article-related -->'


def h1(path):
    s = open(path, encoding='utf-8').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else ''


def build(lang):
    pre = 'en/' if lang == 'en' else ''
    arts = sorted(glob.glob(ROOT + '/' + pre + 'articles/*.html'))
    titles = {os.path.basename(p)[:-5]: h1(p) for p in arts}
    done = 0
    for p in arts:
        slug = os.path.basename(p)[:-5]
        s = open(p, encoding='utf-8').read()
        if MARK in s:
            continue
        store = ROOT + '/' + pre + slug + '.html'
        store_slug = slug if os.path.exists(store) else slug.split('-')[0]
        store_path = ROOT + '/' + pre + store_slug + '.html'
        if not os.path.exists(store_path):
            store_path = None
        others = [k for k in titles if k != slug][:2]
        items = []
        if store_path:
            st = h1(store_path)
            items.append('<li><a href="%s/%s%s">%s</a></li>' % (
                SITE, pre, store_slug, st if st else store_slug))
        for o in others:
            items.append('<li><a href="%s/%sarticles/%s">%s</a></li>' % (
                SITE, pre, o, titles[o] or o))
        if len(items) < 3:
            continue
        block = ('%s\n<div class="art-related"><p class="art-related-h">%s</p><ul>%s</ul></div>\n' % (
            MARK, 'Related on this site' if lang == 'en' else 'اقرأ كمان على الموقع',
            ''.join(items)))
        i = s.rfind('</article>')
        if i == -1:
            i = s.find('<footer')
        if i == -1:
            continue
        s = s[:i] + block + s[i:]
        open(p, 'w', encoding='utf-8').write(s)
        done += 1
    print('articles with a related block (%s): %d' % (lang, done))


if __name__ == '__main__':
    build('ar')
    build('en')
