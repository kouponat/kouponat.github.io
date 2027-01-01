#!/usr/bin/env bash
# يبني نسخة noindex من الموقع على فرع gh-pages.
# السبب: kouponat.github.io بيخدم نفس الملفات، فبيبقى محتوى مكرر للدومين الأساسي.
# النسخة دي بتشيل canonical وتضيف noindex,follow + robots.txt بـDisallow: /.
# بعد ما الفرع يتبوش، لازم إعدادات الريبو تتحول لـPages from branch: gh-pages (مرة واحدة).
set -euo pipefail
cd "$(dirname "$0")/.."
REPO="$PWD"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT

git archive HEAD | tar -x -C "$TMP"

python3 - "$TMP" <<'PY'
import pathlib, re, sys
root = pathlib.Path(sys.argv[1])
n = 0
for p in root.rglob('*.html'):
    s = p.read_text(encoding='utf-8')
    if 'name="robots"' in s:
        s = re.sub(r'<meta name="robots"[^>]*>', '<meta name="robots" content="noindex,follow">', s, count=1)
    elif '<head>' in s:
        s = s.replace('<head>', '<head>\n<meta name="robots" content="noindex,follow">', 1)
    else:
        continue
    p.write_text(s, encoding='utf-8')
    n += 1
print('gh-pages: noindex on %d pages' % n)
PY

printf 'User-agent: *\nDisallow: /\n' > "$TMP/robots.txt"
: > "$TMP/.nojekyll"

cd "$TMP"
git init -q
git remote add origin "$(git -C "$REPO" remote get-url origin)"
git checkout -q -b gh-pages
git -c user.email="deploy@kouponat.pages.dev" -c user.name="kouponat deploy" add -A .
git -c user.email="deploy@kouponat.pages.dev" -c user.name="kouponat deploy" commit -qm "gh-pages: نسخة noindex لـkouponat.github.io"
GIT_SSH_COMMAND="ssh -i $HOME/.ssh/kouponat-deploy -o IdentitiesOnly=yes -o StrictHostKeyChecking=no" \
  git push --force origin gh-pages
echo "gh-pages pushed"
