#!/usr/bin/env python3
"""SPC-028-026 carousel: kaynak fotograflari yerelde hazirlar (yalnizca Pillow/numpy/scipy).

- kapak-operator.jpg      : operator fotografi, kare kirpim (tam cozunurluk, 2377 px)
- kurulum-freze.jpg       : frezeleme yakin plani, doygunluk hafif dusuk (815 x 471, olcek yok)
- kurulum-makine.png      : SPECTRAL MM 102 dekupe (siyah zemin -> alfa), 726 x 706
- sonuc-numuneler.jpg     : P1-P10 + SUS B/6 numuneleri (1472 x 654, olcek yok)
"""
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "kaynak"

# Kapak kirpimi (kaynak px). Yukseklik tam (2377); x ofseti operatorun yuzu ile
# makinenin ekrani ayni karede kalacak sekilde secildi.
KAPAK_X0 = 300
MANDAL = (28, 72, 128, 205)  # y0, y1, x0, x1 (makine dekupesi)


def kapak():
    im = Image.open(SRC / "foto-operator-spectral-mm-102.png").convert("RGB")
    w, h = im.size
    im = im.crop((KAPAK_X0, 0, KAPAK_X0 + h, h))
    im = ImageEnhance.Contrast(im).enhance(1.08)
    im.save(HERE / "kapak-operator.jpg", quality=92)


def freze():
    im = Image.open(SRC / "site-spectral-mm-102-03.jpeg").convert("RGB")
    im = ImageEnhance.Color(im).enhance(0.7)
    im.save(HERE / "kurulum-freze.jpg", quality=95)


def makine():
    im = Image.open(SRC / "foto-spectral-mm-102-urun.png").convert("RGB")
    a = np.asarray(im).astype(np.float32)
    lum = a.mean(axis=2)
    # kenara bagli koyu zemin = arka plan
    dark = lum < 9
    lab, _ = ndi.label(dark)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ndi.binary_fill_holes(~bg)
    fg = ndi.binary_opening(fg, iterations=1)
    # Sol ustteki kucuk mandal parcasi (kaynak x 128-205, y 28-72): dusuk cozunurluklu, tirtikli
    # kenar. Maske butun goruntude yumusatilip yeniden esiklenir, 1 px icerden kirpilir (koyu sacak)
    # ve yalnizca bu bolgede, yumusak gecisli bir pencereyle uygulanir (dikis olusmaz).
    alpha = ndi.gaussian_filter(fg.astype(np.float32), 0.8)
    smooth = ndi.binary_erosion(ndi.gaussian_filter(fg.astype(np.float32), 1.8) > 0.55, iterations=1)
    smooth = ndi.gaussian_filter(smooth.astype(np.float32), 1.2)
    y0, y1, x0, x1 = MANDAL
    win = np.zeros_like(alpha)
    win[y0:y1, x0:x1] = 1
    win = ndi.gaussian_filter(win, 4)
    # pencere yalnizca ust kenar bolgesinde etkili: govdenin ust kenari (y > 62) korunur
    win[66:] = 0
    alpha = alpha * (1 - win) + smooth * win
    # kenarda gecis: cok koyu pikseller (golge) yumusakca saydamlasir
    alpha *= np.clip((lum - 4) / 14, 0, 1) * 0.6 + 0.4 * (lum > 4)
    out = np.dstack([a, np.clip(alpha * 255, 0, 255)]).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(HERE / "kurulum-makine.png", optimize=True)


def numuneler():
    im = Image.open(SRC / "foto-numuneler-p1-p10.png").convert("RGB")
    im.save(HERE / "sonuc-numuneler.jpg", quality=95)


if __name__ == "__main__":
    kapak()
    freze()
    makine()
    numuneler()
    print("gorseller hazir")
