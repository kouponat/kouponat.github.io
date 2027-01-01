#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""سياسة CSP واحدة لكل صفحات الموقع، من مكان واحد.

قرار main ٣١ ديسمبر ٢٠٢٦: قائمة البريد (MailerLite) لازم تشتغل — السكربتات
بتتحمّل من assets.mailerlite.com، الستايل والخطوط من assets.mlcdn.com،
والفورم بيتبعت لـassets.mailerlite.com. وGoogle reCAPTCHA بيتحمّل من google.com/gstatic.
مفيش 'unsafe-inline': السكربتات كلها ملفات من 'self' أو من المصادر دي.
"""
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]

POLICY = ("default-src 'self'; "
          "script-src 'self' https://gc.zgo.at https://emrldtp.cc https://assets.mailerlite.com https://www.google.com https://www.gstatic.com; "
          "style-src 'self' https://assets.mlcdn.com; "
          "img-src 'self' data: https://i.ytimg.com https://kouponat.goatcounter.com https://emrldtp.cc; "
          "connect-src 'self' https://kouponat.goatcounter.com https://emrldtp.cc https://assets.mailerlite.com; "
          "frame-src https://www.youtube-nocookie.com https://www.google.com; "
          "font-src 'self' https://assets.mlcdn.com; "
          "object-src 'none'; base-uri 'none'; "
          "form-action 'self' https://assets.mailerlite.com")

META = '<meta http-equiv="Content-Security-Policy" content="%s">' % POLICY


def main():
    changed = 0
    for p in sorted(ROOT.rglob('*.html')):
        rel = p.relative_to(ROOT)
        if any(x in rel.parts for x in ('.git', 'node_modules', 'fonts')):
            continue
        s = p.read_text(encoding='utf-8')
        if '<meta http-equiv="Content-Security-Policy"' not in s:
            continue
        new = re.sub(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">', META, s, count=1)
        if new != s:
            p.write_text(new, encoding='utf-8')
            changed += 1
    print('csp: %d صفحة اتحدّثت' % changed)


if __name__ == '__main__':
    main()
