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

python3 - "$SRC" <<'PY'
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
