#!/usr/bin/env bash
# Stage gate: same checks as publish.sh, but the commit stays local.
#   tools/stage.sh "commit message"
# Nothing reaches the live site until tools/deploy.sh runs (once a day), so
# Google does not see the site change dozens of times a day.
# Urgent fixes (a live error, a wrong code) still go through publish.sh, which
# pushes immediately.
set -euo pipefail
cd "$(dirname "$0")/.."

msg="${1:-update}"
export KOUPONAT_REPO="$PWD"

echo "== regenerate verified pages from the ledger"
python3 scripts/build/verified.py
python3 scripts/build/search.py
python3 scripts/build/codes.py
python3 scripts/build/blocks.py
python3 scripts/build/updates.py
python3 scripts/build/umrah_pages.py
python3 scripts/build/umrah_hub.py
python3 scripts/build/chrome.py
python3 scripts/build/code_links.py
python3 scripts/build/internal_links.py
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

echo "== claims gate (rules-registry بند ١٣)"
echo "   مفيش رقم ولا ادعاء يتبعت لمحمد قبل ما الوكيل المسؤول يتأكد منه بنفسه من المصدر."
echo "   تقرير وكيل تاني مش مصدر — دليل مبدئي بس. لو التأكد مش ممكن: قول إنه غير متأكد أو متقولوش."

echo "== prepublish check"
python3 tools/guard_local.py
python3 tools/prepublish_check.py
echo "== check passed, publishing"

python3 /workspace/kouponat-internal/scripts/cachebust.py
files=$(git status --porcelain | awk '{print $2}')
if [ -z "$files" ]; then echo "nothing to publish"; exit 0; fi
html=$(echo "$files" | grep '\.html$' || true)
if [ -n "$html" ]; then
  python3 /workspace/kouponat-internal/scripts/bump_dates.py --date "$(date +%F)" $html >/dev/null
fi
rm -f .git/HEAD.lock
# الملفات المحذوفة بتتحط في الـindex لوحدها (git rm)؛ الـadd بيتخطاها
add_files=""
for f in $files; do [ -e "$f" ] && add_files="$add_files $f"; done
[ -n "$add_files" ] && git add -A -- $add_files
git commit -q -m "$msg"

git log --oneline -1
echo "staged locally — the live site updates on the next tools/deploy.sh run"
