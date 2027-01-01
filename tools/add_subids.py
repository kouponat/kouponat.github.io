#!/usr/bin/env python3
"""يضمن إن كل لينك DCM (go.urtrackinglink.com) على الموقع شايل aff_sub=site.

بيتطبّق بعد كل المولّدات وقبل البوابة، عشان الصفحات المولّدة ترجع تتصلّح.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
ATTRS = re.compile(r'((?:href|data-open|data-url)=")([^"]*go\.urtrackinglink\.com[^"]*)(")')
VALUE = 'aff_sub=site'


def fix(m):
    head, url, tail = m.group(1), m.group(2), m.group(3)
    if VALUE in url:
        return m.group(0)
    sep = '&amp;' if '&amp;' in url else '&'
    return head + url + sep + VALUE + tail


changed = 0
total = 0
for path in sorted(ROOT.rglob('*.html')):
    if '.git' in path.parts:
        continue
    text = path.read_text(encoding='utf-8', errors='replace')
    new, n = ATTRS.subn(fix, text)
    total += n
    if new != text:
        path.write_text(new, encoding='utf-8')
        changed += 1

print(f'add_subids: {total} DCM links across {changed} changed files')
