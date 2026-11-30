"""Fetch the "Done elsewhere" photos for the Plan tracker from Wikimedia Commons, with their credits.

Usage: python scripts/build_example_photos.py   (run from the repository root)

Reads data/tracker/elsewhere.csv. Columns you edit: Goal ID, Commons file, Caption, About, About link.
(Quote any cell with a comma in it, such as a Wikipedia link like .../Ballston,_Virginia.) Needs Pillow.
For each row, the script downloads a 1000 px copy of the Commons file into img/elsewhere/, then fills in
Image, Width, Height, Photographer, License, License link and Photo page from Commons itself, so the credit
shown on the map always matches the file's own page. Only openly licensed files are accepted
(CC BY, CC BY-SA, CC0 or public domain; not NC or ND).
"""
import csv
import html
import io
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image

CSV = "data/tracker/elsewhere.csv"
OUT = "img/elsewhere"
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "map-build-script/1.0 (static map; downloads a few openly licensed photos)"}
FILLED = ["Image", "Width", "Height", "Photographer", "License", "License link", "Photo page"]


def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:  # Wikimedia rate-limits bursts (429): wait and try again
            if i == 5 or e.code not in (429, 500, 502, 503, 504):
                raise
            time.sleep(int(e.headers.get("Retry-After") or 0) or 15 * (i + 1))
        except OSError:
            if i == 5:
                raise
            time.sleep(5 * (i + 1))


def text(v):
    return html.unescape(re.sub(r"<[^>]+>", "", v or "")).strip()


def slug(title):
    base = re.sub(r"\.(jpe?g|png)$", "", title, flags=re.I)
    return re.sub(r"[^a-z0-9]+", "_", base.lower()).strip("_")[:60] + ".jpg"


def save(rows):
    fields = ["Goal ID", "Commons file", "Caption", "About", "About link"] + FILLED
    with open(CSV, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows({k: r.get(k, "") for k in fields} for r in rows)


def main():
    os.makedirs(OUT, exist_ok=True)
    with open(CSV, encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        if r.get("Image") and os.path.exists(r["Image"]) and r.get("License"):
            continue  # already fetched; clear its Image cell to fetch it again
        q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": "File:" + r["Commons file"],
                                    "prop": "imageinfo", "iiprop": "url|extmetadata|user", "iiurlwidth": 1000})
        page = next(iter(json.loads(get(f"{API}?{q}"))["query"]["pages"].values()))
        if "imageinfo" not in page:
            raise SystemExit(f"Not on Commons: {r['Commons file']}")
        ii = page["imageinfo"][0]
        meta = ii.get("extmetadata", {})
        lic = text(meta.get("LicenseShortName", {}).get("value"))
        if not re.search(r"CC BY|CC0|Public domain", lic, re.I) or re.search(r"\bNC\b|\bND\b", lic):
            raise SystemExit(f"Not openly licensed ({lic}): {r['Commons file']}")
        name = slug(r["Commons file"])
        path = os.path.join(OUT, name)
        Image.open(io.BytesIO(get(ii["thumburl"]))).convert("RGB").save(path, quality=78, optimize=True, progressive=True)
        r.update({
            "Image": f"{OUT}/{name}", "Width": ii["thumbwidth"], "Height": ii["thumbheight"],
            "Photographer": text(meta.get("Artist", {}).get("value")) or ii.get("user", ""),
            "License": lic, "License link": text(meta.get("LicenseUrl", {}).get("value")),
            "Photo page": ii["descriptionurl"],
        })
        print(f"{name}: {r['Width']}x{r['Height']}, {r['License']}, {r['Photographer'][:50]}")
        save(rows)  # after every photo, so a rate-limit stop loses nothing
        time.sleep(2)
    save(rows)


if __name__ == "__main__":
    main()
