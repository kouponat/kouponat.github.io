#!/usr/bin/env python3
"""
Keep each article's YouTube block pointed at the store's current upload.

Runs on a schedule from GitHub Actions. It reads the channel's public feed,
matches every store to the newest upload that carries that store's coupon code
(or its name), then rewrites the article page: the lite-embed, its poster, its
caption and the VideoObject inside the page's JSON-LD.

Nothing here needs a server, a key or a manual edit. Standard library only.
"""

import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data", "videos.json")
HEARTBEAT_PATH = os.path.join(ROOT, "data", "heartbeat.txt")
HEARTBEAT_MAX_AGE_DAYS = 5

UA = ("Mozilla/5.0 (compatible; kouponat-video-sync/1.0; "
      "+https://kouponat.github.io/)")
NS = {"a": "http://www.w3.org/2005/Atom",
      "yt": "http://www.youtube.com/xml/schemas/2015"}

FIG_RE = re.compile(r'<figure class="lite-video"[\s\S]*?</figure>')
SLOT_RE = re.compile(r'<p class="video-slot">[\s\S]*?</p>')
LD_RE = re.compile(r'(<script type="application/ld\+json">)([\s\S]*?)(</script>)')


# --------------------------------------------------------------------------
# network
# --------------------------------------------------------------------------

