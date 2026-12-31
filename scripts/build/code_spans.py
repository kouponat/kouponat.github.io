#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""يلفّ أي كود خصم مذكور في نص الصفحة في <code class="c"> عشان يتعرض بخط
الكود (KouponMono) اللي الصفر فيه منقوط، فالعميل ما يخلطش بين O و0.

بيشتغل على النص بس: مش بيمس أي وسم، ولا سكربت، ولا ستايل، ولا <code> موجود.
آمن يتشغّل كل مرة: اللي ملفوف بيتخطى.
"""
import io
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
DATA = ROOT / 'data'
SKIP_TAGS = {'script', 'style', 'code', 'pre', 'textarea', 'title', 'option'}

# أكواد مذكورة على الموقع لكن مش في data/ (زي كود اتشال واتكتب إنه اتشال)
EXTRA = {'34MN8'}


def load_codes():
    codes = set(EXTRA)
    for name, key in (('codes.json', 'code'), ('codes-meta.json', 'code')):
        p = DATA / name
        if not p.exists():
            continue
        raw = json.loads(p.read_text(encoding='utf-8'))
        stack = [raw]
        while stack:
            item = stack.pop()
            if isinstance(item, dict):
                for k, v in item.items():
                    if isinstance(v, str) and re.fullmatch(r'[A-Z0-9]{3,12}', v) and re.search(r'\d', v) and re.search(r'[A-Z]', v):
                        codes.add(v)
                    else:
                        stack.append(v)
            elif isinstance(item, list):
                stack.extend(item)
    return sorted(codes, key=len, reverse=True)


CODE_RE = None


def wrap_text(text, codes):
    if not text.strip():
        return text
    out = text
    for c in codes:
        out = re.sub(r'(?<![A-Za-z0-9])' + re.escape(c) + r'(?![A-Za-z0-9])',
                     '<code class="c">%s</code>' % c, out)
    return out


def process(html, codes):
    parts = re.split(r'(<[^>]+>)', html)
    out = []
    skip_depth = 0
    last_open = ''
    for part in parts:
        if part.startswith('<') and part.endswith('>'):
            m = re.match(r'<\s*/?\s*([a-zA-Z0-9]+)', part)
            tag = m.group(1).lower() if m else ''
            closing = part.startswith('</')
            if tag in SKIP_TAGS:
                skip_depth += -1 if closing else 1
                skip_depth = max(skip_depth, 0)
            if not closing:
                last_open = part
            out.append(part)
            continue
        if skip_depth:
            out.append(part)
            continue
        if re.search(r'class="[^"]*\bcode\b', last_open or ''):
            out.append(part)
            continue
        out.append(wrap_text(part, codes))
    return ''.join(out)


def main():
    codes = load_codes()
    changed = 0
    total = 0
    for p in sorted(ROOT.rglob('*.html')):
        rel = p.relative_to(ROOT)
        if any(x in rel.parts for x in ('.git', 'node_modules', 'fonts')):
            continue
        src = p.read_text(encoding='utf-8')
        new = process(src, codes)
        if new != src:
            n = new.count('<code class="c">') - src.count('<code class="c">')
            total += n
            changed += 1
            p.write_text(new, encoding='utf-8')
    print('code_spans: %d ملف اتغيّر، %d كود اتلف' % (changed, total))


if __name__ == '__main__':
    main()
