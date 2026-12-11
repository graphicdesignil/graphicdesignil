#!/usr/bin/env python3
"""Ana PDF'i karelere boler, panoramik PDF'ten .ai kopyasi olusturur, sayfa boyutlarini dogrular."""
import shutil
from pathlib import Path
import pymupdf

OUT = Path(__file__).resolve().parent.parent / "teslim"
NAME = "metkon-dictionary-lack-of-fusion"
N = 5
doc = pymupdf.open(OUT / f"{NAME}.pdf")
assert doc.page_count == N, doc.page_count
for i, p in enumerate(doc):
    r = p.rect
    assert abs(r.width - 1080) < 0.5 and abs(r.height - 1080) < 0.5, r
    one = pymupdf.open()
    one.insert_pdf(doc, from_page=i, to_page=i)
    one.save(OUT / f"{NAME}-{i + 1}.pdf", garbage=4, deflate=True)
pano = OUT / f"{NAME}-panoramik.pdf"
pd = pymupdf.open(pano)
assert pd.page_count == 1, pd.page_count
assert abs(pd[0].rect.width - 1080 * N) < 0.5 and abs(pd[0].rect.height - 1080) < 0.5, pd[0].rect
pd.close()
# .ai = tek sayfalik panoramik PDF'in kopyasi (Illustrator'da tek parca acilir)
shutil.copyfile(pano, OUT / f"{NAME}.ai")
print(NAME, "sayfalar:", doc.page_count, "| panoramik:", pano.name)
