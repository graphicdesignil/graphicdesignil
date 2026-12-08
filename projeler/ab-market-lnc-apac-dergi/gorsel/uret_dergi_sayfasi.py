#!/usr/bin/env python3
"""AB Market x LNC APAC · dergi tam sayfa (210 x 280 mm + 5 mm taşma) baskı PDF üretimi.

Tekrar üretmek için (depo kökünden):
    python3 projeler/ab-market-lnc-apac-dergi/gorsel/uret_dergi_sayfasi.py

Gereken paketler: reportlab, pymupdf, pikepdf, pillow, numpy, fonttools, uharfbuzz

Çıktılar:
    projeler/ab-market-lnc-apac-dergi/teslim/ab-market-lnc-apac-dergi-210x280.pdf  (baskı)
    projeler/ab-market-lnc-apac-dergi/teslim/onizleme.jpg                         (ekran önizleme)

Notlar:
  * Tüm metinler Jost glif konturlarından vektör path olarak çizilir (PDF'te font yok).
  * Ürün altı ince ışık çizgisi raster katmandadır (uçları alfa rampasıyla söner).
  * Toplam mürekkep (TAC) rasterlarda %300 ile sınırlanır (UCR); ürün karosu kayıpsız gömülür.
  * Vektör renkler doğrudan CMYK verilir. Raster (arka plan + ürün) FOGRA39 profiliyle
    (AB Market logo dosyasına gömülü "Coated FOGRA39 (ISO 12647-2:2004)") CMYK'ya çevrilir.
  * Ürün pikselleri yeniden örneklenmez: ürün karosu ürünün kendi piksel ızgarasında
    (240 dpi) arka planla birleştirilir; arka plan o ızgaraya örneklenir, ürün değil.
  * Logolar orijinal .ai (PDF uyumlu) sayfalarından vektör olarak yerleştirilir. LNC logosu
    RGB tanımlı olduğu için yalnızca renk değerleri FOGRA39 ile CMYK'ya çevrilir (şekil aynı).
"""
import io
import os
import re
import warnings

import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFilter

warnings.filterwarnings("ignore")
import fitz  # PyMuPDF
import pikepdf
import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from reportlab.lib.colors import CMYKColor
from reportlab.pdfgen import canvas as rl_canvas
from reportlab import rl_config

from reportlab.lib.utils import ImageReader

rl_config.useA85 = 0  # görüntüler ham DCT/Flate kalsın

# ---------------------------------------------------------------- yollar
KOK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PRJ = os.path.join(KOK, "projeler", "ab-market-lnc-apac-dergi")
VAR = os.path.join(KOK, "musteriler", "ab-market", "varliklar")
ARKA_PLAN = os.path.join(PRJ, "gorsel", "arka-plan-uretim-hatti-a.jpg")
URUN = os.path.join(VAR, "urunler", "lnc-apac", "lnc-apac-panel-gri-on.webp")
LOGO_AB = os.path.join(VAR, "logo", "ab-market-logo-dikey.ai")
LOGO_LNC = os.path.join(VAR, "partner-logolar", "lnc-logo.ai")
QR_PDF = os.path.join(VAR, "qr", "ab-market-qr-web.pdf")
FONT_DIR = os.path.join(VAR, "font")
TESLIM = os.path.join(PRJ, "teslim")
CIKTI_PDF = os.path.join(TESLIM, "ab-market-lnc-apac-dergi-210x280.pdf")
CIKTI_JPG = os.path.join(TESLIM, "onizleme.jpg")
ARA = os.path.join(PRJ, "gorsel", "_ara")  # ara dosyalar (yeniden üretilebilir)

# ---------------------------------------------------------------- ölçüler (mm)
MM = 72.0 / 25.4
W, H = 210.0, 280.0       # net
B = 5.0                   # taşma
MK = 12.0                 # medya kenarı (kesim işaretleri için)
MW, MH = W + 2 * MK, H + 2 * MK
DPI = 300
DPI_URUN = 240            # ürün karosu: ürün piksel ızgarası (1 px = 25.4/240 mm)

# ---------------------------------------------------------------- renkler (CMYK 0-1)
def cmyk(c, m, y, k):
    return CMYKColor(c / 100, m / 100, y / 100, k / 100)

SARI = cmyk(2, 9, 100, 0)          # logo gradyanı başı
KIRMIZI = cmyk(0, 99, 97, 0)       # logo gradyanı sonu
LACI = cmyk(100, 78, 18, 22)       # LNC lacivertinin bir tık koyusu (başlık / ürün adı)
GRI_METIN = cmyk(0, 0, 0, 80)     # tek kanal K80 (küçük metinde kayıt kayması riski yok)
GRI_CIZGI = cmyk(0, 0, 0, 25)     # ayraçlar ve alt çizgi, tek kanal K25
BEYAZ = cmyk(0, 0, 0, 0)
K100 = cmyk(0, 0, 0, 100)
REG = cmyk(100, 100, 100, 100)     # kesim işaretleri (registration)