def fetch(url, timeout=30, tries=3):
    """GET a URL with a couple of retries. Raises on the last failure."""
    last = None
    for attempt in range(tries):
        req = urllib.request.Request(
            url, headers={"User-Agent": UA, "Accept-Language": "ar,en;q=0.8"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except (urllib.error.URLError, urllib.error.HTTPError, OSError) as exc:
            last = exc
            if attempt < tries - 1:
                time.sleep(2 * (attempt + 1))
    raise last


def feed_entries(channel_id):
    """Newest first: [{id, title, published}] from the channel's public feed."""
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id
    root = ET.fromstring(fetch(url).decode("utf-8", "replace"))
    out = []
    for entry in root.findall("a:entry", NS):
        vid = entry.find("yt:videoId", NS)
        title = entry.find("a:title", NS)
        published = entry.find("a:published", NS)
        if vid is None or not vid.text:
            continue
        out.append({
            "id": vid.text.strip(),
            "title": (title.text or "").strip() if title is not None else "",
            "published": (published.text or "").strip() if published is not None else "",
        })
    return out


def poster_for(video_id):
    """The widest thumbnail that actually exists for this video, or None if the
    video is gone. oar2 keeps a vertical short's own shape."""
    for name in ("oar2", "maxresdefault", "hqdefault"):
        url = "https://i.ytimg.com/vi/%s/%s.jpg" % (video_id, name)
        try:
            data = fetch(url, timeout=20, tries=1)
        except Exception:
            continue
        if data[:2] == b"\xff\xd8":  # JPEG magic
            return name
    return None


# --------------------------------------------------------------------------
# matching
# --------------------------------------------------------------------------

def best_match(store, entries):
    """Newest upload that belongs to this store.

    A coupon code in the title is decisive (100). The store's name in the title
    is enough on its own (10). Ties go to the newer upload because the feed
    arrives newest first.
    """
    code = (store.get("code") or "").upper()
    keywords = [k for k in (store.get("keywords") or []) if k]
    best = None
    for entry in entries:
        title = entry["title"]
        upper = title.upper()
        score = 0
        if code and code in upper:
            score += 100
        if any(k in title for k in keywords):
            score += 10
        if "كود" in title:
            score += 1
        if score >= 10 and (best is None or score > best[0]):
            best = (score, entry)
    return best[1] if best else None


# --------------------------------------------------------------------------
# markup
# --------------------------------------------------------------------------

def figure_html(video, poster_name):
    vid = video["id"]
    # The channel puts "#Shorts" on the end of every title. It belongs in the
    # schema (that is the real title) but reads as noise in a caption.
    shown = re.sub(r"\s*#shorts\s*$", "", video["title"], flags=re.I)
    title = html.escape(shown, quote=True)
    published = (video.get("published") or "")[:10]
    return (
        '<figure class="lite-video" data-vid="%s" data-title="%s">\n'
        '  <div class="lv-frame">\n'
        '    <button type="button" class="lv-btn" aria-label="تشغيل الفيديو: %s">\n'
        '      <img src="https://i.ytimg.com/vi/%s/%s.jpg" alt="%s" width="720" height="1280" loading="lazy" decoding="async"\n'
        '           data-fallback="https://i.ytimg.com/vi/%s/hqdefault.jpg">\n'
        '      <span class="lv-play" aria-hidden="true"><svg viewBox="0 0 24 24" width="26" height="26" fill="currentColor"><path d="M8 5v14l11-7z"/></svg></span>\n'
        '    </button>\n'
        '  </div>\n'
        '  <figcaption><b>%s</b><span>فيديو من قناة كوبونات الخليج على يوتيوب · نُشر %s</span></figcaption>\n'
        '</figure>'
    ) % (vid, title, title, vid, poster_name, title, vid, title, published)


def slot_html(store):
    return ('<p class="video-slot">فيديو الشرح لمتجر %s هيتحط هنا أول ما ينزل '
            'على قناة كوبونات الخليج.</p>' % html.escape(store["name"]))


def update_schema(page, video):
    """Point the page's VideoObject at the same video, or drop it when the store
    has no video. The Article keeps a reference to it either way it applies."""
    match = LD_RE.search(page)
    if not match:
        return page
    data = json.loads(match.group(2))
    graph = data.get("@graph") or []
    article = next((n for n in graph if n.get("@type") == "Article"), None)
    page_url = (article or {}).get("url") or ""
    description = (article or {}).get("description") or ""

    graph = [n for n in graph if n.get("@type") != "VideoObject"]
    if article is not None:
        article.pop("video", None)

    if video:
        node = {
            "@type": "VideoObject",
            "@id": page_url + "#video",
            "name": video["title"],
            "description": description,
            "thumbnailUrl": ["https://i.ytimg.com/vi/%s/maxresdefault.jpg" % video["id"]],
            "uploadDate": video["published"],
        }
        if video.get("duration"):
            node["duration"] = video["duration"]
        node.update({
            "embedUrl": "https://www.youtube-nocookie.com/embed/" + video["id"],
            "contentUrl": "https://www.youtube.com/watch?v=" + video["id"],
            "inLanguage": "ar",
            "publisher": {"@type": "Organization", "name": "كوبونات الخليج",
                          "url": "https://kouponat.github.io/"},
            "isPartOf": {"@id": page_url + "#article"},
        })
        graph.append(node)
        if article is not None:
            article["video"] = {"@id": page_url + "#video"}

    data["@graph"] = graph
    return page[:match.start(2)] + json.dumps(data, ensure_ascii=False) + page[match.end(2):]


def render_page(page, store, video, poster_name):
    """Swap the page's video block for this store's current video."""
    if video:
        block = figure_html(video, poster_name)
        if FIG_RE.search(page):
            page = FIG_RE.sub(lambda _m: block, page, count=1)
        elif SLOT_RE.search(page):
            page = SLOT_RE.sub(lambda _m: block, page, count=1)
        else:
            print("  %s: no video block or slot found, page untouched" % store["slug"])
    else:
        block = slot_html(store)
        if FIG_RE.search(page):
            page = FIG_RE.sub(lambda _m: block, page, count=1)
        elif not SLOT_RE.search(page):
            print("  %s: nothing to clear" % store["slug"])
    return update_schema(page, video)


# --------------------------------------------------------------------------
# heartbeat
# --------------------------------------------------------------------------

def touch_heartbeat():
    """GitHub turns a scheduled workflow off after 60 days without a commit.
    A dated file refreshed once a week keeps the schedule alive."""
    today = datetime.now(timezone.utc).date().isoformat()
    try:
        with open(HEARTBEAT_PATH, encoding="utf-8") as fh:
            last = fh.read().strip()
        age = (datetime.fromisoformat(today).date()
               - datetime.fromisoformat(last).date()).days
        if age < HEARTBEAT_MAX_AGE_DAYS:
            return False
    except (OSError, ValueError):
        pass
    os.makedirs(os.path.dirname(HEARTBEAT_PATH), exist_ok=True)
    with open(HEARTBEAT_PATH, "w", encoding="utf-8") as fh:
        fh.write(today + "\n")
    return True


# --------------------------------------------------------------------------

def main():
    with open(DATA_PATH, encoding="utf-8") as fh:
        config = json.load(fh)

    try:
        entries = feed_entries(config["channelId"])
    except Exception as exc:
        print("feed unavailable: %s" % exc, file=sys.stderr)
        return 1
    print("feed: %d uploads, newest %s"
          % (len(entries), entries[0]["title"] if entries else "-"))

    changed = []
    state_before = json.dumps([s.get("video") for s in config["stores"]],
                              ensure_ascii=False, sort_keys=True)
    for store in config["stores"]:
        current = store.get("video") or {}
        pinned = (store.get("pinned") or "").strip()
        target = None
        if pinned:
            target = next((e for e in entries if e["id"] == pinned), None)
            if target is None:
                print("%s: pinned %s is not in the feed, leaving the page as is"
                      % (store["slug"], pinned))
                continue
        else:
            target = best_match(store, entries)

        poster_name = None
        video = None
        if target:
            same = target["id"] == current.get("id")
            video = {
                "id": target["id"],
                "title": target["title"],
                "published": target["published"],
                # The duration belongs to one specific video, so it is only
                # carried over while that video is still the one on the page.
                "duration": current.get("duration") if same else None,
            }
            poster_name = poster_for(video["id"])
            if poster_name is None:
                print("  %s: %s has no thumbnail, it looks deleted"
                      % (store["slug"], video["id"]))
                video = None
        if video is None and current.get("id"):
            # Nothing usable in the feed. Keep the video already on the page,
            # but only while it still plays: a dead one is worse than none.
            current_poster = poster_for(current["id"])
            if current_poster:
                video, poster_name = current, current_poster
            else:
                print("  %s: %s is gone, clearing the video block"
                      % (store["slug"], current["id"]))

        store["video"] = video

        for rel in (store.get("articles") or [store["article"]]):
            path = os.path.join(ROOT, rel)
            with open(path, encoding="utf-8") as fh:
                page = fh.read()
            new_page = render_page(page, store, video, poster_name)
            if new_page != page:
                with open(path, "w", encoding="utf-8") as fh:
                    fh.write(new_page)
                changed.append(rel)
        print("%s: %s -> %s" % (store["slug"], (current.get("id") or "none"),
                                (video or {}).get("id") or "none"))

    # Only rewrite the data file when a store's video actually moved. The
    # timestamp alone must never be a reason to commit, or the workflow would
    # add a commit every fifteen minutes for nothing.
    state_after = json.dumps([s.get("video") for s in config["stores"]],
                             ensure_ascii=False, sort_keys=True)
    if state_after != state_before:
        config["syncedAt"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        with open(DATA_PATH, "w", encoding="utf-8") as fh:
            json.dump(config, fh, ensure_ascii=False, indent=2)
            fh.write("\n")

    if touch_heartbeat():
        changed.append("data/heartbeat.txt")

    print("changed: %s" % (", ".join(changed) if changed else "nothing"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
