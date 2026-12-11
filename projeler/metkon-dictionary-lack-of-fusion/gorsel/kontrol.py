#!/usr/bin/env python3
"""Teslim kontrolleri: kare sinirlarinda kirmizi cizginin piksel hizasi, PNG olculeri, PDF fontlari."""
import subprocess
from pathlib import Path

from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "teslim"
NAME = "metkon-dictionary-lack-of-fusion"
N = 5


def red_profile(im, x):
    """Sutundaki kirmizi kaplama: (agirlik merkezi, toplam kalinlik px). Yalnizca kirmiziya yakin pikseller."""
    px = im.load()
    w = {}
    for y in range(im.height):
        r, g, b = px[x, y]
        if r > 200 and abs(g - b) < 30 and r - g > 25:  # beyaz/gri zeminden kirmiziya uzanan tonlar
            cov = (r - g) / 242
            if cov > 0.05:
                w[y] = cov
    tot = sum(w.values())
    return (sum(y * c for y, c in w.items()) / tot if tot else None), tot


ims = [Image.open(OUT / f"{NAME}-{k}.png").convert("RGB") for k in range(1, N + 1)]
for im in ims:
    assert im.size == (2000, 2000), im.size
for k in range(N - 1):
    (ca, ta), (cb, tb) = red_profile(ims[k], 1999), red_profile(ims[k + 1], 0)
    assert ca is not None and cb is not None, k + 1
    # 8 pt = 14.8 px; merkez ve kalinlik ceyrek pikselden az fark etmeli
    assert abs(ca - cb) < 0.25 and abs(ta - tb) < 0.5 and abs(ta - 8 * 2000 / 1080) < 1, (k + 1, ca, cb, ta, tb)
    print(f"K{k + 1}|K{k + 2} sinir: cizgi merkezi y {ca:.2f} / {cb:.2f} px, kalinlik {ta:.2f} / {tb:.2f} px: hizali")

for f in [f"{NAME}.pdf", f"{NAME}-panoramik.pdf", f"{NAME}.ai"] + [f"{NAME}-{k}.pdf" for k in range(1, N + 1)]:
    rows = subprocess.run(["pdffonts", str(OUT / f)], capture_output=True, text=True, check=True).stdout.splitlines()[2:]
    for r in rows:
        c = r.split()
        assert "Mic32" in c[0], (f, r)
        assert "Type 3" not in r, (f, r)
        assert c[-5] == "yes", (f, r)  # emb
    print(f, "fontlar:", sorted({r.split()[0].split("+")[-1] for r in rows}))
print("kontrol tamam")
