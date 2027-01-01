#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ميتا ثابتة في <head> كل صفحة (توثيق بينترست).

آمن يتكرر: لو الميتا موجودة مش بيضيفها تاني.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
TAG = '<meta name="p:domain_verify" content="507b8375b5ef32ca969ba5cab3e56ed7">'


def main():
    added = skipped = 0
    for p in sorted(ROOT.rglob('*.html')):
        if any(x in p.relative_to(ROOT).parts for x in ('.git', 'node_modules', 'fonts')):
            continue
        s = p.read_text(encoding='utf-8')
        if 'p:domain_verify' in s:
            skipped += 1
            continue
        m = re.search(r'<meta charset[^>]*>', s)
        if m:
            s = s[:m.end()] + '\n' + TAG + s[m.end():]
        elif '<head>' in s:
            s = s.replace('<head>', '<head>\n' + TAG, 1)
        else:
            continue
        p.write_text(s, encoding='utf-8')
        added += 1
    print('head_meta: أضيف %d صفحة، موجودة قبل كده %d' % (added, skipped))


if __name__ == '__main__':
    main()