# ---------------------------------------------------------------- metin (metin/sayfa-metni.md, önerilen set)
BASLIK = ["Kontrol Artık", "Tamamen Sizde."]
URUN_ADI_1 = "LNC APAC Serisi"
URUN_ADI_2 = "CNC Kontrolör"
OZELLIKLER = [
    ("Geniş Eksen Desteği", ["2 eksen pulse,", "32 eksene kadar destek."]),
    ("Esnek Entegrasyon", ["MECHATROLINK-II, RTEX,", "EtherCAT desteği."]),
    ("Size Özel Arayüz", ["Ekranı QUI Designer ile", "siz tasarlayın."]),
]
WEB = "www.abmarketotomasyon.com"

# ---------------------------------------------------------------- yerleşim (net sayfa, sol üst köşe orijinli mm)
BANT_ALT = 31.0            # üst logo bandının altı
HAT_Y, HAT_H = 31.0, 1.5   # kontrol hattı (gradyan şerit)
BASLIK_X = 12.0           # mürekkep (ilk harfin sol kenarı) hizası; LNC logosu ve QR ile aynı
BASLIK_PT = 47.0
URUN_GEN_PX = (16, 985)    # ürünün görünür piksel aralığı (yatay)
URUN_TABAN_PX = 870        # ürün tabanı (alfa > 200 son satır)
URUN_MERKEZ_X = 105.0
URUN_TABAN_Y = 181.0
OZ_UST = 197.0
TAC_MAX = 300.0           # toplam mürekkep sınırı (%)
ALT_CIZGI_Y = 244.0
QR_MM = 22.0


def X(x):  # mm (net) -> pt (medya)
    return (MK + x) * MM


def Y(y):
    return (MK + H - y) * MM


# ================================================================ metin -> vektör path
class RLPen(BasePen):
    def __init__(self, path, glyphset, ox, oy, s):
        super().__init__(glyphset)
        self.p, self.ox, self.oy, self.s = path, ox, oy, s

    def _t(self, pt):
        return self.ox + pt[0] * self.s, self.oy + pt[1] * self.s

    def _moveTo(self, pt):
        self.p.moveTo(*self._t(pt))

    def _lineTo(self, pt):
        self.p.lineTo(*self._t(pt))

    def _curveToOne(self, a, b, c):
        self.p.curveTo(*self._t(a), *self._t(b), *self._t(c))

    def _closePath(self):
        self.p.close()


class Yazi:
    def __init__(self, dosya):
        yol = os.path.join(FONT_DIR, dosya)
        self.tt = TTFont(yol)
        self.gs = self.tt.getGlyphSet()
        self.upem = self.tt["head"].unitsPerEm
        self.order = self.tt.getGlyphOrder()
        blob = hb.Blob.from_file_path(yol)
        self.hbfont = hb.Font(hb.Face(blob))

    def shape(self, text):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        buf.language = "tr"
        hb.shape(self.hbfont, buf, {"kern": True, "liga": True})
        return buf.glyph_infos, buf.glyph_positions

    def sol_bosluk(self, text, pt):
        """İlk glifin sol yan boşluğu (mm): mürekkep hizası için."""
        infos, _ = self.shape(text)
        g = self.order[infos[0].codepoint]
        return self.tt["glyf"][g].xMin * pt / self.upem / MM if hasattr(self.tt["glyf"][g], "xMin") else 0.0

    def genislik(self, text, pt, iz=0.0):
        infos, pos = self.shape(text)
        s = pt / self.upem
        return sum(p.x_advance for p in pos) * s + iz * pt / 1000 * (len(infos) - 1)

    def ciz(self, c, text, pt, x_mm, y_mm, renk, hiza="sol", iz=0.0):
        """Taban çizgisi y_mm'de, path olarak doldurur. iz: harf aralığı (1/1000 em)."""
        w = self.genislik(text, pt, iz)
        x0 = X(x_mm) - {"sol": 0, "orta": w / 2, "sag": w}[hiza]
        y0 = Y(y_mm)
        infos, pos = self.shape(text)
        s = pt / self.upem
        p = c.beginPath()
        x = x0
        for inf, ps in zip(infos, pos):
            g = self.order[inf.codepoint]
            pen = RLPen(p, self.gs, x + ps.x_offset * s, y0 + ps.y_offset * s, s)
            self.gs[g].draw(pen)
            x += ps.x_advance * s + iz * pt / 1000
        c.setFillColor(renk)
        c.drawPath(p, stroke=0, fill=1, fillMode=1)  # nonzero: Jost konturları örtüşebilir
        return w / MM


