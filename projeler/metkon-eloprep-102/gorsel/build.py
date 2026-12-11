#!/usr/bin/env python3
"""Metkon ELOPREP 102 urun carousel'i: 3 kare, beyaz zemin, STANDART SABLON (Velox.ai ornegi).

Sablon (musteriler/metkon/kurallar.md, "STANDART SABLON (beyaz zemin)"):
sol kenarda kirmizi dikey blok (x 0-39, y 23-152), x 62'den baslayan iki satirli kirmizi Stencil baslik
(49 pt ust satir + 64,6 pt ana satir), 32 pt siyah govde, 8 pt kirmizi L cerceve (sag dikey x 991,
y 107-927; alt yatay y 927), sagdan tasan acik gri kure filigrani, renkli logo sol altta.
Kareler arasi dolasan cizgi yok: her kare kendi L cercevesiyle tamamlanir.
Birimler pt (SVG viewBox 0 0 1080 1080). Gorseller img/ altinda (hazirla.py).

Kullanim:  python3 hazirla.py && python3 build.py   ->  carousel.html
"""
import cmath
import math
import random
import re
from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / "musteriler/metkon/varliklar/fonts"
LOGO_DIR = ROOT / "musteriler/metkon/varliklar"

# --- Marka degerleri (musteriler/metkon/kurallar.md) -------------------------
RED = "#F20000"
WHITE = "#FFFFFF"
BLACK = "#1D1D1B"
INK = "#2B3340"       # illustrasyon cizgisi (referanstaki koyu arduvaz)
MICRO = "#D5DCE4"     # daire ici acik gri-mavi (referans)
WATER = "#EDEDED"     # kure filigrani
NOTE = "#6B6E78"      # "Illustration not to scale" notu (beyazda 5.2:1)
N = 3
LINE_W = 8
M = 64
FRAME_R = 991
FRAME_T = 107
FRAME_B = 927

F_STENCIL = "Mic32NewStencil-Bold-TT.ttf"
F_BOLD = "Mic_32_New_Rounded_W00_Bold.ttf"
F_LIGHT = "Mic_32_New_Rounded_W00_Light.ttf"
F_LIGHT_IT = "Mic_32_New_Rounded_W00_Light_It.ttf"
CAP = 0.676           # uc fontta da sCapHeight = 676 / 1000

_fonts = {}


def font(name):
    if name not in _fonts:
        t_ = TTFont(FONTS / name)
        _fonts[name] = (t_.getBestCmap(), t_["hmtx"], t_["head"].unitsPerEm)
    return _fonts[name]


def text_w(s, fname, size):
    cm, hm, upm = font(fname)
    missing = [c for c in s if ord(c) not in cm]
    assert not missing, (fname, missing)  # fontta olmayan karakter -> yedek font gomulur
    return sum(hm[cm[ord(c)]][0] for c in s) * size / upm


def wrap(s, fname, size, maxw):
    lines, cur = [], ""
    for w in s.split(" "):
        t_ = (cur + " " + w).strip()
        if cur and text_w(t_, fname, size) > maxw:
            words = cur.split(" ")
            # tek harfli kelime ("A", "a", "I") satir sonunda kalmaz: sonraki satira gecer
            if len(words) > 1 and len(words[-1]) == 1 and words[-1].isalpha():
                lines.append(" ".join(words[:-1]))
                cur = words[-1] + " " + w
            else:
                lines.append(cur)
                cur = w
        else:
            cur = t_
    lines.append(cur)
    return lines


def wrap_dengeli(s, fname, size, maxw):
    """Greedy ile ayni satir sayisini veren en dar genislikte kirar: yetim kelime kalmaz."""
    n = len(wrap(s, fname, size, maxw))
    lo, hi = 50, maxw
    while hi - lo > 1:
        mid = (lo + hi) / 2
        if len(wrap(s, fname, size, mid)) <= n:
            hi = mid
        else:
            lo = mid
    out = wrap(s, fname, size, hi)
    assert all(" " in ln for ln in out[1:]) or len(out) == 1, out  # tek kelimelik satir yok
    assert not any(len(ln.split(" ")[-1]) == 1 and ln.split(" ")[-1].isalpha() for ln in out[:-1]), out
    return out


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


