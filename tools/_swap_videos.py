# -*- coding: utf-8 -*-
"""استبدال الفيديوهات المستضافة بإيمبد يوتيوب (قرار main ٢٨ ديسمبر) + شيل الفيديوين الجداد."""
import json
import re

# ١) شيل الفيديو المستضاف من مقالي ممزورلد وناتفيتا (عربي وإنجليزي)
for path in ['articles/mumzworld-exclusions.html', 'en/articles/mumzworld-exclusions.html',
             'articles/natvita-discounted-items.html', 'en/articles/natvita-discounted-items.html']:
    s = open(path, encoding='utf-8').read()
    new = re.sub(r'<div class="vid-block"><div class="vid-frame v-tall"><video.*?</video></div><p class="vid-cap">[^<]*</p></div>\n', '', s, flags=re.S)
    assert new != s, path
    open(path, 'w', encoding='utf-8').write(new)
    print('removed hosted video:', path)

# ٢) الصفحات الإنجليزية اللي فيها mp4: بدّلها بإيمبد يوتيوب من الصفحة العربية لو موجود
pairs = ['agoda', 'airalo', 'amazon-ae', 'dar-al-maratib', 'eyewa', 'flat-foot', 'qasralawani']
report = {'replaced': [], 'removed': []}
for store in pairs:
    en_path = 'en/%s.html' % store
    ar_path = '%s.html' % store
    en = open(en_path, encoding='utf-8').read()
    if '<video' not in en:
        continue
    ar = open(ar_path, encoding='utf-8').read() if __import__('os').path.exists(ar_path) else ''
    m = re.search(r'<iframe[^>]*src="https://www\.youtube-nocookie\.com/embed/([A-Za-z0-9_-]{6,})"', ar)
    vid_node = None
    if m:
        for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', ar, re.S):
            try:
                doc = json.loads(blk)
            except Exception:
                continue
            for n in doc.get('@graph', []):
                if isinstance(n, dict) and n.get('@type') == 'VideoObject':
                    vid_node = n
    if not m:
        # مفيش فيلم على القناة: شيل البلاير
        en2 = re.sub(r'<div class="vid-block">.*?</div>\s*</div>\s*<p class="vid-cap">[^<]*</p></div>\n?', '', en, flags=re.S)
        if en2 == en:
            en2 = re.sub(r'<div class="vid-block">.*?</p></div>\n?', '', en, flags=re.S)
        open(en_path, 'w', encoding='utf-8').write(en2)
        report['removed'].append(store)
        continue
    yid = m.group(1)
    title_m = re.search(r'<iframe[^>]*title="([^"]*)"', ar)
    title = title_m.group(1) if title_m else store
    block = ('  <div class="vid-block"><div class="vid-frame"><iframe src="https://www.youtube-nocookie.com/embed/%s" '
             'title="%s" loading="lazy" referrerpolicy="strict-origin-when-cross-origin" '
             'allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen></iframe></div>'
             '<p class="vid-cap">Store film (Arabic)</p></div>\n') % (yid, title)
    en2 = re.sub(r'<div class="vid-block">.*?</p></div>\n?', block, en, flags=re.S, count=1)
    if vid_node and 'VideoObject' not in en2:
        node = json.dumps(vid_node, ensure_ascii=False, separators=(',', ':'))
        en2 = re.sub(r'(\}\]\s*</script>)', ',' + node + r'\1', en2, count=1)
    open(en_path, 'w', encoding='utf-8').write(en2)
    report['replaced'].append((store, yid))

print('replaced:', report['replaced'])
print('removed:', report['removed'])
