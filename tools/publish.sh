#!/usr/bin/env bash
# Publish gate: nothing reaches main without passing the prepublish check.
#   tools/publish.sh "commit message"
set -euo pipefail
cd "$(dirname "$0")/.."

msg="${1:-update}"
export KOUPONAT_REPO="$PWD"

echo "== regenerate verified pages from the ledger"
python3 scripts/build/verified.py
python3 scripts/build/search.py
python3 scripts/build/codes.py
# مصدر واحد للأكواد: الكود في offers*.json وhealth.json بيتحسب من codes-meta
python3 scripts/build/offers_sync.py
python3 scripts/build/umrah_pages.py
python3 scripts/build/umrah_hub.py
python3 scripts/build/chrome.py
python3 scripts/build/blocks.py
python3 scripts/build/updates.py
python3 scripts/build/code_links.py
python3 scripts/build/internal_links.py
# قسم المقالات في الرئيسية: يتولّد من صفحات المقالات نفسها، الأحدث الأول (مش قائمة بإيد)
python3 scripts/build/home_articles.py

echo "== claims gate (rules-registry بند ١٣)"
echo "   مفيش رقم ولا ادعاء يتبعت لمحمد قبل ما الوكيل المسؤول يتأكد منه بنفسه من المصدر."
echo "   تقرير وكيل تاني مش مصدر — دليل مبدئي بس. لو التأكد مش ممكن: قول إنه غير متأكد أو متقولوش."

echo "== language switch on every page (زر اللغة يوري اللغة اللي هتروحلها)"
python3 tools/add_lang_switch.py
python3 tools/fix_lang_switch.py

# خانة الفيلم: أي فيلم جديد اتحط له id في data/film-slots.json واتأكد إنه حي،
# الـembed بيتحط أوتوماتيك في نفس البناء (main، ٢ يناير ٢٠٢٧).
python3 tools/attach_films.py

python3 tools/add_subids.py

echo "== prepublish check"
# قاعدة ٤٠: أرقام غربية في العنوان/الوصف وx-default على الكنونيكال (main، ٢ يناير ٢٠٢٧)
python3 tools/fix_head_gate.py
python3 scripts/build/head_meta.py
python3 scripts/build/counts.py
# بوابة: أرقام /stats لازم تطابق كروت /all-stores (مصدر واحد: site_counts.py)
python3 scripts/build/site_counts.py > /dev/null || { echo 'FAIL: أرقام /stats مش مطابقة لكروت /all-stores'; exit 1; }
python3 scripts/build/csp.py
python3 scripts/build/fix_card_text.py
python3 scripts/build/code_spans.py
python3 tools/check_cta_links.py || true
python3 tools/guard_local.py
# بوابة التوثيق: أي ادعاء «متحقق في سلة» لازم كوده في verified.json، ورقم /stats يطابق الملف
python3 tools/check_verified_consistency.py
# قاعدة ٤٠: أي تاريخ تحقق في المتن لازم يطابق verified_on في codes.json
python3 tools/check_verify_dates.py || { echo "FAIL — تاريخ تحقق في المتن مش مطابق لـcodes.json (قاعدة ٤٠)"; exit 1; }
# بوابة اللينكات: offer_id · aff_sub · تعارض المتاجر · دومين الوجهة (main، ٢ يناير ٢٠٢٧)
python3 tools/check_link_tracking.py || { echo "FAIL — بوابة اللينكات: offer_id/aff_sub/تعارض متاجر/دومين وجهة"; exit 1; }
python3 tools/fix_head_gate.py
python3 tools/prepublish_check.py
echo "== check passed, publishing"
# المرآة (kouponat.github.io) تتبني مع كل نشر — ASOS اتساحت لأنها كانت منفصلة
if [ "${SKIP_MIRROR:-0}" != "1" ]; then bash tools/build_gh_pages.sh || echo "WARN: mirror build failed"; else echo "mirror: skipped (SKIP_MIRROR=1)"; fi

