#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يحط فيلم كل مقال أوتوماتيك أول ما ينشر على يوتيوب.

القاعدة (main، ٢ يناير ٢٠٢٧): الفيلم الجديد يستبدل القديم في نفس يوم نشره،
بس بعد ما نتأكد إنه حي (oembed 200). الخانة لكل مقال في data/film-slots.json:

    {"slug": "sculora", "film": "سكولورا v4", "youtube_id": null, "replaces": "I4xeL1tmibI"}

- youtube_id فاضي = لسه ما اتنشرش، مفيش أي تغيير.
- أول ما يتحط id: السكربت بيتأكد من oembed، بيشيل أي فيلم قديم مكتوب في
  replaces، وبيحط iframe + VideoObject في النسختين (عربي/إنجليزي).
- الشغل idempotent: لو الفيلم موجود مش بيتكرر.

التشغيل: python3 tools/attach_films.py [--dry]
"""
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
MANIFEST = os.path.join(ROOT, 'data', 'film-slots.json')
BASE = 'https://kouponat.pages.dev'
YT = 'https://www.youtube-nocookie.com/embed/%s'


def alive(vid):
    url = 'https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v=%s&format=json' % vid
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            return r.status == 200
    except Exception:
        return False


def drop_video(html, vid):
    """يشيل أي أثر لفيلم قديم: iframe، بلوك lite-video، وVideoObject من السكيما."""
    if not vid:
        return html
    html = re.sub(r'<figure class="lite-video[^"]*"[^>]*data-vid="%s"[^>]*>.*?</figure>\s*' % re.escape(vid), '', html, flags=re.S)
    html = re.sub(r'<div class="vid-block"><div class="vid-frame"><iframe[^>]*embed/%s[^>]*></iframe></div><p class="vid-cap">[^<]*</p></div>\s*' % re.escape(vid), '', html, flags=re.S)

    def fix(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        if isinstance(d, dict) and '@graph' in d:
            d['@graph'] = [n for n in d['@graph']
                           if not (n.get('@type') == 'VideoObject' and vid in json.dumps(n, ensure_ascii=False))]
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix, html, flags=re.S)


def add_video(html, vid, title, lang, url):
    if vid in html:
        return html, False
    cap = 'فيلم المتجر' if lang == 'ar' else 'Store film'
    block = ('<div class="vid-block"><div class="vid-frame"><iframe src="%s" title="%s" loading="lazy" '
             'referrerpolicy="strict-origin-when-cross-origin" allow="accelerometer; encrypted-media; '
             'picture-in-picture" allowfullscreen></iframe></div><p class="vid-cap">%s</p></div>\n'
             % (YT % vid, title, cap))
    # insertion: before the FAQ heading, else before the closing of the article body
    anchor = None
    for pat in (r'<h2[^>]*>[^<]*(?:أسئلة شائعة|أسئلة بتتكرر|FAQ|Frequently asked)', r'<section[^>]*class="[^"]*faq'):
        m = re.search(pat, html)
        if m:
            anchor = m.start()
            break
    if anchor is None:
        m = re.search(r'<footer\b', html)
        if m:
            # آخر </section> قبل الفوتر = نهاية متن المقال
            cut = html.rfind('</section>', 0, m.start())
            anchor = cut if cut != -1 else m.start()
    if anchor is None:
        return html, False
    html = html[:anchor] + block + html[anchor:]
    # VideoObject in schema
    vo = {'@type': 'VideoObject', '@id': url + '#video', 'name': title,
          'description': title, 'thumbnailUrl': ['https://i.ytimg.com/vi/%s/maxresdefault.jpg' % vid],
          'uploadDate': '2027-01-02T00:00:00+02:00', 'embedUrl': YT % vid,
          'contentUrl': 'https://www.youtube.com/watch?v=%s' % vid, 'inLanguage': lang}

    def fix(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        if isinstance(d, dict) and '@graph' in d and not any(n.get('@type') == 'VideoObject' for n in d['@graph']):
            d['@graph'].append(vo)
        return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False) + '</script>'
    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix, html, count=1, flags=re.S)
    return html, True


def main():
    dry = '--dry' in sys.argv
    if not os.path.exists(MANIFEST):
        print('no film-slots.json')
        return 0
    slots = json.load(open(MANIFEST, encoding='utf-8')).get('slots', [])
    pending = [s['slug'] for s in slots if not s.get('youtube_id')]
    done = 0
    for s in slots:
        vid = (s.get('youtube_id') or '').strip()
        if not vid:
            continue
        if not alive(vid):
            print('SKIP %s: الفيلم %s مش حي على يوتيوب' % (s['slug'], vid))
            continue
        for rel, lang in (('articles/%s.html' % s['slug'], 'ar'), ('en/articles/%s.html' % s['slug'], 'en')):
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                continue
            html = open(path, encoding='utf-8').read()
            if s.get('replaces'):
                html = drop_video(html, s['replaces'])
            title = s.get('film') or s['slug']
            url = BASE + '/' + rel[:-5]
            html, added = add_video(html, vid, title, lang, url)
            if added:
                done += 1
                if not dry:
                    open(path, 'w', encoding='utf-8').write(html)
                print('ATTACH %s (%s) -> %s' % (rel, lang, vid))
    print('films: %d attached, %d slots still waiting: %s' % (done, len(pending), ', '.join(pending[:6]) + ('…' if len(pending) > 6 else '')))
    return 0


if __name__ == '__main__':
    sys.exit(main())