CLS_FONT = {"stencil": F_STENCIL, "bold": F_BOLD, "light": F_LIGHT, "lightit": F_LIGHT_IT}

# Icerik kutulari: kure filigrani bu kutulara (+ pay) binmez. Her kare basinda sifirlanir.
BOXES = []


def add_box(x0, y0, x1, y1):
    BOXES.append((min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)))


def _text_box(x, y, w, size, anchor, nlines=1, lh=0):
    x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
    add_box(x0, y - 0.75 * size, x0 + w, y + (nlines - 1) * lh + 0.25 * size)


def text_block(lines, x, y, size, lh, cls, fill, anchor="start"):
    """Cok satirli SVG metni. y = ilk satirin taban cizgisi."""
    w = max(text_w(ln, CLS_FONT[cls], size) for ln in lines)
    _text_box(x, y, w, size, anchor, len(lines), lh)
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    out = [f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}"{a}>']
    for i, ln in enumerate(lines):
        dy = 0 if i == 0 else lh
        out.append(f'<tspan x="{x:.2f}" dy="{dy:.2f}">{esc(ln)}</tspan>')
    out.append("</text>")
    return "".join(out)


def t(x, y, s, size, cls, fill=BLACK, anchor="start"):
    _text_box(x, y, text_w(s, CLS_FONT[cls], size), size, anchor)
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    return (f'<text class="{cls}" x="{x:.2f}" y="{y:.2f}" font-size="{size}" fill="{fill}"{a}>'
            f"{esc(s)}</text>")


# --- Logo ---------------------------------------------------------------------
def logo(variant="renkli"):
    """Logo, kurallardaki konumda: sol alt, ~x 105 -> 470, y 945 -> 1054."""
    svg = (LOGO_DIR / f"metkon-logo-{variant}.svg").read_text()
    inner = re.sub(r"^.*?<svg[^>]*>", "", svg, flags=re.S)
    inner = re.sub(r"</svg>\s*$", "", inner.strip())
    s = 0.95
    tx, ty = 112 - 7.5 * s, 963 - 18 * s
    add_box(tx, ty, tx + 385 * s, ty + 115 * s)
    return (f'<g id="logo-{variant}" transform="translate({tx:.2f} {ty:.2f}) scale({s})">'
            f"{inner}</g>")