# ================================================================ raster: arka plan + ürün
def profil():
    d = fitz.open(LOGO_AB)
    for x in range(1, d.xref_length()):
        if d.xref_get_key(x, "N")[1] == "4" and d.xref_is_stream(x):
            b = d.xref_stream(x)
            if b[36:40] == b"acsp":
                return b
    raise RuntimeError("FOGRA39 profili bulunamadı")


def rgb2cmyk_im(im, icc, intent=ImageCms.Intent.PERCEPTUAL):
    srgb = ImageCms.createProfile("sRGB")
    dst = ImageCms.ImageCmsProfile(io.BytesIO(icc))
    tr = ImageCms.buildTransform(srgb, dst, "RGB", "CMYK", renderingIntent=intent)
    return ImageCms.applyTransform(im, tr)


def tac_sinirla(im, sinir=TAC_MAX):
    """Toplam mürekkebi sınırlar (UCR): fazlalık için ortak CMY payı K'ya aktarılır,
    yetmezse CMY oranlı azaltılır. Piksel geometrisi değişmez (yeniden örnekleme yok)."""
    a = np.asarray(im).astype(np.float32) / 255 * 100
    c, m, y, k = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    tac = c + m + y + k
    fazla = np.maximum(tac - sinir, 0)
    r = np.minimum.reduce([fazla / 2, np.minimum(np.minimum(c, m), y), 100 - k])
    c, m, y, k = c - r, m - r, y - r, k + r
    tac = c + m + y + k
    fazla = np.maximum(tac - sinir, 0)
    cmy = c + m + y
    olc = np.where(fazla > 0, (cmy - fazla) / np.maximum(cmy, 1e-6), 1)
    c, m, y = c * olc, m * olc, y * olc
    out = np.stack([c, m, y, k], -1) / 100 * 255
    out = np.floor(out + 0.5)
    # yuvarlama sonrası güvence
    t = out.sum(-1) / 255 * 100
    asim = t > sinir
    out[asim, :3] = np.floor(out[asim, :3] * ((sinir / 100 * 255 - out[asim, 3]) / out[asim, :3].sum(-1))[:, None])
    return Image.fromarray(out.astype(np.uint8), "CMYK")


