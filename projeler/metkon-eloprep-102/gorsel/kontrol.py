#!/usr/bin/env python3
"""Teslim kontrolleri: PNG olculeri, PDF sayfa olculeri, fontlar (yalnizca Mic32, gomulu, Type 3 yok), QR."""
import subprocess
from pathlib import Path

import cv2
import numpy as np
import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "teslim"
NAME = "metkon-eloprep-102"
N = 3
URL = ("https://www.metkon.com/products/grinding-polishing/grinding-polishing-equipment/"
       "electrolytic-polishing/eloprep-102/")

for k in range(1, N + 1):
    assert Image.open(OUT / f"{NAME}-{k}.png").size == (2000, 2000), k
for f in [f"{NAME}.pdf", f"{NAME}.ai"] + [f"{NAME}-{k}.pdf" for k in range(1, N + 1)]:
    rows = subprocess.run(["pdffonts", str(OUT / f)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    for r in rows:
        c = r.split()
        assert "Mic32" in c[0], (f, r)
        assert "Type 3" not in r, (f, r)
        assert c[-5] == "yes", (f, r)  # emb
    d = pymupdf.open(OUT / f)
    for p in d:
        assert abs(p.rect.width - 1080) < 0.5 and abs(p.rect.height - 1080) < 0.5
    print(f, d.page_count, "sayfa, fontlar:", sorted({r.split()[0].split("+")[-1] for r in rows}))

det = cv2.QRCodeDetector()
img = cv2.imread(str(OUT / f"{NAME}-{N}.png"))
val, _, _ = det.detectAndDecode(img)
assert val == URL, ("png", val)
print("QR (PNG 2000 px):", val)
pix = pymupdf.open(OUT / f"{NAME}-{N}.pdf")[0].get_pixmap(dpi=144)
arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3][:, :, ::-1].copy()
val2, _, _ = det.detectAndDecode(arr)
assert val2 == URL, ("pdf", val2)
print("QR (PDF, 144 dpi):", val2)
small = cv2.resize(img, (1080, 1080), interpolation=cv2.INTER_AREA)
val3, _, _ = det.detectAndDecode(small)
assert val3 == URL, ("1080", val3)
print("QR (1080 px):", val3)
print("kontrol tamam")
