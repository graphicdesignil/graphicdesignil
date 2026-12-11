#!/usr/bin/env python3
"""Ana PDF'i karelere boler, .ai kopyasini ve onizleme seridini olusturur, olculeri dogrular."""
import shutil
from pathlib import Path

import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "teslim"
NAME = "metkon-eloprep-102"
N = 3
for old in OUT.glob(f"{NAME}-[4-9].*"):   # eski 6 karelik surumden kalanlar
    old.unlink()
doc = pymupdf.open(OUT / f"{NAME}.pdf")
assert doc.page_count == N, doc.page_count
for i, p in enumerate(doc):
    r = p.rect
    assert abs(r.width - 1080) < 0.5 and abs(r.height - 1080) < 0.5, r
    one = pymupdf.open()
    one.insert_pdf(doc, from_page=i, to_page=i)
    one.save(OUT / f"{NAME}-{i + 1}.pdf", garbage=4, deflate=True)
# .ai = 3 sayfalik PDF'in kopyasi (Illustrator'da her sayfa ayri artboard olarak acilir)
shutil.copyfile(OUT / f"{NAME}.pdf", OUT / f"{NAME}.ai")
ims = [Image.open(OUT / f"{NAME}-{k}.png").convert("RGB").resize((1000, 1000), Image.LANCZOS) for k in range(1, N + 1)]
gap = 24
c = Image.new("RGB", (N * 1000 + (N + 1) * gap, 1000 + 2 * gap), "#8A8A8A")
for i, im in enumerate(ims):
    c.paste(im, (gap + i * (1000 + gap), gap))
c.save(OUT / f"{NAME}-onizleme.png", optimize=True)
print(NAME, "sayfalar:", doc.page_count, "| onizleme:", c.size)