def raster_uret(icc):
    px = lambda mm: int(round(mm / 25.4 * DPI))
    BW, BH = px(W + 2 * B), px(H + 2 * B)                # 2598 x 3425
    ux = lambda x: (x + B) / 25.4 * DPI                  # net mm -> taşma pikseli
    uy = ux

    # --- fotoğraf: genişliğe oturt, hafif blur
    foto = Image.open(ARKA_PLAN).convert("RGB")
    olc = BW * 1.06 / foto.width
    fw, fh = int(foto.width * olc), int(foto.height * olc)
    foto = foto.resize((fw, fh), Image.LANCZOS)
    ofx = (fw - BW) // 2 + int(fw * 0.02)
    ofy = int(px(14))                                    # fotoğraf ~20 mm yukarı: robot hattı ürünün iki yanında
    foto = foto.crop((ofx, ofy, ofx + BW, ofy + BH)).filter(ImageFilter.GaussianBlur(4))
    a = np.asarray(foto).astype(np.float32) / 255.0

    # --- beyaz örtü (yukarıdan aşağı) + başlık arkası sol örtü
    yy = (np.arange(BH)[:, None] / DPI * 25.4) - B       # net mm
    xx = (np.arange(BW)[None, :] / DPI * 25.4) - B
    def rampa(v, v0, v1, a0, a1):
        t = np.clip((v - v0) / (v1 - v0), 0, 1)
        t = t * t * (3 - 2 * t)
        return a0 + (a1 - a0) * t
    ort = rampa(yy, 40, 150, 0.15, 0.30)
    ort = np.maximum(ort, rampa(yy, 165, 205, 0.30, 1.0))
    sol = rampa(xx, 110, 185, 0.50, 0.0) * rampa(yy, 100, 130, 1.0, 0.0)   # başlık arkası okunurluk örtüsü
    ort = 1 - (1 - ort) * (1 - sol)
    ort = np.broadcast_to(ort, (BH, BW))
    a = a * (1 - ort[..., None]) + ort[..., None]
    # üst bant ve alt bant: saf beyaz
    a[: px(B + BANT_ALT), :] = 1.0
    a[px(B + ALT_CIZGI_Y - 4):, :] = 1.0
    zemin = Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")

    # --- ürün ölçüsü (300 dpi'da yansıma/gölge için)
    urun = Image.open(URUN).convert("RGBA")
    k_urun = DPI / DPI_URUN                               # ürün px -> zemin px
    ux0 = ux(URUN_MERKEZ_X) - (URUN_GEN_PX[0] + URUN_GEN_PX[1]) / 2 * k_urun
    uy0 = uy(URUN_TABAN_Y) - URUN_TABAN_PX * k_urun        # ürün tuvalinin sol üstü (zemin px)

    # --- yumuşak temas gölgesi
    g = Image.new("L", (BW, BH), 0)
    gd = ImageDraw.Draw(g)
    gx0 = ux0 + URUN_GEN_PX[0] * k_urun
    gx1 = ux0 + URUN_GEN_PX[1] * k_urun
    gy = uy(URUN_TABAN_Y)
    gd.ellipse([gx0 + 20, gy - 14, gx1 - 20, gy + 22], fill=120)
    g = g.filter(ImageFilter.GaussianBlur(22))
    gd2 = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(gd2).rectangle([gx0 + 30, gy - 4, gx1 - 30, gy + 4], fill=150)
    g = Image.fromarray(np.maximum(np.asarray(g), np.asarray(gd2.filter(ImageFilter.GaussianBlur(5)))))
    golge_renk = Image.new("RGB", (BW, BH), (70, 74, 80))
    zemin = Image.composite(golge_renk, zemin, g)

    # --- zemin yansıması (yansıma görüntüsü; ürünün kendisi değil)
    yan = urun.crop((0, 0, 1000, URUN_TABAN_PX)).transpose(Image.FLIP_TOP_BOTTOM)
    yan = yan.resize((int(1000 * k_urun), int(URUN_TABAN_PX * k_urun)), Image.LANCZOS)
    yan = yan.filter(ImageFilter.GaussianBlur(2.5))
    al = np.asarray(yan.split()[-1]).astype(np.float32)
    boy = px(24)
    t = np.clip(np.arange(yan.height) / boy, 0, 1)
    al = al * (0.20 * (1 - t) ** 1.6)[:, None]
    yan.putalpha(Image.fromarray(al.astype(np.uint8)))
    zemin.paste(yan.convert("RGB"), (int(round(ux0)), int(round(uy(URUN_TABAN_Y) + 3))), yan.split()[-1])

    # --- ürün altı ışık (logo gradyanı, yumuşak hale) — ince net çizgi vektör olarak ayrıca çizilir
    isik = np.zeros((BH, BW), np.float32)
    hl = Image.new("L", (BW, BH), 0)
    ImageDraw.Draw(hl).rectangle([gx0 - 40, gy + 4, gx1 + 40, gy + 14], fill=255)
    hl = np.asarray(hl.filter(ImageFilter.GaussianBlur(14))).astype(np.float32) / 255 * 0.40
    tx = np.clip((np.arange(BW) - (gx0 - 40)) / ((gx1 + 40) - (gx0 - 40)), 0, 1)
    sari, kir = np.array([255, 213, 0], np.float32), np.array([227, 10, 23], np.float32)
    renk = sari[None, :] * (1 - tx[:, None]) + kir[None, :] * tx[:, None]   # BW x 3
    z = np.asarray(zemin).astype(np.float32)
    z = z * (1 - hl[..., None]) + renk[None, :, :] * hl[..., None]
    # ince ışık çizgisi (0,35 mm): gx0+2 mm … gx1-2 mm, uçlarda 7 mm alfa rampası (beyaz uç yok)
    cx0, cx1 = gx0 + px(2), gx1 - px(2)
    xs = np.arange(BW, dtype=np.float32)
    ax = np.clip(np.minimum(xs - cx0, cx1 - xs) / px(7), 0, 1)
    ax = ax * ax * (3 - 2 * ax)
    tc = np.clip((xs - cx0) / (cx1 - cx0), 0, 1)
    renk2 = sari[None, :] * (1 - tc[:, None]) + kir[None, :] * tc[:, None]
    ly0 = gy + px(0.45)
    for r in range(int(ly0) - 1, int(ly0 + px(0.35)) + 2):
        kap = np.clip(min(r + 1, ly0 + px(0.35)) - max(r, ly0), 0, 1)   # dikey kenar yumuşatma
        if kap <= 0:
            continue
        aa = (ax * kap)[:, None]
        z[r] = z[r] * (1 - aa) + renk2 * aa
    zemin = Image.fromarray(np.clip(z, 0, 255).astype(np.uint8), "RGB")

    # --- ürün karosu: ürün piksel ızgarasında (240 dpi) zemin örneklenir, ürün olduğu gibi kalır
    bx0, by0, bx1, by1 = urun.getbbox()
    bx0, by0, bx1, by1 = bx0 - 2, by0 - 2, bx1 + 2, by1 + 2
    kw, kh = bx1 - bx0, by1 - by0
    # karo pikseli (i,j) -> zemin pikseli: ux0 + (bx0+i)*k, uy0 + (by0+j)*k
    zx0 = ux0 + bx0 * k_urun
    zy0 = uy0 + by0 * k_urun
    zemin_karo = zemin.transform((kw, kh), Image.AFFINE,
                                 (k_urun, 0, zx0 + 0.5 * k_urun - 0.5, 0, k_urun, zy0 + 0.5 * k_urun - 0.5),
                                 resample=Image.BICUBIC)
    urun_karo = urun.crop((bx0, by0, bx1, by1))
    karo = zemin_karo.copy()
    karo.paste(urun_karo.convert("RGB"), (0, 0), urun_karo.split()[-1])
    # karo konumu (net mm)
    karo_mm = ((zx0 / DPI * 25.4) - B, (zy0 / DPI * 25.4) - B, kw / DPI_URUN * 25.4, kh / DPI_URUN * 25.4)

    os.makedirs(ARA, exist_ok=True)
    zemin_c = rgb2cmyk_im(zemin, icc)
    karo_c = rgb2cmyk_im(karo, icc)
    # saf beyaz -> mürekkepsiz garantisi
    zemin_c = tac_sinirla(zemin_c)
    karo_c = tac_sinirla(karo_c)
    zc = np.asarray(zemin_c).copy()
    zc[(np.asarray(zemin) >= 254).all(-1)] = 0
    zemin_c = Image.fromarray(zc, "CMYK")
    zemin_c.save(os.path.join(ARA, "zemin-cmyk.tif"), compression="tiff_lzw", dpi=(DPI, DPI))
    karo_c.save(os.path.join(ARA, "urun-karo-cmyk.tif"), compression="tiff_lzw", dpi=(DPI_URUN, DPI_URUN))
    zemin.save(os.path.join(ARA, "zemin-rgb-kontrol.jpg"), quality=90)
    return zemin_c, karo_c, karo_mm, (gx0 / DPI * 25.4 - B, gx1 / DPI * 25.4 - B)


