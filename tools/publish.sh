#!/usr/bin/env bash
# Publish gate: nothing reaches main without passing the prepublish check.
#   tools/publish.sh "commit message"
set -euo pipefail
cd "$(dirname "$0")/.."

msg="${1:-update}"
export KOUPONAT_REPO="$PWD"

echo "== regenerate verified pages from the ledger"
python3 scripts/build/verified.py
python3 scripts/build/updates.py
python3 scripts/build/chrome.py
python3 scripts/build/code_links.py
python3 scripts/build/internal_links.py

echo "== prepublish check"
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
git add $files
git commit -q -m "$msg"
export GIT_SSH_COMMAND="ssh -i $HOME/.ssh/cq_deploy -o IdentitiesOnly=yes -o StrictHostKeyChecking=no"
git fetch -q origin
git rebase origin/main >/dev/null
git push -q origin HEAD:main
printf '%s\n' $files | grep -v -E '(^|/)404\.html$' | python3 /workspace/kouponat-internal/scripts/submit_indexnow.py || true

git log --oneline -1
