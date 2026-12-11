#!/usr/bin/env python3
"""Ana PDF'i karelere boler, .ai kopyasini olusturur, sayfa boyutlarini dogrular."""
import shutil
from pathlib import Path
import pymupdf

OUT = Path(__file__).resolve().parent.parent / "teslim"
NAME = "metkon-yeni-yil-2027"
src = OUT / f"{NAME}.pdf"
doc = pymupdf.open(src)
assert doc.page_count == 4, doc.page_count
for i, p in enumerate(doc):
    r = p.rect
    assert abs(r.width - 1080) < 0.5 and abs(r.height - 1080) < 0.5, r
    one = pymupdf.open()
    one.insert_pdf(doc, from_page=i, to_page=i)
    one.save(OUT / f"{NAME}-{i + 1}.pdf", garbage=4, deflate=True)
shutil.copyfile(src, OUT / f"{NAME}.ai")
print("sayfalar:", doc.page_count, "boyut:", doc[0].rect)