# ================================================================ ikonlar (kendi çizimimiz, dolu poligonlar)
def daire(cx, cy, r, ccw=True, n=72):
    pts = [(cx + r * np.cos(2 * np.pi * i / n), cy + r * np.sin(2 * np.pi * i / n)) for i in range(n)]
    return pts if ccw else pts[::-1]


def cizgi(x0, y0, x1, y1, w):
    dx, dy = x1 - x0, y1 - y0
    L = (dx * dx + dy * dy) ** 0.5
    nx, ny = -dy / L * w / 2, dx / L * w / 2
    ex, ey = dx / L * w / 2, dy / L * w / 2   # uç uzatma (kare uç)
    pts = [(x0 - ex + nx, y0 - ey + ny), (x0 - ex - nx, y0 - ey - ny),
           (x1 + ex - nx, y1 + ey - ny), (x1 + ex + nx, y1 + ey + ny)]
    return ccw_yap(pts)


def ccw_yap(pts):
    a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
    return pts if a > 0 else pts[::-1]


def halka(cx, cy, r, w):
    return [daire(cx, cy, r + w / 2, True), daire(cx, cy, r - w / 2, False)]


def kutu(x0, y0, x1, y1, w, r=0.0):
    """Çerçeve (yuvarlak köşeli) — dış CCW, iç CW."""
    def yr(x0, y0, x1, y1, r, ccw):
        pts = []
        if r <= 0:
            pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        else:
            for (cx, cy, a0) in ((x1 - r, y0 + r, -90), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180)):
                for i in range(13):
                    a = np.radians(a0 + 90 * i / 12)
                    pts.append((cx + r * np.cos(a), cy + r * np.sin(a)))
        return pts if ccw else pts[::-1]
    return [yr(x0 - w / 2, y0 - w / 2, x1 + w / 2, y1 + w / 2, r + w / 2 if r else 0, True),
            yr(x0 + w / 2, y0 + w / 2, x1 - w / 2, y1 - w / 2, max(r - w / 2, 0) if r else 0, False)]


def ucgen(p0, p1, p2):
    return ccw_yap([p0, p1, p2])


