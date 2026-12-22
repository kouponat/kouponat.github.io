#!/usr/bin/env python3
"""Regenerate <lastmod> in sitemap.xml from each page's last git commit.

Usage:
  python3 scripts/gen_lastmod.py            # dry run: print old -> new
  python3 scripts/gen_lastmod.py --write    # rewrite sitemap.xml

Rules:
  * one <lastmod> per <loc>, taken from `git log -1 --date=short -- <file>`
  * a page that is not committed yet falls back to today's date
  * git always wins: that is the point of the script
"""
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

def find_root() -> Path:
    for arg in sys.argv[1:]:
        if arg.startswith("--repo="):
            return Path(arg.split("=", 1)[1]).resolve()
    here = Path.cwd()
    for cand in (here, *here.parents):
        if (cand / "sitemap.xml").exists():
            return cand
    return Path(__file__).resolve().parent.parent


ROOT = find_root()
SITEMAP = ROOT / "sitemap.xml"
BASE = "https://kouponat.github.io/"


def git_date(path: str) -> str | None:
    out = subprocess.run(
        ["git", "log", "-1", "--format=%ad", "--date=short", "--", path],
        cwd=ROOT, capture_output=True, text=True,
    ).stdout.strip()
    return out or None


def url_to_path(url: str) -> str:
    rel = url[len(BASE):] if url.startswith(BASE) else url
    rel = rel.split("?")[0].split("#")[0]
    return "index.html" if rel in ("", "/") else rel


def main() -> int:
    write = "--write" in sys.argv
    text = SITEMAP.read_text(encoding="utf-8")
    today = date.today().isoformat()
    stats = {"changed": 0, "same": 0, "missing": 0}

    pattern = re.compile(r"(<loc>([^<]+)</loc><lastmod>)([^<]+)(</lastmod>)")

    def repl(m: re.Match) -> str:
        head, url, old = m.group(1), m.group(2), m.group(3)
        path = url_to_path(url)
        if not (ROOT / path).exists():
            stats["missing"] += 1
            print(f"  !! no file for {url} (kept {old})")
            return m.group(0)
        new = git_date(path) or today
        if new == old:
            stats["same"] += 1
        else:
            stats["changed"] += 1
            print(f"  {old} -> {new}  {path}")
        return f"{head}{new}</lastmod>"

    new_text = pattern.sub(repl, text)
    print(f"\nchanged {stats['changed']}, unchanged {stats['same']}, missing {stats['missing']}")
    if write:
        if new_text != text:
            SITEMAP.write_text(new_text, encoding="utf-8")
            print("sitemap.xml rewritten")
        else:
            print("nothing to write")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
