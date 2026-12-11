#!/usr/bin/env python3
"""Site gorsellerini hazirlar (kaynak/site -> gorsel/img). Buyutme yok; yalnizca dekupe ve format.
- urun-dekupe.png: features-eloprep-102.png, beyaz zemin yumusak alfa ile cikarilir (kenara bagli beyaz
  alan flood-fill ile bulunur, sinir bandinda beyazliga gore kademeli alfa, zemin golgesi yari saydam).
- Fotograflar: PNG -> JPEG q93 (PDF boyutu icin), olcu degismez."""
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "kaynak/site"
OUT = HERE / "img"
OUT.mkdir(exist_ok=True)

im = np.asarray(Image.open(SRC / "features-eloprep-102.png").convert("RGB")).astype(np.float32)
w = im.min(axis=2)                       # beyazlik (en dusuk kanal)
sat = im.max(axis=2) - im.min(axis=2)
cand = (w >= 232) & (sat < 14)           # beyaza yakin, renksiz
# govdenin altindaki zemin yansimasi (ayaklar arasi acik gri kama): alt bolgede esik dusurulur
rows = np.arange(w.shape[0])[:, None]
cand |= (rows >= 495) & (w >= 196) & (sat < 16)
lab, _ = ndi.label(cand)
edge = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))
bg = np.isin(lab, edge[edge > 0])
# urun govdesi: arka plan olmayan, delikleri doldurulmus
fg = ndi.binary_fill_holes(~bg)
fg = ndi.binary_opening(fg, iterations=1)
# Yumusak kenar: 1.5 px bulanik maske
a = ndi.gaussian_filter(fg.astype(np.float32), 1.0)
# Zemin golgesi: arka plan bolgesinde, beyazdan koyu pikseller -> siyah, yari saydam
shadow = np.clip((250 - w) / 60, 0, 1) * bg
alpha = np.maximum(a, shadow * 0.9)
rgb = im.copy()
# golge pikselleri: rengi koyu gri, alfa koyuluktan
m = (a < 0.5) & (shadow > 0)
rgb[m] = 40
# kenar bandinda beyaz halenin bastirilmasi: yari saydam piksellerde rengi icteki komsuya cek
band = (a > 0.02) & (a < 0.98)
inner = ndi.grey_erosion(np.where(fg[..., None], rgb, 255), size=(3, 3, 1))
rgb[band] = np.minimum(rgb[band], inner[band] + 8)
out = np.dstack([rgb, alpha * 255]).clip(0, 255).astype(np.uint8)
o = Image.fromarray(out, "RGBA")
bb = o.getchannel("A").point(lambda v: 255 if v > 6 else 0).getbbox()
o = o.crop(bb)
o.save(OUT / "urun-dekupe.png", optimize=True)
print("urun-dekupe.png", o.size, "kirpma", bb)

for f in ["7-HMI-Touch-Screen-Controls-2.png", "user-friendly-1.png", "Dual-Polishing-Etching-Units.png",
          "External-Etching-Unit.png", "Exchangeable-Electrolyte-Container.png",
          "easy-operation-5.png", "external-system.png", "Fully-Automatic-Operation-Cycle.png"]:
    p = Image.open(SRC / f).convert("RGB")
    p.save(OUT / (Path(f).stem + ".jpg"), quality=93, subsampling=0)
    print(f, p.size)
