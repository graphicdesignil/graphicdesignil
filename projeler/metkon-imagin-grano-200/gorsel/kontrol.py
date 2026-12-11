#!/usr/bin/env python3
"""Teslim kontrolleri: PNG olculeri, PDF fontlari (yalnizca Mic32, gomulu, Type 3 yok), QR okuma."""
import subprocess
from pathlib import Path

import cv2
import numpy as np
import pymupdf
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "teslim"
NAME = "metkon-imagin-grano-200"
N = 5
URL = "https://www.metkon.com/products/microscopy-image-analysis/image-analysis-software/imagin-grano-200/"

for k in range(1, N + 1):
    im = Image.open(OUT / f"{NAME}-{k}.png")
    assert im.size == (2000, 2000), im.size
print("PNG: 5 x 2000 x 2000")

for f in [f"{NAME}.pdf", f"{NAME}.ai"] + [f"{NAME}-{k}.pdf" for k in range(1, N + 1)]:
    rows = subprocess.run(["pdffonts", str(OUT / f)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    assert rows, f
    for r in rows:
        c = r.split()
        assert "Mic32" in c[0], (f, r)
        assert "Type 3" not in r, (f, r)
        assert c[-5] == "yes", (f, r)
    print(f, "fontlar:", sorted({r.split()[0].split("+")[-1] for r in rows}))
    d = pymupdf.open(OUT / f)
    for p in d:
        assert abs(p.rect.width - 1080) < 0.5 and abs(p.rect.height - 1080) < 0.5

det = cv2.QRCodeDetector()
# 1) teslim PNG'si (2000 px), 2) PDF'ten vektor QR yeniden rasterlestirilerek
img = cv2.imread(str(OUT / f"{NAME}-5.png"))
val, pts, _ = det.detectAndDecode(img)
assert val == URL, ("png", val)
print("QR (PNG 2000 px):", val)
pix = pymupdf.open(OUT / f"{NAME}-5.pdf")[0].get_pixmap(dpi=144)
arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w, pix.n)[:, :, :3][:, :, ::-1].copy()
val2, _, _ = det.detectAndDecode(arr)
assert val2 == URL, ("pdf", val2)
print("QR (PDF, 144 dpi):", val2)
# kucuk ekran: 1080 px Instagram onizlemesi
small = cv2.resize(img, (1080, 1080), interpolation=cv2.INTER_AREA)
val3, _, _ = det.detectAndDecode(small)
print("QR (1080 px kucultulmus):", val3 or "okunamadi")
print("kontrol tamam")
