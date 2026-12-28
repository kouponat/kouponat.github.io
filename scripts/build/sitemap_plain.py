#!/usr/bin/env python3
"""Keep sitemap-plain.xml in step with sitemap.xml.

Both files are declared in robots.txt, so a stale plain sitemap hides pages from
crawlers: on 28 December 2026 it was missing 46 article URLs that sitemap.xml
already listed. This regenerates it from sitemap.xml, same URLs, same lastmod,
no priority or changefreq.
"""
import pathlib
import re
import xml.etree.ElementTree as ET

ROOT = pathlib.Path(__file__).resolve().parents[2]
NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}


def main():
    src = ROOT / 'sitemap.xml'
    dst = ROOT / 'sitemap-plain.xml'
    tree = ET.parse(src)
    rows = []
    for url in tree.getroot().findall('s:url', NS):
        loc = url.find('s:loc', NS)
        mod = url.find('s:lastmod', NS)
        if loc is None:
            continue
        line = '  <url><loc>%s</loc>' % loc.text
        if mod is not None and mod.text:
            line += '<lastmod>%s</lastmod>' % mod.text
        line += '</url>'
        rows.append(line)
    out = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + '\n'.join(rows) + '\n</urlset>\n')
    old = dst.read_text(encoding='utf-8') if dst.exists() else ''
    if old != out:
        dst.write_text(out, encoding='utf-8')
        print('sitemap-plain.xml rebuilt: %d urls' % len(rows))
    else:
        print('sitemap-plain.xml already in step: %d urls' % len(rows))


if __name__ == '__main__':
    main()
