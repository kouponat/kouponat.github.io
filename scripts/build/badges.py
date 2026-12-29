import io, json, os, re, datetime

ROOT = '/workspace/kv6'
SITE = 'https://kouponat.pages.dev'
TODAY = datetime.date(2026, 12, 29)
AR2 = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
TOAR = str.maketrans('0123456789', '٠١٢٣٤٥٦٧٨٩')


def norm(v):
    return (v or '').translate(AR2)

codes = json.load(io.open(os.path.join(ROOT, 'data/codes.json'), encoding='utf-8'))
meta = json.load(io.open(os.path.join(ROOT, 'data/codes-meta.json'), encoding='utf-8'))
by_slug = {s['slug']: s['rows'] for s in codes}
meta_by = {}
for r in meta.get('codes', []):
    meta_by[(r.get('slug'), r.get('code'))] = r

AR_TXT = {'sum': 'عرض موثّق', 'upd': 'آخر تحديث', 'new': 'جديد', 'best': 'الأقوى', 'soon': 'آخر فرصة'}
EN_TXT = {'sum': 'verified offers', 'upd': 'last updated', 'new': 'New', 'best': 'Strongest', 'soon': 'Last chance'}

changed = 0
for slug, rows in by_slug.items():
    if not rows:
        continue
    for lang in ('ar', 'en'):
        path = os.path.join(ROOT, (slug + '.html') if lang == 'ar' else ('en/' + slug + '.html'))
        if not os.path.exists(path):
            continue
        s = io.open(path, encoding='utf-8').read()
        T = AR_TXT if lang == 'ar' else EN_TXT
        # آخر تحقق = أحدث verified_on
        dates = [norm(r.get('verified_on')) for r in rows if r.get('verified_on')]
        last = max(dates) if dates else None
        n = len(rows)
        # شارات
        best_code = None
        if n >= 2:
            best = max(rows, key=lambda r: (meta_by.get((slug, r.get('code')), {}).get('cap') or 0))
            best_code = best.get('code')
        badges = {}
        for r in rows:
            code = r.get('code')
            tags = []
            v = norm(r.get('verified_on'))
            if v:
                try:
                    if (TODAY - datetime.date.fromisoformat(v)).days <= 7:
                        tags.append(('new', T['new']))
                except ValueError:
                    pass
            if best_code and code == best_code:
                tags.append(('best', T['best']))
            exp = norm(meta_by.get((slug, code), {}).get('expires'))
            if exp:
                try:
                    if 0 <= (datetime.date.fromisoformat(exp) - TODAY).days <= 7:
                        tags.append(('soon', T['soon']))
                except ValueError:
                    pass
            if tags:
                badges[code] = tags
        # ١) سطر الملخص تحت H1
        s = re.sub(r'\n?<p class="store-sum">.*?</p>', '', s, count=1, flags=re.S)
        if last:
            d = last.split('-')
            when = ('%s %s %s' % (int(d[2]), ['يناير','فبراير','مارس','أبريل','مايو','يونيو','يوليو','أغسطس','سبتمبر','أكتوبر','نوفمبر','ديسمبر'][int(d[1])-1], d[0])) if lang == 'ar' else last
            if lang == 'ar':
                when = when.translate(TOAR)
                num = str(n).translate(TOAR)
            else:
                num = str(n)
            summ = '<p class="store-sum">%s %s · %s %s</p>' % (num, T['sum'], T['upd'], when)
            m = re.search(r'</h1>', s)
            if m:
                s = s[:m.end()] + '\n  ' + summ + s[m.end():]
        # ٢) الشارات جوه كارت الكود
        s = re.sub(r'<span class="st-tag[^"]*">[^<]*</span>', '', s)
        for code, tags in badges.items():
            html = ''.join('<span class="st-tag st-%s">%s</span>' % (k, v) for k, v in tags)
            pat = re.compile(r'(<div class="coupon-code">' + re.escape(code) + r'</div><div class="cbar">)')
            s = pat.sub(lambda m2: m2.group(1) + html, s, count=1)
        io.open(path, 'w', encoding='utf-8').write(s)
        changed += 1
print('pages updated:', changed)