def ikon_sekilleri(tip, s=1.0):
    """10 x 10 birimlik kutuda, y yukarı. Çizgi kalınlığı w."""
    w = 0.55
    S = []
    if tip == 0:  # eksen üçlüsü: X, Y, Z ve çoklu eksen yayı
        o = (3.6, 3.2)
        S.append(cizgi(o[0], o[1], o[0], 9.0, w))           # Z
        S.append(cizgi(o[0], o[1], 9.4, o[1], w))           # X
        S.append(cizgi(o[0], o[1], 0.9, 0.5, w))            # Y (derinlik)
        S.append(ucgen((o[0] - 0.75, 8.6), (o[0] + 0.75, 8.6), (o[0], 10.0)))
        S.append(ucgen((9.0, o[1] - 0.75), (9.0, o[1] + 0.75), (10.4, o[1])))
        S.append(ucgen((0.35, 1.35), (1.55, 0.15), (0.2, -0.1)))
        S += halka(o[0], o[1], 0.75, w)
        # dönme yayı (ek eksenler)
        n = 30
        dis, ic = [], []
        for i in range(n + 1):
            a = np.radians(15 + 60 * i / n)
            dis.append((o[0] + 3.6 * np.cos(a), o[1] + 3.6 * np.sin(a)))
            ic.append((o[0] + (3.6 - w) * np.cos(a), o[1] + (3.6 - w) * np.sin(a)))
        S.append(ccw_yap(dis + ic[::-1]))
    elif tip == 1:  # entegrasyon: merkez modül + 4 bağlantı düğümü
        S += kutu(3.6, 3.6, 6.4, 6.4, w, 0.5)
        dug = [(1.3, 8.7), (8.7, 8.7), (1.3, 1.3), (8.7, 1.3)]
        for (x, y) in dug:
            S += halka(x, y, 1.0, w)
            cx = 3.6 if x < 5 else 6.4
            cy = 3.6 if y < 5 else 6.4
            k = 1.0 / np.sqrt(2)
            sx = x + (k if x < 5 else -k) * 1.0
            sy = y + (k if y < 5 else -k) * 1.0
            S.append(cizgi(sx, sy, cx, cy, w))
    elif tip == 2:  # özel arayüz: ekran + bloklar + imleç
        S += kutu(0.4, 1.6, 9.6, 8.6, w, 0.6)
        S.append(cizgi(0.4, 7.2, 9.6, 7.2, w * 0.8))
        S += kutu(1.7, 3.0, 4.3, 5.9, w * 0.8, 0.2)
        S.append(cizgi(5.4, 5.8, 8.3, 5.8, w * 0.8))
        S.append(cizgi(5.4, 4.5, 7.4, 4.5, w * 0.8))
        S.append(cizgi(3.0, 0.4, 7.0, 0.4, w))             # ayak
        # imleç (dolu ok)
        S.append(ccw_yap([(6.9, 3.9), (6.9, 0.0 + 0.6), (7.75, 1.35), (8.5, 0.05), (9.05, 0.35),
                          (8.3, 1.65), (9.35, 1.75)]))
    return S


def ikon_ciz(c, tip, cx_mm, ust_mm, boy_mm):
    s = boy_mm / 10.0
    x0 = X(cx_mm - boy_mm / 2)
    y0 = Y(ust_mm + boy_mm)
    p = c.beginPath()
    for poly in ikon_sekilleri(tip):
        p.moveTo(x0 + poly[0][0] * s * MM, y0 + poly[0][1] * s * MM)
        for (x, y) in poly[1:]:
            p.lineTo(x0 + x * s * MM, y0 + y * s * MM)
        p.close()
    c.saveState()
    c.clipPath(p, stroke=0, fill=0, fillMode=1)  # nonzero
    gen = 10.4 * s * MM
    c.linearGradient(x0 - 0.2 * gen, 0, x0 + gen, 0, (SARI, KIRMIZI), extend=True)
    c.restoreState()


