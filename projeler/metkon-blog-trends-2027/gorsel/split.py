#!/usr/bin/env python3
"""4 sayfalik PDF'i karelere boler, .ai kopyasini (4 sayfali PDF) olusturur, onizleme seridi yapar."""
import shutil
from pathlib import Path
import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "teslim"
NAME = "metkon-blog-trends-2027"
N = 4
doc = pymupdf.open(OUT / f"{NAME}.pdf")
assert doc.page_count == N, doc.page_count
for i, p in enumerate(doc):
    r = p.rect
    assert abs(r.width - 1080) < 0.5 and abs(r.height - 1080) < 0.5, r
    one = pymupdf.open()
    one.insert_pdf(doc, from_page=i, to_page=i)
    one.save(OUT / f"{NAME}-{i + 1}.pdf", garbage=4, deflate=True)
# .ai = 4 sayfali PDF'in kopyasi (her sayfa ayri artboard; panoramik yok)
shutil.copyfile(OUT / f"{NAME}.pdf", OUT / f"{NAME}.ai")
# Onizleme (yalnizca kontrol icin): 4 kare yan yana, aralarinda bosluk
ims = [Image.open(OUT / f"{NAME}-{k}.png").convert("RGB") for k in range(1, N + 1)]
s, gap = 800, 40
strip = Image.new("RGB", (N * s + (N + 1) * gap, s + 2 * gap), (200, 200, 200))
for k, im in enumerate(ims):
    strip.paste(im.resize((s, s), Image.LANCZOS), (gap + k * (s + gap), gap))
strip.save(OUT / f"{NAME}-onizleme.png")
print(NAME, "sayfalar:", doc.page_count)