# --- Imza oge: logodaki noktali kureden turetilen acik gri filigran ---------------
def sphere_watermark(cx, cy, R, step=17, rmax=0.1, tilt=-22, spin=8, keep=(), pad=12):
    """Kure yuzeyindeki noktalar elips olarak izdusurulur (kenara yaklastikca yassilasir).
    keep: metin/illustrasyon kutulari; bu kutulara (pad payiyla) degen noktalar cizilmez."""
    out = [f'<g class="kure-filigran" fill="{WATER}">']
    tl = math.radians(tilt)
    for lat in range(-80, 81, step):
        n = max(1, round(360 / step * math.cos(math.radians(lat))))
        for j in range(n):
            lon = 360 * j / n + spin + (step / 2 if (lat // step) % 2 else 0)
            la, lo = math.radians(lat), math.radians(lon)
            x, y, z = math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)
            y, z = y * math.cos(tl) - z * math.sin(tl), y * math.sin(tl) + z * math.cos(tl)
            if z <= 0.04:
                continue
            px, py = cx + R * x, cy - R * y
            r = R * rmax * math.cos(la) ** 0.3
            if any(px + r + pad > a and px - r - pad < c_ and py + r + pad > b and py - r - pad < d
                   for a, b, c_, d in keep):
                continue
            rho = math.hypot(x, y)
            ang = math.degrees(math.atan2(-y, x)) if rho > 1e-6 else 0
            out.append(f'<ellipse cx="{px:.1f}" cy="{py:.1f}" rx="{r * z:.1f}" ry="{r:.1f}" '
                       f'transform="rotate({ang:.1f} {px:.1f} {py:.1f})"/>')
    out.append("</g>")
    return "".join(out)




# --- ELOPREP 102 ----------------------------------------------------------------------
import segno  # noqa: E402
from PIL import Image  # noqa: E402

NAME = "metkon-eloprep-102"
ANTRASIT = "#3A3D49"
LGRAY = "#DADADA"
QR_URL = ("https://www.metkon.com/products/grinding-polishing/grinding-polishing-equipment/"
          "electrolytic-polishing/eloprep-102/")
PX_PER_PT = 2000 / 1080
MAX_UP = 1.3
UPSCALE = {}        # rapor: gorsel -> buyutme orani (2000 px teslimde)

KURE = "%%KURE%%"
KURE_AYAR = {1: (1120, 520, 560, 8), 2: (1120, 540, 560, 20), 3: (1120, 520, 560, 30)}


def bg():
    return [f'<rect width="1080" height="1080" fill="{WHITE}"/>', KURE]


def kure(k):
    cx, cy, R, spin = KURE_AYAR[k]
    return sphere_watermark(cx, cy, R, spin=spin, keep=list(BOXES))


def title(top, main, top_size=49, main_size=64.6):
    """Sablon basligi: sol kenarda kirmizi dikey blok + iki satir kirmizi Stencil (x 62)."""
    assert text_w(top, F_STENCIL, top_size) < 991 - 62, top
    assert text_w(main, F_STENCIL, main_size) < 991 - 62, main
    return [f'<rect class="kirmizi-blok" x="0" y="23" width="39" height="129" fill="{RED}"/>',
            t(62, 78, top, top_size, "stencil", RED),
            t(62 - main_size * 0.02, 151, main, main_size, "stencil", RED)]


def frame(pts):
    return (f'<path class="cerceve" d="{_d(pts)}" fill="none" stroke="{RED}" stroke-width="{LINE_W}" '
            f'stroke-linejoin="miter" stroke-miterlimit="4" stroke-linecap="butt"/>')


def _n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _d(pts):
    return "M" + " L".join(f"{_n(x)} {_n(y)}" for x, y in pts)


L_STD = [(M, FRAME_B), (FRAME_R, FRAME_B), (FRAME_R, FRAME_T)]


def photo(name, x, y, w, h, fx=0.5, fy=0.5, zoom=1.0, cid=None, box=True):
    """Kirpilmis fotograf (cover). Buyutme 2000 px teslimde en fazla 1,3x olur (assert)."""
    pw, ph = Image.open(HERE / "img" / name).size
    s = max(w / pw, h / ph) * zoom
    up = s * PX_PER_PT
    assert up <= MAX_UP + 1e-6, (name, round(up, 3))
    UPSCALE[name] = max(UPSCALE.get(name, 0), round(up, 3))
    iw, ih = pw * s, ph * s
    ix, iy = x - (iw - w) * fx, y - (ih - h) * fy
    cid = cid or "kirp-" + re.sub(r"[^a-z0-9]+", "-", name.lower())
    if box:
        add_box(x, y, x + w, y + h)
    return (f'<clipPath id="{cid}"><rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}"/></clipPath>'
            f'<image href="img/{name}" x="{ix:.2f}" y="{iy:.2f}" width="{iw:.2f}" height="{ih:.2f}" '
            f'preserveAspectRatio="none" clip-path="url(#{cid})"/>')


def product(x, y_bottom, w):
    """Dekupe urun (beyaz zemin yumusak alfa ile cikarildi), alt kenari y_bottom'da."""
    pw, ph = Image.open(HERE / "img/urun-dekupe.png").size
    s = w / pw
    up = s * PX_PER_PT
    assert up <= MAX_UP + 1e-6, up
    UPSCALE["urun-dekupe.png"] = max(UPSCALE.get("urun-dekupe.png", 0), round(up, 3))
    h = ph * s
    y = y_bottom - h
    # filigran yalnizca urun govdesinin arkasindan temizlenir (ust sol kosedeki bos alan haric)
    # filigran urunun arkasinda kalir (urun opak); kutu eklenmez
    return (f'<image id="urun-dekupe" href="img/urun-dekupe.png" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" '
            f'height="{h:.2f}" preserveAspectRatio="none"/>'), (x, y, x + w, y_bottom)


def bullets(items, x, y, colw, size=28, lh=33, gap=18, cols=2, colgap=34, cls="light"):
    """Kirmizi madde imli liste, satir-oncelikli 2 sutun. Donus: (svg, alt y)."""
    out = []
    tx_off = 28
    rows = [items[i:i + cols] for i in range(0, len(items), cols)]
    yy = y
    for row in rows:
        hmax = 0
        for c, it in enumerate(row):
            cx = x + c * (colw + colgap)
            lines = wrap_dengeli(it, CLS_FONT[cls], size, colw - tx_off)
            out.append(f'<circle cx="{cx + 7:.2f}" cy="{yy - CAP * size / 2:.2f}" r="7" fill="{RED}"/>')
            out.append(text_block(lines, cx + tx_off, yy, size, lh, cls, BLACK))
            hmax = max(hmax, len(lines))
        yy += (hmax - 1) * lh + lh + gap
    return "".join(out), yy - lh - gap


# --- K1 ---------------------------------------------------------------------------
def diagram(x0, y0):
    """Elektroliz semasi: guc kaynagi (0-120 V), anot numune (+), katot (-). Siyah cizgi, kirmizi vurgu."""
    sw = 3
    g = [f'<g id="elektroliz-diyagrami">']
    # guc kaynagi
    bx, by, bw, bh = x0, y0 + 22, 140, 50
    g.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="{WHITE}" stroke="{BLACK}" stroke-width="{sw}"/>')
    g.append(t(bx + bw / 2, by + bh / 2 + CAP * 26 / 2, "0–120 V", 26, "bold", BLACK, "middle"))
    # beher
    kx0, kx1, ky0, ky1 = x0 + 250, x0 + 520, y0 + 50, y0 + 150
    lvl = ky0 + 20
    r = 16
    wave = " ".join(f"Q{kx0 + 6 + (i + 0.5) * (kx1 - kx0 - 12) / 8:.1f} {lvl + (5 if i % 2 else -5):.1f} "
                    f"{kx0 + 6 + (i + 1) * (kx1 - kx0 - 12) / 8:.1f} {lvl:.1f}" for i in range(8))
    g.append(f'<path d="M{kx0 + 6} {lvl} {wave} L{kx1 - 6} {ky1 - r} Q{kx1 - 6} {ky1 - 6} {kx1 - r} {ky1 - 6} '
             f'L{kx0 + r} {ky1 - 6} Q{kx0 + 6} {ky1 - 6} {kx0 + 6} {ky1 - r} Z" fill="{MICRO}"/>')
    g.append(f'<path d="M{kx0 + 6} {lvl} {wave}" fill="none" stroke="{INK}" stroke-width="2"/>')
    g.append(f'<path d="M{kx0} {ky0} L{kx0} {ky1 - r} Q{kx0} {ky1} {kx0 + r} {ky1} L{kx1 - r} {ky1} '
             f'Q{kx1} {ky1} {kx1} {ky1 - r} L{kx1} {ky0}" fill="none" stroke="{BLACK}" stroke-width="{sw + 1}" '
             f'stroke-linecap="round" stroke-linejoin="round"/>')
    # anot numune (+) ve kirmizi kablo
    sx = kx0 + 80
    g.append(f'<path d="M{bx + bw} {by + 16} L{sx} {by + 16} L{sx} {lvl + 6}" fill="none" stroke="{RED}" '
             f'stroke-width="{sw + 1}" stroke-linejoin="round"/>')
    g.append(f'<rect x="{sx - 20}" y="{lvl - 8}" width="40" height="46" rx="3" fill="{BLACK}"/>')
    # katot (-): beherin dibinde levha, kesikli siyah kablo
    cy_ = ky1 - 22
    g.append(f'<rect x="{kx0 + 40}" y="{cy_ - 5}" width="{kx1 - kx0 - 80}" height="10" rx="2" fill="{INK}"/>')
    g.append(f'<path d="M{bx + 30} {by + bh} L{bx + 30} {cy_} L{kx0 + 40} {cy_}" fill="none" stroke="{BLACK}" '
             f'stroke-width="{sw}" stroke-dasharray="9 6"/>')
    # cozunen iyonlar (kirmizi) numuneden katoda
    for dx, dy, rr in ((32, 30, 4.5), (52, 44, 4), (78, 34, 5), (96, 52, 3.5), (122, 40, 4), (-34, 46, 3.5),
                       (148, 54, 4.5), (-52, 32, 4)):
        g.append(f'<circle cx="{sx + dx}" cy="{lvl + dy}" r="{rr}" fill="{RED}"/>')
    # etiketler
    g.append(t(sx + 36, by - 2, "+", 26, "bold", RED))
    g.append(t(sx + 36 + text_w("+ ", F_BOLD, 26), by - 2, "Specimen (anode)", 26, "bold", BLACK))
    g.append(t(bx + 44, cy_ - 14, "Cathode –", 26, "bold", BLACK))
    # guc kaynagi uclari: + (kirmizi kablo cikisi), – (kesikli katot kablosu cikisi)
    g.append(t(bx + bw + 7, by + 10, "+", 22, "bold", RED))
    g.append(t(bx + 22, by + bh + 22, "–", 22, "bold", BLACK, "end"))
    # olceksiz cizim notu: beherin sag alt hizasinda
    note = "Illustration not to scale"
    g.append(t(kx1, ky1 + 24, note, 18, "lightit", NOTE, "end"))
    g.append("</g>")
    add_box(x0, y0, kx1, ky1 + 28)
    add_box(sx + 36, by - 24, sx + 36 + text_w("+ Specimen (anode)", F_BOLD, 26), by)
    return "".join(g), (x0, y0, kx1, ky1 + 28)


def kare1():
    s = bg()
    s += title("Electrolytic Preparation", "ELOPREP 102")
    s.append(t(62, 204, "Automatic electrolytic polishing & etching.", 32, "bold"))
    s.append(t(62, 262, "No mechanical force on the final surface.", 38, "stencil", RED))
    para = wrap_dengeli("Electrolytic polishing removes material by controlled dissolution, so soft and "
                        "deformation-sensitive alloys keep their true microstructure. The same unit can etch "
                        "the sample straight after.", F_BOLD, 29, 915)
    s.append(text_block(para, 62, 306, 29, 33, "bold", BLACK))
    ytop = 306 + 33 * (len(para) - 1) + 40
    # sol fotograf sutunu (sablon: ~267 pt, aralarinda ince beyaz bosluk)
    gap = 12
    ph = (915 - ytop - 2 * gap) / 3
    for i, (nm, fx, fy) in enumerate((("easy-operation-5.jpg", 0.6, 0.4), ("external-system.jpg", 0.5, 0.3),
                                      ("Fully-Automatic-Operation-Cycle.jpg", 0.4, 0.5))):
        s.append(photo(nm, M, ytop + i * (ph + gap), 267, ph, fx, fy))
    d, dbox = diagram(372, ytop - 2)
    s.append(d)
    p, pbox = product(488, 992, 575)
    print("K1 sema alt", round(dbox[3]), "urun ust", round(pbox[1]))
    assert pbox[1] > dbox[3] - 6, (pbox, dbox)   # not, urun kolunun solunda biter (asagida x kontrolu)
    assert dbox[2] - text_w("Illustration not to scale", F_LIGHT_IT, 18) > pbox[0] + 0.40 * (pbox[2] - pbox[0]) or pbox[1] > dbox[3]
    s.append(logo())
    return s, [p]


# --- K2 ---------------------------------------------------------------------------
SMART = ["Scanning function sets polishing and etching voltage automatically",
         "Programmable via HMI touch screen",
         "Export and import programs by USB",
         "Polish, etch, or polish then etch automatically"]
FLEX = ["Run two polishing & etching units from the same control unit, each with its own electrolyte",
        "Place the polishing unit under fume extraction, away from the controller",
        "Exchangeable electrolyte cartridge",
        "Optional external etching unit"]


def kare2():
    s = bg()
    s += title("Smart by default", "It finds the right voltage for you.")
    colw = (FRAME_R - 30 - M - 34) / 2
    b1, y = bullets(SMART, M, 214, colw)
    s.append(b1)
    yh = y + 92
    s.append(t(62, yh, "Two units, one controller.", 49, "stencil", RED))
    b2, y = bullets(FLEX, M, yh + 56, colw)
    s.append(b2)
    # fotograf sirasi: genis Dual uniteler + 3 kucuk (HMI, elektrolit kabi, harici daglama)
    h = min(915 - (y + 40), 375 * MAX_UP / PX_PER_PT)
    ytop = 915 - h
    print("K2 metin sonu", round(y), "foto ust", round(ytop), "h", round(h))
    gap = 12
    total = FRAME_R - M
    wd = 340
    ws = (total - wd - 3 * gap) / 3
    x = M
    for nm, w, fx, fy in (("Dual-Polishing-Etching-Units.jpg", wd, 0.5, 0.55),
                          ("7-HMI-Touch-Screen-Controls-2.jpg", ws, 0.45, 0.5),
                          ("Exchangeable-Electrolyte-Container.jpg", ws, 0.55, 0.5),
                          ("External-Etching-Unit.jpg", ws, 0.42, 0.55)):
        s.append(photo(nm, x, ytop, w, h, fx, fy))
        x += w + gap
    s.append(logo())
    return s, []


# --- K3 ---------------------------------------------------------------------------
SPECS = [("Polishing voltage", "0–120 V"), ("Etching voltage", "0–25 V"), ("Electrolyte container", "1000 ml"),
         ("Temperature limiter", "30–50 °C"), ("Polishing", "Normal & low temperature")]
BX0, BX1, BY0, BY1 = 726, 1012, 836, 1020


def qr_path(x, y, size):
    q = segno.make(QR_URL, error="m")
    m = q.matrix
    n = len(m)
    u = size / n
    d = []
    for r, row in enumerate(m):
        c = 0
        while c < n:
            if row[c]:
                c0 = c
                while c < n and row[c]:
                    c += 1
                d.append(f"M{x + c0 * u:.3f} {y + r * u:.3f}h{(c - c0) * u:.3f}v{u:.3f}h{-(c - c0) * u:.3f}z")
            else:
                c += 1
    return f'<path class="qr" d="{"".join(d)}" fill="#000000"/>', q.version, n


def badge():
    w, h = BX1 - BX0, BY1 - BY0
    s = [f'<g id="scan-here-rozeti"><rect x="{BX0}" y="{BY0}" width="{w}" height="{h}" rx="16" fill="{RED}"/>']
    sq = h - 28
    qx, qy = BX1 - 14 - sq, BY0 + 14
    s.append(f'<rect x="{qx}" y="{qy}" width="{sq}" height="{sq}" rx="8" fill="{WHITE}"/>')
    qp, ver, n = qr_path(qx + 11, qy + 11, sq - 22)
    s.append(qp)
    lx = BX0 + 16
    for i, word in enumerate(("SCAN", "HERE", ">>>")):
        s.append(t(lx, BY0 + 64 + i * 44, word, 34, "stencil", WHITE))
    assert lx + text_w("SCAN", F_STENCIL, 34) < qx - 8
    s.append("</g>")
    add_box(BX0, BY0, BX1, BY1)
    return "".join(s)


def kare3():
    s = bg()
    s += title("Key specs", "Built for control and safety.")
    x0, x1 = M, FRAME_R - 24
    rh, rg = 60, 10
    w_red, w_ant, g = 74, 392, 8
    y = 186
    size = 28
    for i, (k, v) in enumerate(SPECS):
        yy = y + i * (rh + rg)
        base = yy + rh / 2 + CAP * size / 2
        xa = x0 + w_red + g
        xg = xa + w_ant + g
        s.append(f'<rect x="{x0}" y="{yy}" width="{w_red}" height="{rh}" fill="{RED}"/>')
        s.append(f'<rect x="{xa}" y="{yy}" width="{w_ant}" height="{rh}" fill="{ANTRASIT}"/>')
        s.append(f'<rect x="{xg}" y="{yy}" width="{x1 - xg}" height="{rh}" fill="{LGRAY}"/>')
        s.append(t(x0 + w_red / 2, base, f"{i + 1:02d}", 30, "stencil", WHITE, "middle"))
        s.append(t(xa + 20, base, k, size, "bold", WHITE))
        s.append(t(xg + 20, base, v, size, "bold", BLACK))
        assert text_w(v, F_BOLD, size) < x1 - xg - 30
    add_box(x0, y, x1, y + 5 * rh + 4 * rg)
    yn = y + 5 * rh + 4 * rg + 48
    s.append(t(62, yn, "Cooling water switches on automatically at the set temperature.", 28, "light"))
    # kapanis
    cl = wrap_dengeli("Faster, cleaner preparation for sensitive alloys.", F_STENCIL, 52, 640)
    yc = yn + 98
    s.append(text_block(cl, 62, yc, 52, 58, "stencil", RED))
    yp = yc + 58 * (len(cl) - 1) + 52
    cta = "Talk to an application specialist"
    cw = text_w(cta, F_BOLD, 30)
    ph_ = 60
    s.append(f'<rect x="{M}" y="{yp}" width="{cw + 56}" height="{ph_}" rx="{ph_ / 2}" fill="none" '
             f'stroke="{RED}" stroke-width="4"/>')
    s.append(t(M + 28, yp + ph_ / 2 + CAP * 30 / 2, cta, 30, "bold"))
    add_box(M, yp, M + cw + 56, yp + ph_)
    assert yp + ph_ < FRAME_B - 30, yp
    s.append(logo())
    return s, [badge()]


KARELER = (kare1, kare2, kare3)
FRAMES = {1: [frame(L_STD)], 2: [frame(L_STD)],
          3: [frame([(M, FRAME_B), (BX0, FRAME_B)]), frame([(FRAME_R, BY0), (FRAME_R, FRAME_T)])]}


def page(k, body):
    return (f'<section class="kare" id="kare-{k}"><svg xmlns="http://www.w3.org/2000/svg" '
            f'xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 1080 1080" width="1440" height="1440">'
            + "".join(body) + "</svg></section>")


def main():
    rel = lambda f: Path("../../../musteriler/metkon/varliklar/fonts") / f
    head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Metkon · ELOPREP 102 carousel</title>
<style>
@font-face {{ font-family: "Mic32Stencil"; src: url("{rel(F_STENCIL)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_BOLD)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_LIGHT)}"); font-weight: 300; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_LIGHT_IT)}"); font-weight: 300; font-style: italic; }}
@page {{ size: 1440px 1440px; margin: 0; }}
html, body {{ margin: 0; padding: 0; background: #888; }}
.kare {{ width: 1440px; height: 1440px; overflow: hidden; break-after: page; }}
.kare:last-child {{ break-after: auto; }}
svg {{ display: block; }}
.stencil {{ font-family: "Mic32Stencil"; font-weight: 700; }}
.bold {{ font-family: "Mic32Rounded"; font-weight: 700; }}
.light {{ font-family: "Mic32Rounded"; font-weight: 300; }}
.lightit {{ font-family: "Mic32Rounded"; font-weight: 300; font-style: italic; }}
text {{ font-kerning: normal; }}
</style></head>
<body>
"""
    pages = []
    for k, fn in enumerate(KARELER, start=1):
        BOXES.clear()
        body, front = fn()
        body = [kure(k) if b == KURE else b for b in body]
        pages.append(page(k, body + FRAMES[k] + front))
    html = (head + f"<!-- {N} kare, her biri 1080 x 1080 pt. Birimler pt. Uretim: uret.sh -->\n"
            + "".join(pages) + "\n</body></html>\n")
    (HERE / "carousel.html").write_text(html)
    print("carousel.html yazildi; buyutme:", UPSCALE)


if __name__ == "__main__":
    main()
