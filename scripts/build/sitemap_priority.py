"""Articles outrank code pages in sitemap.xml (main, 28 Dec 2026).

Articles get priority 0.9, store (code) pages 0.8. lastmod is left alone: it comes
from build_sitemap.py, which reads each page's real last commit.
"""
import os
import re

ROOT = '/workspace/kv7'
ART = '0.9'
STORE = '0.8'


def main():
    path = ROOT + '/sitemap.xml'
    s = open(path, encoding='utf-8').read()
    changed = 0

    def fix(m):
        nonlocal changed
        block = m.group(0)
        loc = re.search(r'<loc>([^<]+)</loc>', block).group(1)
        rel = loc.replace('https://kouponat.pages.dev/', '').strip('/')
        if '/articles/' in loc:
            want = ART
        elif rel and '/' not in rel and os.path.exists(ROOT + '/' + rel + '.html') \
                and 'phero-store' in open(ROOT + '/' + rel + '.html', encoding='utf-8').read():
            want = STORE
        else:
            return block
        cur = re.search(r'<priority>([^<]+)</priority>', block)
        if cur and cur.group(1) == want:
            return block
        if cur:
            block = block.replace('<priority>%s</priority>' % cur.group(1), '<priority>%s</priority>' % want)
        else:
            block = block.replace('</url>', '<priority>%s</priority></url>' % want)
        changed += 1
        return block

    s2 = re.sub(r'<url>.*?</url>', fix, s, flags=re.S)
    if s2 != s:
        open(path, 'w', encoding='utf-8').write(s2)
    print('sitemap priorities updated:', changed)


if __name__ == '__main__':
    main()
