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


O_NOTE_AR = {
    'O': 'فيه <code class="c">o</code> حرف مش <code class="c">0</code> صفر',
    '0': 'فيه <code class="c">0</code> صفر مش <code class="c">o</code> حرف',
    'both': 'فيه <code class="c">o</code> حرف و<code class="c">0</code> صفر',
}
O_NOTE_EN = {
    'O': 'has the letter <code class="c">o</code>, not a <code class="c">0</code>',
    '0': 'has a <code class="c">0</code> zero, not the letter <code class="c">o</code>',
    'both': 'has the letter <code class="c">o</code> and a <code class="c">0</code>',
}


def o_note(code, lang):
    has_o = 'O' in code.upper().replace('0', '')
    has_z = '0' in code
    if not (has_o or has_z):
        return ''
    kind = 'both' if (has_o and has_z) else ('O' if has_o else '0')
    return '<small class="cnote">%s</small>' % (O_NOTE_AR if lang == 'ar' else O_NOTE_EN)[kind]


def process(html, codes, lang='ar'):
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
    res = ''.join(out)
    # تنبيهات قديمة في نص الصفحة تتشال وتتعاد (اللي جنب كارت الكود أو جوه خلية جدول بتفضل)
    keep = []
    def _stash(m):
        keep.append(m.group(0))
        return '\x00CNOTE%d\x00' % (len(keep) - 1)
    res = re.sub(r'<div class="coupon-code">[^<]*</div><small class="cnote">.*?</small>', _stash, res, flags=re.S)
    res = re.sub(r'(?<!</b>)<small class="cnote">.*?</small>', '', res, flags=re.S)
    for i, k in enumerate(keep):
        res = res.replace('\x00CNOTE%d\x00' % i, k)
    if 'class="cnote"' not in res:
        # أول كود ظاهر على الصفحة فيه o أو 0 — يتكتب جنبه التنبيه مرة واحدة
        for m in re.finditer(r'<code class="c">([^<]+)</code>', res):
            if len(m.group(1)) < 3:
                continue
            pre = res[:m.start()]
            if max(pre.rfind('<h1'), pre.rfind('<h2'), pre.rfind('<h3')) > max(pre.rfind('</h1>'), pre.rfind('</h2>'), pre.rfind('</h3>')):
                continue
            n = o_note(m.group(1), lang)
            if n:
                res = res[:m.end()] + n + res[m.end():]
                break
    return res


def main():
    codes = load_codes()
    changed = 0
    total = 0
    for p in sorted(ROOT.rglob('*.html')):
        rel = p.relative_to(ROOT)
        if any(x in rel.parts for x in ('.git', 'node_modules', 'fonts')):
            continue
        src = p.read_text(encoding='utf-8')
        lang = 'en' if rel.parts and rel.parts[0] == 'en' else 'ar'
        new = process(src, codes, lang)
        if new != src:
            n = new.count('<code class="c">') - src.count('<code class="c">')
            total += n
            changed += 1
            p.write_text(new, encoding='utf-8')
    print('code_spans: %d ملف اتغيّر، %d كود اتلف' % (changed, total))


if __name__ == '__main__':
    main()
