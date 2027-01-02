#!/usr/bin/env bash
# يبني نسخة noindex من الموقع على فرع gh-pages.
# السبب: kouponat.github.io بيخدم نفس الملفات، فبيبقى محتوى مكرر للدومين الأساسي.
# النسخة دي بتشيل canonical وتضيف noindex,follow + robots.txt بـDisallow: /.
# الدفع fast-forward فوق فرع gh-pages الموجود (مفيش force-push).
set -euo pipefail
cd "$(dirname "$0")/.."
REPO="$PWD"
SRC="$(mktemp -d)"
PUB="$(mktemp -d)"
trap 'rm -rf "$SRC" "$PUB"' EXIT

git archive HEAD | tar -x -C "$SRC"

python3 - "$SRC" <<'PYXZ'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
BASE = 'https://kouponat.pages.dev'
n = 0
for p in sorted(root.rglob('*.html')):
    rel = p.relative_to(root).as_posix()
    if rel.endswith('index.html'):
        path = '/' + rel[:-len('index.html')]
    elif rel.endswith('.html'):
        path = '/' + rel[:-len('.html')]
    else:
        path = '/' + rel
    if path == '/index.html':
        path = '/'
    url = BASE + path
    stub = (
        '<!doctype html>\n<html><head><meta charset="utf-8">\n'
        '<meta name="robots" content="noindex,follow">\n'
        '<link rel="canonical" href="' + url + '">\n'
        '<meta http-equiv="refresh" content="0; url=' + url + '">\n'
        '<script>location.replace(' + repr(url) + ');</script>\n'
        '<title>Redirecting</title>\n</head><body><p>This page moved to '
        '<a href="' + url + '">' + url + '</a>.</p></body></html>\n'
    )
    p.write_text(stub, encoding='utf-8')
    n += 1
print('gh-pages: redirect stub on %d pages' % n)
PYXZ

printf 'User-agent: *\nDisallow: /\n' > "$SRC/robots.txt"
: > "$SRC/.nojekyll"
# المرآة noindex بالكامل، فسايتمابها ملوش لازمة وبيبقى قديم — بيتشال
rm -f "$SRC"/sitemap*.xml

export GIT_SSH_COMMAND="ssh -i $HOME/.ssh/kouponat-deploy -o IdentitiesOnly=yes -o StrictHostKeyChecking=no"
cd "$PUB"
git init -q
git remote add origin "$(git -C "$REPO" remote get-url origin)"
if git fetch -q origin gh-pages 2>/dev/null; then
  git checkout -q -b gh-pages FETCH_HEAD
  # بنشيل كل حاجة ما عدا .git، وبعدها ننسخ البيلد الجديد
  find . -mindepth 1 -maxdepth 1 ! -name .git -exec rm -rf {} +
else
  git checkout -q -b gh-pages
fi
cp -a "$SRC"/. "$PUB"/
git -c user.email="deploy@kouponat.pages.dev" -c user.name="kouponat deploy" add -A .
git -c user.email="deploy@kouponat.pages.dev" -c user.name="kouponat deploy" commit -qm "gh-pages: نسخة noindex لـkouponat.github.io" || true
git push origin gh-pages
echo "gh-pages pushed"
