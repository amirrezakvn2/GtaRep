#!/usr/bin/env python3
"""Find and download free photos (public domain / CC0 only) from Wikimedia Commons.

Usage: python3 tools/photos.py "miami beach sunset" OUT_DIR [--n 6]

Prints one JSON line per downloaded photo: {"path", "title", "license", "page", "width", "height"}.
Only public-domain and CC0 files are accepted, so no credit line is needed.
ALWAYS look at a photo (Read the file) before using it: reject anything with recognisable people, logos,
brand names, GTA / Rockstar art or screenshots, text, watermarks, or anything violent or off-topic.
Use generic scenes only: beaches, palm trees, sunsets, skylines, neon streets, swamps, highways, boats,
sports cars without visible badges, game controllers.
"""
import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

UA = "gta-fan-reel-renderer/1.0 (fan page tool; contact via repo)"
API = "https://commons.wikimedia.org/w/api.php"
OK_LICENSES = re.compile(r"^(cc0|cc-zero|public domain|pd\b|pd-|no restrictions)", re.I)
BAD_WORDS = re.compile(r"grand theft|gta|rockstar|logo|screenshot|poster|map of|flag of|portrait|crowd", re.I)


def get(url, tries=5):
    """Polite fetch: pause between requests, back off on HTTP 429 (Wikimedia rate limit)."""
    for i in range(tries):
        time.sleep(2)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=40) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == tries - 1:
                raise
            time.sleep(10 * (i + 1))


def search(query, limit=40):
    params = {
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
        "gsrsearch": f"{query} filetype:bitmap", "gsrlimit": str(limit), "prop": "imageinfo",
        "iiprop": "url|extmetadata|size|mime", "iiurlwidth": "1280",
    }
    data = json.loads(get(API + "?" + urllib.parse.urlencode(params)))
    pages = sorted(data.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    for p in pages:
        ii = (p.get("imageinfo") or [{}])[0]
        meta = ii.get("extmetadata", {})
        lic = meta.get("LicenseShortName", {}).get("value", "")
        if not OK_LICENSES.search(lic.strip()):
            continue
        if ii.get("mime") not in ("image/jpeg", "image/png"):
            continue
        if ii.get("width", 0) < 1000 or ii.get("height", 0) < 700:
            continue
        if BAD_WORDS.search(p["title"]):
            continue
        yield {
            "title": p["title"], "license": lic, "page": ii.get("descriptionurl"),
            "url": ii.get("thumburl") or ii.get("url"), "width": ii.get("width"), "height": ii.get("height"),
        }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("query")
    ap.add_argument("out_dir")
    ap.add_argument("--n", type=int, default=6)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    got = 0
    for item in search(a.query):
        slug = re.sub(r"[^a-z0-9]+", "-", item["title"].lower()).strip("-")[:60]
        ext = ".png" if item["url"].lower().split("?")[0].endswith(".png") else ".jpg"
        path = os.path.join(a.out_dir, slug + ext)
        try:
            with open(path, "wb") as f:
                f.write(get(item["url"]))
        except Exception as e:  # noqa: BLE001
            print(f"skip {item['title']}: {e}", file=sys.stderr)
            continue
        item["path"] = os.path.abspath(path)
        print(json.dumps(item))
        got += 1
        if got >= a.n:
            break
    if not got:
        print("no public-domain/CC0 photos found; try a broader query", file=sys.stderr)


if __name__ == "__main__":
    main()
