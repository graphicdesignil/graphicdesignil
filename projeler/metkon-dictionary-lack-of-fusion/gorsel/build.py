#!/usr/bin/env python3
"""Metkon #metkondictionary "Lack of Fusion": 5 karelik panoramik carousel, acik (beyaz) zemin.

Her kare #metkondictionary standart sablonunun dilinde (musteriler/metkon/kurallar.md):
ust kenara yapisik kirmizi etiket, kirmizi Stencil baslik, siyah govde, sagdan tasan acik gri
kure filigrani, renkli logo sol altta.

Panoramik kirmizi cizgi (8 pt) global koordinatlarda tek yol olarak tanimlanir:
  K1, K3: sablonun kendisi  -> logonun ustunde yatay, sagda dikey yukari, ust kenardan sonraki kareye
  K2, K4: aynasi            -> etiketin altinda yatay, sagda dikey asagi, alt kenardan sonraki kareye
  K5:     alttan girer, adim sutununda yukari cikar, 01-04 dairelerini baglayip 01'de biter.
Kare sinirlarinda (x = 1080, 2160, 3240, 4320) hiza assert ile dogrulanir.
Birimler pt (SVG viewBox 0 0 1080 1080).

Kullanim:  python3 build.py   ->  carousel.html + carousel-panoramik.html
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
N = 5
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


# --- Panoramik cizgi ------------------------------------------------------------
CX5 = M + 36          # K5 adim sutunu (dikey cizgi + daire merkezleri)
R5 = 36               # K5 adim dairesi yaricapi
STEP_Y = [372, 522, 672, 822]  # K5 daire merkezleri

STD = [(0, FRAME_B), (FRAME_R, FRAME_B), (FRAME_R, FRAME_T), (1080, FRAME_T)]
AYNA = [(0, FRAME_T), (FRAME_R, FRAME_T), (FRAME_R, FRAME_B), (1080, FRAME_B)]
PANO = [
    (1, [(M, FRAME_B)] + STD[1:]),             # sablon: cizgi logonun ustunde x 64'ten baslar
    (2, AYNA),
    (3, STD),
    (4, AYNA),
    (5, [(0, FRAME_B), (CX5, FRAME_B), (CX5, STEP_Y[0])]),  # 01 dairesinin altinda biter
]


def pano_global():
    pts = []
    for k, p in PANO:
        for x, y in p:
            g = (round(x + 1080 * (k - 1), 2), y)
            if not pts or pts[-1] != g:
                pts.append(g)
    out = [pts[0]]
    for i in range(1, len(pts) - 1):
        a, b, c = out[-1], pts[i], pts[i + 1]
        if (a[0] == b[0] == c[0]) or (a[1] == b[1] == c[1]):
            continue
        out.append(b)
    out.append(pts[-1])
    return out


def check_pano():
    """Kare sinirlarinda cizgi gecislerinin birebir hizali oldugunu dogrula."""
    for k in range(1, N):
        a = PANO[k - 1][1]
        b = PANO[k][1]
        assert a[-1][0] == 1080 and b[0][0] == 0 and a[-1][1] == b[0][1], (k, a[-1], b[0])
        # gecis yatay olmali: sinirdan once ve sonra ayni y'de duz devam
        assert a[-2][1] == a[-1][1] and b[1][1] == b[0][1], (k, a[-2:], b[:2])
    # global yol, kare yollarinin birlesimiyle ayni olmali
    g = pano_global()
    for k, p in PANO:
        for x, y in p:
            gx = x + 1080 * (k - 1)
            assert any(_on_seg((gx, y), g[i], g[i + 1]) for i in range(len(g) - 1)), (k, x, y)


def _on_seg(p, a, b):
    (x, y), (x1, y1), (x2, y2) = p, a, b
    return (min(x1, x2) - 1e-6 <= x <= max(x1, x2) + 1e-6 and min(y1, y2) - 1e-6 <= y <= max(y1, y2) + 1e-6
            and abs((x2 - x1) * (y - y1) - (y2 - y1) * (x - x1)) < 1e-6)


def _n(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def _d(pts):
    return "M" + " L".join(f"{_n(x)} {_n(y)}" for x, y in pts)


def line_path(d, pid=""):
    idattr = f' id="{pid}"' if pid else ""
    return (f'<path class="panorama-cizgi"{idattr} d="{d}" fill="none" stroke="{RED}" '
            f'stroke-width="{LINE_W}" stroke-linejoin="miter" stroke-miterlimit="4" stroke-linecap="butt"/>')


def pano_line(k):
    return line_path(_d(PANO[k - 1][1]))


# --- Sablon parcalari ---------------------------------------------------------------
LABEL = "#metkondictionary"
LABEL_SIZE = 43


def label():
    """Ust kenara yapisik kirmizi etiket: x 64 -> 458, y 0 -> 79 (sablon)."""
    w = 458 - M
    tw = text_w(LABEL, F_STENCIL, LABEL_SIZE)
    assert tw < w - 30, tw
    add_box(M, 0, M + w, 79)
    return (f'<g class="etiket"><rect x="{M}" y="0" width="{w}" height="79" fill="{RED}"/>'
            f'<text class="stencil" x="{M + (w - tw) / 2:.2f}" y="{40 + CAP * LABEL_SIZE / 2:.2f}" '
            f'font-size="{LABEL_SIZE}" fill="{WHITE}">{esc(LABEL)}</text></g>')


def kicker(s, y=178):
    return t(M, y, s, 30, "stencil", RED)


KURE = "%%KURE%%"   # yer tutucu: kare kurulduktan sonra icerik kutulariyla birlikte cizilir
KURE_AYAR = {k: (1120, 540, 540, sp) for k, sp in ((1, 8), (2, 20), (3, 30), (4, 12), (5, 4))}  # (cx, cy, R, donus)   # (cx, cy, R, donus)


def bg(k):
    return [f'<rect width="1080" height="1080" fill="{WHITE}"/>', KURE]


def kure(k):
    cx, cy, R, spin = KURE_AYAR[k]
    return sphere_watermark(cx, cy, R, spin=spin, keep=list(BOXES))


# --- Illustrasyon yardimcilari -------------------------------------------------
def melt_pools(x0, y0, x1, y1, layer=46, track=78, depth=1.3, sw=2.2, phase=0.0, arcs=None):
    """Eklemeli uretim kesiti: her katmanda yan yana ergime havuzu yaylari (kepce bicimli).
    Yay yatay yaricapi 0.55 * iz genisligi: uclar dogal V olarak birlesir. depth: yayin en alt noktasinin
    katman ustunden derinligi (katman cinsinden). Satirlar yarim iz kaydirilir; kirpma cagiranda.
    arcs verilirse her yay icin (merkez x, merkez y, rx, ry) eklenir."""
    rx = 0.55 * track
    k = 1 - math.sqrt(1 - (track / (2 * rx)) ** 2)
    ry = depth * layer / k
    out = [f'<g fill="none" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round">']
    rows = int((y1 - y0) / layer) + 3
    for j in range(-1, rows):
        yt = y0 + j * layer
        off = (phase + (0.5 if j % 2 else 0)) * track
        x = x0 - track + off % track - track
        d = []
        while x < x1 + track:
            d.append(f"M{x:.1f} {yt:.1f} A{rx:.1f} {ry:.1f} 0 0 0 {x + track:.1f} {yt:.1f}")
            if arcs is not None:
                arcs.append((x + track / 2, yt + depth * layer - ry, rx, ry))
            x += track
        out.append(f'<path d="{" ".join(d)}"/>')
    out.append("</g>")
    return "".join(out)


def void_shape(cx, cy, L, T, seed, sharp=True):
    """Yassi, duzensiz, keskin uclu bosluk (lack of fusion). L: boy, T: en buyuk kalinlik."""
    rnd = random.Random(seed)
    n = 9
    top, bot = [], []
    for i in range(n + 1):
        u = i / n
        x = cx - L / 2 + u * L
        env = math.sin(math.pi * u) ** (0.7 if sharp else 0.5)
        top.append((x + rnd.uniform(-4, 4) * env, cy - T / 2 * env * rnd.uniform(0.55, 1.15)))
        bot.append((x + rnd.uniform(-4, 4) * env, cy + T / 2 * env * rnd.uniform(0.45, 1.1)))
    pts = top + bot[::-1][1:-1]
    return "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts) + " Z"


def particles(lst, fill=MICRO, stroke=INK, sw=1.6):
    return "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" '
                   f'stroke-width="{sw}"/>' for x, y, r in lst)


def micro_circle(cid, cx, cy, r, inner, stroke_w=6):
    """Referanstaki daire dili: acik gri-mavi zemin, ic cizim kirpili, kalin siyah kontur."""
    return (f'<clipPath id="{cid}"><circle cx="{cx}" cy="{cy}" r="{r}"/></clipPath>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{MICRO}"/>'
            f'<g clip-path="url(#{cid})">{inner}</g>'
            f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{BLACK}" stroke-width="{stroke_w}"/>')


# --- Kareler: her biri (govde, on katman) dondurur. On katman cizginin USTUNDE cizilir.
def kare1():
    """Kapak: dev Stencil terim + eklemeli uretim kesiti (katmanlar arasi yassi bosluklar)."""
    s = bg(1)
    s.append(label())
    size, lh = 190, 176
    y1 = 124 + CAP * size
    s.append(text_block(["LACK OF", "FUSION"], M - 6, y1, size, lh, "stencil", RED))
    # Kaynaktaki fonetik yazim (/lak əv ˈfjuːʒən/) cikarildi: ə ˈ ː ʒ glifleri Mic 32'de yok.
    # Satir yalnizca tur bilgisiyle verilir.
    ys = y1 + lh + 66
    s.append(t(M, ys, "noun · additive manufacturing, welding", 31, "bold"))
    # Kesit paneli
    px0, py0, px1, py1 = M, ys + 52, 930, 880
    layer, track = 46, 80
    inner = [f'<rect x="{px0}" y="{py0}" width="{px1 - px0}" height="{py1 - py0}" fill="{MICRO}"/>']
    inner.append(melt_pools(px0, py0 + 30, px1, py1, layer, track))
    # bosluklar: katman sinirlari boyunca (y = py0 + 30 + j*layer), keskin uclu ve yassi
    rows = [py0 + 30 + j * layer for j in range(8)]
    voids = [  # (x merkezi, satir, boy, kalinlik, toz partikulleri [(dx, dy, r)])
        (235, 1, 170, 20, [(-28, 1, 6.5), (12, -1, 5.5), (46, 2, 4.5)]),
        (600, 2, 230, 24, [(-60, 2, 7), (-20, -2, 5), (22, 1, 6.5), (70, 2, 4.5)]),
        (820, 1, 120, 16, [(8, 0, 5)]),
        (420, 4, 200, 20, [(-40, 1, 6), (6, -1, 4.5), (52, 1, 5.5)]),
        (760, 5, 150, 18, [(-20, 1, 6), (24, 0, 4.5)]),
        (150, 5, 110, 14, [(4, 0, 4.5)]),
    ]
    for i, (vx, row, L, T, ps) in enumerate(voids):
        vy = rows[row] + layer * 0.5
        inner.append(f'<path d="{void_shape(vx, vy, L, T, 11 + i)}" fill="{BLACK}"/>')
        inner.append(particles([(vx + dx, vy + dy, r) for dx, dy, r in ps]))
    add_box(px0, py0, px1, py1)
    s.append(f'<clipPath id="kesit-kirp"><rect x="{px0}" y="{py0}" width="{px1 - px0}" height="{py1 - py0}"/></clipPath>'
             f'<g id="kapak-kesit"><g clip-path="url(#kesit-kirp)">{"".join(inner)}</g>'
             f'<rect x="{px0}" y="{py0}" width="{px1 - px0}" height="{py1 - py0}" fill="none" '
             f'stroke="{BLACK}" stroke-width="5"/></g>')
    # Swipe ->: sag altta, cercevenin disinda; ok vektor (Mic 32'de U+2192 yok)
    sz = 26
    ay = 1006
    ax1 = FRAME_R + LINE_W / 2
    ax0 = ax1 - 46
    arrow = (f'<g id="swipe-ok" fill="none" stroke="{RED}" stroke-width="4" stroke-linecap="butt">'
             f'<path d="M{ax0} {ay - CAP * sz / 2:.1f} L{ax1 - 2} {ay - CAP * sz / 2:.1f}"/>'
             f'<path d="M{ax1 - 14} {ay - CAP * sz / 2 - 12:.1f} L{ax1 - 2} {ay - CAP * sz / 2:.1f} '
             f'L{ax1 - 14} {ay - CAP * sz / 2 + 12:.1f}" stroke-linejoin="miter"/></g>')
    s.append(t(ax0 - 14, ay, "Swipe", sz, "bold", anchor="end"))
    s.append(arrow)
    s.append(logo())
    return s, []


def callout(px, py, lx, ly, text, size=26):
    """Ince cizgili aciklama etiketi: noktadan yataya, etiketin taban cizgisi hizasinda."""
    yl = ly - CAP * size / 2
    return (f'<g class="aciklama"><circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{BLACK}" stroke="{WHITE}" stroke-width="1.5"/>'
            f'<path d="M{px:.1f} {py:.1f} L{lx - 40:.1f} {yl:.1f} L{lx - 12:.1f} {yl:.1f}" fill="none" stroke="{BLACK}" '
            f'stroke-width="1.6"/></g>' + t(lx, ly, text, size, "lightit", BLACK))


def kare2():
    """DEFINITION: buyuk siyah tanim, aciklama; buyutulmus bosluk dairesi + iki aciklama etiketi."""
    s = bg(2)
    front = []
    s.append(label())
    s.append(kicker("DEFINITION"))
    dsz, dlh = 52, 60
    dl = wrap_dengeli("A defect where new material fails to bond fully with the layer or base metal below it.",
                      F_BOLD, dsz, 860)
    yd = 178 + 40 + CAP * dsz
    s.append(text_block(dl, M, yd, dsz, dlh, "bold", BLACK))
    yb = yd + dlh * (len(dl) - 1) + 62
    bl = wrap_dengeli("It leaves irregular, flat voids, often with unmelted powder particles trapped inside. "
                      "Common causes: too little energy input, wide hatch spacing or thick layers.",
                      F_LIGHT, 29, 860)
    s.append(text_block(bl, M, yb, 29, 40, "light", BLACK))
    # Illustrasyon: buyutulmus tek bosluk (r 182 pt = 337 px @2000), katmanlar arasinda; icinde toz partikulleri
    r = 182
    cx, cy = M + 40 + r, 922 - r
    assert cy - r > yb + 40 * (len(bl) - 1) + 30, cy - r
    layer, track = 84, 140
    y_top = cy - r - 30
    arcs = []
    inner = melt_pools(cx - r - track, y_top, cx + r + track, cy + r, layer, track, sw=2.6, phase=0.3, arcs=arcs)
    vy = y_top + 2 * layer + 4          # katman siniri hizasi
    inner += f'<path d="{void_shape(cx, vy, 300, 50, 5)}" fill="{BLACK}"/>'
    parts = [(cx - 92, vy + 4, 12), (cx - 44, vy - 6, 9), (cx + 6, vy + 6, 14), (cx + 58, vy - 2, 10), (cx + 104, vy + 4, 7)]
    inner += particles(parts, sw=2.2)
    s.append(f'<g id="tanim-illustrasyon">{micro_circle("tanim-daire", cx, cy, r, inner)}</g>')
    # Aciklama etiketleri: dairenin saginda, cerceve genisligine yayilir
    lx = cx + r + 90
    p_ = parts[3]
    front.append(callout(p_[0], p_[1], lx, p_[1] - 40, "Unmelted powder particle"))
    # ergime havuzu siniri: daire icinde, boslugun altinda bir yayin yan yuzu (sivri uclardan uzak)
    pts = []
    for ex, ey, erx, ery in arcs:
        dx = 0.28 * track
        px_, py_ = ex + dx, ey + ery * math.sqrt(1 - (dx / erx) ** 2)
        if math.hypot(px_ - cx, py_ - cy) < r - 40 and px_ > cx + 10 and py_ > vy + 60:
            pts.append((px_, py_))
    ax, ay = max(pts, key=lambda q: q[0])
    front.append(callout(ax, ay, lx, ay + 30, "Melt-pool boundary"))
    add_box(cx - r, cy - r, lx + text_w("Unmelted powder particle", F_LIGHT_IT, 26), cy + r)
    s.append(logo())
    return s, front


def kare3():
    """DON'T CONFUSE IT WITH: referanstaki iki daire karsilastirmasi; ok yok, ortada kirmizi 'vs'."""
    s = bg(3)
    s.append(label())
    s.append(kicker("DON’T CONFUSE IT WITH"))
    s.append(t(M - 3, 178 + 40 + CAP * 67, "Gas porosity", 67, "stencil", RED))
    r = 168
    cy = 520
    c1, c2 = M + r + 3, 930 - r - 3
    layer, track = 52, 90
    # Gas porosity: kucuk yuvarlak gozenekler
    pores = [(-90, -70, 13), (-20, -110, 8), (60, -60, 17), (110, 10, 9), (-110, 30, 10), (-40, 20, 15),
             (40, 70, 8), (-70, 105, 9), (90, 100, 12), (10, -20, 6), (-125, -20, 5), (120, -80, 6)]
    for dx, dy, rr in pores:
        assert math.hypot(dx, dy) + rr < r - 8
    in1 = melt_pools(c1 - r, cy - r - 20, c1 + r, cy + r, layer, track, sw=2.2)
    in1 += "".join(f'<circle cx="{c1 + dx}" cy="{cy + dy}" r="{rr}" fill="{BLACK}"/>' for dx, dy, rr in pores)
    # Lack of fusion: uzun, keskin kenarli, katmanlar arasi bosluklar (K1/K2 ile ayni kalinlik)
    in2 = melt_pools(c2 - r, cy - r - 20, c2 + r, cy + r, layer, track, sw=2.2)
    base = cy - r - 20
    voids = [(-30, 1, 150, 20, [(-20, 1, 5.5), (16, -1, 4.5)]),
             (40, 3, 200, 24, [(-40, 1, 6.5), (0, -2, 5), (44, 1, 6)]),
             (-35, 5, 150, 20, [(10, 1, 5)]),
             (80, 4, 100, 18, [])]
    for i, (dx, row, L, T, ps) in enumerate(voids):
        vy = base + row * layer + layer * 0.5
        hw = math.sqrt(r * r - (vy - cy) ** 2)
        assert abs(dx) + L / 2 < hw - 16, (i, abs(dx) + L / 2, hw)   # daire kenarinda kirpilmaz
        in2 += f'<path d="{void_shape(c2 + dx, vy, L, T, 31 + i)}" fill="{BLACK}"/>'
        in2 += particles([(c2 + dx + px, vy + py, pr) for px, py, pr in ps])
    s.append(f'<g id="karsilastirma">{micro_circle("daire-gaz", c1, cy, r, in1)}'
             f'{micro_circle("daire-lof", c2, cy, r, in2)}</g>')
    add_box(c1 - r, cy - r, c2 + r, cy + r)
    s.append(t((c1 + c2) / 2, cy + CAP * 44 / 2, "vs", 44, "stencil", RED, "middle"))
    ly = cy + r + 62
    for cx, name, desc, col in ((c1, "Gas porosity", "Small, round pores from trapped gas.", BLACK),
                                (c2, "Lack of fusion", "Elongated, sharp-edged gaps between layers or tracks.", RED)):
        s.append(t(cx, ly, name, 34, "bold", col, "middle"))
        dl = wrap_dengeli(desc, F_LIGHT, 26, 2 * r + 10)
        s.append(text_block(dl, cx, ly + 44, 26, 34, "light", BLACK, "middle"))
    s.append(logo())
    return s, []