# ================================================================ LNC logosu: RGB -> CMYK (yalnız renk)
def lnc_cmyk(icc):
    srgb = ImageCms.createProfile("sRGB")
    dst = ImageCms.ImageCmsProfile(io.BytesIO(icc))
    tr = ImageCms.buildTransform(srgb, dst, "RGB", "CMYK",
                                 renderingIntent=ImageCms.Intent.RELATIVE_COLORIMETRIC,
                                 flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
    d = fitz.open(LOGO_LNC)
    pg = d[0]
    xr = pg.get_contents()
    eslem = {}

    def cv(m):
        r, g, b = (float(m.group(i)) for i in (1, 2, 3))
        key = (r, g, b)
        if key not in eslem:
            im = Image.new("RGB", (1, 1), tuple(int(round(v * 255)) for v in key))
            cc = ImageCms.applyTransform(im, tr).getpixel((0, 0))
            eslem[key] = tuple(round(v / 255, 3) for v in cc)
        c_, m_, y_, k_ = eslem[key]
        op = "k" if m.group(4) == "rg" else "K"
        return f"{c_} {m_} {y_} {k_} {op}"

    num = r"(-?\d*\.?\d+)"
    for x in xr:
        s = d.xref_stream(x).decode("latin1")
        s2 = re.sub(num + r"\s+" + num + r"\s+" + num + r"\s+(rg|RG)\b", cv, s)
        d.update_stream(x, s2.encode("latin1"))
    out = os.path.join(ARA, "lnc-logo-cmyk.pdf")
    d.save(out, garbage=3, deflate=True)
    return out, eslem


# ================================================================ ana akış
def main():
    os.makedirs(TESLIM, exist_ok=True)
    os.makedirs(ARA, exist_ok=True)
    icc = profil()
    zemin_c, karo_c, karo_mm, isik_x = raster_uret(icc)

    bold = Yazi("Jost-ExtraBold.ttf")
    semi = Yazi("Jost-Bold.ttf")
    med = Yazi("Jost-Medium.ttf")
    reg = Yazi("Jost-Regular.ttf")

    taban = os.path.join(ARA, "taban.pdf")
    c = rl_canvas.Canvas(taban, pagesize=(MW * MM, MH * MM), pageCompression=1)
    c.setTitle("AB Market x LNC APAC - dergi tam sayfa 210x280")
    c.setAuthor("AB Market")

    # --- raster katmanlar (CMYK JPEG, yüksek kalite)
    def jpg(im, ad):
        yol = os.path.join(ARA, ad)
        im.save(yol, "JPEG", quality=95, subsampling=0, dpi=(DPI, DPI))
        return yol
    c.drawImage(jpg(zemin_c, "zemin-cmyk.jpg"), X(-B), Y(H + B), (W + 2 * B) * MM, (H + 2 * B) * MM)
    kx, ky, kw, kh = karo_mm
    # ürün karosu kayıpsız (Flate): JPEG kaybı TAC sınırını aşmasın
    c.drawImage(ImageReader(karo_c), X(kx), Y(ky + kh), kw * MM, kh * MM)

    # --- kontrol hattı: taşmadan taşmaya gradyan şerit
    c.saveState()
    p = c.beginPath()
    p.rect(X(-B), Y(HAT_Y + HAT_H), (W + 2 * B) * MM, HAT_H * MM)
    c.clipPath(p, stroke=0, fill=0)
    c.linearGradient(X(-B), 0, X(W + B), 0, (SARI, KIRMIZI), extend=True)
    c.restoreState()

    # --- başlık + ürün adı
    satir = BASLIK_PT * 0.3528 * 1.02
    y1 = 54.0
    bold.ciz(c, BASLIK[0], BASLIK_PT, BASLIK_X - bold.sol_bosluk(BASLIK[0], BASLIK_PT), y1, LACI, iz=-8)
    bold.ciz(c, BASLIK[1], BASLIK_PT, BASLIK_X - bold.sol_bosluk(BASLIK[1], BASLIK_PT), y1 + satir, LACI, iz=-8)
    ad_pt = 21.0
    ya = y1 + satir + 15.5
    semi.ciz(c, URUN_ADI_1, ad_pt, BASLIK_X - semi.sol_bosluk(URUN_ADI_1, ad_pt), ya, LACI)
    semi.ciz(c, URUN_ADI_2, ad_pt, BASLIK_X - semi.sol_bosluk(URUN_ADI_2, ad_pt), ya + ad_pt * 0.3528 * 1.18, KIRMIZI)

    # ürün altı ince ışık çizgisi raster katmanda (uçları alfa rampasıyla söner)

    # --- 3 özellik
    sut = [W / 2 - 63.0, W / 2, W / 2 + 63.0]
    for i, (bas, acik) in enumerate(OZELLIKLER):
        cx = sut[i]
        ikon_ciz(c, i, cx, OZ_UST, 14.0)
        semi.ciz(c, bas, 12.5, cx, OZ_UST + 23.5, LACI, hiza="orta")
        for j, s in enumerate(acik):
            med.ciz(c, s, 10.0, cx, OZ_UST + 30.5 + j * 4.7, GRI_METIN, hiza="orta")
    c.setStrokeColor(GRI_CIZGI)
    c.setLineWidth(0.5)
    for xd in (W / 2 - 31.5, W / 2 + 31.5):
        c.line(X(xd), Y(OZ_UST + 1), X(xd), Y(OZ_UST + 37))

    # --- alt bant: ince çizgi, QR, web
    c.setLineWidth(0.5)
    c.line(X(12), Y(ALT_CIZGI_Y), X(W - 12), Y(ALT_CIZGI_Y))
    qd = fitz.open(QR_PDF)
    qp = qd[0]
    qs = QR_MM / (qp.rect.width / MM)
    qx, qy = 12.0, H - 12.0 - QR_MM   # sol alt, kesimden 12 mm içeride
    c.setFillColor(K100)
    pth = c.beginPath()
    for dr in qp.get_drawings():
        for it in dr["items"]:
            if it[0] == "re":
                r = it[1]
                pth.rect(X(qx) + r.x0 * qs, Y(qy) - r.y1 * qs, r.width * qs, r.height * qs)
            elif it[0] == "qu":
                q = it[1]
                pth.rect(X(qx) + q.rect.x0 * qs, Y(qy) - q.rect.y1 * qs, q.rect.width * qs, q.rect.height * qs)
            else:
                raise RuntimeError("QR: beklenmeyen öğe " + it[0])
    c.drawPath(pth, stroke=0, fill=1, fillMode=1)
    tx = qx + QR_MM + 6.0
    med.ciz(c, WEB, 14.0, tx, qy + QR_MM / 2 + 1.7, LACI)

    # --- kesim işaretleri (taşma dışında, 5–11 mm)
    c.setStrokeColor(REG)
    c.setLineWidth(0.25)
    for (x, y) in ((0, 0), (W, 0), (0, H), (W, H)):
        sx = -1 if x == 0 else 1
        sy = -1 if y == 0 else 1
        c.line(X(x + sx * (B + 0.0)), Y(y), X(x + sx * (B + 6)), Y(y))
        c.line(X(x), Y(y + sy * B), X(x), Y(y + sy * (B + 6)))
    c.showPage()
    c.save()

    # ------------------------------------------------ logolar (vektör) + kutular
    lnc_yol, eslem = lnc_cmyk(icc)
    doc = fitz.open(taban)
    pg = doc[0]
    fz = lambda x0, y0, x1, y1: fitz.Rect((MK + x0) * MM, (MK + y0) * MM, (MK + x1) * MM, (MK + y1) * MM)

    ab = fitz.open(LOGO_AB)
    ab_clip = fitz.Rect(150.17, 822.047 - 480.6, 473.18, 822.047 - 341.2)   # ArtBox (fitz koordinatı)
    ab_oran = ab_clip.width / ab_clip.height
    lnc = fitz.open(lnc_yol)
    lnc_clip = fitz.Rect(37.2, 50.4, 1456.7, 691.4)
    lnc_oran = lnc_clip.width / lnc_clip.height

    # üst bant: LNC sol, AB Market sağ (kesimden ≥ 10 mm)
    lh = 15.0
    pg.show_pdf_page(fz(12, 10.5, 12 + lh * lnc_oran, 10.5 + lh), lnc, 0, clip=lnc_clip)
    ah = 14.0
    pg.show_pdf_page(fz(W - 12 - ah * ab_oran, 10.0, W - 12, 10.0 + ah), ab, 0, clip=ab_clip)
    # alt bant: AB Market büyük, sağ alt
    ah2 = 21.0
    pg.show_pdf_page(fz(W - 12 - ah2 * ab_oran, H - 12 - ah2, W - 12, H - 12), ab, 0, clip=ab_clip)

    pg.set_trimbox(fz(0, 0, W, H))
    pg.set_bleedbox(fz(-B, -B, W + B, H + B))
    tmp = os.path.join(ARA, "logolu.pdf")
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()

    # ------------------------------------------------ OutputIntent (FOGRA39) + kutu doğrulaması
    pdf = pikepdf.open(tmp)
    # reportlab'ın sayfa başına eklediği kullanılmayan Helvetica tanımını temizle (PDF'te hiç font kalmasın)
    sayfa = pdf.pages[0]
    for cs in (sayfa.obj.Contents if isinstance(sayfa.obj.Contents, pikepdf.Array) else [sayfa.obj.Contents]):
        veri = cs.read_bytes()
        yeni = re.sub(rb"BT\s*/F\d+\s+[\d.]+\s+Tf\s+[\d.]+\s+TL\s*ET", b"", veri)
        if yeni != veri:
            cs.write(yeni)
    if "/Font" in sayfa.obj.Resources:
        del sayfa.obj.Resources["/Font"]
    icc_s = pikepdf.Stream(pdf, icc)
    icc_s["/N"] = 4
    oi = pikepdf.Dictionary(Type=pikepdf.Name.OutputIntent, S=pikepdf.Name.GTS_PDFX,
                            OutputConditionIdentifier="FOGRA39",
                            RegistryName="http://www.color.org",
                            Info="Coated FOGRA39 (ISO 12647-2:2004)",
                            DestOutputProfile=icc_s)
    pdf.Root.OutputIntents = pikepdf.Array([oi])
    pdf.save(CIKTI_PDF)
    pdf.close()

    # ------------------------------------------------ önizleme (kesim çizgisiz, net alan)
    fitz.TOOLS.set_icc(True)
    d = fitz.open(CIKTI_PDF)
    p0 = d[0]
    p0.set_cropbox(p0.trimbox)
    zoom = 1500 / p0.rect.height
    pix = p0.get_pixmap(matrix=fitz.Matrix(zoom, zoom), colorspace=fitz.csRGB, alpha=False)
    Image.frombytes("RGB", (pix.width, pix.height), pix.samples).save(CIKTI_JPG, quality=92)
    print("LNC renk eşlemesi (RGB -> CMYK):", eslem)
    print("ürün karosu (mm):", karo_mm, "ürün etkin çözünürlük:", DPI_URUN, "dpi")
    print("Tamam:", CIKTI_PDF, CIKTI_JPG)


if __name__ == "__main__":
    main()
