#!/usr/bin/env bash
# Deploy batch: push everything staged today in one go, so the live site changes
# once a day instead of on every commit (Google delays crawling sites that churn).
#
#   tools/deploy.sh            push + ping IndexNow + refresh the sitemap
#
# Urgent fixes still go through tools/publish.sh, which pushes immediately.
set -euo pipefail
cd "$(dirname "$0")/.."
export KOUPONAT_REPO="$PWD"

export GIT_SSH_COMMAND="ssh -i $HOME/.ssh/kouponat-deploy -o IdentitiesOnly=yes -o StrictHostKeyChecking=no"

git fetch -q origin
ahead=$(git rev-list --count origin/main..HEAD)
if [ "$ahead" = "0" ]; then
  echo "nothing staged — live site already up to date"
  exit 0
fi

changed=$(git diff --name-only origin/main..HEAD)

echo "== refresh sitemap lastmod for the whole batch (بصمة المحتوى، مش تاريخ البيلد)"
# build_sitemap.py القديم كان بيحسب lastmod من تاريخ آخر كوميت لكل صفحة، وكل
# كوميت بيلد بيلمس كل الصفحات فكان بيرجّع النهاردة للكل. بقى sitemap_lastmod.py
# هو المصدر الوحيد: بصمة sha256 على المحتوى في data/lastmod.json.
python3 scripts/build/home_articles.py
python3 scripts/build/store_article_cta.py
python3 scripts/build/sitemap_priority.py
python3 scripts/build/article_related.py
python3 scripts/build/head_meta.py
python3 scripts/build/counts.py
python3 scripts/build/csp.py
python3 scripts/build/fix_card_text.py
python3 scripts/build/code_spans.py
python3 scripts/build/articles_index.py
python3 scripts/build/sitemap_plain.py
python3 scripts/build/sitemap_lastmod.py
if ! git diff --quiet data/lastmod.json sitemap-plain.xml; then
  git add data/lastmod.json sitemap-plain.xml
fi
if ! git diff --quiet sitemap.xml; then
  git add sitemap.xml
  git commit -q -m "خريطة الموقع: تحديث lastmod مع دفعة النشر"
  changed="$changed"$'\n'"sitemap.xml"
fi

echo "== rebuild once more so every page carries the same batch state"
python3 scripts/build/verified.py
python3 scripts/build/search.py
python3 scripts/build/codes.py
python3 scripts/build/blocks.py
python3 scripts/build/updates.py
python3 scripts/build/umrah_pages.py
python3 scripts/build/umrah_hub.py
python3 scripts/build/chrome.py
python3 scripts/build/code_links.py
# ٢٩ ديسمبر ٢٠٢٦ — سطر الملخص وشارات العروض (من data/codes.json)
python3 scripts/build/badges.py
# ٢٩ ديسمبر ٢٠٢٦ — فحص صحة المتاجر في الدفعة نفسها. الـGitHub Action
# (health.yml) اتعمل ٢٨ ديسمبر ولسه ماتشغّلش ولا مرة، فالصفحة كانت بتفضل
# على نتيجة قديمة. الفحص هنا مضمون إنه بيحصل، و|| true عشان فشل الشبكة
# ما يوقفش النشر.
python3 scripts/health.py || true
python3 scripts/build/internal_links.py
python3 /workspace/kouponat-internal/scripts/cachebust.py

if ! git diff --quiet; then
  git add -A
  git commit -q -m "دفعة النشر: إعادة بناء الصفحات"
  changed="$changed"$'\n'"$(git diff --name-only HEAD~1..HEAD)"
fi

python3 scripts/build/sitemap_lastmod.py || true
python3 scripts/build/ensure_footer.py || true
python3 scripts/build/jsonld_dates.py || true

echo "== prepublish check"
python3 tools/guard_local.py
python3 tools/prepublish_check.py

echo "== push"
git rebase origin/main >/dev/null
git push -q origin HEAD:main

printf '%s\n' $changed | grep -v -E '(^|/)404\.html$' | python3 /workspace/kouponat-internal/scripts/submit_indexnow.py || true

git log --oneline -1
echo "deployed $ahead commit(s)"

echo "== gh-pages (نسخة noindex لـkouponat.github.io)"
bash tools/build_gh_pages.sh || echo "gh-pages: اتخطى (مش بلوكر للنشر)"