def stress_lines(cx, cy, c, xs, y0, y1, sx=1.0):
    """Yuk dikey; yatay keskin boslugun (yari boy c) etrafinda gerilim cizgileri.
    Duz levha etrafindaki potansiyel akis: Re(sqrt(z^2 - c^2)) = sabit. Cizgiler uclarda siklasir."""
    def f(x, y):
        z = complex(x, y)
        if abs(z) < 1e-9:
            return 0.0
        return (z * cmath.sqrt(1 - (c / z) ** 2)).real

    paths = []
    for x0 in xs:
        pts = []
        sgn = 1 if x0 > 0 else -1
        for i in range(161):
            y = y0 + (y1 - y0) * i / 160 - cy
            lo, hi = 0.0, abs(x0) * 3 + c * 2
            for _ in range(50):
                mid = (lo + hi) / 2
                if sgn * f(sgn * mid, y) < abs(x0):
                    lo = mid
                else:
                    hi = mid
            pts.append((cx + sgn * hi * sx, cy + y))
        paths.append("M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts))
    return paths


def load_arrow(x, y_base, up, size=26):
    """Kucuk siyah yuk oku (vektor; Mic 32'de U+2191 yok) + 'Load' etiketi (Rounded Light Italic)."""
    L, hw, hl = 40, 9, 14
    tip = y_base - L if up else y_base + L
    sh = tip + hl if up else tip - hl
    g = (f'<path d="M{x} {y_base} L{x} {sh}" stroke="{BLACK}" stroke-width="3" fill="none"/>'
         f'<path d="M{x - hw} {sh} L{x} {tip} L{x + hw} {sh} Z" fill="{BLACK}"/>')
    ymid = (y_base + tip) / 2
    return g + t(x + 18, ymid + CAP * size / 2, "Load", size, "lightit", BLACK)


def kare4():
    """WHY IT MATTERS: baslik + iki paragraf; keskin bosluk ucunda gerilim yogunlasmasi ve catlak."""
    s = bg(4)
    s.append(label())
    s.append(kicker("WHY IT MATTERS"))
    sz, lh = 67, 72
    y1 = 178 + 40 + CAP * sz
    s.append(text_block(["Sharp gaps", "concentrate stress."], M - 3, y1, sz, lh, "stencil", RED))
    yb = y1 + lh + 62
    p1 = wrap_dengeli("Lack-of-fusion voids can start fatigue cracks, so they are a key check when AM parts "
                      "are qualified for aerospace, defense, energy and medical use.", F_LIGHT, 28, 870)
    s.append(text_block(p1, M, yb, 28, 38, "light", BLACK))
    yb2 = yb + 38 * (len(p1) - 1) + 54
    # her cumle kendi satirinda (tek harfli "A" satir sonunda kalmaz)
    p2 = ["In-situ monitoring and CT find candidates.",
          "A metallographic cross-section confirms what is really there."]
    assert max(text_w(x, F_BOLD, 28) for x in p2) < FRAME_R - 30 - M
    s.append(text_block(p2, M, yb2, 28, 38, "bold", BLACK))
    # Illustrasyon: yatay keskin bosluk + sag uctan catlak; dikey yuk cizgileri uclarda siklasir.
    # Akis, bosluk + catlak toplam boyu (cx - c -> cx + c + catlak) uzerinden hesaplanir: cizgiler catlagi kesmez.
    top = yb2 + 38 * (len(p2) - 1) + 34
    bot = FRAME_B - 34
    ah = 48                                  # yuk oku bolgesi
    cy = (top + bot) / 2
    c, crack_len = 110, 100
    cx = 400
    left, right = cx - c, cx + c + crack_len + 6
    pcx, pc = (left + right) / 2, (right - left) / 2
    xs = [-250, -175, -115, -70, -38, -14, 14, 38, 70, 115, 175, 250]
    paths = stress_lines(pcx, cy, pc, xs, top + ah + 6, bot - ah - 6)
    s.append(f'<g id="gerilim-cizgileri" fill="none" stroke="{RED}" stroke-width="2.4" stroke-linecap="round">'
             + "".join(f'<path d="{d}"/>' for d in paths) + "</g>")
    s.append(f'<path id="bosluk" d="{void_shape(cx, cy, 2 * c, 22, 4)}" fill="{BLACK}"/>')
    rnd = random.Random(7)
    crack = [(cx + c - 2, cy)] + [(cx + c + crack_len * i / 5, cy + (rnd.uniform(-3, 3) if i < 5 else 0))
                                  for i in range(1, 6)]
    s.append(f'<path id="catlak" d="M' + " L".join(f"{x:.1f} {y:.1f}" for x, y in crack)
             + f'" fill="none" stroke="{BLACK}" stroke-width="2.6" stroke-linejoin="miter" stroke-linecap="round"/>')
    s.append(f'<g id="yuk-oklari">{load_arrow(pcx, top + ah, True)}{load_arrow(pcx, bot - ah, False)}</g>')
    add_box(pcx - 300, top, pcx + 300, bot)
    s.append(t(FRAME_R - LINE_W / 2 - 20, FRAME_B - 20, "Illustration not to scale", 20, "light", NOTE, "end"))
    s.append(logo())
    return s, []


def kare5():
    """HOW THE LAB REVEALS IT: 01-04 adimlar; panoramik cizgi alttan girip adim sutununda yukari cikar."""
    s = bg(5)
    front = []
    s.append(label())
    s.append(kicker("HOW THE LAB REVEALS IT"))
    s.append(t(M - 3, 178 + 40 + CAP * 67, "Cross-section it.", 67, "stencil", RED))
    steps = [
        ("Cut", "Low-damage sectioning through the build direction."),
        ("Mount", "Good edge retention so void walls are not rounded off."),
        ("Grind & polish", "Avoid smearing metal into voids, or pulling out particles."),
        ("Examine", "As-polished for voids, then etched for melt-pool boundaries."),
    ]
    tx = CX5 + R5 + 30
    for i, (cy, (head, desc)) in enumerate(zip(STEP_Y, steps)):
        front.append(f'<circle cx="{CX5}" cy="{cy}" r="{R5}" fill="{RED}"/>')
        front.append(t(CX5, cy + CAP * 34 / 2, f"{i + 1:02d}", 34, "stencil", WHITE, "middle"))
        s.append(t(tx, cy - 4, head, 34, "bold"))
        dl = wrap_dengeli(desc, F_LIGHT, 28, FRAME_R - 30 - tx)
        s.append(text_block(dl, tx, cy + 38, 28, 36, "light", BLACK))
    s.append(logo())
    return s, front


KARELER = (kare1, kare2, kare3, kare4, kare5)


def page(k, body):
    return (f'<section class="kare" id="kare-{k}"><svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 1080 1080" width="1440" height="1440">' + "".join(body) + "</svg></section>")


def uniq_ids(body, k):
    """Panoramik dosyada clipPath id'leri kareler arasinda cakismasin."""
    return [re.sub(r'(id="|url\(#)([a-z-]+-kirp|daire-[a-z]+|tanim-daire|kesit-kirp)', rf"\g<1>k{k}-\g<2>", b)
            for b in body]


def main():
    rel = lambda f: Path("../../../musteriler/metkon/varliklar/fonts") / f
    head = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8">
<title>Metkon · #metkondictionary Lack of Fusion carousel</title>
<style>
@font-face {{ font-family: "Mic32Stencil"; src: url("{rel(F_STENCIL)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_BOLD)}"); font-weight: 700; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_LIGHT)}"); font-weight: 300; }}
@font-face {{ font-family: "Mic32Rounded"; src: url("{rel(F_LIGHT_IT)}"); font-weight: 300; font-style: italic; }}
@page {{ size: PAGEW PAGEH; margin: 0; }}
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
    built = []
    for k, fn in enumerate(KARELER, start=1):
        BOXES.clear()
        body, front = fn()
        body = [kure(k) if b == KURE else b for b in body]
        built.append((body, front))
    check_pano()
    pages = []
    for k, (body, front) in enumerate(built, start=1):
        pages.append(page(k, body + [pano_line(k)] + front))
    html = (head.replace("PAGEW PAGEH", "1440px 1440px")
            + f"<!-- {1080 * N} x 1080 pt panoramik tuval, {N} kareye bolunmus. Birimler pt. Uretim: uret.sh -->\n"
            + "".join(pages) + "\n</body></html>\n")
    groups, fronts = [], []
    for k, (body, front) in enumerate(built, start=1):
        tr = f'transform="translate({1080 * (k - 1)} 0)" clip-path="url(#kare-kirp)"'
        groups.append(f'<g id="kare-{k}" {tr}>' + "".join(uniq_ids(body, k)) + "</g>")
        if front:
            fronts.append(f'<g id="kare-{k}-on" {tr}>' + "".join(uniq_ids(front, k)) + "</g>")
    d = _d(pano_global())
    W = 1080 * N
    pano = (head.replace("PAGEW PAGEH", f"{W * 4 // 3}px 1440px")
            + f"<!-- Tek parca {W} x 1080 pt panoramik tuval. Birimler pt. Uretim: uret.sh -->\n"
            + f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} 1080" width="{W * 4 // 3}" height="1440">'
            + '<defs><clipPath id="kare-kirp"><rect width="1080" height="1080"/></clipPath></defs>'
            + "".join(groups) + f'<g id="panoramik-cizgi">{line_path(d, "cizgi-kirmizi")}</g>'
            + "".join(fronts) + "</svg>\n</body></html>\n")
    (HERE / "carousel.html").write_text(html)
    (HERE / "carousel-panoramik.html").write_text(pano)
    print("carousel.html + carousel-panoramik.html yazildi; cizgi:", d)


if __name__ == "__main__":
    main()
