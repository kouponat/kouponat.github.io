#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""حوّل فيلم المقال من mp4 عندنا لتضمين يوتيوب — بس لما يكون فيه فيديو على
قناتنا لنفس المتجر ونفس الكود وبنفس لغة الصفحة.

القاعدة (قرار محمد ١ يناير): المشاهدات تتجمّع على القناة، والبوستر بيفضل مكانه
والـiframe ما بيتحمّلش غير لما الزائر يضغط (مش بنزوّد وزن الصفحة). الـVideoObject
بيتحدّث لنفس الفيديو الجديد. أي صفحة مفيهاش نسخة يوتيوب مطابقة بتفضل mp4 زي ما هي.

الخريطة تحت متحققة بـoEmbed: العنوان على القناة (الكود الصح) وفيه نفس الكود،
ولغة العنوان نفس لغة الصفحة.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]

# صفحة -> (معرّف يوتيوب، عنوان الفيديو على القناة)
YT = {
    'articles/eseven-store.html': ('6uXqmto0UGU', 'كود خصم ايسيفن استور السعودية ٢٠٢٧ | ١٢٪ على الأحذية الرياضية | CM6X'),
    'articles/laafii.html': ('RBldyiXY3ak', 'خشم ١٥٪ على لايفي بكود cm6o | أزياء ومجوهرات | السعودية ٢٠٢٧'),
    'articles/sculora.html': ('I4xeL1tmibI', 'كود خصم سكولورا السعودية ٢٠٢٧ | ١٠٪ على المشدات النسائية | CM61'),
    'articles/namshi.html': ('etLcwuydc4E', 'كود خصم نمشي السعودية والإمارات ٢٠٢٧ | كاش باك ٥٪ | nms330'),
}

VIDEO_BLOCK = re.compile(r'<video\b[^>]*>.*?</video>', re.S)
WRAP_OPEN = re.compile(r'<div class="([^"]*\bvwrap\b[^"]*)"')


def convert(html, vid, title):
    m = VIDEO_BLOCK.search(html)
    if not m:
        return html, False
    block = m.group(0)
    poster = re.search(r'poster="([^"]+)"', block)
    if not poster:
        return html, False
    img = ('<img class="vposter" src="%s" alt="%s" loading="lazy" decoding="async" width="1080" height="1920">'
           % (poster.group(1), title.replace('"', '&quot;')))
    html = html[:m.start()] + img + html[m.end():]
    # الغلاف بياخد معرّف يوتيوب عشان الضغط يحمّل الـiframe
    w = WRAP_OPEN.search(html)
    if w and 'data-yt=' not in w.group(0):
        html = (html[:w.start()] + '<div class="%s" data-yt="%s" data-yt-title="%s"'
                % (w.group(1), vid, title.replace('"', '&quot;')) + html[w.end():])
    return html, True


def fix_jsonld(html, vid):
    def sub(m):
        try:
            d = json.loads(m.group(1))
        except Exception:
            return m.group(0)
        nodes = d.get('@graph', [d])
        hit = False
        for x in nodes:
            if isinstance(x, dict) and x.get('@type') == 'VideoObject':
                x['embedUrl'] = 'https://www.youtube-nocookie.com/embed/%s' % vid
                x['contentUrl'] = 'https://www.youtube.com/watch?v=%s' % vid
                x['thumbnailUrl'] = ['https://i.ytimg.com/vi/%s/maxresdefault.jpg' % vid]
                hit = True
        if not hit:
            return m.group(0)
        return '<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False)

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', sub, html, flags=re.S)


def main():
    done = 0
    for rel, (vid, title) in YT.items():
        p = ROOT / rel
        if not p.exists():
            print('missing', rel)
            continue
        s = p.read_text(encoding='utf-8')
        if 'data-yt="%s"' % vid in s:
            continue
        s2, ok = convert(s, vid, title)
        if not ok:
            print('no video block', rel)
            continue
        s2 = fix_jsonld(s2, vid)
        p.write_text(s2, encoding='utf-8')
        done += 1
        print('converted', rel, vid)
    print('video_embed: %d صفحة اتحوّلت ليوتيوب' % done)


if __name__ == '__main__':
    main()
