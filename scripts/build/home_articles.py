"""Articles first: a home-page articles section above the store codes (main, 28 Dec 2026).

Reads each article page for its title, datePublished and first product image, then
writes a card grid into index.html / en/index.html between markers, newest first.
Run from the build chain so the block never drifts.
"""
import glob
import json
import os
import re

ROOT = '/workspace/kv6'
SITE = 'https://kouponat.pages.dev'
START = '<!-- home-articles:start -->'
END = '<!-- home-articles:end -->'
LIMIT = 6


def article_meta(path):
    s = open(path, encoding='utf-8').read()
    slug = os.path.basename(path)[:-5]
    lang = 'en' if '/en/' in path else 'ar'
    h1 = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    title = re.sub(r'<[^>]+>', '', h1.group(1)).strip() if h1 else ''
    date = None
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        try:
            d = json.loads(blk)
        except Exception:
            continue
        nodes = d.get('@graph', [d]) if isinstance(d, dict) else [d]
        for n in nodes:
            if isinstance(n, dict) and n.get('@type') == 'Article':
                date = n.get('datePublished') or n.get('dateModified')
                if not title:
                    title = n.get('headline', '')
    fig = re.search(r'<figure class="store-photo"><img[^>]*src="([^"]+)"[^>]*alt="([^"]*)"', s)
    img, alt = (fig.group(1), fig.group(2)) if fig else (None, '')
    if not img:
        # مفيش صورة منتج في المقال: ناخد صورة منتج من صفحة المتجر نفسها،
        # مش اللوجو (اللوجو صورة رمزية والطلب كان صورة منتج).
        sp = ROOT + '/' + ('en/' if lang == 'en' else '') + slug + '.html'
        if os.path.exists(sp):
            store = re.search(r'<figure class="store-photo"><img[^>]*src="([^"]+)"[^>]*alt="([^"]*)"',
                              open(sp, encoding='utf-8').read())
            if store:
                img, alt = store.group(1), store.group(2)
    if not img:
        # آخر حل: أي صورة منتج في img/ بتخص المتجر (مش اللوجو)
        import glob as _glob
        cands = []
        for prefix in (slug, slug.split('-')[0]):
            cands = [p for p in _glob.glob(ROOT + '/img/' + prefix + '-*')
                     if 'logo' not in os.path.basename(p).lower()
                     and 'band-' not in os.path.basename(p).lower()
                     and 'favicon' not in os.path.basename(p).lower()]
            if cands:
                break
        if cands:
            img = SITE + '/img/' + os.path.basename(sorted(cands)[0])
            alt = title
    if not img:
        logo = re.search(r'<span class="logo-chip[^"]*"><img src="([^"]+)"[^>]*alt="([^"]*)"', s)
        if logo:
            img, alt = logo.group(1), logo.group(2)
    return {'title': title, 'date': date or '', 'img': img, 'alt': alt}


def cards(lang):
    pre = 'en/' if lang == 'en' else ''
    rows = []
    for path in glob.glob(ROOT + '/' + pre + 'articles/*.html'):
        meta = article_meta(path)
        if not meta['title'] or not meta['img']:
            continue
        slug = os.path.basename(path)[:-5]
        meta['url'] = '%s/%sarticles/%s' % (SITE, pre, slug)
        rows.append(meta)
    rows.sort(key=lambda r: r['date'], reverse=True)
    out = []
    for r in rows[:LIMIT]:
        out.append(
            '<a class="ah-card" href="%s"><span class="ah-thumb"><img src="%s" alt="%s" width="480" height="320" loading="lazy" decoding="async"></span>'
            '<span class="ah-body"><time datetime="%s">%s</time><b>%s</b><span class="ah-more">%s</span></span></a>'
            % (r['url'], r['img'], r['alt'] or r['title'], r['date'], r['date'],
               r['title'], 'Read the article &rarr;' if lang == 'en' else 'اقرأ المقال ←'))
    head = ('<h2>%s</h2><p class="ah-lead">%s</p>' % (
        'Articles that explain every code' if lang == 'en' else 'مقالات تشرح كل كود',
        'Newest first. Every article is built on a real cart test and the store&rsquo;s own terms.' if lang == 'en'
        else 'الأحدث الأول. كل مقال مبني على تجربة سلة حقيقية وشروط المتجر نفسه.'))
    block = (START + '\n<section class="wrap articles-home"><div class="ah-head">' + head +
             '</div><div class="ah-grid">' + ''.join(out) + '</div>'
             '<p class="ah-all"><a class="btn-ghost" href="%s/%sarticles">%s</a></p></section>\n' % (
                 SITE, pre, 'All articles' if lang == 'en' else 'كل المقالات') + END)
    return block


def place(lang):
    rel = ('en/index.html' if lang == 'en' else 'index.html')
    path = ROOT + '/' + rel
    s = open(path, encoding='utf-8').read()
    block = cards(lang)
    if START in s:
        s = re.sub(re.escape(START) + r'.*?' + re.escape(END), lambda m: block, s, flags=re.S)
    else:
        anchor = re.search(r'<section class="codes-sec"', s)
        if not anchor:
            print('no anchor in', rel)
            return
        s = s[:anchor.start()] + block + '\n' + s[anchor.start():]
    open(path, 'w', encoding='utf-8').write(s)
    print('home articles placed in', rel, len(block), 'bytes')


if __name__ == '__main__':
    place('ar')
    place('en')
