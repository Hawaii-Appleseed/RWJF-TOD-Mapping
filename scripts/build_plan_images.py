"""Cut the plan illustrations used by the Plan tracker out of the City's own documents.

Usage: python scripts/build_plan_images.py [cache_dir]   (run from the repository root)

Downloads (into cache_dir, default ./_cache, which git ignores):
  the Waipahu Neighborhood TOD Plan (adopted 2014) and its Executive Summary, both PDFs on honolulu.gov,
  and three higher-resolution copies of the plan's renderings that the City posts on its TOD station pages.
Writes img/plan/*.jpg (at most 1200 px wide). data/tracker/plan_visuals.csv says which commitment
shows each image, with its caption and page.

Needs Python 3, pypdfium2 and Pillow.
"""
import os
import sys
import urllib.request

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_raw
from PIL import Image

TOD = "https://www.honolulu.gov/tod/wp-content/uploads/sites/73/2025/02/"
FULL = "Waipahu_TOD_Plan_Adopted.pdf"
SUMMARY = "Waipahu_TOD_Plan_Exec_Summary.pdf"
WEB = {  # the City's web copies of renderings printed on plan pages 29, 39 and 54
    "old_town_village.jpg": "29_Left_Large.1.jpg",
    "streets_as_open_space.jpg": "39_right_L.1.jpg",
    "pedestrian_first.jpg": "54_right.1.jpg",
}
OUT = "img/plan"

# (PDF file, PDF page, index of the image object on that page, output name, optional crop box)
PANELS = [(0, 3, 477), (1, 500, 974), (2, 997, 1468)]
ROWS = [(19, 339), (488, 808)]
FROM_PDF = [
    (FULL, 35, 1, "kapakahi_stream_walk.jpg", None),            # p. 29
    (FULL, 41, 0, "boulevard_mokuola.jpg", None),                # Figure 10, p. 35
    (FULL, 42, 0, "farrington_section_existing.jpg", None),      # Figure 11, p. 36
    (FULL, 42, 1, "farrington_section_boulevard.jpg", None),     # Figure 12, p. 36
    (FULL, 76, 0, "zoning_precincts.jpg", None),                 # Figure 20, p. 70
    (SUMMARY, 10, 2, "streets_2014.jpg", None),                  # summary p. 10
    (SUMMARY, 10, 3, "kapakahi_2014.jpg", None),                 # summary p. 10
    (SUMMARY, 9, 1, "parking_sketch_1.jpg", None),               # summary p. 9
    (SUMMARY, 9, 2, "parking_sketch_2.jpg", None),
    (SUMMARY, 9, 3, "parking_sketch_3.jpg", None),
]
# Figures 21 (p. 84, Mokuola) and 22 (p. 86, Leoku): six phasing panels each, in a 3 x 2 grid
for page, prefix in ((90, "phasing_mokuola"), (92, "phasing_leoku")):
    for k in range(6):
        _, x0, x1 = PANELS[k % 3]
        y0, y1 = ROWS[k // 3]
        FROM_PDF.append((FULL, page, 0, f"{prefix}_{k}.jpg", (x0, y0, x1, y1)))


def fetch(cache, name):
    path = os.path.join(cache, name)
    if not os.path.exists(path):
        with urllib.request.urlopen(TOD + name, timeout=120) as r, open(path, "wb") as fh:
            fh.write(r.read())
    return path


def save(img, name):
    img = img.convert("RGB")
    if img.width > 1200:
        img = img.resize((1200, round(img.height * 1200 / img.width)), Image.LANCZOS)
    img.save(os.path.join(OUT, name), quality=82, optimize=True, progressive=True)
    print(f"{name}: {img.width}x{img.height}")


def main(cache):
    os.makedirs(cache, exist_ok=True)
    os.makedirs(OUT, exist_ok=True)
    pdfs = {}
    for src, page, index, name, box in FROM_PDF:
        pdf = pdfs.setdefault(src, pdfium.PdfDocument(fetch(cache, src)))
        objs = list(pdf[page - 1].get_objects(filter=[pdfium_raw.FPDF_PAGEOBJ_IMAGE], max_depth=3))
        img = objs[index].get_bitmap(render=False).to_pil()
        save(img.crop(box) if box else img, name)
    for name, web in WEB.items():
        save(Image.open(fetch(cache, web)), name)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "_cache")
