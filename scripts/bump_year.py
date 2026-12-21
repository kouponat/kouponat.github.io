#!/usr/bin/env python3
"""Add the build-year refresh to app.js and bump the app.js cache buster."""
import glob

s = open('app.js', encoding='utf-8').read()
add = """
  /* the year in the H1 and title is written at build time; refresh it if the calendar moved on */
  d.querySelectorAll('[data-year]').forEach(function(el){
    var y = arNum(String(new Date().getFullYear()));
    if(el.textContent.trim() !== y) el.textContent = y;
  });
"""
marker = "  /* days left on the offer (dates come from the store's own terms) */"
if 'data-year' not in s:
    assert marker in s
    s = s.replace(marker, add + "\n" + marker, 1)
    open('app.js', 'w', encoding='utf-8').write(s)
    print('app.js updated')

n = 0
for f in glob.glob('*.html') + glob.glob('articles/*.html'):
    t = open(f, encoding='utf-8').read()
    o = t
    t = t.replace('app.js?v=20261221h', 'app.js?v=20261221i')
    if t != o:
        open(f, 'w', encoding='utf-8').write(t)
        n += 1
print('bumped', n)