# الربط الداخلي: كروت الأقسام + خريطة /sitemap الكاملة (main، ٢ يناير ٢٠٢٧)
python3 tools/build_link_map.py
python3 scripts/build/ensure_footer.py || true
# سطر الدول في الفوتر: قائمة واحدة موحّدة على كل الصفحات
python3 tools/fix_footer_countries.py
python3 scripts/build/telegram_footer.py || true
python3 scripts/build/jsonld_dates.py || true
python3 /workspace/kouponat-internal/scripts/cachebust.py
# lastmod من بصمة المحتوى — بيتقاس آخر خطوة، بعد كل اللي بيكتب في الصفحات
python3 scripts/build/sitemap_lastmod.py
files=$(git status --porcelain | awk '{print $2}')
if [ -z "$files" ]; then echo "nothing to publish"; exit 0; fi
html=$(echo "$files" | grep '\.html$' || true)
if [ -n "$html" ]; then
  python3 /workspace/kouponat-internal/scripts/bump_dates.py --date "$(date +%F)" $html >/dev/null
fi
# تواريخ مفهومة بدل ISO (دفعة تدقيق ١ يناير ٢٠٢٧)
python3 tools/fix_iso_dates.py >/dev/null

rm -f .git/HEAD.lock
# الملفات المحذوفة بتتحط في الـindex لوحدها (git rm)؛ الـadd بيتخطاها
add_files=""
for f in $files; do [ -e "$f" ] && add_files="$add_files $f"; done
[ -n "$add_files" ] && git add -A -- $add_files

# ملفات بتتحدّث جوه التشغيل نفسه (حالة lastmod والخريطة) — تتضاف قبل الكوميت
for f in data/lastmod.json sitemap.xml sitemap-plain.xml; do [ -e "$f" ] && git add -- "$f"; done
# صفحات عدّلتها سكربتات ما بعد الكوميت (فوتر / تواريخ) — تتضاف بالاسم مش بـadd -A
late=$(git status --porcelain | awk '{print $2}' | grep -E '\.html$' || true)
[ -n "$late" ] && git add -- $late
git commit -q -m "$msg"
# السجل والخريطة بيتولّدوا بعد الكوميت عشان يسجّلوا الكوميت نفسه، وبعدها amend
# (لسه مش مدفوع، فمفيش rewrite على origin).
python3 scripts/build/chrome.py
python3 scripts/build/blocks.py
python3 scripts/build/updates.py
# updates.py بيعيد بناء جدول التحديثات من الصفر، فبيرمي تنسيق الأكواد اللي
# code_spans.py حاططه قبل الكوميت — والنتيجة إن الصفحات دي بتتغيّر في كل بيلد
# وlastmod بتاعها بيتبمب من غير أي تغيير حقيقي. بنعيد التنسيق بعد التوليد.
python3 scripts/build/code_spans.py
# تواريخ مفهومة تاني — blocks/updates بيعيدوا بناء الـchangelog بتواريخ ISO
python3 tools/fix_iso_dates.py >/dev/null
python3 scripts/build/ensure_footer.py || true
# سطر الدول في الفوتر: قائمة واحدة موحّدة على كل الصفحات
python3 tools/fix_footer_countries.py
python3 scripts/build/telegram_footer.py || true
python3 /workspace/kouponat-internal/scripts/cachebust.py
python3 scripts/build/sitemap_lastmod.py
if [ -n "$(git status --porcelain)" ]; then
  git add -- $(git status --porcelain | awk '{print $2}')
  git commit -q --amend --no-edit
fi
export GIT_SSH_COMMAND="ssh -i $HOME/.ssh/kouponat-deploy -o IdentitiesOnly=yes -o StrictHostKeyChecking=no"
git fetch -q origin
git rebase origin/main >/dev/null
git push -q origin HEAD:main
printf '%s\n' $files | grep -v -E '(^|/)404\.html$' | python3 /workspace/kouponat-internal/scripts/submit_indexnow.py || true

git log --oneline -1
