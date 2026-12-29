"""Store page -> its own article, in a visible spot (main, 28 Dec 2026).

Inserts one link right under the coupon block, before the video, so the article
is not buried at the bottom of the page. Idempotent, marker based.
"""
import glob
import os
import re

ROOT = '/workspace/kv7'
SITE = 'https://kouponat.pages.dev'
MARK = '<!-- store-article-cta -->'


def article_title(slug, lang):
    p = ROOT + '/%sarticles/%s.html' % ('en/' if lang == 'en' else '', slug)
    if not os.path.exists(p):
        return None
    s = open(p, encoding='utf-8').read()
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    return re.sub(r'<[^>]+>', '', m.group(1)).strip() if m else None


done = 0
for path in glob.glob(ROOT + '/*.html') + glob.glob(ROOT + '/en/*.html'):
    rel = os.path.relpath(path, ROOT)
    if rel.startswith('articles/') or rel.startswith('en/articles/'):
        continue
    s = open(path, encoding='utf-8').read()
    if 'class="phero phero-store"' not in s:
        continue
    if MARK in s:
        continue
    slug = os.path.basename(rel)[:-5]
    lang = 'en' if rel.startswith('en/') else 'ar'
    title = article_title(slug, lang)
    if not title:
        continue
    href = '%s/%sarticles/%s' % (SITE, 'en/' if lang == 'en' else '', slug)
    label = ('Read the full guide' if lang == 'en' else 'اقرأ الدليل الكامل')
    cta = ('%s\n<p class="store-art"><a class="btn-ghost" href="%s">%s: %s</a></p>\n  '
           % (MARK, href, label, title))
    # right after the hero section, before the video/details
    m = re.search(r'</section>\s*<div class="wrap narrow">', s)
    if not m:
        continue
    s = s[:m.start()] + '</section>\n  ' + cta + '<div class="wrap narrow">' + s[m.end():]
    open(path, 'w', encoding='utf-8').write(s)
    done += 1
print('store pages with a new article link:', done)
