#!/usr/bin/env python3
"""يحوّل الأرقام اللاتينية لأرقام هندية في الصفحات العربية.

(دفعة تدقيق ١ يناير ٢٠٢٧.) مش بيلمس: الأكواد جوه <code>، ولا الأرقام الملزوقة
بحروف إنجليزي (CM6AO · SD-1004)، ولا الـattributes، ولا السكربتات.
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')
PROTECT = re.compile(r'(<script\b.*?</script>|<style\b.*?</style>|<code\b.*?</code>|<[^>]*>)', re.S | re.I)
# رقم مستقل: مش ملزوق بحرف لاتيني قبل أو بعد
NUM = re.compile(r'(?<![A-Za-z0-9٠-٩])(\d+(?:[.,]\d+)*)(?![A-Za-z0-9٠-٩])')


def conv(text):
    text = NUM.sub(lambda m: m.group(1).translate(AR), text)
    # النسبة المئوية في العربي: ٪ مش %
    return re.sub(r'(?<=[٠-٩])\s?%', '٪', text)


changed = 0
for base, dirs, names in os.walk(ROOT):
    if '/.git' in base or 'node_modules' in base:
        continue
    for n in names:
        if not n.endswith('.html'):
            continue
        full = os.path.join(base, n)
        rel = os.path.relpath(full, ROOT).replace(os.sep, '/')
        if rel.startswith('en/'):
            continue
        s = open(full, encoding='utf-8').read()
        parts = PROTECT.split(s)
        out = []
        for i, part in enumerate(parts):
            out.append(part if i % 2 == 1 else conv(part))
        new = ''.join(out)
        if new != s:
            open(full, 'w', encoding='utf-8').write(new)
            changed += 1
print('latin digits converted in %d arabic pages' % changed)
