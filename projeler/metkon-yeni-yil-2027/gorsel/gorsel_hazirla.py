#!/usr/bin/env python3
"""Kapak gorsellerini hazirlar (Pillow + numpy).

1) kapak-numune-susu-duzeltilmis.jpg: kurdelenin rengi marka kirmizisina (#F20000)
   yaklastirilir. Yalnizca kurdele bolgesinde, yumusak renk maskesiyle.
2) kapak-dendrit-on-katman.png: dendrit kristalinin parlak dallari alfa maskesiyle
   ayrilir (kirpilmis bolge). B varyantinda "2027"nin ONUNE konur; boylece rakamlarin
   bir kismi kristalin arkasinda kaliyormus gibi gorunur.
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent

# Dendrit on katman kirpma bolgesi (px, 2000 x 2000 kaynakta) - build.py de kullanir
DENDRIT_CROP = (360, 360, 2000, 1500)


def kurdele():
    src = Image.open(HERE / "kapak-numune-susu.jpg").convert("RGB")
    a = np.asarray(src).astype(np.float32)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    # kirmizilik: r'nin g ve b'ye ustunlugu
    red = np.clip((r - np.maximum(g, b) * 1.6 - 25) / 60, 0, 1)
    # yalnizca kurdele bolgesi (dal uzerindeki ilmek + iki serit, halkaya kadar)
    region = np.zeros_like(red)
    region[140:880, 1380:1700] = 1
    m = red * region
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))) / 255.0
    # hedef: marka kirmizisi tonu, golgeler korunur (satin dokusu kalsin)
    lum = r / 147.0  # kurdele medyan R = 147
    tr = np.clip(242 * lum ** 0.85, 0, 255)
    tg = np.clip(g * 0.35, 0, 255)
    tb = np.clip(b * 0.35, 0, 255)
    out = a.copy()
    k = (m * 0.85)[..., None]
    out = out * (1 - k) + np.stack([tr, tg, tb], -1) * k
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(
        HERE / "kapak-numune-susu-duzeltilmis.jpg", quality=95, subsampling=0)
    sel = out[m > 0.6]
    print("kurdele once (medyan):", np.median(a[m > 0.6], 0).round(), "sonra:", np.median(sel, 0).round())


def dendrit():
    src = Image.open(HERE / "kapak-dendrit.jpg").convert("RGB")
    x0, y0, x1, y1 = DENDRIT_CROP
    c = src.crop(DENDRIT_CROP)
    a = np.asarray(c).astype(np.float32)
    L = a.max(-1)
    alpha = np.clip((L - 30) / 55, 0, 1) ** 1.2
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    rgba = c.copy()
    rgba.putalpha(al)
    rgba.save(HERE / "kapak-dendrit-on-katman.png", optimize=True)
    print("dendrit on katman:", rgba.size)


# A varyanti: kurdele ucunun cevresinden alinan on katman (px, 2000 x 2000 kaynakta)
IGNE_CROP = (1560, 160, 1840, 260)


def igne_on_katman():
    """Kurdele ucu ve dal ignelerini (koyu arka plan haric) alfa maskesiyle ayirir.
    Panoramik cizgi bu katmanin ARKASINDAN baslar: kurdelenin altindan cikip ignelerin
    arasindan gecerek sag tarafta one cikar. Sag kenarda yumusak solma vardir."""
    src = Image.open(HERE / "kapak-numune-susu-duzeltilmis.jpg").convert("RGB")
    c = src.crop(IGNE_CROP)
    a = np.asarray(c).astype(np.float32)
    mx = a.max(-1)
    alpha = np.clip((mx - 24) / 14, 0, 1)  # koyu arka plan (<24) saydam, igneler opak (sert gecis)
    w = a.shape[1]
    fade = np.clip((w - 1 - np.arange(w)) / 80.0, 0, 1)  # son 80 px solar
    alpha = alpha * fade[None, :]
    al = Image.fromarray((alpha * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    rgba = c.copy()
    rgba.putalpha(al)
    rgba.save(HERE / "kapak-numune-susu-on-katman.png", optimize=True)
    print("igne on katman:", rgba.size)


if __name__ == "__main__":
    kurdele()
    igne_on_katman()
    dendrit()
