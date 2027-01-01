#!/usr/bin/env python3
"""Keep sitemap <lastmod> honest.

The sitemap builder stamps every URL with today's date on every deploy, so
Google sees the whole site "changed" daily and learns to ignore lastmod.
Here each page gets the date its *content* last changed:

  * data/lastmod.json stores {path: {hash, date}} for every page.
  * On each run the page's content hash (with build noise removed) is compared
    with the stored one. Only a real change bumps the date to today.
  * On the first run, or for a page with no state, the date is recovered from
    git: the oldest recent commit that already carries the current content.

Run after the sitemap is regenerated:  python3 scripts/build/sitemap_lastmod.py
"""
import hashlib
import json
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[2]
SM = ROOT / "sitemap.xml"
STATE = ROOT / "data" / "lastmod" / "state.json"
HOST = "kouponat.pages.dev"
BACKFILL_COMMITS = 25


def git(args):
    return subprocess.run(["git"] + args, cwd=str(ROOT), capture_output=True, text=True).stdout


def normalize(text):
    t = re.sub(r"\?v=[0-9a-f]+", "", text)
    t = re.sub(r"\d{4}-\d{2}-\d{2}", "DATE", t)
    t = re.sub(r"\s+", " ", t)
    return hashlib.sha1(t.encode("utf-8", "replace")).hexdigest()


def target_for(loc):
    path = loc.split(HOST, 1)[-1].split("?")[0].split("#")[0].strip("/")
    if not path:
        return ROOT / "index.html"
    for cand in (ROOT / (path + ".html"), ROOT / path, ROOT / (path + ".xml"),
                 ROOT / path / "index.html"):
        if cand.is_file():
            return cand
    return None


def git_dates():
    """{rel: 'YYYY-MM-DD'} لأحدث كوميت **غيّر محتوى** الملف فعلًا.

    كوميتات إعادة البناء (cachebust/lastmod/الخريطة) بتلمس كل الصفحات كل يوم
    من غير ما تغيّر محتواها، فلو حسبنا آخر كوميت لكل ملف كل الصفحات هتاخد
    تاريخ النهاردة — وده بالظبط اللي بيوقّف الفهرسة. عشان كده بنتخطى كوميتات
    البناء وبناخد أول كوميت حقيقي قبلها.
    """
    REBUILD = ('إعادة بناء الصفحات', 'خريطة الموقع', 'cachebust', 'دفعة النشر',
               'فحص صحة المتاجر', 'lastmod')
    out = git(["log", "-600", "--name-only", "--format=@@%cs %s"])
    dates = {}
    cur = None
    skip = False
    for line in out.splitlines():
        line = line.strip()
        if not line:
            continue
        if line.startswith("@@"):
            body = line[2:].strip()
            cur = body[:10]
            skip = any(k in body for k in REBUILD)
            continue
        if skip or not cur:
            continue
        if line not in dates:
            dates[line] = cur
    return dates


def dirty_paths():
    out = subprocess.run(["git", "status", "--porcelain"], cwd=str(ROOT),
                         capture_output=True, text=True).stdout
    dirty = set()
    for line in out.splitlines():
        if len(line) > 3:
            dirty.add(line[3:].strip().strip('"'))
    return dirty


def main():
    state = {}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            state = {}

    if not SM.exists():
        print("no sitemap.xml")
        return
    text = SM.read_text(encoding="utf-8")
    locs = re.findall(r"<loc>([^<]+)</loc>", text)
    today = subprocess.run(["date", "+%F"], capture_output=True, text=True).stdout.strip()

    git_dates_map = git_dates()
    dirty = dirty_paths()
    dates = {}
    new_state = {}
    bumped = kept = recovered = missing = 0
    for loc in locs:
        f = target_for(loc)
        if f is None:
            missing += 1
            continue
        rel = str(f.relative_to(ROOT))
        if rel in new_state:
            dates[loc] = new_state[rel]["date"]
            continue
        try:
            content = f.read_text(encoding="utf-8", errors="replace")
        except Exception:
            missing += 1
            continue
        h = normalize(content)
        prev = state.get(rel)
        if prev and prev.get("hash") == h:
            date = prev.get("date", today)
            kept += 1
        elif prev:
            date = today
            bumped += 1
        else:
            date = today if rel in dirty else (git_dates_map.get(rel) or today)
            recovered += 1
        new_state[rel] = {"hash": h, "date": date}
        dates[loc] = date

    def fix(match):
        block = match.group(0)
        loc = re.search(r"<loc>([^<]+)</loc>", block)
        if not loc or loc.group(1) not in dates:
            return block
        date = dates[loc.group(1)]
        if "<lastmod>" in block:
            return re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>%s</lastmod>" % date, block)
        return block.replace("</loc>", "</loc><lastmod>%s</lastmod>" % date, 1)

    new_text = re.sub(r"<url>.*?</url>", fix, text, flags=re.S)
    if new_text != text:
        SM.write_text(new_text, encoding="utf-8")

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(dict(sorted(new_state.items())), ensure_ascii=False, indent=1), encoding="utf-8")
    print("lastmod: %d recovered from git, %d unchanged, %d bumped to today, %d unmapped"
          % (recovered, kept, bumped, missing))


if __name__ == "__main__":
    main()
