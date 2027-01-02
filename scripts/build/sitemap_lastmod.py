#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""lastmod حقيقي لبصمة المحتوى — مصدر واحد للخريطتين.

كل صفحة ليها بصمة sha256 على محتواها بعد شيل الضوضاء اللي بتتغيّر في كل بيلد
(cache-bust `?v=...`، التواريخ الظاهرة، الأوقات، الـnonce). البصمة زي ما هي
يعني المحتوى ما اتغيّرش → lastmod القديم بيفضل. البصمة اتغيّرت أو الصفحة
جديدة → النهاردة. الصفحة اتشالت → بتتشال من الملف.

الملف: data/lastmod.json  ->  {"https://kouponat.pages.dev/x": {"hash": "...", "lastmod": "YYYY-MM-DDTHH:MM:SS+02:00"}}

الخريطتين (sitemap.xml وsitemap-plain.xml) بياخدوا lastmod من الملف ده،
مش من وقت البيلد.

التشغيل: python3 scripts/build/sitemap_lastmod.py
"""
import datetime
import hashlib
import json
import pathlib
import re
import subprocess
from zoneinfo import ZoneInfo

ROOT = pathlib.Path(__file__).resolve().parents[2]
SM = ROOT / "sitemap.xml"
SM_PLAIN = ROOT / "sitemap-plain.xml"
STATE = ROOT / "data" / "lastmod.json"
HOST = "https://kouponat.pages.dev"
GIT_SCAN_LIMIT = 60          # أقصى عدد كوميتات بنبصّ فيها للملف الواحد في البداية


def today():
    """وقت التغيير بالكامل — تاريخ + ساعة، عشان القيم ما تبقاش كلها متطابقة."""
    return datetime.datetime.now(ZoneInfo("Africa/Cairo")).isoformat(timespec="seconds")


CHROME = (
    (r"<!--\s*site-chrome:start\s*-->.*?<!--\s*site-chrome:end\s*-->", ""),
    (r"<!--\s*store-blocks:start\s*-->.*?<!--\s*store-blocks:end\s*-->", ""),
    (r"<footer\b.*?</footer>", ""),
)


def normalize(text):
    """محتوى الصفحة نفسها، من غير الهيدر/الفوتر وبلوكات المتاجر.

    تغيير في الفوتر أو الهيدر بيمس كل الصفحات — مش تغيير في محتوى الصفحة،
    فمش المفروض يزوّد lastmod بتاعها.
    """
    t = text
    for pat, rep in CHROME:
        t = re.sub(pat, rep, t, flags=re.S)
    # الهيد: العنوان والوصف بس — ترتيب الوسوم وإضافة سكربت أو analytics مش تغيير محتوى
    m = re.search(r"<head\b.*?</head>", t, flags=re.S)
    if m:
        title = re.search(r"<title>(.*?)</title>", m.group(0), flags=re.S)
        desc = re.search(r'<meta\s+name="description"\s+content="(.*?)"', m.group(0), flags=re.S)
        t = t[:m.start()] + "HEAD<%s|%s>" % ((title.group(1) if title else ""),
                                             (desc.group(1) if desc else "")) + t[m.end():]
    # أرقام عربية-هندية → ASCII، وإلا التواريخ والأوقات المكتوبة بالعربي
    # («٢ يناير ٢٠٢٧» · «باقي ٣٥٨ يوم») مش بتتطابق مع قواعد التنظيف تحت،
    # والبصمة بتتحرك كل بيلد من غير أي تغيير حقيقي في المحتوى.
    t = t.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
    t = re.sub(r"\?v=[0-9A-Za-z._-]+", "", t)                  # cache-bust
    t = re.sub(r'nonce="[^"]*"', "", t)                        # nonce
    t = re.sub(r"<!--[^>]*build[^>]*-->", "", t, flags=re.I)    # تعليقات البيلد
    t = re.sub(r"\d{4}-\d{2}-\d{2}T[\d:+.Z-]*", "STAMP", t)    # ISO datetime
    t = re.sub(r"\d{4}-\d{2}-\d{2}", "DATE", t)                # أي تاريخ ظاهر
    # تواريخ وأيام مكتوبة بالعربي: «٢ يناير ٢٠٢٧» · «١٢ ديسمبر ٢٠٢٦» · «باقي ٣٥٨ يوم»
    t = re.sub(r"\d{1,2}\s+(?:يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|سبتمبر|أكتوبر|نوفمبر|ديسمبر)\s+\d{4}", "DATE", t)
    t = re.sub(r"باقي\s+\d+\s+يوم", "DAYSLEFT", t)
    t = re.sub(r"\d{1,2}:\d{2}(:\d{2})?", "TIME", t)           # أي وقت ظاهر
    t = re.sub(r"\s+", " ", t)
    return hashlib.sha256(t.encode("utf-8", "replace")).hexdigest()


def target_for(url):
    path = url.split(HOST, 1)[-1].split("?")[0].split("#")[0].strip("/")
    if not path:
        return ROOT / "index.html"
    for cand in (ROOT / (path + ".html"), ROOT / path, ROOT / (path + ".xml"),
                 ROOT / path / "index.html"):
        if cand.is_file():
            return cand
    return None


def git(*args):
    return subprocess.run(["git", *args], cwd=str(ROOT), capture_output=True, text=True).stdout


REBUILD_MARKERS = ("إعادة بناء", "cache-bust", "خريطة الموقع", "lastmod",
                   "دفعة النشر", "فحص صحة", "subid", "الصفحات اللي بتتعدل بعد الكوميت")


def git_content_date(rel, current_hash):
    """تاريخ آخر كوميت غيّر محتوى الملف فعلًا (بالبصمة، مش بتاريخ الملف)."""
    log = git("log", "-%d" % GIT_SCAN_LIMIT, "--format=@@%H %cI %s", "--", rel)
    entries = []
    for line in log.splitlines():
        if not line.startswith("@@"):
            continue
        body = line[2:].strip()
        parts = body.split(" ", 2)
        if len(parts) < 2:
            continue
        subject = parts[2] if len(parts) > 2 else ""
        if any(k in subject for k in REBUILD_MARKERS):
            continue
        entries.append((parts[0], parts[1]))
    if not entries:
        return None
    last_match = entries[-1][1] if len(entries) >= GIT_SCAN_LIMIT else None
    for sha, date in entries:
        blob = subprocess.run(["git", "show", "%s:%s" % (sha, rel)], cwd=str(ROOT),
                              capture_output=True, text=True).stdout
        if not blob:
            break
        if normalize(blob) == current_hash:
            last_match = date
        else:
            break
    return last_match


def urls_from(path):
    if not path.exists():
        return []
    return re.findall(r"<loc>([^<]+)</loc>", path.read_text(encoding="utf-8"))


def main():
    t = today()
    state = {}
    if STATE.exists():
        try:
            state = json.loads(STATE.read_text(encoding="utf-8"))
        except Exception:
            state = {}
    urls = urls_from(SM) or urls_from(SM_PLAIN)
    if not urls:
        print("no sitemap urls")
        return

    new = {}
    kept = bumped = fresh = unmapped = 0
    for url in urls:
        f = target_for(url)
        if f is None:
            unmapped += 1
            continue
        try:
            h = normalize(f.read_text(encoding="utf-8", errors="replace"))
        except Exception:
            unmapped += 1
            continue
        prev = state.get(url)
        if prev and prev.get("hash") == h:
            date = prev.get("lastmod") or t
            kept += 1
        elif prev:
            date = t
            bumped += 1
        else:
            date = git_content_date(str(f.relative_to(ROOT)), h) or t
            fresh += 1
        new[url] = {"hash": h, "lastmod": date}

    dropped = len([u for u in state if u not in new])
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(dict(sorted(new.items())), ensure_ascii=False, indent=1) + "\n",
                     encoding="utf-8")

    def stamp(path, pattern):
        if not path.exists():
            return
        text = path.read_text(encoding="utf-8")

        def fix(m):
            block = m.group(0)
            loc = re.search(r"<loc>([^<]+)</loc>", block)
            if not loc or loc.group(1) not in new:
                return block
            d = new[loc.group(1)]["lastmod"]
            if "<lastmod>" in block:
                return re.sub(r"<lastmod>[^<]*</lastmod>", "<lastmod>%s</lastmod>" % d, block)
            return block.replace("</loc>", "</loc><lastmod>%s</lastmod>" % d, 1)

        out = re.sub(pattern, fix, text, flags=re.S)
        if out != text:
            path.write_text(out, encoding="utf-8")

    stamp(SM, r"<url>.*?</url>")
    stamp(SM_PLAIN, r"<url>.*?</url>")

    print("lastmod: %d زي ما هو · %d اتغيّر النهاردة · %d جديد · %d اتشال · %d مش متطابق"
          % (kept, bumped, fresh, dropped, unmapped))


if __name__ == "__main__":
    main()
